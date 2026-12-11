# Intervalos de predicción óptimos y adaptativos bajo cambios de distribución

Una exploración matemática de la duración de los trayectos de taxi en Nueva York.

## Objetivo
Estudiar el compromiso entre cobertura y longitud de intervalos predictivos, con especial atención a los cambios temporales de distribución y la heterogeneidad de los trayectos. El estudio considera cuantiles, predicción conforme, regresión cuantílica conformalizada y calibración adaptativa.

## Datos
Fuente: [NYC Taxi & Limousine Commission, Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Se seleccionan 50.000 filas por mes de enero a junio de 2024 antes de limpiar. Los datos brutos no se distribuyen en este repositorio.

## Estado
El [manuscrito en desarrollo](paper/main.pdf) desarrolla los intervalos de longitud mínima y la pérdida cuantílica. La [configuración inicial](configs/initial.yaml) define las particiones propuestas. El análisis descriptivo cubre enero a marzo. [Manifiesto de enero](results/data1.json) y [resúmenes por hora](results/hours.csv).

En las [simulaciones](results/synthetic.csv), duplicar la desviación típica reduce la cobertura de CQR al 48,1 % tras el salto. La adaptación puede producir anchuras infinitas.

La [validación de marzo](results/validation.csv) determina la [configuración congelada](configs/frozen.json). La mezcla usa un día de llegadas y un peso de referencia de 1000 observaciones.

## Evaluación cronológica

Sobre los mismos 98.971 viajes de mayo y junio, con objetivo del 80 %, CQR estático cubre el 76,87 % con anchura media de 13,58 minutos. La mezcla reciente alcanza el 79,70 % con 14,45 minutos. La ventana global alcanza el 79,92 % con 14,51 minutos. Véanse los [resultados](results/summary.csv), [contrastes pareados](results/paired.csv) y [gráficos del artículo](paper/main.pdf).

## Reproducción

Con Python 3.12 en un entorno virtual activo, desde el directorio del repositorio, ejecute

```sh
python -m pip install -e .
python -m taxi smoke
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
python -m pytest -q
latexmk -cd -pdf paper/main.tex
```

El último comando requiere TeX Live con soporte de castellano. Las versiones de las dependencias se fijan en [requirements.txt](requirements.txt).
