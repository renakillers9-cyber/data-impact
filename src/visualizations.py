"""Tres gráficos que reciben únicamente los datos ya filtrados."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.express as px
import seaborn as sns

from src.data_processor import por_establecimiento

TEAL = "#087F8C"
NAVY = "#10324D"
PALETTE = [TEAL, "#42B3A0", "#F2B66D", "#6177AA", "#B2D8D2", "#C17767"]


def grafico_regiones(df):
    grouped = df.groupby("region", as_index=False, observed=True)["toneladas"].sum().sort_values("toneladas")
    fig = px.bar(grouped, x="toneladas", y="region", orientation="h",
                 labels={"toneladas": "Toneladas declaradas", "region": "Región"},
                 color_discrete_sequence=[TEAL])
    fig.update_traces(hovertemplate="%{y}<br>%{x:,.2f} toneladas<extra></extra>", width=0.55)
    fig.update_layout(template="plotly_white", height=max(230, 30 * len(grouped) + 90),
                      margin=dict(l=0, r=20, t=10, b=30), font=dict(color=NAVY, size=13),
                      yaxis_title=None, separators=",.")
    fig.update_xaxes(gridcolor="#E9EFF2")
    return fig


def grafico_boxplot(df, escala_log=False):
    grouped = por_establecimiento(df)
    if escala_log:
        grouped = grouped.loc[grouped["toneladas"] > 0]
    sns.set_theme(style="whitegrid", font_scale=0.95)
    fig, ax = plt.subplots(figsize=(10, max(3.4, grouped["region"].nunique() * 0.45 + 1)))
    if grouped.empty:
        ax.text(0.5, 0.5, "No hay valores positivos para esta escala.", ha="center", va="center", transform=ax.transAxes)
        ax.set_axis_off()
        return fig
    order = grouped.groupby("region", observed=True)["toneladas"].median().sort_values().index
    sns.boxplot(data=grouped, x="toneladas", y="region", order=order, color="#76C7BC", ax=ax,
                fliersize=2.5, linewidth=1, width=0.55)
    if escala_log:
        ax.set_xscale("log")
    ax.set_xlabel("Toneladas por establecimiento reportante" + (" (escala logarítmica)" if escala_log else ""))
    ax.set_ylabel("")
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def grafico_estados(df):
    grouped = df.groupby("estado", as_index=False, observed=True)["toneladas"].sum()
    grouped = grouped.loc[grouped["toneladas"] > 0]
    if grouped.empty:
        fig = px.pie()
        fig.add_annotation(text="El volumen seleccionado es cero", showarrow=False, x=0.5, y=0.5)
    else:
        fig = px.pie(grouped, values="toneladas", names="estado", hole=0.55,
                     color_discrete_sequence=PALETTE)
        fig.update_traces(textposition="outside", textinfo="percent+label",
                           hovertemplate="%{label}<br>%{value:,.2f} t<br>%{percent}<extra></extra>")
    fig.update_layout(template="plotly_white", height=370, showlegend=False,
                      margin=dict(l=35, r=35, t=35, b=35), font=dict(color=NAVY, size=14), separators=",.")
    return fig


def cerrar_figura(fig):
    """Libera memoria después de st.pyplot(fig)."""
    plt.close(fig)
