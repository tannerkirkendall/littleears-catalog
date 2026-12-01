#!/usr/bin/env python3
"""Draft a Little Ears catalog entry from an archive.org item.

    tools/add_item.py <archive-id> --kind story --id velveteen-rabbit --ages 4+ [--tracks 1-3,7] [--write]

Reads https://archive.org/metadata/<archive-id>, keeps the 64 kbps MP3 copies (falls back to VBR MP3), and prints
an entry with each track's size, SHA-1, length and URL. Fields a person must fill in are left as "[TODO ...]".
With --write the entry is added to (or replaces the same id in) catalog.json.
"""
import argparse, html, json, re, sys, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "LittleEarsCatalogTool/1.0"}

def fetch(archive_id):
    req = urllib.request.Request(f"https://archive.org/metadata/{archive_id}", headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    if not d.get("files"):
        sys.exit(f"No files for {archive_id} (wrong id?)")
    return d

def seconds(v):
    if v in (None, "", "0"):
        return 0
    if ":" in str(v):
        n = 0
        for part in str(v).split(":"):
            n = n * 60 + float(part)
        return round(n)
    return round(float(v))

def picks(spec, n):
    if not spec:
        return list(range(1, n + 1))
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return [i for i in out if 1 <= i <= n]

def clean_title(t, name):
    t = (t or Path(name).stem).strip()
    return re.sub(r"^\d+\s*[-.:]\s*", "", t) or t

def first_text(desc):
    text = re.sub(r"<[^>]+>", "", html.unescape(desc or ""))
    reader = re.search(r"Read by ([^\n.]+)", text)
    return reader.group(1).strip() if reader else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archive_id")
    ap.add_argument("--id", required=True, help="stable catalog id, e.g. velveteen-rabbit")
    ap.add_argument("--kind", choices=["story", "music"], required=True)
    ap.add_argument("--ages", default="[TODO ages, e.g. 4+]")
    ap.add_argument("--title")
    ap.add_argument("--tracks", help="1-based track numbers to keep, e.g. 1-3,7")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    d = fetch(a.archive_id)
    m = d["metadata"]
    files = [f for f in d["files"] if f.get("format") == "64Kbps MP3"] or [f for f in d["files"] if f.get("format") == "VBR MP3"]
    files.sort(key=lambda f: (int(re.sub(r"\D.*", "", str(f.get("track") or "")) or 0) or 10**6, f["name"]))
    keep = picks(a.tracks, len(files))
    tracks = []
    for i in keep:
        f = files[i - 1]
        tracks.append({
            "title": clean_title(f.get("title"), f["name"]),
            "size": int(f["size"]),
            "sha1": f["sha1"],
            "seconds": seconds(f.get("length")),
            "urls": [f"https://archive.org/download/{a.archive_id}/{urllib.request.quote(f['name'])}"],
        })
    # Cover art: the item's own JPEG first; never thumbnails or the auto-made spectrogram PNGs.
    pics = [f for f in d["files"] if f.get("format") in ("JPEG", "PNG")
            and not any(w in f["name"].lower() for w in ("thumb", "spectrogram", "_spec"))]
    pics.sort(key=lambda f: (f.get("format") != "JPEG", f.get("source") != "original"))
    covers = [f["name"] for f in pics]
    creator = m.get("creator")
    entry = {
        "id": a.id,
        "kind": a.kind,
        "title": a.title or m.get("title"),
        "author": creator[0] if isinstance(creator, list) else creator,
        "ages": a.ages,
        "description": "[TODO one or two sentences for parents]",
        "reader": first_text(m.get("description")) or "[TODO reader(s)]",
        "license": "Public domain (LibriVox)",
        "licenseUrl": m.get("licenseurl"),
        "source": f"https://archive.org/details/{a.archive_id}",
        "cover": f"https://archive.org/download/{a.archive_id}/{urllib.request.quote(covers[0])}" if covers else None,
        "review": {"status": "pending", "by": None, "date": None, "notes": "[TODO listen before approving]"},
        "revision": 1,
        "tracks": tracks,
    }
    if not a.write:
        print(json.dumps(entry, indent=2, ensure_ascii=False))
        return
    path = ROOT / "catalog.json"
    cat = json.loads(path.read_text()) if path.exists() else {"schema": 1, "version": 0, "items": []}
    old = next((x for x in cat["items"] if x["id"] == a.id), None)
    if old:
        # Keep what a person wrote: text fields, the review, and hand-edited track titles (matched by SHA-1).
        for k in ("description", "ages", "review", "title", "reader"):
            if k in old and not str(old[k]).startswith("[TODO"):
                entry[k] = old[k]
        titles = {t["sha1"]: t["title"] for t in old.get("tracks", [])}
        for t in entry["tracks"]:
            t["title"] = titles.get(t["sha1"], t["title"])
        changed = [t["sha1"] for t in old.get("tracks", [])] != [t["sha1"] for t in entry["tracks"]]
        entry["revision"] = old.get("revision", 1) + (1 if changed else 0)
    cat["items"] = [x for x in cat["items"] if x["id"] != a.id] + [entry]
    cat["version"] += 1
    cat["updated"] = date.today().isoformat()
    path.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n")
    mb = sum(t["size"] for t in tracks) / 1048576
    print(f"{'Updated' if old else 'Added'} {a.id}: {len(tracks)} tracks, {mb:.0f} MB. Catalog version {cat['version']}.")

if __name__ == "__main__":
    main()
