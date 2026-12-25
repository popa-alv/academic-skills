# Piloto E1: Resolución Paralela Opcional (`pipeline-ejercicios`)

Recurso bajo demanda para la **Fase 2** de `pipeline-ejercicios`. Aplícalo únicamente en boletines masivos o de alta complejidad cuyos ejercicios sean independientes, cuando la carga justifique la coordinación y el usuario acepte expresamente el sobrecoste tras el aviso **C3**.

---

## Consentimiento Obligatorio y Declaración de Consumo (Requisito C3)

Antes de lanzar trabajadores paralelos, aplica el protocolo de ejecución paralela opcional de `AGENTS.md`. Comprueba la capacidad disponible (por defecto máximo **3 trabajadores y 1 verificador**, contando al coordinador) y presenta al usuario las unidades independientes, roles, rutas de shard, exclusiones, límite de **2 rondas de corrección**, plazo de respuesta y la **declaración explícita del multiplicador de consumo (`~3x–5x`)**:

> «Propongo resolver `<N unidades independientes>` con `<K trabajadores previstos>` y un verificador sobre una copia fija. Cada trabajador tendrá su shard en `<TEMP_EJECUCION>/.tmp_shards/<unidad>/`. El límite es de dos rondas de corrección y `<plazo de respuesta>`. **Consumo estimado: esta ejecución paralela consume aproximadamente `~3x–5x` tokens/cuota frente al modo secuencial.** Si falta capacidad, el verificador no responde o persiste el desacuerdo, terminaré en secuencial y marcaré lo afectado como "no verificado independientemente". ¿Autorizas este modo y su consumo adicional? Responde sí o no.»

- La activación exige un **«sí» explícito** para esa ejecución.
- Registra el alcance autorizado en el manifiesto de ejecución y en el campo `Modo paralelo` del `HANDOFF`.
- Si no hay «sí» explícito o falta capacidad en el entorno, ejecuta directamente en modo secuencial.

---

## Los 5 Pasos del Piloto E1

1. **Congelación de contexto y reparto por unidades**:
   - Congela el enunciado autorizado (aplicando la `Regla de Solucionados`), la `Ficha por Ejercicio` aprobada en la Fase 1 (enunciados íntegros, fórmulas/normas literales con `ruta#sección` y lagunas), los `Acuerdos de Puerta` y la notación del profesor.
   - Distribuye **ejercicios completos con todos sus apartados dependientes** dentro de una misma unidad para evitar inconsistencias cruzadas.
   - Cada trabajador hereda las mismas exclusiones de la matriz `Zero-Pollution`, la inmutabilidad `Read-Only` de los originales, la `Regla de Solucionados` y la prohibición de releer apuntes teóricos completos, aplicando [`ejercicios`](../../ejercicios/SKILL.md) (y su regla contable cuando corresponda) dentro de su alcance.

2. **Aislamiento de escritura en shards**:
   - Asigna a cada trabajador una ruta exclusiva y nueva, registrada en el manifiesto:
     `<TEMP_EJECUCION>/.tmp_shards/<ejercicio_o_bloque>/solucion.md`
   - Ningún trabajador puede editar fuera de su shard ni tocar el archivo de `Solucionados`.
   - El coordinador conserva en todo momento la propiedad exclusiva del entregable final `<Nombre>. Sol.md` en `Solucionados`.

3. **Copia fija SHA-256 y recálculo en sandbox del verificador**:
   - Cuando los shards estén terminados, el coordinador cierra una revisión identificada y crea una **copia fija de verificación**, registrando su versión y hashes **SHA-256** en el manifiesto.
   - El verificador lee únicamente esa copia fija y sus entradas autorizadas (no lee los apuntes descartados ni modifica shards).
   - Cuando existan cálculos numéricos, magnitudes o asientos, el verificador **recalcula con código en sandbox**, comprueba unidades, signos y coherencia algebraica, y aplica la regla contable de [`ejercicios`](../../ejercicios/SKILL.md) cuando proceda. Devuelve al coordinador el código ejecutado y los valores observados.

4. **Dictamen y ciclo de corrección (máximo 2 rondas)**:
   - Cada dictamen del verificador identifica: ejercicio, dato o paso comprobado, resultado esperado, resultado recalculado, tolerancia justificada y revisión/SHA-256 auditado.
   - El coordinador conserva las evidencias y gestiona como máximo **2 rondas de corrección**. Cada corrección genera una nueva revisión y una nueva copia fija con SHA-256; solo se integran respuestas que identifiquen la revisión y los hashes efectivamente verificados.
   - Todo el desarrollo se mantiene claro, breve y conciso siguiendo las tablas de 2 columnas de `ejercicios/SKILL.md`.

5. **Integración, repliegue secuencial y cierre**:
   - El coordinador ensambla los shards aprobados en el Markdown final `<Nombre>. Sol.md` dentro de `Solucionados`, verifica la continuidad, comprueba que figuran los enunciados íntegros y que las operaciones son claras, breves y entendibles, añade la Síntesis Metodológica final, aplica la auditoría y revisión de [`humanizer`](../../humanizer/SKILL.md) en modo `ejercicios`, se detiene antes de la Fase 3 y entrega el `HANDOFF` de Fase 3 para su ejecución en un chat nuevo separado.
   - **Repliegue definitivo a secuencial**: ante ausencia o fallo de capacidad, falta de respuesta del verificador dentro del plazo declarado o desacuerdo persistente tras agotar las 2 rondas, el coordinador concluye la ejecución en secuencial, completa el mismo entregable y sus comprobaciones en sandbox, y marca cada apartado afectado como **«no verificado independientemente»**, explicando las comprobaciones realizadas por el coordinador.

---

## Manifiesto y Limpieza Controlada

- Registra en el manifiesto de ejecución: shards creados, versiones y hashes SHA-256 de cada copia fija, evidencias del verificador, estado de verificación por ejercicio y ruta del entregable final.
- Tras consolidar y verificar `<Nombre>. Sol.md`, limpia únicamente las rutas literales individuales de temporales y shards registradas en el manifiesto y pertenecientes al directorio temporal autorizado (nunca uses patrones amplios de borrado ni toques archivos preexistentes o materiales originales).
