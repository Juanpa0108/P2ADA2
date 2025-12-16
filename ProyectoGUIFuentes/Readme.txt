MINPOL — Minimización de Polarización (MiniZinc + Flask + Web)

DESCRIPCIÓN
-----------
Proyecto académico (Análisis de Algoritmos II - 2025).
Busca minimizar la polarización de una población moviendo personas entre opiniones
bajo restricciones de costo y límites de movimientos, considerando niveles de resistencia.

La polarización final se calcula como:
Pol = sum_i p_final[i] * | v[i] - mediana |

Donde:
- p_final es la distribución final después de los movimientos.
- mediana es la opinión que contiene la mediana (asumiendo v ordenado).

ARCHIVOS PRINCIPALES
--------------------
- Proyecto.mzn:
  Modelo MiniZinc con variables, restricciones, mediana, polarización y output.
- server.py:
  Servidor Flask que recibe un .dzn (como texto), ejecuta MiniZinc con time limit
  y devuelve la salida al frontend.
- minipol_utils.py:
  Herramientas para convertir .txt -> .dzn, validar datos y ejecutar MiniZinc por consola.
- index.html:
  Interfaz web para cargar datos, generar DZN y ejecutar el modelo.

REQUISITOS
----------
1) MiniZinc instalado y disponible en PATH:
   minizinc --version

2) Python 3.x + librerías:
   pip install flask flask-cors

EJECUCIÓN (MODO WEB)
-------------------
1) Ejecuta el servidor:
   python server.py

2) Abre en el navegador:
   http://localhost:5000

3) En la interfaz:
   - Carga un archivo .txt o pega los datos
   - Click en "Cargar Datos"
   - Click en "Ejecutar MiniZinc Directamente"
   - Ingresa timeout (ej 60)
   - Revisa resultados en el área de salida

FORMATO DE ENTRADA (.txt)
-------------------------
El archivo .txt debe tener las líneas así:

1) n
2) m
3) p (m enteros separados por coma)
4) v (m floats separados por coma)
5..(4+m): m filas s[i] con 3 enteros: baja, media, alta
penúltima: ct
última: maxMovs

Ejemplo:
10
3
3,3,4
0.297,0.673,0.809
1,2,0
0,3,0
2,1,1
25
5

EJECUCIÓN POR CONSOLA (UTILIDADES)
---------------------------------
Convertir .txt a .dzn:
  python minipol_utils.py convert entrada.txt DatosProyecto.dzn

Validar datos:
  python minipol_utils.py validate entrada.txt

Resolver con MiniZinc:
  python minipol_utils.py solve Proyecto.mzn DatosProyecto.dzn

PROBLEMAS COMUNES
-----------------
- Ruta del modelo en server.py:
  Está configurado como '../Proyecto.mzn'. Si server.py y Proyecto.mzn están en la misma
  carpeta, cambia a 'Proyecto.mzn'.

- v debe estar ordenado:
  El cálculo de mediana asume que v está ordenado por índice de opinión.

- minizinc no encontrado:
  Falta instalarlo o agregarlo al PATH.

- timeout:
  Si el tiempo se agota, puede devolver la mejor solución encontrada hasta ese momento.

SALIDA
------
Se muestra:
- Polarización final
- Mediana e índice
- Distribución inicial y final
- Costo usado / ct
- Movimientos totales / maxMovs
- Matrices de movimientos por resistencia (baja/media/alta)

