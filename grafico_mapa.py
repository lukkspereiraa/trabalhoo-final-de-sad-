import plotly.express as px
import urllib.request
import json
import streamlit as st

@st.cache_data
def carregar_geojson_brasil():
    """Baixa o arquivo GeoJSON com o desenho dos estados brasileiros"""
    url = 'https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        geojson = json.load(response)
    return geojson

def plotar_mapa_brasil(df_filtrado):
    df_estados = df_filtrado.groupby('uf')['total_vitima'].sum().reset_index()
    geojson = carregar_geojson_brasil()
    
    fig = px.choropleth(
        df_estados, 
        geojson=geojson, 
        locations='uf', 
        featureidkey="properties.sigla", 
        color='total_vitima',
        color_continuous_scale="Reds",
        title="Densidade de Ocorrências por Estado",
        labels={'total_vitima': 'Total de Vítimas', 'uf': 'Estado'}
    )
    
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(margin={"r":0,"t":40,"l":0,"b":0})
    
    return fig