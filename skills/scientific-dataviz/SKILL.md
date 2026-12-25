---
name: scientific-dataviz
description: "Diseña figuras, diagramas y gráficas vectoriales de calidad publicación científica (Nature, IEEE, ACM) en Python (matplotlib, seaborn) para Typst y presentaciones con paletas accesibles y tipografía uniforme."
---

# Visualización Científica de Calidad Publicación (`scientific-dataviz`)

Produce figuras, gráficos analíticos y diagramas de datos con estándares rigurosos de publicación académica internacional (estilo Nature, IEEE, ACM, Science, Elsevier). 

Garantiza exportación vectorial nativa, perfecta sincronización tipográfica con documentos Typst, legibilidad universal para personas daltónicas y máxima tasa de datos-tinta según los principios de Edward Tufte.

---

## Cuándo Usar

- Al redactar memorias de proyectos o trabajos académicos con [`proyecto`](../proyecto/SKILL.md) o [`pdf`](../pdf/SKILL.md) que requieran figuras vectoriales.
- Al generar gráficos de alto impacto para presentaciones vectoriales con [`slides`](../slides/SKILL.md).
- Al procesar datos de simulaciones, bancos de pruebas (*benchmarks*), experimentos de laboratorio o resultados de bioinformática/química computacional.
- Cuando el usuario invoque `/scientific-dataviz`, pida "hazme un gráfico estilo publicación", "mejora esta figura para un paper" o "genera una gráfica vectorial en Python".

---

## Los 6 Principios Editoriales de Publicación

### 1. Formato Vectorial Primario
- **Para Typst / Memorias**: Exportar siempre a formato **`.pdf`** vectorial (preserva texto y trazos con nitidez matemática infinita).
- **Para Diapositivas**. Exporta obligatoriamente **`.png` a 300 DPI o más**, con `bbox_inches='tight'`, para su inserción con `python-pptx`.
- **Para Web**. Puedes exportar adicionalmente `.svg` vectorial.

### 2. Sincronización Tipográfica y Compatibilidad
- **Modo Mathtext (Por Defecto - Sin dependencias externas)**:
  - Usa los presets `pdf_a`, `pdf_b`, `slides_light` o `slides_dark` de `scripts/academic_style.py` (se conservan `latex_a` y `latex_b` como alias). El preset A combina Mathtext `cm` con una fuente serif disponible. B y diapositivas usan `stix`. El script comprueba las fuentes del sistema y avisa al elegir respaldo, con `pdf.fonttype = 42` para la exportación.

### 3. Jerarquía y Tamaños de Fuente Relativos
Para figuras de columna estándar (3,3" a 3,5") o de ancho completo (6,5" a 7,0"):
- **Título o identificador de panel**: 9 - 10 pt (negrita moderada, ej. `(a)`).
- **Etiquetas de ejes (*axis labels*)**: 9 - 10 pt.
- **Marcas de graduación (*tick labels*)**: 8 pt.
- **Leyendas y anotaciones internas**: 7,5 - 8 pt.

### 4. Accesibilidad y Color Universal (CUD - Daltonismo)
- **Paletas discretas / categóricas**: Paleta Okabe-Ito (estándar Nature), ColorBrewer (`Dark2`, `Set2`) o Seaborn `colorblind`.
- **Paletas continuas**: `cividis` (óptima para daltonismo severo), `viridis`, `plasma`, `magma`.
- **Prohibiciones Terminantes**:
  - Prohibido el uso de la escala `jet` o `rainbow` (falsos gradientes visuales).
  - Prohibido distinguir dos series únicamente por la combinación rojo/verde.
- **Codificación Redundante**: Si una serie difiere en color, debe diferir también en **estilo de línea** (`-`, `--`, `-.`, `:`) o **marcador** (`o`, `s`, `^`, `D`).

### 5. Tasa Datos-Tinta de Tufte (Minimalismo)
- Elimina marcos redundantes con `sns.despine(top=True, right=True)`.
- Rejilla suave y secundaria: `linestyle='--'`, `alpha=0.25`, `linewidth=0.5`.
- Leyendas sin cajas pesadas (`frameon=False`), ubicadas en zonas de baja densidad de puntos.

### 6. Rigor Físico, Notacional y Dimensional
- Las etiquetas de los ejes deben incluir **la magnitud formal en cursiva matemática y la unidad del SI normalizada entre corchetes**:
  - Correcto: `Tiempo de respuesta, $t$ [$\mu\mathrm{s}$]` o `Entalpía libre, $\Delta G^\circ$ [$\mathrm{kJ}\cdot\mathrm{mol}^{-1}$]`.
  - En Mathtext usar siempre la letra griega directa `\mu` y no paquetes de texto externos.

---

## Plantilla Maestra Configurable en Python

```python
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Resuelve esta ruta absoluta al generar el script de la figura.
import shutil
import sys
sys.path.insert(0, r"<RUTA_WORKSPACE>\.agents\skills\scientific-dataviz\scripts")
from academic_style import apply_style, OKABE_ITO


def setup_academic_style(use_system_tex=False, preset="latex_a"):
    config = apply_style(preset)
    if use_system_tex:
        if shutil.which("pdflatex") is None:
            raise RuntimeError("text.usetex requiere un compilador LaTeX disponible")
        plt.rcParams["text.usetex"] = True
    return config

```

---

## CLI, Dependencias y Conservación de Fuentes

`python scripts/academic_style.py --check-presets` valida los cuatro presets. `--preset slides_dark` muestra la configuración seleccionada y la aplica si `matplotlib` está disponible. La inspección usa la biblioteca estándar y consulta las fuentes existentes en `C:\Windows\Fonts`. La ausencia de `matplotlib` se informa en la salida. Para renderizar las recetas se requieren `matplotlib`, `numpy` y `seaborn`.

Conserva siempre los scripts generadores de figuras. En un proyecto se guardan en `00_Fuentes_y_Datos/Scripts/`, con la versión o SHA-256 de `Parametros.md` utilizada y las rutas de datos en la cabecera. Para figuras sin `Parametros.md`, registra su procedencia y parámetros en la cabecera. Registra las salidas y temporales en el manifiesto de ejecución. La limpieza automática se limita a los temporales registrados, conservando los generadores.

## Recetas y Casos de Uso Universitarios

### Caso 1: Comparativa de Rendimiento Algorítmico (Escala Semilogarítmica con Barras de Error)

```python
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

setup_academic_style()

fig, ax = plt.subplots(figsize=(3.5, 2.8))

tamanos = np.array([1000, 5000, 10000, 50000, 100000])
tiempo_alg_a = np.array([0.12, 0.75, 1.82, 11.40, 26.50])
err_a = tiempo_alg_a * 0.08

tiempo_alg_b = np.array([0.05, 0.38, 0.82, 4.90, 11.20])
err_b = tiempo_alg_b * 0.06

# Codificación redundante: Color + Estilo de línea + Marcador
ax.errorbar(tamanos, tiempo_alg_a, yerr=err_a, fmt='-o', color=OKABE_ITO[0],
            label=r'Algoritmo $\mathcal{O}(n \log n)$', capsize=3, capthick=0.8)
ax.errorbar(tamanos, tiempo_alg_b, yerr=err_b, fmt='--s', color=OKABE_ITO[1],
            label=r'Optimizado con SIMD', capsize=3, capthick=0.8)

ax.set_xscale('log')
ax.set_yscale('log')
ax.set_xlabel(r'Tamaño del conjunto de datos, $N$')
ax.set_ylabel(r'Tiempo de ejecución, $t$ [$\mathrm{ms}$]')
ax.grid(True, which='both', linestyle='--', alpha=0.25)
sns.despine(ax=ax, top=True, right=True)

ax.legend(frameon=False, loc='upper left')

# Exportar vectoriales
plt.savefig('benchmark_rendimiento.pdf')
plt.savefig('benchmark_rendimiento.png', dpi=300)
plt.close()
```

---

### Caso 2: Panel Multi-Gráfico (*Subplots*) con Regresión y Residuos

```python
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

setup_academic_style()

np.random.seed(42)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 2.9))

# Panel (a): Dispersión y Regresión
x = np.linspace(1, 10, 30)
y = 2.5 * x + np.random.normal(0, 1.5, size=30)

sns.regplot(x=x, y=y, ax=ax1, color=OKABE_ITO[0], ci=95,
            scatter_kws={'s': 20, 'alpha': 0.8},
            line_kws={'linewidth': 1.5})
ax1.set_title(r'$\mathbf{(a)}$ Calibración experimental', loc='left', fontsize=9)
ax1.set_xlabel(r'Concentración, $C$ [$\mathrm{mmol}\cdot\mathrm{L}^{-1}$]')
ax1.set_ylabel(r'Señal de respuesta, $S$ [$\mathrm{u.a.}$]')
ax1.grid(True, linestyle='--', alpha=0.25)
sns.despine(ax=ax1, top=True, right=True)

# Panel (b): Distribución de Residuos
residuos = y - (2.5 * x)
sns.histplot(residuos, kde=True, ax=ax2, color=OKABE_ITO[2],
             stat="density", linewidth=0)
ax2.set_title(r'$\mathbf{(b)}$ Análisis residual', loc='left', fontsize=9)
ax2.set_xlabel(r'Residuo de calibración, $\varepsilon$ [$\mathrm{u.a.}$]')
ax2.set_ylabel(r'Densidad de probabilidad')
ax2.grid(True, linestyle='--', alpha=0.25)
sns.despine(ax=ax2, top=True, right=True)

plt.tight_layout()
plt.savefig('panel_calibracion_residuos.pdf')
plt.savefig('panel_calibracion_residuos.png', dpi=300)
plt.close()
```

---

## Opción ligera en Typst puro (`@preview/lilaq:0.7.0`)

Para documentos **PDF/Typst** con gráficos 2D estándar (líneas, dispersión, barras) a partir de CSV o datos *inline*, se recomienda usar **`@preview/lilaq:0.7.0`** en Typst puro en lugar de levantar subprocesos Python de `matplotlib`. Compila en menos de 1 s con bajo consumo de CPU/RAM (una vez cacheado en `%LOCALAPPDATA%\typst\packages\preview\`) e integra de forma nativa la tipografía y las ecuaciones del documento.

- **Usa Lilaq (`@preview/lilaq:0.7.0`)**: gráficos 2D estándar desde CSV o *inline* destinados solo a PDF/Typst, manteniendo los principios editoriales (paleta Okabe-Ito, codificación redundante de trazo/marcador, etiquetas con unidades SI y leyendas limpias).
- **Mantén `matplotlib` / `seaborn`**: estadística avanzada (regresiones con IC, KDE/distribuciones), mapas de calor o paneles multi-gráfico complejos, o exportación **PNG ≥ 300 DPI** para [`slides`](../slides/SKILL.md).

```typst
#import "@preview/lilaq:0.7.0" as lq
#let oi-blue = rgb("#0072B2")
#let oi-orange = rgb("#E69F00")
#let oi-green = rgb("#009E73")

// Líneas desde CSV (con codificación redundante)
#let rows = csv("datos.csv").slice(1)
#let xs = rows.map(r => float(r.at(0)))
#let ya = rows.map(r => float(r.at(1)))
#let yb = rows.map(r => float(r.at(2)))

#figure(
  lq.diagram(
    width: 11cm, height: 6.2cm,
    xlabel: [Tiempo, $t$ [s]],
    ylabel: [Respuesta, $y$ [u.a.]],
    legend: (position: left + top),
    lq.plot(xs, ya, mark: "o", color: oi-blue, stroke: (paint: oi-blue, thickness: 1.4pt), label: [Serie A]),
    lq.plot(xs, yb, mark: "s", color: oi-orange, stroke: (paint: oi-orange, thickness: 1.4pt, dash: "dashed"), label: [Serie B]),
  ),
  caption: [Evolución experimental desde CSV.],
)

// Barras inline
#figure(
  lq.diagram(
    width: 11cm, height: 6.2cm,
    xlabel: [Método], ylabel: [Eficiencia, $eta$ [%]],
    xaxis: (ticks: range(3).zip(("M1", "M2", "M3")), subticks: none),
    lq.bar(range(3), (12, 28, 45), fill: oi-green.lighten(25%), stroke: (paint: oi-green.darken(25%), thickness: 0.8pt)),
  ),
  caption: [Comparativa por método.],
)
```

---

## Flujo de Inserción en Typst (`pdf` / `proyecto`)

Una vez generadas las figuras vectoriales en `.pdf`:

```typst
#figure(
  image("00_Fuentes_y_Datos/Figuras/benchmark_rendimiento.pdf", width: 85%),
  caption: [Comparativa de tiempo de ejecución en escala log-log ($N = 10^3$ a $10^5$). Las barras de error representan la desviación estándar ($n = 10$).],
) <fig:benchmark>
```
