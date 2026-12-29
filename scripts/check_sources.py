"""Parse project sources without importing modules or touching media files."""
import ast
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    files = sorted((root / "work").rglob("*.py"))
    files = [p for p in files if "py" not in p.relative_to(root / "work").parts[:-1]]
    files += sorted((root / "scripts").glob("*.py"))
    failures = []
    for path in files:
        try:
            ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        except (SyntaxError, UnicodeError) as error:
            failures.append(f"{path.relative_to(root)}: {error}")
    for name in ("package.json", "package-lock.json", "tsconfig.json"):
        try:
            json.loads((root / name).read_text(encoding="utf-8-sig"))
        except (ValueError, UnicodeError) as error:
            failures.append(f"{name}: {error}")
    if failures:
        print("\n".join(failures))
        raise SystemExit(1)
    print(f"OK: {len(files)} Python files and 3 JSON files parsed.")
    print("Syntax only; rendering and external dependencies were not tested.")


if __name__ == "__main__":
    main()
