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
        
    df_temporal = df.groupby(['periodo', 'metric_type'])['metric_value'].sum().reset_index()
    fig = px.line(df_temporal, x='periodo', y='metric_value', color='metric_type',
                  title=titulo,
                  labels={'periodo': 'Período', 'metric_value': 'Quantidade', 'metric_type': 'Métrica'})
    return fig