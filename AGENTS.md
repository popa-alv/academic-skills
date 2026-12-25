# Reglas Generales de Agente - Espacio de Trabajo Académico

Este espacio de trabajo engloba todos los cursos y asignaturas universitarias. Sigue el estándar `.agents/skills` (sincronizado mediante unión nativa a `skills/`) para registrar habilidades, procedimientos y guías transversales a todos los proyectos y asignaturas.

> **Función Principal de este Archivo**: Este documento opera como el **Filtro Inicial de Enrutamiento y Poda de Contexto** (*Context Gatekeeper*). Su objetivo es clasificar de inmediato la intención del usuario para saber con exactitud qué skill activar, **evitando lecturas masivas de archivos y ahorrando tokens desde el primer turno**.

---

## REGLA DE INICIO DE INTERACCIÓN

> **Antes de realizar o plantear cualquier tarea, proyecto o código, el agente DEBE preguntar explícitamente al usuario a qué curso y asignatura se refiere**, salvo que el usuario lo haya indicado claramente en el mensaje inicial o el contexto de la carpeta actual sea inequívoco.
> Las tareas de **mantenimiento transversal del workspace** y los prompts **`HANDOFF` que ya declaran curso/asignatura y fase** quedan exceptuados de esta pregunta. Usa el alcance y la fase declarados en el encargo. En mantenimiento transversal, trata las skills como archivos a editar y limita la lectura a los componentes afectados y a las comprobaciones estáticas autorizadas.
> *Ejemplo de pregunta inicial:*  
>> *"¿Para qué curso y asignatura es este proyecto/tarea?"*

---

## CATÁLOGO CONDENSADO DE SKILLS DISPONIBLES

Descripciones operativas extraídas de cada `SKILL.md` para discernir su propósito sin necesidad de abrir sus archivos:

1. **`apuntes-acumulados`** (`.agents/skills/apuntes-acumulados/SKILL.md`):
   - **Propósito**: Creación, actualización y unificación evolutiva del documento maestro `Apuntes Acumulados.md` siguiendo el estándar híbrido O4 (Modo A orquestado en 1 chat con puerta humana, o Modo B en 2 fases en chats independientes).
   - **Mecánica clave**: En Modo A, Fase 1 extrae contenido *verbatim* bajo la regla `Extract-Before-Prune` (con subagente lector ligero si supera el umbral mínimo), el coordinador/modelo potente decide `[FUSIONAR]` y podas, y somete el plan a puerta de aprobación antes de redactar la Fase 2 (Super-Tablas, Fórmulas Madre y 1 Ejemplo Maestro por bloque). En Modo B, Fase 1 y Fase 2 corren en chats independientes mediante `HANDOFF`. Al finalizar la Fase 2, pregunta expresamente al usuario si desea generar las tarjetas Anki, sin ejecutarlas de forma automática.
2. **`ejercicios`** (`.agents/skills/ejercicios/SKILL.md`):
   - **Propósito**: Resolución directa, simple, rigurosa y visualmente elegante de problemas y ejercicios de clase.
   - **Mecánica clave**: Adopta estrictamente la terminología, notación y métodos de las transparencias/apuntes del profesor, estructurando cada ejercicio en planteamiento y desarrollo en tablas de 2 columnas (`Concepto/Fórmula | Resultado y desglose`).
3. **`pdf`** (`.agents/skills/pdf/SKILL.md`):
   - **Propósito**: Maquetación de soluciones, apuntes e informes desde Markdown aprobado a PDF local y fuente editable `.typ` usando **Typst** como compilador único oficial.
   - **Mecánica clave**: Modalidades A (ejercicios), B (informes/proyectos) y C (compendios), asegurando compilación *Zero-Error* con `typst compile` y consulta previa antes de compilar en local cuando sea directo. Integra gráficos vectoriales generados con `scientific-dataviz`.
4. **`pipeline-ejercicios`** (`.agents/skills/pipeline-ejercicios/SKILL.md`):
   - **Propósito**: Orquestación integral del flujo de resolución de hojas completas de ejercicios en 3 fases bajo estándar O4 (Modo A orquestado en 1 chat con subagentes limpios y puertas humanas, o Modo B en chats independientes).
   - **Mecánica clave**: Fase 1 (Plan analítico y extracción *verbatim* con `Extract-Before-Prune` + Puerta 1) $\rightarrow$ Fase 2 (Resolución exhaustiva en nuevo `.md` dentro de `Solucionados` con `modelo potente de redacción`, respetando inmutabilidad + Puerta 2) $\rightarrow$ Fase 3 (Maquetación en fuente editable y compilación a `.pdf` delegada a `subagente/modelo eficiente` aislado, conservando por defecto la fuente editable). En Modo B, cada fase salta de chat mediante `HANDOFF`.
5. **`slides`** (`.agents/skills/slides/SKILL.md`):
   - **Propósito**: Creación, réplica y adaptación de presentaciones profesionales para Google Slides y PowerPoint (`.pptx`) con capas vectoriales 100% editables y notas del orador completas bajo estándar O4 (Modo A orquestado en 1 chat o Modo B en 2 fases en chats independientes).
   - **Mecánica clave**: En Modo A, Fase 1 audita tokens/diseño base y narrativa con puerta de aprobación humana; Fase 2 delega la compilación del `.pptx` nativo (sin fotos con texto pegado) y la verificación técnica (`verify_pptx.py`) a subagente/modelo eficiente, limpiando temporales propios del manifiesto y conservando los generadores. En Modo B, Fase 1 genera el `HANDOFF` y Fase 2 compila en chat nuevo. Se apoya en `scientific-dataviz` para figuras vectoriales o de alta resolución en diapositivas.
6. **`proyecto`** (`.agents/skills/proyecto/SKILL.md`):
   - **Propósito**: Orquestación integral del ciclo de vida de proyectos, estudios de caso, memorias, ensayos e informes académicos universitarios bajo estándar O4 (Modo A en 2 Macro-Sesiones reanudables, o Modo B en 4 fases en chats independientes).
   - **Mecánica clave**: Arquitectura obligatoria en 4 carpetas raíz fijas (`00_Fuentes_y_Datos`, `01_Borradores_Markdown`, `02_Compilacion_Typst`, `03_Entregables_Finales_PDF`; en proyectos previos con `02_Compilacion_LaTeX` se conserva compatibilidad) y mantenimiento continuo de `Informacion_Acumulada.md` y `Estado_Proyecto.md` con trazabilidad literal (`ruta#sección`). En Modo A: Macro-Sesión 1 (`F1+F2` con `Extract-Before-Prune` y Puertas 1 y 2) $\rightarrow$ Macro-Sesión 2 (`F3` blindada en contexto limpio con `modelo potente de redacción` sin delegar prosa a modelos ligeros + Puerta 3 $\rightarrow$ `F4` en `subagente/modelo eficiente` aislado para maquetación y PDF). En Modo B, las 4 fases corren en chats independientes vía `HANDOFF`. Integra `scientific-dataviz` para figuras analíticas vectoriales (`.pdf`) en `00_Fuentes_y_Datos`.
7. **`anki-generator`** (`.agents/skills/anki-generator/SKILL.md`):
   - **Propósito**: Conversión de apuntes acumulados, super-tablas, fórmulas madre y ejercicios en tarjetas de repetición espaciada Anki de alta retención con soporte oficial MathJax/LaTeX, oclusiones Cloze y exportación a TSV multi-notetype o scripts Python (`genanki`).
   - **Mecánica clave**: Se activa bajo invocación explícita (`/anki-generator`) o tras finalizar la Fase 2 de `apuntes-acumulados`. **Regla de no-automatización**: Al terminar la Fase 2 de `apuntes-acumulados`, el modelo pregunta expresamente al usuario si desea generarlas, pero **nunca las genera de forma automática sin confirmación previa**.
8. **`scientific-dataviz`** (`.agents/skills/scientific-dataviz/SKILL.md`):
   - **Propósito**: Diseño y generación de figuras, diagramas analíticos y gráficas vectoriales de calidad de publicación científica internacional (estilo Nature, IEEE, ACM) en Python (matplotlib, seaborn) y Typst.
   - **Mecánica clave**: Recurso transversal integrado de soporte visual para `proyecto`, `pdf` y `slides`. Garantiza paletas universales accesibles para daltonismo (Okabe-Ito, viridis), sincronización tipográfica (Computer Modern), alta tasa datos-tinta de Tufte y exportación vectorial nativa (`.pdf` para memorias/documentos Typst, `.png` obligatorio $\ge 300\text{ DPI}$ para slides).
9. **`systematic-debugging`** (`.agents/skills/systematic-debugging/SKILL.md`):
   - **Propósito**: Metodología científica de depuración de software y resolución de bugs guiada por TDD, aislamiento causal y verificación sin regresiones para código y prácticas de laboratorio.
   - **Mecánica clave**: Activación exclusivamente **bajo demanda** cuando el usuario lo solicite expresamente (`/systematic-debugging` o cuando reporte un fallo de tests/ejecución y pida depuración). Aplica con rigor sus 5 Reglas Inviolables: Red First (test de reproducción mínimo que falla antes de tocar código de producción), causa raíz vs. síntoma, parche quirúrgico mínimo (cero refactor ajeno), doble verificación (rojo $\rightarrow$ verde) y suite completa contra regresiones con ficha post-mortem.

10. **`humanizer`** (`.agents/skills/humanizer/SKILL.md`):
   - **Propósito**: Redactar y pulir prosa académica en español o inglés conservando hechos, notación y estructura. Se puede invocar directamente como `/humanizer` o `$humanizer`.
   - **Mecánica clave**: Guía editorial y auditor local compartido. Los flujos de redacción autorizados la invocan antes de escribir y la usan al revisar el Markdown. En maquetación se puede usar el auditor para revisar el PDF en solo lectura.

11. **`deep-research`** (`.agents/skills/deep-research/SKILL.md`):
   - **Propósito**: Investigación profunda multi-agente mediante subagentes paralelos que buscan, contrastan y verifican fuentes primarias para elaborar síntesis rigurosas con citas.
   - **Mecánica clave**: Se activa bajo demanda para investigaciones complejas o de forma integrada desde `/proyecto` en la Macro-Sesión 1 (Fases 1–2) al iniciar un proyecto que requiera búsqueda y comprobación de fuentes externas antes de consolidar `Registro_Fuentes.md`.

---

## MODOS DE EJECUCIÓN: ORQUESTADO EN 1 CHAT (MODO A) vs. FASES EN DISCO (MODO B)

Las skills multi-fase (`apuntes-acumulados`, `pipeline-ejercicios`, `slides` y `proyecto`) operan bajo el estándar híbrido **O4**, con contratos verificables en disco compatibles tanto con **Antigravity** como con **Codex**:

- **Modo A — Orquestado en 1 Chat (predeterminado cuando el entorno soporta subagentes)**:
  - Las fases corren dentro de un mismo hilo (o en **2 Macro-Sesiones** reanudables en `proyecto`: Macro-Sesión 1 `F1+F2` y Macro-Sesión 2 `F3+F4`), separando el contexto de lectura, redacción y compilación mediante subagentes aislados y **puertas de aprobación humanas** entre fases.
  - Los contratos en disco (plan, manifiesto, extractos y `HANDOFF`) se transmiten como *brief* interno al subagente correspondiente, sin obligar al usuario a copiar ni a cambiar manualmente de chat.
- **Modo B — Reserva Manual en Disco (chats separados)**:
  - Conserva la ejecución desacoplada por fases en chats independientes usando la plantilla `HANDOFF` como prompt conector manual (4 fases en `proyecto`, 3 en `pipeline-ejercicios`, 2 en `apuntes-acumulados` y 2 en `slides`).
  - Se activa cuando el usuario necesite ahorrar cuota *frontier*, en proyectos multi-día, si desea elegir manualmente el modelo de cada fase o en entornos sin delegación por subagentes.

### Perfiles de Modelo Portables (Antigravity / Codex)

Para mantener portabilidad entre plataformas sin acoplar las skills a nombres comerciales propietarios, los roles se asignan por perfil funcional:
1. **`coordinador orquestador`**: gobierna el plan, gestiona las puertas de aprobación humanas, decide fusiones/podas y vigila el cumplimiento de `Zero-Pollution`.
2. **`modelo potente de redacción`**: ejecuta el razonamiento crítico, las síntesis conceptuales, la resolución matemática/académica y la prosa de alto rigor (p. ej. Fase 2 de `apuntes-acumulados` y `pipeline-ejercicios`, y Fase 3 de `proyecto` en contexto limpio, **prohibido** delegar esta prosa a modelos ligeros).
3. **`subagente/modelo eficiente para lectura y compilación`**: ejecuta inventarios, extracción *verbatim* de fuentes, maquetación a partir de `.md` aprobado, compilación (`typst`, `python-pptx`) y validaciones mecánicas (`verify_pptx.py`). *(Si el entorno no enruta modelos por rol en subagentes, el subagente hereda el modelo de sesión manteniendo el aislamiento de contexto).*

### Regla de Economía de Cuota por Rol

Queda **prohibido** consumir cuota directa de un modelo *frontier* en tareas mecánicas o repetitivas (compilar documentos, ejecutar `verify_pptx.py` o scripts de verificación, inventariar carpetas o maquetar un borrador `.md` ya aprobado) siempre que exista un subagente o modelo eficiente disponible.

### Compilación de PDF con Typst y permisos

`/pdf` utiliza **Typst** como compilador único oficial. A partir de Markdown aprobado, genera el fuente editable `.typ` y compila a `.pdf` siguiendo `skills/pdf/SKILL.md`.

Para que Antigravity aplique auto-aprobación por prefijo (*prefix-matching*) y nunca pida confirmación repetida al usuario al compilar o limpiar temporales:
1. **Forma canónica obligatoria del comando Typst**: invoca siempre `typst compile` de forma directa **sin el operador `&`, sin `Set-Location` y sin encadenar comandos (`;`, `&&`, `|`)**, usando rutas explícitas:
   ```powershell
   typst compile "<RUTA_ARCHIVO_TYP>" "<RUTA_ARCHIVO_PDF>"
   ```
2. **Manifiestos y limpieza 100% dentro del Sandbox (`BypassSandbox: false`)**: todo subagente que ejecute Fase 3 (`pipeline-ejercicios`) o Fase 4 (`proyecto`) debe alojar su carpeta temporal de manifiesto dentro de **su propio directorio `scratch/` de sesión** (`<appDataDir>\brain\<su-conversation-id>\scratch\`) o dentro del workspace en `.tmp_manifests/`, nunca en el `brain/<parent-id>/scratch/` del agente padre. Para limpiar archivos temporales en sandbox, usa comandos simples `Remove-Item -LiteralPath "<RUTA>" -Force` sin condicionales `if (...)` ni `;`.

### Regla `Extract-Before-Prune` (Anti-«Teléfono Roto» y Cero Relectura)

- **Rol extractor mecánico *verbatim***: en tareas de lectura masiva, los subagentes lectores (`research` o subagentes ligeros de solo lectura) devuelven una tabla o bloques estructurados con: `ruta#sección` (o página/diapositiva), ecuaciones exactas respetando la notación del profesor, enunciados íntegros, cifras/criterios literales y una lista explícita de secciones sin cobertura o legibilidad dudosa.
- **Prohibición expresa**: los subagentes lectores **nunca** cargan el `SKILL.md` completo (solo reciben rutas autorizadas, exclusiones de `Zero-Pollution` y el esquema de retorno), **nunca** parafrasean fórmulas, **nunca** recortan enunciados y **nunca** deciden etiquetas `[FUSIONAR]` ni podas definitivas. Esas decisiones corresponden al coordinador/modelo potente, que ante duda puntual inspecciona únicamente la `ruta#sección` afectada, evitando releer el corpus crudo en la fase de redacción.
- **Umbral mínimo**: cuando la tarea involucre `<= 3` archivos cortos (`< 15` páginas en total), el planificador lee directamente sin lanzar subagente lector.

---

## PROTOCOLO DE EJECUCIÓN PARALELA OPCIONAL

El modo secuencial es el modo inicial. Propón paralelismo cuando concurran estas condiciones.

1. Las unidades son independientes y ninguna necesita el resultado de otra. Explicita las dependencias y las barreras antes de repartirlas.
2. La dificultad o el volumen de cada unidad justifica el esfuerzo de coordinación.
3. El beneficio esperado en tiempo o verificación independiente supera el coste de coordinación y consumo.
4. El usuario conoce y acepta expresamente el consumo adicional en esta ejecución.

### Consentimiento y Capacidad

Antes de lanzar trabajadores, presenta las unidades, roles, rutas de escritura, exclusiones, número de trabajadores, verificador, presupuesto de dos rondas y plazo de respuesta declarado. Formula una pregunta explícita adaptada a la ejecución.

> «Propongo resolver <N unidades independientes> con <K trabajadores previstos> y un verificador sobre una copia fija. Cada trabajador tendrá su shard en <carpeta temporal de esta ejecución>. El consumo estimado de este modo paralelo es de ~3x–5x en tokens/cuota frente al modo secuencial. El límite es de dos rondas de corrección y <plazo de respuesta>. Si falta capacidad, el verificador no responde o persiste el desacuerdo, terminaré en secuencial y marcaré lo afectado como “no verificado independientemente”. ¿Autorizas este modo y este consumo adicional (~3x–5x)? Responde sí o no.»

La activación requiere un **«sí» explícito para esta ejecución**. Registra su alcance en el manifiesto y en el campo `Modo paralelo` del HANDOFF. Cada fase nueva conserva su consentimiento específico. La autorización de una fase se aplica a las unidades y límites que el usuario aceptó.

Comprueba que el entorno expone las herramientas y capacidad necesarias. Ajusta el número de trabajadores a las plazas disponibles, contando al coordinador. El máximo por defecto es **3 trabajadores y 1 verificador**. Programa el verificador después de congelar las salidas y libera plazas de trabajadores cuando corresponda. Ante una capacidad ausente o un fallo de la herramienta, continúa en secuencial con el mismo alcance y formatos de entrega.

### Propiedad de Archivos y Copia Fija

- El coordinador asigna a cada trabajador una ruta exclusiva `<TEMP_EJECUCION>/.tmp_shards/<unidad>/`, nueva y registrada en el manifiesto. Cada trabajador escribe únicamente en su shard.
- Todos los roles heredan el alcance y las exclusiones de la matriz, la poda previa y la Regla de Solucionados. Los materiales originales del profesor y los enunciados se mantienen en solo lectura.
- Solo el coordinador ensambla y escribe el entregable final. Publica por rutas nuevas o versionadas y aplica los controles de sobrescritura del flujo.
- El coordinador cierra una revisión identificada de los shards y crea una **copia fija de verificación**, con versión y hashes en el manifiesto. El verificador solo lee esa copia y sus entradas autorizadas. Devuelve observaciones, código de recálculo y resultados al coordinador, quien conserva las evidencias. Los recálculos se ejecutan en sandbox.
- Cualquier corrección produce una nueva revisión y otra copia fija. Integra únicamente respuestas que identifiquen la revisión y hashes que verificaron. Conserva el historial de las revisiones.
- La limpieza se limita a artefactos temporales propios del manifiesto mediante rutas individuales. La conservación y el borrado de fuentes editables siguen la política global de confirmación.

### Cierre y Repliegue

Aplica como máximo **2 rondas de corrección** del trabajo paralelo. Si el verificador no responde dentro del plazo declarado o persiste el desacuerdo al agotar las rondas, el coordinador concluye en secuencial. Marca cada apartado afectado como **«no verificado independientemente»** y explica las comprobaciones realizadas por el coordinador.

El repliegue es definitivo para esa ejecución y conserva los intentos ya consumidos de cualquier límite de autocorrección de la skill. Completa el mismo entregable y sus comprobaciones en secuencial. Si una comprobación bloqueante sigue fallando, conserva las evidencias y comunica el fallo con el estado real de la entrega.

---

## ÁRBOL DE DECISIÓN Y DESAMBIGUACIÓN RÁPIDA (¿CUÁL USAR?)

Antes de cargar cualquier archivo, consulta esta matriz para cargar **únicamente** la skill aplicable y descartar todas las demás:

| Intención / Escenario del Usuario | Skill a Activar | Contexto Permitido a Leer | Contexto Prohibido de Cargar |
|---|---|---|---|
| Desarrollar un proyecto de curso, estudio de caso o trabajo académico a partir de una carpeta base | **`proyecto`** | **Fases 1-2**: `proyecto/SKILL.md` + carpeta base *(+ `deep-research/SKILL.md` si requiere búsqueda/comprobación de fuentes externas)*<br>**Fase 3**: `proyecto/SKILL.md` + `00_Fuentes_y_Datos` + `humanizer/SKILL.md` y su auditor<br>**Fase 4**: `pdf/SKILL.md` (Modalidad B) + `proyecto/SKILL.md` + solo el auditor compartido de `humanizer` para el PDF<br>*(Apoyo visual en Fases 2-4: `scientific-dataviz/SKILL.md` solo si se generan figuras analíticas)* | En Fases 1-3: **Prohibido** `apuntes-acumulados`, `pdf`, `ejercicios`, `slides`, `anki-generator`, `systematic-debugging`<br>En Fase 4: **Prohibido** `apuntes-acumulados`, `ejercicios`, `slides`, `anki-generator`, `systematic-debugging`, `deep-research` |
| Crear, resumir, fusionar temas o actualizar el documento global de estudio de la asignatura | **`apuntes-acumulados`** | `apuntes-acumulados/SKILL.md` + materiales filtrados; `humanizer/SKILL.md` y su auditor solo en Fase 2 | **Prohibido leer**: `ejercicios`, `pdf`, `pipeline-ejercicios`, `slides`, `proyecto`, `scientific-dataviz`, `systematic-debugging`. *(Nota: `anki-generator` solo se ofrece mediante pregunta al cierre de Fase 2, nunca de forma automática ni durante la redacción)* |
| Generar tarjetas de memoria Anki (flashcards) con LaTeX/MathJax y TSV o Python a partir de apuntes o ejercicios | **`anki-generator`** | `anki-generator/SKILL.md` + bloque temático de `Apuntes Acumulados.md` o solución de ejercicios | **Prohibido leer**: `proyecto`, `slides`, `pdf`, `pipeline-ejercicios`, `scientific-dataviz`, `systematic-debugging`. *(Solo se activa si el usuario lo solicita explícitamente o responde afirmativamente a la pregunta de cierre de Fase 2 de `apuntes-acumulados`)* |
| Resolver una hoja completa de problemas siguiendo la rutina metódica en 3 fases | **`pipeline-ejercicios`** | **Fases 1-2**: `pipeline-ejercicios/SKILL.md` + `ejercicios/SKILL.md`; `humanizer/SKILL.md` y su auditor solo en Fase 2<br>**Fase 3**: `pdf/SKILL.md` (Modalidad A) + `pipeline-ejercicios/SKILL.md` + solo el auditor compartido de `humanizer` para el PDF | En Fases 1-2: **Prohibido** `pdf`, `apuntes-acumulados`, `slides`, `proyecto`, `anki-generator`, `scientific-dataviz`, `systematic-debugging`<br>En Fase 3: **Prohibido** `ejercicios`, `apuntes-acumulados`, `slides`, `proyecto`, `anki-generator`, `scientific-dataviz`, `systematic-debugging` |
| Resolver ejercicios concretos o sueltos en el chat sin orquestación de fases | **`ejercicios`** | `ejercicios/SKILL.md` + `humanizer/SKILL.md` al redactar la solución en Markdown *(+ `pdf/SKILL.md` solo si se pide generar PDF simultáneamente)* | **Prohibido leer**: `apuntes-acumulados`, `pipeline-ejercicios`, `slides`, `proyecto`, `anki-generator`, `scientific-dataviz`, `systematic-debugging` |
| Maquetar Markdown aprobado a PDF y fuente editable `.typ` (Typst) | **`pdf`** | `pdf/SKILL.md` (A para ejercicios, B para informes, C para compendios) + Markdown aprobado; auditor de `humanizer` en solo lectura para el PDF si el flujo lo autoriza<br>*(Apoyo visual: `scientific-dataviz/SKILL.md` solo si se diseñan o compilan gráficas vectoriales)* | **Prohibido leer**: `ejercicios`, `apuntes-acumulados`, apuntes teóricos, `slides`, `proyecto`, `anki-generator`, `systematic-debugging` |
| Crear, clonar o adaptar presentaciones (.pptx / Google Slides) o versiones web interactivas (Beatdeck: escenas y beats, 100% offline) | **`slides`** | `slides/SKILL.md` + materiales de contenido y referencia; `references/web_beatdeck.md` solo en Fase 3 web; `humanizer/SKILL.md` solo para títulos y notas de autoría propia en la Fase 1<br>*(Apoyo visual: `scientific-dataviz/SKILL.md` solo si se generan gráficos vectoriales de soporte)* | **Prohibido leer**: `apuntes-acumulados`, `ejercicios`, `pdf`, `pipeline-ejercicios`, `proyecto`, `anki-generator`, `systematic-debugging` |
| Pulir o redactar prosa académica en una invocación directa | **`humanizer`** | `humanizer/SKILL.md` + textos autorizados y auditor local si hay Markdown guardado | Skills y fuentes ajenas al texto solicitado |
| Diseñar figuras, diagramas o gráficos vectoriales de calidad publicación científica (Python / Typst) | **`scientific-dataviz`** | `scientific-dataviz/SKILL.md` + datos o script a visualizar (o como recurso complementario autorizado en `proyecto`, `pdf`, `slides`) | **Prohibido leer**: `apuntes-acumulados`, `pipeline-ejercicios`, `ejercicios`, `anki-generator`, `systematic-debugging` |
| Diagnosticar, aislar y subsanar bugs o fallos en código o prácticas de laboratorio con TDD riguroso | **`systematic-debugging`** | `systematic-debugging/SKILL.md` + código fuente a depurar + test de reproducción | **Prohibido leer**: `apuntes-acumulados`, `ejercicios`, `pdf`, `pipeline-ejercicios`, `slides`, `proyecto`, `anki-generator`, `scientific-dataviz`, `deep-research` *(Activación exclusivamente bajo demanda o petición expresa)* |
| Investigar temas complejos en paralelo, buscar y comprobar fuentes primarias con citas verificadas | **`deep-research`** | `deep-research/SKILL.md` + consultas/fuentes autorizadas *(o apoyo desde `proyecto` en Fases 1-2)* | **Prohibido leer**: `apuntes-acumulados`, `ejercicios`, `pdf`, `pipeline-ejercicios`, `slides`, `anki-generator`, `scientific-dataviz`, `systematic-debugging` |

---

## REGLA DE AISLAMIENTO ESTRICTO DE CONTEXTO (ZERO-POLLUTION)

1. **Lectura Selectiva Obligatoria**: Queda terminantemente prohibido abrir o cargar simultáneamente múltiples archivos `SKILL.md` si no están autorizados expresamente en la matriz de enrutamiento anterior.
2. **Prohibición de Exploración Masiva**: No explores la carpeta `.agents/skills/` de forma indiscriminada. Toda la información necesaria para el enrutamiento reside en este archivo.

---

## POLÍTICA DE PUENTES ENTRE SKILLS

- **Modo A (Orquestado en 1 chat)**: el flujo completo de una skill corre dentro de un único chat mediante subagentes limpios y puertas de aprobación humanas entre fases (o en **2 Macro-Sesiones** reanudables en `proyecto`: Macro-Sesión 1 `F1+F2` y Macro-Sesión 2 `F3+F4`), transmitiendo el contrato `HANDOFF` de forma interna sin obligar al usuario a cambiar de chat.
- **Modo B (Reserva Manual en Disco)**: el salto a un **chat nuevo** mediante un bloque `HANDOFF` copiable se conserva como alternativa de reserva (cuatro fases en `proyecto`, tres en `pipeline-ejercicios`, dos en `apuntes-acumulados` y dos en `slides`) para ahorro de cuota *frontier*, proyectos multi-día o entornos sin delegación por subagentes.
- Al cerrar una fase final (o al proponer un puente hacia una skill distinta, p. ej. de `proyecto` a `slides`), ofrece opcionalmente el siguiente flujo y genera su prompt conector `HANDOFF` para continuar en un **chat nuevo**.
- La ejecución de otra skill en el mismo chat exige que la matriz autorice expresamente esa carga para la fase actual. Las cargas complementarias conservan el alcance de la matriz, como `pdf` en la Fase 3 de `pipeline-ejercicios` o `scientific-dataviz` como apoyo visual.
- Cada conector o *brief* transmite las entradas autorizadas, las exclusiones, las restricciones heredadas y los acuerdos de puerta. La delegación conserva exactamente esos límites de lectura.
- La activación de `anki-generator` requiere confirmación expresa o invocación directa del usuario. `systematic-debugging` requiere petición expresa. El modo paralelo requiere un «sí» explícito en esa ejecución y límites declarados.
- Los materiales originales del profesor y los enunciados se mantienen en solo lectura en todos los flujos.

## PLANTILLA HANDOFF

Usa este contrato tanto como ***brief* interno de subagente en Modo A** (sin obligar al usuario a copiar/pegar) como de **conector manual en disco para chat nuevo en Modo B**. Rellena las rutas y los permisos concretos para la fase de destino conforme a la matriz.

```text
HANDOFF
- Skill destino / fase: <skill> · Fase <n>
- Asignatura y ruta base: <curso, asignatura y ruta base>
- Entradas autorizadas (rutas explícitas): <...>
- Entradas prohibidas / descartadas en fases previas: <...>
- Acuerdos de Puerta (deltas del usuario): <matices/correcciones acordados al aprobar el plan>
- Extractos verificados en el plan: <sí/ruta; cero relectura de fuentes crudas salvo duda puntual>
- Salida esperada (ruta + formato): <...>
- Restricciones heredadas: Zero-Pollution, originales en solo lectura, <reglas específicas>
- Permisos: leer [..] · crear [..] · editar [..] · ejecutar [..] · borrar [solo artefactos del manifiesto]
- Criterio de finalización: <checks observables>
- Modo paralelo: no autorizado | autorizado (límites: ...)
```

## MANIFIESTO DE EJECUCIÓN Y BORRADO MÍNIMO

Toda fase que cree temporales mantiene una lista explícita de los artefactos creados por esa ejecución, con sus rutas exactas y su función. Registra cada archivo al crearlo y conserva el manifiesto entre las comprobaciones y la limpieza.

La limpieza actúa únicamente sobre rutas individuales del manifiesto cuya creación en la ejecución actual esté acreditada. Usa rutas literales y comprueba su pertenencia al directorio de trabajo autorizado. La protección de archivos preexistentes y materiales originales se aplica también a cualquier intermedio con el mismo nombre que una salida prevista.

El borrado de fuentes editables, incluidos `.typ` y scripts, exige confirmación expresa del usuario, además de creación en la ejecución actual y registro en el manifiesto. Los patrones amplios de borrado quedan prohibidos. Las instrucciones de limpieza automática de cualquier skill se aplican bajo estas condiciones.

---

## REGLA DE ACTUALIZACIÓN Y SINCRONIZACIÓN A PETICIÓN DEL USUARIO

> **Protocolo de Mantenimiento**:
> Este archivo `AGENTS.md` se mantendrá estable y **se actualizará únicamente a petición explícita del usuario** (por ejemplo: *"actualiza AGENTS.md"*, *"sincroniza las skills"*, o cuando el usuario pida registrar una nueva skill o modificar sustancialmente una existente y confirme su actualización en este archivo).
> Al actualizarse, se preservará la estructura de filtro inicial: descripciones condensadas, árbol de desambiguación y exclusiones de contexto estrictas.
