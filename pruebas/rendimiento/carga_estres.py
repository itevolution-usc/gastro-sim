"""
Prueba de carga y de estrés de la API (RNF-05, plan de pruebas v2.0, Anexo B).
Responsable: Nestor Velasco · Quality Manager.

Qué hace: N usuarios concurrentes (asyncio + httpx) piden en bucle rutas reales que
consultan la base de datos (/salud, /catalogos/clases, /catalogos/hitos), con 0,5 s de
"tiempo de pensar" entre peticiones. Mide percentiles de latencia (p50, p95, p99),
peticiones por segundo y tasa de error (respuestas 5xx o fallos de conexión).

Escenarios: carga = 30 usuarios durante 120 s; estrés = 50, 100, 150, 200, 300 y 400
usuarios durante 30 s cada uno.

Uso (con la API en Docker: docker compose up):
    pip install httpx
    python pruebas/rendimiento/carga_estres.py > pruebas/rendimiento/resultados_carga_estres.txt
"""
import asyncio, json, statistics as st, time
import httpx
URL = "http://localhost:8000"
RUTAS = ["/salud", "/catalogos/clases", "/catalogos/hitos"]

async def usuario(cli, fin, lat, err):
    i = 0
    while time.monotonic() < fin:
        r = RUTAS[i % len(RUTAS)]; i += 1
        t = time.monotonic()
        try:
            resp = await cli.get(URL + r, timeout=15)
            if resp.status_code >= 500: err.append(resp.status_code)
            else: lat.append((time.monotonic() - t) * 1000)
        except Exception as e:
            err.append(type(e).__name__)
        await asyncio.sleep(0.5)  # tiempo de "pensar" de un usuario real

async def escenario(n, segundos):
    lat, err = [], []
    lim = httpx.Limits(max_connections=n + 10, max_keepalive_connections=n + 10)
    async with httpx.AsyncClient(limits=lim) as cli:
        fin = time.monotonic() + segundos
        await asyncio.gather(*(usuario(cli, fin, lat, err) for _ in range(n)))
    lat.sort(); tot = len(lat) + len(err)
    p = lambda q: round(lat[min(len(lat) - 1, int(q * len(lat)))], 1) if lat else None
    return {"usuarios": n, "segundos": segundos, "peticiones": tot, "rps": round(tot / segundos, 1),
            "p50_ms": p(0.5), "p95_ms": p(0.95), "p99_ms": p(0.99), "max_ms": round(max(lat), 1) if lat else None,
            "errores": len(err), "tasa_error_%": round(100 * len(err) / tot, 2) if tot else 0, "tipos_error": sorted(set(map(str, err)))[:5]}

async def main():
    res = {"carga": await escenario(30, 120)}
    estres = []
    for n in (50, 100, 150, 200, 300, 400):
        r = await escenario(n, 30); estres.append(r); print(json.dumps(r), flush=True)
    res["estres"] = estres
    print("RESULTADO", json.dumps(res, ensure_ascii=False))

asyncio.run(main())
