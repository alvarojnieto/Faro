# Estado del arte

Revisión del 2026-12-12. Responde una pregunta: ¿qué existe ya y qué aporta Faro?

**Respuesta corta.** Marcar riesgo en SECOP no es nuevo, y explicar cada alerta tampoco. Lo que no encontré es un trabajo que verifique si las señales de plazo miden lo que dicen medir. Faro lo hizo con 6.640 procesos ([estudio](estudio/README.md)), y ahí está su aporte.

Es una búsqueda inicial, no una revisión sistemática: "no encontré" no significa "no existe". La última columna de la tabla dice cuánto se leyó de cada fuente.

## Qué existe en Colombia

| Trabajo | Datos | Qué marca y cómo | Lectura |
|---|---|---|---|
| Zuleta y Caro (2020), BID y Fedesarrollo [1] | SECOP, ene. 2014 a abr. 2019, todo el país | Analiza las alertas del índice de riesgo calculado con la metodología del IMCO: contratación directa, régimen especial, calidad del registro | Partes del texto |
| Gallego, Rivero y Martínez (2021) [2] | Más de 2 millones de contratos | Aprendizaje automático para predecir investigaciones, incumplimientos e ineficiencias | Solo resumen |
| Villa Pedroza (2022), U. Internacional de Andalucía [3] | 1.401 contratos de obra por licitación, 66 con adición | Clasifica si habrá adición de valor (Random Forest, SMOTE) | Partes del texto |
| Rodríguez (2022), U. del Rosario [4] | Contratos de Bogotá | Predice adiciones o prórrogas (CatBoost) y explica el modelo con SHAP. Tiene código público | Solo la nota de la universidad |
| **VigIA**: Salazar, Pérez y Gallego (2024) [5] | 87.027 contratos de Bogotá en SECOP II | Modelos de sobrecostos y retrasos, más un índice de irregularidades (IRIC) que incluye único oferente, proveedor con muchos contratos y plazo extremo. Hecho para la Veeduría Distrital, con datos públicos en Zenodo | Partes del texto |
| Umbarila (2024), U. Libre [6] | SECOP II, Bogotá | Gradient Boosting para adiciones, proveedor conocido y proveedor sancionado | Partes del texto |
| Mojica (2025), Uniandes, DT 120 [7] | Contratos departamentales de alimentación escolar en SECOP II | Agrupamiento no supervisado y análisis de los sesgos de los datos | Partes del texto |
| Lara Moreno, Javeriana Cali [8] | Contratistas de La Guajira | Clasifica contratistas con antecedentes en noticias de corrupción | Partes del texto |
| **PILLAO** (2026) [9] | SECOP II, todo el país | Plataforma privada con reglas fijas por contrato y por entidad. Publica el umbral, las exclusiones y los límites de cada una | Metodología |

### El antecedente en Caldas

Cruz Reina (2022), tesis de la UNAL Manizales [10], estudia el mismo departamento, pero otra cosa. Cuenta 65.537 contratos de Caldas en SECOP entre 2018 y 2021 (p. 91) y lee las **matrices de riesgo** que las propias entidades publicaron en una muestra de 398 contratos. De 1.080 riesgos escritos allí, clasifica 107 como posibles riesgos de corrupción, en 59 contratos (p. 112).

Es decir, analiza lo que las entidades declaran como riesgo, no cómo se comportaron los procesos. Faro hace lo segundo, así que los dos trabajos se complementan. Hay que citarla y leerla completa; dirigió la tesis el profesor Francisco Javier Valencia Duque.

## Qué existe afuera

- **Fazekas y Kocsis (2020)** [11] usan el único oferente y un índice de banderas rojas con 2,8 millones de contratos de 28 países europeos. Es el respaldo académico de `unico_oferente`.
- **Open Contracting Partnership** publicó una guía con 73 banderas rojas [12] y Cardinal, una herramienta libre que calcula algunas, entre ellas el plazo corto [13]. No encontré un uso de Cardinal con datos de Colombia.
- **Medina-Hernández, Kertész y Fazekas (2025)** [14] trabajan con contratos de México y empresas sancionadas. Usan aprendizaje con casos positivos y sin etiqueta, porque nunca hay contratos confirmados como limpios. Es el método que mejor encaja con el principio 5 de Faro (entrenar solo con casos juzgados).

## Comparación con los dos más cercanos

| | Faro | VigIA | PILLAO |
|---|---|---|---|
| Cobertura | Caldas | Bogotá | Todo el país |
| Explica cada alerta | Sí | Índice por componentes | Sí |
| Plazo corto, unidad | Horas hábiles, sin festivos | Días | Días calendario |
| Plazo corto, modalidades | Todas las competitivas | Todas | Licitación, selección abreviada y concurso de méritos; **excluye mínima cuantía** |
| Revisión contra el registro | 40 procesos, publicados uno por uno | No encontré una revisión manual en el artículo | 147 casos; anuncia la tabla de precisión, aún sin publicar |
| Código abierto | Sí | Datos y artefactos en Zenodo | No encontré código público |
| Agrupa por código de entidad y no por NIT | Sí | No revisado | Sí |

## Dónde puede aportar Faro

**1. El plazo para ofertar se mide mal en procesos con varias fases, y se puede corregir.** VigIA, cuando un proceso tiene varias fechas de publicación, toma la más antigua (p. 7). Esa fecha es la del proyecto de pliego: frente a la carga de la resolución de apertura acierta el 0,1% de las veces en Caldas y el 0,2% en otros 33 departamentos. Faro propone una medida que acierta el 91,0% y el 83,3%, con datos abiertos y sin abrir la página de cada proceso. En Bogotá, que es lo que analiza VigIA, la mediana del plazo pasa de 25,7 a 11,4 días. Detalle y límites en el [estudio](estudio/README.md). No se volvió a calcular el índice de VigIA con la medida corregida, así que no se sabe cuánto cambiarían sus resultados.

**2. Medir en días esconde los plazos cortos de mínima cuantía.** Cuando se hizo esta comparación, `plazo_corto` solo medía procesos de una fase y marcaba 411, todos de mínima cuantía:

- La regla de plazos de PILLAO no los mira, porque excluye esa modalidad.
- La regla de VigIA marca como extremadamente corto un plazo de cero días. Solo 24 de los 411 duran menos de 24 horas, y ninguno abre y cierra en la misma fecha.
- La mediana de los 411 es de 37,6 horas corridas: en el calendario parece un día y medio, pero deja más o menos una jornada hábil.

La exclusión de PILLAO tiene una razón válida: en mínima cuantía el plazo corto es legal. Faro tampoco dice que sea ilegal, sino que se concentra: 158 de los 411 son de La Dorada.

**3. Precisión publicada y repetible.** Mojica revisó una muestra del 15% de los contratos de riesgo "Muy Alta" y el 58,62% tenía inconsistencias con los documentos o no se pudo verificar (p. 36). Eso muestra por qué hay que revisar antes de publicar. Faro ya publica sus muestras y puede regenerarlas.

## Qué no puede presentarse como aporte

- Las alertas explicadas con reglas públicas: PILLAO ya lo hace, con más reglas y para todo el país.
- El único oferente y el ganador recurrente: están en VigIA, en PILLAO y en la literatura internacional.
- Predecir adiciones con aprendizaje automático: hay al menos cuatro trabajos colombianos.

## Debilidades de Faro que un jurado va a señalar

- **La referencia sale de la misma plataforma.** El plazo se validó contra otro dato de SECOP, no contra una fuente externa. La revisión a mano son solo 40 procesos.
- **Se validó la medición, no el riesgo.** Las revisiones dicen que el dato es correcto, no que la alerta anticipe un problema.
- **Un solo revisor.** Conviene que otra persona revise los mismos casos sin ver el resultado anterior.

## Pregunta de investigación propuesta

> ¿Qué tan bien miden los datos abiertos de SECOP II el plazo real para presentar ofertas, y cómo cambian las conclusiones sobre competencia cuando se mide bien?

Las dos mitades tienen una respuesta inicial. La fecha más antigua casi nunca es la apertura, pero al corregirla la relación general entre plazo y único oferente **no cambia**: con cualquiera de las dos medidas, más plazo va con menos procesos de un solo oferente. Lo que cambia es a qué procesos se señala: casi la mitad de los más cortos son otros ([estudio](estudio/competencia.md)). Las ampliaciones del plazo explican solo una parte de la relación. Falta probar si hay causa y efecto. Se puede responder con datos públicos, no acusa a nadie y sirve a quienes ya usan esa señal.

## Pendiente por leer

- Completos: Gallego y otros (2021), la tesis de Rodríguez y la de Cruz Reina (de esta solo se leyeron partes). El repositorio del Rosario bloquea la descarga automática; hay que bajarlos a mano.
- García Fuentes (2026), U. del Rosario: modelos con más de 489.000 contratos de SECOP. Solo apareció en los resultados de búsqueda.
- El modelo de la Contraloría con la Universidad de Antioquia (2025), mencionado en prensa [15].

## Fuentes

1. Zuleta, M. M. y Caro, C. A. (2020). *Mirada a las alertas del índice de riesgo de corrupción del sistema de compra público colombiano*. [PDF](https://imco.org.mx/wp-content/uploads/2020/05/Zuleta_Caro_Alertas-Compra-Pública_Fedesarrollo.pdf)
2. Gallego, J., Rivero, G. y Martínez, J. (2021). Preventing rather than punishing. *International Journal of Forecasting*, 37(1), 360-377. [Ficha](https://econpapers.repec.org/RePEc:eee:intfor:v:37:y:2021:i:1:p:360-377)
3. Villa Pedroza, F. I. (2022). *Métodos de aprendizaje automático para clasificación de riesgo de corrupción por adición en contratación de obras públicas mediante licitación*. [PDF](https://dspace.unia.es/bitstream/handle/10334/6558/1218_Villa.pdf?sequence=1)
4. Rodríguez, S. *¿Podemos predecir la ineficiencia en la contratación pública?* [Nota](https://urosario.edu.co/en/node/71961), [tesis](https://repository.urosario.edu.co/handle/10336/30915), [código](https://github.com/SantiagoRodriguezArevalo/BogotaProcurement)
5. Salazar, A., Pérez, J. F. y Gallego, J. (2024). VigIA: prioritizing public procurement oversight with machine learning models and risk indices. *Data & Policy*, 6, e75. [DOI](https://doi.org/10.1017/dap.2024.83), [datos](https://zenodo.org/records/10699508)
6. Umbarila Suárez, M. F. (2024). Predicción del riesgo de corrupción en los procesos de contratación pública. Facultad de Ingeniería, Universidad Libre, vol. 14, n.º 24, 61-70. [PDF](https://revistas.unilibre.edu.co/index.php/inge_libre/article/download/12087/12270/40924)
7. Mojica Muñoz, K. S. (2025). *Sesgo de datos en aplicaciones de aprendizaje automático*. Documento de Trabajo 120, Universidad de los Andes. [PDF](https://gobierno.uniandes.edu.co/wp-content/uploads/DT_120.pdf)
8. Lara Moreno, N. J. *Identificación de contratistas del Departamento de La Guajira relacionados con publicaciones de corrupción*. [PDF](https://vitela.javerianacali.edu.co/server/api/core/bitstreams/c84f74af-b191-4ea3-8b7d-22b7a80a07e5/content)
9. PILLAO. *Metodología*, consultada el 2026-12-12. [Página](https://www.pillao.co/metodologia)
10. Cruz Reina, D. A. (2022). *La corrupción en la contratación pública desde la perspectiva de riesgos. Caso Departamento de Caldas*. Universidad Nacional de Colombia, sede Manizales. [PDF](https://bffrepositorio.unal.edu.co/server/api/core/bitstreams/9b6780a1-1249-48a0-8d4b-974e965e5b8c/content)
11. Fazekas, M. y Kocsis, G. (2020). Uncovering high-level corruption. *British Journal of Political Science*, 50(1), 155-164. [DOI](https://doi.org/10.1017/S0007123417000461)
12. Open Contracting Partnership (2024). *Red flags in public procurement*. [PDF](https://open-contracting.org/wp-content/uploads/2024/12/OCP2024-RedFlagProcurement-1.pdf)
13. Open Contracting Partnership (2024). *Cardinal*. [Nota](https://www.open-contracting.org/2024/06/12/cardinal-an-open-source-library-to-calculate-public-procurement-red-flags/)
14. Medina-Hernández, M., Kertész, J. y Fazekas, M. (2025). Learning from sanctioned government suppliers. [arXiv:2512.19491](https://arxiv.org/abs/2512.19491)
15. Impacto TIC (2026). *Herramientas de IA y datos abiertos para auditar la contratación en Colombia*. [Artículo](https://impactotic.co/inteligencia-artificial/auditoria-ciudadana-contratacion-publica-colombia-ia/)
