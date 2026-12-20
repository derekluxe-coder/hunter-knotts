import re, os, sys, time, json
import requests
sys.path.insert(0, os.path.join("scratch", "_s22"))
from wv_search import search, parse_results, strip, BASE, HDRS, OUT

DETAIL = {"birth": "va_bcdetail.aspx", "death": "va_dcdetail.aspx",
          "marriage": "va_mcdetail.aspx"}


def rows_with_ids(html):
    out = []
    grid = re.search(r'<table[^>]*id="[A-Za-z]*(?:Births|Deaths|Marriages)DataGrid".*?</table>',
                     html, re.S | re.I)
    if not grid:
        return out
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", grid.group(0), re.S | re.I):
        inner = rm.group(1)
        cells = [strip(c.group(1)) for c in
                 re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>", inner, re.S | re.I)]
        ids = re.findall(r'detail\.aspx\?Id=(\d+)', inner, re.I)
        if ids:
            out.append({"id": ids[0], "cells": cells})
    return out


def count_found(html):
    m = re.search(r'id="RecLbl"[^>]*>(\d+)<', html)
    return m.group(1) if m else "?"


def run(sess, label, kind, **kw):
    r = search(sess, kind, method="POST", **kw)
    n = count_found(r.text)
    rows = rows_with_ids(r.text)
    fn = "res_%s.html" % label
    with open(os.path.join(OUT, fn), "w", encoding="utf-8", errors="replace") as f:
        f.write(r.text)
    print("[%s] %s kind=%s -> HTTP %s  RecLbl=%s  rows=%d  (%s)"
          % (label, kw, kind, r.status_code, n, len(rows), fn))
    return n, rows


if __name__ == "__main__":
    s = requests.Session()
    results = {}

    jobs = [
        # label, kind, kwargs
        ("b_stephens_ohio", "birth", dict(last="Stephens", county="Ohio")),
        ("b_stevens_ohio", "birth", dict(last="Stevens", county="Ohio")),
        ("b_stephens_ohio_sim", "birth", dict(last="Stephens", county="Ohio", similar=True)),
        ("b_johnson_ohio", "birth", dict(last="Johnson", county="Ohio")),
        ("b_jones_ohio", "birth", dict(last="Jones", county="Ohio")),
        ("m_stephens_ohio", "marriage", dict(last="Stephens", county="Ohio")),
        ("m_stevens_ohio", "marriage", dict(last="Stevens", county="Ohio")),
        ("m_johnson_ohio", "marriage", dict(last="Johnson", county="Ohio")),
        ("m_jones_ohio", "marriage", dict(last="Jones", county="Ohio")),
    ]
    for label, kind, kw in jobs:
        try:
            n, rows = run(s, label, kind, **kw)
            results[label] = {"count": n, "rows": rows}
        except Exception as e:
            print("[%s] ERROR %r" % (label, e))
            results[label] = {"error": repr(e)}
        time.sleep(1.5)

    with open(os.path.join(OUT, "harvest.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
    print("\nsaved harvest.json")
