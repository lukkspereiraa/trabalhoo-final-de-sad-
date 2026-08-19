import plotly.express as px
import urllib.request
import json
import streamlit as st

# Dicionário mapeando a sigla da UF para o código IBGE 
# (Necessário para baixar o mapa correto dos municípios)
DICIONARIO_UF = {
    'AC': 12, 'AL': 27, 'AP': 16, 'AM': 13, 'BA': 29, 'CE': 23, 'DF': 53,
    'ES': 32, 'GO': 52, 'MA': 21, 'MT': 51, 'MS': 50, 'MG': 31, 'PA': 15,
    'PB': 25, 'PR': 41, 'PE': 26, 'PI': 22, 'RJ': 33, 'RN': 24, 'RS': 43,
    'RO': 11, 'RR': 14, 'SC': 42, 'SP': 35, 'SE': 28, 'TO': 17
}

@st.cache_data
def carregar_geojson_brasil():
    """Baixa o arquivo GeoJSON com o desenho dos estados brasileiros"""
    url = 'https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        return json.load(response)

@st.cache_data
def carregar_geojson_municipios(uf):
    """Baixa o arquivo GeoJSON com os municípios de um estado específico"""
    cod_uf = DICIONARIO_UF.get(uf)
    if not cod_uf:
        return None
        
    url = f'https://raw.githubusercontent.com/tbrugz/geodata-br/master/geojson/geojs-{cod_uf}-mun.json'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        geojson = json.load(response)
        
    # Transforma os nomes dos municípios no mapa para MAIÚSCULAS para cruzar com nosso Banco de Dados
    for feature in geojson['features']:
        if 'name' in feature['properties']:
            feature['properties']['name'] = feature['properties']['name'].upper()
            
    return geojson

def plotar_mapa_dinamico(df_filtrado, uf_selecionada):
    """Plota mapa de Estados (se Brasil) ou mapa de Municípios (se Estado específico)"""
    
    if uf_selecionada == "Todos":
        # 1. VISÃO NACIONAL (Por Estado)
        df_estados = df_filtrado.groupby('uf', as_index=False).agg(
            metric_value=('metric_value', 'sum'),
            metric_type=('metric_type', lambda coluna: ' e '.join(sorted(coluna.unique()))),
        )
        geojson = carregar_geojson_brasil()
        
        fig = px.choropleth(
            df_estados, 
            geojson=geojson, 
            locations='uf', 
            featureidkey="properties.sigla", 
            color='metric_value',
            color_continuous_scale="Reds",
            title="Quantidade por Estado (métrica do evento)",
            labels={'metric_value': 'Quantidade', 'metric_type': 'Métrica', 'uf': 'Estado'}
        )
    else:
        # 2. VISÃO ESTADUAL (Por Município)
        df_municipios = df_filtrado.groupby('municipio', as_index=False).agg(
            metric_value=('metric_value', 'sum'),
            metric_type=('metric_type', lambda coluna: ' e '.join(sorted(coluna.unique()))),
        )
        geojson = carregar_geojson_municipios(uf_selecionada)
        
        fig = px.choropleth(
            df_municipios, 
            geojson=geojson, 
            locations='municipio', 
            featureidkey="properties.name", 
            color='metric_value',
            color_continuous_scale="Reds",
            title=f"Quantidade em {uf_selecionada} (métrica do evento)",
            labels={'metric_value': 'Quantidade', 'metric_type': 'Métrica', 'municipio': 'Município'}
        )
    
    # Remove fundo padrão do globo e ajusta margens
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(margin={"r":0,"t":40,"l":0,"b":0})
    
    return fig