---
name: slides
description: "Crea o rediseña una única presentación PowerPoint editable fiel a una imagen, plantilla o pauta visual, con notas del orador y aprobación del Blueprint, más una Fase 3 opcional de presentación web interactiva estilo Beatdeck (escenas y beats, 100% offline)."
---

# Generador y Diseñador de Presentaciones (`/slides`)

Diseña una presentación editable en PowerPoint a partir del contenido aportado y de su referencia visual. Reconstruye la composición con elementos nativos y conserva el contenido académico y las notas del orador según el Blueprint aprobado.

## Modos de Operación (Modo A vs. Modo B)

1. **Modo A — En un chat (predeterminado)**. El agente principal audita el material, prepara el Blueprint, solicita su aprobación en la **Puerta 1** y compila y verifica la presentación fiel. Delega únicamente si el usuario lo solicita para esa ejecución.
2. **Modo B — Reserva Manual en 2 chats desacoplados**: Para separar manualmente planificación y compilación con `/plan` + `/boost`:
   - **FASE 1 (Chat 1)**: audita fuentes, construye el Blueprint 100% autocontenido en `implementation_plan.md` y emite el Prompt Conector `HANDOFF`.
   - **FASE 2 (Chat 2 nuevo)**: compila y verifica a partir del Blueprint aprobado en `HANDOFF`, con **cero relectura** del documento fuente.

---

## Presentación fiel

Entrega un solo PowerPoint editable, `<nombre>_fiel.pptx`, bajo el nombre **Presentación fiel**. Sigue la composición y el lenguaje visual de la imagen, plantilla, presentación o pauta visual indicada. Dedica la planificación, la construcción, el renderizado y la verificación exclusivamente a ese archivo. Aplica este mismo alcance a los `HANDOFF` de ejecuciones anteriores.

Si el encargo incluye una presentación para modificar, su diseño puede servir de referencia cuando el usuario pide conservarlo. Si el material aporta únicamente contenido, solicita una referencia o pauta visual antes de preparar el Blueprint.

El guion aprobado fija el orden, los textos académicos, las cifras, las afirmaciones `claim:<id>` y las notas `[notes-id:<id>]` por diapositiva. Verifica el archivo contra ese guion.

### Modos de Consumo / Densidad (`Consumption Mode`)
- **`Balanced` (Predeterminado para clase universitaria)**: Equilibrio entre bloques tipográficos limpios, tarjetas visuales seleccionadas, datos clave destacados inline y desarrollo conceptual completo en notas del orador.
- **`Presentation` (Estilo Keynote / Conferencia)**: Mínimo texto en pantalla (máx. 1 idea fuerza o 1 gran KPI por diapositiva), predominio de diapositivas de respiro cognitivo (`breathing`) y toda la argumentación en notas del orador.
- **`Text` (Apuntes Autónomos / Lectura sin orador)**: Estructura modular más densa con subtítulos explicativos, matrices comparativas y diagramas autoexplicativos para estudiar sin apoyo de audio.

---

## Cuándo Usar
- Invocación explícita mediante `/slides`.
- Creación de presentaciones académicas a partir de apuntes o Markdown con una referencia o pauta visual.
- Replicación o clonación editable del diseño de una presentación previa (`.pptx` o capturas de diapositivas).
- Descomposición de imágenes o infografías complejas en formas vectoriales nativas 100% editables (cero imágenes con texto incrustado).
- Presentaciones con notas del orador obligatorias para defensas orales, exámenes o exposiciones de proyectos.
- Integración de figuras analíticas y gráficos científicos de alta resolución generados con [`scientific-dataviz`](../scientific-dataviz/SKILL.md) (`.png` obligatorio a $\ge 300\text{ DPI}$).

---

## Las 9 Reglas de Oro de la Skill

Aplica los criterios de contenido, legibilidad, edición nativa y revisión a la presentación fiel. Usa los recursos de Bento para reproducir los componentes de la referencia visual.

### Regla 1 — Contenido invariante y fidelidad visual
- **Invarianza Semántica (0% Alucinación)**: Los hechos, datos cuantitativos, fórmulas y conclusiones del material fuente son inmutables. Ninguna decisión estética puede inventar o falsear información académica.
- **Prohibición de Muros de Texto (*Wall of Text*)**: Queda terminantemente prohibido verter párrafos continuos de más de 3–4 líneas en una diapositiva.
- **Prosa Escaneable y Énfasis Focalizado**: Todo bloque analítico debe desglosarse en tarjetas temáticas, tablas, pasos o listas con sangría controlada, destacando conceptos clave en negrita o color de acento para lectura diagonal (*skimmability*) en menos de 3 segundos.
- **Notas del orador**. El guion oral se conserva en las notas de cada diapositiva y se comprueba mediante su identificador `[notes-id:<id>]`.

### Regla 2 — Cero Imágenes con Texto Pegado y Capas Vectoriales Nativas Bento
Genera texto, datos y geometría editables en OpenXML. En el constructor Bento, usa `python-pptx` y las siguientes capas. Reserva los recursos rasterizados para imágenes que formen parte del contenido.
- **Capa 0 (Fondo / Canvas)**: Color sólido limpio aplicado desde el tema activo (`apply_canvas_bg(slide, theme)`), evitando monocultura genérica y degradados complejos anticuados.
- **Capa 1 (Superficies Bento con Elevación Sutil y Jerarquía en 3 Niveles)**: Formas vectoriales nativas (`MSO_SHAPE.RECTANGLE`, `MSO_SHAPE.ROUNDED_RECTANGLE`) con **sombra paralela suave** (`shadow=True` vía `apply_soft_shadow`, opacidad ~14 %, desenfoque ligero, sin biseles ni sombras pesadas Office 2007) y diferenciación funcional adaptable a cualquier paleta abierta:
  1. *Tarjetas conceptuales / pasos / portada*: superficie blanca (`#FFFFFF`) o muy clara con **borde fino *hairline* (`<= 1 pt`, color `theme.border_subtle`)** + sombra suave.
  2. *Tarjetas de datos / KPIs / gráficos*: superficie tintada suave (`theme.surface`) sin borde + sombra suave.
  3. *Franjas de conclusión / embudo / bloque de cierre*: superficie de énfasis (`theme.surface_alt` o `theme.accent_soft`) sin borde + sombra suave.
  **Queda terminantemente prohibido el uso de `MSO_SHAPE.CHEVRON`, `homePlate`, bordes gruesos (`> 1.25 pt`) y el anidamiento *Card-in-Card* (profundidad de contenedor `<= 1`).**
- **Capa 2 (Recursos Gráficos e Iconos)**: Logotipos, diagramas externos e iconografía insertados como PNG independientes con canal alfa transparente recortado, sin cajas opacas que tapen la Capa 1. Para **gráficos analíticos y visualizaciones de datos cuantitativos**, apóyate en [`scientific-dataviz`](../scientific-dataviz/SKILL.md) o generadores a **$\ge 300\text{ DPI}$** con **fondo RGBA transparente** (para que se fundan al 100 % con las tarjetas `theme.surface` sin recuadro interior) y paleta coherente con la referencia.
- **Capa 3 (Tipografía y Datos Nativos)**: Cajas de texto independientes (`slide.shapes.add_textbox`), tablas nativas estilo *booktabs* (`add_booktabs_table`) y gráficos nativos (`slide.shapes.add_chart`).

### Regla 3 — Escala Tipográfica, Títulos de Acción Selectivos y Emparejamiento Editorial
- **Títulos de Acción Obligatorios (Action Titles)**: Cada diapositiva de contenido formula una afirmación estratégica activa de 1–2 líneas que resume la conclusión clave (*so-what*). **Veto absoluto a títulos descriptivos de etiqueta vacía ("Resultados", "Metodología", "Costes").**
- **Estructura de Encabezado Selectivo (Kicker Contextual + Action Title)**:
  - **Nivel 0 (Kicker Contextual — Sin Fatiga de Eyebrow)**: Etiqueta breve en versalitas (`10–12 pt` Semibold — `Montserrat SemiBold` por defecto — en color de acento o `theme.ink_muted`) usada **de forma selectiva** únicamente al abrir una sección o cambiar de bloque temático (**40–60 % del deck**; nunca en el 100 % de las diapositivas). En las diapositivas intermedias de un mismo bloque, pasa `kicker_text=None` a `add_action_header`.
  - **Nivel 1 (Action Title)**: Afirmación conclusiva activa y rotunda en **28–30 pt** (`50–52 pt` en portada), usando display serif editorial (**`Playfair Display Black`** por defecto cuando la referencia no imponga otra familia).
- **Emparejamiento Tipográfico Editorial Predeterminado (Paleta Abierta)**:
  - Respeta la tipografía de la referencia cuando sea explícita; como pauta general predeterminada, combina **`Playfair Display Black`** (títulos 28–30 pt / portada 50–52 pt) + **`Montserrat`** (cuerpo 12–13 pt y `Montserrat SemiBold` 12 pt en kickers y cabeceras de tarjeta) + **`Georgia Bold`** (cifras Hero KPI en 26–32 pt) + `Quattrocento Sans` (10–11.5 pt en cabecera institucional y badges). Limita la presentación a tres familias principales.
- **Regla del Único Textbox y Text Runs**: Para evitar solapamientos y desalineaciones entre resoluciones, **se prohíbe crear cajas de texto adyacentes o flotantes para cambiar el formato de una palabra**. Todo formateo enriquecido inline dentro de un mismo párrafo se realiza mediante *runs*:
  ```python
  tf = textbox.text_frame
  tf.word_wrap = True
  p = tf.paragraphs[0]
  r1 = p.add_run(); r1.text = "Concepto clave: "; r1.font.bold = True
  r2 = p.add_run(); r2.text = "descripción concisa con "; r2.font.bold = False
  r3 = p.add_run(); r3.text = "acento focal destacado."; r3.font.bold = True; r3.font.color.rgb = theme.accent
  ```
- **Escala Tipográfica Controlada**:
  - Action Title: **28–30 pt** (`50–52 pt` en portada, `Playfair Display Black` o display serif de la referencia).
  - Kicker selectivo: **10–12 pt** (`Montserrat SemiBold`, Uppercase, únicamente en banda superior `top < 0.85 in` si `< 11 pt`).
  - Títulos de Contenedores / Tarjetas Bento: **12–15 pt** (`Montserrat SemiBold` / Bold).
  - Cuerpo / Viñetas / Celdas de Tabla / Pasos de Proceso: **12–13 pt** (`Montserrat` Regular, interlineado 1.15–1.25x). **MÍNIMO ABSOLUTO = 11 pt** (auditado por `verify_pptx.py --design-audit`).
  - Hero KPI: **26–36 pt** (`Georgia Bold`) + etiqueta explicativa de **12–13 pt**.
  - Citas / Takeaway: **12–16 pt** (Semibold / Italic).
  - Metadatos marginales al pie / Fuentes secundarias: **9–10 pt** (Muted, reservado exclusivamente a banda inferior `top > 6.65 in`).
- **Contraste Accesible (WCAG AA)**: Mínimo `>= 4.5:1` para texto estándar (`< 18 pt`) y `>= 3.0:1` para títulos grandes ($\ge 18\text{ pt}$ o negrita $\ge 14\text{ pt}$).

### Regla 4 — Sistema Anti-Monotonía, Retícula 0.125 in y Dispositivos Nativos
Erradica el «síndrome de la plantilla uniforme», la monotonía entre diapositivas y el *slop* visual:
- **Retícula Espacial Base (`0.125 in`)**: Alinea márgenes, alturas y medianiles con `snap(...)` de `bento_helpers.py`.
- **Ritmo de Diapositivas (`page_rhythm`)**:
  - `anchor`: Diapositivas de apertura y cierre sobre lienzo abierto (`add_open_text_block`, gran espacio negativo `>= 40%` y tipografía contundente).
  - `dense`: Diapositivas analíticas de alta carga (matrices, tablas *booktabs*, arquitecturas, procesos detallados).
  - `breathing`: Diapositivas de descompresión cognitiva tras 2–3 slides densas (`>= 40%` de espacio en blanco, una sola cifra `add_kpi_hero` o cita `add_pull_quote` + `add_takeaway_strip`).
  - *Regla de Pacing y Anti-Monotonía*: Prohibido encadenar `>= 3` diapositivas consecutivas con la misma huella geométrica de cajas o repetir la simetría de 3 columnas idénticas en más de 1 diapositiva por deck. Alternar Bento con **lienzo abierto sin cajas** (`add_open_text_block`), retícula asimétrica `1/3 + 2/3` y tablas *booktabs*.
- **Anti-Clichés de Contenedores**:
  - Prohibido **Card-in-Card** (tarjetas dentro de tarjetas).
  - Prohibido **Side-Stripe repetitivo** (decorar tarjetas en serie con barras verticales laterales de acento; reservar una única barra vertical por cita en `add_pull_quote`).
- **Decisión Topológica y Menú de Helpers (`bento_helpers.py`)**:
  - `topology=yes`: Flujos secuenciales con `add_bento_step` (pastilla circular `OVAL` + tarjeta sin borde; prohibido `CHEVRON`).
  - `add_kpi_hero`: Cifra Hero (36–44 pt) + delta opcional + etiqueta explicativa.
  - `add_takeaway_strip`: Franja tintada (`theme.accent_soft`) con la conclusión estratégica en 1–2 líneas.
  - `add_pull_quote`: Cita destacada en `font_title` cursiva con única barra vertical de acento (`0.06 in`).
  - `add_booktabs_table`: Tabla nativa OpenXML sin bordes verticales (solo líneas horizontales superior, cabecera e inferior vía `a:ln`).
  - `add_open_text_block`: Bloque tipográfico limpio directamente sobre el lienzo abierto, sin encajonar todo en tarjetas Bento.
  - *Cierre estructurado*: en diapositivas finales de conclusiones o métricas de decisión, preferir tarjetas horizontales apiladas (`theme.surface` + sombra suave + badge circular) culminadas por una tarjeta destacada de cierre (`theme.surface_alt` / `theme.accent_soft` + sombra suave) frente a listas sueltas sin soporte visual.

### Regla 5 — Paleta Abierta con Neutros Tintados (60-30-10) y Reducción Tufte
- **Paleta abierta y libre por proyecto**. Conserva siempre los colores y funciones de la imagen o presentación de referencia; cuando no haya paleta cerrada, elige libremente un sistema cromático acorde a la temática (vía `--palette-json` o adaptando cualquiera de los 6 temas opcionales de [`references/design_systems_and_slop_gates.md`](references/design_systems_and_slop_gates.md)). No encerrar futuras presentaciones en una única paleta fija.
- **60% Color Dominante (Canvas)**: Fondo sólido `theme.canvas` vía `apply_canvas_bg(slide, theme)`.
- **30% Color Secundario Estructural (Superficies Bento)**: `#FFFFFF` con borde *hairline* (`<= 1 pt`) para tarjetas conceptuales y `theme.surface` / `theme.surface_alt` con sombra suave para datos y conclusiones.
- **10% Color de Acento Focal (Uso Preatencional)**: `theme.accent` reservado exclusivamente para cifras Hero, badges numéricos, delta clave y la franja `add_takeaway_strip`. El 90% restante permanece en neutros tintados.
- **Estética Anti-Slop y Anti-Office 2007**: Prohibido usar degradados púrpura-azul genéricos de IA (`gradFill`), sombras difuminadas pesadas, biseles 3D o flechas toscas. Se admite únicamente la sombra paralela suave y limpia (`apply_soft_shadow`).

### Regla 6 — Verificación Geométrica Anti-Colisión (AABB) y Presupuesto de Texto
- **Detección de Colisiones AABB (*Axis-Aligned Bounding Box*)**:
  Para cualquier par de formas independientes $A$ y $B$ en la misma capa, se prohíbe el solapamiento de sus cajas envolventes:
  $$\max(\text{left}_A, \text{left}_B) < \min(\text{left}_A + \text{width}_A, \text{left}_B + \text{width}_B) \quad \land \quad \max(\text{top}_A, \text{top}_B) < \min(\text{top}_A + \text{height}_A, \text{top}_B + \text{height}_B)$$
  *Excepción jerárquica (Padre-Hijo)*: Los elementos situados intencionadamente dentro de una tarjeta contenedora (título y cuerpo sobre la tarjeta de fondo de Capa 1) son hijos válidos y no computan como colisión si están totalmente contenidos dentro de los límites del contenedor padre.
- **Presupuesto de Texto (*Text Budget*, verificado por `verify_pptx.py --design-audit`)**:
  Ningún cuadro de texto puede desbordar vertical u horizontalmente su contenedor asignado:
  $$\text{Caracteres por línea} \approx \frac{\text{Ancho de caja (pt)}}{\text{Tamaño de fuente (pt)} \times 0.52}$$
  $$\text{Líneas estimadas} = \left\lceil \frac{\text{Total caracteres}}{\text{Caracteres por línea}} \right\rceil$$
  $$\text{Altura requerida} = \text{Líneas estimadas} \times (\text{Tamaño de fuente} \times 1.25)$$
  $$\text{Altura requerida} \le \text{Altura asignada} \times 0.95$$
  Si $\text{Altura requerida} > \text{Altura asignada} \times 0.95$, podar texto secundario, trasladar el desarrollo a Notas del Orador o reajustar el layout.

  **Regla Anti-Partición de Palabras (Anti-Hyphenation)**:
  Queda terminantemente prohibido que las palabras se dividan entre líneas con guiones o saltos silábicos forzados (e.g. `Lanzamie-nto`, `Transició-n`). El ancho útil del contenedor debe garantizar que la palabra más larga quepa en una sola línea:
  $$\text{Ancho útil de caja (pt)} \ge \max_{\text{palabra}} (\text{len}(\text{palabra})) \times \text{tamaño de fuente (pt)} \times 0.65 + \text{márgenes}$$

  **Geometría y Márgenes en Pasos de Proceso y Badges Bento**:
  - Las tarjetas rectangulares garantizan área útil completa (`margin_top = Pt(6)`, `margin_bottom = Pt(6)`, `margin_left = Pt(8)`, `margin_right = Pt(8)`).
  - El badge circular numérico (`01`, `02`) se sitúa en la esquina superior izquierda y el texto explicativo ocupa la zona inferior sin solaparse.
- **Jerarquía Vertical Invariante**:
  $$\text{top}_{\text{kicker}} < \text{top}_{\text{action\_title}} < \text{top}_{\text{superficie\_bento}} < \text{top}_{\text{cuerpo}}$$
  $$y_{\text{verbatim}} \ge y_{\text{bullets}} + \text{alto}_{\text{bullets}}$$

### Regla 7 — Scripting Python-pptx, Fórmulas Matemáticas y Bloques de Código
- **Formato Panorámico 16:9 Estándar**:
  `prs.slide_width = Inches(13.333)` (12191950 EMU), `prs.slide_height = Inches(7.5)` (6858000 EMU), usando `prs.slide_layouts[6]` (lienzo en blanco).
- **Tablas Nativas**: Prohibido simular tablas pegando rectángulos individuales. Usar `add_booktabs_table` (basada en `slide.shapes.add_table`) sin cuadrícula vertical.
- **Fórmulas Matemáticas**: Renderizar fórmulas en texto Unicode limpio ($E = mc^2$, $\sigma = \sqrt{\dots}$, $\Delta t$) o en tarjetas dedicadas con tipografía matemática (`Cambria Math`), evitando volcar código LaTeX sin compilar.
- **Bloques de Código**: Tarjeta oscura (`#1E293B`), fuente monoespaciada (`Consolas`, `Courier New`), tamaño 11–12 pt, márgenes internos ajustados a 0.1 pulgadas.
- **Gráficos Científicos de Calidad Publicación (`scientific-dataviz`)**: Para gráficas analíticas avanzadas que excedan las capacidades de los gráficos básicos de PowerPoint, genera la figura con [`scientific-dataviz`](../scientific-dataviz/SKILL.md) en `.png` a 300 DPI o más e insértala mediante `slide.shapes.add_picture` respetando los márgenes de seguridad.

Conserva siempre los scripts generadores de figuras, registrando la versión o SHA-256 de `Parametros.md` usada y la procedencia de los datos. En proyectos se guardan en `00_Fuentes_y_Datos/Scripts/`. Para diapositivas independientes, conserva los generadores junto a sus figuras y documenta sus parámetros. Su conservación forma parte de la entrega.

### Regla 8 — Aislamiento del Blueprint (Cero Relectura), Notas del Orador y Ciclo de Vida Limpio
- **Aislamiento Blueprint vs. Compilación (Cero Relectura)**: La etapa de diseño audita fuentes y produce un **Blueprint 100% autocontenido** (tema editorial elegido, textos finales, `claim:<id>`, tokens de diseño y `Speaker Notes`). La etapa de compilación —en Modo A tras Puerta 1 y en la Fase 2 del Modo B— **nunca relee** los documentos fuente o apuntes originales.
- **Notas del Orador Obligatorias (`Speaker Notes`)**: El 100 % de las diapositivas de la presentación deben contener notas para la defensa oral estructuradas en:
  1. *Mensaje Central / Guion Oral*, 2. *Justificación Metodológica*, 3. *Respuesta a posibles preguntas del profesor*.
  Usa el contenido y el identificador `[notes-id:<id>]` del Blueprint aprobado.
- **Ciclo de Vida de Temporales**: Registra cada temporal creado en el manifiesto de ejecución. Tras verificar la presentación, limpia únicamente las rutas temporales individuales de esa lista. Conserva por defecto los scripts constructores y generadores de figuras. El borrado de fuentes editables requiere confirmación expresa y creación en la ejecución actual.

### Regla 9 — Checklist de Calidad en 3 Niveles (`Floor` · `Reflex Gates` · `Finish`)
Antes de presentar el Blueprint en Puerta 1 / cerrar Fase 1 y tras compilar el `.pptx`, se audita la presentación bajo tres niveles:
1. **`Floor` (Verificado por `verify_pptx.py --design-audit`)**: 0 errores AABB, 0 desbordamientos de lienzo, 0 objetos invisibles, contraste WCAG AA (`>= 4.5:1` / `>= 3.0:1`), contenido `>= 11 pt`, `0` chevrons, `0` bordes gruesos (`> 1.25 pt`, permitidos *hairlines* `<= 1 pt` en tarjetas conceptuales) y 100% notas `>= 30` chars.
2. **`Reflex Gates` (Anti-Slop)**: Lectura exclusivamente de `Action Titles` con hilo argumental completo (cero etiquetas pasivas); kicker selectivo (`40–60%`, nunca `100%`); `0` *Card-in-Card*; `0` *Side-Stripe* repetitivo; `0` degradados púrpura-azul; sin 3 slides seguidas con idéntico layout; cumplimiento del presupuesto de texto Regla 6.
3. **`Finish` (Pulido Editorial)**: Retícula `0.125 in`, preatención cromática 90/10, cada cifra con unidad y magnitud comparativa, y espacio negativo equilibrado (`>= 25%` en `dense`, `>= 40%` en `breathing`/`anchor`).

---

## Arranque Directo y Configuración Opcional

### Inicio rápido

Indica el contenido, la referencia visual y el propósito.

```text
/slides Adapta @presentacion.pptx al estilo de @referencia.png para la defensa en clase.
```

La densidad predeterminada es `Balanced` y la relación es `16:9`. Usa la paleta y la tipografía de la referencia cuando sean legibles. Ajusta la composición al contenido y documenta esas decisiones en el Blueprint.

### Configuración avanzada
Si deseas anular algún *default*, especifícalo en tu mensaje:
- **Modo de ejecución**: Modo A en 1 chat (por defecto) o **Modo B** (`/plan /boost` para preparar solo el Blueprint y `HANDOFF` en Chat 1).
- **Densidad (`Consumption Mode`)**: `Balanced` (defecto) | `Presentation` | `Text`.
- **Tema Editorial**: `editorial_ink` | `swiss_cobalt` | `botanical_ivory` | `terracotta_stone` | `academic_navy` | `midnight_amber` (o paleta 60-30-10 personalizada con `--palette-json`).
- **Alcance**: Número orientativo de diapositivas y público objetivo.
- **Formato de salida**: `pptx` (defecto, Fases 1–2) | `pptx+web` (Fases 1–2 + Fase 3 opcional) | `web` (Directo a web: Fase 1 con Beat Map → Fase 3 sin PPTX).

---

## Flujo en Modo A (Orquestado en 1 Chat — Predeterminado)

1. **Auditoría de las fuentes y la referencia visual**.
   - Lee únicamente las rutas autorizadas, aplica la **Regla de Solucionados** (descartar enunciados redundantes) y devuelve inventario fijo (`Archivo | Tipo | Contenido clave | Estado de cobertura | Motivo de descarte`) + extractos literales de cifras/hechos con trazabilidad `ruta#sección`.
   - Extrae o registra la proporción, la paleta, las tipografías, los márgenes y los contenedores de la referencia.
2. **Diseñador — Blueprint 100% autocontenido**:
   - Usa [`references/design_systems_and_slop_gates.md`](references/design_systems_and_slop_gates.md) para aplicar los criterios de legibilidad y verificación a la composición fiel.
   - Invoca [`humanizer`](../humanizer/SKILL.md) al redactar los títulos de autoría propia y las notas del orador. Haz una lectura editorial breve, con registro oral en las notas y fidelidad a las cifras, `claim:<id>` y `[notes-id:<id>]`.
   - Diseña el Blueprint completo en `implementation_plan.md` (o propuesta estructurada) incluyendo:
     - **Tema seleccionado + justificación de macroestructura y variedad de layouts**.
     - **Tabla Maestra de Ritmo, Topología y Action Titles** (ver esquema en Fase 1 de Modo B).
     - **Especificación autocontenida por diapositiva** con `page_rhythm`, `topology`, `kicker_text` (o `None`), textos y datos finales, `claim:<id_estable>` y notas completas (`[notes-id:<id_estable>]` + Mensaje Central, Justificación y Posibles preguntas). Registra la composición fiel y el foco visual de cada diapositiva, con el componente de `bento_helpers.py` cuando aplique.
   - Audita la **Regla 9** (`Floor` / `Reflex Gates` / `Finish`) antes de pedir aprobación.
3. **Puerta 1 (Aprobación Humana Obligatoria)**:
   - Presenta la propuesta fiel, la Tabla Maestra y los extractos verificados (`ruta#sección`). Espera aprobación explícita antes de escribir el constructor o compilar.
4. **Construcción y comprobación del PowerPoint fiel**.
   - Construye desde el Blueprint aprobado y sus recursos autorizados. Reutiliza `scripts/bento_helpers.py` y ejecuta `verify_pptx.py` sobre el PPTX fiel.
   - Sigue los pasos de la sección **Ejecución, Compilación Vectorial y Verificación**, entregando el `.pptx` verificado y enlaces a archivos conservados en el mismo chat.

---

## Flujo en Modo B (Reserva Manual en 2 Chats Desacoplados)

### FASE 1 (Chat 1): Planificación, Auditoría y Blueprint Autocontenido
- **Modelo y comandos**: Sol High o equivalente con `/plan` + `/boost` + `/slides`.
- **Inventario**. Aplica el mismo formato de tabla y la Regla de Solucionados del Modo A.
- **Paso a paso**:
  1. **Dirección visual**. Extrae los elementos de la referencia para una sola composición fiel, según el Modo A.
  2. **Blueprint 100% Autocontenido en `implementation_plan.md`**: invoca [`humanizer`](../humanizer/SKILL.md) para la lectura editorial de títulos y notas según el Modo A. Incluye tema, Tabla Maestra y todo el contenido final (`texts`, `claim:<id>`, `tokens` y `Speaker Notes` con `[notes-id:<id>]`) para que Fase 2 nunca relea la fuente:

| Slide # | Ritmo (`page_rhythm`) | Topología Conectada | Composición fiel | Kicker *(selectivo)* + Action Title | Guion de Notas del Orador |
| :---: | :---: | :---: | :--- | :--- | :--- |
| **1** | `anchor` | No | Portada réplica de referencia | PORTADA \| *Título y alcance del proyecto* | Apertura y bienvenida al tribunal |
| **2** | `dense` | Sí | 3 viñetas verticales | *(Sin kicker)* \| *La segmentación en tres etapas garantiza trazabilidad completa* | Justificación técnica del flujo |
| **3** | `dense` | Sí | 2 columnas de texto plano | BENCHMARK \| *El modelo B optimiza un 30% la memoria frente a la alternativa A* | Razonamiento de ventajas y desventajas |
| **4** | `breathing` | No | Cifra en la disposición de referencia | *(Sin kicker)* \| *La precisión supera el umbral crítico de tolerancia operacional* | Énfasis en la métrica diferencial |

  3. **Auditoría Regla 9** y **Entrega del Prompt Conector `HANDOFF`** (sin incluir documentos fuente en entradas autorizadas).

#### Estructura del `HANDOFF`

```markdown
HANDOFF
- Skill destino y fase: slides · Fase 2
- Asignatura y ruta base: <CURSO_ASIGNATURA_Y_RUTA_BASE>
- Blueprint aprobado: <RUTA_BLUEPRINT_APROBADO>
- Referencia visual y recursos autorizados: <RUTA_O_PAUTA_VISUAL>; <RECURSOS_AUTORIZADOS>
- Configuración aprobada: <CONSUMPTION_MODE>; <TEMA_O_PALETA>; <AJUSTES_APROBADOS>
- Salida: Presentación fiel en <RUTA>/<nombre>_fiel.pptx
- Manifiesto: <RUTA_MANIFIESTO_FASE2>
- Criterio de aceptación: coincidencia con el guion, cero errores bloqueantes y cero avisos Reflex críticos.

/boost
Construye únicamente la presentación fiel con el Blueprint aprobado. Usa sus textos,
cifras claim:<id> y notas [notes-id:<id>], junto con los recursos autorizados.
Aplica la sección de compilación de la skill y contrasta el PPTX con el guion.
Renderiza el archivo final cuando el entorno lo permita y registra las comprobaciones.

```

### FASE 2 (Chat 2) — Compilación y verificación

Construye la presentación fiel a partir del `HANDOFF` y del Blueprint aprobado, con cero relectura de las fuentes de contenido.

---

## Ejecución, Compilación Vectorial y Verificación (Constructor Modo A y Fase 2 Modo B)

Usa `python-pptx` y los recursos de Bento para construir el PowerPoint fiel aprobado.

En encargos nuevos prepara un JSON UTF-8 desde el Blueprint aprobado antes de construir. Ordena `slides` según el guion. `notes` contiene el cuerpo completo sin el prefijo, `claims` lleva cada identificador sin `claim:` y `texts` enumera los demás bloques editables por forma. Comprueba por separado las series y celdas dentro de objetos nativos.

```json
{
  "slides": [{
    "notes_id": "p01",
    "notes": "Mensaje central, justificación y respuesta a posibles preguntas.",
    "claims": {"p95": "Latencia p95 de 126 ms"},
    "texts": ["La latencia cae con lotes de 32"]
  }]
}
```

1. **Dependencias**:
   - Comprobar `python-pptx >= 1.0.2` y `Pillow` (`pip install python-pptx pillow` si faltan).
2. **Script Constructor (`build_presentation.py`)**:
   - Configura lienzo panorámico en blanco (`SLIDE_WIDTH_16_9`, `SLIDE_HEIGHT_16_9`, `prs.slide_layouts[6]`).
   - Reutiliza directamente [`scripts/bento_helpers.py`](scripts/bento_helpers.py) cargando el tema elegido y aplicando la retícula `0.125 in`:
     ```python
     from pathlib import Path
     import sys

     sys.path.insert(0, str(Path(r"<RUTA_WORKSPACE>\.agents\skills\slides\scripts")))
     from bento_helpers import (
         SLIDE_HEIGHT_16_9,
         SLIDE_WIDTH_16_9,
         add_action_header,
         add_bento_step,
         add_bento_surface,
         add_booktabs_table,
         add_kpi_hero,
         add_open_text_block,
         add_pull_quote,
         add_takeaway_strip,
         apply_canvas_bg,
         get_theme,
         snap,
     )
     ```
   - Asigna notas completas en 100% de diapositivas (`slide.notes_slide.notes_text_frame`, con prefijo `[notes-id:<id_estable>]` explícito en encargos nuevos) y nombres `claim:<id_estable>` en los bloques de afirmaciones/cifras clave.
   - Guarda la presentación como `<nombre>_fiel.pptx`.
3. **Ejecución del Verificador Compartido (`verify_pptx.py --design-audit`)**:
   - Audita el PPTX fiel con `--theme` o `--palette-json` y contrástalo con el guion aprobado mediante `--expected-content`.
     ```powershell
     python "<RUTA_WORKSPACE>\.agents\skills\slides\scripts\verify_pptx.py" --pptx "<RUTA_PPTX>" --allow-overlap "<RUTA_POLITICA_SOLAPES_JSON>" --expected-content "<RUTA_GUION_JSON>" --design-audit --theme <tema> --max-words 80
     ```
   - Los errores `Floor` (lienzo, colisiones AABB no autorizadas, objetos o texto invisible, notas `< 30` caracteres, contraste WCAG AA insuficiente, contenido `< 11 pt`, `CHEVRON` o bordes en contenedores Bento) producen código de salida distinto de cero; las reglas `Reflex` (fatiga de kicker, *Card-in-Card*, *Side-Stripe*, monotonía de layout, degradados púrpura-azul, deriva de tema y presupuesto Regla 6), `Finish` (espacio negativo `< 25%`) y `--max-words` emiten avisos estructurados (exportables con `--json-report`).
   - **Esquema JSON de `--allow-overlap`**: Enumera formas por diapositiva e ID nativo (`shape.shape_id`). Un contenedor (`layer: 1`) admite su contenido (`layer: 3`) cuando comparten `group` y el contenido queda completamente contenido dentro. Indica un `reason` explícito para cada par especial.
     ```json
     {
       "shapes": [
         {"slide": 1, "id": 2, "layer": 1, "group": "resultado", "role": "container"},
         {"slide": 1, "id": 3, "layer": 3, "group": "resultado", "role": "content"}
       ],
       "pairs": []
     }
     ```
   - **Límite de autocorrección**: Máximo **3 intentos de autocorrección**. Si persisten errores bloqueantes tras el tercero, detén la ejecución e informa conservando fuentes, presentación y manifiesto para diagnóstico. Recomienda revisión visual humana del PPTX.
4. **Manejo Resiliente de Renderizado COM / PDF**:
   - Si se intenta exportación a PDF/miniaturas vía `win32com.client` y el entorno devuelve `E_ACCESSDENIED` o COM no está disponible, registra la limitación de renderizado, conserva el resultado de `verify_pptx.py` y recomienda revisión visual humana.
5. **Manifiesto y Entrega**:
   - Con código de salida 0 y Checklist Regla 9 superado, limpia únicamente las rutas temporales individuales registradas en el manifiesto. Conserva `build_presentation.py`, generadores de figuras y manifiesto, y entrega los enlaces a la **Presentación fiel** y a sus fuentes conservadas.

---

## Fase 3 (Opcional) — Presentación Web Interactiva (Beatdeck: Escenas y Beats)

Transforma el Blueprint aprobado o una presentación `.pptx` existente —o arranca **directo a web** tras la Puerta 1— en un micrositio interactivo autocontenido, determinista (`#escena.beat`) y 100 % offline en `<nombre>_web/`.

- **Carga bajo demanda (`Zero-Pollution`)**: Lee [`references/web_beatdeck.md`](references/web_beatdeck.md) únicamente cuando se active la Fase 3 o el formato `web` / `pptx+web`.
- **Modos de entrada (sin relectura de fuentes crudas si ya hay Blueprint)**:
  1. **Post-Blueprint / Post-PPTX (`pptx+web`)**: Parte del Blueprint aprobado y `guion.json` de Fase 1–2.
  2. **Portado desde PPTX legado**: Extrae el contenido *verbatim* con `scripts/extract_pptx_to_audit.py` antes de construir el **Beat Map**.
  3. **Directo a Web (`web`)**: Ejecuta Fase 1 (Auditoría + Beat Map + Dirección Visual + Puerta 1) y salta directamente a Fase 3 omitiendo `python-pptx`.
- **Construcción (`<nombre>_web/`)**: Copia los archivos base de `web_engine/` (`beatdeck.css`, `beatdeck.js`, `presenter.html`, `index.template.html` renombrado a `index.html`) y genera `deck.js` (`window.BEATDECK_DATA = { ... };`) con escenas, beats, primitivas (`data-beat`, `data-countup`, `.bd-terminal`, `.bd-node-graph`, `data-crash-beat`), `claim:<id>` y notas `[notes-id:<id>]`. Antes de escribir `deck.js`, aplica la **Puerta de Autocrítica Creativa** de `references/web_beatdeck.md` (poda radical de texto en pantalla, metáforas visuales vivas en lugar de tarjetas+popups, un click = una mutación causal y al menos un clímax dramático), apoyándote opcionalmente en un `deck.css` local 100 % offline.
- **Verificación obligatoria**:
  ```powershell
  python "<RUTA_WORKSPACE>\.agents\skills\slides\scripts\verify_web_deck.py" --deck "<RUTA_WEB_DIR>" --expected-content "<RUTA_GUION_JSON>" --theme <tema>
  ```
- **Conservación**: Conserva íntegro el directorio `<nombre>_web/` (incluidos `deck.js` y recursos locales) y limpia únicamente los temporales del manifiesto.
- **Modo B (`HANDOFF` para Fase 3)**: Usa `Skill destino y fase: slides · Fase 3 (Web Beatdeck)` indicando `Blueprint / guion.json aprobado`, `Tema`, `Salida: <RUTA>/<nombre>_web/index.html` y `verify_web_deck.py` como criterio de aceptación.
