#!/usr/bin/env python3
"""TOKEN RE-MINT INSTRUCTIONS — 2 Sep 2026, ~12:40 PM

The Transkribus refresh token died (crash orphaned the rotation — the
old rt was consumed server-side but its replacement was never saved).

TO RECOVER, use the node_repl in-app browser (mcp__node_repl__js):

1. Bootstrap the browser runtime (see scratch/tk_pipeline.py header)
2. Get the IAB: const browser = await agent.browsers.get('iab');
3. Navigate to the PKCE auth URL (client transkribus-webui-app):
   https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/auth
   ?client_id=transkribus-webui-app&response_type=code&scope=openid
   &redirect_uri=https://app.transkribus.org/
   &state=zk&code_challenge=CHALLENGE&code_challenge_method=S256
4. The browser session cookie may still be alive (the IAB was logged in
   earlier). If it redirects straight back with ?code=..., catch the code.
5. If it shows a login page, Derek must log in once in the IAB.
6. Exchange the code for tokens and save to ~/.zcode/tk_tokens.json
7. Re-run: cd scratch && python german_batch9.py

The 17 batch9 frames are already downloaded at full resolution in
scratch/calibration/. No re-download needed — just the recognition pass.
"""
print('See docstring for instructions')
