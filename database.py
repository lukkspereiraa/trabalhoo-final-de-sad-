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

def obter_dados_filtrados(conn, uf, municipio, eventos, armas=None, agentes=None, faixas_etarias=None):
    """Monta a query SQL baseada nos filtros principais e avançados do usuário"""
    query_base = "SELECT * FROM Fato_Ocorrencias WHERE 1=1"
    
    # Filtros Geográficos
    if uf != "Todos":
        query_base += f" AND uf = '{uf}'"
    if municipio != "Todos":
        query_base += f" AND municipio = '{municipio}'"
        
    # Filtro de Evento
    if eventos:
        format_eventos = "','".join(eventos)
        query_base += f" AND evento IN ('{format_eventos}')"
        
    # Filtros Operacionais Avançados
    if armas:
        format_armas = "','".join(armas)
        query_base += f" AND arma IN ('{format_armas}')"
    if agentes:
        format_agentes = "','".join(agentes)
        query_base += f" AND agente IN ('{format_agentes}')"
    if faixas_etarias:
        format_faixas = "','".join(faixas_etarias)
        query_base += f" AND faixa_etaria IN ('{format_faixas}')"
        
    # CORREÇÃO: Forçando o Pandas a ler a coluna como DateTime
    return pd.read_sql(query_base, conn, parse_dates=['data_referencia'])