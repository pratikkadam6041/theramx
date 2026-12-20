"""Build an offline walkthrough from the out-of-fold replay."""
import csv,json
from pathlib import Path
from evidence import Record,reconcile
ROOT=Path(__file__).resolve().parent
def read(n):
    with (ROOT/(n+'.csv')).open() as f:return list(csv.DictReader(f))
flow=[float(x) for x in (ROOT/'flow.csv').read_text().splitlines()[1:]]
joined={}
for a,b in zip(read('decisions'),[r for r in read('five_channel_decisions') if r['scenario'] not in ('five_positions',) and not r['scenario'].startswith('tolerance_')],strict=True):
    assert a['test']==b['scenario'] and a['cycle']==b['cycle']
    if not a['pair']:continue
    i=int(a['cycle']);v=[float(a['T'+str(j)]) for j in range(1,5)]
    joined.setdefault(a['pair'],{})[a['test']]=[i,*v,flow[i-1],float(a['display_C']),int(a['review']),int(b['review']),b['localized'],int(a['truth'])]
assert len(joined)==960
for p,d in joined.items():
    assert len({d[k][6] for k in ['pair_physical','pair_probe','pair_record']})==1
    assert len({d[k][6] for k in ['pair_full','pair_masked']})==1
    assert d['pair_probe'][7]==-1 and d['pair_probe'][8]==0
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>BoilerCheck · Measured replay</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1040px;padding:28px 20px;color:#102d3e;background:#f5f7f5;font:17px/1.45 system-ui}header{font-size:13px;letter-spacing:.14em;color:#006354;font-weight:750}h1{font-size:clamp(30px,5vw,48px);letter-spacing:-.04em;line-height:1.12;margin:14px 0}h2{margin:0;font-size:21px}section{border:1px solid #d2deda;padding:19px;border-radius:14px;background:white;margin:16px 0}select,input{padding:9px;max-width:100%;font:inherit;border-radius:6px;border:1px solid #92a8b1}button{background:#006354;color:white;cursor:pointer;border:0;font:inherit;border-radius:8px;padding:9px 14px}main{display:grid;grid-template-columns:1fr 1fr;gap:14px}aside{padding:16px;border-radius:12px;background:#e1eeeb}strong{display:block;font-size:24px}small,footer{font-size:14px;color:#385363}table{border-collapse:collapse;width:100%;text-align:right;font-size:16px}td,th{padding:10px 6px;border-bottom:1px solid #d2deda}tr td:first-child,th:first-child{text-align:left}.banner{padding:18px;background:#153649;color:white;border-radius:10px;margin-top:14px}#revealed{background:#ffefc8;padding:14px;border-radius:10px} @media(max-width:650px){main{grid-template-columns:1fr}}
</style><header>BOILERCHECK &nbsp; / &nbsp; OFFLINE REPLAY &nbsp; / &nbsp; HYDRAULIC COOLER</header>
<h1>Same display. What actually changed?</h1>
<p>Each pair comes from two measured UCI cycles with matching valve, pump and accumulator settings. Select a scenario to replay a measured or modified record. The first three share one display value.</p>
<label>Pair <input id="pair" type="number" min="1" max="960" value="1"></label>
<select id="case" aria-label="Replay scenario"><option value="pair_physical">A · Reduced cooling, measured</option><option value="pair_probe">B · Full cooling, simulated probe error</option><option value="pair_record">C · Full cooling, simulated reporting difference</option><option value="pair_masked">D · Reduced cooling, normal-looking display</option><option value="pair_full">E · Full cooling, measured</option></select>
<div class="banner">Reported temperature difference<strong id="screen"></strong></div>
<section><h2>Check the local evidence</h2><p id="line"></p><main><aside>Four temperatures only<strong id="four"></strong></aside><aside>Temperatures plus flow<strong id="five"></strong><span id="source"></span></aside></main>
<p id="conclusion"></p><button id="reveal">Show data origin</button><p id="revealed" hidden></p></section>
<section><h2>Where caution helps and where it costs</h2>
<p>Each row reports a replay on measured cycles with artificial offsets. Cases reuse the same rig.</p><div style="overflow:auto"><table><tr><th>Test and method</th><th>Correct</th><th>Wrong</th><th>Defer</th></tr>
<tr><td>One channel · closest trimmed match</td><td>7,245</td><td>0</td><td>0</td></tr>
<tr><td>One channel · strict review</td><td>7,056</td><td>0</td><td>189</td></tr>
<tr><td>Two probes · closest trimmed match</td><td>1,121</td><td>328</td><td>0</td></tr>
<tr><td>Two probes · strict review</td><td>70</td><td>21</td><td>1,358</td></tr></table></div><p>One-channel tests include a common temperature shift and small noise. Two-probe tests exceed the model assumption. Correct counts refer to cooler class. Channel localisation is a separate test.</p></section>
<footer>Cycle means adapted from Helwig, Pignanelli &amp; Schütze, <a href="https://doi.org/10.24432/C5CW21">UCI Condition Monitoring of Hydraulic Systems</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. The displayed difference and reporting scenarios are constructed for this demo. No boiler data or cyber incidents. See REPORT.md for validation and limitations.</footer>
<script>
const rows=VALUES,$=i=>document.getElementById(i),label=x=>x===-1?'Inconclusive':x===1?'Reduced cooling':'Full cooling';
function update(){
 const n=Math.min(960,Math.max(1,Math.round(+$('pair').value)||1)),r=rows[n-1][$('case').value];
 $('screen').textContent=r[6].toFixed(3)+' °C';
 $('line').textContent='Temperatures · '+r.slice(1,5).map(x=>x.toFixed(2)).join(' / ')+' °C. Flow · '+r[5].toFixed(3)+' L/min.';
 $('four').textContent=label(r[7]);$('five').textContent=label(r[8]);
 $('source').textContent='Channel to exclude · '+r[9];
 const gap=r[6]-(r[3]-r[4]);
 $('conclusion').textContent=Math.abs(gap)>.1?'Local and displayed temperature differences disagree by '+Math.abs(gap).toFixed(3)+' °C. Check reporting records and approved work. Intent remains unknown.':'The displayed and local differences agree. This does not independently verify a sensor.';
 $('revealed').hidden=true;
 $('revealed').textContent='Measured cycle '+r[0]+' · recorded cooler class '+label(r[10])+'. '+({pair_physical:'Unaltered channels.',pair_full:'Unaltered channels.',pair_probe:'Only TS4 was changed in the replay.',pair_record:'Only the display was replaced.',pair_masked:'Only the display was replaced.'})[$('case').value];
}
$('reveal').onclick=()=>{$('revealed').hidden=!$('revealed').hidden}; $('pair').oninput=update;$('case').onchange=update;update();
</script></html>"""
(ROOT/'replay.html').write_text(html.replace('VALUES',json.dumps(list(joined.values()),separators=(',',':'))),encoding='utf8')
