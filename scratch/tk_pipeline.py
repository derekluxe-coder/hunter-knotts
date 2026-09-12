#!/usr/bin/env python3
"""Transkribus pipeline - refresh-token auth, zero browser.
Reads ~/.zcode/tk_tokens.json {at, rt, exp}; refreshes when needed.
Usage: python tk_pipeline.py <image.jpg> [out.txt]
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET

TOKPATH = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')), '.zcode', 'tk_tokens.json')
API = 'https://transkribus.eu/TrpServer/rest'
TOKEN_URL = 'https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/token'
CLIENT_ID = 'transkribus-webui-app'
# Model choice — DECIDED BY CONTROL TEST 2 Sep 2026 (both results measured, not
# marketed): on the 1780s index hand (03161_03_0009, known-answer row) the
# specialist 27457 did WORSE than Titan (row unreadable, 'Agnes' lost), so
# TITAN stays the default. On the 1703 formal Latin hand (03159_04_0011) the
# specialist read whole coherent phrases where Titan produced word-salad —
# use it as a SECOND READER for pre-1750 formal entries (finding aid only).
MODEL = 579509   # Text Titan II — default (won the 1780s control test)
KURRENT_SPEC = 27457  # German_Kurrent_17th-18th — second reader, pre-1750 formal hands
EARLY_KURRENT = 37789  # Transkribus Early Kurrent M1 — untested on our material
COLID = 2495613
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0.0.0 Safari/537.36'


def _log_read(path, nlines, doc_id=None):
    """Append-only read log: every frame the pipeline reads lands here.
    The no-guess audit (record/no_guess_audit.py, wired into publish.py)
    checks these logs against the archive frame maps."""
    try:
        import datetime
        rec = {'file': os.path.abspath(path), 'lines': nlines, 'doc_id': doc_id,
               'ts': datetime.datetime.now().isoformat(timespec='seconds')}
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scratch', 'read_log.jsonl'), 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec) + '\n')
    except Exception:
        pass


def _req(method, url, headers=None, data=None, timeout=180):
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return resp.status, resp.read()


def _atomic_tokens_write(rec):
    """tmp + os.replace: concurrent readers (tk_pipeline, tk_broker, the
    reading server) share this file; a non-atomic rewrite truncated it mid-
    read twice (the rotation-orphan class of failure)."""
    import tempfile as _tf
    d = os.path.dirname(TOKPATH)
    fd, tmp = _tf.mkstemp(dir=d, prefix='tk_tokens.', suffix='.tmp')
    with os.fdopen(fd, 'w') as f:
        json.dump(rec, f)
    os.replace(tmp, TOKPATH)


def token():
    t = json.load(open(TOKPATH))
    if t.get('exp', 0) > time.time() * 1000 + 120000:
        return t['at']
    body = urllib.parse.urlencode({
        'grant_type': 'refresh_token',
        'client_id': CLIENT_ID,
        'refresh_token': t['rt'],
    }).encode()
    st, b = _req('POST', TOKEN_URL, {'Content-Type': 'application/x-www-form-urlencoded'}, body)
    o = json.loads(b)
    _atomic_tokens_write({'at': o['access_token'], 'rt': o['refresh_token'],
               'exp': time.time() * 1000 + (o['expires_in'] - 60) * 1000})
    return o['access_token']


# --- SESSION AUTH (3 Sep 2026) -------------------------------------------
# The Keycloak refresh-token path died (direct grants disabled + refresh-token
# rotation races between concurrent processes). The legacy session login is
# the robust primary now: cookie auth, server-side session, no rotation.
# Credentials live ONLY in ~/.zcode/cli/config.json (reading-server env).
SESSION_PATH = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')), '.zcode', 'tk_session.json')
_CONFIG_PATH = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')), '.zcode', 'cli', 'config.json')


def _creds():
    try:
        cfg = json.load(open(_CONFIG_PATH, encoding='utf-8'))
        env = cfg['mcp']['servers']['reading-server']['env']
        return env.get('TRANSKRIBUS_USER'), env.get('TRANSKRIBUS_PASSWORD')
    except Exception:
        return None, None


def login():
    user, pw = _creds()
    if not user or not pw:
        raise RuntimeError('no Transkribus credentials in ~/.zcode/cli/config.json (reading-server env)')
    body = urllib.parse.urlencode({'user': user, 'pw': pw}).encode()
    st, b = _req('POST', 'https://transkribus.eu/TrpServer/rest/auth/login',
                 {'Content-Type': 'application/x-www-form-urlencoded'}, body)
    m = re.search(r'<sessionId>([^<]+)</sessionId>', b.decode('utf-8', 'replace'))
    if not m:
        raise RuntimeError('login returned no sessionId (credentials rejected?)')
    json.dump({'sid': m.group(1), 'ts': time.time() * 1000}, open(SESSION_PATH, 'w'))
    return m.group(1)


def sid():
    try:
        s = json.load(open(SESSION_PATH)).get('sid')
        if s:
            return s
    except Exception:
        pass
    return login()


def auth_headers():
    """Cookie auth (primary). Falls back to Bearer only if a live access
    token exists; a dead refresh token never blocks work — login() runs."""
    try:
        t = json.load(open(TOKPATH))
        if t.get('exp', 0) > time.time() * 1000 + 120000:
            return {'Authorization': 'Bearer ' + t['at'], 'User-Agent': UA}
    except Exception:
        pass
    return {'Cookie': 'JSESSIONID=' + sid(), 'User-Agent': UA}


def read_image(path, title=None, col_id=COLID, model=MODEL):
    """Upload an image, run the chosen model (default: Kurrent specialist), wait,
    return (xml_text, [lines]).

    NO-GUESS RULE (hard-coded, 2 Sep 2026): the only permitted pre-read skip
    is a DIMENSION PROOF (under 400px tall = film strip between exposures,
    a measured fact). Size alone never skips. Every skip is appended to
    ~/.zcode/../hunter-knotts/scratch/skip_log.jsonl with its measurements.
    """
    from PIL import Image
    with Image.open(path) as _im:
        _w, _h = _im.size
    if _h < 400:
        rec = {'file': path, 'w': _w, 'h': _h, 'reason': 'film strip between exposures (dimension proof)'}
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scratch', 'skip_log.jsonl'), 'a', encoding='utf-8') as _f:
            _f.write(json.dumps(rec) + '\n')
        raise ValueError(f'SKIPPED WITH PROOF: {path} is {_w}x{_h}px - film strip, not a page')
    name = os.path.basename(path)
    title = title or name
    key = '578865-' + str(int(time.time() * 1000)) + '/' + name
    q = urllib.parse.urlencode({'filename': key, 'type': 'image/jpeg',
                                'metadata[name]': key, 'metadata[type]': 'image/jpeg'})
    st, b = _req('GET', 'https://api-upload.transkribus.org/s3/params?' + q,
                 auth_headers())
    spec = json.loads(b)

    boundary = '----zk' + uuid.uuid4().hex
    parts = []
    for k, v in spec['fields'].items():
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (boundary, k, v)).encode())
    parts.append(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\n'
                  'Content-Type: image/jpeg\r\n\r\n' % (boundary, name)).encode())
    with open(path, 'rb') as f:
        parts.append(f.read())
    parts.append(('\r\n--%s--\r\n' % boundary).encode())
    st, b = _req('POST', spec['url'],
                 {'Content-Type': 'multipart/form-data; boundary=' + boundary,
                  'User-Agent': UA}, b''.join(parts))
    m = re.search(rb'<ETag>"?([^<"]*)"?', b)
    etag = m.group(1).decode() if m else ''

    reg = json.dumps({
        'md': {'mainColId': col_id, 'title': title},
        'pageList': {'pages': [{'fileName': key, 'ETag': '"%s"' % etag, 'pageNr': 1}]},
        'recognitionStartParameters': {'colId': col_id, 'modelId': model},
    }).encode()
    st, b = _req('POST', '%s/uploads/s3?collId=%s' % (API, col_id),
                 {**auth_headers(), 'Content-Type': 'application/json',
                  'Accept': 'application/json'}, reg)
    doc = json.loads(b)[0]['docId']

    for _ in range(60):
        time.sleep(8)
        try:
            st, b = _req('GET', '%s/collections/%s/%s/fulldoc' % (API, col_id, doc),
                         {**auth_headers(), 'Accept': 'application/json'})
            ts = json.loads(b)['pageList']['pages'][0]['tsList']['transcripts'][0]
        except Exception:
            continue
        url = ts.get('url')
        if url:
            st2, xml = _req('GET', url, auth_headers())
            if b'<TextLine' in xml:
                root = ET.fromstring(xml)
                lines = []
                for tl in root.iter():
                    if tl.tag.endswith('TextLine'):
                        got = ''
                        for u in tl.iter():
                            if u.tag.endswith('Unicode') and u.text:
                                got = u.text.strip()
                                break
                        if got:
                            lines.append(got)
                _log_read(path, len(lines))
                return xml.decode('utf-8', 'replace'), lines
    raise TimeoutError('recognition not finished for ' + title)


if __name__ == '__main__':
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(sys.argv[1])[0] + '.tk.txt'
    xml, lines = read_image(sys.argv[1])
    open(out, 'w', encoding='utf-8').write('\n'.join(lines))
    open(os.path.splitext(out)[0] + '.page.xml', 'w', encoding='utf-8').write(xml)
    print('WROTE', out, len(lines), 'lines')
