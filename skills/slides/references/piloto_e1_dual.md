# Piloto E1 de Construcción Dual Paralela Opcional

Este anexo detalla el protocolo para ejecutar en paralelo la compilación de dos versiones (`.pptx` fiel y `.pptx` libre) cuando la skill `/slides` opera en **Salida Dual**. En Salida Simple (`*_libre.pptx` únicamente) se sigue el flujo secuencial estándar.

## Condiciones de Activación y Requisito C3

Ofrece el Piloto E1 únicamente cuando concurran todas estas condiciones:

1. El **Blueprint dual** está aprobado (**Puerta 1** en Modo A o **Fase 1** cerrada en Modo B).
2. El volumen o la complejidad visual de las dos maquetaciones justifica la coordinación paralela.
3. **Requisito C3 (Transparencia de Consumo)**: Antes de pedir la autorización, el coordinador declara explícitamente el **multiplicador estimado de consumo (`~3x–5x`)** respecto a la ejecución secuencial, además de las unidades, roles, rutas de shard, presupuesto de **máximo 2 rondas** y plazo de respuesta.
4. El usuario responde con un **«sí» explícito** para esa ejecución.

## Roles, Shards Exclusivos y Copia Fija

1. **Preparación y Congelación**: Antes del reparto, el coordinador prepara y comprueba los scripts constructores y congela en el manifiesto la revisión de Blueprint 100% autocontenido, afirmaciones `claim:<id>`, guion `[notes-id:<id>]`, scripts y versión de parámetros.
2. **Constructores en Shards Exclusivos**:
   - **Constructor Fiel**: ejecuta su compilación únicamente dentro de `<TEMP_EJECUCION>/.tmp_shards/fiel/`.
   - **Constructor Libre**: ejecuta su compilación únicamente dentro de `<TEMP_EJECUCION>/.tmp_shards/libre/`.
   - Cada constructor genera su `.pptx` temporal, su política `--allow-overlap` y evidencias en su ruta exclusiva. Cualquier cambio al Blueprint o a los scripts compartidos corresponde al coordinador antes de emitir una nueva revisión.
3. **Copia Fija de Verificación**: Al terminar ambos constructores, el coordinador congela una **copia fija** con versión y hashes SHA-256 registrados en el manifiesto (ambos `.pptx` y su política de solapes).
4. **Verificador Independiente**: Ejecuta sobre esa copia fija:
   ```powershell
   python "<RUTA_WORKSPACE>\.agents\skills\slides\scripts\verify_pptx.py" --pptx "<COPIA_FIEL>" --compare-with "<COPIA_LIBRE>" --allow-overlap "<POLITICA_CONGELADA>" --max-words 80
   ```
   - Mantiene separados los errores bloqueantes y los avisos heurísticos.
   - Comprueba además los criterios editoriales del Blueprint (tamaño mínimo de contenido $\ge 11\text{ pt}$, cero `MSO_SHAPE.CHEVRON`, tarjetas Bento sin borde, estructura `Kicker + Action Title`).
   - Registra el **SHA-256** del guion de notas (`[notes-id:<id_estable>]`) y de las afirmaciones (`claim:<id_estable>`) normalizados mediante una serialización canónica común a ambos archivos. La coincidencia de hashes acredita invarianza semántica.

## Rondas, Publicación y Repliegue Secuencial

- **Límite de rondas**: Máximo **2 rondas de corrección** dentro del tope general de 3 autocorrecciones de la skill. Cada ronda corregida produce una nueva copia fija con nuevos hashes.
- **Publicación exclusiva del coordinador**: Solo el coordinador publica los dos `.pptx` finales tras validar las evidencias, conservando los scripts constructores, generadores de figuras y manifiesto, y limpiando únicamente rutas temporales del manifiesto.
- **Repliegue secuencial**: Si falta capacidad, falla la herramienta, el verificador no responde dentro del plazo declarado o persiste el desacuerdo tras 2 rondas, el coordinador concluye ambos archivos en secuencial y marca los apartados afectados como **«no verificado independientemente»**.
- **Alcance y Registro**: La autorización queda registrada en el manifiesto de ejecución y, en Modo B, en el campo `Modo paralelo` del `HANDOFF`. Se conservan Zero-Pollution, originales en solo lectura y recomendación de revisión visual humana.
