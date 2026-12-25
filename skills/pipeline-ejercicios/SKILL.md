---
name: pipeline-ejercicios
description: "Orquesta la resolución de ejercicios en 3 fases (Fases 1–2 en el orquestador hasta el paso 3, y Fase 3 siempre separada vía HANDOFF, o 3 chats en Modo B): 1) Planificación y auditoría Extract-Before-Prune, 2) Resolución Markdown en Solucionados, 3) Maquetación y PDF."
---

# Pipeline de Resolución de Ejercicios en 3 Fases (`pipeline-ejercicios`)

Estandariza la resolución de hojas de problemas de cualquier asignatura de `UNI` con **máxima calidad, cero relectura de apuntes y mínimo gasto de tokens**, operando en **Modo A (Orquestado hasta Fase 2 + `HANDOFF` a Fase 3)** por defecto o en **Modo B (Reserva Manual en 3 chats)**. En ambos modos, la **Fase 3** se ejecuta **siempre en un chat nuevo separado del orquestador** mediante `HANDOFF` para garantizar la máxima calidad tipográfica y visual en el PDF generado.

---

## Cuándo Usar
- Invocación de `/pipeline-ejercicios` o solicitud de resolver hojas de ejercicios siguiendo el pipeline en 3 fases.
- Inicio de cualquier fase mediante un bloque `HANDOFF` heredado (Fase 3 en ambos modos, o cualquier fase en Modo B / reanudación).

---

## Modos de Ejecución y Perfiles Portables (Antigravity / Codex)

| Modo | Flujo | Perfiles Portables | Cuándo Usarlo |
|---|---|---|---|
| **Modo A (Estándar — Orquestado hasta Fase 2 + `HANDOFF` a Fase 3)** | `Fase 1` $\rightarrow$ **Puerta 1 (Aprobación humana)** $\rightarrow$ `Fase 2` (en el mismo chat del orquestador) $\xrightarrow{\text{HANDOFF}}$ **`Chat nuevo (Fase 3)`**. | `coordinador orquestador` + `subagente/modelo eficiente` (lectura $>3$ archivos en Fase 1) + `modelo potente` (Fase 2 en orquestador y recomendado en el chat separado de Fase 3). | Flujo habitual: ejecuta automáticamente todo hasta el paso 3 en el mismo hilo, y separa la Fase 3 fuera del orquestador vía `HANDOFF` para máxima calidad del PDF. |
| **Modo B (Reserva Manual en 3 chats)** | `Chat 1 (Fase 1)` $\xrightarrow{\text{HANDOFF}}$ `Chat 2 (Fase 2)` $\xrightarrow{\text{HANDOFF}}$ `Chat 3 (Fase 3)`. | Chat 1: `modelo eficiente` · Chat 2: `modelo potente` · Chat 3: `modelo potente` (recomendado para máxima calidad PDF) o `modelo eficiente`. | Ahorro máximo de cuota de `modelo potente` en Fase 1, entornos sin delegación por subagentes o preferencia del usuario por 3 chats independientes. |

- **Regla de Economía de Cuota y Calidad por Rol**: Prohibido gastar cuota de `modelo potente` directo en inventarios y extracción masiva de $>3$ archivos en la **Fase 1** cuando exista un `subagente/modelo eficiente` disponible. En cambio, la **Fase 3** **no se delega a un subagente del orquestador**: se separa siempre a un **chat nuevo limpio mediante `HANDOFF`** (recomendando `modelo potente` o el elegido por el usuario) para asegurar la máxima calidad en el PDF generado.

---

## Reglas de Oro Transversales (Obligatorias en las 3 Fases)

1. **Inmutabilidad de Contexto (`100% Read-Only`)**:
   - **PROHIBIDO modificar** el archivo original de enunciados, apuntes del profesor ni `Apuntes Acumulados.md`.
   - Salida siempre en archivos **nuevos (`[NEW]`)** dentro de la subcarpeta `Solucionados`.

2. **Poda Progresiva y Cero Relectura (`Extract-Before-Prune`)**:
   - **De Fase 1 a Fase 2**: La Fase 1 audita, descarta archivos irrelevantes y extrae literalmente en la **`Ficha por Ejercicio`** las fórmulas, normas y definiciones con `ruta#sección`. La Fase 2 usa la ficha, abre las fuentes solo ante duda puntual justificada e invoca [`humanizer`](../humanizer/SKILL.md) al redactar el solucionado.
   - **De Fase 2 a Fase 3**: La Fase 3 **SOLO lee el nuevo `.md` solucionado** (`<Nombre>. Sol.md`), la skill [scientific-dataviz](../scientific-dataviz/SKILL.md) si hay figuras, [`pdf`](../pdf/SKILL.md) (Modalidad A) y el [auditor compartido](../humanizer/scripts/audit_humanizer.py) en solo lectura sobre el PDF final. No lee apuntes, enunciados originales, planes anteriores ni la guía de `humanizer`, y **tiene prohibido reescribir soluciones con LLM**.

3. **Política de Modelos (*Future-Proof*)**:
   - **Fase 1 (lectura/auditoría $>3$ archivos)**: `subagente/modelo eficiente` (o `modelo eficiente` en Modo B).
   - **Fase 2 (resolución y verificación en sandbox)**: `modelo potente` (en Modo B, recomienda usar `modelo potente` en el nuevo chat y entrega directamente el `HANDOFF` de Fase 2 dando por aprobada la Puerta 1).
   - **Fase 3 (maquetación y PDF en chat separado vía `HANDOFF`)**: `modelo potente` recomendado para máxima calidad tipográfica, visual y de compilación en el PDF (pregunta o recomienda al usuario abrir un chat nuevo fuera del orquestador con dicho modelo).

4. **Detección Automática de Fase**:
   - Petición inicial o `/plan` $\rightarrow$ **FASE 1** (en Modo A avanza tras la Puerta 1 hasta completar la **Fase 2**, y se detiene antes de la Fase 3 entregando el `HANDOFF`).
   - Ejecución de `implementation_plan.md` aprobado o `HANDOFF` de Fase 2 $\rightarrow$ **FASE 2** (al cerrarla, entrega siempre el `HANDOFF` de Fase 3).
   - Conversión a PDF o a un fuente `.typ` de un `.md` de `Solucionados` o `HANDOFF` de Fase 3 $\rightarrow$ **FASE 3** (siempre en ejecución independiente separada del orquestador).

---

## FASE 1: Planificación Analítica, `Extract-Before-Prune` y Diseño Técnico

### Inventario y Extracción (`Extract-Before-Prune`)

- **Si hay $>3$ archivos** (o volumen amplio $>15$ páginas): delega la lectura inicial a un **subagente lector ligero/eficiente** de solo lectura (`research` o subagente equivalente).
  - **Restricciones estrictas del subagente lector**: recibe **únicamente** las rutas autorizadas, las exclusiones de la matriz, la **Regla de Solucionados** (usar el Markdown que ya contiene enunciado y solución descartando el enunciado redundante) y el esquema de retorno. **PROHIBIDO cargar este `SKILL.md` completo**, **PROHIBIDO resumir, parafrasear fórmulas, recortar enunciados o decidir podas definitivas**.
  - Devuelve la tabla de inventario fija **junto con extractos verbatim** (`ruta#sección`, ecuaciones exactas con la notación del profesor, criterios y enunciados íntegros):

| Archivo | Tipo | Contenido clave y extractos (`ruta#sección`) | Estado de cobertura | Motivo de descarte |
|---|---|---|---|---|

- **Si hay $\le 3$ archivos** (cortos): el coordinador/planificador lee directamente sin lanzar subagente lector.
- El coordinador/planificador decide siempre la poda definitiva y la estructura del plan.

### Configuración de la Fase 1
- **Perfil recomendado**: `subagente/modelo eficiente` (en Modo A, el `coordinador orquestador` delega la extracción si $>3$ archivos).
- **Comandos / Skills activas**: `/plan` + `/boost` + consulta obligatoria de [`ejercicios`](../ejercicios/SKILL.md).
- **Restricción de ejecución**: En la Fase 1 **NUNCA se crea el archivo final de soluciones ni se realizan precálculos numéricos**. Solo se auditan fuentes, se extraen fórmulas literales, se crea `implementation_plan.md` y se cierra **Puerta 1** (en Modo B, aprobada por defecto entregando el `HANDOFF` de Fase 2 directamente).

### Paso a Paso de la Fase 1

1. **Verificación de Asignatura y Rutas**:
   - Aplica la regla de inicio de `AGENTS.md` (si el curso/asignatura no está implícito en la ruta dada, pregúntalo).
   - Identifica la ruta del archivo de enunciados origen:
     `.../<Asignatura>/Ejercicios/Markdown AI/<Nombre>.md` (o `.../Ejercicios/<Nombre>.md`).
   - Determina la ruta exacta `[NEW]` donde la Fase 2 creará el solucionado dentro de `Solucionados` manteniendo el mismo nombre base (`<Nombre>. Sol.md` o `<Nombre>.md` según la convención de la carpeta):
     `.../<Asignatura>/Ejercicios/Solucionados/Markdown AI/<Nombre>. Sol.md`

2. **Auditoría Crítica de Cobertura Documental (Obligatoria en el Plan)**:
   - Lee la fuente de enunciado no redundante elegida con la `Regla de Solucionados` y los materiales de apoyo indicados (ej. `Apuntes AG`, `Apuntes Acumulados.md`, diapositivas).
   - En `implementation_plan.md`, incluye la sección **`Auditoría de Cobertura Documental y Poda de Contexto`** detallando:
     - **Referencias exactas útiles por ejercicio**: archivo y `ruta#sección` que cubren cada apartado.
     - **Archivos o secciones descartados**: lista explícita de materiales iniciales sin cobertura útil para estos problemas (la Fase 2 los ignorará por completo).
     - **Lagunas teóricas o casos especiales no cubiertos**: apartados o trampas que faltan en los apuntes de clase y criterio para resolverlos en Fase 2.

3. **Diseño Técnico en `implementation_plan.md`: `Ficha por Ejercicio` Obligatoria**:
   - **ELIMINADO cualquier precálculo numérico en Fase 1.** Toda comprobación numérica se ejecutará con código en sandbox durante la **Fase 2**.
   - Para cada ejercicio de la hoja, incluye una **`Ficha por Ejercicio`** obligatoria con 3 bloques exactos:
     1. **Enunciado literal íntegro** (o referencia exacta de líneas `[L_inicio–L_fin]` al archivo de enunciado no redundante cuando sea muy extenso, sin recortes ni parafraseos).
     2. **Fórmulas y normas literales extraídas de los apuntes con `ruta#sección`** (notación exacta del profesor, definiciones, unidades, criterios contables/normativos aplicables y estructura de tablas/asientos exigida por [`ejercicios`](../ejercicios/SKILL.md)).
     3. **Lagunas o trampas teóricas** (casos límite, supuestos implícitos y modo de resolución riguroso en Fase 2).
   - Marca los archivos originales como `[READ-ONLY]` y el único archivo a crear en Fase 2 como `[NEW] .../<Asignatura>/Ejercicios/Solucionados/Markdown AI/<Nombre>. Sol.md`.

4. **Cierre de la Fase 1 (Puerta 1)**:
   - Presenta el enlace al artefacto `implementation_plan.md` y resume los puntos o erratas detectadas.
   - **En Modo A (Orquestado)**: pasa directamente a ejecutar la **Fase 2** con `modelo potente`(orquestador), o lanzando un subagente potente limpio con el `HANDOFF` interno siguiente en caso de ser solicitado.
   - **En Modo A y B (Reserva Manual — Puerta 1 aprobada por defecto)**: asume **Puerta 1 aprobada por defecto** sin pedir confirmación previa bloqueante (si el usuario desea ajustes, los añadirá como comentarios en `implementation_plan.md`), recomienda `modelo potente` para el nuevo chat y **entrega directamente el Prompt de Transición a la Fase 2 (`HANDOFF`)** listo para copiar y pegar (incluyendo instrucción de respetar cualquier comentario añadido por el usuario en `implementation_plan.md`):

```markdown
HANDOFF
- Skill destino / fase: pipeline-ejercicios · Fase 2, con ejercicios según la matriz
- Asignatura y ruta base: <CURSO_ASIGNATURA_Y_RUTA_BASE>
- Entradas autorizadas (rutas explícitas): <RUTA_PLAN_APROBADO>; <RUTA_FUENTE_ENUNCIADO_NO_REDUNDANTE_SOLO_SI_HAY_RANGO_DE_LINEAS_O_DUDA>; <RUTAS_SKILL_PIPELINE_Y_EJERCICIOS>; <RUTA_SKILL_HUMANIZER>/SKILL.md; <RUTA_SKILL_HUMANIZER>/scripts/audit_humanizer.py
- Entradas prohibidas / descartadas en fases previas: <RUTAS_APUNTES_TEORICOS_COMPLETOS_DESCARTADOS_Y_ENUNCIADOS_REDUNDANTES>
- Salida esperada (ruta + formato): <RUTA_DESTINO_SOLUCIONADOS_MD> · Markdown nuevo
- Restricciones heredadas: Zero-Pollution, originales en solo lectura, Regla de Solucionados, cero relectura de apuntes teóricos y manifiesto <RUTA_MANIFIESTO_FASE2>
- Permisos: leer [entradas autorizadas] · crear [solucionado nuevo, manifiesto y temporales registrados] · editar [solo salidas propias de esta fase] · ejecutar [verificación numérica en sandbox y audit_humanizer.py (0 tokens)] · borrar [solo temporales propios del manifiesto]
- Criterio de finalización: ejercicios completos, cálculos comprobados en sandbox, revisión editorial + audit_humanizer.py aprobados sin pérdida de pasos intermedios, fuentes conservadas y enlace al solucionado
- Acuerdos de Puerta (deltas del usuario): <PUERTA_1_APROBADA_POR_DEFECTO_APLICAR_COMENTARIOS_EN_EL_PLAN_SI_LOS_HAY>
- Extractos verificados en el plan: sí · <RUTA_PLAN_APROBADO>#Ficha-por-Ejercicio (cero relectura de apuntes teóricos)
- Modo paralelo: <autorizado (Orchestrator / Piloto E1: unidades independientes, máx. 2 rondas, shards exclusivos y verificación en sandbox) | no autorizado>

Usa las skills /ejercicios y /pipeline-ejercicios (Fase 2) para ejecutar íntegramente el plan de resolución (aplicando cualquier comentario o ajuste que el usuario haya añadido al artefacto) en:
<RUTA_ABSOLUTA_AL_ARTIFACT_IMPLEMENTATION_PLAN_MD>

Reglas estrictas de ejecución:
1. INMUTABILIDAD (READ-ONLY): NO modifiques ninguno de los archivos de contexto ni el archivo original de enunciados.
2. CERO RELECTURA DE APUNTES: Trabaja con la `Ficha por Ejercicio` y extractos literales verificados del plan aprobado (y el rango de líneas del enunciado no redundante si la ficha lo referencia). NO vuelvas a leer los apuntes teóricos completos ni los archivos descartados (<LISTA_ARCHIVOS_DESCARTADOS>).
3. VERIFICACIÓN EN SANDBOX Y SALIDA NUEVA: Verifica todos los cálculos numéricos con código en sandbox, invoca `/humanizer` en modo `ejercicios` y redacta paso a paso conservando tablas de 2 columnas y notación oficial en:
   <RUTA_DESTINO_SOLUCIONADOS_MD>
4. REVISIÓN EDITORIAL ANTES DE FASE 3: Aplica la auditoría y revisión de `/humanizer` en modo `ejercicios` a `<RUTA_DESTINO_SOLUCIONADOS_MD>`. Conserva todos los pasos intermedios guía.
5. Al terminar, detente antes de la Fase 3 y entrega siempre el `HANDOFF` de Fase 3 para ejecutar la maquetación a PDF en un chat nuevo separado del orquestador.
```

---

## FASE 2: Ejecución Rigurosa, Verificación en Sandbox y Creación del Markdown

### Configuración de la Fase 2
- **Entorno**: en **Modo A**, `modelo potente` en el mismo chat tras Puerta 1 (directo o vía subagente potente limpio); en **Modo B**, **chat nuevo** con el modelo elegido por el usuario.
- **Skills activas**: [`ejercicios`](../ejercicios/SKILL.md) + `pipeline-ejercicios` (Fase 2).

### Piloto E1 de Resolución Paralela Opcional (Orchestrator o Boletines Masivos)
Aplica cuando el usuario lo autoriza expresamente (directamente en la petición o en el campo `Modo paralelo` del `HANDOFF`, por ejemplo para orquestar con **Argon Orchestrator** o en boletines masivos/complejos con ejercicios independientes). Cuando el `HANDOFF` autorice el modo paralelo, carga bajo demanda [`references/piloto_e1_paralelo.md`](references/piloto_e1_paralelo.md) (o el esquema de orquestación paralelo indicado, manteniendo shards exclusivos por ejercicio, copia fija SHA-256 o recálculo en sandbox, máximo 2 rondas de corrección, repliegue secuencial ante fallos y manifiesto). En ausencia de autorización expresa, ejecuta en modo secuencial.

### Paso a Paso de la Fase 2

1. **Lectura Selectiva sin Relectura de Apuntes**:
   - Lee el artefacto `implementation_plan.md` aprobado (con su `Ficha por Ejercicio` y `Acuerdos de Puerta`).
   - **NO vuelvas a leer los apuntes teóricos** ni los archivos descartados. Abre la fuente de enunciado no redundante únicamente en las líneas referenciadas por la ficha (o un original solo ante duda puntual justificada), siempre en modo `Read-Only`.

2. **Resolución Exhaustiva y Verificación en Sandbox**:
   - Invoca [`humanizer`](../humanizer/SKILL.md) en modo `ejercicios` y crea `[NEW] <Nombre>. Sol.md` en `Solucionados` aplicando [`ejercicios`](../ejercicios/SKILL.md) y su **regla contable** (única fuente de verdad en contabilidad/finanzas). Usa la guía de estilo para los planteamientos, las explicaciones, las lagunas y los bloques `>`.
   - **Verificación obligatoria con código en sandbox**: recalcula y valida todas las operaciones numéricas, signos, unidades y cuadres antes de cerrar el archivo.
   - Incluye para cada ejercicio:
     - **Enunciado íntegro original** sin recortes.
     - **Fase 1 del ejercicio (Planteamiento y Estandarización de Datos)**: unidad de análisis ($q$), horizonte temporal, normativa/definiciones literales del plan y Fórmula Madre.
     - **Fase 2 del ejercicio (Resolución Directa Paso a Paso)**: tablas de 2 columnas (`Concepto/Fórmula | Resultado y desglose`) según `ejercicios/SKILL.md` y bloques de cita (`>`) para conclusiones clave y resolución razonada de las lagunas detectadas.
     - **Síntesis Metodológica / Tabla Maestra Final**: resumen de fórmulas y reglas de oro al final del documento.

3. **Revisión editorial y simplificación proporcional antes del `HANDOFF` de Fase 3**:
   - Aplica la auditoría y revisión de [`humanizer`](../humanizer/SKILL.md) en modo `ejercicios` sobre `<RUTA_DESTINO_SOLUCIONADOS_MD>`.
   - Revisar la extensión y simplificar redundancias (con modelo potente). Conserva los enunciados literales, las tablas, las fórmulas, los resultados y todos los pasos intermedios guía: mantén el enunciado íntegro, los planteamientos esenciales, los pasos intermedios y fórmulas que permiten seguir el cálculo, las comprobaciones normativas o de cuadre y las aclaraciones de erratas o lagunas.
   - **Sin límite rígido de líneas**: aplica una simplificación proporcional al número y complejidad de los ejercicios de la hoja (no impongas recortes fijos a un número de líneas que obliguen a perder contenido relevante en hojas extensas, pero sí haz una valoracion crítica de si es estrictamente necesario o no).

4. **Cierre de la Fase 2 y Entrega del `HANDOFF` para Fase 3 (Fin del Orquestador)**:
   - Verifica que ningún archivo de contexto haya sido modificado y muestra el enlace cliqueable a `<Nombre>. Sol.md`.
   - **En ambos modos (Modo A y Modo B)**: **NO lances ningún subagente para la Fase 3** ni compiles el PDF dentro del chat orquestador. Detén aquí la ejecución orquestada, pregunta/recomienda abrir un **chat nuevo separado del orquestador** con **`modelo potente`** (para máxima calidad tipográfica, visual y de compilación en el PDF generado, o el modelo/intensidad que prefiera el usuario) y entrega siempre el **Prompt de Transición a la Fase 3** listo para copiar y pegar:

```markdown
HANDOFF · pipeline-ejercicios · Fase 3 (/pdf Modalidad A)
- Asignatura: <CURSO_Y_ASIGNATURA>
- Fuente única (lista blanca): <RUTA_DESTINO_SOLUCIONADOS_MD>
- Salidas: <RUTA_DESTINO_SOLUCIONADOS_TYP> y <RUTA_DESTINO_SOLUCIONADOS_PDF>
- Entrega: PDF local y fuente editable `.typ` según /pdf (Regla C1)
- Deltas del usuario: <ACUERDOS_DE_FORMATO_O_ENTREGA_SI_LOS_HAY_O_NINGUNO>

/pdf
Ejecuta la Fase 3 de /pipeline-ejercicios con /pdf (Modalidad A clásica) y /scientific-dataviz si hay figuras usando exclusivamente la fuente única anterior (sin leer apuntes, enunciados ni planes previos, y sin reescribir las soluciones). Sigue las reglas de la sección Fase 3 de la skill (rutas libres/versionadas sin sobrescribir PDFs preexistentes, compilación con Typst, revisión de solo lectura con audit_humanizer.py sobre el PDF, conservación C1 y limpieza de auxiliares propios).
```

---

## FASE 3: Maquetación y compilación a PDF

Aplica `/pdf` (Modalidad A) con **Typst** como compilador único.

### Configuración de la Fase 3
- **Entorno**: **chat nuevo independiente** (separado del orquestador tanto en Modo A como en Modo B), iniciado con el `HANDOFF` generado al cierre de la Fase 2.
- **Modelo recomendado**: `modelo potente` (para máxima calidad tipográfica, estética y validación visual del PDF generado; o el modelo e intensidad elegidos por el usuario).
- **Skills activas**: [`pdf`](../pdf/SKILL.md) (Modalidad A) + `pipeline-ejercicios` (Fase 3). Si hay gráficas o diagramas, añade [scientific-dataviz](../scientific-dataviz/SKILL.md) como herramienta de representación, sin incorporar fuentes de contenido.

### Paso a Paso de la Fase 3

1. **Lectura Aislada de Mínimo Consumo**:
   - Lee **exclusivamente** el archivo `<Nombre>. Sol.md` generado en la Fase 2 como fuente de contenido. Consulta [`pdf`](../pdf/SKILL.md) (Modalidad A) y, para figuras, [`scientific-dataviz`](../scientific-dataviz/SKILL.md).

2. **Generación del fuente editable**:
   - Elige rutas libres para `<Nombre>. Sol.typ` y `<Nombre>. Sol.pdf` en la carpeta de entrega indicada por el usuario o, por defecto, en `Solucionados`. Si alguna salida prevista ya existe, usa un sufijo común de versión libre (`_v2`, `_v3`, ...). La sobrescritura de un `.pdf` preexistente requiere confirmación expresa. Crea un directorio temporal exclusivo dentro del **`scratch/` de esta nueva sesión** (o en `.tmp_manifests/` del workspace si se ejecuta desde Codex/ChatGPT) para el manifiesto, logs e imágenes de revisión, y registra todas las rutas creadas por esta ejecución.
   - Usa B1 · A clásica y convierte las gráficas y diagramas en PDF vectorial con `scientific-dataviz` (preset `pdf_a`). Aplica la guía y la plantilla de [`pdf`](../pdf/SKILL.md) (Modalidad A), incrustando el preámbulo de `academic.typ` para que el `.typ` sea autocontenido.

3. **Compilación local con Typst**:
   - Compila el `.typ` a PDF ejecutando `typst compile` de forma directa (sin `&`, `Set-Location` ni `;`/`&&`):
     ```powershell
     typst compile "<RUTA_DESTINO_SOLUCIONADOS_TYP>" "<RUTA_DESTINO_SOLUCIONADOS_PDF>"
     ```
   - Verifica código de salida `0` y PDF no vacío. Registra las salidas y revisa todas las páginas. Ejecuta en solo lectura `python "<RUTA_SKILL_HUMANIZER>\scripts\audit_humanizer.py" --mode ejercicios --input "<RUTA_DESTINO_SOLUCIONADOS_PDF>"` y comprueba que no queden restos de Markdown ni muletillas de chatbot.

4. **Cierre de la Fase 3 (Regla C1 — Conservación por Defecto)**:
   - Tras validar, conserva el fuente editable `.typ`, el PDF y los recursos que necesita el fuente. Aplica la limpieza común de `/pdf` y conserva cualquier diagnóstico de fallo pendiente.
   - Presenta enlaces cliqueables al **PDF validado y al fuente editable** e informa en una sola línea: *"Se conservan tanto el PDF validado como el fuente editable; si prefieres eliminar el fuente, pídemelo expresamente."* (**Sin pregunta bloqueante obligatoria.**)
   - Si el usuario ya había ordenado eliminar el fuente editable o lo solicita después expresamente, borra únicamente el fuente propio creado en esta ejecución (verificando ruta y pertenencia al directorio autorizado) y comprueba que el `.pdf` sigue disponible.
   - Ante un fallo final de compilación, enlaza el fuente y el `.log` de diagnóstico e informa del estado real.

---

## Puente Opcional al Cierre de Fase 2 o Fase 3

Después de entregar los archivos de la fase, ofrece opcionalmente incorporar sus métodos a los apuntes acumulados. Si el usuario elige continuar en un chat nuevo (Modo B), entrega el conector `HANDOFF` correspondiente:

```text
HANDOFF
- Skill destino / fase: apuntes-acumulados · Fase 1
- Asignatura y ruta base: <CURSO_ASIGNATURA_Y_RUTA_BASE>
- Entradas autorizadas (rutas explícitas): <RUTA_SOLUCIONADO_MD_CON_ENUNCIADO>; <RUTA_APUNTES_ACUMULADOS_SI_EXISTE>; <RUTA_SKILL_APUNTES_ACUMULADOS>
- Entradas prohibidas / descartadas en fases previas: <RUTAS_DESCARTADAS>; <ENUNCIADO_REDUNDANTE_Y_OTRAS_SKILLS>
- Salida esperada (ruta + formato): <RUTA_PLAN_AUDITORIA> · Markdown
- Restricciones heredadas: Zero-Pollution, originales en solo lectura, Regla de Solucionados y manifiesto <RUTA_MANIFIESTO_DESTINO>
- Permisos: leer [entradas autorizadas] · crear [plan y manifiesto] · editar [plan propio] · ejecutar [inventario y auditoría] · borrar [solo temporales propios del manifiesto]
- Criterio de finalización: propuesta de unificación y poda, validación del usuario y paso a Fase 2
- Acuerdos de Puerta (deltas del usuario): <MATICES_DEL_USUARIO_O_NINGUNO>
- Extractos verificados en el plan: pendiente de generar en Fase 1 de apuntes-acumulados
- Modo paralelo: no autorizado
```
