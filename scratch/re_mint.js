const { pathToFileURL } = await import('node:url');
const crypto = await import('node:crypto');
const https = await import('node:https');
const fs = await import('node:fs');
const mod = await import(pathToFileURL(process.env.ZCODE_PLUGIN_ROOT + '/scripts/browser-client.mjs').href);
mod.setupBrowserRuntime({ globals: globalThis });
const browser = await agent.browsers.get('iab');
const tabs = await browser.tabs.list();
let tab;
if (tabs.length > 0) { tab = await browser.tabs.get(tabs[0].id); }
else { tab = await browser.tabs.new(); }
const verifier = crypto.randomBytes(48).toString('base64url');
const challenge = crypto.createHash('sha256').update(verifier).digest('base64url');
const redirect = 'https://app.transkribus.org/';
const clientId = 'transkribus-webui-app';
const authUrl = 'https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/auth?client_id=' + clientId + '&response_type=code&scope=openid&redirect_uri=' + encodeURIComponent(redirect) + '&state=zk&code_challenge=' + challenge + '&code_challenge_method=S256';
await tab.goto(authUrl);
await tab.playwright.waitForLoadState({ state: 'domcontentloaded' });
let code = null;
for (let i = 0; i < 20; i++) {
    await tab.playwright.waitForTimeout(500);
    const m = String(await tab.url() || '').match(/[?#&]code=([^&]+)/);
    if (m) { code = decodeURIComponent(m[1]); break; }
}
if (!code) {
    const txt = await tab.playwright.evaluate('document.body ? document.body.innerText.slice(0, 200) : ""');
    nodeRepl.write('NO AUTO-CODE. Page shows: ' + txt.split('\n').join(' '));
} else {
    const body = new URLSearchParams({ grant_type: 'authorization_code', client_id: clientId, code, redirect_uri: redirect, code_verifier: verifier }).toString();
    const req = https.request('https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }, res => {
        let b = '';
        res.on('data', c => b += c);
        res.on('end', () => {
            const tok = JSON.parse(b);
            if (tok.access_token) {
                fs.writeFileSync(process.env.USERPROFILE + '/.zcode/tk_tokens.json', JSON.stringify({ at: tok.access_token, rt: tok.refresh_token, exp: Date.now() + (tok.expires_in - 60) * 1000 }));
                nodeRepl.write(JSON.stringify({ success: true, expires_in: tok.expires_in }));
            } else {
                nodeRepl.write('exchange failed: ' + b.slice(0, 150));
            }
        });
    });
    req.write(body);
    req.end();
}
