---
name: humanizer
description: Redacta y pule prosa académica en español o inglés preservando hechos, notación y estructura. Úsala al pedir un pulido editorial o cuando una fase de redacción de Markdown la invoque.
---

# Humanizer académico

Adapta la redacción a la audiencia, la rúbrica, el idioma y la disciplina. Aplica estas pautas al redactar y, si ya hay borrador, corrige únicamente los fragmentos que lo necesiten. Para una solución en el chat o un guion breve, basta con una lectura editorial.

- Empieza por el argumento, el dato o el paso del cálculo. Prefiere «es», «muestra» o «evalúa» a «se erige como», «pone de manifiesto» o «realiza una evaluación». Sustituye elogios e intensificadores vagos por evidencia disponible.
- Elimina el metadiscurso repetitivo («cabe destacar», *it is worth noting*), los cierres ceremoniales, las antítesis prefabricadas, las tríadas decorativas y los gerundios que repiten la frase anterior («garantizando así», *ensuring a seamless…*).
- Conserva el nombre canónico de cada término técnico. Ajusta la longitud de las oraciones al razonamiento y usa listas cuando la estructura del contenido las pida.
- Preserva hechos, matices, incertidumbre, cifras, signos, unidades, fórmulas, definiciones, pasos de cálculo, citas, referencias, tablas, código y declaraciones de originalidad o uso de IA. Mantén literales los enunciados y citas textuales. Respeta las zonas editables y el formato que fija la skill de origen.

## Auditoría de Markdown

Para un Markdown guardado, ejecuta el [auditor local](scripts/audit_humanizer.py). Usa el modo `proyecto`, `ejercicios` o `apuntes` según el flujo. Para otros textos puedes omitir `--mode`. Las incidencias orientan la revisión editorial. Si la densidad supera 8 incidencias por mil palabras o detectas un problema crítico, corrige los pasajes pertinentes en un solo pase. Revisa las alertas en contexto, en especial dentro de bloques protegidos por el flujo de origen.

```powershell
python "<RUTA_SKILL_HUMANIZER>/scripts/audit_humanizer.py" --mode <modo> --input "<borrador.md>"
python "<RUTA_SKILL_HUMANIZER>/scripts/audit_humanizer.py" --verify-invariance "<antes.md>" "<despues.md>"
```

Al pulir un Markdown existente, compara la versión anterior con la revisada antes de entregar. Conserva los hechos y el formato mediante revisión editorial además de la comprobación de cifras, fórmulas, citas y referencias que implementa el auditor. Si el verificador detecta diferencias, corrige o descarta el cambio editorial afectado. Usa el manifiesto del flujo para registrar temporales y, cuando se requiera, añade `--json-report "<informe.json>"` al comando de auditoría.

## Comprobación técnica del PDF

Si una fase de maquetación exige revisar restos de Markdown o expresiones de chatbot, usa directamente el auditor con `--input "<entregable.pdf>"` y revisa sus hallazgos junto con el PDF renderizado. La lectura del PDF requiere PyMuPDF. Conserva la prosa aprobada durante la maquetación.
