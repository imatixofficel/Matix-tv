// OPTIONAL: CORS helper for YOUR OWN Cloudflare Worker.
// Only for streams your browser can't read directly (missing CORS headers / http on https page).
// It does NOT remove DRM, tokens or geo-licensing. Put the worker URL in data/settings.json -> proxyBase.
// Allowed hosts are listed explicitly so the worker can't be used as an open proxy.
const ALLOW = [/\.persiana\.live$/, /\.wns\.live$/, /\.akamaized\.net$/, /\.cloudfront\.net$/, /\.bozztv\.com$/, /\.5centscdn\.com$/];
const CORS = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-expose-headers': '*' };
export default {
  async fetch(req) {
    if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
    const self = new URL(req.url);
    const t = self.searchParams.get('u'); if (!t) return new Response('missing u', { status: 400, headers: CORS });
    let u; try { u = new URL(t); } catch { return new Response('bad url', { status: 400, headers: CORS }); }
    if (!/^https?:$/.test(u.protocol) || !ALLOW.some(r => r.test(u.hostname))) return new Response('host not allowed', { status: 403, headers: CORS });
    const r = await fetch(u.href, { headers: { range: req.headers.get('range') || '' } });
    const ct = r.headers.get('content-type') || '';
    if (/mpegurl/i.test(ct) || u.pathname.endsWith('.m3u8')) {
      const base = u.href, wrap = x => self.origin + self.pathname + '?u=' + encodeURIComponent(new URL(x, base).href);
      const txt = (await r.text()).split('\n').map(l => {
        l = l.trim(); if (!l) return l;
        if (l.startsWith('#')) return l.replace(/URI="([^"]+)"/g, (_, x) => 'URI="' + wrap(x) + '"');
        return wrap(l);
      }).join('\n');
      return new Response(txt, { headers: { ...CORS, 'content-type': 'application/vnd.apple.mpegurl' } });
    }
    const h = new Headers(CORS); ['content-type', 'content-length', 'content-range', 'accept-ranges'].forEach(k => r.headers.get(k) && h.set(k, r.headers.get(k)));
    return new Response(r.body, { status: r.status, headers: h });
  }
};
