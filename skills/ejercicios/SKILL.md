---
name: ejercicios
description: "Resuelve problemas y ejercicios de clase paso a paso de forma rigurosa y visualmente limpia, aplicando estrictamente la notación, fórmulas y terminología de las diapositivas o apuntes del profesor."
---
# Resolvedor de Ejercicios Académicos

Esta skill toma apuntes, PDFs o diapositivas de teoría junto con hojas de ejercicios o problemas concretos, generando resoluciones directas, verificadas, visualmente elegantes y estrictamente fieles a las explicaciones y notación del profesor, adaptándose a cualquier asignatura (física, matemáticas, informática, contabilidad, ingeniería, etc.).

Para PDF de ejercicios aplica **B1 · A clásica** de [pdf](../pdf/SKILL.md). Si hay gráficas o diagramas, activa [scientific-dataviz](../scientific-dataviz/SKILL.md) durante la maquetación (preset `pdf_a`, figuras PDF vectoriales). Conserva en el Markdown los datos, escalas, condiciones, puntos abiertos o cerrados y relaciones necesarios para reproducir cada figura. La figura se deriva exclusivamente del Markdown aprobado.

## Cuándo Usar

  - El usuario adjunta diapositivas, transparencias, PDFs o apuntes y pide resolver ejercicios asociados.
  - El usuario invoca `/ejercicios` o solicita solucionar problemas aplicando exactamente la metodología, ritmo y notación vistas en clase.

## Procedimiento de Resolución

1.  **Extracción Multimodal y Alineación Conceptual**:
    
      - Analiza el material teórico adjunto (texto, fórmulas, diagramas y tablas en las diapositivas) para localizar los conceptos, leyes, teoremas y procedimientos exactos aplicables a cada ejercicio.
      - Adopta estrictamente la misma terminología, nombres de variables, subíndices, convenciones de signos y definiciones formales empleadas en las transparencias.
      - Si el material está en inglés pero el usuario pregunta en español (o viceversa), mantén el idioma solicitado por el usuario para la explicación, conservando los términos técnicos o nombres de variables originales cuando así se estilice en la asignatura.

2.  **Estructura Directa y Elegancia Visual de Cada Ejercicio**: Para cada ejercicio o apartado, evita bloques teóricos redundantes y organiza la respuesta con una jerarquía visual limpia en dos partes principales:
    
      - **Planteamiento y organización de datos**: Incluye una breve introducción que defina la unidad de análisis/actividad ($q$), el horizonte temporal y cómo organizar o clasificar los datos iniciales del enunciado (por ejemplo, separación de variables e incógnitas en física, clasificación de costes variables/fijos de producción y del periodo en contabilidad, o estado inicial en algoritmos).
      - **Resolución directa paso a paso (Ritmo Estructurado)**: Desarrolla la solución mediante **tablas Markdown de dos columnas** (`Concepto / Paso y Fórmula | Valor y Desglose del Cálculo`) o listas estructuradas con conectores visuales (`——`), integrando en cada paso:
        1.  El nombre del paso y su **fórmula algebraica** en la izquierda.
        2.  El **resultado en negrita** seguido del **desglose numérico entre paréntesis** en la derecha (ej.: **1.192'31 u.m./ud.** ($2.000 - 807'69$)).
        <!-- end list -->
          - Si el usuario o las soluciones oficiales proporcionan un ritmo o secuencia específica de pasos, síguelo estrictamente.
          - Utiliza bloques de cita (`>`) para destacar interpretaciones clave, conclusiones o respuestas a preguntas abiertas del apartado.

3.  **Método Generalizado (Cuando se solicite)**:
    
      - Si el usuario pide un método generalizado paso a paso para futuros ejercicios de la hoja o tema, estructúralo al final (o al principio según prefiera) bajo el mismo formato de dos bloques (*Fase 1: Planteamiento y Estandarización de Datos* y *Fase 2: Secuencia Algorítmica de Resolución*), presentando la tabla maestra de fórmulas y las reglas para casos especiales (cambio de escalas temporales, amortizaciones lineales, búsqueda de precio objetivo o beneficio objetivo).

4.  **Verificación y Simplicidad Pedagógica**:
    
      - Comprueba de forma independiente cada cálculo intermedio antes de mostrar el resultado.
      - Explica el *porqué* de cada paso o fórmula de forma integrada y concisa junto al cálculo.
      - Prioriza siempre el método oficial enseñado en las diapositivas y/o soluciones proporcionadas frente a atajos o métodos externos. En caso de haber alguno plantéalo
      - Comprueba que las tablas queden correctamente representadas y aparezcan bien en el chat

5.  **Claridad expositiva**: Invoca [`humanizer`](../humanizer/SKILL.md) para redactar y revisar la prosa de las soluciones en Markdown, incluidos planteamientos, justificaciones de pasos y síntesis. Si el flujo ya la cargó, aplica las mismas pautas directamente. Conserva la notación y terminología del profesor, los asientos contables y las tablas de 2 columnas.

## Regla Contable para Contabilidad y Finanzas

Presenta los asientos en **formato híbrido**, con las cuentas y movimientos junto a las **masas patrimoniales** afectadas. Comprueba explícitamente el cuadre mediante la ecuación fundamental del patrimonio $\Delta A = \Delta P + \Delta PN$, mostrando las variaciones del activo, pasivo y patrimonio neto con la notación de la asignatura.

## Guía de Verificación y Formato de Trazas

Esta guía complementa el flujo principal de `ejercicios` para garantizar precisión técnica y claridad visual sin sobrecargar la explicación.

### 1. Verificación Independiente
- **Cálculos numéricos y algebraicos**: Verifica cada operación paso a paso antes de confirmar el valor final. Si el usuario adjunta un intento de solución propio o pregunta si un resultado es correcto, realiza el desarrollo completo primero y confirma o corrige al final indicando el paso exacto donde diverge.
- **Casos límite y condiciones iniciales**: Comprueba que la solución cumple las restricciones del enunciado (índices base $0$ vs $1$, tamaños de palabra, condiciones de contorno, restricciones de dominio).
- **Coherencia con las diapositivas**: Si una definición puede variar según la bibliografía (por ejemplo, sentido de desplazamiento, convenio de signos, definición de coste o complejidad), aplica exclusivamente la convención que aparezca en el material adjunto.

### 2. Representación de Trazas y Estados
Cuando el ejercicio requiera simular un algoritmo, protocolo, estructura de datos o ejecución paso a paso:
- Utiliza **tablas Markdown** donde cada fila o columna represente una iteración/ciclo y muestre el estado exacto de las variables o registros vistos en clase.
- Acompaña la tabla con una breve explicación de las transiciones no triviales para que el seguimiento sea inmediato.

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
