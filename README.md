# Simulación del pago de parqueadero en Supercentro

Actividad didáctica 2 del módulo 4, IU Digital de Antioquia. Autora: Yuliet Hernández.

## Propósito y resultado

Evaluar tres cajeros con filas independientes, FCFS, sin cambios de fila ni abandono. Bajo la interpretación principal, tres cajeros cumplen el criterio propuesto: límite superior del IC 95 % de la espera media ≤ 2 minutos y utilización ≤ 85 %. La espera observada del escenario principal por tipos es 1,621 minutos, IC 95 % [1,555; 1,686]. El criterio ampliado añade tiempo total ≤ 5 min, cola media por cajero ≤ 3 y probabilidad de espera mayor a 5 min ≤ 10 %, evaluados con los límites superiores de IC. En la versión por tipos, cuatro es la menor capacidad que lo cumple. Los umbrales son metas adoptadas por el estudio, basadas en las sugerencias del laboratorio.

**La conclusión depende de la interpretación de llegadas y del criterio de servicio adoptado.** No se presenta como una decisión validada con datos reales de Supercentro.

## Instalación en Windows con Visual Studio Code

1. Instalar Python 3.11 o posterior y marcar la opción de agregar Python al PATH. Abrir esta carpeta completa en VS Code.
2. Seleccionar Terminal > Nueva terminal.
3. Crear el entorno e instalar dependencias, sin necesidad de activar scripts de PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe simulacion.py
```

Si `py` no está disponible, probar `python -m venv .venv`. La instalación de dependencias requiere internet; la simulación no.

En Linux o macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python simulacion.py
```

## Archivos

- `simulacion.py`: modelo, pilotos, eliminación del transitorio, intervalos, escenarios y comprobaciones.
- `requirements.txt`: dependencias necesarias para ejecutar.
- `versiones_verificadas.txt`: versiones exactas del entorno con el que se generaron las evidencias.
- `Hernandez_Yuliet_problemaParqueadero.doc` y `.docx`: informe con introducción, metodología, resultados y conclusiones.
- `Guion_video.md`: guion con indicaciones de pantalla, duración orientativa de cinco a seis minutos; ajustar si el docente fija otro límite.
- `Guia_entrega.md`: pasos para subir los archivos a GitHub y entregar la actividad.
- `resultados/Resultados_Supercentro.xlsx`: tablas de cajeros, usuarios, escenarios, sensibilidad, verificación y réplicas.
- `resultados/*.csv`: las mismas tablas como datos abiertos y trazas de una réplica.
- `resultados/01_estado_estable.png` a `08_capacidad_y_colas.png`: ocho evidencias gráficas, incluidas proporciones, tiempos por tipo y capacidad ampliada.
- `resultados/configuracion_y_control.json`: parámetros y resultados de control.

## Supuestos y versiones del modelo

La mezcla es 25 % rápidos, 20 % normales, 27,5 % lentos y 27,5 % muy lentos. El reparto completo está confirmado por el archivo complementario Laboratorio Final de Parqueaderos. Las medias de servicio son 1, 3, 4 y 6 min. La media global entre llegadas se aproxima por el promedio ponderado de 3, 3, 5 y 7: 4,65 min, con llegadas globales Poisson. Esto es una interpretación explícita y no una consecuencia única de la tabla.

Cada usuario elige cajero al azar, uniformemente. El adelgazamiento Poisson mantiene llegadas independientes por cajero; no se utiliza la fila más corta. Todos los cajeros tienen la misma capacidad.

- `modo='mm1'`: servicios exponenciales de media global 3,6 min. Cada cajero es M/M/1. No conserva las cuatro medias de servicio por tipo.
- `modo='tipos'`: servicio exponencial condicionado al tipo. La mezcla agregada corresponde a M/G/1. Se usa para los resultados por tipo y el análisis principal del transitorio.

La diferencia evita llamar M/M/1 a una mezcla que no es exponencial única. La actividad contiene esa tensión; se entregan ambas versiones.

## Estado estable y precisión

60 pilotos de 12 000 min; bloques de 200 min; media móvil de cinco bloques; banda de referencia basada en el final de los pilotos. El corte seleccionado es 1 400 min. Las réplicas finales duran 20 000 min: 18 600 min de medición. No son jornadas reales.

La desviación entre pilotos determina el número de réplicas con precisión absoluta de 0,10 min al 95 % y mínimo de 20. El resultado es 20 réplicas; el semiancho final observado es 0,065 min. La precisión se refiere al escenario principal, no a todas las alternativas. No se reinician filas al descartar el calentamiento. Se seleccionan clientes por llegada y se completa su servicio, incluso después del horizonte.

Los intervalos se calculan sobre medias de réplicas con t de Student. Los conteos por tipo son el promedio de usuarios que llegan durante la ventana de medición a los tres cajeros. La ocupación integra los intervalos de servicio dentro de la ventana, incluyendo trabajos iniciados antes del corte.

## Escenarios y limitaciones

Se aplican 1 a 5 cajeros con la misma demanda en ambas versiones. También se calcula sensibilidad analítica a repartos alternativos 10/45 y 45/10 del porcentaje lento/muy lento; el reparto base confirmado es 27,5/27,5. La sensibilidad es hipotética y no sustituye los porcentajes del laboratorio.

La interpretación de cuatro flujos Poisson simultáneos se presenta por separado: suma 60,571 usuarios/h y cambia los porcentajes a 33,02/33,02/19,81/14,15. No satisface los porcentajes originales. No se simuló ese escenario casi saturado: sus resultados son analíticos, sin IC ni afirmación de calentamiento validado.

La calibración con observaciones y la validación operativa están pendientes. El programa comprueba no negatividad, FCFS, ausencia de solapamiento y conservación de conteos durante las corridas. Contrasta con teoría M/M/1 y M/G/1. Ocho de diez valores teóricos están en sus IC; ambas versiones con un cajero necesitan mayor precisión para un estudio específico. No se presentan todos los contrastes como aprobados.

## Estadísticas adicionales y criterio ampliado

`Dispersion_servicio.csv` contiene media, desviación estándar, mínimo y máximo de los servicios individuales agrupados por cajero. Los mínimos y máximos de las medias entre réplicas se exportan por separado en `Cajeros.csv`. No confundir la variación de clientes con la de medias de réplicas.

`Tiempos_tipo.csv` contiene servicio, espera y total con IC por tipo. `Colas_cajeros.csv` contiene utilización observada, cola media temporal y proporción de esperas mayores a cinco minutos. Las longitudes de cola se calculan mediante integrales exactas de intervalos de espera, recortadas a la ventana, e incluyen clientes que esperaban antes del corte.

`Escenarios.csv` conserva `cumple` para el criterio inicial y `cumple_ampliado` para el ampliado. Tres cajeros por tipos producen tiempo total 5,138 min y 10,75 % de espera mayor a cinco minutos; cuatro producen 4,684 min y 7,64 %, respectivamente. Cuatro es el mínimo que cumple la regla ampliada. La aproximación M/M/1 acepta tres; conservar la heterogeneidad de servicio cambia esta decisión.

La utilización menor de 60 % no se trata como un incumplimiento: el rango 60–85 % del laboratorio es orientativo. Se fija solo un máximo. Los IC son marginales, sin garantía de cobertura conjunta del 95 %.

El contraste t de una muestra usa las medias de réplicas; los valores p son exploratorios sin corrección por multiplicidad. `Control_rapidos.csv` reproduce el ejemplo de un cajero aislado con lambda=1/3 y servicio medio de un minuto: tres de cuatro valores teóricos quedan en su IC; la utilización queda ligeramente fuera. No se declara validación total ni se fuerzan coincidencias.

## Reproducibilidad

Semillas: pilotos 11000+i, finales 22000+i y escenarios 33000+i. El control aislado usa 44000+i. Se usan semillas compartidas entre escenarios para comparación, pero réplicas independientes dentro de cada escenario. Los porcentajes provienen del laboratorio, pero este sigue sin definir una regla única de agregación de llegadas. Los valores del informe ya están generados; ejecutar el programa sobrescribe las evidencias, no el informe Word. Si se cambian parámetros, deben actualizarse también el informe y el guion. Variaciones de versiones de librerías pueden afectar redondeos.

## Fuentes

- Enunciado y rúbrica suministrados por IU Digital de Antioquia para esta actividad.
- Laboratorio Final de Parqueaderos, Semana 7 Estimación de Parámetros, Distribuciones discretas y Statistical Estimation Blueprint, materiales suministrados en esta conversación.
- NPTEL, M/G/1 Queue: https://archive.nptel.ac.in/content/storage2/courses/117103017/module5/lec1/2.html
- IIT Delhi, M/G/1 Queue: https://web.iitd.ac.in/~dharmar/virtuallab/Theory/MG1inf.pdf

La carpeta está preparada para GitHub. No se ha publicado un repositorio ni grabado el video.
