"""gm_tree_probe — find out what gen_search2.php actually accepts.

The trailing-wildcard assumption FAILED in practice (single letters return
"No matches. Try using looser search parameters."), so measure the real
behaviour instead of guessing at it. One request at a time, human-paced.

Run: tools/venv/Scripts/python.exe scratch/dna/capture_tools/gm_tree_probe.py
"""
import json
import os
import sys
import time

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))), "tools")
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser_worker as bw  # noqa: E402
import gm_tree_pull as G  # noqa: E402

GED = "6214816"

JS = r"""
(async () => {
  const FIELDS = %s;
  try {
    const fd = new FormData();
    for (const [k, v] of Object.entries(FIELDS)) fd.append(k, v);
    const r = await fetch('https://app.gedmatch.com/GEDCOM/gen_search2.php',
                          { method: 'POST', credentials: 'include', body: fd });
    const html = await r.text();
    const doc = new DOMParser().parseFromString(html, 'text/html');
    const trs = doc.querySelectorAll('tr');
    const txt = trs.length
      ? [...trs].map(tr => [...tr.querySelectorAll('th,td')]
          .map(c => (c.textContent||'').trim()).join('\t')).join('\n')
      : (doc.body ? doc.body.textContent : '');
    return JSON.stringify({ status: r.status, html_bytes: html.length, text: txt });
  } catch (e) { return JSON.stringify({ status: -1, text: '', err: String(e) }); }
})()
"""


INCR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "tree_probe_incremental.jsonl")


def _append(rec):
    with open(INCR, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def probe(label, fields):
    base = {f: "" for f in G.BLANKS}
    base["primary_ged_search_id"] = GED
    base["primary_name_last"] = ""
    base["searchsubmit"] = "Search"
    base.update(fields)
    raw = bw.evaluate_await(JS % json.dumps(base), timeout=180)
    r = json.loads(raw) if raw else {"status": -2, "text": ""}
    txt = r.get("text", "")
    rows = G.parse_rows(txt)
    nomatch = "No matches" in txt
    toomany = ("too many" in txt.lower() or "narrow" in txt.lower()
               or "limit" in txt.lower())
    print(f"{label:38s} status={r.get('status')} html={r.get('html_bytes')!s:>7s} "
          f"rows={len(rows):5d} nomatch={nomatch} toomany={toomany}")
    # Append to disk NOW, not after the loop. On 20 Sep the final probe hung for 180 s and
    # killed the process, losing every result the run had already printed — they had to be
    # transcribed back out of the console. A probe that only writes at the end writes nothing.
    _append({"label": label, "fields": dict(fields), "status": r.get("status"),
             "html_bytes": r.get("html_bytes"), "rows": len(rows), "nomatch": nomatch,
             "sample": rows[:3], "text_head": txt.strip()[:300]})
    if rows[:2]:
        for s in rows[:2]:
            print("      e.g.", s[:150])
    elif not nomatch and txt.strip():
        print("      text:", txt.strip()[:200].replace("\n", " | "))
    time.sleep(3.0)
    return {"label": label, "fields": {k: v for k, v in fields.items()},
            "status": r.get("status"), "rows": len(rows), "nomatch": nomatch,
            "sample": rows[:3], "text_head": txt.strip()[:300]}


def main():
    bw.connect_to("gedmatch") or bw.connect_to("")
    if "app.gedmatch.com" not in (bw.evaluate("location.href") or ""):
        bw.navigate("https://app.gedmatch.com/GEDCOM/gen_search1.php", wait=5.0)
    out = []
    # 1. a surname the tree is KNOWN to hold (from the 19 Sep capture)
    out.append(probe("last=Jones (known present)", {"primary_name_last": "Jones"}))
    out.append(probe("last=Jones exact=1",
                     {"primary_name_last": "Jones", "primary_name_last_exact_match": "1"}))
    # 2. prefix behaviour
    out.append(probe("last=Jon (prefix)", {"primary_name_last": "Jon"}))
    out.append(probe("last=Jo (prefix)", {"primary_name_last": "Jo"}))
    out.append(probe("last=J (single letter)", {"primary_name_last": "J"}))
    # 3. explicit wildcards
    out.append(probe("last=J* ", {"primary_name_last": "J*"}))
    out.append(probe("last=J% ", {"primary_name_last": "J%"}))
    out.append(probe("last=% ", {"primary_name_last": "%"}))
    out.append(probe("last=* ", {"primary_name_last": "*"}))
    # 4. enumerate-everything attempts
    out.append(probe("all blank (ged only)", {}))
    out.append(probe("first=a only", {"primary_name_first": "a"}))
    out.append(probe("sex=M only", {"primary_sex": "M"}))
    out.append(probe("birth_place=Ontario", {"primary_birth_place": "Ontario"}))
    # 5. does it ignore the ged id and search everything?
    out.append(probe("last=Jones, no ged id",
                     {"primary_ged_search_id": "", "primary_name_last": "Jones"}))
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tree_probe_results.json")
    json.dump(out, open(path, "w", encoding="utf-8"), indent=1)
    print("\nWROTE", path)


if __name__ == "__main__":
    main()
