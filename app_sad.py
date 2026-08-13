import streamlit as st

# Importando o módulo de banco de dados
import database as db

# Importando os componentes visuais (Gráficos)
import grafico_mapa as g_mapa
import grafico_temporal as g_tempo
import grafico_pizza as g_pizza
import grafico_barras as g_barras

# Configuração da página do Streamlit
st.set_page_config(page_title="SAD - Segurança Pública", layout="wide")

st.title(":material/shield: SAD - Sistema de Apoio à Decisão: Segurança Pública")
st.markdown("Este sistema auxilia gestores de segurança na alocação de viaturas e efetivo policial.")

# 1. Carrega Banco de Dados
conn = db.carregar_e_construir_dw("BancoVDE 2026 (1).xlsx")

# 2. Barra lateral (Inputs do Usuário)
st.sidebar.header(":material/layers: Nível de Granularidade")
nivel_analise = st.sidebar.radio(
    "Selecione o nível de análise:", 
    ["Estratégico (Visão Macro)", "Tático (Visão Micro)"]
)

st.sidebar.markdown("---")
st.sidebar.header(":material/filter_alt: Filtros Principais")

lista_ufs = db.obter_opcoes_filtro(conn, 'uf')
uf_selecionada = st.sidebar.selectbox("Selecione o Estado (UF):", ["Todos"] + lista_ufs)

if nivel_analise == "Tático (Visão Micro)":
    lista_muns = db.obter_opcoes_filtro(conn, 'municipio', uf_selecionada)
    mun_selecionado = st.sidebar.selectbox("Selecione o Município:", ["Todos"] + lista_muns)
else:
    mun_selecionado = "Todos"
    st.sidebar.info("Filtro de Municípios oculto na visão Estratégica.")

lista_eventos = db.obter_opcoes_filtro(conn, 'evento')
evento_selecionado = st.sidebar.multiselect("Selecione os Tipos de Crime:", lista_eventos, default=lista_eventos[:3])

# --- NOVO: Filtros Avançados (Micro-Gestão) ---
st.sidebar.markdown("---")
with st.sidebar.expander(":material/manage_search: Filtros Operacionais Avançados"):
    st.markdown("Use para investigações específicas.")
    
    lista_armas = db.obter_opcoes_filtro(conn, 'arma')
    arma_selecionada = st.multiselect("Arma Utilizada:", lista_armas)
    
    lista_agentes = db.obter_opcoes_filtro(conn, 'agente')
    agente_selecionado = st.multiselect("Agente/Autor:", lista_agentes)
    
    lista_faixas = db.obter_opcoes_filtro(conn, 'faixa_etaria')
    faixa_selecionada = st.multiselect("Faixa Etária da Vítima:", lista_faixas)

# 3. Processamento Analítico (Agora enviando os novos filtros para a query)
df_filtrado = db.obter_dados_filtrados(
    conn, 
    uf_selecionada, 
    mun_selecionado, 
    evento_selecionado,
    arma_selecionada,     # Filtro novo
    agente_selecionado,   # Filtro novo
    faixa_selecionada     # Filtro novo
)

# 4. Saídas para Decisão
if df_filtrado.empty:
    st.warning("Nenhum dado encontrado para as combinações de filtros selecionados.")
else:
    # --- Painel de Indicadores (KPIs) ---
    st.subheader(":material/bar_chart: Resumo de Indicadores")
    col1, col2, col3 = st.columns(3)
    
    col1.metric("Total de Vítimas", f"{df_filtrado['total_vitima'].sum():,.0f}")
    col2.metric("Vítimas Mulheres", f"{df_filtrado['feminino'].sum():,.0f}")
    col3.metric("Vítimas Homens", f"{df_filtrado['masculino'].sum():,.0f}")
    
    # --- Recomendação Estratégica (SAD) ---
    st.subheader(":material/lightbulb: Recomendação de Ação")
    crime_critico = df_filtrado.groupby('evento')['total_vitima'].sum().idxmax()
    
    if nivel_analise == "Estratégico (Visão Macro)" and uf_selecionada == "Todos":
        estado_critico = df_filtrado.groupby('uf')['total_vitima'].sum().idxmax()
        st.info(f"**Análise Nacional:** O estado de **{estado_critico}** lidera as estatísticas com foco em **{crime_critico}**. \n\n:material/arrow_forward: **Decisão Sugerida:** Revisar repasses do Fundo Nacional para {estado_critico}.", icon=":material/account_balance:")
    else:
        cidade_critica = df_filtrado.groupby('municipio')['total_vitima'].sum().idxmax()
        st.info(f"**Alerta Operacional:** Maior incidência de **{crime_critico}** detectada em **{cidade_critica}**. \n\n:material/arrow_forward: **Decisão Sugerida:** Deslocar unidades especializadas de resposta rápida para {cidade_critica}.", icon=":material/campaign:")

    # --- Gráficos Interativos ---
    st.markdown("---")

    if uf_selecionada == "Todos":
        st.subheader(":material/map: Mapa de Risco Nacional")
    else:
        st.subheader(f":material/map: Mapa de Risco Regional - {uf_selecionada}")
        
    st.plotly_chart(g_mapa.plotar_mapa_dinamico(df_filtrado, uf_selecionada), use_container_width=True)
    
    st.markdown("---")
    
    col_graf1, col_graf2 = st.columns(2)
    
    with col_graf1:
        st.plotly_chart(g_tempo.plotar_evolucao_temporal(df_filtrado, nivel_analise), use_container_width=True)

    with col_graf2:
        st.plotly_chart(g_pizza.plotar_distribuicao_genero(df_filtrado), use_container_width=True)
        
    st.plotly_chart(g_barras.plotar_ranking(df_filtrado, nivel_analise, uf_selecionada), use_container_width=True)