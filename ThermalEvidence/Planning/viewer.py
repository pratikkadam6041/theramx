from pathlib import Path
import csv,json
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'plans.csv').read_text().splitlines()))
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ThermalEvidence | Commissioning comparison</title>
<style>
*{box-sizing:border-box}body{max-width:1080px;margin:auto;padding:32px 20px;background:#f4f6f7;color:#102f43;font:17px/1.5 system-ui}header,.label{font-size:13px;color:#00675d;font-weight:700;text-transform:uppercase;letter-spacing:.1em}h1{font-size:clamp(29px,4.5vw,49px);line-height:1.08;letter-spacing:-.035em;margin:14px 0}section{border-radius:15px;background:white;border:1px solid #dae3e7;padding:19px;margin:14px 0}main{display:grid;grid-template-columns:1fr 1fr;gap:15px}select{font:inherit;background:white;max-width:100%;border:1px solid #7992a1;border-radius:7px;padding:9px}label{display:inline-block;margin:4px 10px 0 0}h2{margin:6px 0 10px;line-height:1.2}.box{margin:6px 0;padding:8px 13px;border-radius:7px;background:#edf4f7;display:flex;justify-content:space-between;gap:6px}.box b{color:#005d55}.fail{color:#aa4724}.ok{color:#076458}footer{font-size:14px;color:#426274}a{color:#00675d}#advice{padding:16px 18px;background:#102f43;color:white;border-radius:12px} @media(max-width:660px){main{grid-template-columns:1fr;gap:0}}
</style>
<header>ThermalEvidence · Simulated commissioning study</header>
<h1>Five measurements. Which can share a recorder?</h1>
<p>Compare two ways of recording the same cooler data. Each layout must distinguish full from reduced cooling if one recorder is unreliable. The test covers the reference library only.</p>
<label>Shared measurements<br><select id="pair"></select></label>
<label>Available capacity<br><select id="mode"><option value="spare slot">Spare inputs</option><option value="no spare slot">New recorder only</option><option value="unequal effort">Different move costs</option></select></label>
<label>Temperature tolerance<br><select id="tol"><option>±0.10 °C</option><option>±0.15 °C</option></select></label>
<main><section><div class="label">Starting layout</div><div id="start"></div></section><section><div class="label">Lowest effort option</div><div id="end"></div></section></main>
<div id="advice"></div>
<section><b>What the result means</b><p>At ±0.10 °C, seven of 52 possible groupings passed in all four folds. Six of ten layouts with a single shared pair failed. All six could be fixed in this model by one reassignment to an existing spare input.</p><p id="basis"></p>
<a href="../replay.html">Compare the local measurements and display in the replay →</a></section>
<footer>One public hydraulic rig. Hypothetical recording dependencies. Flow tolerance ±0.10 L/min. Illustrative effort units only. No connection to a control system. A result here cannot authorise work or certify an installation. <a href="https://doi.org/10.24432/C5CW21">UCI data</a> · <a href="../REPORT.md">Study limits</a></footer>
<script>
const rows=DATA,$=id=>document.getElementById(id);
for(let pair of new Set(rows.map(r=>r.pair)))$('pair').add(new Option(pair.replace('+',' + '),pair));
$('pair').value='TS1+TS4';
function diagram(layout,ok){return '<h2 class="'+(ok?'ok':'fail')+'">'+(ok?'Separated':'Ambiguity possible')+'</h2>'+layout.split(' / ').map((x,i)=>'<div class="box">Recorder '+(i+1)+'<b>'+x.replace('+',' + ')+'</b></div>').join('')}
function render(){
 const r=rows.find(r=>r.pair===$('pair').value&&r.policy===$('mode').value),wide=$('tol').selectedIndex===1;
 $('start').innerHTML=diagram(r.before,r.passed==='True'&&!wide);
 $('end').innerHTML=wide?'<h2 class="fail">No passing layout</h2>None of the 52 groupings meets this tolerance. The model needs better evidence.':diagram(r.after,true);
 $('advice').textContent=wide?'Do not assume that adding another recorder fixes this case. The measurements themselves can overlap.':(r.moves==='0'?'Keep this arrangement.':'Model choice · '+r.action+'.')+' Effort units · '+r.effort+' | Additional recorders · '+r.new_recorders;
 $('basis').textContent=(r.policy==='unequal effort'?'Move costs for TS1, TS2, TS3, TS4 and FS2 are 2, 4, 3, 1 and 5 units respectively.':'Each move costs one effort unit.')+' A new recorder adds four units when available. Costs exclude plant-specific installation and downtime. Recorder numbers are local to each diagram.';
}
for(const i of ['pair','mode','tol'])$(i).onchange=render;render()
</script></html>"""
(root/'comparison.html').write_text(html.replace('DATA',json.dumps(rows)),encoding='utf8')
