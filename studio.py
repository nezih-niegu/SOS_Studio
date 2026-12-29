import csv,io,json,os,re,statistics,subprocess,tempfile,webbrowser,secrets
from collections import Counter
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
os.chdir(Path(__file__).resolve().parent)
script=Path('SOS.sas').read_text()
prefix,body=script.split('run;',1)
prefix+='run;'
with open('data/cardiac_dataset_classified.csv',encoding='utf8') as f:
    rows=list(csv.DictReader(f))
numeric=set('edad sexo peso_kg altura_m hr_mean spo2_mean num_problemas tiene_bradicardia tiene_taquicardia tiene_arritmia tiene_hipoxemia'.split())
categories=numeric|{'source','problema_principal','severidad_maxima','diagnosis','record_id'}
def stats(code):
    if len(code)>6000: raise ValueError('Limit the analysis to 6,000 characters.')
    clean=' '.join(re.sub(r'/\*.*?\*/',' ',code,flags=re.S).lower().split())
    blocks=clean.split('run;')
    if blocks[-1].strip() or not 2<=len(blocks)<=9: raise ValueError('Enter 1–8 procedures, each ending in RUN;')
    out=io.StringIO()
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow('procedure group variable level n nmiss mean std min max percent'.split())
    canonical=[]
    for i,b in enumerate(blocks[:-1],1):
        b=re.sub(r' *; *',';',b.strip())
        m=re.fullmatch(r'proc means data=cardiac n nmiss mean std min max;(?:class source;)?var ([a-z0-9_ ]+);',b)
        f=re.fullmatch(r'proc freq data=cardiac;tables ([a-z0-9_ ]+) / missing;',b)
        if not (m or f):raise ValueError(f'Procedure {i} is unsupported. Use the MEANS or FREQ template and keep its options.')
        cols=(m or f)[1].split()
        if not cols or len(cols)>19:raise ValueError('Select 1–19 columns.')
        for k in cols:
            if k not in (numeric if m else categories):raise ValueError('Unsupported column for this procedure: '+k)
        canonical.append(b+'run;')
        if m:
            for g in (['MIT-BIH','PTB'] if 'class source;' in b else ['ALL']):
                for k in cols:
                    x=[float(r[k]) for r in rows if g=='ALL' or r['source']==g]
                    writer.writerow(['means',g,k,'',len(x),0,statistics.mean(x),statistics.stdev(x),min(x),max(x),''])
        else:
            for k in cols:
                for v,n in sorted(Counter(r[k] for r in rows).items()):
                    writer.writerow(['freq','ALL',k,v,n,'','','','','',100*n/len(rows)])
    result=out.getvalue()
    engine='Python'
    if os.access('build/sos',os.X_OK):
        with tempfile.NamedTemporaryFile(mode='w',suffix='.sas') as t:
            t.write(prefix+'\n'+'\n'.join(canonical));t.flush()
            p=subprocess.run(['build/sos',t.name],capture_output=True,text=True,timeout=10)
            if p.returncode:raise ValueError(p.stderr[:500])
            result=p.stdout
            engine='C++17'
    return dict(engine=engine,text=result,table=list(csv.DictReader(io.StringIO(result))))
from graphics import draw
body+='\n'+Path('plots.sas').read_text()
def analyse(code):
    clean=' '.join(re.sub(r'/\*.*?\*/',' ',code,flags=re.S).split())
    if len(clean)>6000:raise ValueError('Program too long')
    pieces=re.split(r'(?i)\brun\s*;',clean)
    charts=[];stat=[]
    for block in pieces[:-1]:
        b=re.sub(r'(?i)^title\s*;','',block.strip()).strip()
        if b.lower().startswith('proc sgplot '):charts.append(draw(b,rows,numeric))
        else:stat.append(b+'run;')
    if pieces[-1].lower().strip() not in ('','title;') or not 1<=len(pieces)-1<=16: raise ValueError('Provide 1–16 procedures ending with RUN;')
    result=stats(' '.join(stat)) if stat else dict(engine='Python',table=[],text='')
    result['charts']=charts
    return result
token=secrets.token_hex(20)
class Handler(BaseHTTPRequestHandler):
    def send(self,obj,kind='application/json'):
        content=(obj if kind=='text/html' else json.dumps(obj)).encode()
        self.send_response(200);self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('X-Frame-Options','SAMEORIGIN')
        self.send_header('Content-Length',str(len(content)));self.end_headers();self.wfile.write(content)
    def do_GET(self):
        if self.headers.get('Host')!=host:return self.send_error(403)
        if self.path=='/':return self.send(Path('studio.html').read_text().replace('TOKEN',token),'text/html')
        if self.path=='/report':return self.send(Path('SOS_Report.html').read_text(encoding='utf8').replace('SOS_Decision.html','/decision'),'text/html')
        if self.path=='/decision':return self.send(Path('SOS_Decision.html').read_text(encoding='utf8'),'text/html')
        if self.path=='/data':return self.send(dict(prefix=prefix,code=body.strip(),rows=rows))
        self.send_error(404)
    def do_POST(self):
        if self.path!='/run' or self.headers.get('X-SOS')!=token or self.headers.get('Origin')!=url:return self.send_error(403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=24000:raise ValueError('Invalid request size')
            self.send(analyse(self.rfile.read(n).decode()))
        except Exception as e:self.send(dict(error=str(e)))
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    host='127.0.0.1:'+str(server.server_port)
    url='http://'+host
    print('SOS Studio | '+url+' | Ctrl+C to stop',flush=True)
    if not os.getenv('SOS_NO_BROWSER'):webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
