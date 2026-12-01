# Guion de cinco minutos y defensa técnica

Presentación: https://chatgpt.com/space/page_5c4ba16e669881918a9b5d241b022a45

Ensaya con cronómetro. El reparto propone un minuto por diapositiva; la velocidad de habla puede variar. Explica las ideas con tus palabras. Las fuentes son para consulta, no para leerlas en voz alta.

## Diapositiva 1

0:00 a 1:00. Nuestro proyecto se llama DataImpact y es un observatorio de datos ciudadanos. Su pregunta principal es dónde se concentran las transferencias declaradas de residuos peligrosos en Chile. Está pensado para equipos municipales, organizaciones vecinales y estudiantes que necesitan interpretar información pública sin revisar miles de filas. Por ejemplo, una organización puede elegir su región y comuna, observar los sectores que declaran residuos y descargar los registros para preparar una solicitud de información. La aplicación ayuda a decidir dónde empezar una revisión de la gestión territorial. Las cifras corresponden al año 2025. Hablar de mayor volumen no significa afirmar que una comuna tenga mayor exposición de las personas, ni que exista una infracción. Esa distinción es fundamental para comunicar responsablemente los resultados. Fuente: Ministerio del Medio Ambiente, RETC, Generación de residuos peligrosos, https://datosretc.mma.gob.cl/es/dataset/generacion-de-residuos-peligrosos

## Diapositiva 2

1:00 a 2:00. La aplicación consulta la API pública de datos.gob.cl mediante requests.get. El recurso contiene información del Sistema de Declaración y Seguimiento de Residuos Peligrosos, conocido como SIDREP. Descargamos todas las páginas, ordenadas por el identificador de registro, y verificamos que el número recibido coincida con el total de la fuente. En la captura analizada llegaron 40.329 filas. Pandas json_normalize transforma los registros del JSON en una tabla. Después normalizamos espacios y convertimos cantidades y años a números. Eliminamos siete filas con datos necesarios ausentes o no convertibles. Quedaron 40.322 registros válidos. La columna toneladas unifica las unidades y permite comparar volúmenes. También creamos una fecha de referencia anual con pd.to_datetime. Esa fecha representa el año, no el día de una transferencia. Fuente: API https://datos.gob.cl/api/3/action/datastore_search?resource_id=8d893d0f-ae37-459d-be3e-e10d22526a51 ; captura 2026-12-01T00:37:09.374165+00:00; procesamiento propio.

## Diapositiva 3

2:00 a 3:00. La arquitectura separa cuatro responsabilidades. app.py solo organiza la interfaz: muestra controles y llama a las funciones de los otros módulos. api_client.py concentra las peticiones y comprueba la integridad del respaldo. data_processor.py limpia, filtra y calcula las métricas. visualizations.py crea los gráficos. Así podemos revisar una parte sin reescribir toda la aplicación. En el Resumen Ejecutivo aparecen las métricas y barras interactivas de Plotly. El Análisis Detallado recibe el mismo DataFrame filtrado y muestra un boxplot de Seaborn con st.pyplot, además de un tercer gráfico de composición. Datos Crudos permite comparar los valores originales con los procesados y descargar un CSV. La metodología está dentro de st.expander. El boxplot agrupa primero las cantidades por establecimiento y territorio para evitar que cada transferencia se interprete como un establecimiento distinto. Fuente: código del proyecto; documentación https://docs.streamlit.io/ y https://seaborn.pydata.org/generated/seaborn.boxplot.html

## Diapositiva 4

3:00 a 4:00. Los registros válidos suman aproximadamente 668.158 toneladas. Antofagasta reúne el 36,6 por ciento, seguida de la Región Metropolitana con el 26,3 por ciento y Valparaíso con el 12,1 por ciento. En conjunto, esas tres regiones concentran cerca del 75 por ciento del volumen. Por sector, Minería representa el 43,6 por ciento. Calama reúne el 26,7 por ciento del total nacional analizado. Estos resultados permiten elegir una revisión inicial con un criterio explícito: la concentración de toneladas declaradas. No debemos confundir esa concentración con un indicador sanitario o una comparación por habitante. Los datos no incluyen población ni exposición, y cada sector puede tener escalas de operación muy distintas. Por eso la aplicación permite filtrar el sector y mantiene el mismo sector al calcular la referencia nacional. Fuente: procesamiento propio de registros de datos.gob.cl, recurso 8d893d0f-ae37-459d-be3e-e10d22526a51; captura 30 de noviembre de 2026 (Chile).

## Diapositiva 5

4:00 a 5:00. Como ejemplo, un equipo municipal o una organización vecinal puede comenzar revisando los datos de Antofagasta y Calama por su participación en el volumen declarado. Luego puede seleccionar Minería, estudiar la distribución entre establecimientos y descargar los registros para fundamentar una solicitud de antecedentes. La app facilita esa decisión inicial y deja visible su evidencia. Para decidir inversiones o emitir conclusiones sobre riesgos hacen falta otras fuentes, como capacidad de gestión, población y condiciones del territorio. En lo técnico, el proyecto contempla pruebas para conversiones, paginación, filtros, descargas y fallas de conexión. Si la API no responde, la interfaz informa que utiliza un respaldo real. El resultado es una herramienta reproducible que transforma información pública en preguntas concretas y verificables sobre la gestión de residuos. Estado de entrega: implementación, pruebas y publicación en GitHub y Streamlit Community Cloud terminadas. La aplicación pública se verificó el 1 de diciembre de 2026. Fuente: elaboración propia a partir del análisis de la captura y del código.

## Preguntas para practicar

**¿Por qué esta API?** Es pública, chilena, no requiere clave y contiene territorio, sector y cantidades que permiten una decisión cívica concreta.

**¿Qué hace json_normalize?** Convierte los registros JSON en una tabla. La respuesta CKAN guarda las filas dentro de result.records; el método también puede aplanar diccionarios dentro de los registros.

**¿Por qué descartaste siete filas?** Las siete no tenían cantidad_transferencia. No se puede conocer su masa ni sustituirla por cero sin inventar un dato.

**¿Qué hace errors="coerce"?** Convierte un valor ilegible en un nulo que luego queda identificado y se elimina según la regla definida.

**¿Por qué no usar solo df.dropna() sobre toda la API?** Porque campos que la app no utiliza podrían estar vacíos y se perderían registros útiles. Primero se eligen las diez columnas necesarias.

**¿Qué significa la columna toneladas?** Kilogramos multiplicados por 0,001. Si la unidad ya es tonelada, se multiplica por 1. Una unidad desconocida se descarta y se informa.

**¿Qué representa la fecha 1 de enero?** Solo identifica el año 2025 para cumplir la conversión a fecha. La fuente usada no entrega aquí el día exacto de la transferencia.

**¿Cómo verificas que la API no quedó a medias?** Se paginan los registros ordenados por _id, se revisa que el total sea exacto y constante, se rechazan ids repetidos y se exige que la cantidad descargada coincida con el total.

**¿Qué sucede si no hay internet?** La app avisa que usa una captura real incluida en el proyecto. Si el respaldo falla, muestra un error en vez de fabricar datos.

**¿Cómo se calcula la variación de la métrica?** (Media seleccionada / media nacional comparable - 1) × 100. La referencia conserva el mismo sector y estado físico, pero todas las regiones. Es diferencia respecto de una media, no crecimiento interanual.

**¿Qué observa el boxplot?** El total por establecimiento y territorio, no cada transferencia individual. La caja contiene el 50 % central y la línea representa la mediana. Los valores alejados no se eliminan automáticamente.

**¿Cómo reacciona Seaborn a los filtros?** app.py obtiene seleccion mediante filtrar_datos, llama grafico_boxplot(seleccion) y muestra la figura con st.pyplot. Todos los gráficos reciben la misma selección.

**¿Más toneladas significa más riesgo para las personas?** No se puede concluir eso. Faltan exposición, población, composición y condiciones del territorio. La app describe concentración de volumen declarado.

**¿Por qué hay tres gráficos?** La rúbrica menciona tres. Se incluyen barras Plotly, boxplot Seaborn y anillo Plotly para cubrir ese requisito.

**¿Cuántas pruebas hay?** Quince. Incluyen casos de limpieza, cero en denominadores, paginación incompleta, fallas, filtros y descarga. Además se comprobó la descarga real desde el navegador.

**¿Dónde se consulta la aplicación y su código?** La app está en https://dataimpact-residuos-chile.streamlit.app/ y el código en https://github.com/renakillers9-cyber/data-impact. El despliegue usa la rama main, app.py y Python 3.12.

## Demostración sugerida

Aplicación pública: https://dataimpact-residuos-chile.streamlit.app/

1. Abre Resumen Ejecutivo con todas las regiones.
2. Elige Antofagasta: 244.592,39 t y 36,6 % del total comparable.
3. Abre Análisis Detallado y explica el boxplot y los valores extremos.
4. Abre Datos Crudos y descarga el CSV de la selección.
5. Muestra Metodología para justificar las siete exclusiones.

La demostración puede sustituir parte del relato; no la agregues como minutos extra al pitch.

