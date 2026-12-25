---
name: pdf
description: "Maqueta Markdown aprobado en PDF local y fuente editable .typ usando Typst como compilador oficial único (modalidades A: ejercicios, B: informes/proyectos, C: compendios)."
---
# Maquetación de documentos académicos en PDF (Typst)

## Compilador oficial único: Typst

- **Typst** es el compilador oficial único de esta skill. Todo documento se genera en fuente editable `.typ` autocontenido (incrustando las definiciones de la plantilla de su modalidad) y se compila a `.pdf` en la misma fase, respetando las puertas y rutas del flujo invocador.
- Sigue la [guía de maquetación local](references/typst.md). Usa la plantilla de A o C según la modalidad. En B, construye o adapta la plantilla al diseño acordado.
- **Forma canónica de compilación** (sin operador `&`, sin `Set-Location` ni encadenamiento `;` o `&&` para preservar el *prefix-matching* de Antigravity):

```powershell
typst compile "<RUTA_ABSOLUTA_FUENTE.typ>" "<RUTA_ABSOLUTA_SALIDA.pdf>"
```

Esta skill se complementa directamente con `ejercicios`, `pipeline-ejercicios`, `proyecto` y `apuntes-acumulados`, tomando contenido aprobado en Markdown y maquetándolo en `.typ` + `.pdf`.

## Cuándo Usar y Selección de Modalidad

Esta skill cuenta con tres modalidades; C es una variante de A orientada a apuntes con tablas anchas:
- **Modalidad A (Resolución de Ejercicios y Hojas de Problemas)**. Usa siempre **B1 · A clásica**, salvo indicación expresa. Incrusta [academic.typ](templates/academic.typ) sin sobrescribir su estilo. A4 vertical, margen 2,5 cm, Libertinus Serif 11 pt, asignatura en `subtitle` sobre el título centrado. Usa un único título general. Abre cada ejercicio una sola vez con `#ejercicio(1)` y su línea fina. A continuación va el enunciado literal, con las letras de los apartados en negrita dentro del texto. No repitas la marca al cambiar de página ni añadas títulos por apartado, página o continuación. Omite los rótulos «Enunciado» y «Desarrollo». Reserva el recuadro gris tenue para la teoría y el verde azulado para la solución. Tablas blancas con filetes horizontales, sin bandas ni rejilla. Sigue la [guía](references/typst.md).
- **Modalidad B (Proyectos, Ensayos e Informes Académicos)**. Es la modalidad principal para `/proyecto` y para informes, memorias y casos de estudio. Sigue los requisitos de entrega y las referencias que el usuario apruebe. La [base F/G](templates/proyecto-fg.typ) ofrece un punto de partida ajustable para un diseño académico clásico.
  - **Elección visual**. Si queda por decidir el diseño, presenta dos propuestas comparables en imagen por defecto y ajusta la cantidad al encargo. Permite combinar partes e iterar hasta que el usuario apruebe el diseño o delegue la elección. Coteja una muestra compilada en Typst con la referencia elegida antes de extender el diseño. Sigue la [guía de diseño de proyectos](references/proyecto-fg.md).
- **Modalidad C (Compendios y Apuntes Maestros)**: Variante de A en página apaisada (`flipped: true`, margen `2cm`) para transformar un Markdown de apuntes autorizado en un compendio con bloques `#formulamadre`, `#reglaoro`, `#ejemplomaestro` y Super-Tablas multipágina (`table.header(repeat: true, ...)`). El puente desde `apuntes-acumulados` se ejecuta en un chat nuevo o subagente limpio; el Markdown es la entrada de contenido y no habilita a cargar la skill de origen ni otros apuntes teóricos.
- **Soporte de Visualización Científica**: Para toda gráfica o diagrama, incluidos ASCII y Mermaid, aplica obligatoriamente [`scientific-dataviz`](../scientific-dataviz/SKILL.md). Para gráficos 2D estándar en Typst puro (líneas, dispersión, barras desde CSV o datos *inline*), puedes usar **`@preview/lilaq:0.7.0`** dentro de `#figure(lq.diagram(...), caption: [...])` respetando paleta Okabe-Ito, ejes y unidades SI; reserva `#figure(image("...", width: ...), caption: [...])` con figuras vectoriales externas en `.pdf` (preset `pdf_a` en A, vía `matplotlib`/`seaborn`) para visualizaciones complejas. Verifica ejes, límites, unidades, nodos y conexiones contra la fuente.

---

## Fidelidad, Higiene Tipográfica y Auditoría

- **Fidelidad de Prosa**: No reescribas ni parafrasees las explicaciones o soluciones aprobadas con LLM al pasar de Markdown a Typst.
- **Higiene en PDF**: Verifica que el PDF final no contenga restos de sintaxis Markdown cruda (`**`, `###`, ```` ``` ````) ni muletillas de chatbot, apoyándote en el [auditor compartido](../humanizer/scripts/audit_humanizer.py) en solo lectura sobre el PDF cuando figure entre las entradas autorizadas.
- **Tablas y Ecuaciones**: Mantén las tablas extensas fuera de bloques indivisibles, usa `table.header(repeat: true, ...)` cuando puedan partirse entre páginas y verifica que no haya desbordamientos ni solapamientos visuales.

---

## Archivos de ejecución, limpieza y conservación del fuente

Aplica este cierre en las tres modalidades y cuando `pdf` se use desde otro pipeline. Cuando el flujo invocador tenga una regla de conservación específica, como C1 de `pipeline-ejercicios`, esa regla determina el cierre.

1. Crea un directorio temporal exclusivo para el manifiesto, los registros y las imágenes de revisión. Registra las rutas exactas de cada artefacto propio y de los entregables. Comprueba que las rutas de salida estén libres o usa una versión nueva.
2. Valida el PDF mediante compilación con código de salida cero, tamaño mayor que cero y revisión visual. Un fallo corregido permite continuar hasta validar el resultado final.
3. Tras validar el PDF, conserva el PDF, el fuente editable (`.typ`) y los recursos locales que necesite para recompilar. Elimina los auxiliares propios registrados, incluidos los registros, capturas de revisión y diagnósticos de intentos corregidos. Elimina el manifiesto como último archivo y después retira los directorios temporales vacíos.
4. Usa rutas literales individuales del manifiesto y comprueba que pertenezcan a los directorios autorizados. Los archivos preexistentes y los originales conservan su protección. Si una eliminación falla, conserva o vuelve a guardar el manifiesto pendiente e informa de las rutas restantes.
5. Entrega los enlaces al PDF y al fuente editable `.typ`. Para solicitudes directas a esta skill, pregunta si el usuario quiere conservar el fuente. Si el flujo invocador ya establece conservarlo por defecto, aplica ese cierre. Elimina un fuente únicamente si el usuario lo pide expresamente, se creó en esta ejecución y coinciden la ruta y el hash registrados. Comprueba después que el PDF sigue disponible.
6. Si la compilación termina fallando o el PDF sigue sin validar, conserva el fuente `.typ`, el registro y el manifiesto con los diagnósticos.
