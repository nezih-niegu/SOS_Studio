"""Small dependency-free SVG backend for SOS."""
from collections import Counter
from html import escape
import math,re

def need(ok,msg):
    if not ok: raise ValueError(msg)

def draw(block,rows,numeric):
    lines=[x.strip() for x in block.strip().split(';')]
    need(lines.pop(0).lower()=='proc sgplot data=cardiac' and lines.pop()=='','Use PROC SGPLOT DATA=cardiac; ...; RUN;')
    title=xl=yl=cmd=''
    for line in lines:
        m=re.fullmatch(r"""(title|xaxis label|yaxis label)\s*=?\s*(['"])(.{1,64})\2""",line,re.I)
        if m:
            key=m[1].lower()
            if key=='title':title=m[3]
            elif key.startswith('x'):xl=m[3]
            else:yl=m[3]
        else:
            need(not cmd,'Use one plot per procedure and supported axis labels.')
            cmd=re.sub(r'\s*=\s*','=',line.lower())
    m=re.fullmatch(r'(histogram|vbar|vbox) (\w+)(?:\s*/\s*(.+))?',cmd)
    pair=re.fullmatch(r'(scatter|series) x=(\w+) y=(\w+)(?:\s*/\s*group=(\w+))?',cmd)
    need(m or pair,'Try HISTOGRAM, VBAR, VBOX, SCATTER or SERIES. Check plot options.')
    palette=['#5046d5','#008675','#c45723','#a3348a','#1767ad','#795534']
    ink='#243453'
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 460" width="800" height="460" font-family="Arial,sans-serif"><rect width="800" height="460" fill="white"/>']
    def label(x,y,t,size=14,align='middle',extra=''):
        out.append(f'<text x="{x}" y="{y}" fill="{ink}" font-size="{size}" text-anchor="{align}" {extra}>{escape(str(t))}</text>')
    def line(x,y,u,v,c=ink,w=1):
        out.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{c}" stroke-width="{w}"/>')
    def rect(x,y,w,h,c,tip):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"><title>{escape(tip)}</title></rect>')
    def bounds(values):
        a,b=min(values),max(values)
        pad=(b-a)*.08 or 1
        return a-pad,b+pad
    def groups(k):
        need(k in ('source','problema_principal','severidad_maxima','sexo','num_problemas'),'Unsupported grouping variable')
        return sorted(set(r[k] for r in rows))
    bars=[];cats=[];legend=[];boxes=[]
    if m:
        kind,k,opt=m.groups()
        need(k in numeric or kind=='vbar','Expected numeric variable')
        xl=xl or k
        if kind=='vbar':
            need(opt in (None,'stat=freq'),'Only frequency bars supported')
            counts=Counter(r[k] for r in rows) if k in rows[0] else {}
            need(0<len(counts)<=10,'Use a column with up to ten levels')
            cats=sorted(counts)
            bars=[counts[c] for c in cats]
        elif kind=='histogram':
            need(not opt or re.fullmatch(r'scale=count(?: binwidth=[0-9.]+)?',opt),'Use / scale=count binwidth=10 or omit options')
            vals=[float(r[k]) for r in rows]
            width=float(opt.split('=')[-1]) if opt and 'binwidth' in opt else (max(vals)-min(vals))/8 or 1
            need(1e-6<=width<=1e6,'Invalid bin width')
            start=math.floor(min(vals)/width)*width
            n=math.floor((max(vals)-start)/width)+1
            need(n<=80,'Increase binwidth to display at most 80 bins')
            bars=[0]*n
            for v in vals:bars[math.floor((v-start)/width)]+=1
            if not opt:
                bars=[100*b/len(vals) for b in bars];yl=yl or 'Percent'
            lo,hi=start,start+n*width
        else:
            need(opt and re.fullmatch('category=\\w+',opt),'Use / category=source')
            g=opt.split('=')[1];cats=groups(g);xl=k if xl==k else xl
            if xl==k:xl=g
            yl=yl or k
            for c in cats:
                vals=sorted(float(r[k]) for r in rows if r[g]==c)
                def q(p):
                    t=p*(len(vals)-1);i=int(t)
                    return vals[i]+(t-i)*(vals[min(i+1,len(vals)-1)]-vals[i])
                a,b,d=q(.25),q(.5),q(.75)
                central=[v for v in vals if a-1.5*(d-a)<=v<=d+1.5*(d-a)]
                boxes.append((min(central),a,b,d,max(central),[v for v in vals if v not in central]))
            low,high=bounds([float(r[k]) for r in rows])
        if bars:
            low,high=0,max(bars)*1.12;yl=yl or 'Recordings'
    else:
        kind,k,j,g=pair.groups()
        need(k in numeric and j in numeric,'X and Y must be numeric')
        legend=groups(g) if g else []
        xl=xl or k;yl=yl or j
        lo,hi=bounds([float(r[k]) for r in rows]);low,high=bounds([float(r[j]) for r in rows])
    title=title or kind.title()+' · '+k
    label(38,35,title,20,'start','font-weight="bold"')
    for i,c in enumerate(legend):
        rect(90+i*115,53,11,11,palette[i],c);label(106+i*115,64,c,13,'start')
    def ticks(a,b):
        unit=10**math.floor(math.log10((b-a)/5))
        step=next(x*unit for x in (1,2,2.5,5,10) if x*unit>=(b-a)/5)
        return [i*step for i in range(math.ceil(a/step),math.floor(b/step)+1)]
    def Y(v):return 366-280*(v-low)/(high-low)
    def X(v):return 90+672*(v-lo)/(hi-lo)
    for v in ticks(low,high):
        y=Y(v)
        line(90,y,762,y,'#dfe5ef');label(80,y+4,f'{v:.4g}',13,'end')
    if not cats:
        marks=[lo+i*width for i in range(len(bars)+1)] if bars and len(bars)<=12 else ticks(lo,hi)
        for t in marks:label(X(t),389,f'{t:.4g}',13)
    label(425,419,xl);label(0,0,yl,14,'middle','transform="translate(22 226) rotate(-90)"')
    for i,c in enumerate(cats):label(90+672*(i+.5)/len(cats),389,c,13)
    for i,v in enumerate(bars):
        w=672/len(bars);gap=w*.17 if cats else 1
        caption=cats[i] if cats else f'[{start+i*width:g}, {start+(i+1)*width:g})'
        rect(90+i*w+gap,Y(v),w-2*gap,366-Y(v),palette[0],f'{caption}: {v:.4g}')
        if len(bars)<=15:label(90+w*(i+.5),Y(v)-6,f'{v:.3g}',12)
    for i,(l,a,b,d,h,outs) in enumerate(boxes):
        x=90+672*(i+.5)/len(cats);line(x,Y(l),x,Y(h))
        for v in (l,h):line(x-16,Y(v),x+16,Y(v))
        rect(x-38,Y(d),76,Y(a)-Y(d),'#bbb7fa',f'Q1 {a:.2f}, median {b:.2f}, Q3 {d:.2f}')
        line(x-38,Y(b),x+38,Y(b),palette[0],3)
        for v in outs:out.append(f'<circle cx="{x}" cy="{Y(v)}" r="4" fill="#5046d5"/>')
    if pair:
        for i,c in enumerate(legend or ['']):
            last=None
            for r in rows:
                if g and r[g]!=c:continue
                x,y=X(float(r[k])),Y(float(r[j]))
                if kind=='series' and last:line(*last,x,y,palette[i],2)
                last=x,y
                tip=escape(r['record_id']+' · '+k+' '+r[k]+' · '+j+' '+r[j])
                out.append(f'<circle cx="{x}" cy="{y}" r="4.6" fill="{palette[i]}" opacity=".83"><title>{tip}</title></circle>')
    label(38,449,'SOS    /    60 recordings    ·    SpO₂ simulated    ·    Research demo',12,'start')
    return dict(title=title,svg=''.join(out)+'</svg>')
