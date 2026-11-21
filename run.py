"""Run from VS Code or a terminal with python run.py."""
import argparse
import os

# Camera inference uses small matrices. Avoid oversubscribing the CPU from BLAS.
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL","2")
import uvicorn

if __name__=="__main__":
    ap=argparse.ArgumentParser(description="Local driver monitoring dashboard")
    ap.add_argument("--host",default="127.0.0.1")
    ap.add_argument("--port",type=int,default=int(os.environ.get("PORT","8000")))
    ap.add_argument("--open",action="store_true", help="Open the local dashboard when the service is ready")
    args=ap.parse_args()
    if args.open:
        import threading
        import time
        import webbrowser
        from urllib.request import urlopen
        def open_when_ready():
            origin=f"http://127.0.0.1:{args.port}"
            for _ in range(100):
                try:
                    with urlopen(origin+"/api/health",timeout=.5) as response:
                        if response.status==200:
                            webbrowser.open(origin)
                            return
                except OSError:time.sleep(.2)
        threading.Thread(target=open_when_ready,daemon=True).start()
    uvicorn.run("server:app",host=args.host,port=args.port,ws_max_size=700_000,log_level="info")
