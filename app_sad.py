import streamlit as st

# Importando o módulo de banco de dados
import database as db

# Importando os componentes visuais (Gráficos)
import grafico_mapa as g_mapa
import grafico_temporal as g_tempo
import grafico_pizza as g_pizza
import grafico_barras as g_barras
import analises_avancadas as g_avancadas

# Configuração da página do Streamlit
st.set_page_config(page_title="SAD - Segurança Pública", layout="wide")

st.title(":material/shield: SAD - Sistema de Apoio à Decisão: Segurança Pública")
st.markdown("Este sistema auxilia gestores de segurança na alocação de viaturas e efetivo policial.")

# 1. Carrega Banco de Dados
conn = db.carregar_e_construir_dw("BancoVDE 2026 (1).xlsx")
df_completo = g_avancadas.preparar_periodo(db.obter_dados_filtrados(conn, "Todos", "Todos", []))
eventos_ocultos = set(df_completo.loc[
    df_completo["metric_type"] == "Ocorrências/Casos", "evento"
])
df_completo = df_completo[~df_completo["evento"].isin(eventos_ocultos)]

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

lista_eventos = [
    evento for evento in db.obter_opcoes_filtro(conn, 'evento')
    if evento not in eventos_ocultos
]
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
    total_vitimas = df_filtrado.loc[df_filtrado['metric_type'] == 'Vítimas', 'metric_value'].sum()
    col1, col2, col3 = st.columns(3)

    col1.metric("Vítimas", f"{total_vitimas:,.0f}")
    col2.metric("Vítimas Mulheres", f"{df_filtrado.loc[df_filtrado['metric_type'] == 'Vítimas', 'feminino'].sum():,.0f}")
    col3.metric("Vítimas Homens", f"{df_filtrado.loc[df_filtrado['metric_type'] == 'Vítimas', 'masculino'].sum():,.0f}")
    st.caption("Este painel exibe somente eventos com métrica de Vítimas. Eventos classificados como Ocorrências/Casos foram removidos dos filtros e análises.")
    
    # --- Recomendação Estratégica (SAD) ---
    st.subheader(":material/lightbulb: Recomendação de Ação")
    crime_critico = df_filtrado.groupby('evento')['metric_value'].sum().idxmax()
    quantidade_critica = df_filtrado.groupby('evento')['metric_value'].sum().max()
    metrica_critica = df_filtrado.loc[df_filtrado['evento'] == crime_critico, 'metric_type'].iloc[0]
    
    if nivel_analise == "Estratégico (Visão Macro)" and uf_selecionada == "Todos":
        estado_critico = df_filtrado.groupby('uf')['metric_value'].sum().idxmax()
        st.info(f"**Análise Nacional:** **{estado_critico}** lidera com **{crime_critico}** ({metrica_critica}: {quantidade_critica:,.0f}). \n\n:material/arrow_forward: **Decisão Sugerida:** Revisar repasses do Fundo Nacional para {estado_critico}.", icon=":material/account_balance:")
    else:
        cidade_critica = df_filtrado.groupby('municipio')['metric_value'].sum().idxmax()
        st.info(f"**Alerta Operacional:** **{crime_critico}** ({metrica_critica}: {quantidade_critica:,.0f}) detectado em **{cidade_critica}**. \n\n:material/arrow_forward: **Decisão Sugerida:** Deslocar unidades especializadas de resposta rápida para {cidade_critica}.", icon=":material/campaign:")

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

    st.markdown("---")
    st.header(":material/insights: Análises Avançadas")
    anos = sorted(df_completo["ano"].dropna().astype(int).unique().tolist())
    aba_mapa, aba_evolucao, aba_risco = st.tabs(["Crime predominante", "Evolução por estado", "Risco por local"])

    with aba_mapa:
        ano_mapa = st.selectbox("Ano do mapa", ["Todos"] + anos, key="ano_mapa")
        figura_mapa, dados_mapa = g_avancadas.mapa_crime_predominante(df_completo, None if ano_mapa == "Todos" else ano_mapa)
        st.plotly_chart(figura_mapa, use_container_width=True)
        st.dataframe(dados_mapa[["uf", "evento", "metric_type", "metric_value_crime", "metric_value_total", "metric_note"]].rename(columns={
            "uf": "Estado", "evento": "Crime predominante", "metric_type": "Métrica", "metric_value_crime": "Quantidade do crime", "metric_value_total": "Total do estado"
        }), hide_index=True, use_container_width=True)

    with aba_evolucao:
        estado_evolucao = st.selectbox("Estado", lista_ufs, key="estado_evolucao")
        crimes_evolucao = st.multiselect("Crimes", lista_eventos, default=lista_eventos[:3], key="crimes_evolucao")
        st.plotly_chart(g_avancadas.evolucao_por_estado(df_completo, estado_evolucao, crimes_evolucao, "Mês"), use_container_width=True)

    with aba_risco:
        st.subheader("Crimes mais recorrentes por local")
        st.caption("Selecione um estado e, opcionalmente, uma cidade para identificar os três crimes mais frequentes.")
        col_estado_risco, col_cidade_risco = st.columns(2)
        estado_risco = col_estado_risco.selectbox("Estado", lista_ufs, key="estado_risco")
        cidades_risco = ["Todos"] + sorted(df_completo.loc[df_completo["uf"] == estado_risco, "municipio"].dropna().unique().tolist())
        cidade_risco = col_cidade_risco.selectbox("Cidade", cidades_risco, key="cidade_risco")
        ranking_risco, crime_principal, figura_risco = g_avancadas.crimes_mais_recorrentes(
            df_completo, estado_risco, cidade_risco
        )
        if crime_principal is None:
            st.warning("Nenhum dado encontrado para o local selecionado.")
        else:
            local_risco = estado_risco if cidade_risco == "Todos" else f"{cidade_risco} ({estado_risco})"
            eventos_lideres = crime_principal["evento"]
            if hasattr(eventos_lideres, "tolist"):
                eventos_lideres = eventos_lideres.tolist()
            else:
                eventos_lideres = [str(eventos_lideres)]
            crimes_lideres = ", ".join(eventos_lideres)
            quantidade_lider = crime_principal["metric_value"]
            if hasattr(quantidade_lider, "iloc"):
                quantidade_lider = quantidade_lider.iloc[0]
            st.success(
                f"Maior recorrência em **{local_risco}**: **{crimes_lideres}** "
                f"({quantidade_lider:,.0f} vítimas cada)."
            )
            st.plotly_chart(figura_risco, use_container_width=True)
            st.dataframe(ranking_risco.rename(columns={
                "evento": "Crime", "metric_type": "Métrica", "metric_value": "Vítimas"
            }), hide_index=True, use_container_width=True)