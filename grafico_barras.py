import plotly.express as px

def plotar_ranking(df_filtrado, nivel_analise, uf_selecionada):
    if nivel_analise == "Estratégico (Visão Macro)" and uf_selecionada == "Todos":
        # Nível Nacional: Agrupa e ranqueia por Estado
        df_agrupado = df_filtrado.groupby('uf')['metric_value'].sum().reset_index().sort_values(by='metric_value', ascending=False).head(10)
        fig = px.bar(df_agrupado, x='uf', y='metric_value', color='metric_value', color_continuous_scale='Reds',
                 labels={'uf': 'Estado (UF)', 'metric_value': 'Quantidade (métrica do evento)'},
                     title="Top 10 Estados com Mais Ocorrências")
    else:
        # Nível Regional/Tático: Agrupa e ranqueia por Município
        df_agrupado = df_filtrado.groupby('municipio')['metric_value'].sum().reset_index().sort_values(by='metric_value', ascending=False).head(10)
        fig = px.bar(df_agrupado, x='municipio', y='metric_value', color='metric_value', color_continuous_scale='Reds',
                 labels={'municipio': 'Município', 'metric_value': 'Quantidade (métrica do evento)'},
                     title="Top 10 Cidades com Mais Ocorrências")
    return fig