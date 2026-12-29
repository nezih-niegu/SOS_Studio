from pathlib import Path
import json
P=Path(__file__).resolve().parent
a=json.loads((P/'analysis.json').read_text())
def pv(x):return f'{x:.6f}' if x<.001 else f'{x:.4f}'
names=['HR mean','HR spread','Simulated SpO₂']
def table(rows):
    out='<div class="scroll"><table><tr><th>Endpoint</th><th>Test</th><th>MIT-BIH</th><th>PTB</th><th>F (1, df₂)</th><th>p</th><th>Holm p</th><th>Decision</th></tr>'
    for i,r in enumerate(rows):
        out+=f"""<tr><td>{names[i]}</td><td>{'Brown–Forsythe' if i==1 else 'Welch'}</td><td>{r['mit']:.2f}</td><td>{r['ptb']:.2f}</td><td>{r['F']:.3f} (1, {r['df']:.2f})</td><td>{pv(r['p'])}</td><td><b>{pv(r['holm'])}</b></td><td>{'Reject' if r['holm']<.05 else 'Do not reject'}</td></tr>"""
    return out+'</table></div>'
def node(t,edge=''):
    txt=t.get('leaf') or f"SpO₂ ≤ {t['value']:.3f}%?"
    head=f'<div class="branch"><small>{edge}</small><div class="box">{txt}<br><small>{t["m"]} MIT · {t["p"]} PTB</small></div>'
    return head+('<div class="children">'+node(t['left'],'↙ Yes')+node(t['right'],'No ↘')+'</div>' if 'left' in t else '')+'</div>'
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SOS | Cardiac source audit</title>
<style>
*{box-sizing:border-box}body{background:#f3f6fa;color:#162841;font:15px/1.52 system-ui;margin:0}main{max-width:1060px;margin:auto;padding:3%}header,section{padding:clamp(14px,3vw,28px);border-radius:15px;background:white;margin-bottom:15px}header{background:#14253f;color:#fff}header b{color:#74ead6}h1,h2{line-height:1.2;margin:12px 0}h1{font-size:clamp(24px,4vw,38px)}h2{font-size:22px}b,a{color:#006e68}small{font-size:12px}p{margin:10px 0}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px;white-space:nowrap;font-variant-numeric:tabular-nums}td,th{padding:10px 7px;text-align:right;border-bottom:1px solid #e5ebf2}td:first-child,th:first-child{text-align:left}th{background:#eef3f7}.children{display:flex;gap:6px}.branch{flex:1;text-align:center;font-weight:600}.branch small{font-weight:400}.box{padding:10px 3px;background:#ebefff;border-radius:9px;max-width:210px;margin:3px auto 8px}.children .children .box{background:#d7f3e9}.tree{min-width:500px}aside{border-left:4px solid #087e73;background:#edf9f6;padding:14px;margin:14px 0}input{width:100%;accent-color:#006e68}summary{cursor:pointer;font-weight:600} @media print{section,header{break-inside:avoid;color:black}table{font-size:11px}main{padding:0}}
</style><main><header><b>SOS　 /　 SOURCE AUDIT　 •　 60 RECORDINGS　 /　 40 PARTICIPANTS</b>
<h1>Can the inputs reveal where a recording came from?</h1>
<p>Yes, in this sample. A tree using simulated oxygen saturation can distinguish the two sources. Exclude simulated SpO₂ from physiological claims and keep it as a simulation control. Evaluate heart rate separately.</p></header>
<section><b>01　/　 STUDY DESIGN</b><h2>One participant, one vote</h2>
<p>We averaged each person’s recordings before testing. MIT-BIH contributes 29 people because records 201 and 202 belong to the <a href="https://physionet.org/content/mitdb/1.0.0/mitdbdir/">same person</a>. PTB contributes 11 patient prefixes with 1–5 records each. We assume different IDs represent independent people after that correction.</p>
<p>Source is a two-level observational factor. Each null states equality between sources for the listed measure. Each alternative is two-sided. We control family-wise error at 0.05 across the three exploratory tests using Holm adjustment. Looking at the plots first makes independent confirmation necessary.</p></section>
<section><b>02　/　 ONE-WAY ANALYSIS</b><h2>Which differences withstand adjustment?</h2>"""+table(a['primary'])+"""
<p>Welch ANOVA allows unequal group variances and sample sizes. With two groups its F equals the squared Welch t statistic. There is only one contrast per endpoint, so no pairwise post-hoc test is needed. The intervals below are individual 95% intervals for PTB minus MIT-BIH.</p>
<p><b>Mean heart rate.</b> +2.59 bpm (−4.64 to +9.82). This sample leaves both directions plausible. It does not establish equivalence.</p>
<p><b>Heart-rate dispersion.</b> The Brown–Forsythe test applies one-way ANOVA to absolute deviations from each group median. The table reports mean absolute deviations in bpm. The participant-level SDs are 17.25 and 5.22 bpm. This measures between-person spread, distinct from beat-to-beat HRV.</p>
<p><b>Simulated SpO₂.</b> −3.32 percentage points (−4.57 to −2.07). This source difference concerns generated data only.</p>
<details><summary>Assumptions and diagnostics</summary><p>Shapiro–Wilk p values for MIT-BIH and PTB were 0.286 and 0.790 for HR, and 0.180 and 0.066 for simulated SpO₂. At n = 11 the diagnostics have limited power. Welch was used regardless. ID averaging can reduce variability more in the group with more repeats. Selection, measurement and simulation differences prevent causal interpretation.</p></details></section>
<section><b>03　/　 SENSITIVITY CHECK</b><h2>Does averaging drive the result?</h2><p>We repeated all tests using only the lexicographically first recording ID for each person. This gives each participant the same number of recordings. It is one deterministic check, not an independent replication.</p>"""+table(a['single'])+"""
<aside>HR spread remains larger in MIT-BIH, but its adjusted p rises to 0.0755. Treat that difference as tentative. The simulated oxygen difference persists.</aside></section>
<section><b>04　/　 CLASSIFICATION TREE</b><h2>Where does the source signal come from?</h2>
<p>The full-data tree had access to participant mean HR and simulated SpO₂. It selected only simulated SpO₂. Counts show training participants at each node. Thresholds are rounded and have no clinical meaning.</p><div class="scroll"><div class="tree">"""+node(a['tree'])+"""</div></div>
<p>Both children on each side predict the same source. The displayed tree therefore makes the same classifications as a single split at 92.487%. The extra nodes describe subgroup composition.</p>
<h2>Predictions for held-out participants</h2>
<div class="scroll"><table><tr><th>Inputs</th><th>MIT correct</th><th>PTB correct</th><th>Balanced accuracy</th><th>Split sensitivity*</th></tr>"""
for s in a['scores']:
    html+=f"""<tr><td>{'HR only' if s['name']=='HR' else 'HR + simulated SpO₂'}</td><td>{s['tn']}/29</td><td>{s['tp']}/11</td><td>{100*s['ba']:.1f}%</td><td>{100*s['span'][0]:.1f}–{100*s['span'][1]:.1f}%</td></tr>"""
html+="""</table></div><p>Balanced accuracy averages the two source-specific correct rates. Each prediction came from a different training fold than the participant being predicted. The 50% baseline corresponds to always predicting one source.</p>
<p>For the two-input tree, the one-sided permutation test against exchangeable source labels gave <b>p = 0.002</b> (999 permutations, refitting each time). This separate exploratory test does not test the difference between the trees. The comparison suggests a source signature, without establishing why it exists.</p>
<small>*5th–95th percentiles over 100 fold assignments, not a confidence interval. Five stratified folds, seed 42 for the main split, Gini criterion, balanced class weights, depth ≤ 2, minimum leaf size 5. Both inputs entered without significance screening. No external validation. Primary class labels, derived flags and record IDs were excluded.</small></section>
<section><b>05　/　 DECISION UNDER UNCERTAINTY</b><h2>What if source metadata were missing?</h2>
<p>Use known source metadata whenever available. This hypothetical exercise compares two actions for a future batch with the same mix as this sample. Assume manual verification resolves every case, and a wrong assignment costs one loss unit. The cost ratio below is adjustable.</p>
<label for="cost">Verification cost per person as a percentage of one error <b id="ratio">15%</b></label>
<input type="range" id="cost" min="0" max="50" value="15" step="0.5">
<div class="children"><div class="branch"><div class="box">Verify all<br><small>40 checks · 0 assumed errors</small></div><b id="manual">6 loss units</b></div><div class="branch"><div class="box">Assign by tree<br><small>35 correct · 5 wrong</small></div><b>5 loss units</b></div></div>
<aside id="action">The tree has lower estimated loss at this assumed cost.</aside>
<p>Break-even cost = 5/40 = 12.5% of the cost of a mistake. This is a plug-in estimate using held-out errors under symmetric loss. A different source mix, unequal error costs or imperfect verification would change the result. It is not a recommendation to replace missing metadata automatically.</p></section>
<section><b>06　/　 RESEARCH DECISION</b><h2>Keep the simulator separate from clinical evaluation</h2>
<p>Audit the SpO₂ generator across random seeds and sources. For the next study, obtain independent measured oxygen readings and adjudicated outcomes. Split by participant and evaluate on an external cohort. Do not use the source classifier for diagnosis.</p>
<small>Fixed SOS cardiac snapshot · <a href="https://github.com/JesusWor/HealtHeartPredictionSystem">Project and data provenance</a> · Reproducibility files in the analysis folder.</small></section></main>
<script>const c=document.getElementById('cost');c.oninput=()=>{const v=Number(c.value);document.getElementById('ratio').textContent=v+'%';document.getElementById('manual').textContent=(v*.4).toFixed(1)+' loss units';document.getElementById('action').textContent=v===12.5?'The two actions have the same estimated loss.':(v<12.5?'Manual verification':'The tree')+' has lower estimated loss at this assumed cost.'}</script></html>"""
(P.parent/'SOS_Decision.html').write_text(html,encoding='utf8')
