"""Regenerate the README chart with Python and matplotlib."""
import csv, json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
root=Path(__file__).resolve().parents[1]
a=json.loads((root/'analysis/analysis.json').read_text())
with (root/'analysis/units.csv').open() as f:rows=list(csv.DictReader(f))
assert len(rows)==40
bg='#10162c';fg='#f7f6ff';soft='#bec9e5';mint='#58e4c6';purple='#b19aff';grid='#323c58'
fig=plt.figure(figsize=(16,9),facecolor=bg)
def label(x,y,s,n=16,c=fg,b=False,ha='left'):
 fig.text(x,y,s,fontsize=n,color=c,weight='bold' if b else 'normal',va='center',ha=ha)
def rule(x,y,w,h=.0015,c=grid):
 fig.add_artist(Rectangle((x,y),w,h,facecolor=c,transform=fig.transFigure))
label(.05,.94,'SOS Studio',22,fg,True)
label(.195,.939,'Statistical Open System',16,soft)
label(.95,.94,'CARDIAC DATA   /   SOURCE AUDIT',14,mint,True,'right')
rule(.05,.886,.9)
label(.05,.814,'Can a model tell the two ECG datasets apart?',32,fg,True)
label(.05,.746,'60 recordings  →  40 participants  •  One mean per person  •  Five-fold cross-validation',17,soft)
label(.05,.644,'01    Participant measurements',18,fg,True)
label(.565,.644,'02    Balanced accuracy',18,fg,True)
rule(.525,.195,.001,.47)
ax=fig.add_axes([.111,.276,.38,.281],facecolor=bg)
for src,c,m in [('MIT-BIH',mint,'o'),('PTB',purple,'D')]:
 r=[v for v in rows if v['source']==src]
 ax.scatter([float(v['hr_mean']) for v in r],[float(v['spo2_mean']) for v in r],c=c,s=90,marker=m,edgecolors=bg,label=f'{src}  ({len(r)})',zorder=4)
ax.set(xlim=(45,130),ylim=(88,101),xticks=[50,70,90,110,130],yticks=[88,92,96,100])
ax.set_ylabel('Simulated SpO₂ (%)',color=soft,fontsize=14);ax.set_xlabel('Mean heart rate (bpm)',color=soft,fontsize=14,labelpad=6)
ax.tick_params(colors=soft,labelsize=13,length=0,pad=6)
ax.grid(color=grid);ax.set_axisbelow(True)
for sp in ax.spines.values():sp.set_visible(False)
ax.legend(loc='lower left',bbox_to_anchor=(-.05,.99),frameon=False,ncol=2,labelcolor=soft,fontsize=13,handletextpad=.25,borderaxespad=0)
for i,r in enumerate(a['scores']):
 y=.556-i*.146
 label(.565,y,['Heart rate alone','Heart rate + simulated SpO₂'][i],15)
 label(.95,y,f"{r['ba']:.1%}",21,[purple,mint][i],True,'right')
 rule(.565,y-.063,.385,.028)
 rule(.565,y-.063,.385*r['ba'],.028,[purple,mint][i])
 rule(.7575,y-.069,.0016,.041,fg)
label(.565,.293,'White tick = 50% baseline',13,soft)
label(.565,.232,'Prediction target: recording source',14,soft)
rule(.05,.168,.9)
label(.05,.11,'The fitted tree split only on simulated SpO₂.',21,mint,True)
label(.05,.055,'Audit the simulator before using its output to draw physiological conclusions.',16,fg)
fig.savefig(root/'docs/SOS_Visual_Abstract.png',dpi=135)
