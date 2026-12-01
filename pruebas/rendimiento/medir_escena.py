"""
Mediciones de RNF-01 (FPS de la escena 3D), RNF-02 (carga de la escena) y RNF-04 (carga de
pantallas) con Chrome real controlado por el protocolo DevTools (CDP).
Responsable: Nestor Velasco · Quality Manager (con Cristian Cruz para la escena).

- Carga: red limitada a 10 Mbps y 20 ms de latencia, caché desactivada, ventana 1366x768.
  Mide el tiempo hasta que el lienzo 3D está listo y los bytes transferidos.
- FPS: mantiene W presionada (el endoscopio avanza) y cuenta cuadros con
  requestAnimationFrame durante 6 s; tres repeticiones. Con --sin-limite-fps Chrome no
  sincroniza con el monitor (vsync), así se mide la capacidad real y no el tope de 60 Hz.

Uso (con el frontend en desarrollo: npm run dev, y la vista previa: npm run preview):
    pip install websockets
    python pruebas/rendimiento/medir_escena.py [--sin-limite-fps]
"""
import sys
import asyncio, json, subprocess, tempfile, time, urllib.request
import websockets

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PUERTO = 9444
MBPS = 10


async def sesion(ws):
    n = 0; pend = {}
    async def lector():
        async for m in ws:
            d = json.loads(m)
            if "id" in d and d["id"] in pend:
                pend.pop(d["id"]).set_result(d.get("result", d.get("error")))
    tarea = asyncio.ensure_future(lector())
    async def enviar(metodo, **p):
        nonlocal n
        n += 1; f = asyncio.get_event_loop().create_future(); pend[n] = f
        await ws.send(json.dumps({"id": n, "method": metodo, "params": p}))
        return await f
    async def js(expr):
        r = await enviar("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        return r.get("result", {}).get("value")
    return enviar, js, tarea


async def pagina_nueva():
    req = urllib.request.Request(f"http://127.0.0.1:{PUERTO}/json/new?about:blank", method="PUT")
    return json.loads(urllib.request.urlopen(req).read())["webSocketDebuggerUrl"]


async def medir_carga(url, listo_js, limitar=True, ancho=1366, alto=768):
    async with websockets.connect(await pagina_nueva(), max_size=2**26) as ws:
        enviar, js, tarea = await sesion(ws)
        await enviar("Network.enable"); await enviar("Page.enable")
        await enviar("Network.setCacheDisabled", cacheDisabled=True)
        if limitar:
            await enviar("Network.emulateNetworkConditions", offline=False, latency=20,
                         downloadThroughput=MBPS * 1_000_000 / 8, uploadThroughput=MBPS * 1_000_000 / 8)
        await enviar("Emulation.setDeviceMetricsOverride", width=ancho, height=alto, deviceScaleFactor=1, mobile=False)
        t0 = time.monotonic()
        await enviar("Page.navigate", url=url)
        for _ in range(600):
            if await js(listo_js):
                break
            await asyncio.sleep(0.05)
        t = time.monotonic() - t0
        bytes_ = await js("performance.getEntriesByType('resource').reduce((a,e)=>a+(e.transferSize||0),0)+(performance.getEntriesByType('navigation')[0]?.transferSize||0)")
        tarea.cancel()
        return round(t, 2), bytes_


async def medir_fps(url, segundos=6):
    async with websockets.connect(await pagina_nueva(), max_size=2**26) as ws:
        enviar, js, tarea = await sesion(ws)
        await enviar("Page.enable")
        await enviar("Emulation.setDeviceMetricsOverride", width=1366, height=768, deviceScaleFactor=1, mobile=False)
        await enviar("Page.navigate", url=url)
        for _ in range(300):
            if await js("!!document.querySelector('.lienzo-3d canvas') && !document.querySelector('.velo')"):
                break
            await asyncio.sleep(0.1)
        c = await js("(()=>{const r=document.querySelector('.lienzo-3d').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
        for tipo in ("mousePressed", "mouseReleased"):
            await enviar("Input.dispatchMouseEvent", type=tipo, x=c[0], y=c[1], button="left", clickCount=1)
        await enviar("Input.dispatchKeyEvent", type="keyDown", key="w", code="KeyW", windowsVirtualKeyCode=87)
        res = await js(f"""new Promise(ok=>{{let n=0,t0=performance.now(),min=1e9,ant=t0;
            function f(t){{n++;min=Math.min(min,1000/Math.max(t-ant,1));ant=t;
              if(t-t0<{segundos * 1000})requestAnimationFrame(f);else ok({{fps:n/((t-t0)/1000),peor:min}})}}
            requestAnimationFrame(f)}})""")
        await enviar("Input.dispatchKeyEvent", type="keyUp", key="w", code="KeyW", windowsVirtualKeyCode=87)
        canvas = await js("(()=>{const c=document.querySelector('.lienzo-3d canvas');return [c.width,c.height]})()")
        tarea.cancel()
        return round(res["fps"], 1), round(res["peor"], 1), canvas


async def main():
    perfil = tempfile.mkdtemp()
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PUERTO}", f"--user-data-dir={perfil}",
                               "--window-size=1366,768", *(["--disable-frame-rate-limit", "--disable-gpu-vsync"] if "--sin-limite-fps" in sys.argv else []), "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PUERTO}/json/version"); break
            except Exception:
                time.sleep(0.2)
        r = {}
        listo_3d = "!!document.querySelector('.lienzo-3d canvas') && !document.querySelector('.velo')"
        listo_w01 = "!!document.querySelector('form') && document.readyState==='complete'"
        r["escena_3d_10mbps_dev"] = await medir_carga("http://localhost:5173/demo-3d?zona=linea_z", listo_3d)
        r["escena_3d_sin_limite_dev"] = await medir_carga("http://localhost:5173/demo-3d?zona=linea_z", listo_3d, limitar=False)
        r["w01_ingreso_10mbps_produccion"] = await medir_carga("http://localhost:4173/ingresar", listo_w01)
        fps = [await medir_fps("http://localhost:5173/demo-3d?zona=linea_z") for _ in range(3)]
        r["fps_1366x768"] = fps
        print(json.dumps(r, indent=1))
    finally:
        chrome.terminate()


asyncio.run(main())
