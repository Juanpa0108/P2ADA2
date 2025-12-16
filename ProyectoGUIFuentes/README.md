# MinPol — Minimización de Polarización (MiniZinc + Flask + Web UI)

Proyecto académico para **Análisis de Algoritmos II (2025)**.  
El objetivo es **minimizar la polarización** de una población moviendo personas entre “opiniones” bajo restricciones de **costo** y **movimientos máximos**, considerando **niveles de resistencia** al cambio.

---

## 🧠 ¿Qué problema resuelve?

Tenemos:
- `m` opiniones posibles (1..m), cada una con un valor `v[i]` (en [0,1]).
- `p[i]` personas inicialmente en cada opinión.
- `s[i,k]` personas en cada opinión con resistencia `k` (1=baja, 2=media, 3=alta).
- Restricciones:
  - No puedes mover más personas de las disponibles por resistencia.
  - No hay auto-movimientos (i → i).
  - Máximo costo total `ct`.
  - Máximo de “movimientos” `maxMovs` (distancia |i-j| acumulada).
  - Conservación de población total.

Se decide:
- `x[k,i,j]`: cuántas personas con resistencia `k` se mueven de opinión `i` a `j`.

Se calcula:
- `p_final[i]`: distribución final después de mover gente.
- `mediana`: opinión que contiene la mediana (asumiendo `v` ordenado).
- **polarización**:
  \[
  Pol = \sum_i p\_final[i] \cdot |v[i] - mediana|
  \]
  
Y se **minimiza** esa polarización.

---

## 📁 Estructura del proyecto

- `Proyecto.mzn`  
  Modelo MiniZinc: variables, restricciones, cálculo de mediana y polarización, y salida formateada.
- `server.py`  
  Servidor Flask que recibe el contenido `.dzn`, ejecuta MiniZinc con time limit y devuelve la salida.
- `minipol_utils.py`  
  Utilidades CLI para convertir `.txt → .dzn`, validar datos y ejecutar MiniZinc desde Python.
- `index.html`  
  Interfaz web para cargar datos, generar `.dzn`, ejecutar y mostrar resultados.

---

## ✅ Requisitos

### 1) MiniZinc instalado
- Debes tener `minizinc` disponible en la terminal (PATH).
- Prueba:
  ```bash
  minizinc --version
    ```
### 2) Python instalado

### 3) Ejecucion

- Arranca el servidor usando server.py
- En el navegaor ingresa a el localhost:5000
- Interatura