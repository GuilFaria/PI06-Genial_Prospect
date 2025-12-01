import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_extras.metric_cards import style_metric_cards
from datetime import datetime
from genial import consultar

# -------------------------------------------
#  CONFIG GERAL
# -------------------------------------------
st.set_page_config(
    page_title="Painel de Acompanhamento Cliente",
    page_icon="💹",
    layout="wide"
)

# -------------------------------------------
# NOVO ESTILO — CINZA CLARO E ELEGANTE
# -------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #ECECEC;
    color: #1C1C1C;
}

h1, h2, h3, h4 {
    color: #012E53 !important;
    font-weight: 600 !important;
}

div[data-testid="stMetricValue"] {
    font-size: 26px !important;
    color: #012E53 !important;
}

div[data-testid="stMetricLabel"] {
    color: #333333 !important;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 0rem;
}

hr {
    margin: 0.5rem 0rem;
    border-color: #A5A5A5;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------
# CONSULTA AO BANCO
# -------------------------------------------
@st.cache_data(ttl=600)
def carregar_dados():
    query = """
        SELECT
            c.id_cliente,
            c.tp_pessoa,
            c.sexo,
            c.perfil_suitability,
            c.dt_nasc,
            c.uf,
            c.trader_declarado,
            s.cd_conta,
            s.status,
            s.data_habilitacao,
            s.data_ativacao,
            s.ultima_data_negociacao,
            s.valor_posicao,
            cap.tipo_captacao,
            cap.data_captacao
        FROM ds.cliente c
        LEFT JOIN ds.status_cliente s ON s.id_cliente = c.id_cliente
        LEFT JOIN ds.captacao cap ON cap.id_cliente = c.id_cliente;
    """
    return consultar(query)

df = carregar_dados()

if df.empty:
    st.warning("⚠️ Nenhum dado disponível.")
    st.stop()

# -------------------------------------------
# TRATAMENTO
# -------------------------------------------
df["data_captacao"] = pd.to_datetime(df["data_captacao"], errors="coerce")
df["data_ativacao"] = pd.to_datetime(df["data_ativacao"], errors="coerce")
df["data_habilitacao"] = pd.to_datetime(df["data_habilitacao"], errors="coerce")
df["valor_posicao"] = pd.to_numeric(df["valor_posicao"], errors="coerce").fillna(0)
df["mes"] = df["data_captacao"].dt.strftime("%b/%Y")
df["idade"] = (datetime.now() - pd.to_datetime(df["dt_nasc"], errors="coerce")).dt.days // 365
df["faixa_etaria"] = pd.cut(df["idade"], bins=[0,30,50,100], labels=["<30","30–50",">50"])

# -------------------------------------------
# FILTROS
# -------------------------------------------
col_f1, col_f2 = st.columns(2)
meses = sorted(df["mes"].dropna().unique())
tipos = ["F", "J"]
mes_sel = col_f1.selectbox("📅 Mês", meses, index=len(meses)-1 if meses else 0)
tipo_sel = col_f2.selectbox("🏷️ Tipo Pessoa", tipos, index=0)
df_filtrado = df[(df["mes"] == mes_sel) & (df["tp_pessoa"] == tipo_sel)]

# -------------------------------------------
# CABEÇALHO
# -------------------------------------------
st.title("💹 Painel de Captação e Clientes")
st.caption(f"Mês: {mes_sel} | Tipo Pessoa: {'Física' if tipo_sel=='F' else 'Jurídica'}")

# ===========================================
# BLOCO 1 — INDICADORES
# ===========================================
def fmt(valor):
    try:
        return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return "R$ 0,00"

clientes = df_filtrado["id_cliente"].nunique()
contas = df_filtrado["cd_conta"].nunique()
capt_bruta = df_filtrado.query("tipo_captacao == 'C'")["valor_posicao"].sum()
resgates = df_filtrado.query("tipo_captacao == 'D'")["valor_posicao"].sum()
capt_liq = capt_bruta - resgates
contas_ativas = df_filtrado.query("status == 'ATIVO'")["cd_conta"].nunique()

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("👥 Clientes", clientes)
c2.metric("💼 Contas", contas)
c3.metric("💰 Captação Bruta", fmt(capt_bruta))
c4.metric("🔻 Resgates", fmt(resgates))
c5.metric("📈 Captação Líquida", fmt(capt_liq))
c6.metric("✅ Contas Ativas", contas_ativas)

style_metric_cards(
    background_color="#F9F9F9",
    border_left_color="#012E53",
    border_color="#CFCFCF",
    box_shadow="#BFBFBF"
)
st.markdown("---")

# ===========================================
# BLOCO 2 — EVOLUÇÃO DE CAPTAÇÃO
# ===========================================
df_cap = df.dropna(subset=["data_captacao"])
df_cap = df_cap.groupby(["mes","tipo_captacao"], as_index=False)["valor_posicao"].sum()
df_cap_pivot = df_cap.pivot(index="mes", columns="tipo_captacao", values="valor_posicao").fillna(0)
df_cap_pivot["Captação Líquida"] = df_cap_pivot.get("C",0) - df_cap_pivot.get("D",0)
df_cap_pivot = df_cap_pivot.reset_index()

fig_evol = go.Figure()
fig_evol.add_trace(go.Scatter(x=df_cap_pivot["mes"], y=df_cap_pivot.get("C",0),
                              name="Captação Bruta", line=dict(color="#008000", width=3)))
fig_evol.add_trace(go.Scatter(x=df_cap_pivot["mes"], y=df_cap_pivot.get("D",0),
                              name="Resgates", line=dict(color="#C62828", width=2)))
fig_evol.add_trace(go.Scatter(x=df_cap_pivot["mes"], y=df_cap_pivot["Captação Líquida"],
                              name="Captação Líquida", line=dict(color="#012E53", width=2, dash="dot")))

fig_evol.update_layout(
    height=380,
    plot_bgcolor="#F4F4F4",
    paper_bgcolor="#F4F4F4",
    font=dict(color="#1C1C1C"),
    legend=dict(orientation="h", y=-0.25),
    yaxis=dict(showgrid=False),
    xaxis=dict(showgrid=False)
)
st.plotly_chart(fig_evol, use_container_width=True)
st.markdown("---")

# ===========================================
# BLOCO 3 — DISTRIBUIÇÃO DE CLIENTES
# ===========================================
st.markdown("### 📊 Distribuição de Clientes")
col1, col2 = st.columns([1,1])

# Gráfico de Sexo (cores revisadas)
sexo_df = df_filtrado["sexo"].value_counts().reset_index()
sexo_df.columns = ["sexo", "quantidade"]
fig_sexo = px.pie(
    sexo_df,
    names="sexo",
    values="quantidade",
    color_discrete_sequence=["#013A63", "#00B4D8"]
)
fig_sexo.update_traces(textinfo="percent+label", textfont_size=13, pull=[0.05, 0.05])
fig_sexo.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#1C1C1C"),
    height=320
)
col1.plotly_chart(fig_sexo, use_container_width=True)

# Tipo Pessoa (cores harmonizadas)
tp_df = (
    df.groupby("tp_pessoa")
    .size()
    .reset_index(name="quantidade")
    .replace({"F": "Pessoa Física", "J": "Pessoa Jurídica"})
)
fig_tp = px.bar(
    tp_df,
    x="tp_pessoa",
    y="quantidade",
    text="quantidade",
    color="tp_pessoa",
    color_discrete_sequence=["#012E53", "#00B4D8"]
)
fig_tp.update_traces(textposition="outside")
fig_tp.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#1C1C1C"),
    showlegend=False,
    yaxis=dict(showgrid=False),
    xaxis=dict(showgrid=False),
    height=320
)
col2.plotly_chart(fig_tp, use_container_width=True)
st.markdown("---")

# ===========================================
# BLOCO 4 — PERFIL E FAIXA ETÁRIA
# ===========================================
st.markdown("### 🧠 Perfil de Suitability e Faixa Etária")
col1, col2 = st.columns(2)

perfil_df = df_filtrado["perfil_suitability"].value_counts().reset_index()
perfil_df.columns = ["perfil", "quantidade"]
fig_perfil = px.pie(
    perfil_df,
    names="perfil",
    values="quantidade",
    color_discrete_sequence=["#012E53", "#00B4D8", "#89C2D9"]
)
fig_perfil.update_traces(textinfo="percent+label", textfont_size=13)
fig_perfil.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#1C1C1C"),
    height=330
)
col1.plotly_chart(fig_perfil, use_container_width=True)

faixa_df = df_filtrado["faixa_etaria"].value_counts().reset_index()
faixa_df.columns = ["faixa", "quantidade"]
fig_faixa = px.bar(
    faixa_df,
    x="faixa",
    y="quantidade",
    text="quantidade",
    color_discrete_sequence=["#00B4D8"]
)
fig_faixa.update_traces(texttemplate="%{text:.0f}", textposition="outside")
fig_faixa.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#1C1C1C"),
    yaxis=dict(showgrid=False),
    xaxis=dict(showgrid=False),
    height=330
)
col2.plotly_chart(fig_faixa, use_container_width=True)
st.markdown("---")

# ===========================================
# RODAPÉ
# ===========================================
st.markdown(f"""
<div style="background-color:#012E53;padding:15px;border-radius:8px;text-align:center;color:#fcfcfc;">
    <img src="https://lp1.genialinvestimentos.com.br/convocacao-selecao-genial/img/Genial-Investimentos-neg.png" width="110">
    <p style="margin-top:8px;">Atualizado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
</div>
""", unsafe_allow_html=True)
