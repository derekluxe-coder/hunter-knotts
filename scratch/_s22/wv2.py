"""Generalized WV VRR searcher: birth / death / marriage."""
import re, os, time
import requests

BASE = "https://archive.wvculture.org/vrr/"
PAGES = {"birth": "va_bcsearch.aspx", "death": "va_dcsearch.aspx",
         "marriage": "va_mcsearch.aspx"}
OUT = os.path.join("scratch", "_s22", "wv")
HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/genealogy"}


def strip(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#39;", "'")
    return re.sub(r"\s+", " ", s).strip()


def hidden(html):
    d = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*>', html, re.I):
        t = m.group(0)
        n = re.search(r'name="(__[^"]+)"', t)
        v = re.search(r'value="([^"]*)"', t)
        if n:
            d[n.group(1)] = v.group(1) if v else ""
    return d


def query(sess, kind, county="All", year="All", plusminus="Exact",
          similar=False, numrec="RadioButton3", **names):
    """names: last/first for birth+death; glast/gfirst/blast/bfirst for marriage."""
    url = BASE + PAGES[kind]
    r0 = sess.get(url, headers=HDRS, timeout=60)
    d = hidden(r0.text)
    if kind == "marriage":
        d["GroomsLastNameTextBox"] = names.get("glast", "")
        d["GroomsFirstNameTextBox"] = names.get("gfirst", "")
        d["BridesLastNameTextBox"] = names.get("blast", "")
        d["BridesFirstNameTextBox"] = names.get("bfirst", "")
    else:
        d["LastNameTextBox"] = names.get("last", "")
        d["FirstNameTextBox"] = names.get("first", "")
    d["CountyDropDownList"] = county
    d["YearDropDownList"] = str(year)
    d["PlusMinusDropDownList"] = str(plusminus)
    d["SearchType"] = "SimilarRadioButton" if similar else "ExactMatchRadioButton"
    d["NumRec"] = numrec
    d["SearchButton"] = "Search"
    time.sleep(1.2)
    return sess.post(url, data=d, headers=HDRS, timeout=90)


def count_found(html):
    m = re.search(r'id="RecLbl"[^>]*>(\d+)<', html)
    return m.group(1) if m else "?"


def rows_with_ids(html):
    out = []
    g = re.search(r'<table[^>]*DataGrid".*?</table>', html, re.S | re.I)
    if not g:
        return out
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", g.group(0), re.S | re.I):
        inner = rm.group(1)
        cells = [strip(c.group(1)) for c in
                 re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>", inner, re.S | re.I)]
        ids = re.findall(r'detail\.aspx\?Id=(\d+)', inner, re.I)
        if ids:
            out.append({"id": ids[0], "cells": cells})
    return out


def save(name, text):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text)
    return p
