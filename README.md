# Intervalos de predicción óptimos y adaptativos bajo cambios de distribución

Una exploración matemática de la duración de los trayectos de taxi en Nueva York.

## Objetivo
Estudiar el compromiso entre cobertura y longitud de intervalos predictivos, con especial atención a los cambios temporales de distribución y la heterogeneidad de los trayectos. El estudio considera cuantiles, predicción conforme, regresión cuantílica conformalizada y calibración adaptativa.

## Datos
Fuente: [NYC Taxi & Limousine Commission, Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Se pretende utilizar registros históricos de Yellow Taxi y particiones cronológicas. Los datos brutos no se distribuyen en este repositorio.

## Estado
El [manuscrito en desarrollo](paper/main.pdf) desarrolla los intervalos de longitud mínima y la pérdida cuantílica. La [configuración inicial](configs/initial.yaml) define las particiones propuestas. Aún no se han evaluado datos reales.

## Reproducción

Con Python 3.12 en un entorno virtual activo, desde el directorio del repositorio, ejecute

```sh
python -m pip install -e .
python -m taxi smoke
python -m taxi.theory
python -m pytest -q
latexmk -cd -pdf paper/main.tex
```

El último comando requiere TeX Live con soporte de castellano. Las versiones de las dependencias se fijan en [requirements.txt](requirements.txt).
