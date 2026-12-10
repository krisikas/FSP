"""Проверка целостности архива без сторонних зависимостей."""
import ast
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / "MANIFEST_SHA256.json").read_text(encoding="utf-8"))
errors = []
for name, expected in manifest["files"].items():
    path = root / name
    if not path.is_file():
        errors.append("Нет файла: " + name)
    elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        errors.append("Изменён файл: " + name)

original = ast.parse((root / "original_solution.py").read_text(encoding="utf-8"))
commented = ast.parse((root / "solution.py").read_text(encoding="utf-8"))
if ast.dump(original) != ast.dump(commented):
    errors.append("Исполняемые AST исходного и прокомментированного файлов различаются")

upstream = json.loads((root / "UPSTREAM_FILES_SHA256.json").read_text(encoding="utf-8"))
for name, expected in upstream["files"].items():
    path = root / "framework" / name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        errors.append("Не совпал файл фреймворка: " + name)

if errors:
    print("FAIL\n" + "\n".join(errors))
    raise SystemExit(1)
print(f"PASS: {len(manifest['files'])} файлов, одинаковый AST решений, "
      f"{len(upstream['files'])} неизменённых файлов фреймворка.")
