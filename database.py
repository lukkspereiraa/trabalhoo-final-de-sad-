import pandas as pd
import sqlite3
import streamlit as st

@st.cache_resource
def carregar_e_construir_dw(caminho_arquivo):
    """Lê o Excel, limpa os dados e carrega no SQLite"""
    df = pd.read_excel(caminho_arquivo)
    
    # Limpeza
    df['agente'] = df['agente'].fillna('Não Informado')
    df['arma'] = df['arma'].fillna('Não Informada')
    df['faixa_etaria'] = df['faixa_etaria'].fillna('Não Informada')
    df['data_referencia'] = pd.to_datetime(df['data_referencia'])
    
    cols_numericas = ['feminino', 'masculino', 'nao_informado', 'total_vitima']
    df[cols_numericas] = df[cols_numericas].fillna(0)
    
    # Conexão
    conn = sqlite3.connect('seguranca_dw.db', check_same_thread=False)
    df.to_sql('Fato_Ocorrencias', conn, if_exists='replace', index=False)
    return conn

def obter_opcoes_filtro(conn, coluna, uf_selecionada=None):
    """Busca as opções únicas para preencher os selects do Streamlit"""
    if coluna == 'municipio' and uf_selecionada and uf_selecionada != "Todos":
        query = f"SELECT DISTINCT {coluna} FROM Fato_Ocorrencias WHERE uf = '{uf_selecionada}' ORDER BY {coluna}"
    else:
        query = f"SELECT DISTINCT {coluna} FROM Fato_Ocorrencias ORDER BY {coluna}"
        
    df = pd.read_sql(query, conn)
    return df[coluna].tolist()

def obter_dados_filtrados(conn, uf, municipio, eventos):
    """Monta a query SQL baseada nos filtros do usuário e retorna um DataFrame"""
    query_base = "SELECT * FROM Fato_Ocorrencias WHERE 1=1"
    
    if uf != "Todos":
        query_base += f" AND uf = '{uf}'"
    if municipio != "Todos":
        query_base += f" AND municipio = '{municipio}'"
    if eventos:
        format_eventos = "','".join(eventos)
        query_base += f" AND evento IN ('{format_eventos}')"
        
    return pd.read_sql(query_base, conn)