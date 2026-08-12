import plotly.express as px

def plotar_evolucao_temporal(df_filtrado):
    df_temporal = df_filtrado.groupby('data_referencia')['total_vitima'].sum().reset_index()
    fig = px.line(df_temporal, x='data_referencia', y='total_vitima', 
                  title="Evolução Temporal das Ocorrências",
                  labels={'data_referencia': 'Data', 'total_vitima': 'Número de Vítimas'})
    return fig