#!/usr/bin/env python3
"""build_work_ledger.py — the safeguard against expensive work never being applied.

Generates record/work_ledger.json: every expensive artifact on disk (Transkribus
transcripts, evidence crops, captured documents, the German prep lane) tracked
end-to-end with a status:

    prepped     on disk, referenced nowhere in record/ (the danger zone)
    certified   a record session's blind readers adjudicated it (manual, `set`)
    registered  referenced in record/*.json — applied to the family record
    deployed    shipped in a published build (manual, `set`)

DERIVED, IDEMPOTENT: rebuilds never lose manual `set` values (matched by
stable id = hash of type+key). This file is metadata ABOUT work, never
evidence itself — safe to build from any session, including GLM ones.

    python tools/build_work_ledger.py                 # (re)build
    python tools/build_work_ledger.py set WL-ab12cd34 --status certified --by RV016
    python tools/build_work_ledger.py get  WL-ab12cd34
"""

import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / "record"
TK = ROOT / "scratch" / "tk_results"
CROPS = ROOT / "scratch" / "mcp_crops" / "manifest.jsonl"
MEDIA = ROOT / "snap" / "main" / "media"
PREP_DE = ROOT / "scratch" / "prep_de"
OUT = REC / "work_ledger.json"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atomic_json import write_atomic  # noqa: E402


def record_reference_blob():
    """All record text, lowercased, for substring reference checks.
    work_ledger.json is EXCLUDED — it names every stem it tracks and would
    mark its own items 'registered' (self-reference bug, caught on first
    rebuild)."""
    files = [p for p in sorted(REC.glob("*.json")) + sorted(REC.glob("*.jsonl"))
             if p.name != "work_ledger.json"]
    parts = []
    for p in files:
        try:
            parts.append(p.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            pass
    return "\n".join(parts).lower(), [p.name for p in files]


def which_files(stem, blob, names):
    low = stem.lower()
    hits = [n for n in names if low in open(REC / n, encoding="utf-8",
                                            errors="replace").read().lower()]
    return hits


def wid(type_, key):
    return "WL-" + hashlib.sha1(f"{type_}|{key}".encode()).hexdigest()[:8]


def collect():
    items = {}

    # 1. Transkribus transcripts (one item per unique stem)
    if TK.exists():
        by_stem = {}
        for f in TK.glob("*.txt"):
            stem = f.name[:-4].rstrip(".")
            by_stem.setdefault(stem, []).append(f)
        blob, names = record_reference_blob()
        blob_files = {n: (REC / n).read_text(encoding="utf-8",
                                             errors="replace").lower() for n in names}
        for stem, files in sorted(by_stem.items()):
            ref_in = [n for n, text in blob_files.items() if stem.lower() in text]
            items[wid("transkribus_read", stem)] = {
                "type": "transkribus_read", "key": stem,
                "description": f"machine transcript {stem} "
                               f"({len(files)} file(s): " +
                               ", ".join(sorted(f.name for f in files)) + ")",
                "artifacts": [str(f.relative_to(ROOT)).replace(os.sep, "/")
                              for f in files],
                "created": dt.datetime.fromtimestamp(
                    min(f.stat().st_mtime for f in files)).isoformat(timespec="seconds"),
                "created_ts": min(f.stat().st_mtime for f in files),
                "cost_credits": None,
                "status": "registered" if ref_in else "prepped",
                "certified_by": None,
                "registered_as": ref_in or None,
                "deployed_commit": None,
            }

    # 2. Evidence crops, grouped by base_id from the manifest
    if CROPS.exists():
        groups = {}
        for line in CROPS.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            base = str(rec.get("base_id") or "unknown")
            groups.setdefault(base, []).append(rec)
        blob, names = record_reference_blob()
        for base, recs in sorted(groups.items()):
            files = [str(CROPS.parent / r.get("file")) for r in recs if r.get("file")]
            ref_in = [n for n in names
                      if any(str(Path(f).name).lower() in
                             (REC / n).read_text(encoding="utf-8",
                                                 errors="replace").lower()
                             for f in files)]
            mtime = max((CROPS.parent / r.get("file")).stat().st_mtime
                        for r in recs if r.get("file")
                        and (CROPS.parent / r.get("file")).exists())
            items[wid("crop", base)] = {
                "type": "crop", "key": base,
                "description": f"{len(recs)} evidence crop(s) for {base} — "
                               f"{str(recs[0].get('purpose', ''))[:120]}",
                "artifacts": [str(Path(f).relative_to(ROOT)).replace(os.sep, "/")
                              for f in files],
                "created": dt.datetime.fromtimestamp(mtime).isoformat(timespec="seconds"),
                "created_ts": mtime,
                "cost_credits": 0,
                "status": "registered" if ref_in else "prepped",
                "certified_by": None,
                "registered_as": ref_in or None,
                "deployed_commit": None,
            }

    # 3. Captured documents in snap/main/media
    if MEDIA.exists():
        blob, names = record_reference_blob()
        for f in sorted(MEDIA.iterdir()):
            if not f.is_file():
                continue
            ref_in = [n for n in names if f.name.lower() in
                      (REC / n).read_text(encoding="utf-8", errors="replace").lower()]
            mtime = f.stat().st_mtime
            items[wid("document_capture", f.name)] = {
                "type": "document_capture", "key": f.name,
                "description": f"captured document {f.name}",
                "artifacts": [str(f.relative_to(ROOT)).replace(os.sep, "/")],
                "created": dt.datetime.fromtimestamp(mtime).isoformat(timespec="seconds"),
                "created_ts": mtime,
                "cost_credits": 0,
                "status": "registered" if ref_in else "prepped",
                "certified_by": None,
                "registered_as": ref_in or None,
                "deployed_commit": None,
            }

    # 4. The German prep lane (one roll-up item; HANDOFF is the detail)
    if PREP_DE.exists() and (PREP_DE / "HANDOFF.md").exists():
        files = [p for p in PREP_DE.iterdir() if p.is_file()]
        mtime = max(p.stat().st_mtime for p in files)
        items[wid("german_prep", "prep_de")] = {
            "type": "german_prep", "key": "prep_de",
            "description": "German research prep lane (structure solved, "
                           "lead-grade only — see scratch/prep_de/HANDOFF.md; "
                           "certification owed: folios, C035 couple, Heinlein cells)",
            "artifacts": [str(p.relative_to(ROOT)).replace(os.sep, "/") for p in files],
            "created": dt.datetime.fromtimestamp(mtime).isoformat(timespec="seconds"),
            "created_ts": mtime,
            "cost_credits": None,
            "status": "prepped",
            "certified_by": None,
            "registered_as": None,
            "deployed_commit": None,
        }

    return items


def build():
    fresh = collect()
    prev = {}
    if OUT.exists():
        try:
            prev = {it["id"]: it for it in
                    json.loads(OUT.read_text(encoding="utf-8")).get("items", [])}
        except ValueError:
            prev = {}
    # manual fields survive rebuilds; machine statuses stay derived
    manual = ("certified_by", "deployed_commit")
    items = []
    for id_, it in sorted(fresh.items()):
        old = prev.get(id_)
        if old:
            for k in manual:
                if old.get(k):
                    it[k] = old[k]
            if old.get("status") in ("certified", "deployed"):
                it["status"] = old["status"]
        it["id"] = id_
        items.append(it)
    gone = [i["id"] for i in prev.values() if i["id"] not in fresh]
    ledger = {
        "generated": dt.datetime.now().isoformat(timespec="seconds"),
        "summary_note": "statuses prepped/registered are DERIVED from disk vs "
                        "record references; certified/deployed are set by record "
                        "sessions via `set` and survive rebuilds.",
        "items": items,
    }
    write_atomic(OUT, ledger, indent=1)
    counts = {}
    for it in items:
        counts[it["status"]] = counts.get(it["status"], 0) + 1
    print(f"work ledger written: {len(items)} items — " +
          " | ".join(f"{v} {k}" for k, v in sorted(counts.items())) +
          (f" ({len(gone)} removed)" if gone else ""))
    return 0


def set_field(id_prefix, field, value):
    if not OUT.exists():
        print("no ledger yet; run build first"); return 2
    ledger = json.loads(OUT.read_text(encoding="utf-8"))
    matches = [it for it in ledger["items"] if it["id"].startswith(id_prefix)]
    if len(matches) != 1:
        print(f"{len(matches)} match(es) for {id_prefix!r}; need exactly one"); return 2
    it = matches[0]
    if field == "status":
        if value not in ("prepped", "certified", "registered", "deployed"):
            print("status must be prepped|certified|registered|deployed"); return 2
        it["status"] = value
    elif field == "by":
        it["certified_by"] = value
    elif field == "deploy":
        it["deployed_commit"] = value
    else:
        print("fields: --status --by --deploy"); return 2
    write_atomic(OUT, ledger, indent=1)
    print(f"{it['id']} -> {field}={value} ({it['key']})")
    return 0


def get(id_prefix):
    ledger = json.loads(OUT.read_text(encoding="utf-8"))
    for it in ledger["items"]:
        if it["id"].startswith(id_prefix):
            print(json.dumps(it, ensure_ascii=False, indent=1))
            return 0
    print("no such item"); return 2


def main():
    args = sys.argv[1:]
    if not args or args[0] == "build":
        return build()
    if args[0] == "set":
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("id")
        ap.add_argument("--status"); ap.add_argument("--by"); ap.add_argument("--deploy")
        a = ap.parse_args(args[1:])
        if a.status:
            return set_field(a.id, "status", a.status)
        if a.by:
            return set_field(a.id, "by", a.by)
        if a.deploy:
            return set_field(a.id, "deploy", a.deploy)
        print("nothing to set"); return 2
    if args[0] == "get":
        return get(args[1] if len(args) > 1 else "")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
