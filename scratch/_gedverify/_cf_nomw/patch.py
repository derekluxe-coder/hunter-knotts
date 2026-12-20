import io, re, sys
p = r"C:\users\derek\hunter-knotts\scratch\_gedverify\_advsexin\build_instr.py"
src = io.open(p, encoding="utf-8").read()

OLD = '''            _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
            for _e in events:
                _q = _e.get("quote") or ""
                if _given and _given not in _q:
                    continue
                _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
                if re.search(r"\\bfilius\\b|\\bAdolescens\\b|\\bviduus\\b|\\bhonestus\\b", _seg, re.I):
                    _sex = "M"; break
                if re.search(r"\\bfilia\\b|\\bVirgo\\b|\\bvidua\\b|\\bpudica\\b", _seg, re.I) \\
                   or re.search(_given + r"in\\b", _q):
                    _sex = "F"; break
'''

NEW = '''            _given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
            _T = {"pid": p["id"], "name": p["name"], "token": _given, "scan": [], "decided": None}
            _TRACE.append(_T)
            for _i, _e in enumerate(events):
                _q = _e.get("quote") or ""
                if _given and _given not in _q:
                    continue
                _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
                _mw = re.search(r"\\bfilius\\b|\\bAdolescens\\b|\\bviduus\\b|\\bhonestus\\b", _seg, re.I)
                _fw = re.search(r"\\bfilia\\b|\\bVirgo\\b|\\bvidua\\b|\\bpudica\\b", _seg, re.I)
                try:
                    _inw = re.search(_given + r"in\\b", _q)
                except re.error:
                    _inw = None; _T["regex_error"] = True
                _T["scan"].append({"idx": _i, "eid": _e.get("event_id"),
                                   "M": _mw.group(0) if _mw else None,
                                   "F": _fw.group(0) if _fw else None,
                                   "IN": _inw.group(0) if _inw else None})
                if _mw:
                    _sex = "M"
                    _T["decided"] = ["M-word", _mw.group(0), _i, _e.get("event_id")]
                    break
                if _fw or _inw:
                    _sex = "F"
                    _T["decided"] = ["F-word" if _fw else "IN-regex",
                                     (_fw or _inw).group(0), _i, _e.get("event_id")]
                    break
            _T["result"] = _sex
'''

assert src.count(OLD) == 1, ("anchor count", src.count(OLD))
src = src.replace(OLD, NEW)

# declare _TRACE before the person loop
A = 'suppressed = 0\nfor p in persons:'
assert src.count(A) == 1
src = src.replace(A, '_TRACE = []\nsuppressed = 0\nfor p in persons:')

# dump right after the GEDCOM is written
B = 'open(f"{OUT}/hunter-knotts.ged", "w", encoding="utf-8", newline="\\n").write("\\n".join(lines) + "\\n")'
assert src.count(B) == 1
src = src.replace(B, B + '\njson.dump(_TRACE, open(f"{OUT}/_trace.json","w",encoding="utf-8"), indent=1, ensure_ascii=False)\nprint("TRACE persons reaching tier4:", len(_TRACE))')

io.open(p, "w", encoding="utf-8", newline="\n").write(src)
print("patched ok")
