"""Bloque ejecutivo "Qué cambió" al final de Resumen > Vista general.
Uso: python3 herramientas/que_cambio.py index.html  (lee registro_cambios.json, el primero es el vigente).
Ejecutar al final, después de fechas_pagina.py, para que no reescriba las fechas del registro."""
import json, re, sys, html, pathlib

P = pathlib.Path(sys.argv[1])
LOG = json.loads((P.parent / 'registro_cambios.json').read_text())
h = html.escape

CSS = """<style id="qc-css">
.qc{margin:28px 0 6px;background:#fff;border:1px solid #E3E7EE;border-radius:16px;overflow:hidden;color:#111827}
.qc-hd{background:#104990;color:#fff;padding:14px 20px;border-bottom:4px solid #FCC200}
.qc-hd .qc-t{font-size:18px;font-weight:700}.qc-hd p{margin:2px 0 0;font-size:12.5px;color:#DBE7F7}
.qc-bd{padding:16px 20px 18px}.qc-res{margin:0 0 14px;font-size:15px;line-height:1.45}
.qc-kp{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.qc-k{border:1px solid #E3E7EE;border-radius:12px;padding:10px 12px}.qc-k span{display:block;font-size:12px;color:#6B7280}
.qc-k b{font-size:26px;line-height:1.2;color:#104990}.qc-k small{display:block;font-size:12px;color:#6B7280}
.qc-d{display:inline-block;margin-left:8px;padding:2px 8px;border-radius:999px;font-size:12px;font-weight:700;vertical-align:4px;background:#DCFCE7;color:#166534}
.qc-d.no{background:#FEE2E2;color:#991B1B}.qc-d.eq{background:#F1F5F9;color:#475569}
.qc h3{margin:18px 0 8px;font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:#475569}
.qc-2{display:grid;grid-template-columns:1fr 1fr;gap:0 26px}
.qc-mv{display:flex;gap:12px;align-items:flex-start;padding:8px 0;border-bottom:1px solid #EEF1F6}
.qc-mv i{font-style:normal;font-weight:800;min-width:40px;text-align:center;border-radius:10px;padding:5px 0;background:#EEF3FA;color:#104990}
.qc-mv i.ok{background:#DCFCE7;color:#166534}.qc-mv i.no{background:#FEE2E2;color:#991B1B}
.qc-mv div{font-size:13.5px;line-height:1.4}.qc-mv small{display:block;font-size:12px;color:#6B7280}
.qc-su{display:grid;grid-template-columns:110px 1fr 74px;gap:10px;align-items:center;padding:5px 0;font-size:13px}
.qc-bar{height:8px;border-radius:99px;background:#EEF1F6;overflow:hidden}.qc-bar i{display:block;height:100%;background:#104990}
.qc-su em{font-style:normal;text-align:right;font-weight:700;white-space:nowrap}.qc-su em u{text-decoration:none;color:#166534;font-size:12px;margin-left:5px}
.qc-pu{margin:16px 0 0;padding:10px 14px;border-radius:10px;background:#FFF8E1;font-size:13.5px}
.qc details{margin-top:12px}.qc summary{cursor:pointer;font-size:13px;font-weight:600;color:#104990}
@media(max-width:760px){.qc-kp{grid-template-columns:1fr 1fr}.qc-2{grid-template-columns:1fr}}
</style>"""

def delta(a, b, baja_es_buena=False):
    d = b - a
    if not d: return '<em class="qc-d eq">=</em>'
    mala = (d > 0) if baja_es_buena else (d < 0)
    return f'<em class="qc-d{" no" if mala else ""}">{"▲" if d > 0 else "▼"} {abs(d)}</em>'

def bloque(e):
    kp = ''.join(f'<div class="qc-k"><span>{h(t)}</span><b>{b}</b>{delta(a, b, inv)}<small>antes {a} · {h(n)}</small></div>'
                 for t, a, b, inv, n in e['indicadores'])
    mv = ''.join(f'<div class="qc-mv"><i class="{c}">{h(n)}</i><div><b>{h(t)}</b><small>{h(d)}</small></div></div>'
                 for n, c, t, d in e['movimientos'])
    su = ''.join(f'<div class="qc-su"><span>{h(s)}</span><div class="qc-bar"><i style="width:{min(100, round(100*b/m))}%"></i></div>'
                 f'<em>{b}/{m}' + (f'<u{" style=\"color:#991B1B\"" if b < a else ""}>{b-a:+d}</u>' if b != a else '') + '</em></div>' for s, a, b, m in e['sucursales'])
    return (f'<p class="qc-res">{h(e["resumen"])}</p><div class="qc-kp">{kp}</div>'
            f'<div class="qc-2"><div><h3>Movimientos</h3>{mv}</div><div><h3>Venta sobre meta por sucursal</h3>{su}</div></div>'
            f'<p class="qc-pu"><b>Cuadratura:</b> {h(e["cuadratura"])}</p>')

e = LOG[0]
ant = ''.join(f'<details><summary>{h(x["desde"])} → {h(x["hasta"])}</summary>{bloque(x)}</details>' for x in LOG[1:])
sec = (f'<!--qc-ini--><div class="qc" id="quecambio">{CSS}<div class="qc-hd"><div class="qc-t">Qué cambió</div>'
       f'<p>Desde el {h(e["desde"])} hasta el {h(e["hasta"])}</p></div><div class="qc-bd">{bloque(e)}'
       + (f'<h3>Actualizaciones anteriores</h3>{ant}' if ant else '') + '</div></div><!--qc-fin-->')

s = P.read_text()
# quita la pestaña antigua y cualquier bloque previo
s = re.sub(r'<button class="pu-grp" data-grp="g-cam">[^<]*</button>', '', s)
s = re.sub(r'<button class="pu-tab" data-tab="cambios"[^>]*>[^<]*</button>', '', s)
if '<section class="pu-sec" id="cambios"' in s:
    a = s.index('<section class="pu-sec" id="cambios"'); b = s.index('</section>', a) + 10; s = s[:a] + s[b:]
s = re.sub(r'<!--qc-ini-->.*?<!--qc-fin-->', '', s, flags=re.S)
a = s.index('<section class="pu-sec" id="resumen"')
b = s.rindex('</section>', a, s.index('<section class="pu-sec"', a + 10))
P.write_text(s[:b] + sec + s[b:])
