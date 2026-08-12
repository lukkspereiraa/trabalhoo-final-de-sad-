import plotly.express as px
import pandas as pd

def plotar_distribuicao_genero(df_filtrado):
    df_genero = pd.DataFrame({
        'Gênero': ['Feminino', 'Masculino', 'Não Informado'],
        'Quantidade': [df_filtrado['feminino'].sum(), df_filtrado['masculino'].sum(), df_filtrado['nao_informado'].sum()]
    })
    fig = px.pie(df_genero, names='Gênero', values='Quantidade', 
                 title="Distribuição de Vítimas por Gênero", hole=0.4)
    return fig