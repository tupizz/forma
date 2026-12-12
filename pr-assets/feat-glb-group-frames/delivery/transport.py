"""Serve only the 6 measured GLBs on loopback, fetch via curl, then reopen in Blender."""
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import gzip
import json
import os
import platform
import shutil
import subprocess
import zlib

HERE = Path(__file__).resolve().parent
INPUT = HERE.parent
SCENES = ("hall", "cabinet", "corridor")
BODIES = {f"{scene}-{variant}.glb": (INPUT / "out" / f"{scene}-{variant}.glb").read_bytes()
          for scene in SCENES for variant in ("default", "frames")}
REPLIES = {}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in REPLIES:
            self.send_error(404)
            return
        payload, coding = REPLIES[self.path]
        self.send_response(200)
        self.send_header("Content-Type", "model/gltf-binary")
        self.send_header("Content-Length", str(len(payload)))
        if coding:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *_):
        pass


def collect(folder):
    client = shutil.which("curl")
    measurements = {}
    for name, raw in BODIES.items():
        for level in (0, 1, 6, 9):
            payload = gzip.compress(raw, compresslevel=level, mtime=0) if level else raw
            REPLIES[f"/{level}/{name}"] = payload, level
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        runner = Thread(target=server.serve_forever, daemon=True)
        runner.start()
        try:
            for name, raw in BODIES.items():
                record = {"sha256": sha256(raw).hexdigest(), "body_bytes": {}}
                for level in (0, 1, 6, 9):
                    key = f"/{level}/{name}"
                    target = folder / name
                    url = f"http://127.0.0.1:{server.server_port}{key}"
                    got = subprocess.check_output([client, "-q", "--noproxy", "*", "--max-time", "10",
                        "--compressed", "--silent", "--show-error", "--fail", "--output", str(target),
                        "--write-out", "%{size_download}", url], text=True)
                    assert int(got) == len(REPLIES[key][0]) and target.read_bytes() == raw
                    record["body_bytes"]["gzip" + str(level) if level else "identity"] = int(got)
                    if level == 6:
                        (folder / ("received-" + name)).write_bytes(target.read_bytes())
                measurements[name] = record
        finally:
            server.shutdown()
            runner.join()
    return dict(python=platform.python_version(), zlib=zlib.ZLIB_RUNTIME_VERSION,
                curl=subprocess.check_output([client, "--version"], text=True).splitlines()[0],
                responses=len(REPLIES), routes=measurements)


def main():
    assert __debug__, "Do not disable assertions"
    binary = os.getenv("BLENDER") or shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
    with TemporaryDirectory(prefix="sculta-delivery-") as work:
        folder = Path(work)
        output = collect(folder)
        command = [binary, "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
                   "--python", str(HERE / "reopen.py"), "--", str(INPUT), str(folder)]
        subprocess.run(command, check=True)
        output["blender"] = json.loads((folder / "observed.json").read_text())
        (HERE / "result.json").write_text(json.dumps(output, indent=2) + "\n")
        print("PASS", output["responses"], "matching HTTP bodies and nine Blender imports")


if __name__ == "__main__":
    main()
