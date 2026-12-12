# Metodología y calidad de datos

## Separación de ediciones
El dataset histórico derivado se conserva de forma privada para evaluación descriptiva controlada. La distribución profesional contiene únicamente código, perfiles ficticios, capturas y documentación. No se autoriza redistribuir el dataset privado con esta entrega.

El estudio toma como referencia Pappalardo et al. (2019), [Scientific Data 6, 236](https://doi.org/10.1038/s41597-019-0247-7). La edición privada contiene los identificadores y hashes de las fuentes declaradas y del derivado. El catálogo de la National Library of Medicine identifica, entre otros, los conjuntos Figshare de [eventos](https://datasetcatalog.nlm.nih.gov/dataset?q=0002635763), [jugadores](https://datasetcatalog.nlm.nih.gov/dataset?q=0002508566) y [equipos](https://datasetcatalog.nlm.nih.gov/dataset?q=0002508563) como CC BY 4.0. Esto no acredita por sí solo la correspondencia de todos los archivos originales con el derivado disponible; la distribución nominal queda fuera de la autorización actual.

## Controles aplicados
| Control | Resultado histórico |
|---|---:|
| Eventos de entrada | 3.071.395 |
| Eventos aceptados | 2.832.753 |
| Eventos excluidos | 238.642 (7,77 %) |
| Eventos excluidos sin asignación a perfil | 226.039 |
| Discrepancias de reconciliación de marcador | 10 |

Las convenciones de atribución de autogoles y asistencias son provisionales. No se imputan minutos: OD003 utiliza conteos, actividad por 100 eventos aceptados y ratios con denominadores válidos. Los diez casos de reconciliación no deben interpretarse como una certificación de los marcadores completos; se mantienen como salvedad técnica del estudio.

## Modelos
M1 mantiene el contrato histórico. M2–M4 utilizan 13 variables con cohortes de entrenamiento y holdout diferenciadas; los porcentajes de coincidencia Top 10 describen sensibilidad, no precisión de scouting. M8, M14 y M16 se muestran con entradas ficticias. M11–M13 no se presentan como modelos predictivos o económicos entrenados.

La evidencia de 240 métodos canónicos aceptados corresponde al proyecto de desarrollo y no constituye una certificación exhaustiva de la aplicación distribuida.
