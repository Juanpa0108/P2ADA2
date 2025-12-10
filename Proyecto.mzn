% Proyecto MinPol - Minimización de Polarización
% Análisis de Algoritmos II

% =============================================
% PARÁMETROS
% =============================================

% Número total de personas
int: n;

% Número de opiniones posibles
int: m;

% Distribución inicial de personas por opinión
array[1..m] of int: p;

% Valores de las opiniones
array[1..m] of float: v;

% Personas con cada nivel de resistencia por opinión
% s[i,k] = personas con opinión i y resistencia k (1=baja, 2=media, 3=alta)
array[1..m, 1..3] of int: s;

% Costo total máximo permitido
float: ct;

% Movimientos máximos permitidos
float: maxMovs;

% Factores de resistencia
array[1..3] of float: r = [1.0, 1.5, 2.0];

% =============================================
% VARIABLES DE DECISIÓN
% =============================================

% x[k,i,j] = personas con resistencia k que van de opinión i a opinión j
array[1..3, 1..m, 1..m] of var 0..n: x;

% Distribución final de personas por opinión
array[1..m] of var 0..n: p_final;

% =============================================
% RESTRICCIONES
% =============================================

% 1. No se pueden mover más personas de las disponibles con cada resistencia
constraint forall(k in 1..3, i in 1..m) (
    sum(j in 1..m)(x[k,i,j]) <= s[i,k]
);

% 2. No se permite auto-movimiento (de i a i)
constraint forall(k in 1..3, i in 1..m) (
    x[k,i,i] = 0
);

% 3. Cálculo de distribución final
constraint forall(i in 1..m) (
    p_final[i] = p[i] + 
                 sum(k in 1..3, j in 1..m)(x[k,j,i]) - 
                 sum(k in 1..3, j in 1..m)(x[k,i,j])
);

% 4. Restricción de costo total
constraint sum(k in 1..3, i in 1..m, j in 1..m)(
    x[k,i,j] * abs(i - j) * r[k]
) <= ct;

% 5. Restricción de movimientos máximos
constraint sum(k in 1..3, i in 1..m, j in 1..m)(
    x[k,i,j] * abs(i - j)
) <= maxMovs;

% 6. Conservación de población total
constraint sum(i in 1..m)(p_final[i]) = n;

% 7. No negatividad implícita en definición de variables

% =============================================
% CÁLCULO DE LA MEDIANA
% =============================================

% Para calcular la mediana, necesitamos encontrar el valor v_i tal que
% al menos la mitad de las personas tengan opiniones con valor <= v_i
% y al menos la mitad tengan opiniones con valor >= v_i

% Variable para la opinión que contiene la mediana
var 1..m: idx_mediana;

% Acumulado de personas hasta cada opinión (asumiendo opiniones ordenadas por valor)
array[1..m] of var 0..n: acumulado;

% Calcular acumulados (solo funciona si v está ordenado)
constraint acumulado[1] = p_final[1];
constraint forall(i in 2..m)(
    acumulado[i] = acumulado[i-1] + p_final[i]
);

% La mediana está en la opinión donde el acumulado pasa de < n/2 a >= n/2
% Simplificación: usamos la opinión del elemento central
constraint acumulado[idx_mediana] >= (n div 2) + 1;
constraint if idx_mediana > 1 then 
    acumulado[idx_mediana - 1] < (n div 2) + 1 
else true endif;

% Valor de la mediana
var float: mediana = v[idx_mediana];

% =============================================
% CÁLCULO DE POLARIZACIÓN
% =============================================

% Diferencias absolutas con linearización
array[1..m] of var 0.0..1.0: diferencias;

constraint forall(i in 1..m) (
    diferencias[i] >= v[i] - mediana /\
    diferencias[i] >= mediana - v[i]
);

% Polarización total
var float: polarizacion = sum(i in 1..m)(p_final[i] * diferencias[i]);

% =============================================
% FUNCIÓN OBJETIVO
% =============================================

solve 
    :: restart_luby(250)
    :: int_search(
        [x[k,i,j] | k in 1..3, i in 1..m, j in 1..m where i != j],
        first_fail,
        indomain_min,
        complete
    )
    minimize polarizacion;

% =============================================
% SALIDA FORMATEADA
% =============================================

output [
    "===========================================\n",
    "RESULTADOS DE OPTIMIZACION - MinPol\n",
    "===========================================\n\n",

    "Polarizacion Final: ", show_float(6, 3, polarizacion), "\n",
    "Mediana: ", show_float(6, 3, mediana), " (Opinion ", show(idx_mediana), ")\n\n",

    "Distribucion Inicial: [", 
    concat([show(p[i]) ++ if i < m then ", " else "" endif | i in 1..m]), 
    "]\n",

    "Distribucion Final:   [", 
    concat([show(p_final[i]) ++ if i < m then ", " else "" endif | i in 1..m]), 
    "]\n\n",

    "Costo Total Usado: ", 
    show_float(6, 2, sum(k in 1..3, i in 1..m, j in 1..m)(
        x[k,i,j] * abs(i - j) * r[k]
    )), " / ", show_float(6, 2, ct), "\n",

    "Movimientos Totales: ",
    show(sum(k in 1..3, i in 1..m, j in 1..m)(
        x[k,i,j] * abs(i - j)
    )), " / ", show(maxMovs), "\n\n",

    "===========================================\n",
    "MATRICES DE MOVIMIENTOS\n",
    "===========================================\n\n",

    "--- Resistencia BAJA (k=1, factor=1.0) ---\n"
] ++
[
    concat([show(x[1,i,j]) ++ if j < m then "," else "" endif | j in 1..m]) ++ "\n"
    | i in 1..m
] ++
[
    "\n--- Resistencia MEDIA (k=2, factor=1.5) ---\n"
] ++
[
    concat([show(x[2,i,j]) ++ if j < m then "," else "" endif | j in 1..m]) ++ "\n"
    | i in 1..m
] ++
[
    "\n--- Resistencia ALTA (k=3, factor=2.0) ---\n"
] ++
[
    concat([show(x[3,i,j]) ++ if j < m then "," else "" endif | j in 1..m]) ++ "\n"
    | i in 1..m
] ++
[
    "\n===========================================\n",
    "FORMATO DE SALIDA PARA ARCHIVO .txt\n",
    "===========================================\n\n",
    show(polarizacion), "\n",
    "1\n"
] ++
[
    concat([show(x[1,i,j]) ++ if j < m then "," else "" endif | j in 1..m]) ++ "\n"
    | i in 1..m
] ++
["2\n"] ++
[
    concat([show(x[2,i,j]) ++ if j < m then "," else "" endif | j in 1..m]) ++ "\n"
    | i in 1..m
] ++
["3\n"] ++
[
    concat([show(x[3,i,j]) ++ if j < m then "," else "" endif | j in 1..m]) ++ "\n"
    | i in 1..m
];
