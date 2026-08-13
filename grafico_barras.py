import plotly.express as px

def plotar_ranking(df_filtrado, nivel_analise, uf_selecionada):
    if nivel_analise == "Estratégico (Visão Macro)" and uf_selecionada == "Todos":
        # Nível Nacional: Agrupa e ranqueia por Estado
        df_agrupado = df_filtrado.groupby('uf')['total_vitima'].sum().reset_index().sort_values(by='total_vitima', ascending=False).head(10)
        fig = px.bar(df_agrupado, x='uf', y='total_vitima', 
                     color='total_vitima', color_continuous_scale='Reds',
                     labels={'uf': 'Estado (UF)', 'total_vitima': 'Total de Vítimas'},
                     title="Top 10 Estados com Mais Ocorrências")
    else:
        # Nível Regional/Tático: Agrupa e ranqueia por Município
        df_agrupado = df_filtrado.groupby('municipio')['total_vitima'].sum().reset_index().sort_values(by='total_vitima', ascending=False).head(10)
        fig = px.bar(df_agrupado, x='municipio', y='total_vitima', 
                     color='total_vitima', color_continuous_scale='Reds',
                     labels={'municipio': 'Município', 'total_vitima': 'Total de Vítimas'},
                     title="Top 10 Cidades com Mais Ocorrências")
    return fig