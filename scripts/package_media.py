"""Package the local media snapshot as separate GitHub Release assets."""
import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "tmp/media-release"
GROUPS = {
    "mooshen-originals.zip": "Исходники",
    "mooshen-finished.zip": "Готовые",
    "mooshen-references.zip": "Референсы",
    "mooshen-work-assets.zip": "work",
}
ASSET_EXTENSIONS = {
    ".mp4", ".mov", ".mkv", ".avi", ".webm", ".wav", ".mp3", ".m4a",
    ".ogg", ".flac", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg",
    ".srt", ".vtt", ".ttf", ".otf", ".onnx", ".geojson", ".f32", ".dat",
    ".json", ".txt",
}


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pack(item):
    archive_name, folder = item
    paths = sorted(p for p in (ROOT / folder).rglob("*") if p.is_file()
                   and not {"py", "__pycache__"}.intersection(p.relative_to(ROOT / folder).parts[:-1])
                   and p.suffix.lower() in ASSET_EXTENSIONS)
    if folder == "work":
        paths += sorted((ROOT / ".tools/check").glob("*.mp4"))
    records = []
    archive = DEST / archive_name
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
        for path in paths:
            name = path.relative_to(ROOT).as_posix()
            if path.suffix.lower() in {".txt", ".json", ".srt", ".geojson"}:
                content = path.read_text(encoding="utf-8-sig", errors="replace")
                if re.search(r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|sk-(?:proj-)?[A-Za-z0-9_-]{32,}", content):
                    raise ValueError(f"Credential-like text in {name}; publication stopped")
            before = path.stat()
            digest = sha256(path)
            z.write(path, name)
            after = path.stat()
            if before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns:
                raise ValueError(f"File changed during packaging: {name}")
            records.append({"path": name, "bytes": before.st_size, "sha256": digest, "archive": archive_name})
    with ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError(f"Archive verification failed: {archive_name}")
        if len(z.infolist()) != len(records):
            raise ValueError(f"Archive entry count mismatch: {archive_name}")
    result = {"name": archive_name, "files": len(records), "bytes": archive.stat().st_size,
              "source_bytes": sum(r["bytes"] for r in records), "sha256": sha256(archive)}
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return records, result


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(pack, GROUPS.items()))
    manifest = [r for records, _ in results for r in records]
    assets = [asset for _, asset in results]
    (ROOT / "docs/media-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (ROOT / "docs/media-release.json").write_text(json.dumps(assets, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (DEST / "SHA256SUMS.txt").write_text("".join(f"{a['sha256']}  {a['name']}\n" for a in assets), encoding="ascii")
    print(f"Verified {len(manifest)} media/resource files in {len(assets)} archives.", flush=True)


if __name__ == "__main__":
    main()
