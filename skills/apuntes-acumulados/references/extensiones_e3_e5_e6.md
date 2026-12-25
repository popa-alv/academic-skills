# Extensiones Opcionales de `apuntes-acumulados` (E3, E5 y E6)

> **Carga bajo demanda**: Este archivo contiene el detalle procedimental completo de las extensiones opcionales de cierre o soporte de `apuntes-acumulados`. Léelo **únicamente** cuando en Fase 2 se active alguna de estas situaciones: verificación de cobertura contra exámenes autorizados (E3), solicitud expresa del puente a PDF con `/pdf` Modalidad C (E5) o petición explícita de un simulador interactivo (E6).

---

## Extensión E3: Verificación de Cobertura de Exámenes (sobre copia fija SHA-256)

Comprueba la cobertura al cierre de Fase 2 únicamente con los exámenes que la Fase 1 haya autorizado expresamente y transmitido en el `HANDOFF`. Usa las rutas y rangos indicados. Los descartes y la poda previa siguen vigentes. Si la lista autorizada está vacía, omite la auditoría y declara: `«No se comprobó cobertura contra exámenes: no hay entradas autorizadas»`.

El coordinador prepara una **copia fija** del borrador de apuntes y de las preguntas autorizadas, con versión y **SHA-256 en el manifiesto**. Si la fuente autorizada es un solucionado que ya incluye el enunciado, aplica la **Regla de Solucionados** y separa sus preguntas para esta comprobación. La auditoría evalúa qué recursos del borrador permiten responder, sin usar las soluciones del profesor como sustituto de esos recursos.

El verificador revisa esas copias en **solo lectura**. Para cada pregunta, identifica la Super-Tabla, Fórmula Madre o Regla de Oro que permitiría resolverla y anota los límites de esa correspondencia. La delegación en paralelo se rige por el consentimiento y las capacidades del Protocolo de Ejecución Paralela de `AGENTS.md` (incluyendo la declaración previa del multiplicador estimado `~3x–5x` y «sí» explícito del usuario). En su repliegue, el coordinador puede realizar la tabla y declarar su estado como `«no verificado independientemente»`.

| Examen / Convocatoria | Pregunta / Problema | Estado | Recurso en Apuntes que lo Resuelve | Observaciones / Propuesta de Mejora |
|---|---|---|---|---|
| `<examen autorizado>` | `<identificador>` | Cubierta / Parcial / Laguna / Fuera de alcance | `<sección, tabla y paso, o recurso ausente>` | `<evidencia, límite o recomendación>` |

El estado `«Fuera de alcance»` se aplica a preguntas de un examen autorizado cuyo tema esté excluido por el alcance vigente. La auditoría informa cobertura observada y limitaciones. **No promete una cobertura del 100 %**. El coordinador conserva el documento maestro bajo su control y presenta las lagunas como recomendaciones. Su integración la decide el usuario o el redactor conforme al plan aprobado y su valor metodológico. Una ampliación de fuentes o exámenes requiere actualizar el alcance en un nuevo `HANDOFF`.

---

## Extensión E5: Puente opcional a PDF (Modalidad C)

Al entregar los apuntes, ofrece también: `«¿Deseas compilar estos apuntes a un documento PDF de alta calidad editorial mediante la Modalidad C de la skill /pdf?»`.

Solo si el usuario acepta el PDF, prepara este `HANDOFF` para ejecutar `pdf` de forma aislada (en Modo A mediante subagente eficiente limpio dedicado a la maquetación, o en Modo B en un **chat nuevo**). Durante la redacción de apuntes no cargues ni ejecutes `pdf`. El destino usa el Markdown final como contenido autorizado y Modalidad C como variante de A; no carga `apuntes-acumulados` ni otras fuentes teóricas.

```text
HANDOFF
- Skill destino / fase: pdf · Modalidad C, variante de A para compendios
- Asignatura y ruta base: <CURSO_ASIGNATURA_Y_RUTA_BASE>
- Entradas autorizadas (rutas explícitas): <RUTA_APUNTES_ACUMULADOS_MD_FINAL>; <RUTA_SKILL_PDF>; <RUTA_SKILL_HUMANIZER>/scripts/audit_humanizer.py
- Entradas prohibidas / descartadas en fases previas: <RUTAS_DESCARTADAS>; apuntes teóricos adicionales; otras SKILL.md, incluida apuntes-acumulados
- Salida esperada (ruta + formato): <DIRECTORIO_NUEVO_DE_EJECUCION>/<COMPENDIO_VERSIONADO> con PDF y fuente editable `.typ` según /pdf
- **Restricciones heredadas**: Zero-Pollution, Markdown y originales en solo lectura, notación, prosa y fórmulas fieles (**prohibido reescribir con LLM durante la maquetación**), tablas legibles, conservar fuente editable y manifiesto <RUTA_MANIFIESTO_DESTINO>
- Acuerdos de Puerta (deltas del usuario): <preferencias de estilo/idioma si aplica, o "ninguno adicional">
- Extractos verificados en el plan: sí (el Markdown final de Apuntes Acumulados.md es la fuente única autorizada; cero relectura de fuentes crudas)
- Permisos: leer [entradas autorizadas] · crear [fuente editable `.typ`, PDF, registros y manifiesto en rutas nuevas] · editar [solo fuente propia] · ejecutar [compilación Typst aceptada, Pandoc opcional y auditor compartido de humanizer en solo lectura sobre PDF] · borrar [solo temporales propios del manifiesto]
- Criterio de finalización: compilación correcta, PDF renderizado y revisado, 0 restos Markdown crudos (`**`, `###`, ``` `` ```), Super-Tablas completas y fuentes conservadas; pendientes declarados
- Modo paralelo: no autorizado
```

---

## Extensión E6: Simuladores Interactivos bajo Petición

Activa esta extensión **solo cuando el usuario pida expresamente un simulador o una exploración interactiva**. La sensibilidad a parámetros o la estática comparativa justifican ofrecerlo, pero no lo ejecutan por sí mismas. La solicitud de una explicación o unos apuntes no autoriza un widget.

- Mantén el alcance, las fuentes filtradas y la notación oficial de la fase. Primero conserva la derivación o la tabla analítica de referencia; el simulador añade exploración y no modifica el documento maestro automáticamente.
- Antes de construir, fija ecuaciones, unidades, supuestos, dominios y rangos de controles a partir de las entradas autorizadas. Usa solo los parámetros necesarios. Ejemplos: IS-LM, perturbaciones de oferta y demanda, punto muerto, amortización o trazas de algoritmos.
- Detecta la capacidad real `generative_ui` y usa su interfaz documentada si está disponible. No inventes una llamada ni un `<agent-embed>` funcional. Si la capacidad falta o falla, entrega el mismo modelo como HTML autocontenido descargable y declara ese modo de entrega.
- Usa HTML5, JavaScript nativo y, si aporta valor, Canvas/SVG, sin CDN ni dependencias pesadas. Los controles deben ser operables con teclado, tener etiquetas y unidades, y actualizar también un resultado textual. Trata los casos sin solución, las divisiones por cero y las entradas fuera del dominio.
- Todo widget muestra literalmente: **«Herramienta de exploración visual complementaria. No sustituye la derivación analítica formal ni la notación oficial de examen.»**
- Comprueba con recálculo los valores iniciales, un cambio de parámetro y los casos límite pertinentes. Revisa la interfaz si hay una superficie disponible y declara cualquier comprobación visual pendiente. Guarda HTML y evidencias por rutas nuevas del manifiesto, conserva fuentes editables y respeta las exclusiones de lectura de esta skill.

### Plantilla de Inicio de E6

Solo tras una petición expresa de simulador, lee o copia [la plantilla local de punto muerto](../assets/simulador_punto_muerto.html). Es un ejemplo sintético para `CF`, `p` y `CVu`: adapta símbolos, datos y supuestos al material autorizado. Esta skill dispone de su propia copia para mantener el aislamiento de contexto.

```text
SIMULADOR SOLICITADO
- Modelo y referencia autorizada: <ecuaciones y ruta/bloque, versión o hash>
- Variables y unidades: <símbolos oficiales>
- Parámetros explorables: <valor inicial, mínimo, máximo y paso>
- Dominio y casos límite: <sin solución, singularidades y restricciones>
- Vista: <gráfico o traza> + resultado textual y leyenda obligatoria
- Pruebas: <caso base, perturbación y límites con resultados recalculados>
- Entrega: generative_ui disponible | HTML autocontenido en <ruta nueva>
```

En Fase 2, limita el simulador al plan y a las entradas del `HANDOFF` (o de los extractos verificados en el plan). Un modelo o una fuente nuevos requieren acordar su alcance en una fase posterior; esta extensión no habilita a cargar `ejercicios`, `scientific-dataviz` ni otra `SKILL.md` excluida por la matriz.
