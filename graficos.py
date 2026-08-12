import plotly.express as px
import pandas as pd

def plotar_evolucao_temporal(df_filtrado):
    df_temporal = df_filtrado.groupby('data_referencia')['total_vitima'].sum().reset_index()
    fig = px.line(df_temporal, x='data_referencia', y='total_vitima', 
                  title="Evolução Temporal das Ocorrências",
                  labels={'data_referencia': 'Data', 'total_vitima': 'Número de Vítimas'})
    return fig

def plotar_distribuicao_genero(df_filtrado):
    df_genero = pd.DataFrame({
        'Gênero': ['Feminino', 'Masculino', 'Não Informado'],
        'Quantidade': [df_filtrado['feminino'].sum(), df_filtrado['masculino'].sum(), df_filtrado['nao_informado'].sum()]
    })
    fig = px.pie(df_genero, names='Gênero', values='Quantidade', 
                 title="Distribuição de Vítimas por Gênero", hole=0.4)
    return fig

def plotar_top_cidades(df_filtrado):
    df_cidades = df_filtrado.groupby('municipio')['total_vitima'].sum().reset_index().sort_values(by='total_vitima', ascending=False).head(10)
    fig = px.bar(df_cidades, x='municipio', y='total_vitima', 
                 color='total_vitima', color_continuous_scale='Reds',
                 labels={'municipio': 'Município', 'total_vitima': 'Total de Vítimas'})
    return fig