---
name: apuntes-acumulados
description: "Orquesta en 2 fases (Modo A en 1 chat con coordinador/subagentes o Modo B en 2 chats con HANDOFF) la creación y actualización evolutiva de 'Apuntes Acumulados.md' sin relectura masiva en Fase 2."
---

# Generador y Gestor de Apuntes Acumulados en 2 Fases (`apuntes-acumulados`)

Construye, actualiza y evoluciona el documento maestro de estudio (`Apuntes Acumulados.md`) de cualquier asignatura con **máxima calidad, visión conectada, cero relecturas redundantes y mínimo consumo de tokens**, desacoplado en **2 fases verificadas por Puerta 1**:

1. **FASE 1 (Planificación, Auditoría de Evolución, Extractos y Poda de Contexto)**: Con `/plan` + `/boost` (según disponibilidad), aplicando `Extract-Before-Prune`.
2. **FASE 2 (Ejecución Quirúrgica y Unificación en `Apuntes Acumulados.md`)**: Directamente tras **Puerta 1** en **Modo A** (mismo chat o subagente potente limpio) o en **Modo B** (chat nuevo mediante `HANDOFF`).

---

## Cuándo Usar
- Solicitud de crear, unificar o actualizar el documento global `Apuntes Acumulados.md` de una asignatura.
- Incorporación de nuevos temas, ejercicios o exámenes para evaluar qué mantener intacto, qué fusionar y qué añadir.
- Reanudación en Fase 2 mediante contrato `HANDOFF` (en subagente limpio de Modo A o chat nuevo de Modo B).

---

## Modos de Ejecución y Perfiles Portables (Antigravity y Codex)

La skill funciona indistintamente en **Antigravity** y **Codex** usando perfiles de modelo portables (sin depender de nombres comerciales ni herramientas exclusivas):

- **Modo A (Estándar Orquestado en 1 chat)**:
  - Un **coordinador orquestador** (o **modelo eficiente** en Fase 1) audita los materiales —delegando la lectura masiva en un **subagente/modelo eficiente** si hay $>3$ archivos— y presenta el `implementation_plan.md` al usuario (**Puerta 1**).
  - Tras la aprobación en **Puerta 1**:
    * Si el coordinador corre en perfil potente (`coordinador orquestador`), **no ha leído fuentes crudas masivas** y la Fase 1 fue acotada, redacta o actualiza directamente `Apuntes Acumulados.md` en el mismo chat (preservando íntegramente los matices y acuerdos del usuario).
    * Si la Fase 1 fue muy extensa, iterativa (`/grill-me`) o se ejecutó en **modelo eficiente** (o en un entorno sin escalado de modelo dentro del hilo), lanza un **subagente potente limpio** pasándole el contrato `HANDOFF` actualizado (con `Acuerdos de Puerta` y `Extractos verificados en el plan`).
- **Modo B (Reserva Manual en 2 chats)**:
  - Recomendado para ahorro máximo de cuota frontier, sesiones muy largas o entornos sin delegación por subagentes ni cambio de modelo en hilo.
  - **Fase 1** en **modelo eficiente** (`/plan` + `/boost`) $\rightarrow$ **Puerta 1** $\rightarrow$ entrega del `HANDOFF` actualizado para copiar y pegar en un **chat nuevo** con **modelo potente**.

---

## Reglas de Oro Transversales (Obligatorias en Ambas Fases)

1. **Perfil Metodológico Directo**:
   - La Fase 1 propone en `implementation_plan.md` el Perfil Metodológico, las Super-Tablas, las Fórmulas Madre y el Ejemplo Maestro sin rodeos para validación del usuario (salvo invocación expresa de `/grill-me`).
2. **Poda Progresiva y Cero Relectura (*Extract-Before-Prune*)**:
   - **Regla de Solucionados**: Si el Markdown dentro de `Solucionados` ya incluye enunciado y solución, **usa únicamente ese `.md` y NO leas el archivo suelto de enunciados**.
   - **Fase 1 a Fase 2**: La Fase 1 extrae y verifica en el plan las citas literales, ecuaciones madre y datos del Ejemplo Maestro con `ruta#sección`, y descarta archivos redundantes. En la Fase 2 **NO se releen** los PDFs ni apuntes nuevos enteros: se trabaja únicamente con `Apuntes Acumulados.md` (si existe) y el `implementation_plan.md` aprobado, abriendo un documento original solo ante una duda puntual.
3. **Visión Conectada y Evolución Metodológica**:
   - Si un nuevo tema aporta un método general que sustituye o refina uno anterior, **no los dejes duplicados**: unifícalos en una misma Super-Tabla mostrando la conexión.
4. **Economía de Cuota por Perfil**:
   - **Lectura masiva / Inventario (Fase 1)**: **Subagente/modelo eficiente** (cuando aplique umbral) o **modelo eficiente** en Modo B.
   - **Redacción / Unificación (Fase 2)**: **Modelo potente** (o **coordinador orquestador** sin contaminación previa de fuentes crudas).
5. **Detección Automática de Fase**:
   - Petición inicial o `/plan` $\rightarrow$ **FASE 1**.
   - Aprobación en Puerta 1 (Modo A) o pegado del `HANDOFF` (Modo B / subagente) $\rightarrow$ **FASE 2**.
6. **Revisión editorial en Fase 2**: Invoca [`humanizer`](../humanizer/SKILL.md) en modo `apuntes` al redactar y antes de entregar. Limita la revisión a la prosa nueva o fusionada y conserva las Super-Tablas, Fórmulas Madre, notación del profesor y bloques `[INTACTO — NO TOCAR]`.
7. **Citación Limpia en `Apuntes Acumulados.md` (Solo Nombre de Archivo, Cero Rutas)**:
   - **Trazabilidad interna de Fase 1 (`implementation_plan.md` y contrato `HANDOFF`)**: conserva rutas explícitas y anclas `ruta#sección` únicamente para control de alcance y `Extract-Before-Prune`.
   - **Texto de `Apuntes Acumulados.md` (Fase 2)**: **PROHIBIDO** escribir rutas completas del sistema de archivos (`C:\...`, `/Users/...`, subcarpetas) ni enlaces `file:///...` incrustados sobre el texto. Si se cita una fuente (en encabezados, tablas, Reglas de Oro, Ejemplos Maestros o metadatos), usa únicamente el **nombre del archivo** (o su identificador corto + página/sección, p. ej. `L9. Política Monetaria y la Curva de Phillips.md`, `Tarea 10. Sol.md` o `L9, pág. 10`), nunca la ruta entera.

---

## FASE 1: Planificación Analítica, Auditoría de Evolución y Extractos Verificados

### Lectura e Inventario (`Extract-Before-Prune`)

Aplica el umbral de volumen antes de leer materiales nuevos (`Apuntes`, `Ejercicios`, `Solucionados`, `Examenes`), respetando siempre la **Regla de Solucionados**:

- **Con $\le 3$ archivos cortos ($< 15$ páginas en total)**: El planificador lee directamente sin lanzar subagente lector.
- **Con $> 3$ archivos o $\ge 15$ páginas en total**: Delega el inventario de solo lectura en un **subagente/modelo eficiente** (`research` o lector ligero) bajo estas reglas estrictas:
  1. **Alcance mínimo sin `SKILL.md`**: Entrega al subagente lector **únicamente** las rutas autorizadas, las exclusiones (`Regla de Solucionados` incluida) y el esquema de tabla inferior. **Prohibido cargar todo `SKILL.md`** en el lector.
  2. **Prohibido decidir o parafrasear**: El lector **tiene estrictamente prohibido** marcar `[FUSIONAR]`, decidir `[DESCARTADO]`, resumir o parafrasear fórmulas, o recortar enunciados y condiciones.
  3. **Salida literal anclada**: Devuelve el inventario fijo más **citas/extractos literales anclados con `ruta#sección`** (definiciones, notación exacta del profesor, ecuaciones, hipótesis, enunciados íntegros candidatos a Ejemplo Maestro y lista de secciones sin cobertura).
  4. **Criterio del planificador**: El agente principal decide siempre la poda, las fusiones y la estructura; ante cualquier duda o conflicto, lee directamente solo el rango específico citado.

| Archivo | Tipo | Contenido clave y anclas (`ruta#sección`) | Extracto literal / Fórmula exacta | Estado propuesto por planificador |
|---|---|---|---|---|

### Configuración de la Fase 1
- **Perfil recomendado**: **Modelo eficiente** (en Modo B o lecturas directas) o **coordinador orquestador** apoyado en **subagente eficiente** (en Modo A con $>3$ archivos).
- **Comandos / Skills activas**: `/plan` + `/boost` + [`apuntes-acumulados`](SKILL.md) (Fase 1).
- **Restricción de ejecución**: En la Fase 1 **NUNCA se modifica ni se crea todavía `Apuntes Acumulados.md`**. Solo se auditan los materiales, se consolida el artefacto `implementation_plan.md` y se abre **Puerta 1**.

### Paso a Paso de la Fase 1

1. **Verificación de Asignatura e Inspección de Materiales**:
   - Aplica la regla de inicio de `AGENTS.md` (si el curso/asignatura no está claro, pregúntalo).
   - Comprueba si ya existe `.../<Asignatura>/Apuntes Acumulados.md` (o en la subcarpeta de apuntes de la asignatura) y aplica la lectura con `Extract-Before-Prune` y `Regla de Solucionados`.

2. **Auditoría y Extractos Obligatorios en `implementation_plan.md`**:
   Incluye siempre dos secciones obligatorias en `implementation_plan.md`:

   #### A. `Auditoría de Cobertura, Evolución Metodológica y Poda de Contexto`

   - **Caso A — Si `Apuntes Acumulados.md` YA EXISTE (Actualización / Nuevos Temas o Ejercicios)**:
     1. **Lo que YA está y NO hace falta cambiar (`[INTACTO — NO TOCAR]`)**: Lista explícita de bloques, Super-Tablas, Fórmulas Madre y Ejemplos Maestros vigentes que no se tocan (para evitar regenerarlos en Fase 2).
     2. **Unificación Evolutiva y Mejora de Métodos Previos (`[FUSIONAR / MEJORAR MÉTODO]`)**: Evalúa si los nuevos materiales aportan un método más general/directo que refina uno anterior o permiten unificarse en una Super-Tabla existente (ej. nuevas columnas comparativas o eslabones del mismo flujo de examen), detallando exactamente cómo se conectan.
     3. **Lo NUEVO que vale la pena añadir (`[AÑADIR / NUEVO BLOQUE O REGLA DE ORO]`)**: Trampas, casos límite o variantes que pasan a **Reglas de Oro numeradas**, actualizaciones al **Ejemplo Maestro**, o diseño de una nueva **Super-Tabla** y su enlace en el Mapa Modular (`mermaid`).
     4. **Poda de Contexto (`[DESCARTADO — NO LEER EN FASE 2]`)**: Lista explícita de archivos o ejercicios redundantes (repeticiones mecánicas o enunciados sueltos ya incluidos en `Solucionados`).

   - **Caso B — Si es la PRIMERA VEZ que se crea `Apuntes Acumulados.md` en la asignatura**:
     1. **Propuesta Directa del Perfil Metodológico y Conexión de Temas**: Mantén la propuesta directa por defecto (si el usuario invoca `/grill-me`, sigue ese intercambio antes de fijar el perfil). Agrupa los temas conectados en **Super-Tablas** evitando secciones aisladas por cada PDF.
     2. **Selección de Fórmulas Madre, Reglas de Oro y 1 Ejemplo Maestro por Bloque**: Especifica las ecuaciones madre de partida, qué casos especiales se absorben como Reglas de Oro y qué único ejercicio/examen actuará como **Ejemplo Maestro** de cada Super-Tabla.
     3. **Poda de Contexto (`[ARCHIVOS A LEER vs. DESCARTADOS EN FASE 2]`)**: Tabla indicando qué archivos concentran teoría/práctica útil y cuáles quedan descartados.

   #### B. `Extractos Literales y Fórmulas Madre Verificadas` (Obligatoria)
   - Reúne de forma literal (sin parafrasear) la **notación exacta del profesor**, ecuaciones madre verificadas, hipótesis/condiciones límite, definiciones clave de test y los **datos completos del Ejemplo Maestro elegido**, cada uno con su ancla exacta `ruta#sección`.
   - **Objetivo**: Garantizar que la Fase 2 trabaje **sin releer** los PDFs ni apuntes nuevos enteros.

3. **Cierre de la Fase 1 (Puerta 1) y Transición**:
   - Presenta el enlace a `implementation_plan.md` y solicita validación humana (**Puerta 1**):
     * Confirmación de lo `[INTACTO]`, `[FUSIONAR]`, `[AÑADIR]` y `[DESCARTADO]`, recogiendo cualquier matiz o corrección en **`Acuerdos de Puerta`**.
     * Elección de ejecución si procede: continuar en el mismo chat (**Modo A**) o pasar a chat nuevo con **modelo potente** (**Modo B**).
   - Enumera expresamente los exámenes autorizados para la comprobación de cobertura opcional al cierre de Fase 2 (con rutas y rangos de preguntas, o lista vacía si no hay), manteniendo las exclusiones y la `Regla de Solucionados`.
   - Prepara el contrato **`HANDOFF`** (para pasarlo al subagente potente limpio en Modo A si hubo contexto extenso/modelo eficiente, o para copiar y pegar en chat nuevo en Modo B):

```markdown
HANDOFF
- Skill destino / fase: apuntes-acumulados · Fase 2
- Asignatura y ruta base: <CURSO_ASIGNATURA_Y_RUTA_BASE>
- Entradas autorizadas (rutas explícitas): <RUTA_PLAN_APROBADO>; <RUTA_APUNTES_ACUMULADOS_SI_EXISTE>; <RUTAS_EXAMENES_AUTORIZADOS_O_LISTA_VACIA>; <RUTA_SKILL_APUNTES_ACUMULADOS>; <RUTA_SKILL_HUMANIZER>/SKILL.md; <RUTA_SKILL_HUMANIZER>/scripts/audit_humanizer.py
- Entradas prohibidas / descartadas en fases previas: <RUTAS_DESCARTADAS_Y_ENUNCIADOS_REDUNDANTES>; <OTRAS_SKILLS_EXCLUIDAS>
- Salida esperada (ruta + formato): <RUTA_APUNTES_ACUMULADOS_MD> · Markdown
- Restricciones heredadas: Zero-Pollution, originales en solo lectura, Regla de Solucionados, edición quirúrgica en bloques intactos, citas en Apuntes Acumulados.md solo por nombre de archivo (sin rutas completas ni enlaces file:///) y manifiesto <RUTA_MANIFIESTO_FASE2>
- Acuerdos de Puerta (deltas del usuario): <matices, correcciones y decisiones acordadas al aprobar el plan>
- Extractos verificados en el plan: sí (<RUTA_PLAN_APROBADO>#Extractos-Literales); cero relectura de PDFs/apuntes nuevos enteros salvo duda puntual
- Permisos: leer [entradas autorizadas] · crear [apuntes si son nuevos y manifiesto] · editar [Apuntes Acumulados.md según el plan aprobado] · ejecutar [comprobaciones de coherencia y audit_humanizer.py --mode apuntes (0 tokens)] · borrar [solo temporales propios del manifiesto]
- Criterio de finalización: seis principios verificados, bloques intactos conservados, audit_humanizer.py aprobado y documento entregado
- Modo paralelo: no autorizado

Usa la skill /apuntes-acumulados (Fase 2) para ejecutar íntegramente el plan aprobado en:
<RUTA_ABSOLUTA_AL_ARTIFACT_IMPLEMENTATION_PLAN_MD>

Reglas estrictas de ejecución:
1. CERO RELECTURA MASIVA: Trabaja exclusivamente con el plan aprobado (incluyendo su subsección 'Extractos Literales y Fórmulas Madre Verificadas'), los 'Acuerdos de Puerta' y el archivo actual de Apuntes Acumulados (<RUTA_APUNTES_ACUMULADOS_MD>, si existe). NO releas los PDFs/apuntes nuevos enteros; abre un documento original (<LISTA_ARCHIVOS_UTILES>) únicamente ante una duda puntual. Ignora por completo los archivos descartados (<LISTA_ARCHIVOS_DESCARTADOS>).
2. EDICIÓN QUIRÚRGICA (C2): En Caso A (archivo preexistente), edita por bloques/anclas únicamente las secciones [FUSIONAR / MEJORAR MÉTODO] y [AÑADIR], evitando regenerar o alterar las secciones [INTACTO — NO TOCAR].
3. UNIFICACIÓN Y SÍNTESIS MAESTRA: Aplica los 6 Principios Universales e invoca `/humanizer` en modo `apuntes` al redactar y revisar los bloques nuevos o fusionados. Actualiza al final 'Perfil y Reglas de Expansión de la Asignatura'.
4. CITACIÓN LIMPIA SIN RUTAS: En el texto de Apuntes Acumulados.md queda prohibido escribir rutas completas ni enlaces file:///...; cita las fuentes únicamente por el nombre del archivo (o identificador corto + apartado).
```

---

## FASE 2: Ejecución, Síntesis y Edición Quirúrgica

### Ejecución tras Puerta 1 y Edición Quirúrgica (C2)

- **En Modo A**:
  - Si el coordinador en perfil potente **no leyó fuentes crudas masivas** y el hilo sigue limpio, ejecuta directamente la Fase 2 preservando los matices del usuario.
  - Si la Fase 1 fue muy extensa, usó `/grill-me` o corrió en modelo eficiente, delega la Fase 2 a un **subagente potente limpio** entregándole únicamente el `HANDOFF` anterior.
- **En Modo B**: Se ejecuta en **chat nuevo** con **modelo potente** a partir del `HANDOFF`.
- **Regla Anti-Relectura y Humanizer *On-Demand***: Trabaja con `Apuntes Acumulados.md` (si existe), el `implementation_plan.md` aprobado (`Extractos Literales y Fórmulas Madre Verificadas` + `Acuerdos de Puerta`) y [`humanizer`](../humanizer/SKILL.md). **No releas** los PDFs ni apuntes nuevos enteros; abre una fuente autorizada solo de forma puntual ante duda concreta.
- **Regla de Citación Limpia (Solo Nombre de Archivo)**: Al redactar o actualizar `Apuntes Acumulados.md`, no escribas rutas completas ni enlaces `file:///...` sobre el texto; cita cada fuente solo por su nombre de archivo (o título/código corto + página/sección). Reserva las rutas completas únicamente para `implementation_plan.md`, el `HANDOFF` y el mensaje de entrega en el chat.
- **Regla C2 de Edición Quirúrgica (Caso A)**:
  - Cuando `Apuntes Acumulados.md` **ya existe** (especialmente si supera las **300 líneas**), usa **edición quirúrgica por bloques/anclas** (por ejemplo mediante `edit_file` o parche dirigido) **exclusivamente** sobre las secciones marcadas como `[FUSIONAR / MEJORAR MÉTODO]` y `[AÑADIR / NUEVO BLOQUE O REGLA DE ORO]`, además del `Mapa Modular` y el bloque final de metadatos si cambian.
  - **Evita regenerar o reescribir** el archivo entero ni las secciones marcadas como `[INTACTO — NO TOCAR]`.
  - Solo en **Caso B** (primera creación) o reestructuración total aprobada en Puerta 1 redacta el documento completo.
- **Verificación antes del cierre**: Aplica la auditoría y revisión de [`humanizer`](../humanizer/SKILL.md) en modo `apuntes` sobre `Apuntes Acumulados.md`, respetando los bloques editables del plan aprobado.

### Los 6 Principios Universales del Documento (Obligatorios en Fase 2)

Al crear o actualizar `Apuntes Acumulados.md` según el `implementation_plan.md`, aplica rigurosamente estas 6 reglas de diseño para lograr un documento **muy bien desarrollado en su razonamiento pero altamente condensado y conectado**:

#### 1. Arquitectura Modular, Conectada y Evolutiva (Unificación de Temas)
- **No hagas 1 sección aislada por cada PDF de teoría si varios temas están conectados o se resuelven juntos en el examen**. Agrupa los temas que forman un mismo flujo resolutivo dentro de un único bloque o **Super-Tabla**.
- **Evolución y Mejora de Métodos**: Cuando un tema posterior introduzca un método más completo, rápido o general que el visto en los primeros temas, **actualiza y unifica el bloque previo** (explicando cómo el caso simple de los primeros temas es un caso particular del método general) en lugar de mantener dos métodos inconexos.
- Incluye y mantén actualizado al principio un **Mapa Modular (`mermaid`)** que muestre visualmente cómo se conectan los bloques entre sí (qué salidas de un bloque alimentan al siguiente) y deje prevista una caja en línea discontinua para los temas futuros del curso.

#### 2. Teoría Condensada, Razonada y basada en «Fórmulas Madre»
- Condensa la teoría pura al mínimo indispensable para responder preguntas conceptuales o tipo test (usando tablas comparativas limpias).
- **Deriva las fórmulas unas de otras**: En lugar de listar 15 fórmulas sueltas para memorizar, presenta la **Identidad o Ecuación Madre** del bloque (ej. Ley de conservación de flujos $E_0 + \text{Entradas} = \text{Salidas} + E_f$, Ecuación general de beneficio, Restricción presupuestaria o Identidad contable) y muestra en una tabla cómo cada fórmula específica se obtiene despejando una variable de esa ecuación general.

#### 3. El Método Unitario («Super-Tabla» de Resolución por Bloque)
Cada bloque práctico se articula en torno a un **algoritmo único, conectado y repetible**:
- **Paso 0 (Checklist de preparación y filtrado)**: Cómo limpiar datos del enunciado, qué datos son distractores o «no aplican», y qué cálculos previos hacer antes de empezar.
- **La Super-Tabla / Algoritmo Maestro**: Una tabla o secuencia fija de filas y columnas con las fórmulas algebraicas y el razonamiento de cada paso. Si existen variantes del modelo o ampliaciones de nuevos temas (ej. *Full Cost vs. Direct Cost vs. Imputación Racional*, *PMP vs. FIFO*, *Corto Plazo vs. Largo Plazo*, *Economía Cerrada vs. Abierta*), ponlas **en columnas paralelas dentro de la misma Super-Tabla** para ver de un vistazo qué fila cambia y qué fila permanece igual.
- **Chuleta de Consulta Rápida**: Una tabla directa de `«Si la pregunta del examen pide X...» -> «Mira la fila / fórmula Y»`.

#### 4. Prohibido Acumular Listas de Ejercicios: «1 Ejemplo Maestro por Tabla + Reglas de Oro»
- **NO incluyas todos los ejercicios de las hojas de clase resueltos uno tras otro**. Eso alarga el documento innecesariamente y rompe la visión global de la asignatura.
- **Absorción de peculiaridades (Reglas de Oro / Variantes)**: Extrae las **trampas, casos límite o variantes singulares** que enseñan los nuevos ejercicios y exámenes, y redáctalas como **Reglas de Oro numeradas** dentro del método de la Super-Tabla correspondiente.
- **1 Único Ejemplo Maestro Completo por Super-Tabla**: Elige o actualiza/fusiona el ejercicio o caso de examen más completo del bloque y resuélvelo de principio a fin aplicando la Super-Tabla con todas sus columnas y variantes simultáneamente, incluyendo las comprobaciones cruzadas o atajos de verificación.

#### 5. Adaptación Específica según la Naturaleza de la Asignatura
Adapta las columnas y conexiones de cada «Super-Tabla» al tipo de asignatura:

| Tipo de Asignatura | Estructura recomendada del Método Unitario («Super-Tabla») y Conexión entre Temas |
|---|---|
| **Contabilidad de Gestión / Costes** | **Paso 0 (Flujos físicos y PMP/FIFO)** $\rightarrow$ **Super-Tabla Matricial de Costes y PyG** (columnas por sistema de costes unificando temas conectados) $\rightarrow$ **Pie de Tesorería y Preguntas Derivadas** (Precio mínimo, Punto Muerto, Pedidos/Procesos). |
| **Contabilidad Financiera** | **Paso 0 (Calificación del activo/pasivo y cuadro financiero)** $\rightarrow$ **Super-Tabla de Ciclo Contable**: Columna 1 (*Reconocimiento Inicial*), Columna 2 (*Valoración Posterior / Devengo de intereses y amortización al cierre*), Columna 3 (*Baja / Deterioro / Reclasificación*) + **Impacto conectado en Balance y PyG**. |
| **Macroeconomía / Microeconomía** | **Paso 0 (Ecuaciones estructurales y variables exógenas/endógenas)** $\rightarrow$ **Super-Tabla del Modelo**: (1) *Condición de equilibrio por mercado*, (2) *Expresión analítica del equilibrio y multiplicadores*, (3) *Tabla de Perturbaciones / Políticas* ($\Delta$ variable exógena $\rightarrow$ cadena causal con flechas $\uparrow\downarrow$ $\rightarrow$ efecto final en variables clave y gráfico, conectando corto, medio y largo plazo). |
| **Finanzas / Valoración / Estadística** | **Paso 0 (Identificación de distribución / estructura temporal de flujos)** $\rightarrow$ **Super-Tabla de Decisión**: Condición de aplicación $\rightarrow$ Fórmula maestra y parámetros $\rightarrow$ Ajuste por riesgo/impuestos/inflación $\rightarrow$ Criterio de aceptación/rechazo. |
| **Informática / Algoritmos / Sistemas** | **Paso 0 (Precondiciones, representación y límites)** $\rightarrow$ **Super-Tabla de Ejecución** (estado, operación, invariante y coste por paso, con columnas por variante) $\rightarrow$ **Traza Maestra y Verificación** (casos límite, corrección y complejidad, conectando estructuras y algoritmos). |
| **Física / Química / Ingeniería** | **Paso 0 (Sistema, unidades y condiciones de contorno)** $\rightarrow$ **Super-Tabla de Leyes y Balances** (hipótesis, ecuación de conservación, constitución y resolución, con columnas por régimen) $\rightarrow$ **Comprobación Física** (dimensiones, signos, límites y efecto de parámetros, conectando modelos y fenómenos). |

#### 6. Bloque de Persistencia y Plantilla de Expansión al Final del `.md`
Todo archivo `Apuntes Acumulados.md` debe cerrar (y mantener actualizado tras cada Fase 2) con:
1. **Plantilla de Expansión y Conexión para Futuros Bloques**: Una sección lista donde se indique cómo se conectará o fusionará el siguiente tema del programa con las Super-Tablas actuales cuando el usuario lo pida.
2. **Anexo de Trampas Mortales de Examen**: Las 10–12 confusiones más frecuentes que hacen fallar preguntas en los exámenes reales de esa asignatura.
3. **Metadatos del Método (`Perfil y Reglas de Expansión de la Asignatura`)**: Un bloque final estructurado que deje documentado el diseño, las conexiones entre temas y las convenciones del documento para mantener coherencia total en futuras ejecuciones de la Fase 1 y Fase 2.

---

### Extensiones Opcionales bajo Demanda (E3, E5 y E6)

Carga [`references/extensiones_e3_e5_e6.md`](references/extensiones_e3_e5_e6.md) **únicamente bajo demanda** cuando se active alguno de estos flujos:
- **Extensión E3 (Cobertura de Exámenes)**: Si la Fase 1 autorizó exámenes en el `HANDOFF`, prepara copia fija con SHA-256 en el manifiesto y evalúa cobertura en solo lectura (`Cubierta / Parcial / Laguna / Fuera de alcance`); si la lista está vacía, omítela declarándolo expresamente.
- **Extensión E5 (Puente opcional a PDF con /pdf Modalidad C)**: Al entregar el documento, ofrece compilar a PDF editorial con `pdf` Modalidad C; solo si el usuario acepta, genera su `HANDOFF` (para subagente eficiente en Modo A o chat nuevo en Modo B).
- **Extensión E6 (Simuladores Interactivos)**: Actívalo solo si el usuario pide expresamente un simulador o exploración interactiva (`generative_ui` o HTML autocontenido con leyenda obligatoria; plantilla local en `assets/simulador_punto_muerto.html` referenciada desde `references/extensiones_e3_e5_e6.md`).

---

### Cierre de la Fase 2: Entrega del Documento

Una vez completada la redacción o actualización de `Apuntes Acumulados.md` y verificado el cumplimiento de los 6 Principios Universales:

1. **Entrega del Documento**:
   - Informa al usuario en el chat de que el documento maestro ha sido redactado o actualizado, entregando ahí el enlace clicable al archivo y resumiendo las Super-Tablas, fusiones evolutivas y novedades incorporadas (sin incrustar rutas completas ni enlaces `file:///...` dentro del propio `Apuntes Acumulados.md`).
