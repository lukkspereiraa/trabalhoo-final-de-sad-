import plotly.express as px

def plotar_top_cidades(df_filtrado):
    df_cidades = df_filtrado.groupby('municipio')['total_vitima'].sum().reset_index().sort_values(by='total_vitima', ascending=False).head(10)
    fig = px.bar(df_cidades, x='municipio', y='total_vitima', 
                 color='total_vitima', color_continuous_scale='Reds',
                 labels={'municipio': 'Município', 'total_vitima': 'Total de Vítimas'})
    return fig