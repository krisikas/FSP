#!/bin/zsh
set -eu

launcher_dir=${0:A:h}
exec /usr/bin/python3 - "$launcher_dir/site" "$@" <<'PY'
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description="Локальный просмотр документации Clover2")
parser.add_argument("site", type=Path)
parser.add_argument("--no-browser", action="store_true", help="только запустить сервер")
args = parser.parse_args()
if not (args.site / "ru" / "index.html").is_file():
    parser.exit(1, "Не найдена папка site рядом с файлом запуска.\n")


class DocsHandler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript"}

    def log_request(self, code="-", size="-"):
        if str(code).startswith(("4", "5")):
            super().log_request(code, size)


handler = partial(DocsHandler, directory=str(args.site))
with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
    url = f"http://127.0.0.1:{server.server_port}/ru/index.html"
    print(f"Документация Clover2 — {url}", flush=True)
    print("Остановить просмотр: Ctrl+C или закрыть это окно.", flush=True)
    if not args.no_browser:
        subprocess.run(["/usr/bin/open", url], check=False)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
PY
