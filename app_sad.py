import streamlit as st

# Importando nossos módulos locais
import database as db
import graficos as graf

# Configuração da página do Streamlit
st.set_page_config(page_title="SAD - Segurança Pública", layout="wide")

st.title("🛡️ SAD - Sistema de Apoio à Decisão: Segurança Pública")
st.markdown("Este sistema auxilia gestores de segurança na alocação de viaturas e efetivo policial.")

# 1. Carrega Banco de Dados
conn = db.carregar_e_construir_dw("BancoVDE 2026 (1).xlsx")

# 2. Barra lateral (Inputs do Usuário)
st.sidebar.header("Filtros de Decisão")

lista_ufs = db.obter_opcoes_filtro(conn, 'uf')
uf_selecionada = st.sidebar.selectbox("Selecione o Estado (UF):", ["Todos"] + lista_ufs)

lista_muns = db.obter_opcoes_filtro(conn, 'municipio', uf_selecionada)
mun_selecionado = st.sidebar.selectbox("Selecione o Município:", ["Todos"] + lista_muns)

lista_eventos = db.obter_opcoes_filtro(conn, 'evento')
evento_selecionado = st.sidebar.multiselect("Selecione os Tipos de Crime:", lista_eventos, default=lista_eventos[:3])

# 3. Processamento Analítico
df_filtrado = db.obter_dados_filtrados(conn, uf_selecionada, mun_selecionado, evento_selecionado)

# 4. Saídas para Decisão
if df_filtrado.empty:
    st.warning("Nenhum dado encontrado para os filtros selecionados.")
else:
    # --- Painel de Indicadores (KPIs) ---
    st.subheader("📊 Resumo de Indicadores")
    col1, col2, col3, col4 = st.columns(4)
    
    col1.metric("Total de Vítimas", f"{df_filtrado['total_vitima'].sum():,.0f}")
    col2.metric("Vítimas Mulheres", f"{df_filtrado['feminino'].sum():,.0f}")
    col3.metric("Vítimas Homens", f"{df_filtrado['masculino'].sum():,.0f}")
    
    # --- Recomendação Estratégica (SAD) ---
    st.subheader("💡 Recomendação Estratégica (SAD)")
    crime_critico = df_filtrado.groupby('evento')['total_vitima'].sum().idxmax()
    cidade_critica = df_filtrado.groupby('municipio')['total_vitima'].sum().idxmax()
    
    st.info(f"**Alerta de Alocação de Recursos:** A maior incidência detectada é de **{crime_critico}** com foco crítico em **{cidade_critica}**. \n\n👉 **Decisão Sugerida:** Deslocar unidades especializadas de resposta rápida para a região de {cidade_critica}.")

    # --- Gráficos Interativos ---
    st.markdown("---")
    col_graf1, col_graf2 = st.columns(2)
    
    with col_graf1:
        st.plotly_chart(graf.plotar_evolucao_temporal(df_filtrado), use_container_width=True)

    with col_graf2:
        st.plotly_chart(graf.plotar_distribuicao_genero(df_filtrado), use_container_width=True)
        
    # Mapa de Calor por Cidades
    st.subheader("📍 Top 10 Cidades com Mais Ocorrências")
    st.plotly_chart(graf.plotar_top_cidades(df_filtrado), use_container_width=True)

# Boa prática: fechar a conexão, embora o Streamlit gerencie bem o cache do resource
# conn.close() (Mantido comentado para evitar fechamento prematuro em re-runs rápidos)