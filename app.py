"""Interfaz Streamlit. El acceso a datos, los cálculos y gráficos viven en src/."""

import streamlit as st

from src.api_client import ErrorAPI, cargar_datos
from src.config import API_URL, RESOURCE_ID, RESOURCE_URL, YEAR
from src.data_processor import (
    calcular_metricas, datos_originales_filtrados, exportar_csv, filtrar_datos,
    fecha_consulta, formato, limpiar_datos, por_comuna,
)
from src.visualizations import cerrar_figura, grafico_boxplot, grafico_estados, grafico_regiones

st.set_page_config(page_title="DataImpact · Residuos en Chile", page_icon="♻️", layout="wide")
st.markdown("""<style>
.stApp {background:#F7FAFB;}
[data-testid="stSidebar"] {background:#EDF4F5;}
h1,h2,h3 {color:#10324D;letter-spacing:-0.025em;}
[data-testid="stMetric"] {background:white;border:1px solid #DFE9ED;border-radius:12px;padding:18px 16px;}
[data-testid="stMetricValue"] {color:#10324D;}
.stTabs [data-baseweb="tab-list"] {gap:24px;}
.stTabs [data-baseweb="tab"] {font-weight:600;}
.block-container {padding-top:2.3rem;padding-bottom:3rem;max-width:1550px;}
</style>""", unsafe_allow_html=True)


@st.cache_data(ttl=3600, show_spinner=False)
def datos_para_interfaz(modo):
    """Cachea una descarga completa durante una hora, con fecha visible."""
    return cargar_datos(modo)


with st.sidebar:
    st.title("DataImpact")
    st.caption("OBSERVATORIO CIUDADANO")
    st.divider()
    modo = st.selectbox("Origen de los datos", ["En línea", "Respaldo verificado"], key="modo")
    if st.button("Actualizar desde la fuente", use_container_width=True):
        datos_para_interfaz.clear()
    st.caption("El respaldo contiene registros reales de la misma API. La consulta en línea se guarda por una hora.")

st.caption("MEDIO AMBIENTE / CHILE / DATOS ABIERTOS")
st.title("¿Dónde se concentran los residuos?")
st.markdown(f"Compara las **transferencias declaradas de residuos peligrosos de {YEAR}** por región, comuna y sector.")

try:
    with st.spinner("Consultando todas las páginas y preparando los datos…"):
        payload, modo_real, advertencia = datos_para_interfaz(modo)
        df, auditoria = limpiar_datos(payload)
except (ErrorAPI, ValueError) as exc:
    st.error(str(exc))
    st.info("Usa el selector de origen para probar el respaldo, o presiona Actualizar desde la fuente.")
    st.stop()

if advertencia:
    st.warning(f"{advertencia} Se muestra el respaldo verificado; no corresponde a una consulta en vivo.")
elif modo_real == "Respaldo verificado":
    st.info("Estás explorando una captura verificada de la API, guardada con el proyecto.")
st.caption(f"{modo_real} · Datos {YEAR} · Consulta: {fecha_consulta(payload['provenance']['fetched_at_utc'])} · Fuente: MMA / RETC")
if df.empty:
    st.error("No hay registros válidos después de la limpieza. Revisa la fuente y la metodología.")
    st.stop()

with st.sidebar:
    st.subheader("Explorar datos")
    todas_regiones = sorted(df["region"].unique())
    region = st.selectbox("Región", ["Todas las regiones"] + todas_regiones, key="region")
    regiones = todas_regiones if region == "Todas las regiones" else [region]
    opciones_comunas = sorted(df.loc[df["region"].isin(regiones), "comuna"].unique())
    if st.session_state.get("region_previa") != region:
        st.session_state["comuna"] = "Todas las comunas"
        st.session_state["region_previa"] = region
    comuna = st.selectbox("Comuna", ["Todas las comunas"] + opciones_comunas, key="comuna")
    comunas = opciones_comunas if comuna == "Todas las comunas" else [comuna]
    todos_rubros = sorted(df["rubro"].unique())
    rubro = st.selectbox("Sector de actividad", ["Todos los sectores"] + todos_rubros, key="rubro")
    rubros = todos_rubros if rubro == "Todos los sectores" else [rubro]
    todos_estados = sorted(df["estado"].unique())
    estado = st.selectbox("Estado físico", ["Todos los estados"] + todos_estados, key="estado")
    estados = todos_estados if estado == "Todos los estados" else [estado]
    st.caption("Los filtros se aplican a las tres pestañas. Al cambiar de región se restablece la comuna.")
    if st.button("Restablecer filtros", use_container_width=True):
        for key in ["region", "comuna", "rubro", "estado", "region_previa"]:
            st.session_state.pop(key, None)
        st.rerun()
    st.divider()
    st.link_button("Ver fuente oficial", RESOURCE_URL, use_container_width=True)

seleccion = filtrar_datos(df, regiones, comunas, rubros, estados)
referencia = filtrar_datos(df, todas_regiones, df["comuna"].unique(), rubros, estados)
metricas = calcular_metricas(seleccion, referencia)
st.caption(f"Selección: {formato(len(seleccion), 0)} registros válidos · {formato(metricas['establecimientos'], 0)} establecimientos reportantes · {formato(metricas['comunas'], 0)} comunas")

resumen, analisis, datos = st.tabs(["Resumen Ejecutivo", "Análisis Detallado", "Datos Crudos"])
with resumen:
    if seleccion.empty:
        st.info("No hay datos para esta combinación. Prueba otro sector o restablece los filtros.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Volumen declarado", f"{formato(metricas['total'], 0)} t", help="Suma de cantidades declaradas, convertidas a toneladas.")
        c2.metric("Participación nacional", f"{formato(metricas['participacion'])} %", help="Volumen seleccionado / volumen de Chile con los mismos sectores y estados físicos × 100.")
        delta = None if metricas["diferencia_pct"] is None else f"{formato(metricas['diferencia_pct'])} % vs. media de Chile"
        c3.metric("Media por establecimiento", f"{formato(metricas['promedio'])} t", delta=delta, delta_color="off",
                  help="Suma por establecimiento reportante y territorio, luego media. La comparación nacional mantiene los mismos sectores y estados físicos.")
        c4.metric("Cuota de la comuna líder", f"{formato(metricas['concentracion_pct'])} %", help="Proporción del volumen seleccionado que reúne la comuna con mayor volumen.")
        st.caption(f"Principal comuna de la selección: {metricas['comuna_principal']} ({metricas['region_principal']}).")
        st.subheader("Volumen declarado por región")
        st.plotly_chart(grafico_regiones(seleccion), use_container_width=True, key="regiones_chart")
        st.info("Uso ciudadano: identificar territorios y sectores para revisar planes de gestión y solicitar información. El volumen declarado no mide exposición, daño sanitario ni incumplimientos.")

with analisis:
    if seleccion.empty:
        st.info("Ajusta los filtros para ver la distribución y las comunas seleccionadas.")
    else:
        st.subheader("Distribución entre establecimientos")
        st.caption("Cada observación es el total de un establecimiento en su territorio. La caja muestra la mediana y el 50 % central; los puntos son valores alejados.")
        escala_log = st.checkbox("Escala logarítmica (excluye ceros solo de este gráfico)", value=True, key="escala_log")
        fig_seaborn = grafico_boxplot(seleccion, escala_log)
        st.pyplot(fig_seaborn)
        cerrar_figura(fig_seaborn)
        st.caption("Los extremos se conservan: un valor alto puede corresponder a un gran generador y no demuestra un error.")
        left, right = st.columns([1, 1.15])
        with left:
            st.subheader("Composición por estado físico")
            st.plotly_chart(grafico_estados(seleccion), use_container_width=True, key="estados_chart")
        with right:
            st.subheader("Comunas con mayor volumen")
            st.dataframe(por_comuna(seleccion).head(10), hide_index=True, use_container_width=True,
                          column_order=["comuna", "toneladas", "region"],
                          column_config={"region": st.column_config.TextColumn("Región", width="small"),
                                         "comuna": st.column_config.TextColumn("Comuna", width="medium"), "cut": None,
                                         "toneladas": st.column_config.NumberColumn("Toneladas", format="%.2f", width="small")})
        st.caption("Los tres gráficos usan la misma selección de la barra lateral.")

with datos:
    st.subheader("Datos consultables y descargables")
    st.caption("La tabla y el archivo respetan todos los filtros. Los originales conservan el formato recibido de las filas que pasaron la limpieza.")
    version = st.radio("Vista de la tabla", ["Datos limpios", "Registros originales de la API"], horizontal=True, key="vista")
    tabla = seleccion if version == "Datos limpios" else datos_originales_filtrados(payload, seleccion)
    st.dataframe(tabla, hide_index=True, use_container_width=True, height=420)
    st.download_button("Descargar selección en CSV", data=exportar_csv(tabla),
                       file_name="dataimpact_2025_limpios.csv" if version == "Datos limpios" else "dataimpact_2025_originales.csv",
                       mime="text/csv", disabled=seleccion.empty, type="primary")
    st.caption("Formato compatible con Excel: UTF-8, separador punto y coma y coma decimal para columnas numéricas.")

with st.expander("Metodología y calidad de los datos"):
    st.markdown(f"""
**Fuente.** Ministerio del Medio Ambiente (RETC), recurso *Generación de residuos peligrosos 2025*, publicado en [datos.gob.cl]({RESOURCE_URL}).
La variable usada es `cantidad_transferencia`; por eso hablamos de **transferencias declaradas**, sin asumir que equivalen a toda la generación de residuos del país.

**API.** `{API_URL}` con `resource_id={RESOURCE_ID}`. Se recorren todas las páginas, ordenadas por `_id`, hasta coincidir con el total exacto. Se solicitan diez columnas, sin RUT ni razones sociales.

**Limpieza.** `json_normalize` aplana `result.records`. Se normalizan espacios, se convierten cantidades y años con `pd.to_numeric`, se eliminan nulos en columnas necesarias, se descartan cantidades negativas o infinitas, unidades desconocidas y años distintos de 2025, y se eliminan `_id` repetidos. Los ceros y valores extremos válidos se conservan.

**Columnas calculadas.** `toneladas = cantidad_transferencia × factor de unidad` (kg: 0,001; t: 1). `fecha_referencia` se crea con `pd.to_datetime` usando el 1 de enero para identificar el año; no es una fecha real de transferencia.

**Métricas.** Participación = volumen seleccionado / volumen nacional comparable × 100. Diferencia respecto de la media = (media seleccionada / media nacional comparable − 1) × 100. La referencia conserva los mismos sectores y estados físicos. Si la base es cero no se calcula el porcentaje. La concentración comunal usa como denominador el volumen de la selección.

**Alcance.** Datos declarados de 2025, no monitoreo en tiempo real. Una comuna o establecimiento ausente no equivale a cero residuos. Las cifras no se ajustan por población, tamaño productivo ni peligrosidad. La comparación muestra concentración de volumen, no riesgo ni causalidad.

**Actualización.** La caché dura una hora. El botón de actualización la invalida. Ante una caída de la fuente se informa el uso de una captura real con fecha y huella SHA-256.
""")
    st.json(auditoria, expanded=True)
    st.caption(f"SHA-256 de los registros de origen: {payload['provenance']['sha256_records']}")

st.caption("DataImpact · Taller de Programación II · Observatorio de datos ciudadanos")
