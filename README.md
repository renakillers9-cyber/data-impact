# DataImpact: residuos peligrosos en Chile

Observatorio ciudadano construido en **Streamlit** para la Solemne 3 de Taller de Programación II. Compara las transferencias declaradas de residuos peligrosos de **2025** por región, comuna, sector de actividad y estado físico.

**Aplicación publicada:** [Abrir DataImpact](https://dataimpact-residuos-chile.streamlit.app/).

**Estado de entrega:** implementación, 15 pruebas y despliegue completos. El [repositorio en GitHub](https://github.com/renakillers9-cyber/data-impact) contiene la versión probada. El 1 de diciembre de 2026 se comprobaron en la app pública la consulta a la API, las tres pestañas, los gráficos, los filtros y la descarga CSV.

## 1. Ejecutar en tu computador

Requisito: Python **3.12**. Descomprime el ZIP y entra en `data_impact`.

En Windows puedes abrir `iniciar_windows.bat`. Instala las dependencias en un entorno del proyecto y arranca la aplicación. La primera ejecución necesita conexión a internet.

También puedes usar PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

En macOS o Linux:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Abre `http://localhost:8501`. No ejecutes `python app.py` directamente: la interfaz necesita el comando de Streamlit.

## 2. Estructura y responsabilidades

| Archivo o carpeta | Contenido |
| --- | --- |
| `app.py` | Solo interfaz y coordinación de llamadas a funciones. |
| `src/api_client.py` | `requests.get`, paginación, validación HTTP/JSON y respaldo. |
| `src/data_processor.py` | Pandas/NumPy, limpieza, filtros, agregaciones, métricas y CSV. |
| `src/visualizations.py` | Funciones de los tres gráficos. |
| `src/config.py` | URL y recurso de la fuente, columnas y año. |
| `requirements.txt` | Versiones probadas de las dependencias de ejecución. |
| `.streamlit/config.toml` | Tema y configuración de Streamlit. |
| `.gitignore` | Excluye entornos, cachés y secretos. |
| `data/residuos_2025.json.gz` | Captura real de los registros y su procedencia. |
| `tests/` | Pruebas de limpieza, API e interfaz. |
| `docs/` | Informe, guion, defensa técnica y matriz de cumplimiento. |

## 3. Fuente y alcance

- API: https://datos.gob.cl/api/3/action/datastore_search
- `resource_id`: `8d893d0f-ae37-459d-be3e-e10d22526a51`
- [Recurso en datos.gob.cl](https://datos.gob.cl/dataset/afafa3fb-a442-4fa5-99c8-222081f230b6/resource/8d893d0f-ae37-459d-be3e-e10d22526a51)
- [Descripción del conjunto en RETC](https://datosretc.mma.gob.cl/es/dataset/generacion-de-residuos-peligrosos)
- Publicador: Subsecretaría del Medio Ambiente. Los registros provienen de SIDREP, del Ministerio de Salud.
- Licencia indicada por el catálogo: Creative Commons Attribution. Atribución: Ministerio del Medio Ambiente / RETC, datos.gob.cl.

La API no necesita clave. Se solicitan diez campos y todas las páginas, ordenadas por `_id`. La respuesta conserva el JSON `result.records`. El total se verifica y nunca se acepta una página incompleta como si fuera la base completa. RUT y razones sociales no se solicitan.

La captura del **30 de noviembre de 2026, 21:37, hora de Chile**, contiene 40.329 registros. La limpieza descarta siete filas sin `cantidad_transferencia` y conserva 40.322. Representan 9.616 establecimientos por territorio y 331 comunas. El total válido es **668.157,659 toneladas**. El año de las observaciones es 2025; la fecha de consulta no cambia ese año.

La variable `cantidad_transferencia` describe transferencias declaradas. No equivale necesariamente a toda la generación de residuos del país y no mide exposición, incumplimiento ni daño sanitario.

## 4. Limpieza y métricas

1. `json_normalize` aplana los registros anidados en la respuesta CKAN.
2. Se normalizan espacios y se convierten cantidades, años e identificadores con `pd.to_numeric(errors="coerce")`.
3. Se eliminan nulos en las diez columnas utilizadas. No se reemplazan por ceros.
4. Se descartan años fuera de 2025, identificadores inválidos, cantidades negativas o no finitas y unidades no reconocidas.
5. Se eliminan `_id` repetidos. Los ceros y extremos válidos se conservan.
6. `toneladas` se calcula con NumPy, usando factor 0,001 para kg y 1 para t.
7. `pd.to_datetime` crea `fecha_referencia`, siempre 1 de enero del año observado. No representa la fecha de una transferencia.

Las métricas son: volumen declarado, participación en el total nacional comparable, media por establecimiento con diferencia porcentual frente a Chile y concentración del volumen en la comuna principal. La referencia nacional aplica **los mismos sectores y estados físicos**, manteniendo todo Chile. La diferencia de medias no es un cambio entre años. Cuando el denominador es cero se muestra “Sin base”.

## 5. Interfaz y gráficos

- **Resumen Ejecutivo:** cuatro `st.metric()` y barras interactivas de Plotly.
- **Análisis Detallado:** boxplot de Seaborn con `st.pyplot(fig)`, anillo de Plotly y tabla de comunas.
- **Datos Crudos:** tabla limpia u original y botón de descarga CSV con los filtros aplicados.
- **Metodología:** `st.expander()` con fuente, reglas de limpieza, cálculos, limitaciones y auditoría.

Se incluyen **tres gráficos** porque la rúbrica pide tres aunque el enunciado desarrolla dos. El boxplot agrega primero por establecimiento y territorio. Su opción logarítmica omite ceros solo del gráfico, sin cambiar métricas ni descarga. Los filtros de la barra lateral se aplican a todos los gráficos. Una combinación vacía muestra un mensaje y desactiva la descarga.

## 6. Conexión y respaldo

La descarga completa se cachea una hora mediante `st.cache_data`. “Actualizar desde la fuente” invalida la caché. “Respaldo verificado” permite abrir la captura sin conexión. Si la consulta falla se usa el respaldo con una advertencia visible. Cada origen muestra su fecha. Si ambos fallan, aparece un error claro.

El respaldo incorpora URL, recurso, campos, fecha UTC y SHA-256 de los registros. La huella detecta una modificación accidental; no es una firma de la institución. Si se actualiza el respaldo, también deben recalcularse las conclusiones y capturas del informe.

## 7. Pruebas

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

En el entorno virtual, usa su ejecutable Python como en la sección 1. La suite contiene **15 pruebas**. Verifica números chilenos, unidades, nulos, fechas, denominadores cero, agregación por establecimiento, CSV, paginación, errores, integridad del respaldo y controles reales con `AppTest`. Las pruebas de red simulan respuestas; la captura incluida se descargó de la API real.

Se comprobó además la app en navegador con consulta real y la descarga de Antofagasta: 2.336 filas y 244.592,39 toneladas. Las advertencias de deprecación internas de Seaborn no impiden su funcionamiento con estas versiones.

## 8. Publicar en GitHub y Streamlit Community Cloud

El despliegue ya está realizado en https://dataimpact-residuos-chile.streamlit.app/ con la rama `main`, `app.py` y Python 3.12. Estos pasos permiten reproducirlo en otra cuenta. No necesitas claves de la API chilena.

1. En GitHub, crea un repositorio llamado `data-impact`. Para una entrega que el profesor pueda revisar, un repositorio público es la opción más sencilla.
2. Sube **el contenido** de la carpeta `data_impact`, manteniendo `src`, `data`, `tests` y `.streamlit`. `app.py` y `requirements.txt` deben quedar en la raíz del repositorio. No subas el ZIP como único archivo ni subas `.venv`.
3. Inicia sesión en https://share.streamlit.io/ y conecta ese repositorio.
4. Elige “Create app”, repositorio `data-impact`, rama `main` y archivo principal `app.py`.
5. En “Advanced settings” selecciona **Python 3.12**. No hace falta agregar secretos.
6. Despliega y espera a que termine la instalación. Comprueba las tres pestañas, un filtro y el CSV.
7. Copia la URL real terminada en `.streamlit.app` y la URL del repositorio a `docs/ENTREGA.md`. Actualiza el estado de este README y del informe.
8. Antes de exponer, abre la app. Community Cloud puede suspender aplicaciones inactivas; comprueba que esté despierta en ese momento. El código no puede prometer disponibilidad permanente de un servicio externo.

Si prefieres subir la carpeta `data_impact` entera dentro del repositorio, el archivo principal será `data_impact/app.py`; conserva todas sus subcarpetas.

Documentación oficial del despliegue: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## 9. Informe y presentación

El informe PDF incluye arquitectura, fuente, metodología, capturas y conclusiones. Se aplicó la pauta del docente: Times New Roman 11, interlineado 1,5, índice numerado y citas/referencias APA 7.

Presentación editable de cinco diapositivas: https://chatgpt.com/space/page_5c4ba16e669881918a9b5d241b022a45

El guion y preguntas de defensa están en `docs/GUION_Y_DEFENSA.md`. La presentación incluye notas de un minuto por diapositiva y se puede exportar desde su interfaz.
