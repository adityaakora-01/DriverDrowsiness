"""Local web application. Camera frames live in memory for one inference call."""
import asyncio
import json
import struct
import time
from contextlib import asynccontextmanager
from dataclasses import asdict
from urllib.parse import urlsplit

import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from vision.features import MODELS, ROOT, EyeModel, MouthModel
from vision.pipeline import FrameAnalyzer
from vision.temporal import Monitor, Settings


@asynccontextmanager
async def lifespan(app):
    cv2.setNumThreads(1)
    app.state.eyes=EyeModel()
    app.state.mouth=MouthModel()
    if not (MODELS/"face_landmarker.task").is_file():
        raise RuntimeError("The bundled face_landmarker.task model is missing.")
    yield


app=FastAPI(title="Vigil · Driver Drowsiness Detection",lifespan=lifespan,docs_url=None,redoc_url=None)


@app.get("/api/health")
def health():
    return {"status":"ready","version":"1.0","input":"camera or local video","defaults":asdict(Settings())}


def process(pipeline, monitor, packet):
    start=time.perf_counter()
    if len(packet)<12 or len(packet)>600_000:raise ValueError("Invalid frame size.")
    t_ms=struct.unpack_from("<I",packet)[0]
    # Validate the JPEG dimensions before decompressing browser-provided binary data.
    import io
    from PIL import Image
    try:
        with Image.open(io.BytesIO(packet[4:])) as im:
            if im.format!="JPEG" or max(im.size)>1280 or min(im.size)<32:
                raise ValueError("Expected a camera-sized JPEG.")
    except OSError as exc:
        raise ValueError("Invalid JPEG frame.") from exc
    if monitor.last is not None and t_ms/1000<=monitor.last:
        raise ValueError("Frame timestamps must increase.")
    frame=cv2.imdecode(np.frombuffer(packet, dtype="uint8", offset=4),cv2.IMREAD_COLOR)
    if frame is None:raise ValueError("Invalid JPEG frame.")
    obs=pipeline.analyze(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB),t_ms)
    stats=monitor.step(t_ms/1000,obs)
    return {"type":"frame","ts":t_ms,"observation":obs,"stats":stats,"inference_ms":round((time.perf_counter()-start)*1000,2)}


@app.get("/api/test-clip")
def test_clip():
    return FileResponse(ROOT/"reports/heldout-replay.mp4",media_type="video/mp4")


@app.websocket("/api/live")
async def live(ws:WebSocket):
    origin=ws.headers.get("origin")
    hosts={ws.headers.get("host",""), ws.headers.get("x-forwarded-host","").split(",")[0].strip()}
    if origin and urlsplit(origin).netloc not in hosts:
        await ws.close(code=1008);return
    await ws.accept()
    pipeline=None
    try:
        pipeline=await asyncio.to_thread(FrameAnalyzer,app.state.eyes,app.state.mouth)
        monitor=Monitor()
        await ws.send_json({"type":"ready","settings":asdict(monitor.settings)})
        while True:
            msg=await asyncio.wait_for(ws.receive(),timeout=120)
            if msg["type"]=="websocket.disconnect":break
            try:
                if msg.get("text") is not None:
                    config=json.loads(msg["text"])
                    if not isinstance(config,dict) or config.get("type")!="settings":raise ValueError("Unknown command.")
                    monitor.settings=Settings.parse(config.get("values"))
                    await ws.send_json({"type":"settings","values":asdict(monitor.settings)})
                elif msg.get("bytes") is not None:
                    result=await asyncio.to_thread(process,pipeline,monitor,msg["bytes"])
                    await ws.send_json(result)
            except (ValueError, TypeError, struct.error) as exc:
                await ws.send_json({"type":"error","message":str(exc)})
    except asyncio.TimeoutError:
        await ws.close(code=1000,reason="Session idle")
    except WebSocketDisconnect:
        pass
    finally:
        if pipeline is not None:await asyncio.to_thread(pipeline.close)


app.mount("/",StaticFiles(directory=ROOT/"web",html=True),name="web")
