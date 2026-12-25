# academic-skills

Colección de **skills para agentes de IA** orientada a flujos de trabajo académicos y técnicos: apuntes acumulados, resolución de ejercicios, maquetación en PDF con Typst, presentaciones editables, visualización científica, edición HTML y depuración sistemática.

Incluye [`AGENTS.md`](AGENTS.md) como filtro inicial de enrutamiento (*Context Gatekeeper*) para activar únicamente la skill necesaria en cada tarea y evitar sobrecargar el contexto del agente.

## Contenido (`skills/`)

| Skill | Descripción |
| --- | --- |
| `apuntes-acumulados` | Creación, actualización y fusión evolutiva de documentos maestros de estudio (`Apuntes Acumulados.md`). |
| `deep-research` | Investigación profunda multi-agente con contraste y citas de fuentes primarias *(Apache-2.0, Google Gemini)*. |
| `ejercicios` | Resolución directa y estructurada de ejercicios respetando la notación de clase. |
| `html-editorial` | Diseño y renovación de páginas HTML editoriales pensadas para estudio, lectura y consulta. |
| `humanizer` | Redacción y pulido de prosa académica en español o inglés con auditor local. |
| `pdf` | Maquetación de Markdown aprobado a PDF y fuente editable `.typ` mediante **Typst**. |
| `pipeline-ejercicios` | Orquestación en 3 fases para hojas completas de ejercicios (extracción, resolución y maquetación). |
| `scientific-dataviz` | Gráficos y figuras vectoriales de calidad publicación científica (Python / Typst). |
| `slides` | Presentaciones editables (`.pptx` / Google Slides) y modo web interactivo offline (*Beatdeck*). |
| `systematic-debugging` | Depuración guiada por TDD, aislamiento causal y verificación sin regresiones. |

## Estructura y uso

```text
academic-skills/
├── AGENTS.md                 # Enrutador y reglas de aislamiento de contexto
├── .agents/
│   ├── skills.json           # Registro local que apunta a /skills/
│   └── mcp_config.json       # Configuración MCP base (vacía)
└── skills/                   # Fuente de verdad de las 10 skills
```

1. **Clonar el repositorio** y abrirlo con un agente compatible con `AGENTS.md` y `.agents/skills`.
2. **Enlace `.agents/skills` (opcional):** si tu herramienta requiere las skills bajo `.agents/skills/` en lugar de leer `.agents/skills.json`, crea un enlace simbólico o *junction* hacia `skills/`:
   - **Windows (PowerShell):**
     ```powershell
     New-Item -ItemType Junction -Path .\.agents\skills -Target .\skills
     ```
   - **macOS / Linux:**
     ```bash
     ln -s ../skills .agents/skills
     ```
3. **Motor opcional para `slides`:** la skill `slides` contempla de forma opcional `ppt-master` en `.local/ppt-master/` (excluido del repositorio por `.gitignore`).

## Licencia y atribución

- El código y la documentación propios de este repositorio se distribuyen bajo licencia **MIT** (ver [`LICENSE`](LICENSE)).
- La skill **`skills/deep-research`** es obra de **Google Gemini** (`origin: gemini-original`) y se redistribuye bajo licencia **Apache-2.0**, conservando su aviso y metadatos originales en `skills/deep-research/SKILL.md`.
