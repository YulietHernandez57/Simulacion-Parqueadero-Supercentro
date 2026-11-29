# Guion de sustentación

Duración orientativa: 5 a 6 minutos. La rúbrica suministrada no fija una duración máxima. Antes de grabar, abrir VS Code con la carpeta del proyecto, el informe Word y las gráficas. Puede usarse OBS Studio o Icecream Screen Recorder.

## 0:00 a 0:40 — Mostrar la introducción del informe

Hola, soy Yuliet Hernández. En esta actividad analizo el sistema de pago del parqueadero del centro comercial Supercentro. El problema consiste en determinar si tres cajeros por salida son suficientes cuando los usuarios tienen distintas velocidades para realizar el pago.

Cada cajero tiene una fila independiente. Los usuarios no cambian de fila ni abandonan el sistema. El análisis compara el servicio, la espera y el tiempo total, y propone un criterio para decidir la capacidad.

## 0:40 a 1:30 — Mostrar la tabla de datos y metodología

El enunciado indica que el 25 por ciento de los usuarios son rápidos y el 20 por ciento normales. El material complementario confirma 27,5 por ciento lentos y 27,5 por ciento muy lentos. También comparé otras mezclas como sensibilidad hipotética.

La interpretación principal aproxima la media global entre llegadas con el promedio ponderado de la tabla: 4,65 minutos. La media de servicio es 3,6 minutos. La selección aleatoria del cajero permite mantener filas con flujos independientes.

Hay una diferencia técnica importante: un servicio exponencial único produce la versión M/M/1 solicitada. Al usar distintas medias según el tipo, se obtiene una mezcla que corresponde a M/G/1. Por eso comparé las dos versiones en lugar de confundirlas.

## 1:30 a 2:10 — Pasar a Visual Studio Code y ejecutar

[En la terminal, escribir `.\.venv\Scripts\python.exe simulacion.py`, si ya se instaló el entorno como indica el README. Ejecutar y esperar el resumen. Se puede pausar la grabación mientras termina.]

El programa genera llegadas, elige tipo y cajero, calcula el inicio del servicio según la disponibilidad y registra la salida. Durante la ejecución comprueba que las esperas sean no negativas, que se respete el orden de llegada y que no haya dos servicios simultáneos en un mismo cajero.

Los resultados se guardan como tablas CSV, un archivo Excel, gráficas y un archivo de configuración. Las semillas están documentadas para reproducir la simulación.

## 2:10 a 2:55 — Abrir 01_estado_estable.png y 02_antes_despues.png

Para identificar el calentamiento ejecuté 60 pilotos. Promedié la espera por bloques de 200 minutos y suavicé la curva con una media móvil de cinco bloques. El criterio seleccionó un corte de 1 400 minutos.

Después definí 20 réplicas usando la variabilidad entre pilotos y una precisión de una décima de minuto. Cada réplica dura 20 000 minutos; se analizan las llegadas posteriores al corte sin reiniciar las filas.

La espera media cambia de 1,618 minutos antes del corte a 1,621 después. La diferencia es pequeña por la longitud de las corridas. Eliminar el transitorio no implica que el promedio deba disminuir.

## 2:55 a 3:40 — Mostrar tablas del informe o Excel

La tabla también informa desviación estándar, mínimo y máximo por cajero. El cajero 3 tiene el menor servicio medio observado, con 3,572 minutos, y el cajero 1 el mayor, con 3,625. Los intervalos se superponen y todos los cajeros tienen igual capacidad, por lo que no concluyo que uno sea estructuralmente más rápido.

En la ventana analizada llegan, en promedio por réplica y sumando los tres cajeros, 1 008 usuarios rápidos, aproximadamente 797 normales, 1 106 lentos y 1 110 muy lentos. Son conteos durante el periodo simulado, no personas presentes al mismo tiempo.

## 3:40 a 4:50 — Abrir 03_escenarios.png y 08_capacidad_y_colas.png

Mi criterio propone que el límite superior del intervalo de confianza de la espera media no supere dos minutos y que la utilización no supere el 85 por ciento.

Apliqué escenarios de uno a cinco cajeros manteniendo la demanda. Tres cumple el criterio inicial. Al incorporar las metas del laboratorio de tiempo total máximo de cinco minutos y menos del diez por ciento de esperas superiores a cinco minutos, cuatro es la menor capacidad que cumple en la versión por tipos. Con tres, el tiempo total es 5,138 minutos y las esperas prolongadas representan 10,75 por ciento. Con cuatro, son 4,684 minutos y 7,64 por ciento. Faltan costos y registros reales para decidir la inversión.

También propongo instrucciones visibles para facilitar el pago. No atribuyo a esa recomendación una mejora numérica porque no fue modelada.

## 4:50 a 5:40 — Mostrar 04_verificacion.png y 05_proceso.png

La verificación revisa el funcionamiento del algoritmo. La comparación con fórmulas de colas apoya la implementación, aunque las dos versiones con un cajero requieren más precisión para un estudio específico.

La calibración empírica y la validación con el centro comercial quedan pendientes porque no tenemos registros reales. Deben medirse las llegadas y los tiempos por horario.

La conclusión depende especialmente de cómo se interprete la tabla de llegadas. Si fueran cuatro flujos simultáneos, cambiarían tanto la demanda como los porcentajes y tres cajeros serían insuficientes con el criterio adoptado. Esta alternativa se reporta como sensibilidad analítica, no como un resultado observado.

## 5:40 a 6:00 — Mostrar README y cerrar

En conclusión, tres cajeros cumplen la regla inicial, pero la recomendación bajo las metas ampliadas del laboratorio es evaluar un cuarto cajero. El proyecto incluye el código, las instrucciones de ejecución y las evidencias necesarias para revisar y reproducir los resultados. Antes de una inversión real, es necesario confirmar la demanda y los porcentajes con observaciones del centro comercial. Muchas gracias.
