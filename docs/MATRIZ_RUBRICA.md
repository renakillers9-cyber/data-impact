# Correspondencia con la pauta

| Requisito | Evidencia | Estado |
| --- | --- | --- |
| API de datos.gob.cl y `requests.get` | `src/api_client.py`, consulta real verificada | Hecho |
| Aplanamiento JSON | `json_normalize(result.records)` en `src/data_processor.py` | Hecho |
| Eliminar nulos | `dropna(subset=FIELDS)` y auditoría visible | Hecho |
| Conversión de texto a número y fecha | `pd.to_numeric` y `pd.to_datetime` | Hecho |
| Columna calculada | `toneladas`, NumPy y factor de unidades | Hecho |
| Arquitectura modular y código comentado | `app.py`, `/src/`, docstrings y comentarios | Hecho |
| `.gitignore` y dependencias | Archivos incluidos, versiones probadas | Hecho |
| Tres pestañas con nombres solicitados | `st.tabs()` | Hecho |
| Metodología oculta | `st.expander()` | Hecho |
| Filtros que actualizan todos los gráficos | Región, comuna, sector y estado físico | Hecho |
| Plotly interactivo en Resumen | Barras por región | Hecho |
| Seaborn dinámico y `st.pyplot` | Boxplot por establecimiento en Análisis | Hecho |
| Tercer gráfico mencionado en la rúbrica | Anillo de composición por estado físico | Hecho |
| Métricas de impacto | Participación, diferencia de medias y concentración comunal | Hecho |
| Tabla y descarga | CSV original o limpio con filtros | Hecho |
| GitHub y URL Streamlit Community Cloud | Repositorio y aplicación publicados; enlaces en `ENTREGA.md` | Hecho |
| Informe Times New Roman 11, 1,5, índice y APA 7 | `Informe_DataImpact.pdf` | Hecho |
| Cohorte, utilidad y librerías justificadas | Informe, secciones 1 a 3 | Hecho |
| Capturas, limpieza y conclusiones con datos | Informe, secciones 2, 4 y 5 | Hecho |
| Pitch de cinco diapositivas y cinco minutos | Presentación editable y guion | Preparado |
| Defensa y expresión oral individual | Preguntas de práctica en el guion | Requiere exposición del estudiante |

La sección técnica desarrolla dos gráficos, pero el criterio 1.4 menciona tres. Se implementaron tres para atender ambos textos. La disponibilidad permanente de un servicio gratuito externo no se puede garantizar con código local.
