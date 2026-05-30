import streamlit as st
import pandas as pd
from io import BytesIO
from urllib.parse import quote

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LexEstados – Legislação Estadual Brasileira",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Base ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #0a1628;
    color: #e8edf5;
    font-family: 'Segoe UI', sans-serif;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1f3c 0%, #0a1628 100%);
    border-right: 1px solid #1e3a5f;
}
/* ── Sidebar labels ── */
[data-testid="stSidebar"] label, [data-testid="stSidebar"] .stMarkdown p {
    color: #93b4d6 !important;
    font-size: 0.85rem;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}
/* ── Inputs ── */
[data-testid="stSidebar"] input, [data-testid="stSidebar"] .stSelectbox > div > div {
    background-color: #112240 !important;
    border: 1px solid #1e4a7a !important;
    color: #e8edf5 !important;
    border-radius: 6px !important;
}
/* ── Button ── */
div.stButton > button {
    background: linear-gradient(135deg, #1565c0, #0d47a1);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.6rem 2rem;
    font-size: 1rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    width: 100%;
    transition: all 0.2s;
    box-shadow: 0 4px 15px rgba(21,101,192,0.4);
}
div.stButton > button:hover {
    background: linear-gradient(135deg, #1976d2, #1565c0);
    box-shadow: 0 6px 20px rgba(21,101,192,0.6);
    transform: translateY(-1px);
}
/* ── Download button ── */
div.stDownloadButton > button {
    background: linear-gradient(135deg, #1b5e20, #2e7d32);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.6rem 2rem;
    font-size: 0.95rem;
    font-weight: 600;
    width: 100%;
    transition: all 0.2s;
    box-shadow: 0 4px 15px rgba(46,125,50,0.4);
}
div.stDownloadButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(46,125,50,0.6);
}
/* ── Cards / metric boxes ── */
.metric-card {
    background: linear-gradient(135deg, #0d2137, #112240);
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
}
.metric-card h2 { color: #4fc3f7; margin: 0; font-size: 2rem; }
.metric-card p  { color: #93b4d6; margin: 0; font-size: 0.8rem; letter-spacing: 0.05em; text-transform: uppercase; }

/* ── Result table ── */
.result-row {
    background: linear-gradient(135deg, #0d2137, #112240);
    border: 1px solid #1e3a5f;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.7rem;
    transition: border-color 0.2s;
}
.result-row:hover { border-color: #1976d2; }
.result-row .estado-badge {
    display: inline-block;
    background: #1565c0;
    color: #e3f2fd;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    padding: 2px 10px;
    border-radius: 20px;
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.result-row .norma-titulo { color: #4fc3f7; font-weight: 600; font-size: 1rem; }
.result-row .ementa-texto { color: #b0c4de; font-size: 0.88rem; margin: 0.3rem 0; }
.result-row a { color: #64b5f6; text-decoration: none; font-size: 0.82rem; }
.result-row a:hover { text-decoration: underline; }

/* ── Section title ── */
.section-title {
    color: #4fc3f7;
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    border-bottom: 2px solid #1565c0;
    padding-bottom: 0.4rem;
    margin-bottom: 1rem;
}
/* ── Info banner ── */
.info-banner {
    background: rgba(21,101,192,0.15);
    border-left: 4px solid #1565c0;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1rem;
    margin-bottom: 1rem;
    color: #90caf9;
    font-size: 0.87rem;
}
/* ── Warning banner ── */
.warn-banner {
    background: rgba(245,124,0,0.12);
    border-left: 4px solid #f57c00;
    border-radius: 0 8px 8px 0;
    padding: 0.7rem 1rem;
    margin-bottom: 0.6rem;
    color: #ffcc80;
    font-size: 0.84rem;
}
/* ── Divider ── */
hr { border-color: #1e3a5f; }
/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0a1628; }
::-webkit-scrollbar-thumb { background: #1565c0; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ── Logo SVG ──────────────────────────────────────────────────────────────────
LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 68" width="280" height="68">
  <defs>
    <linearGradient id="g1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#4fc3f7"/>
      <stop offset="100%" style="stop-color:#1976d2"/>
    </linearGradient>
  </defs>
  <!-- Scales icon -->
  <circle cx="28" cy="20" r="2" fill="url(#g1)"/>
  <line x1="28" y1="22" x2="28" y2="48" stroke="#4fc3f7" stroke-width="1.8"/>
  <line x1="14" y1="24" x2="42" y2="24" stroke="#4fc3f7" stroke-width="1.8"/>
  <line x1="14" y1="24" x2="8"  y2="36" stroke="#4fc3f7" stroke-width="1.4"/>
  <line x1="42" y1="24" x2="48" y2="36" stroke="#4fc3f7" stroke-width="1.4"/>
  <path d="M5,36 Q8,42 11,36" fill="none" stroke="#4fc3f7" stroke-width="1.4"/>
  <path d="M45,36 Q48,42 51,36" fill="none" stroke="#4fc3f7" stroke-width="1.4"/>
  <line x1="20" y1="48" x2="36" y2="48" stroke="#4fc3f7" stroke-width="1.8"/>
  <!-- Text: Lex -->
  <text x="60" y="38" font-family="Segoe UI,sans-serif" font-weight="800" font-size="28"
        fill="url(#g1)" letter-spacing="-1">Lex</text>
  <!-- Text: Estados -->
  <text x="102" y="38" font-family="Segoe UI,sans-serif" font-weight="300" font-size="28"
        fill="#e8edf5" letter-spacing="-0.5">Estados</text>
  <!-- Tagline -->
  <text x="60" y="54" font-family="Segoe UI,sans-serif" font-size="10"
        fill="#93b4d6" letter-spacing="1.5">LEGISLAÇÃO ESTADUAL BRASILEIRA</text>
</svg>
"""

# ── Data – assembleias ────────────────────────────────────────────────────────
ASSEMBLEIAS = {
    "Acre":                {"uf": "AC", "url": "https://sapl.al.ac.leg.br/norma/pesquisar?tipo=&numero=&ano=&data_0=&data_1=&data_publicacao_0=&data_publicacao_1=&ementa=escola&assuntos=&data_vigencia_0=&data_vigencia_1=&orgao=&o=&indexacao=&autorianorma__autor=&autorianorma__primeiro_autor=unknown&autorianorma__autor__tipo=&autorianorma__autor__parlamentar_set__filiacao__partido=&salvar=Pesquisar", "termo": "escola"},
    "Alagoas":             {"uf": "AL", "url": "https://sapl.al.al.leg.br/norma/pesquisar?tipo=&numero=&ano=&data_0=&data_1=&data_publicacao_0=&data_publicacao_1=&ementa=escola&assuntos=&data_vigencia_0=&data_vigencia_1=&orgao=&o=&indexacao=&autorianorma__autor=&autorianorma__primeiro_autor=unknown&autorianorma__autor__tipo=&autorianorma__autor__parlamentar_set__filiacao__partido=&salvar=Pesquisar", "termo": "escola"},
    "Amapá":               {"uf": "AP", "url": "http://www.al.ap.gov.br/pagina.php?pg=buscar_legislacao&especie_documento=13", "termo": None},
    "Amazonas":            {"uf": "AM", "url": "https://sapl.al.am.leg.br/norma/pesquisar?tipo=&numero=&ano=&data_0=&data_1=&data_publicacao_0=&data_publicacao_1=&ementa=escola&assuntos=&data_vigencia_0=&data_vigencia_1=&orgao=&o=&indexacao=&autorianorma__autor=&autorianorma__primeiro_autor=unknown&autorianorma__autor__tipo=&autorianorma__autor__parlamentar_set__filiacao__partido=&salvar=Pesquisar", "termo": "escola"},
    "Bahia":               {"uf": "BA", "url": None, "termo": None},
    "Espírito Santo":      {"uf": "ES", "url": "https://www3.al.es.gov.br/legislacao/consulta-legislacao.aspx?termo=escola", "termo": "escola"},
    "Goiás":               {"uf": "GO", "url": "https://legisla.casacivil.go.gov.br/pesquisa_legislacao?conteudo=escola&periodo_inicial_legislacao&periodo_final_legislacao&periodo_inicial_diario&periodo_final_diario&pagina=1&qtd_por_pagina=10&ordenarPor=data&busca_avancada=1&semantico=false", "termo": "escola"},
    "Maranhão":            {"uf": "MA", "url": "https://sapl.al.ma.leg.br/sapl/generico/norma_juridica_pesquisar_proc?incluir=0&lst_tip_norma=&txt_numero=&txt_ano=&dt_norma=&dt_norma2=&dt_public=&dt_public2=&txt_assunto=escola&rd_ordenacao=2", "termo": "escola"},
    "Mato Grosso":         {"uf": "MT", "url": "https://www.al.mt.gov.br/norma-juridica?almt_form_norma_juridica_ato_busca_avancada%5Bementa%5D=escola", "termo": "escola"},
    "Minas Gerais":        {"uf": "MG", "url": "https://www.almg.gov.br/atividade-parlamentar/leis/legislacao-mineira/?pesquisou=true&aba=pesquisa&q=escola&grupo=&num=&ano=&dataInicio=&dataFim=&sit=&ordem=2", "termo": "escola"},
    "Pará":                {"uf": "PA", "url": "https://bancodeleis.alepa.pa.gov.br/index.php?codigo=&ano=&tipo=&ementa=escola&ordem=ano_desc", "termo": "escola"},
    "Paraíba":             {"uf": "PB", "url": "http://sapl.al.pb.leg.br/sapl/generico/norma_juridica_pesquisar_form?incluir=0", "termo": None},
    "Paraná":              {"uf": "PR", "url": "http://sapl3.al.pb.leg.br/norma/pesquisar?tipo=&numero=&ano=&data_0=&data_1=&data_publicacao_0=&data_publicacao_1=&ementa=escola&assuntos=&data_vigencia_0=&data_vigencia_1=&orgao=&o=&indexacao=&autorianorma__autor=&autorianorma__primeiro_autor=unknown&autorianorma__autor__tipo=&autorianorma__autor__parlamentar_set__filiacao__partido=&salvar=Pesquisar", "termo": "escola"},
    "Piauí":               {"uf": "PI", "url": "https://sapl.al.pi.leg.br/norma/pesquisar?tipo=&numero=&ano=&data_0=&data_1=&data_publicacao_0=&data_publicacao_1=&ementa=escola&assuntos=&data_vigencia_0=&data_vigencia_1=&orgao=&o=&indexacao=&autorianorma__autor=&autorianorma__primeiro_autor=unknown&autorianorma__autor__tipo=&autorianorma__autor__parlamentar_set__filiacao__partido=&salvar=Pesquisar", "termo": "escola"},
    "Rio Grande do Norte": {"uf": "RN", "url": "https://iframe.leisestaduais.com.br/rn?q=escola&origin=instituicao&date_start=&date_end=", "termo": "escola"},
    "Roraima":             {"uf": "RR", "url": "https://sapl.al.rr.leg.br/norma/pesquisar?tipo=&numero=&ano=&data_0=&data_1=&data_publicacao_0=&data_publicacao_1=&ementa=escola&assuntos=&data_vigencia_0=&data_vigencia_1=&orgao=&o=&indexacao=&autorianorma__autor=&autorianorma__primeiro_autor=unknown&autorianorma__autor__tipo=&autorianorma__autor__parlamentar_set__filiacao__partido=&salvar=Pesquisar", "termo": "escola"},
    "Santa Catarina":      {"uf": "SC", "url": "https://leis.alesc.sc.gov.br/legislativo?search=escola", "termo": "escola"},
    "São Paulo":           {"uf": "SP", "url": "https://www.al.sp.gov.br/norma/resultados?page=0&size=10&tipoPesquisa=E&_idsTipoNorma=on&idsTipoNorma=1%3B2%3B3%3B9%3B14%3B19%3B25%3B28%3B55%3B59%3B12%3B21%3B22%3B23&palavraChaveEscape=escola&palavraChave=escola", "termo": "escola"},
    "Sergipe":             {"uf": "SE", "url": "https://aleselegis.al.se.leg.br/legislacao/consulta-legislacao.aspx?termo=escola", "termo": "escola"},
}

ESTADOS_COM_BUSCA = [e for e, d in ASSEMBLEIAS.items() if d["url"] and d["termo"]]
TODOS_ESTADOS = sorted(ASSEMBLEIAS.keys())

def gerar_url(estado: str, termo: str) -> str | None:
    info = ASSEMBLEIAS[estado]
    if not info["url"] or not info["termo"]:
        return None
    termo_enc = quote(termo)
    return info["url"].replace(info["termo"], termo_enc)

def gerar_excel(rows: list[dict]) -> bytes:
    df = pd.DataFrame(rows, columns=["Estado", "UF", "Norma / Tipo de Acesso", "Ementa / Observação", "Link Oficial"])
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Legislação")
        ws = writer.sheets["Legislação"]
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
        # Header style
        hdr_font  = Font(bold=True, color="FFFFFF", name="Arial", size=11)
        hdr_fill  = PatternFill("solid", start_color="0D47A1")
        hdr_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
        thin = Side(style="thin", color="CCCCCC")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        for cell in ws[1]:
            cell.font = hdr_font; cell.fill = hdr_fill
            cell.alignment = hdr_align; cell.border = border
        # Col widths
        widths = [20, 6, 30, 60, 70]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        # Row style
        row_fill_a = PatternFill("solid", start_color="E3F2FD")
        row_fill_b = PatternFill("solid", start_color="FFFFFF")
        link_font  = Font(color="1565C0", underline="single", name="Arial", size=10)
        norm_font  = Font(name="Arial", size=10)
        for r_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
            fill = row_fill_a if r_idx % 2 == 0 else row_fill_b
            for cell in row:
                cell.fill = fill; cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                if cell.column == 5 and cell.value and cell.value.startswith("http"):
                    cell.font = link_font
                    cell.hyperlink = cell.value
                else:
                    cell.font = norm_font
        ws.row_dimensions[1].height = 30
        ws.freeze_panes = "A2"
    return buf.getvalue()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(LOGO_SVG, unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<p style="color:#93b4d6;font-size:0.75rem;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:1rem">Parâmetros de Busca</p>', unsafe_allow_html=True)

    termo = st.text_input("🔍  Termo de busca", placeholder="Ex: saúde, educação, mulher…")

    estados_opcoes = ["Todos os Estados"] + TODOS_ESTADOS
    estado_sel = st.selectbox("🗺️  Estado", estados_opcoes)

    tipo_norma = st.text_input("📋  Tipo de norma (opcional)", placeholder="Ex: Lei, Decreto…")

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        data_ini = st.date_input("📅  Data inicial", value=None)
    with col_d2:
        data_fim = st.date_input("📅  Data final", value=None)

    st.markdown("<hr>", unsafe_allow_html=True)
    buscar = st.button("⚖️  Gerar Links de Busca")

# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown(LOGO_SVG, unsafe_allow_html=True)
st.markdown("---")

if not buscar:
    # Hero
    st.markdown("""
    <div class="info-banner">
    ⚖️ &nbsp;Pesquise a legislação estadual brasileira nas bases oficiais das Assembleias Legislativas
    de todos os estados e do Distrito Federal. Preencha os filtros na barra lateral e clique em
    <strong>Gerar Links de Busca</strong>.
    </div>
    """, unsafe_allow_html=True)

    # Coverage metrics
    c1, c2, c3 = st.columns(3)
    estados_ativos = len(ESTADOS_COM_BUSCA)
    with c1:
        st.markdown(f'<div class="metric-card"><h2>{len(TODOS_ESTADOS)}</h2><p>Estados + DF</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><h2>{estados_ativos}</h2><p>Bases com busca direta</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><h2>XLSX</h2><p>Exportação disponível</p></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">Assembleias cadastradas</div>', unsafe_allow_html=True)

    cols = st.columns(4)
    for i, (estado, info) in enumerate(sorted(ASSEMBLEIAS.items())):
        tem_busca = "✅" if info["url"] and info["termo"] else ("🔗" if info["url"] else "⚠️")
        with cols[i % 4]:
            st.markdown(f"""
            <div style="background:#112240;border:1px solid #1e3a5f;border-radius:8px;
                        padding:0.5rem 0.8rem;margin-bottom:0.5rem;font-size:0.85rem;">
                {tem_busca} &nbsp;<span style="color:#e8edf5">{estado}</span>
                <span style="color:#4fc3f7;float:right;font-weight:700">{info['uf']}</span>
            </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-top:1rem;font-size:0.78rem;color:#5c7a9a;">
    ✅ Busca direta por termo &nbsp;|&nbsp; 🔗 Link disponível (sem busca por termo) &nbsp;|&nbsp; ⚠️ Sem link cadastrado
    </div>""", unsafe_allow_html=True)

else:
    # ── Validação ──
    if not termo.strip():
        st.error("⚠️ Informe um termo de busca antes de continuar.")
        st.stop()

    termo_strip = termo.strip()

    # ── Filtro de estados ──
    if estado_sel == "Todos os Estados":
        estados_busca = TODOS_ESTADOS
    else:
        estados_busca = [estado_sel]

    # ── Gerar resultados ──
    rows = []
    sem_suporte = []

    for estado in estados_busca:
        info = ASSEMBLEIAS[estado]
        url_gerada = gerar_url(estado, termo_strip)

        # Aplicar filtros de data na URL se disponíveis (SAPL)
        if url_gerada and data_ini and "sapl" in url_gerada.lower():
            url_gerada = url_gerada.replace("data_0=", f"data_0={data_ini.strftime('%d/%m/%Y')}")
        if url_gerada and data_fim and "sapl" in url_gerada.lower():
            url_gerada = url_gerada.replace("data_1=", f"data_1={data_fim.strftime('%d/%m/%Y')}")

        if url_gerada:
            norma_info = tipo_norma.strip() if tipo_norma.strip() else "Todos os tipos"
            ementa_obs = f"Busca por: '{termo_strip}'"
            if tipo_norma.strip():
                ementa_obs += f" | Tipo: {tipo_norma.strip()}"
            if data_ini:
                ementa_obs += f" | De: {data_ini.strftime('%d/%m/%Y')}"
            if data_fim:
                ementa_obs += f" | Até: {data_fim.strftime('%d/%m/%Y')}"
            rows.append({
                "Estado": estado,
                "UF": info["uf"],
                "Norma / Tipo de Acesso": norma_info,
                "Ementa / Observação": ementa_obs,
                "Link Oficial": url_gerada,
            })
        else:
            sem_suporte.append(estado)

    # ── Cabeçalho de resultado ──
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:1rem;margin-bottom:1.5rem">
        <div>
            <h2 style="color:#4fc3f7;margin:0">Resultados para &ldquo;{termo_strip}&rdquo;</h2>
            <p style="color:#93b4d6;margin:0;font-size:0.88rem">
                {len(rows)} estado(s) com busca direta
                {f' &nbsp;|&nbsp; Tipo: <strong>{tipo_norma}</strong>' if tipo_norma.strip() else ''}
                {f' &nbsp;|&nbsp; De {data_ini.strftime("%d/%m/%Y")}' if data_ini else ''}
                {f' até {data_fim.strftime("%d/%m/%Y")}' if data_fim else ''}
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Métricas ──
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="metric-card"><h2>{len(rows)}</h2><p>Links gerados</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><h2>{len(sem_suporte)}</h2><p>Sem busca automática</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><h2>XLSX</h2><p>Disponível para download</p></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Download Excel ──
    if rows:
        excel_bytes = gerar_excel(rows)
        nome_arquivo = f"legislacao_{termo_strip.replace(' ','_')}.xlsx"
        st.download_button(
            label="⬇️  Baixar planilha Excel com todos os links",
            data=excel_bytes,
            file_name=nome_arquivo,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">Links por Assembleia</div>', unsafe_allow_html=True)

    # ── Cards de resultados ──
    for row in rows:
        st.markdown(f"""
        <div class="result-row">
            <span class="estado-badge">{row['UF']} — {row['Estado']}</span><br>
            <span class="norma-titulo">🔗 Pesquisa na base oficial</span>
            <p class="ementa-texto">{row['Ementa / Observação']}</p>
            <a href="{row['Link Oficial']}" target="_blank">↗ Acessar base de dados</a>
        </div>
        """, unsafe_allow_html=True)

    # ── Estados sem suporte ──
    if sem_suporte:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">⚠️ Estados sem busca automática por termo</div>', unsafe_allow_html=True)
        for est in sem_suporte:
            info = ASSEMBLEIAS[est]
            motivo = "Base sem suporte a busca por termo" if info["url"] else "Link não cadastrado"
            st.markdown(f"""
            <div class="warn-banner">
                <strong>{info['uf']} — {est}</strong>: {motivo}
                {f' — <a href="{info["url"]}" target="_blank" style="color:#ffcc80">Acessar manualmente</a>' if info['url'] else ''}
            </div>
            """, unsafe_allow_html=True)