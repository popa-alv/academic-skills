# academic-skills

A pack of 10 agent skills for academic and technical coursework, paired with [`AGENTS.md`](AGENTS.md) as a routing gatekeeper that loads only the skill required for the current task.

*(Note: the skill instruction files inside `skills/` are written in Spanish.)*

## Skills (`skills/`)

| Skill | What it does |
| --- | --- |
| `apuntes-acumulados` | Creates, updates, and merges master study notes (`Apuntes Acumulados.md`) from course slides and lectures. |
| `ejercicios` | Solves individual exercises directly in chat using the course's notation, laid out in 2-column derivation tables (`Concept/Formula \| Result and breakdown`). |
| `pipeline-ejercicios` | Runs a 3-phase workflow for complete problem sets: Phase 1 extracts problems verbatim, Phase 2 writes full Markdown solutions, and Phase 3 compiles a Typst PDF. |
| `pdf` | Typesets approved Markdown into a local PDF and editable `.typ` source using **Typst**. |
| `slides` | Builds editable presentations (`.pptx` / Google Slides) with speaker notes and an optional offline interactive web deck (*Beatdeck*). |
| `scientific-dataviz` | Generates publication-style vector figures and charts with Python (matplotlib, seaborn) or Typst. |
| `html-editorial` | Designs or restyles HTML study pages, reference sheets, and offline practice quizzes with readable typography, proper math notation, and clean navigation. |
| `humanizer` | Drafts and polishes academic prose in Spanish or English without altering facts, formulas, or citations. Includes a local Markdown/PDF auditor script. |
| `systematic-debugging` | Guides TDD-based debugging: reproducing bug test first, root-cause fix, minimal patch, and regression check. |
| `deep-research` | Runs parallel multi-agent research to verify primary sources and produce cited syntheses *(Apache-2.0, Google Gemini)*. |

### `ejercicios` vs. `pipeline-ejercicios`

- Use **`ejercicios`** for one-off questions or a few problems solved directly in chat.
- Use **`pipeline-ejercicios`** for full problem sheets where you want verbatim extraction, a saved Markdown solution file, human review gates between phases, and a compiled Typst PDF.

## How the skills connect

You do not need the whole pack to use an individual skill. Some skills run on their own; others call sibling skills during specific phases.

- **Standalone (copy just the folder):** `ejercicios`, `pdf`, `scientific-dataviz`, `html-editorial`, `humanizer`, `systematic-debugging`, `deep-research`.
- **Multi-phase workflows that call other skills:**
  - `pipeline-ejercicios` → uses `ejercicios` (Phases 1–2), `humanizer` (Phase 2 prose check), and `pdf` (Phase 3 Typst layout).
  - `apuntes-acumulados` → uses `humanizer` in Phase 2 for prose review (works without it if you skip the polish pass).
  - `pdf` → optionally uses `scientific-dataviz` for vector figures and `humanizer`'s auditor (`audit_humanizer.py`) to inspect the rendered PDF.
  - `slides` → optionally uses `humanizer` (titles and speaker notes), `scientific-dataviz` (charts/diagrams), and `.local/ppt-master/` (optional external PPTX export engine).
  - `html-editorial` → pairs naturally with notes produced by `apuntes-acumulados` and past exam files to generate offline HTML study readers or quizzes.

```text
apuntes-acumulados ──► humanizer (Phase 2)
                   └──► html-editorial (optional offline HTML quiz/reader)

pipeline-ejercicios ──► ejercicios (Phases 1–2)
                    ├──► humanizer (Phase 2)
                    └──► pdf (Phase 3) ──► scientific-dataviz (optional)

slides ──► humanizer (optional)
       ├──► scientific-dataviz (optional)
       └──► .local/ppt-master/ (optional)
```

## Example prompt for `html-editorial`

`html-editorial` does not generate study content from scratch. It works best when you give it real material (accumulated notes, past exams, or an existing HTML page) and ask it to keep the interface focused and readable:

```text
Using my accumulated notes (<path/to/notes.md>) and these past exams
(<path/to/exams_folder>), build an offline HTML practice quiz grouped by the
same topics as the notes. Keep every exam question, value, and answer key
verbatim. Do not use external sources or internet search. Put index.html at
<output_folder>/index.html and one file per topic inside <output_folder>/by_topic/.
Use html-editorial to keep typography, math notation, navigation, and mobile
layout clean and distraction-free.
```

## Structure and setup

```text
academic-skills/
├── AGENTS.md                 # Context gatekeeper and routing table
├── .agents/
│   ├── skills.json           # Local registry pointing to /skills/
│   └── mcp_config.json       # Base MCP config (empty)
└── skills/                   # Source of truth for all 10 skills
```

1. **Use the full pack:** clone this repo and open it in an agent that reads `AGENTS.md` and `.agents/skills`.
2. **Use a single skill:** copy its folder from `skills/` into your agent's skills directory. If it appears under *Multi-phase workflows* above, copy the referenced helper skills as well.
3. **Optional `.agents/skills` link:** if your tool expects skills directly under `.agents/skills/` instead of reading `.agents/skills.json`, create a junction or symlink to `skills/`:
   - **Windows (PowerShell):**
     ```powershell
     New-Item -ItemType Junction -Path .\.agents\skills -Target .\skills
     ```
   - **macOS / Linux:**
     ```bash
     ln -s ../skills .agents/skills
     ```
4. **Optional `slides` export engine:** `slides` can use `ppt-master` placed at `.local/ppt-master/` (ignored by `.gitignore`).

## License and attribution

- Original code and documentation in this repository are licensed under the **MIT License** (see [`LICENSE`](LICENSE)).
- **`skills/deep-research`** is authored by **Google Gemini** (`origin: gemini-original`) under the **Apache-2.0** license; its original metadata and attribution remain in `skills/deep-research/SKILL.md`.
