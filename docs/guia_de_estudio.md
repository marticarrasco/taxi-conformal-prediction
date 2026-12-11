# Guía de estudio y defensa

[Artículo](../paper/main.pdf) · [Código](../src/taxi/) · [Tablas](../results/)

## Mapa de lectura

| Pregunta | Herramienta | Dónde comprobarla |
|---|---|---|
| ¿Qué se conoce a la salida? | Ley condicional de la duración | Secciones 1 y 2 |
| ¿Qué intervalo ocupa menos minutos? | Inversión de la distribución y derivación | Sección 3 y figura 3 |
| ¿Qué aprende un árbol cuantílico? | Pérdida asimétrica y subgradiente | Sección 4 |
| ¿Cuándo protege la calibración? | Intercambiabilidad y rangos | Secciones 5 y 6 |
| ¿Qué información se puede incorporar? | Cola de llegadas y filtración | Secciones 7 y 8 |
| ¿Qué se decidió antes de evaluar? | Particiones y selección en marzo | Secciones 9 y 10 |
| ¿Qué mejoró y cuánto costó? | Experimentos, anchura, cobertura e IS | Secciones 11 a 14 |
| ¿Qué pasa con los viajes pendientes? | Identidad de balance | Apéndices A y B |

## Cinco ejercicios resueltos

### 1. Dos intervalos de igual masa

Una duración exponencial tiene media 10 minutos. ¿Cuál es la diferencia entre cobertura central del 80 % y longitud mínima?

1. La tasa es 0,1 por minuto. Para acumular una probabilidad $u$ resolvemos $1-\exp(-t/10)=u$. Así $Q(u)=-10\log(1-u)$.
2. Si dejamos masa $u$ a la izquierda, la anchura es $10\log((1-u)/(0.2-u))$. Su derivada es positiva porque $0.2-u<1-u$.
3. El mínimo está en $u=0$. El intervalo va de cero a $10\log 5$, unos 16,09 minutos.
4. Si dejamos 0,1 a cada lado, los extremos son 1,05 y 23,03 minutos. La anchura calculada antes de redondear es 21,97 minutos. Descartar viajes cortos obliga a cubrir una cola de menor densidad.

**Comprobación.** En la [figura de la exponencial](../paper/figures/exp.pdf), el punto que representa la banda central queda por encima del que usa toda la cola de error a la derecha.

### 2. La mediana y la pérdida asimétrica

Para observaciones de 3, 5, 5 y 12 minutos, la distribución empírica salta de 0,25 a 0,75 en 5. Con nivel 0,5, las pendientes laterales del riesgo en 5 son −0,25 y 0,25. El cero cae dentro y 5 minimiza la pérdida. Con nivel 0,9 ambas pendientes son negativas. Conviene aumentar la predicción hasta 12, donde el salto de 0,75 a 1 encierra el nivel. Si se observa 12 tras predecir 5, la pérdida al 90 % es 0,9 por 7, es decir, 6,3 minutos.

### 3. Rango, corrección y vacío

Para nueve puntuaciones ordenadas $1,1,2,2,2,3,4,6,9$, el rango al 80 % es el techo de $10\cdot0.8$, es decir, 8. La corrección es 6. Si la mediana prevista es 13, el intervalo simétrico es $[7,19]$. El diez cuenta también el nuevo viaje.

En CQR un valor interior puede tener puntuación negativa. Con banda $[8,14]$ y observación 10, el máximo entre −2 y −4 es −2. Si el cuantil de calibración vale −2, se anuncia $[10,12]$. Si vale −4, se exigiría estar simultáneamente por encima de 12 y por debajo de 10. Dar la vuelta a esos extremos convertiría un fallo seguro en una banda distinta.

### 4. Invertir una mezcla

Considere puntuaciones globales 1, 2, 3, 4, 5, 8 y un grupo con 5, 8. Con κ igual a 2 el peso local es un medio. En 5, la distribución global alcanza 5/6 y la local 1/2. Su promedio es 2/3, insuficiente para el 80 %. El siguiente salto es en 8, que es el cuantil de la mezcla. El promedio de los dos cuantiles sería 6,5. El ejemplo distingue las dos operaciones y no necesita datos de taxis.

### 5. Actualizar con demora

A sale a las 08:00 y llega a las 08:16. B sale a las 08:04 y llega a las 08:10. A las 08:10 todavía no se admite B. A las 08:12 solo B puede actualizar el estado. Si su banda falló, al partir de 0,20 con paso 0,005 se pasa a $0.20+0.005(0.20-1)=0.196$. Un nivel de fallo menor tiende a ensanchar el intervalo siguiente. El error de A se calcula con la banda que se guardó a las 08:00.

## Lectura práctica de la evidencia

En [los contrastes pareados](../results/paired.csv), filtre el nivel 80 y el par M6-M4. La diferencia de anchura es aproximadamente −0,058 minutos, es decir, −3,48 segundos. La de cobertura es −0,00215, unos −0,22 puntos porcentuales. La diferencia de IS es −0,0012 minutos y su intervalo de remuestreo diario contiene cero. Apenas se distingue una ventaja de IS con este diseño. Para interpretar las unidades, la diferencia de cobertura se multiplica por cien y la de minutos por sesenta si se desea expresarla en segundos.

En [la tabla de grupos](../results/groups.csv), el campo `g` vale 0 para punta, 1 para resto laboral y 2 para fin de semana. El campo `slot` es la parte entera de la hora dividida por tres. Compare la cobertura de M6 en el grupo de punta con la de la franja 5. Esta última abarca de 15 a 18 horas todos los días, de modo que no es el mismo conjunto.

## Preguntas de defensa

**¿Por qué no basta la mediana?** Dos distribuciones pueden tener mediana 15 y dispersiones de 1 y 10 minutos. Conocer la mediana no determina la probabilidad de superar 20 minutos.

**¿Igual densidad en los extremos prueba optimalidad?** Solo es una condición necesaria en un óptimo interior regular. En una ley decreciente puede ganar una frontera. En una mezcla hay que comparar varios candidatos y decidir si se permiten huecos.

**¿Por qué se exige intercambiabilidad?** La prueba asigna probabilidad uniforme al rango del nuevo dato. La simetría de la ley conjunta lo permite. Si el viaje futuro tiende a ser más largo, su puntuación puede ocupar rangos altos con mayor frecuencia.

**¿Se usó el futuro para elegir parámetros?** Los modelos usaron etiquetas anteriores a marzo. La validación usó marzo, la calibración inicial abril y la evaluación mayo y junio. Solo los métodos adaptativos reciben etiquetas ya disponibles de la evaluación. La zona de destino registrada es una aproximación delicada que requiere declaración previa.

**¿Cómo puede una banda de mediana razonable tener anchura media infinita?** Basta una sola banda completa para que la suma de anchuras sea infinita. La mediana apenas cambia si ocurre en menos de la mitad de los casos.

**¿Por qué un IS menor con bandas más largas?** Un fallo de cinco minutos por encima cuesta 50 minutos de penalización al 80 %. Una ampliación bien situada puede reducir esa penalización más de lo que aumenta la anchura.

**¿Garantiza ACI una cobertura del 80 % para el siguiente viaje?** El balance controla una media realizada bajo las hipótesis del apéndice A. No determina una probabilidad individual ni la calidad de la anchura.

**¿Por qué se remuestrean días completos?** Los viajes cercanos pueden compartir condiciones. Mantener el día conserva parte de esa dependencia. Siete días permiten estudiar sensibilidad semanal. La escasez de bloques y la deriva impiden leer los percentiles como una garantía exacta.

**¿Qué refutaría la mejora de la mezcla?** Si un competidor obtiene igual o mejor cobertura con menor anchura e IS, la mezcla no lo domina. En este estudio la global gana cobertura y la mezcla ahorra segundos. La decisión depende del coste de un fallo.

## Reproducción breve

Con el entorno instalado según el [README](../README.md), ejecute el siguiente bloque en la raíz del repositorio.

```sh
python -m pytest -q tests/test_rank.py tests/test_clock.py tests/test_delay.py
python -m taxi.sim
```

El primer comando comprueba rangos, empates, eventos simultáneos, interrupción y balance. El segundo reconstruye [las simulaciones](../results/synthetic.csv). Filtre Salto y CQR y promedie la columna `late`. El resultado debe ser 0,481. Se usaron doce réplicas de 500 observaciones posteriores al salto. Contrástelo con el cálculo normal del apartado 7.
