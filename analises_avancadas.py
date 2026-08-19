import pandas as pd
import plotly.express as px
from database import adicionar_metricas

GRAVIDADE_POR_CRIME = {
    "homicidio": 3, "latrocinio": 3, "estupro": 3, "sequestro": 3,
    "roubo": 2, "furto": 1, "drogas": 2,
}


def _gravidade(evento):
    nome = str(evento).lower()
    for palavra, nivel in GRAVIDADE_POR_CRIME.items():
        if palavra in nome:
            return nivel
    return 2


def preparar_periodo(df):
    resultado = df.copy()
    if not {"metric_value", "metric_type", "metric_note"}.issubset(resultado.columns):
        resultado = adicionar_metricas(resultado)
    resultado["data_referencia"] = pd.to_datetime(resultado["data_referencia"], errors="coerce")
    resultado = resultado.dropna(subset=["data_referencia"])
    resultado["ano"] = resultado["data_referencia"].dt.year
    return resultado


def mapa_crime_predominante(df, ano=None):
    dados = preparar_periodo(df)
    if ano is not None:
        dados = dados[dados["ano"] == ano]
    agrupado = (dados.groupby(["uf", "evento", "metric_type", "metric_note"], as_index=False)["metric_value"].sum()
                .sort_values(["uf", "metric_value"], ascending=[True, False]))
    predominante = agrupado.drop_duplicates("uf")
    principais = (agrupado.groupby("uf", sort=False).head(3)
                  .groupby("uf", sort=False)
                  .apply(lambda grupo: "<br>".join(
                      f"{linha.evento}: {linha.metric_value:,.0f}" for linha in grupo.itertuples()
                  ), include_groups=False)
                  .rename("principais_crimes"))
    predominante = predominante.merge(principais, on="uf")
    totais = dados.groupby("uf", as_index=False)["metric_value"].sum()
    predominante = predominante.merge(totais, on="uf", suffixes=("_crime", "_total"))
    predominante["resumo"] = predominante.apply(
        lambda linha: f"{linha['evento']} | {linha['metric_type']} | {linha['metric_value_crime']:,.0f}", axis=1
    )
    fig = px.choropleth(
        predominante,
        geojson="https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson",
        locations="uf", featureidkey="properties.sigla", color="evento", hover_name="uf",
        hover_data={"evento": False, "metric_type": False, "metric_value_crime": False, "resumo": False, "uf": False},
        title="Crime predominante por estado", color_discrete_sequence=px.colors.qualitative.Safe,
    )
    dados_por_uf = predominante.set_index("uf")
    for trace in fig.data:
        estados_trace = list(trace.locations)
        linhas_trace = dados_por_uf.loc[estados_trace]
        trace.customdata = linhas_trace[["evento", "metric_type", "metric_value_crime", "principais_crimes"]].to_numpy()
        trace.hovertemplate = (
            "<b>Estado: %{location}</b><br>"
            "Crime predominante: %{customdata[0]}<br>"
            "Métrica: %{customdata[1]}<br>"
            "Quantidade: %{customdata[2]:,.0f}<br>"
            "<br>Principais crimes:<br>%{customdata[3]}<extra></extra>"
        )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(margin={"r": 0, "t": 45, "l": 0, "b": 0})
    return fig, predominante


def evolucao_por_estado(df, uf, eventos, granularidade="Ano"):
    dados = preparar_periodo(df)
    dados = dados[dados["uf"] == uf]
    if eventos:
        dados = dados[dados["evento"].isin(eventos)]
    if granularidade == "Mês":
        dados["periodo"] = dados["data_referencia"].dt.to_period("M").dt.to_timestamp()
        rotulo = "Mês"
    else:
        dados["periodo"] = dados["data_referencia"].dt.to_period("Y").dt.to_timestamp()
        rotulo = "Ano"
    serie = dados.groupby(["periodo", "evento", "metric_type"], as_index=False)["metric_value"].sum()
    return px.line(serie, x="periodo", y="metric_value", color="evento", markers=True,
                   title=f"Evolução dos crimes em {uf}",
                   labels={"periodo": rotulo, "metric_value": "Quantidade", "evento": "Crime", "metric_type": "Métrica"})


def matriz_risco(df, frequencia=None, gravidade=None):
    dados = preparar_periodo(df)
    base = dados.groupby(
        ["uf", "evento", "metric_type", "metric_note"], as_index=False
    )["metric_value"].sum()
    if base.empty:
        return base, px.scatter(title="Sem dados para a matriz de risco")
    base["frequencia"] = pd.qcut(base["metric_value"].rank(method="first"), 3,
                                  labels=["Baixa", "Média", "Alta"])
    base["gravidade_nivel"] = base["evento"].map(_gravidade)
    base["gravidade"] = base["gravidade_nivel"].map({1: "Baixa", 2: "Média", 3: "Alta"})
    base["pontuacao"] = base["metric_value"] * base["gravidade_nivel"]
    base["risco"] = pd.cut(
        base["pontuacao"],
        bins=[-1, base["pontuacao"].quantile(.5), base["pontuacao"].quantile(.8), base["pontuacao"].max(), float("inf")],
        labels=["Baixo", "Médio", "Alto", "Crítico"], include_lowest=True,
    )
    fig = px.scatter(
        base, x="frequencia", y="gravidade", size="metric_value", color="risco", hover_name="evento",
        hover_data={"uf": True, "metric_type": True, "metric_value": ":,.0f", "pontuacao": ":,.0f"},
        category_orders={"frequencia": ["Baixa", "Média", "Alta"], "gravidade": ["Baixa", "Média", "Alta"]},
        color_discrete_map={"Baixo": "#2e8b57", "Médio": "#e0a11a", "Alto": "#e76f51", "Crítico": "#b42318"},
        title="Matriz de risco: frequência x gravidade",
    )
    fig.update_traces(marker={"line": {"width": 1, "color": "white"}})
    return base.sort_values("pontuacao", ascending=False), fig


def crimes_mais_recorrentes(df, uf, municipio="Todos"):
    """Retorna os três crimes mais frequentes e o principal alerta local."""
    dados = preparar_periodo(df)
    dados = dados[dados["uf"] == uf]
    if municipio != "Todos":
        dados = dados[dados["municipio"] == municipio]

    ranking = (dados.groupby(["evento", "metric_type"], as_index=False)["metric_value"]
               .sum().sort_values(["metric_value", "evento"], ascending=[False, True]).head(3))
    if ranking.empty:
        return ranking, None, px.bar(title="Sem dados para a seleção")

    maior_quantidade = ranking["metric_value"].iloc[0]
    principais = ranking[ranking["metric_value"] == maior_quantidade].copy()
    figura = px.bar(
        ranking.sort_values("metric_value"),
        x="metric_value", y="evento", color="metric_value", orientation="h",
        text="metric_value", color_continuous_scale="Reds",
        labels={"metric_value": "Quantidade de vítimas", "evento": "Crime", "metric_type": "Métrica"},
        title="3 crimes mais recorrentes",
        hover_data={"metric_type": "Métrica", "metric_value": ":,.0f"},
    )
    figura.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    figura.update_layout(coloraxis_showscale=False, margin={"r": 30, "t": 50, "l": 10, "b": 10})
    return ranking, principais, figura