# Pruebas de rendimiento, carga y estrés

Responsable: Nestor Velasco (Quality Manager). Resultados completos en el
*Plan de Pruebas v2.0*, Anexo B, y en el *Informe de Ejecución de Pruebas*.

| Archivo | Qué mide |
|---|---|
| `carga_estres.py` | Carga (30 usuarios, 120 s) y estrés (50 a 400 usuarios, 30 s) contra la API en Docker |
| `resultados_carga_estres.txt` | Salida de la ejecución del 28/11/2026 (JSON por escenario) |
| `medir_escena.py` | FPS de la escena 3D y tiempo de carga con red limitada a 10 Mbps, en Chrome real |

## Resultados de carga y estrés (API local en Docker, 1 proceso de uvicorn)

| Usuarios | Duración | Peticiones/s | p50 | p95 | Errores |
|---|---|---|---|---|---|
| 30 (carga) | 120 s | 43,7 | 150 ms | 227 ms | 0 % |
| 50 | 30 s | 47,5 | 565 ms | 643 ms | 0 % |
| 100 | 30 s | 48,8 | 1.631 ms | 1.972 ms | 0 % |
| 150 | 30 s | 50,9 | 2.694 ms | 2.787 ms | 0 % |
| 200 | 30 s | 52,4 | 3.770 ms | 3.924 ms | 0 % |
| 300 | 30 s | 59,5 | 5.047 ms | 9.205 ms | 9,85 % |
| 400 | 30 s | 70,9 | 5.236 ms | 10.351 ms | 20,77 % |

**Lectura.** El rendimiento se estabiliza entre 48 y 52 peticiones por segundo: es el tope
de un solo proceso de uvicorn. Hasta 200 usuarios no hay errores, pero la espera crece.
Desde 300 usuarios aparecen errores 500, 503 y conexiones cortadas (punto de quiebre).
Al bajar la carga la API se recupera sola. Para crecer: más procesos de uvicorn y un pool
de conexiones más grande.

**Alcance.** Las rutas medidas son de lectura y consultan la base de datos, pero no
requieren sesión ni llaman a Gemini. El tiempo de la IA se midió aparte: tutor 1,77 s como
máximo y caso nuevo 6,6 s como máximo.
