# Diseño libre con el método de PPT Master

Carga esta referencia cuando el encargo incluye `*_libre.pptx` con un Blueprint nuevo. El diseño libre tiene dirección visual propia y usa el mismo contenido aprobado que la versión fiel, si la hay.

## Planificación antes de Puerta 1

1. Define audiencia, propósito y modo de consumo a partir del brief común. Mantén una única versión del orden de diapositivas, Action Titles, bloques de texto, cantidades, datos tabulares, `claim:<id>` y notas `[notes-id:<id>]`. Los cambios de contenido se hacen en ese guion.
2. Especifica para la rama libre el lienzo 16:9, paleta con funciones de color, familias y escalas tipográficas, márgenes y criterio de uso de imágenes. Escoge un sistema apropiado para el tema. La referencia puramente estilística y los tokens extraídos de ella se reservan para la rama fiel. Las figuras y otros recursos que aportan información se pueden autorizar en ambas.
3. Decide por diapositiva qué debe entender el lector, cuál es el foco visual, qué relaciones debe mostrar la geometría y qué composición comunica mejor ese mensaje. Usa la forma más directa para la evidencia disponible, como un gráfico nativo para una comparación, un diagrama para una relación o un lienzo abierto para una conclusión. Repite el lenguaje visual y alterna composiciones según el contenido.
4. Presenta las dos direcciones visuales aplicables y el guion común en la misma Puerta 1. Deja en el Blueprint los bloques completos, el orden, los recursos autorizados y la dirección libre por página para construir sin releer las fuentes.

## Construcción y revisión

- Usa `ppt-master-svg` como motor de los encargos nuevos cuando el entorno tenga la revisión fijada. Registra el motor en el Blueprint antes de Puerta 1. Usa Bento con la dirección libre aprobada si falta el motor o la composición requiere una operación que el exportador no admite. Registra el motivo al seleccionar Bento.
- Trabaja desde el Blueprint aprobado y conserva un bloque de texto nativo por unidad del guion. Mantén los valores, los nombres `claim:<id>`, el orden de las diapositivas y el cuerpo de las notas `[notes-id:<id>]`.
- Verifica cada salida contra el guion aprobado por diapositiva con `verify_pptx.py --expected-content`. En dual, corre además `--compare-with` para comprobar la paridad. Ejecuta `--design-audit` por archivo con su propio tema o `--palette-json` si la paleta es personalizada. Registra solapes intencionales por ID nativo en la política compartida.
- Revisa visualmente las páginas del PPTX final para comprobar cortes, tipografía, contraste y jerarquía. Mantén editables el texto y las formas analíticas. Si un gráfico o tabla se especificó como editable, comprueba los datos en el objeto nativo.

## Motor nativo PPT Master

Usa Python 3.10–3.14 y la distribución oficial íntegra de **v6.10.0** fijada a `d8f704bc8c1552d53a8769b55d1eecd22c782042`. El exportador usa la instalación `.local/ppt-master` dentro del workspace. Verifica disponibilidad antes de Puerta 1. Las dependencias se consultan en el `requirements.txt` de esa versión. La exportación de gráficos con datos requiere `XlsxWriter`.

1. Inicializa el proyecto con el `scripts/project_manager.py` de PPT Master. Usa `init <nombre> --format ppt169 --quick-generate --dir <directorio>` y toma la ruta que imprime. El perfil Quick cubre el tramo mecánico de exportación. La planificación y Puerta 1 son las de `slides`.
2. Escribe un SVG 1280 × 720 por página en `svg_output/` con nombres numerados y un archivo UTF-8 `notes/<nombre-del-svg>.md` por página. Abre cada nota con `[notes-id:<id>]` seguido del texto aprobado. Usa `data-pptx-shape-name="claim:<id>"` en la forma de texto que lleva cada afirmación. Conserva los bloques que comparte Fiel, incluidos los espacios y signos en los cambios de estilo.
3. Usa el conversor nativo con una ruta de salida nueva. Añade `--native-data` cuando el SVG incluya tablas o gráficos correctamente marcados y el resultado requiera datos editables. Declara explícitamente en el gráfico la paleta, el fondo y los colores de ejes y serie. Contrasta los datos y la legibilidad en el PPTX.

```powershell
python -X utf8 "<RUTA_SKILL_SLIDES>/scripts/export_ppt_master.py" --project "<PROYECTO>" --output "<NOMBRE>_libre.pptx"
```

El script ejecuta la comprobación SVG final y exporta desde `svg_output/` con notas. Si se solicita exportación de datos nativos, registra primero la huella de las formas visibles de los gráficos y tablas. Conserva el SVG, las notas, el reporte de exportación y las fuentes de datos del encargo.

El método adapta la separación entre estrategia, especificación visual y construcción página a página de [PPT Master v6.10.0](https://github.com/hugohe3/ppt-master/tree/d8f704bc8c1552d53a8769b55d1eecd22c782042). Su [galería](https://hugohe3.github.io/ppt-master-examples/) sirve para estudiar composiciones.
