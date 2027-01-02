#!/usr/bin/env python3
"""Arma el index.html publicado a partir del index.html actual del repositorio.

Uso:
  python3 herramientas/publicar.py [--datos DIR] [--html INDEX.html --js V2.js]

--datos DIR : carpeta con archivos <dataset>.json ({"rows":[...]} o lista). Reemplaza
              esos datasets dentro de window.__DATA; el resto queda como estaba.
--html/--js : código actual del panel (files/index.html y files/v2.js del artefacto).
              Si se dan, reemplazan el cuerpo de la página (v2.js queda incrustado).
Incluye d3.min.js (librería de gráficos, en el repositorio). Los indicadores calculados (zona, nps_zona, etc.) se recalculan solos en el navegador.
"""
import argparse, json, os, re, datetime, sys
ap = argparse.ArgumentParser(); ap.add_argument('--datos'); ap.add_argument('--html'); ap.add_argument('--js'); ap.add_argument('--salida', default='index.html')
a = ap.parse_args()
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
s = open(base, encoding='utf-8').read()
i = s.index('window.__DATA=') + len('window.__DATA=')
D, end = json.JSONDecoder().raw_decode(s, i)
head, rest = s[:i], s[end:]
cambiados = []
if a.datos:
    for f in sorted(os.listdir(a.datos)):
        if not f.endswith('.json'): continue
        j = json.load(open(os.path.join(a.datos, f), encoding='utf-8'))
        rows = j if isinstance(j, list) else j.get('rows')
        if not isinstance(rows, list): print('omitido', f, file=sys.stderr); continue
        D[f[:-5]] = rows; cambiados.append(f[:-5])
esc = lambda t: re.sub(r'</script', r'<\\/script', t, flags=re.I)
k = rest.index('</head><body>') + len('</head><body>')
shim_end, body = rest[:k], rest[k:]
if a.html and a.js:
    html = open(a.html, encoding='utf-8').read(); js = open(a.js, encoding='utf-8').read()
    html = re.sub(r'<script\s+src=["\']v2\.js["\']\s*></script>', lambda m: '<script>' + esc(js) + '</script>', html, count=1, flags=re.I)
    body = '<p style="font-size:12px;color:#6B7280;margin:0 0 8px">Versión publicada el X</p>' + html + '</body></html>'
ahora = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)).strftime('%d-%m-%Y, %H:%M')
body = re.sub(r'Versión publicada el [^<]*', 'Versión publicada el ' + ahora, body, count=1)
if 'src="d3.min.js"' not in head:
    head = head.replace('<script>window.__DATA=', '<script src="d3.min.js"></script><script>window.__DATA=', 1)
FIX = '<script id="redibujo">(function(){var t;function redibuja(){clearTimeout(t);t=setTimeout(function(){document.dispatchEvent(new Event(\'DOMContentLoaded\'))},60)}var anchos=new WeakMap();function vigila(){if(!window.ResizeObserver)return;var ro=new ResizeObserver(function(es){var cambio=false;es.forEach(function(e){var w=Math.round(e.contentRect.width),a=anchos.get(e.target);anchos.set(e.target,w);if(w>0&&w!==a)cambio=true});if(cambio)redibuja()});document.querySelectorAll(\'.pu-sec\').forEach(function(s){ro.observe(s)})}document.addEventListener(\'DOMContentLoaded\',vigila,{once:true});document.addEventListener(\'click\',function(e){if(e.target.closest&&e.target.closest(\'[data-tab],[data-grp],summary\'))redibuja()});window.addEventListener(\'resize\',redibuja)})();</script>'
if 'id="redibujo"' not in shim_end:
    shim_end = shim_end.replace('</head><body>', FIX + '</head><body>', 1)
SHIMFIX_A = "const n=el.dataset.draw,fn=draws[n];try{if(fn)fn(el);"
SHIMFIX_B = "const n=el.dataset.draw,fn=draws[n];try{if(fn&&typeof fn==='object'){el.__st=el.__st||(fn.mount?fn.mount(el)||{}:{});if(fn.update)fn.update(el,el.__st)}else if(fn)fn(el);"
if SHIMFIX_A in head and SHIMFIX_B not in head: head = head.replace(SHIMFIX_A, SHIMFIX_B, 1)
if SHIMFIX_A in shim_end and SHIMFIX_B not in shim_end: shim_end = shim_end.replace(SHIMFIX_A, SHIMFIX_B, 1)
out = head + esc(json.dumps(D, ensure_ascii=False, separators=(',', ':'))) + shim_end + body
open(a.salida, 'w', encoding='utf-8').write(out)
print('listo', a.salida, len(out), 'bytes · datasets actualizados:', ', '.join(cambiados) or 'ninguno', '· código:', 'nuevo' if a.html else 'sin cambios')
