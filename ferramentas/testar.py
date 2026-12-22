"""Testa assentos, caminhada, voo, carrinhos e afundamento no piso da versão web.

    pip install playwright && playwright install chromium
    python3 ferramentas/testar.py [--rapido] [--navegador /caminho/do/chrome] [--three /caminho/three.min.js]

--rapido pula a varredura da ilha inteira. --three usa uma cópia local da Three.js r128 (sem internet).
"""
import argparse,functools,http.server,json,os,sys,threading
from playwright.sync_api import sync_playwright
A=argparse.ArgumentParser();A.add_argument('--rapido',action='store_true');A.add_argument('--navegador');A.add_argument('--three');A=A.parse_args()
AQUI=os.path.dirname(os.path.abspath(__file__));WEB=os.path.join(AQUI,'..','web')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=WEB));threading.Thread(target=sv.serve_forever,daemon=True).start()
pag=open(os.path.join(WEB,'index.html'),encoding='utf8').read()
for a,b in(("window.ilhaEstado=s;","window.ilhaEstado=s;window.__ev=c=>eval(c);"),("requestAnimationFrame(quadro)}","window.__stop||requestAnimationFrame(quadro)}")):
    assert pag.count(a)==1,'index.html mudou: ajuste testar.py';pag=pag.replace(a,b)
falhas=[]
def exige(nome,ok,det):
    print('ok   ' if ok else 'FALHA',nome,det);ok or falhas.append(nome)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=A.navegador,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']);pg=b.new_page(viewport={'width':900,'height':600})
    pg.on('pageerror',lambda e:falhas.append(str(e)) or print('ERRO',e))
    pg.route('**/index.html',lambda r:r.fulfill(body=pag,content_type='text/html; charset=utf-8'))
    if A.three:pg.route('**/three.min.js',lambda r:r.fulfill(path=A.three,content_type='text/javascript'))
    pg.goto(f'http://127.0.0.1:{sv.server_port}/index.html');pg.wait_for_selector('#carga[hidden]',state='attached',timeout=180000);pg.evaluate('window.__stop=1');pg.wait_for_timeout(1500)
    roda=lambda n:json.loads(pg.evaluate('c=>__ev(c)',open(os.path.join(AQUI,n),encoding='utf8').read()))
    r=roda('simulacao.js')
    exige('assentos',r['nruins']==0 and not r['levantar'],f"{r['assentos']} testados, {r['nruins']} com defeito")
    exige('lugares',all(' true ' in l for l in r['lugares']),f"{len(r['lugares'])} pontos de chegada")
    a=r['andar'];exige('caminhada',a['presos']==0 and a['maxp']<.25,f"{a['passos']} passos, {a['atr']} encostões, máximo {a['maxp']} m")
    c=r['carro'];exige('carrinhos',c['atravessou']==0,f"{c['passos']} passos")
    if not A.rapido:
        v=roda('varredura.js')['varredura'];exige('piso',v['enterrado']<=10,f"{v['pontos']} pontos, {v['passos']} passos, {v['enterrado']} afundamentos")
    b.close()
sys.exit(bool(falhas))
