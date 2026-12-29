from pathlib import Path
import numpy as np, pandas as pd, scipy.stats as st, json,hashlib
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import confusion_matrix
P=Path(__file__).resolve().parent
src=P.parent/'data/cardiac_dataset_classified.csv'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='7b753764734613e1b81bf3fe45022bc2ddee8f7571757972480b7d10fdb2506a'
d=pd.read_csv(src)
d['unit']=d.record_id.str.split('_').str[0].replace({'202':'201'})
cols=['hr_mean','spo2_mean']
groups=d.sort_values('record_id').groupby(['source','unit'])
g=groups[cols].mean()
assert len(g)==40
g.assign(recordings=groups.size()).to_csv(P/'units.csv')
def tests(g):
    out=[]
    for col in cols:
        a,b=[v[col].values for _,v in g.groupby(level=0)]
        t=st.ttest_ind(b,a,equal_var=False)
        na,nb=len(a),len(b)
        va,vb=a.var(ddof=1)/na,b.var(ddof=1)/nb
        delta=b.mean()-a.mean()
        F=delta**2/(va+vb)
        df=(va+vb)**2/(va**2/(na-1)+vb**2/(nb-1))
        p=st.f.sf(F,1,df)
        assert np.isclose(t.pvalue,p,atol=1e-14) and np.isclose(t.df,df)
        out.append(dict(test=col,mit=a.mean(),ptb=b.mean(),sd_mit=a.std(ddof=1),sd_ptb=b.std(ddof=1),delta=delta,low=t.confidence_interval().low,high=t.confidence_interval().high,F=F,df=df,p=p,normal_a=st.shapiro(a).pvalue,normal_b=st.shapiro(b).pvalue))
        if col==cols[0]:
            f,p=st.levene(a,b,center='median')
            x,y=abs(a-np.median(a)),abs(b-np.median(b))
            assert np.isclose(f,st.f_oneway(x,y).statistic)
            out.append(dict(test='HR dispersion',mit=x.mean(),ptb=y.mean(),delta=y.mean()-x.mean(),F=f,df=na+nb-2,p=p))
    order=np.argsort([r['p'] for r in out]);mx=0
    for k,i in enumerate(order):
        mx=max(mx,min(1,(3-k)*out[i]['p']));out[i]['holm']=mx
    return out
primary=tests(g);single=tests(groups[cols].first())
for name,rows in [('primary',primary),('single',single)]:
    pd.DataFrame(rows).to_csv(P/(name+'.csv'),index=False)
    print(name,[(r['test'],r['F'],r['holm']) for r in rows],flush=True)
X=g.values
Y=(g.index.get_level_values(0)=='PTB').astype(int)
def model(x,y):
    return DecisionTreeClassifier(max_depth=2,min_samples_leaf=5,class_weight='balanced',random_state=42).fit(x,y)
def cv(x,y,seed=42):
    pred=np.zeros_like(y)
    for tr,te in StratifiedKFold(5,shuffle=True,random_state=seed).split(x,y):
        pred[te]=model(x[tr],y[tr]).predict(x[te])
    return sum((pred[y==i]==i).mean() for i in (0,1))/2,pred
scores=[];preds=g.copy()
for name,x in [('HR',X[:,:1]),('Both',X)]:
    ba,pred=cv(x,Y)
    preds[name]=np.where(pred,'PTB','MIT-BIH')
    tn,fp,fn,tp=confusion_matrix(Y,pred).ravel()
    repeats=[cv(x,Y,j)[0] for j in range(100)]
    scores.append(dict(name=name,tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp),ba=ba,span=list(np.percentile(repeats,[5,95])),median=np.median(repeats)))
preds.to_csv(P/'out_of_fold.csv')
rng=np.random.default_rng(682)
null=[cv(X,rng.permutation(Y))[0] for i in range(999)]
p=(1+sum(v>=ba-1e-12 for v in null))/1000
t=model(X,Y)
def tree(i,mask):
    j=t.tree_.feature[i];v=t.tree_.threshold[i]
    node=dict(m=int(sum(Y[mask]==0)),p=int(sum(Y[mask]==1)))
    if j>=0:
        left=X[:,j]<=v
        node.update(split=cols[j],value=v,left=tree(t.tree_.children_left[i],mask&left),right=tree(t.tree_.children_right[i],mask&~left))
    else:node['leaf']='PTB' if t.tree_.value[i].argmax() else 'MIT-BIH'
    return node
obj=dict(primary=primary,single=single,scores=scores,perm=p,tree=tree(0,np.ones(len(Y),bool)))
(P/'analysis.json').write_text(json.dumps(obj,indent=2))
print(scores,p,obj['tree'])
