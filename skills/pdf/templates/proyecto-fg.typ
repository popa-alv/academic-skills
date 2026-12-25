// Base tipográfica para proyectos e informes.
#let proyecto-fg(
  body,
  titulo: "",
  titulo-portada: none,
  asignatura: "",
  subtitulo: none,
  curso: "",
  autores: (),
  detalle: none,
  indice: true,
  fondo-portada: none,
  fondo-interior: none,
  tinta-portada: black,
  alineacion-portada: center,
  visual-portada: none,
  lang: "es",
  fuente-cuerpo: ("Times New Roman", "Libertinus Serif"),
  tam-cuerpo: 11.25pt,
  interlineado: 0.70em,
  separacion-parrafos: 19pt,
  sangria: 23pt,
) = {
  set document(title: titulo, author: autores)
  set text(font: ("Times New Roman", "Libertinus Serif"), size: 11.25pt, lang: lang)
  set par(justify: true, leading: interlineado, first-line-indent: (amount: sangria, all: true), spacing: separacion-parrafos)
  set heading(numbering: "1.1.")
  show heading: it => {
    let nivel = it.level
    let (tam, antes, despues) = (
      (19pt, 30pt, 24pt),
      (12.2pt, 24pt, 16pt),
      (11.25pt, 20pt, 15pt),
      (11.25pt, 17pt, 13pt),
    ).at(calc.min(nivel, 4) - 1)
    let rotulo = [
      #if it.numbering != none [#counter(heading).display(it.numbering) ]
      #it.body
    ]
    block(
      width: 100%, above: antes, below: despues, sticky: true, breakable: false,
      inset: if nivel == 1 { (bottom: 4pt) } else { 0pt },
      stroke: if nivel == 1 { (bottom: 0.65pt + black) } else { none },
    )[
      #set par(justify: false, first-line-indent: 0pt, spacing: 0pt)
      #text(tam, weight: if nivel == 2 { "regular" } else { "bold" }, if nivel == 2 { underline(rotulo) } else { rotulo })
    ]
  }
  page(paper: "a4", margin: (x: 57pt, y: 42pt), fill: fondo-portada, footer: none)[
    #set text(fill: tinta-portada)
    #set par(justify: false, first-line-indent: 0pt, spacing: 0pt, leading: 0.25em)
    #align(alineacion-portada)[
      #v(35pt)
      #if asignatura != "" { text(18pt, asignatura); v(17pt) }
      #v(31pt)
      #text(34pt, weight: "bold", if titulo-portada == none { titulo } else { titulo-portada })
      #if subtitulo != none { v(16pt); text(20pt, style: "italic", subtitulo) }
      #v(28pt)
      #if curso != "" { v(16pt); text(15pt, curso) }
      #if autores.len() > 0 { v(10pt); text(11.5pt, autores.join(", ")) }
      #if detalle != none { v(5pt); text(10.5pt, detalle) }
    ]
    #if visual-portada != none [#v(18pt)#align(alineacion-portada, visual-portada)]
    #if indice [
      #v(45pt)
      #pad(x: 30pt)[
        #text(18pt, weight: "bold")[Índice]
        #v(3pt)
        #line(length: 100%, stroke: 0.65pt + tinta-portada)
        #v(6pt)
        #set text(12pt)
        #set outline.entry(fill: [])
        #show outline.entry: set block(above: 7pt, below: 7pt)
        #outline(title: none, depth: 1)
      ]
    ]
  ]
  set page(paper: "a4", margin: (x: 57pt, top: 60pt, bottom: 55pt), fill: fondo-interior,
           footer: context align(right, text(11pt, counter(page).display())))
  set text(font: fuente-cuerpo, size: tam-cuerpo)
  body
}

#let tabla-fg(columnas, cabeceras, centradas: (), ..celdas) = {
  set par(justify: false, first-line-indent: 0pt, leading: 0.55em, spacing: 4pt)
  set text(10.8pt)
  table(
    columns: columnas,
    align: (x, _) => if x in centradas { center + horizon } else { left + horizon },
    inset: (x: 8pt, y: 6pt),
    stroke: (x: none, y: 0.35pt + gray),
    table.hline(y: 0, stroke: 0.65pt + black),
    table.header(repeat: true, ..cabeceras.map(strong)),
    table.hline(y: 1, stroke: 0.55pt + black),
    ..celdas.pos(),
  )
}
