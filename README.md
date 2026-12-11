# ¿Cuánto durará el viaje?

**Intervalos de predicción bajo cambios de distribución en los taxis amarillos de Nueva York**

[Artículo en PDF](paper/main.pdf) · [Fuentes LaTeX](paper/main.tex) · [Guía de estudio y defensa](docs/guia_de_estudio.md) · [Resultados agregados](results/summary.csv)

Al comenzar el viaje suponemos conocidas dos zonas, la hora y el día de la semana. ¿Cuánto margen hace falta para que ocho de cada diez viajes terminen dentro del intervalo anunciado? Estudiamos esta pregunta con regresión cuantílica, calibración por rangos y actualización al concluir cada viaje. La zona de destino registrada aproxima una declaración previa del pasajero. Si cambió el destino durante el recorrido, esa hipótesis falla.

## Qué ocurrió en mayo y junio de 2024

Comparamos las mismas 98.971 salidas para cada método. La calibración inicial usa 49.470 viajes de abril terminados antes del 1 de mayo. El objetivo principal es el 80 %.

| Método | Cobertura | Anchura media | IS medio |
|---|---:|---:|---:|
| Simétrico fijo | 76,85 % | 12,57 min | 36,69 min |
| CQR fijo | 76,87 % | 13,58 min | 31,15 min |
| CQR reciente global | 79,92 % | 14,51 min | 31,05 min |
| CQR reciente por grupo | 79,47 % | Infinita | Infinito |
| Mezcla de distribuciones recientes | 79,70 % | 14,45 min | 31,05 min |
| ACI con etiquetas retrasadas | 79,99 % | 14,71 min | 30,99 min |

La puntuación de intervalo (IS) suma la anchura y una penalización por la distancia de los fallos. Es preferible un valor pequeño. La mezcla ahorró unos 3,5 segundos de anchura frente a la ventana global y perdió 0,22 puntos de cobertura. Ninguna mejora fue uniforme. Al 90 %, ACI produjo bandas infinitas en el 0,789 % de los viajes. Las garantías por rangos requieren intercambiabilidad. Los resultados temporales son empíricos.

- [Cobertura por fecha](results/daily.csv), [grupos](results/groups.csv) y [contrastes pareados](results/paired.csv) con mil remuestreos por días y bloques de siete días.
- [Comparación al 80 %](paper/figures/metodos.pdf), [evolución semanal](paper/figures/tiempo.pdf), [grupos y anchura](paper/figures/grupos.pdf) y [sensibilidades](paper/figures/variantes.pdf).
- [Simulación independiente](results/synthetic.csv) con doce réplicas por ley. Al duplicar la desviación típica, la cobertura de CQR en la mitad posterior al salto fue del 48,1 %.

## Reproducción

Se usaron Python 3.12.10 de 64 bits en Windows, CPU, dos hilos de entrenamiento y las [versiones fijadas](requirements.txt). Desde la raíz del repositorio y con un entorno virtual activo, la comprobación rápida no necesita datos de taxis.

```sh
python -m pip install -e .
python -m taxi smoke
python -m pytest -q
python -m taxi.sim
```

Para compilar el manuscrito con las figuras y tablas publicadas basta TeX Live con castellano, TikZ, babelbib, BibTeX y latexmk.

```sh
latexmk -cd -pdf paper/main.tex
```

La reproducción completa descarga aproximadamente 340 MB desde la [TLC de Nueva York](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Ejecute los módulos en orden, en una copia de trabajo independiente si desea preservar los informes de referencia. Se regeneran las figuras, las tablas y los tiempos de ejecución.

```sh
python -m taxi.theory
python -m taxi.diagrams
python -m taxi.sim
python -m taxi.data 1
python -m taxi.data 2
python -m taxi.data 3
python -m taxi.eda
python -m taxi.fit
python -m taxi.evaluate
python -m taxi.report
python -m taxi.charts
python -m taxi.delay
python -m taxi.insight
latexmk -cd -pdf paper/main.tex
```

## Procedencia y controles

Se toman 50.000 índices por mes antes de leer las duraciones. La [ficha de enero](results/data1.json) ilustra el esquema de los seis manifiestos mensuales. El ajuste usa enero y febrero. La [validación de marzo](results/validation.csv) fija una ventana de un día, κ de 1.000, un paso de 0,005 y un soporte histórico de 20. El [protocolo congelado](configs/frozen.json) contiene las huellas de las entradas, los módulos de evaluación y los cinco modelos. Los candidatos iniciales se redujeron por presupuesto de cómputo. La lista efectiva está en ese protocolo.

El módulo de ajuste coteja la selección con la configuración publicada. La evaluación comprueba las huellas antes de procesar abril, mayo y junio. Cambios del proveedor, de plataforma o de serialización pueden impedir la coincidencia exacta. Los ficheros originales, modelos, instantáneas y predicciones individuales se reconstruyen localmente y quedan fuera del repositorio. Solo deben usarse instantáneas generadas localmente por la propia ejecución.

Si hay una interrupción, repita el comando correspondiente en el mismo directorio. La evaluación conserva una instantánea diaria de las predicciones y la cola. Verifica los Parquet terminados antes de reutilizarlos. Los análisis se pueden repetir a partir de esos Parquet sin regenerar las bandas.

Consulte [el manifiesto de evaluación](results/test.json), [el balance de retrasos](results/delay.json) y [la procedencia de las figuras](results/figure_manifest.json). Los CSV usan fracciones para las tasas, minutos para las longitudes y `inf` para infinito. En los contrastes no finitos se omiten los límites de remuestreo. En grupos de menos de cinco casos solo se publica el tamaño. Los tiempos se refieren al equipo de referencia.
