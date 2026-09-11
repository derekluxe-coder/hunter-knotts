#!/usr/bin/env python3
"""Password-grant token mint for Transkribus (prep_de lane, 10 Sep 2026).

The Sep 3 scripts used client transkribus-webui-app, whose direct grants are
disabled — that was the whole 'refresh path died' bug. The fix (per
scratch/prep_de/HANDOFF.md section 1): grant_type=password against client
transkribus-api-client, credentials from ~/.zcode/cli/config.json
(reading-server env). Minted keys live ~300 s and carry a working
refresh_token; saved as {at, rt, exp(ms)} to ~/.zcode/tk_tokens.json, which
tk_pipeline.token() and the reading-server MCP read per call.

Prints only expiry metadata — never the secrets.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

TOKEN_URL = ('https://account.readcoop.eu/auth/realms/readcoop/'
             'protocol/openid-connect/token')
CLIENT_ID = 'transkribus-api-client'
CONFIG = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')),
                      '.zcode', 'cli', 'config.json')
TOKPATH = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')),
                       '.zcode', 'tk_tokens.json')


def mint():
    cfg = json.load(open(CONFIG, encoding='utf-8'))
    env = cfg['mcp']['servers']['reading-server']['env']
    user, pw = env['TRANSKRIBUS_USER'], env['TRANSKRIBUS_PASSWORD']
    if not user or not pw:
        raise RuntimeError('no Transkribus credentials in reading-server env')
    body = urllib.parse.urlencode({
        'grant_type': 'password',
        'client_id': CLIENT_ID,
        'username': user,
        'password': pw,
    }).encode()
    req = urllib.request.Request(
        TOKEN_URL, data=body,
        headers={'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=60) as resp:
        o = json.loads(resp.read())
    now = time.time() * 1000
    rec = {'at': o['access_token'], 'rt': o['refresh_token'],
           'exp': now + (o['expires_in'] - 60) * 1000}
    json.dump(rec, open(TOKPATH, 'w'))
    return o['expires_in'], rec['exp']


if __name__ == '__main__':
    try:
        life, exp = mint()
        print('MINTED expires_in=%ss valid_until=%s (%.0f s from now)'
              % (life, time.strftime('%H:%M:%S', time.localtime(exp / 1000)),
                 (exp - time.time() * 1000) / 1000))
    except Exception as e:
        print('MINT FAILED:', repr(e)[:300])
        sys.exit(1)
