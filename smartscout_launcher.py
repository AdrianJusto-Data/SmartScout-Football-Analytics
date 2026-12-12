"""Local Windows bootstrap and loopback-only SmartScout launch."""
import argparse
import importlib.metadata
import os
from pathlib import Path
import platform
import struct
import subprocess
import sys
import sysconfig
import threading
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent
LOCK = ROOT / "requirements-windows-py313.lock"


def supported_python():
    return (sys.platform == "win32" and sys.implementation.name == "cpython"
            and sys.version_info[:2] == (3, 13)
            and struct.calcsize("P") == 8
            and platform.machine().upper() in {"AMD64", "X86_64"}
            and not sysconfig.get_config_var("Py_GIL_DISABLED"))


def dependencies_ready():
    if not supported_python():
        return False
    try:
        for line in LOCK.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            requirement = line.split()[0]
            name, version = requirement.split("==", 1)
            if importlib.metadata.version(name) != version:
                return False
        if subprocess.run([sys.executable, "-m", "pip", "check"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            return False
        import dash, numpy, pandas, sklearn, plotly, werkzeug
    except (OSError, ValueError, ImportError, importlib.metadata.PackageNotFoundError):
        return False
    return True


def launch(mode):
    os.chdir(ROOT)
    os.environ.update(
        SMARTSCOUT_SYNTHETIC_DEMO="1",
        SMARTSCOUT_INDEPENDENT_MVP="1" if mode == "m1" else "0",
        SMARTSCOUT_DASH_NEXT="1" if mode == "v2" else "0",
        SMARTSCOUT_EXPANSION_PREVIEW="0",
    )
    sys.path.insert(0, str(ROOT / "app_dash"))
    from app import app
    from werkzeug.serving import make_server

    port, route = (8051, "/similitud") if mode == "m1" else (8050, "/scouting-v2")
    url = f"http://127.0.0.1:{port}{route}"
    # Bind before opening the browser; never open an unrelated service on a busy port.
    server = make_server("127.0.0.1", port, app.server, threaded=True)

    def open_when_ready():
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url, timeout=10) as response:
                if response.status == 200 and webbrowser.open(url):
                    return
        except (OSError, webbrowser.Error):
            pass
        print("Open manually / Abra manualmente: " + url, flush=True)

    print("SmartScout: " + url + " | Ctrl+C para cerrar / to stop", flush=True)
    threading.Thread(target=open_when_ready, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["check-python", "check-deps", "m1", "v2"])
    mode = parser.parse_args().mode
    if mode == "check-python":
        return 0 if supported_python() else 1
    if mode == "check-deps":
        return 0 if dependencies_ready() else 1
    launch(mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
