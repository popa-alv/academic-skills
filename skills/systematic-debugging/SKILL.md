---
name: systematic-debugging
description: "Metodología rigurosa de depuración y resolución de bugs guiada por TDD, aislamiento causal y verificación sin regresiones para código y prácticas de laboratorio."
---

# Protocolo de Depuración Sistemática (`systematic-debugging`)

Establece una metodología científica de ingeniería de software para diagnosticar, aislar y subsanar defectos, errores de ejecución y comportamientos anómalos en proyectos de programación, algoritmos y prácticas de laboratorio de `UNI`.

Inspirada en el marco de ingeniería rigurosa de Jesse Vincent (`obra/superpowers`) y en el ciclo TDD (*Test-Driven Development*), **elimina por completo las modificaciones a ciegas, las conjeturas no demostradas y los parches superficiales**.

---

## Cuándo Usar

- Al encontrarse con un fallo de ejecución (*runtime error*, *segmentation fault*, *memory leak*, excepciones no capturadas).
- Cuando un algoritmo, simulación o cálculo numérico produzca resultados divergentes respecto a las especificaciones o soluciones oficiales.
- En sesiones de laboratorio de programación (C, C++, Python, Java, Rust, etc.).
- Cuando el usuario invoque `/systematic-debugging`, diga "tengo un bug en este código", "no pasa los tests" o "ayúdame a encontrar el fallo".

---

## Las 5 Reglas de Oro Inviolables

1. **Regla de Sangre (Red First Obligatorio)**:
   - **Queda terminantemente prohibido modificar el código de producción** antes de contar con un test unitario o script de reproducción mínimo y determinista que falle de forma consistente en rojo (`FAIL`).
2. **Causa Raíz vs. Síntoma Aparente**:
   - No apliques "tiritas" en el punto donde salta el error (ej.: añadir un `if (x != null)` apresurado si la verdadera anomalía es que `x` nunca debió ser nulo aguas arriba). Identifica el invariante o precondición que se violó.
3. **Parche Quirúrgico Mínimo (Zero-Refactor Durante el Fix)**:
   - Modifica exclusivamente las líneas estrictamente necesarias para subsanar el defecto. Prohibido aprovechar la corrección del bug para reorganizar archivos, cambiar nombres de variables ajenas o reformatear estilos.
4. **Verificación Bipolar (Rojo $\rightarrow$ Verde)**:
   - Demuestra formalmente que el test de reproducción falla con el código antiguo y pasa limpiamente con el parche implementado.
5. **Certificación Contra Regresiones**:
   - Todo arreglo debe culminar ejecutando la suite completa de pruebas del proyecto para asegurar que ningún comportamiento preexistente se ha degradado.

---

## Protocolo Paso a Paso en 5 Fases

```mermaid
flowchart TD
    P1[1. Caracterización del Fallo] --> P2[2. Escribir Test de Reproducción Mínimo en ROJO]
    P2 --> P3[3. Hipótesis Causal y Verificación de Invariante]
    P3 --> P4[4. Aplicar Parche Quirúrgico]
    P4 --> P5[5. Verificación Verde + Cero Regresiones + Post-Mortem]
```

---

### FASE 1: Caracterización y Aislamiento del Fallo

1. **Recolección de Evidencias**:
   - Entrada mínima exacta (*minimal failing input*) que desencadena la anomalía.
   - Comportamiento esperado según la especificación del problema o profesor.
   - Comportamiento observado real y traza completa (*stack trace*, código de salida del compilador o debugger).
2. **Delimitación del Alcance**:
   - Determina si el problema es de tipos/compilación, de lógica algorítmica, de límites de memoria/punteros o de concurrencia.

---

### FASE 2: Creación del Test de Reproducción Mínimo (*Repro Test*)

#### Extensión E4 de Exploración Multi-Hipótesis

Esta modalidad corresponde exclusivamente a una sesión de `systematic-debugging` solicitada por el usuario. Propón dos o tres exploradores cuando existan causas plausibles en subsistemas independientes y la complejidad justifique la coordinación. La ejecución paralela requiere el consentimiento y la comprobación de capacidades de E1.

Cada explorador recibe una hipótesis, una copia fija del código y las evidencias autorizadas, con las exclusiones del coordinador. Sus permisos sobre el repositorio son de solo lectura. Devuelve por respuesta el mecanismo causal propuesto, un test mínimo reproducible, la entrada y el resultado esperado si la hipótesis es correcta. El coordinador conserva esas propuestas y sus revisiones en el manifiesto.

Solo el coordinador escribe el **test rojo** y el **parche**. Reproduce las propuestas que mejor discriminan las hipótesis, conserva la evidencia de fallo determinista y descarta las explicaciones refutadas. Tras identificar la causa, mantiene el recorrido de las fases siguientes y las reglas Red First, parche quirúrgico, paso a verde y suite completa.

Ante una herramienta ausente, falta de respuesta o desacuerdo tras dos rondas, el coordinador investiga en secuencial y marca la falta de verificación independiente. El resultado de la depuración conserva su test, evidencias y ficha de transferencia.


1. Diseña la prueba unitaria más simple posible que reproduzca el error sin componentes ajenos al problema.
2. Ejecuta el test en el código actual y **confirma que falla de forma clara y determinista**:
   ```bash
   # Python / pytest
   pytest tests/test_repro_bug.py -v
   # Salida esperada: FAILED (assert x == expected)
   ```
   ```bash
   # C/C++ con sanitizers
   gcc -fsanitize=address,undefined -g test_repro.c modulo.c -o test_repro
   ./test_repro
   # Salida esperada: AddressSanitizer: stack-buffer-overflow
   ```

---

### FASE 3: Formulación y Falsación de Hipótesis

Formula una **hipótesis causal explícita y falsable** antes de editar código:
> *"El fallo ocurre porque la función calcula el límite con `<=` en lugar de `<`, escribiendo el byte nulo en la posición indexada fuera del búfer asignado."*

- Rastrear el flujo de ejecución mediante trazas o inspección de variables en el punto crítico.
- Si la hipótesis no explica el 100% de la traza, descártala y formula una nueva antes de escribir una sola línea de código de producción.

---

### FASE 4: Aplicación del Parche Quirúrgico

1. Edita el archivo origen aplicando la modificación mínima para restaurar el invariante roto.
2. Evita tocar dependencias secundarias o lógica circundante.
3. Mantén intactas las convenciones de nomenclatura y estilo del repositorio.

---

### FASE 5: Doble Verificación y Registro Post-Mortem

1. **Verificación Directa**: Ejecuta el test de reproducción y certifica que pasa a verde (`PASSED` o código 0).
2. **Comprobación de Regresiones**: Ejecuta la suite de pruebas completa del proyecto o laboratorio.
3. **Ficha Post-Mortem de Cierre**: Entrega al estudiante una síntesis estructurada del aprendizaje:

---

## Ejemplos Completos y Reproducibles de Aplicación

### Ejemplo 1: Python — Error de Estado Mutable Compartido

#### 1. Código Defectuoso
Una función acumuladora en un algoritmo de búsqueda en grafos produce resultados contaminados entre invocaciones sucesivas:
```python
# graph_utils.py (Defectuoso)
def registrar_camino(nodo, camino=[]):
    camino.append(nodo)
    return camino
```

#### 2. Test de Reproducción (Falla en Rojo)
```python
# test_repro.py
def test_registrar_camino_independiente():
    res1 = registrar_camino('A')
    res2 = registrar_camino('B')
    assert res1 == ['A'], f"Esperado ['A'], obtenido {res1}"
    assert res2 == ['B'], f"Esperado ['B'], obtenido {res2}"
```
**Resultado**: `FAILED: assert ['A', 'B'] == ['B']`.

#### 3. Causa Raíz
La lista por defecto `camino=[]` se evalúa una única vez durante la definición de la función en tiempo de carga del módulo, mutando el mismo objeto de memoria en cada llamada posterior.

#### 4. Parche Quirúrgico
```python
# graph_utils.py (Corregido)
def registrar_camino(nodo, camino=None):
    if camino is None:
        camino = []
    camino.append(nodo)
    return camino
```

#### 5. Verificación
El test `test_repro.py` pasa a verde (`PASSED`). La suite de regresión completa reporta 0 fallos.

---

### Ejemplo 2: C — Desbordamiento Off-by-One en Búfer de Pila

#### 1. Código Defectuoso
En una práctica de sistemas de segundo año, una rutina de copia segura de cadenas desborda el búfer destino:
```c
// str_utils.c (Defectuoso)
#include "str_utils.h"

void safe_copy(char *dest, const char *src, size_t max_len) {
    size_t i;
    for (i = 0; i <= max_len && src[i] != '\0'; i++) {
        dest[i] = src[i];
    }
    dest[i] = '\0'; // ERROR: Si src tiene longitud >= max_len, escribe en dest[max_len] (fuera de límites)
}
```

#### 2. Test de Reproducción con AddressSanitizer (Falla en Rojo)
```c
// test_repro_buffer.c
#include <assert.h>
#include <string.h>
#include "str_utils.h"

int main(void) {
    char dest[8];
    safe_copy(dest, "12345678", sizeof(dest));
    assert(dest[7] == '\0');
    return 0;
}
```
**Compilación y Ejecución**:
```bash
gcc -fsanitize=address,undefined -g test_repro_buffer.c str_utils.c -o test_repro_buffer
./test_repro_buffer
```
**Salida**: `AddressSanitizer: stack-buffer-overflow on address ... WRITE of size 1`.

#### 3. Causa Raíz e Invariante Violado
- **Invariante**: Para un búfer de tamaño `max_len`, solo los índices `0` hasta `max_len - 1` son válidos. La posición `max_len - 1` debe contener siempre el terminador nulo `'\0'`.
- **Mecanismo**: La condición `i <= max_len` permitía que el bucle llegara a `i = max_len`, escribiendo el terminador en `dest[max_len]`.

#### 4. Parche Quirúrgico
```c
// str_utils.c (Corregido)
#include "str_utils.h"

void safe_copy(char *dest, const char *src, size_t max_len) {
    if (dest == NULL || max_len == 0) return;
    
    size_t i;
    for (i = 0; i < max_len - 1 && src[i] != '\0'; i++) {
        dest[i] = src[i];
    }
    dest[i] = '\0'; // Invariante restaurado: siempre dentro del intervalo [0, max_len - 1]
}
```

#### 5. Verificación
Recompilación y ejecución con `-fsanitize=address,undefined`: el test termina limpiamente con código de salida 0. Sin regresiones en la suite de pruebas del laboratorio.
