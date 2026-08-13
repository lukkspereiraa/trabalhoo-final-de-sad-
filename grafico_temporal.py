import plotly.express as px
import pandas as pd

def plotar_evolucao_temporal(df_filtrado, nivel_analise):
    df = df_filtrado.copy()
    
    if nivel_analise == "Estratégico (Visão Macro)":
        # Agrupa por Mês (suaviza a linha para análise gerencial)
        df['periodo'] = df['data_referencia'].dt.to_period('M').dt.to_timestamp()
        titulo = "Evolução Temporal (Mensal)"
    else:
        # Mantém por Dia (análise operacional/tática)
        df['periodo'] = df['data_referencia']
        titulo = "Evolução Temporal (Diária)"
        
    df_temporal = df.groupby('periodo')['total_vitima'].sum().reset_index()
    fig = px.line(df_temporal, x='periodo', y='total_vitima', 
                  title=titulo,
                  labels={'periodo': 'Período', 'total_vitima': 'Número de Vítimas'})
    return fig