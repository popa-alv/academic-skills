#let academic(body, mode: "A", title: "", subtitle: "", author: "", date: "", lang: "es", centro: "", tema: "") = {
  let formal = mode == "B"
  let landscape = mode == "C"
  set document(title: title, author: author)
  set page(
    paper: "a4",
    margin: if landscape { 2cm } else { 2.5cm },
    flipped: landscape,
    numbering: "1",
  )
  set page(footer: [
    #line(length: 100%, stroke: 0.4pt + rgb("bec6c7"))
    #v(-5pt)
    #text(size: 9pt, font: "Libertinus Serif", fill: rgb("535e63"))[
      #subtitle #h(1fr) #if centro != "" { [#centro #h(10pt) / #h(10pt)] }
      #context counter(page).display("01")
    ]
  ]) if mode == "A"
  set text(
    lang: lang,
    font: if formal { "Times New Roman" } else { "Libertinus Serif" },
    size: if formal { 12pt } else { 11pt },
  )
  set par(
    justify: true,
    leading: if formal { 0.45em } else { 0.65em },
    first-line-indent: if formal { (amount: 1cm, all: true) } else { 0pt },
    spacing: if formal { 0.45em } else { 0.8em },
  )
  show: it => if mode == "A" { text(fill: rgb("202528"), it) } else { it }
  set heading(numbering: if mode == "A" { none } else { "1." })
  set table(inset: 6pt, stroke: (x: none, y: 0.4pt + luma(185)))
  if mode == "A" and title != "" {
    align(center)[
      #if subtitle != "" {
        text(size: 8.6pt, tracking: 1pt, weight: "semibold", fill: rgb("53616a"), upper(subtitle))
        v(2pt)
      }
      #text(22pt, weight: "bold", title)
      #if tema != "" { v(1pt); text(11pt, style: "italic", tema) }
      #if author != "" { parbreak(); author }
      #if date != "" { parbreak(); text(10pt, date) }
    ]
    v(7pt)
  } else if title != "" {
    align(center)[
      #text(if formal { 16pt } else { 20pt }, weight: "bold", title)
      #if subtitle != "" { parbreak(); text(12pt, weight: "semibold", subtitle) }
      #if author != "" { parbreak(); author }
      #if date != "" { parbreak(); text(10pt, date) }
    ]
    if formal {
      v(0.3em)
      line(length: 100%, stroke: 0.5pt)
      v(0.6em)
    } else {
      v(1em)
    }
  }
  body
}

// B1 · A clásica, aprobada para ejercicios.
#let theory(body, title: "Fundamento teórico.") = block(
  width: 100%, inset: (x: 12pt, y: 9pt), radius: 3pt,
  stroke: 0.45pt + rgb("d9dfe2"), fill: rgb("f8f9fa"), above: 13pt,
)[
  #set text(10.5pt)
  #text(fill: rgb("53616a"), weight: "bold", title) #body
]

#let solution(body, title: "Solución") = {
  let teal = rgb("006c69")
  block(width: 100%, above: 17pt, radius: 3pt, stroke: 0.75pt + teal, clip: true)[
    #block(width: 100%, inset: (x: 11pt, y: 5pt), below: 0pt, sticky: true,
      text(fill: teal, weight: "bold", size: 12pt, title))
    #block(width: 100%, above: 0pt, stroke: (top: 0.5pt + teal),
      fill: rgb("f1f8f7"), inset: 11pt, body)
  ]
}

// Una única marca por ejercicio. Acepta el antiguo segundo argumento sin imprimirlo.
#let ejercicio(num, ..anterior) = block(
  width: 100%, sticky: true, breakable: false, above: 15pt, below: 12pt,
)[
  #text(size: 8.6pt, tracking: 1pt, fill: rgb("535e63"), weight: "semibold")[EJERCICIO #num]
  #v(-1pt)
  #line(length: 100%, stroke: 0.7pt + rgb("202528"))
]

#let enunciado(body, label: none) = block(width: 100%, body)
// La letra con su puntuación forma parte del párrafo de la pregunta.
#let parte(label) = strong(label)

#let tabla-clasica(columns, heads, ..cells) = {
  set par(justify: false)
  show math.equation.where(block: true): set align(left)
  table(
    columns: columns, align: top + left, stroke: none,
    inset: (left: 0pt, right: 5pt, y: 5pt),
    table.header(repeat: true, table.hline(stroke: 0.65pt),
      ..heads.map(h => strong(h)), table.hline(stroke: 0.4pt)),
    ..cells, table.hline(stroke: 0.65pt),
  )
}
#let tabla-ejercicios(concepto, desarrollo, columns: (42%, 58%), ..celdas) = tabla-clasica(columns, (concepto, desarrollo), ..celdas)

#let formulamadre(body, title: "Fórmula Madre") = block(
  width: 100%, breakable: true, inset: (left: 10pt, right: 9pt, y: 8pt),
  fill: rgb("#f0f8f8"), stroke: (left: 2.5pt + rgb("#006064")),
)[#strong(text(fill: rgb("#006064"), title))#parbreak()#body]

#let reglaoro(body, title: "Regla de Oro") = block(
  width: 100%, breakable: true, inset: 8pt, radius: 2pt,
  fill: rgb("#fffbe6"), stroke: 0.6pt + rgb("#c27803"),
)[#strong[▲ #title]#parbreak()#body]

#let ejemplomaestro(body, title: "Ejemplo Maestro") = block(
  width: 100%, breakable: true, inset: 9pt, radius: 3pt,
  fill: rgb("#f8f9fa"), stroke: 0.6pt + rgb("#006064"),
)[#strong(text(fill: rgb("#006064"), title))#parbreak()#body]
