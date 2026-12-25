# Sistemas de Diseño Editorial y Puertas Anti-Slop (Hallmark + Impeccable)

> **Carga bajo demanda (únicamente en Fase 1 / Coordinador)**: Lee este documento al preparar el Blueprint y proponer el tema en **Puerta 1**. El Subagente Constructor no necesita cargarlo si el Blueprint ya fija el identificador `theme` y los componentes de `bento_helpers.py`.

---

## 0. Perfil Editorial Predeterminado (Títulos, Sombras y 3 Niveles — Paleta Abierta)

Siempre que el usuario importe una imagen o presentación de referencia, se respetará su composición y **su paleta de colores quedará completamente abierta** (vía `--palette-json` o adaptando cualquiera de los 6 temas opcionales de abajo). Como regla general de acabado editorial:
- **Títulos y tipografía**: Action Titles rotundos en **`Playfair Display Black` (28–30 pt; 50–52 pt en portada)**, cuerpo y subtítulos en **`Montserrat` (12–13 pt)**, kickers y cabeceras de tarjeta en **`Montserrat SemiBold` (12 pt)**, cifras Hero KPI en **`Georgia Bold` (26–32 pt)** y metadatos/badges en `Quattrocento Sans` (10–11.5 pt).
- **Elevación sutil (`apply_soft_shadow`)**: sombra paralela ligera (~14 % opacidad, desenfoque 5 pt, desplazamiento 2.5 pt) en tarjetas y franjas de conclusión para despegarlas del lienzo sin caer en sombras pesadas Office 2007.
- **Jerarquía de superficies en 3 niveles**: (1) tarjetas conceptuales/pasos en blanco `#FFFFFF` con borde fino *hairline* (`<= 1 pt`) + sombra suave; (2) tarjetas de datos/KPIs en superficie tintada suave (`theme.surface`) + sombra suave y **gráficos PNG con fondo RGBA transparente**; (3) franjas de conclusión/cierre en superficie de énfasis (`theme.surface_alt` / `theme.accent_soft`) + sombra suave.

---

## 1. Catálogo Opcional de 6 Temas Curados con Neutros Tintados

Cada tema sustituye la monocultura «Tailwind Slate + Blue-600» por un par cromático con neutros tintados reales (cálidos, clínicos, botánicos o de alto contraste) y tipografías 100 % seguras en Windows PowerPoint y Google Slides:

| Clave `theme` | Nombre Editorial | Uso Recomendado | Canvas / Superficie / Alt | Tinta Principal / Secundaria / Muted | Acento / Suave / Borde Sutil | Tipografía (Título + Cuerpo) |
|---|---|---|---|---|---|---|
| `editorial_ink` | **Papel Editorial y Tinta** | Humanidades, Derecho, Economía, Estrategia | `#FAF8F5` · `#F2EFE9` · `#E7E2D8` | `#1C1917` · `#44403C` · `#57534E` | `#9F1239` · `#FCE7F3` · `#D6D3D1` | `Georgia` + `Segoe UI` |
| `swiss_cobalt` | **Suizo Clínico** | Ingeniería, Arquitectura de Sistemas, Algoritmos | `#FFFFFF` · `#F4F6FA` · `#E8EEF7` | `#0F172A` · `#334155` · `#475569` | `#1D4ED8` · `#DBEAFE` · `#CBD5E1` | `Trebuchet MS` + `Segoe UI` |
| `botanical_ivory` | **Botánico y Ciencia** | Biología, Salud, Sostenibilidad, Ciencia de Datos | `#F8FAF7` · `#EEF3EC` · `#E1EAE0` | `#14261C` · `#2D4A3A` · `#4A6355` | `#166534` · `#DCFCE7` · `#C4D4C8` | `Georgia` + `Calibri` |
| `terracotta_stone` | **Piedra y Terracota** | Negocio, Casos de Estudio, Operaciones | `#FBF9F6` · `#F3EDE4` · `#E8DFD1` | `#292524` · `#44403C` · `#57534E` | `#B43B0E` · `#FFEDD5` · `#D6CFC7` | `Palatino Linotype` + `Segoe UI` |
| `academic_navy` | **Institucional Clásico** | Defensa de TFG/TFM, Tribunales Formales | `#FCFDFE` · `#EFF3F8` · `#E2E8F0` | `#102A43` · `#243B53` · `#486581` | `#1E3A8A` *(sec. `#B45309`)* · `#DBEAFE` · `#CBD5E1` | `Cambria` + `Calibri` |
| `midnight_amber` | **Obsidiana y Ámbar** | Demos Técnicas, Keynote en Sala Oscura | `#0B1120` · `#162032` · `#1E293B` | `#F8FAFC` · `#CBD5E1` · `#94A3B8` | `#F59E0B` · `#27231A` · `#334155` | `Trebuchet MS` + `Segoe UI` |

*Nota de badge*: Todos los temas claros usan texto blanco `#FFFFFF` sobre la pastilla de acento; `midnight_amber` usa `#0B1120` sobre ámbar `#F59E0B` para garantizar contraste WCAG AA superior a 8:1.

---

## 2. Jerarquía de Calidad en 3 Niveles (`Floor` · `Reflex Gates` · `Finish`)

### Nivel 1 — `Floor` (Bloqueante · Validado Deterministamente en `verify_pptx.py --design-audit`)
Cualquier violación produce código de salida distinto de cero y bloquea la entrega:
1. **Contraste WCAG 2.1 AA**: mínimo `>= 4.5:1` en cuerpo (`< 18 pt`) y `>= 3.0:1` en títulos (`>= 18 pt` o negrita `>= 14 pt`) frente a su contenedor o lienzo efectivo.
2. **Tamaño mínimo tipográfico**: `>= 11 pt` en todo texto de contenido, tablas y tarjetas; se admite `9–10 pt` únicamente en banda superior de kicker (`top < 0.85 in`) o pie de página (`top > 6.65 in`). Prohibido `< 9 pt`.
3. **Geometría limpia**: `0` formas `CHEVRON` / `homePlate`; `0` bordes gruesos (`> 1.25 pt`) o heredados sin formato en superficies Bento contenedoras (se admiten bordes finos *hairline* `<= 1 pt` en tarjetas conceptuales y sombras suaves `apply_soft_shadow`); `0` colisiones AABB no autorizadas; `0` desbordamientos de lienzo; `0` objetos/texto invisibles.
4. **Completitud oral**: `100%` de diapositivas con notas del orador `>= 30` caracteres.

### Nivel 2 — `Reflex Gates` (Clichés IA Bloqueados salvo Justificación en Blueprint)
`verify_pptx.py --design-audit` emite avisos estructurales sin consumir tokens LLM si detecta:
- **Fatiga de Kicker / Eyebrow**: no colocar kicker en mayúsculas en el 100 % de las diapositivas. Reservarlo para abrir bloque o transición temática (objetivo **40–60 %** del deck; umbral de alerta `> 70%`). En el resto, pasar `kicker_text=None` a `add_action_header`.
- **Card-in-Card Hell**: prohibido anidar una tarjeta Bento dentro de otra tarjeta Bento (profundidad de contenedor `<= 1`).
- **Side-Stripe Cliché**: prohibido decorar filas o columnas de tarjetas con barras verticales laterales estrechas repetidas (`>= 3` barras por diapositiva). Reservar la barra vertical únicamente para `add_pull_quote` (1 por cita).
- **Monotonía Geométrica y Simetría 3-Columnas Repetitiva**: no encadenar `>= 3` diapositivas consecutivas con la misma huella de cajas. Alternar entre retícula asimétrica `1/3 + 2/3`, `add_open_text_block` sobre lienzo abierto sin cajas, `add_bento_step`, `add_booktabs_table`, `add_kpi_hero` y `add_pull_quote`.
- **Degradados IA Púrpura-Azul y Deriva de Tokens**: evitar `gradFill` violeta-índigo, no superar 3 familias tipográficas por deck y respetar los tokens hex del tema elegido (`--theme`).
- **Presupuesto de Texto Regla 6**: cumplir `altura_requerida <= altura_asignada * 0.95` y evitar partición silábica de palabras largas.

### Nivel 3 — `Finish` (Pulido Editorial y Ritmo Visual)
- **Retícula espacial de `0.125 in`**: usar `snap(...)` de `bento_helpers.py` para alinear márgenes y medianiles ópticos.
- **Preatención 90/10**: mantener al menos el 90 % del texto y superficies en neutros tintados del tema, reservando el acento exclusivamente para cifras Hero, badges numéricos, delta clave y la franja `add_takeaway_strip`.
- **Espacio Negativo (*Whitespace*)**: conservar `>= 25%` de lienzo libre en diapositivas `dense` y `>= 40%` en `anchor` y `breathing`.
