**DataImpact: observatorio ciudadano de transferencias
de residuos peligrosos en Chile**

Renato Gonzalez

Taller de Programación II

Solemne 3

30 de noviembre de 2026

Año de los datos analizados: 2025

Informe de arquitectura, metodología y resultados


---


## Índice

| Sección | Página |
| --- | --- |
| 1. Problema, usuarios y fuente de datos | 3 |
| 2. Metodología y calidad de los datos | 4 |
| 3. Arquitectura y justificación de librerías | 5 |
| 4. Interfaz de la aplicación | 6 |
| 4.1. Resumen Ejecutivo | 6 |
| 4.2. Análisis Detallado | 7 |
| 4.3. Datos Crudos y descarga | 8 |
| 5. Resultados y conclusiones | 9 |
| 6. Validación y despliegue | 10 |
| 7. Referencias | 11 |

### Resumen

DataImpact transforma registros públicos de transferencias de residuos peligrosos en una aplicación de consulta territorial. El análisis utiliza el recurso de 2025 disponible en la API de datos.gob.cl. La descarga completa contiene 40.329 filas y la limpieza conserva 40.322, correspondientes a 668.157,659 toneladas. La aplicación ofrece filtros compartidos, tres gráficos, métricas comparables y descarga de la selección. La evidencia permite identificar concentraciones de volumen para orientar revisiones y solicitudes de información. No permite inferir exposición de las personas ni incumplimientos. El proyecto está implementado, probado y publicado en GitHub; la publicación de la aplicación en Streamlit Community Cloud sigue pendiente de acceso a la cuenta.

*Palabras clave:* datos abiertos, residuos peligrosos, Streamlit, análisis territorial.


---


## 1. Problema, usuarios y fuente de datos

### 1.1. Problema y utilidad cívica

Los registros públicos contienen numerosas filas que dificultan identificar rápidamente dónde se concentra el volumen declarado. El objetivo es permitir que una persona consulte su territorio, compare sectores y descargue los registros que respaldan una decisión inicial de revisión de la gestión de residuos.

La cohorte principal corresponde a equipos municipales, organizaciones vecinales y estudiantes que trabajan con información ambiental. Un equipo municipal puede priorizar un territorio para solicitar antecedentes sobre capacidad de gestión. Una organización puede preparar una consulta fundamentada. La aplicación describe cantidades y su distribución, sin atribuir automáticamente riesgo o responsabilidad.

### 1.2. Fuente seleccionada

Se utiliza el recurso *Generación de residuos peligrosos 2025*, publicado por la Subsecretaría del Medio Ambiente y disponible en datos.gob.cl. La descripción del RETC identifica al Sistema de Declaración y Seguimiento de Residuos Peligrosos (SIDREP), del Ministerio de Salud, como origen de la información de transferencias (Ministerio del Medio Ambiente [MMA], s. f.).

La variable analizada es cantidad_transferencia. Por ello, el informe se refiere a transferencias declaradas, aunque el nombre del conjunto mencione generación. Los registros no constituyen necesariamente un censo de todos los residuos ni una medición de exposición.

**URL de la API:**
[https://datos.gob.cl/api/3/action/datastore_search](https://datos.gob.cl/api/3/action/datastore_search)

**Identificador del recurso:**
8d893d0f-ae37-459d-be3e-e10d22526a51

La consulta solicita diez campos, sin RUT ni razones sociales. El catálogo informa licencia Creative Commons Attribution. Se atribuyen los datos al MMA/RETC y a datos.gob.cl. La captura de análisis se obtuvo el 30 de noviembre de 2026 a las 21:37, hora de Chile. La fecha de consulta es distinta del año 2025 al que corresponden los datos.


---


## 2. Metodología y calidad de los datos

El cliente consulta la API DataStore (CKAN, s. f.) y pagina con un máximo de 10.000 filas por solicitud, ordenadas por _id. Verifica respuesta HTTP, éxito de CKAN, esquema, total exacto y ausencia de identificadores repetidos. La captura se completó en cinco páginas. Si una descarga queda incompleta, la app no la presenta como el total nacional.

El procesamiento aplica json_normalize a result.records. Esta función convierte estructuras JSON en datos tabulares y admite el aplanamiento de diccionarios anidados (pandas, s. f.). Luego normaliza espacios y convierte cantidades, años e identificadores con pd.to_numeric. Las conversiones inválidas pasan a nulos.

Se aplica dropna a las diez columnas necesarias. También se descartan años fuera de 2025, cantidades negativas o no finitas, unidades desconocidas e identificadores inválidos. Se eliminan duplicados por _id. Se conservan ceros y valores extremos válidos. En la captura, las siete exclusiones se deben específicamente a una cantidad de transferencia ausente.

**Tabla 1**
*Balance de la limpieza de la captura*

| Concepto | Filas |
| --- | --- |
| Recibidas desde la API | 40.329 |
| Sin cantidad_transferencia | 7 |
| Otras causas de exclusión | 0 |
| Registros válidos | 40.322 |

*Nota.* Elaboración propia. No se conoce la masa correspondiente a las siete filas excluidas, por lo que no se reemplaza por cero.

### 2.1. Columnas calculadas y procedencia

La columna toneladas se obtiene multiplicando la cantidad por el factor de la unidad: 0,001 para kg y 1 para toneladas. La captura válida usa kg. NumPy ejecuta la operación vectorizada. pd.to_datetime crea fecha_referencia con el 1 de enero de 2025; esta fecha identifica el año y no representa el día de una transferencia.

El respaldo comprimido conserva las filas originales seleccionadas y registra URL, recurso, campos, fecha UTC y una huella SHA-256. La app verifica esa huella antes de usarlo. Su propósito es detectar cambios accidentales, no certificar los datos mediante una firma de la institución.


---


## 3. Arquitectura y justificación de librerías

El flujo comienza en api_client.py, continúa con la limpieza y los filtros de data_processor.py y entrega el mismo DataFrame seleccionado a visualizations.py. app.py presenta los resultados. Esta separación permite probar cada responsabilidad y mantiene las peticiones de red fuera de la interfaz.

**Tabla 2**
*Responsabilidades de los módulos*

| Archivo | Responsabilidad |
| --- | --- |
| app.py | Interfaz, pestañas, controles y llamadas a funciones. |
| src/api_client.py | HTTP, paginación, respaldo e integridad. |
| src/data_processor.py | Limpieza, agregaciones, métricas y exportación. |
| src/visualizations.py | Funciones de los tres gráficos. |
| src/config.py | URL, recurso, año y campos de la fuente. |

**Tabla 3**
*Librerías y motivos de uso*

| Librería | Versión | Uso en el proyecto |
| --- | --- | --- |
| Streamlit | 1.52.2 | Interfaz, caché, métricas y descarga. |
| Requests | 2.32.5 | Peticiones GET con timeout y validación. |
| Pandas | 2.2.3 | Aplanar JSON, limpiar, filtrar y agrupar. |
| NumPy | 2.3.5 | Conversión vectorizada y valores finitos. |
| Plotly | 6.5.0 | Barras y composición interactivas. |
| Seaborn | 0.13.2 | Distribución estadística con boxplot. |
| Matplotlib | 3.10.8 | Figura de Seaborn y gestión de memoria. |

Las versiones se probaron con Python 3.12. La interfaz sigue la documentación de Streamlit (Snowflake, s. f.-b). El boxplot usa Seaborn y Matplotlib (Seaborn, s. f.; Matplotlib Development Team, s. f.). Requests, NumPy y Plotly sustentan HTTP, cálculos y gráficos interactivos (Requests, s. f.; NumPy Developers, s. f.; Plotly, s. f.).


---


## 4. Interfaz de la aplicación

### 4.1. Resumen Ejecutivo

La primera pestaña presenta cuatro métricas y barras interactivas de Plotly. La barra lateral filtra región, comuna, sector y estado físico. Al cambiar la región se restablece la selección de comuna. La fecha de consulta y el origen efectivo permanecen visibles.

**Figura 1**
*Resumen Ejecutivo con el filtro regional aplicado*

*Nota.* Captura de la aplicación ejecutada localmente con datos reales. Filtro: región de Antofagasta; todos los sectores y estados físicos. Elaboración propia.

Para Antofagasta se observan 244.592,39 toneladas, equivalentes al 36,6 % del total nacional comparable. La media es 519,3 toneladas por establecimiento reportante y Calama concentra el 73,0 % del volumen regional. La referencia nacional mantiene los mismos sectores y estados físicos. Una diferencia positiva de la media no se colorea como un resultado favorable o desfavorable.


---


## 4.2. Análisis Detallado

El gráfico estadístico usa Seaborn y se presenta mediante st.pyplot(fig). Antes de dibujarlo se suman las transferencias de cada establecimiento en su territorio. La observación del boxplot es, por tanto, un establecimiento reportante y no una transferencia individual.

**Figura 2**
*Distribución por establecimiento en Antofagasta*

*Nota.* Captura de la aplicación ejecutada localmente con datos reales. Filtro: región de Antofagasta; todos los sectores y estados físicos. Elaboración propia.

La caja representa el 50 % central y la línea interior representa la mediana. La opción logarítmica permite apreciar volúmenes con órdenes de magnitud distintos y omite ceros únicamente en ese gráfico. Los valores extremos se conservan porque podrían corresponder a grandes generadores. La pestaña incluye además un anillo de composición por estado físico y una tabla de comunas.

Se implementaron tres gráficos en total para cubrir la rúbrica, que menciona tres aunque el desarrollo del enunciado describa dos. Todos reciben los datos de la misma selección.


---


## 4.3. Datos Crudos y descarga

La tercera pestaña permite alternar entre la tabla limpia y los valores originales de la API de las filas válidas seleccionadas. El botón descarga un CSV con UTF-8, separador punto y coma y coma decimal en columnas numéricas. La selección vacía muestra un mensaje y desactiva la descarga.

**Figura 3**
*Tabla filtrada y botón de descarga de la selección*

*Nota.* Captura de la aplicación ejecutada localmente con datos reales. Filtro: región de Antofagasta; todos los sectores y estados físicos. Elaboración propia.

La descarga de Antofagasta se comprobó desde el navegador y luego se leyó de nuevo: contiene 2.336 filas y suma 244.592,39 toneladas. El archivo conserva las columnas calculadas al seleccionar Datos limpios. La vista original conserva los valores de origen sin esas columnas adicionales.

El apartado Metodología usa st.expander para mantener disponible la fuente, las reglas de limpieza, las fórmulas y la auditoría sin ocupar permanentemente la pantalla. La actualización invalida la caché de una hora. Ante una falla de la API, la app informa que está usando una captura verificada.


---


## 5. Resultados y conclusiones

Los resultados corresponden a la captura completa, sin filtros. Los 40.322 registros válidos suman 668.157,659 toneladas y abarcan 9.616 establecimientos por territorio y 331 comunas. Todos los porcentajes de esta sección usan ese volumen como denominador, salvo indicación contraria.

**Tabla 4**
*Tres regiones con mayor volumen declarado*

| Región | Toneladas | Participación |
| --- | --- | --- |
| Antofagasta | 244.592,39 | 36,61 % |
| Metropolitana de Santiago | 175.827,43 | 26,32 % |
| Valparaíso | 80.938,98 | 12,11 % |

*Nota.* Elaboración propia a partir de la API de datos.gob.cl. Los porcentajes están redondeados.

### 5.1. Hallazgos interpretables

Antofagasta, la Región Metropolitana y Valparaíso reúnen el 75,04 % del volumen analizado. Esta concentración permite elegir territorios donde comenzar una revisión documental de la gestión de residuos. No demuestra por sí sola diferencias de riesgo.

El sector Minería aporta 291.105,672 toneladas, equivalentes al 43,57 %. Calama registra 178.629,821 toneladas, el 26,73 % del total nacional analizado. Ambas observaciones justifican explorar el cruce entre territorio y sector antes de formular solicitudes de antecedentes.

Los residuos sólidos suman 428.096,597 toneladas, el 64,07 %. Esta composición puede orientar preguntas sobre la infraestructura requerida, pero la aplicación no dispone de capacidad instalada ni identifica por sí sola necesidades de inversión.

### 5.2. Conclusión y límites

DataImpact muestra la concentración del volumen declarado y permite descargar su evidencia. Para decidir inversiones o evaluar impacto sobre las personas se requieren datos de población, composición, exposición y capacidad de gestión. La ausencia de registros no equivale a ausencia de residuos. El análisis de un solo año no permite concluir tendencias temporales ni causalidad.


---


## 6. Validación y despliegue

### 6.1. Pruebas realizadas

La suite automatizada contiene 15 pruebas y se ejecutó correctamente con Python 3.12. Incluye conversiones numéricas, unidades, fechas, nulos, duplicados, casos de denominador cero, agrupación por establecimiento, lectura del CSV, paginación completa, rechazo de descargas incompletas, falla de red e integridad del respaldo. AppTest comprueba pestañas, filtros, restablecimiento de comuna y selecciones sin datos.

También se consultó la API real y se revisaron en el navegador el resumen, el boxplot, la composición, la tabla y la descarga. El archivo descargado mantuvo la selección y el total esperado. Las pruebas automatizadas de red usan respuestas simuladas para que los resultados no dependan de la disponibilidad externa.

### 6.2. Preparación de GitHub y Streamlit Community Cloud

El proyecto incluye app.py, la carpeta src, requirements.txt y .gitignore, además de la captura verificable y la documentación. Streamlit Community Cloud permite seleccionar un repositorio GitHub, su rama y el archivo principal de la aplicación; en la configuración avanzada se elige la versión de Python (Snowflake, s. f.-a).

La configuración prevista es repositorio data-impact, rama main, archivo principal app.py en la raíz y Python 3.12. No se requieren secretos para consultar la API seleccionada. Si la carpeta completa se sube como subcarpeta, el archivo principal pasa a ser data_impact/app.py. El README detalla los pasos de instalación y publicación.

### 6.3. Estado real de la entrega

**El repositorio está publicado y sus archivos se verificaron contra la versión probada. El despliegue en Streamlit Community Cloud sigue pendiente de acceso y autorización.** Repositorio: [https://github.com/renakillers9-cyber/data-impact](https://github.com/renakillers9-cyber/data-impact). Todavía no hay una URL pública de la aplicación verificada.

Antes de entregar al docente se deben publicar ambos recursos, verificar los controles en la URL final y actualizar este estado con los enlaces reales. La vista previa local y el ZIP no reemplazan el requisito de despliegue. También se debe abrir la app antes de la exposición para comprobar que el servicio esté activo. La defensa individual requiere ensayo y presentación del estudiante.


---


## 7. Referencias

CKAN. (s. f.). *DataStore extension*. https://docs.ckan.org/en/latest/maintaining/datastore.html

Matplotlib Development Team. (s. f.). *Matplotlib documentation*. https://matplotlib.org/stable/

Ministerio del Medio Ambiente. (s. f.). *Generación de residuos peligrosos* [Conjunto de datos]. Registro de Emisiones y Transferencias de Contaminantes. Recuperado el 30 de noviembre de 2026, de https://datosretc.mma.gob.cl/es/dataset/generacion-de-residuos-peligrosos

NumPy Developers. (s. f.). *NumPy reference*. https://numpy.org/doc/stable/reference/

pandas. (s. f.). *pandas.json_normalize*. https://pandas.pydata.org/docs/reference/api/pandas.json_normalize.html

Plotly. (s. f.). *Plotly Python graphing library*. https://plotly.com/python/

Requests. (s. f.). *Requests: HTTP for humans*. https://requests.readthedocs.io/en/latest/

Seaborn. (s. f.). *seaborn.boxplot*. https://seaborn.pydata.org/generated/seaborn.boxplot.html

Snowflake. (s. f.-a). *Deploy your app on Community Cloud*. Streamlit Docs. https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

Snowflake. (s. f.-b). *Streamlit documentation*. https://docs.streamlit.io/