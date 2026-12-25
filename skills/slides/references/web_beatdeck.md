# Guía de Referencia: Web BeatDeck (`<nombre>_web/`)

> **Carga bajo demanda**: Lee esta guía únicamente cuando la salida aprobada de `/slides` incluya una presentación web interactiva (*BeatDeck*) —ya sea como complemento al `.pptx` fiel o en modo directo a web—.

---

## 1. Paradigma Central: Charlas como *Beats*, no Diapositivas

BeatDeck modela una presentación como una **secuencia narrativa de estados discretos** (*talks as beats, not slides*) en lugar de diapositivas estáticas aisladas:

- **Estado determinista `#scene.beat`**: Cada momento de la charla queda unívocamente direccionado en el hash de URL (por ejemplo `#3.2` = escena `3`, beat `2`). Permite enlazar, reanudar y sincronizar vistas de forma determinista.
- **Escenario fijo `1920x1080`**: Todo el contenido se maqueta sobre un lienzo lógico `1920x1080` (16:9) que escala proporcionalmente al viewport disponible sin reflujos ni roturas de maquetación.
- **100 % Offline y *Zero-Build***: Funciona con HTML, CSS y JavaScript planos sin compiladores (`npm`, `vite`, *bundlers*) ni CDNs externos. Todos los recursos (tipografías de respaldo, iconos y figuras locales) viven dentro de la carpeta entregable.
- **Fidelidad editorial**: Mantiene íntegras la invarianza semántica (`claim:<id>`), las notas del orador (`[notes-id:<id>]`), los títulos de acción y las reglas anti-slop definidas en [`../SKILL.md`](../SKILL.md) y [`design_systems_and_slop_gates.md`](design_systems_and_slop_gates.md).

---

## 2. Flujo de Trabajo y Puntos de Entrada

El pipeline completo sigue seis etapas secuenciales:

`fuentes -> content audit -> beat map -> dirección visual -> implementación -> verificación`

### Punto de entrada (a): Post-Blueprint / Post-PPTX
Úsalo cuando ya exista un Blueprint aprobado en Fase 1 / Puerta 1 o una presentación `.pptx` previa que deba portarse a web:

1. Si partes de un `.pptx` existente, extrae su inventario estructurado (títulos, textos, cifras, claims y notas del orador) sin releer los documentos originales:
   ```powershell
   python "<RUTA_WORKSPACE>\.agents\skills\slides\scripts\extract_pptx_to_audit.py" --pptx "<RUTA_PPTX>" --out "<RUTA_AUDIT_JSON>"
   ```
2. Transforma el Blueprint o el JSON de auditoría en el **Beat Map**, descomponiendo cada diapositiva en escena y sus pasos de revelación progresiva (*beats*).
3. Aplica la dirección visual (tema 60-30-10 y primitivas HTML), genera `deck.js` y verifica el paquete.

### Punto de entrada (b): *Direct-to-Web* desde Fase 1 (sin `.pptx`)
Úsalo cuando el encargo solicite directamente la presentación web sin generar archivo PowerPoint:

1. En Fase 1 (o Modo A antes de Puerta 1), audita las fuentes aplicando `Extract-Before-Prune` y la tabla de inventario.
2. Construye el Blueprint directamente con el esquema **Beat Map** y la propuesta de dirección visual (tema y primitivas).
3. Tras la aprobación en Puerta 1, pasa directamente a empaquetar `<nombre>_web/`, generar `deck.js` y verificar con `verify_web_deck.py`.

---

## 2.5 Puerta de Autocrítica Creativa (De «Texto + Popups» a Sistema Visual Vivo)

Antes de escribir `deck.js`, somete el **Beat Map** a este prompt de autocrítica para evitar presentaciones planas de cajas de texto con `fade-in`:

> **Prompt de Autocrítica Creativa (BeatDeck)**:
> 1. **Poda radical de texto en pantalla**: Si una frase supera ~12 palabras o parece un párrafo de PowerPoint, muévela a `notes` (Notas del Orador) y deja en el escenario solo la cifra, el verbo o la etiqueta mínima (1–8 palabras).
> 2. **Sustituye «tarjetas + popups» por metáforas visuales vivas**: Audita cada escena: ¿estás revelando recuadros de texto con `data-beat`, o estás haciendo evolucionar un sistema visual? Reemplaza listas y cajas por matrices de puntos que mutan (equipos/usuarios), curvas o diagramas SVG que se dibujan o transforman (p. ej. escalón -> rampa), carreras comparativas de barras, simulaciones de terminal/monitor en vivo o tipografía cinética gigante.
> 3. **Un click = una mutación causal**: Cada *beat* debe alterar el estado del mismo objeto visual (crecer, dividirse, saturarse, filtrarse, romperse) en lugar de apilar recuadros nuevos.
> 4. **Al menos un momento de ruptura / clímax dramático**: Incluye un cambio de estado visual contundente (alerta, fallo, *glitch* o pantalla oscura de contraste con `data-crash-beat`) en el punto de mayor tensión argumental.
> 5. **Ritmo y variedad espacial**: Alterna escenas de lienzo casi vacío (1 frase o 1 gran cifra `anchor`/`breathing`) con escenas de sistema vivo (`dense`), evitando repetir la misma composición en dos escenas seguidas y usando opcionalmente un `deck.css` local (100 % offline, reutilizando `var(--font-title)`, `var(--font-body)`, `var(--font-mono)`) para animaciones clave y micro-telemetría.

| Escena | Versión estática (evitar) | Metáfora visual viva (objetivo) | Mutación por *beat* |
| :--- | :--- | :--- | :--- |
| **Comparativa** | Tabla con 3 filas y 2 tarjetas | Carrera de barras + cifras Hero enfrentadas | `T3` -> `T4` -> desglose de drivers -> veredicto |
| **Modelo / Teoría** | Fórmulas en 2 cajas de texto | Lienzo SVG único con ejes compartidos | Ejes + ruido -> curva lineal -> escalón -> zonas muertas |
| **Equipo / Red** | Lista de 3 puntos sobre incentivos | Matriz `5x5` de nodos o topología SVG | Todos activos -> 1/25 aislado -> polizones grises -> escudo |
| **Riesgo / Fallo** | Tarjeta de advertencia estática | Terminal en vivo + clímax oscuro (`data-crash-beat`) | Métrica -> log en vivo -> *glitch* / fallo -> recuperación |

---

## 3. Esquema de la Tabla *Beat Map*

En el Blueprint, sustituye o amplía la tabla maestra con este esquema de 6 columnas:

| Escena # | Beats (1..k) | Ritmo | Primitiva visual | Claim IDs | Notas `[notes-id]` |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **1** | **1**: Portada y subtítulo · **2**: Contexto clave | `anchor` | Lienzo abierto | `claim:scope_01` | `[notes-id:s01]` Apertura e hipótesis |
| **2** | **1**: Action Title · **2**: Nodo A→B · **3**: Latencia | `dense` | `.bd-node-graph` + `data-draw-beat` | `claim:lat_p95` | `[notes-id:s02]` Flujo de datos |
| **3** | **1**: Cifra Hero · **2**: Comparativa delta | `breathing` | `data-countup` + `.bd-bento-card` | `claim:mem_30` | `[notes-id:s03]` Impacto medido |

Criterios de diseño del Beat Map:
- **`Escena #`**: Entero consecutivo `1..N`.
- **`Beats (1..k)`**: Beat `1` establece el encuadre base (*Action Title* / ancla); los beats `2..k` revelan evidencia, comparativas o transiciones paso a paso (recomendado `2..5` beats por escena para mantener ritmo ágil).
- **`Ritmo`**: `anchor` | `dense` | `breathing` (evitar `>= 3` escenas `dense` seguidas sin respiro).
- **`Primitiva visual`**: Componente estructural dominante de la escena.
- **`Claim IDs`**: Identificadores trazables al audit/Blueprint (`claim:<id>`).
- **`Notas [notes-id]`**: Identificador `[notes-id:<id>]` y guion oral completo (mensaje central, justificación y posibles preguntas).

---

## 4. Esquema de `deck.js` (`window.BEATDECK_DATA`) y Primitivas HTML

### Por qué `window.BEATDECK_DATA` en `deck.js`
En lugar de cargar un `.json` externo vía `fetch()` (que falla por políticas CORS al abrir `index.html` con protocolo `file://`), los datos de la presentación se asignan a una variable global en `deck.js`:

```javascript
window.BEATDECK_DATA = {
  "meta": {
    "title": "Título de la presentación",
    "subtitle": "Asignatura / Defensa",
    "aspect": "1920x1080",
    "version": "1.0"
  },
  "theme": "swiss_cobalt",
  "scenes": [
    {
      "id": 1,
      "rhythm": "dense",
      "kicker": "ARQUITECTURA",
      "title": "La segmentación en micro-lotes reduce un 38 % la latencia p95",
      "beats": 3,
      "claims": {
        "lat_p95": "Reducción del 38 % en latencia p95"
      },
      "notes_id": "s01",
      "notes": "Mensaje central, justificación metodológica y respuesta a posibles preguntas.",
      "html": "<div class=\"bd-bento-card\" data-beat=\"2\">...</div>"
    }
  ]
};
```

> **Regla JSON estricta**: El valor asignado a `window.BEATDECK_DATA` debe ser **JSON válido puro** (comillas dobles, sin comentarios internos, sin comas colgantes ni funciones JS). Esto garantiza carga instantánea en `file://` y parseo directo y sin errores por `verify_web_deck.py`.

### Primitivas HTML y Atributos de Beat

#### Control de visibilidad por beat
| Atributo | Comportamiento determinista respecto al `beat` actual | Uso típico |
| :--- | :--- | :--- |
| `data-beat="k"` | Visible cuando `beat >= k` (activación acumulativa). | Tarjetas, viñetas y bloques secuenciales. |
| `data-beat-from="k"` | Visible explícitamente desde `k` en adelante (`beat >= k`). | Elementos que permanecen tras aparecer. |
| `data-beat-until="k"` | Visible solo mientras `beat <= k`. | Estado «antes» que desaparece al avanzar. |
| `data-beat-only="k"` | Visible únicamente en el beat exacto `k` (`beat === k`). | Anotaciones transitorias o foco puntual. |

#### Componentes visuales y efectos
- **`data-countup`**: Anima el conteo numérico de una métrica Hero al entrar en su beat (combinable con `data-beat="k"`).
- **`.bd-terminal`**: Bloque de consola/código oscuro de alto contraste para comandos, logs o trazas con revelación progresiva por línea.
- **`.bd-node-graph` + `data-draw-beat="k"`**: Grafo vectorial SVG de nodos y conexiones; los trazos marcados con `data-draw-beat="k"` se dibujan progresivamente (`stroke-dashoffset`) al alcanzar el beat `k`.
- **`.bd-bento-card`**: Superficie estructural Bento con neutros tintados del tema activo, sin bordes gruesos ni anidamiento *Card-in-Card* (`profundidad <= 1`).
- **`.bd-table`**: Tabla editorial estilo *booktabs* (únicamente reglas horizontales, sin cuadrícula vertical), compatible con `data-beat` por fila para lectura guiada.
- **Figuras `scientific-dataviz`**: Gráficos analíticos generados localmente con [`scientific-dataviz`](../../scientific-dataviz/SKILL.md) en formato **`.svg` local** (preferido en web por nitidez vectorial) o **`.png` ($\ge 300\text{ DPI}$)** ubicados en `assets/` del paquete.
- **`data-crash-beat="k"`**: Marca elementos o nodos que sufren un fallo, alerta crítica o degradación controlada al llegar exactamente al beat `k` (útil en demos de resiliencia, cuellos de botella o errores).

---

## 5. Controles de Teclado y Modo Presentador

| Tecla | Acción |
| :---: | :--- |
| `->` / `Space` | Avanzar al siguiente *beat* (o pasar al beat `1` de la escena siguiente). |
| `<-` | Retroceder al *beat* anterior (o al último beat de la escena previa). |
| `O` | Alternar vista **Overview** (mosaico completo de escenas para navegación directa). |
| `P` | Abrir o sincronizar vista **Presenter** (escena actual, vista previa del siguiente paso, notas `[notes-id]` y cronómetro). |
| `B` | Alternar pantalla en negro (**Blackout**) durante preguntas o pausas de discusión. |
| `F` | Alternar pantalla completa (**Fullscreen**). |
| `D` | Alternar superposición **Debug** (muestra `#scene.beat`, atributos de beat y `claim:<id>` activos). |

---

## 6. Empaquetado en `<nombre>_web/`, Verificación y Previsualización

### 1. Estructura del paquete `<nombre>_web/`
Construye la carpeta final autocontenida con la siguiente disposición:
1. Copia los archivos base del motor desde `.agents/skills/slides/web_engine/` hacia `<RUTA_SALIDA>\<nombre>_web\`.
2. Escribe `<RUTA_SALIDA>\<nombre>_web\deck.js` con el objeto JSON-compatible en `window.BEATDECK_DATA`.
3. Coloca todas las figuras locales (`*.svg`, `*.png` de `scientific-dataviz` o recursos visuales) en `<RUTA_SALIDA>\<nombre>_web\assets\` y refiérelas siempre con rutas relativas (`assets/...`).

### 2. Verificación automatizada (`verify_web_deck.py`)
Valida el paquete construido antes de entregarlo:

```powershell
python "<RUTA_WORKSPACE>\.agents\skills\slides\scripts\verify_web_deck.py" --deck "<RUTA_SALIDA>\<nombre>_web"
```

Si dispones de un guion JSON aprobado (`--expected-content`), añádelo para contrastar 100 % de claims y notas:

```powershell
python "<RUTA_WORKSPACE>\.agents\skills\slides\scripts\verify_web_deck.py" --deck "<RUTA_SALIDA>\<nombre>_web" --expected-content "<RUTA_GUION_JSON>"
```

Comprueba sin consumir tokens: sintaxis JSON válida en `window.BEATDECK_DATA`, existencia real de todos los assets locales, coherencia de beats por escena, presencia de `claim:<id>` y notas `[notes-id:<id>]` en el 100 % de escenas y ausencia de dependencias remotas.

### 3. Previsualización local
- **Apertura directa offline (`file://`)**: Abre `<RUTA_SALIDA>\<nombre>_web\index.html` directamente en cualquier navegador moderno.
- **Servidor HTTP local (recomendado para modo Presenter `P` multi-ventana)**:
  ```powershell
  python -m http.server 8000 --directory "<RUTA_SALIDA>\<nombre>_web"
  ```
  Después visita `http://localhost:8000/` (por ejemplo `http://localhost:8000/#1.1`).
