# ¿Un plazo corto coincide con tener un solo oferente?

## Plan de análisis

Escrito y publicado el 2026-12-12 **antes** de cruzar las dos variables. El historial de git lo prueba: este archivo se subió sin resultados. Cualquier cambio posterior al plan se anota en "Desviaciones".

Una salvedad: en Caldas ya se conocía cuántos procesos tienen a la vez las alertas de plazo corto y único oferente (293 de 546). La prueba limpia es la del resto del país.

**Pregunta.** Entre procesos parecidos de una misma entidad, ¿los que dan menos horas hábiles para ofertar reciben con más frecuencia una sola oferta? ¿Cambia la respuesta si el plazo se mide mal, desde la publicación más antigua?

**Hipótesis.**
1. A más plazo, menos procesos con un solo oferente.
2. Medido desde la publicación más antigua, el efecto se ve más débil en los procesos de varias fases.

**Datos.** Procesos competitivos de SECOP II de todo el país, adjudicados, incluida la mínima cuantía.

Se excluyen:
- los que no registran oferentes;
- los de menor cuantía sin fila de manifestación de interés, porque su plazo no se puede medir;
- los de plazo de 0 horas hábiles o de más de un año, que se toman como errores de datos.

**Variables.**
- Resultado: un solo oferente (`proveedores_unicos_con` = 1).
- Exposición: logaritmo en base 2 de las horas hábiles entre apertura y cierre. El coeficiente se lee como "cuántos puntos cambia el porcentaje con un solo oferente cuando el plazo se duplica".

**Comparación.** Solo se comparan procesos de la misma entidad, modalidad, año y tercio de valor (terciles del precio base dentro de cada modalidad y año). Es una regresión lineal con efectos fijos por esa celda, con errores agrupados por entidad e intervalos del 95%.

**Qué se reporta, salga lo que salga.**
1. El coeficiente para todos los procesos y por modalidad.
2. En los procesos de varias fases, el mismo coeficiente con las dos formas de medir el plazo.
3. Caldas aparte.
4. Una tabla descriptiva: porcentaje con un solo oferente según el quinto de plazo dentro de cada modalidad.

**Qué no se podrá concluir.** Es una asociación, no una causa. Una entidad puede dar poco plazo porque ya sabe que hay pocos proveedores, o porque la compra es sencilla. Tampoco dice nada sobre la intención de nadie.
