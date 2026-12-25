# Diseño de proyectos e informes

Aplica primero los requisitos de entrega y las decisiones visuales acordadas. La [base F/G](../templates/proyecto-fg.typ) es un punto de partida para un informe clásico con serif, jerarquía numerada y tablas de líneas horizontales. Ajusta la composición, densidad y paleta a la referencia aprobada. Si la referencia ya está elegida o el usuario delegó esas decisiones, avanza con ella o con tu criterio, según corresponda.

## Proponer e iterar con imágenes

1. Prepara dos direcciones iniciales por defecto. Respeta la cantidad pedida y amplía la tanda si hay varias direcciones que merecen comparación. En cada imagen muestra una portada y una página interior representativa, completas, de frente, a igual escala y con contenido comparable. Usa el título y los datos autorizados. En el interior incluye texto real, dos niveles de título y una tabla o una figura cuando el informe los use.
2. Usa el generador de imágenes disponible para explorar el diseño. Si hace falta precisión tipográfica desde el principio o no hay generador, compón en Typst y exporta las muestras en PNG. Ante referencias múltiples, especifica qué se toma de cada una, por ejemplo, estructura de portada, escala tipográfica, color o tratamiento de tablas. Usa los modelos disponibles y respeta las preferencias que el usuario indique.
3. Muestra las propuestas identificadas y permite elegir una, combinar partes, pedir otra ronda o delegar. En las revisiones, usa las imágenes seleccionadas como referencia, conserva los rasgos preferidos y varía las decisiones aún abiertas. Mantén la escala, el encuadre y un interior comparable entre rondas. Itera con las indicaciones del usuario y espera una elección explícita, una combinación acordada o delegación antes de maquetar el informe completo. Registra la referencia o combinación final por componente, incluida cualquier corrección verbal.

## Trasladar el diseño a Typst

Reconstruye la portada y el interior con texto, títulos y tablas editables. Conserva el Markdown como fuente del contenido y las imágenes de propuesta como referencia de composición. Antes de extender la maquetación, compila y renderiza una portada y una página interior con contenido real de densidad representativa. Si el informe incluye una tabla larga o un anexo denso, prueba también un salto allí.

Compara la muestra compilada a tamaño comparable con lo aprobado. Fíjate en el hueco visible entre un subtítulo y la primera línea, entre párrafos, alrededor de figuras y tablas, y en los cambios de sección. Como referencia para un informe clásico, un cuerpo de 11,25 pt puede tener unos 15 pt entre líneas y unos 12–13 pt de espacio visible entre un subtítulo y su texto. Ajusta esos valores si el documento aprobado pide otra densidad. Da espacio a los bloques con una distribución distinta de páginas cuando lo necesiten. Mantén los títulos, rótulos y notas junto al contenido al que pertenecen.

## Usar la base F/G

La base incluye un cuerpo de 11,25 pt, interlineado adicional de `0.70em` y separación de párrafos de `19pt`. Estos valores son configurables y los de la portada se definen en su propio bloque. Pasa `fuente-cuerpo`, `tam-cuerpo`, `interlineado`, `separacion-parrafos` y `sangria` cuando el diseño acordado lo requiera. Define fondo, tinta y composición por trabajo con `fondo-portada`, `fondo-interior`, `tinta-portada` y `alineacion-portada`, o adapta el bloque de portada en el fuente. Usa `visual-portada` para incorporar una imagen o un logotipo cuando corresponda.

```typst
#show: proyecto-fg.with(
  titulo: "Título del informe",
  asignatura: "Asignatura",
  subtitulo: [Subtítulo aprobado],
  curso: "Curso académico",
  autores: ("Nombre y apellidos",),
  detalle: [Titulación],
)

= Resultados
== Comparación
#tabla-fg(
  (1fr, 2fr, 1fr),
  ([Caso], [Decisión], [Medida]),
  centradas: (2,),
  [Caso A], [Decisión A], [Valor A],
)
```

Introduce solo los campos disponibles. Los encabezados Typst `=` y `==` usan numeración automática. Si los títulos del Markdown ya incluyen su número, desactiva la numeración automática en el fuente. Usa `titulo-portada: [Primera línea#linebreak() Segunda línea]` para controlar su corte. Si el informe necesita un índice separado o prescinde del índice, pasa `indice: false` y añade `#outline(depth: 1)` al cuerpo cuando corresponda.

`tabla-fg` recibe los anchos, los encabezados y las celdas por filas. Repite la cabecera entre páginas y usa reglas horizontales. `centradas` admite índices de columna desde cero.
