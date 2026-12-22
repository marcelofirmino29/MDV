"""Converte o mundo do MDV (bancos SQLite do OpenSimulator em bin/) nos arquivos da versão web.

Uso, a partir da raiz do repositório:
    python3 ferramentas/converter.py [pasta de saída, padrão web]

Requer Python 3.10+, Pillow com JPEG 2000, numpy, opencv-python e ffmpeg no PATH.
Só lê os bancos; não altera nada em bin/.
"""
import os,sys,tempfile
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SAIDA=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(RAIZ,'web'));OUT=os.path.join(SAIDA,'')
os.makedirs(SAIDA,exist_ok=True);os.chdir(RAIZ);TMP=tempfile.mkdtemp(prefix='mdv-')
import sqlite3,gzip,struct,json,math,io,re,glob
from PIL import Image
o=sqlite3.connect('file:bin/OpenSim.db?mode=ro',uri=True);a=sqlite3.connect('file:bin/Asset.db?mode=ro',uri=True)
A={k.replace('-',''):d for k,d in a.execute('select UUID,Data from assets where Type=0')}
LIB={}
for x in glob.glob('bin/assets/*/*.xml'):
    s=open(x,encoding='utf8',errors='replace').read()
    for sec in s.split('<Section')[1:]:
        i=re.search(r'"assetID"\s+Value="([^"]+)"',sec,re.I);f=re.search(r'"fileName"\s+Value="([^"]+)"',sec,re.I)
        if i and f: LIB[i[1].replace('-','')]=os.path.join(os.path.dirname(x),f[1])
cache={};miss=set()
def avg(u):
    if u in cache:return cache[u]
    r=(205,205,200,255)
    if u=='5748decc'+'f62946'+'9c9a35'+'86'+'9ba0': pass
    d=A.get(u)
    if d is None and u in LIB and os.path.exists(LIB[u]): d=open(LIB[u],'rb').read()
    if d is None: miss.add(u)
    else:
        try:
            im=Image.open(io.BytesIO(bytes(d)));im.draft and None
            im=im.convert('RGBA');im.thumbnail((32,32));px=list(im.getdata());w=sum(p[3] for p in px)
            r=tuple(int(sum(p[c]*p[3] for p in px)/w) for c in range(3))+(w//len(px),) if w else (0,0,0,0)
        except Exception: miss.add(u)
    if u.startswith('5748decc'): r=(255,255,255,255)
    cache[u]=r;return r
def te(b,n):
    b=bytes(b);p=0
    def bits():
        nonlocal p
        v=0
        while p<len(b):
            c=b[p];p+=1;v=v<<7|c&127
            if not c&128:break
        return v
    def field(sz):
        nonlocal p
        d=b[p:p+sz];p+=sz;f=[d]*n
        while p<len(b):
            m=bits()
            if not m:break
            v=b[p:p+sz];p+=sz
            for i in range(n):
                if m>>i&1:f[i]=v
        return f
    T=field(16);K=field(4);out=[]
    for t,k in zip(T,K):
        k=[255-x for x in k] if len(k)==4 else [255]*4
        m=avg(t.hex())
        al=k[3]*m[3]//255
        out.append([k[c]*m[c]//255 for c in range(3)]+[al])
    return out
def lerp(p,q,t):return(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
def ngon(n,rad,rot,u):
    s=u*n;i=int(math.floor(s+1e-9));f=max(0,s-i)
    P=lambda j:(rad*math.cos(rot+2*math.pi*j/n),rad*math.sin(rot+2*math.pi*j/n))
    return lerp(P(i),P(i+1),f)
def shape(k):
    circ,prof,hole,b,e,h,pb,pe,sx,sy,shx,shy,tw0,tw1,skew,lod=k
    N=[24,12,8][lod]
    if prof==0: sides=[(0,1)];fn=lambda u:(.5*math.cos(2*math.pi*u),.5*math.sin(2*math.pi*u));n=N
    elif prof==5: sides=[(0,1)];fn=lambda u:(.5*math.cos(math.pi*u),.5*math.sin(math.pi*u));n=max(6,N//2)
    elif prof==1: sides=[(i/4,(i+1)/4) for i in range(4)];fn=lambda u:ngon(4,.5**.5,1.25*math.pi,u);n=4
    else: sides=[(i/3,(i+1)/3) for i in range(3)];fn=lambda u:ngon(3,.5,0,u);n=3
    if h and hole==1 and prof!=0: inn=lambda u:(h*.5*math.cos(2*math.pi*u+1.25*math.pi),h*.5*math.sin(2*math.pi*u+1.25*math.pi));n=n*4
    else: inn=lambda u:(fn(u)[0]*h,fn(u)[1]*h)
    if circ and prof!=5: # em caminho circular o perfil começa girado 180 graus
        f0,i0=fn,inn;fn=lambda u:tuple(-c for c in f0(u));inn=(lambda u:tuple(-c for c in i0(u))) if h and hole==1 and prof!=0 else (lambda u:tuple(c*h for c in fn(u)))
    us=sorted({b,e}|{i/n for i in range(n+1) if b<i/n<e})
    O=[fn(u) for u in us];I=[inn(u) for u in us]
    cut=b>0 or e<1
    if circ:
        hx,hy=2-sx,2-sy;hx=max(.01,min(1,hx));hy=max(.01,min(1,hy))
        m=max(3,math.ceil((pe-pb)*N));ts=[pb+(pe-pb)*i/m for i in range(m+1)]
        def lay(P,t):
            an=2*math.pi*t;y0=.5-hy*.5;out=[]
            for x,y in P:
                X=x*hx*(1-abs(skew))+shx*math.sin(an)*.25+skew*(t-.5);r=y*hy+y0
                out.append((X,r*math.cos(an)+shy*.5*math.sin(an)*0,r*math.sin(an)))
            return out
    else:
        ts=[pb,pe] if tw0==tw1 else [pb+(pe-pb)*i/8 for i in range(9)]
        def ts_(v,t): return 1 if v==1 else (1-t*(v-1) if v>1 else 1-(1-t)*(1-v))  # 100=reto, 200=ponta em cima, 0=ponta embaixo
        def lay(P,t):
            w=math.radians(tw0+(tw1-tw0)*t);c,s=math.cos(w),math.sin(w);out=[]
            for x,y in P:
                x*=ts_(sx,t);y*=ts_(sy,t)
                out.append((x*c-y*s+shx*t,x*s+y*c+shy*t,t-.5))
            return out
    LO=[lay(O,t) for t in ts];LI=[lay(I,t) for t in ts];F=[]
    def grid(rows):
        w=len(rows[0]);v=[p for r in rows for p in r];ix=[]
        for i in range(len(rows)-1):
            for j in range(w-1):
                q=i*w+j;A_,B,C,D=q,q+1,q+w+1,q+w
                for t in((A_,B,C),(A_,C,D)):
                    P=[v[z] for z in t]
                    if len({tuple(round(c,6) for c in p) for p in P})==3: ix+=t
        return v,ix
    inv=lambda g:(g[0],[g[1][j] for i in range(0,len(g[1]),3) for j in(i,i+2,i+1)])
    capped=not circ or pe-pb<1
    if capped:F.append(inv(grid([LI[-1],LO[-1]])))
    for s0,s1 in sides:
        js=[j for j,u in enumerate(us) if s0-1e-9<=u<=s1+1e-9]
        if len(js)>1 and us[js[-1]]>us[js[0]]:F.append(grid([r[js[0]:js[-1]+1] for r in LO]))
    if h:F.append(grid([r[::-1] for r in LI]))
    if capped:F.append(inv(grid([LO[0],LI[0]])))
    if cut and not(prof==5 and not h and 0):
        F.append(grid([[i[0],o_[0]] for i,o_ in zip(LI,LO)]));F.append(grid([[o_[-1],i[-1]] for i,o_ in zip(LI,LO)]))
    vol=0
    for v,ix in F:
        for i in range(0,len(ix),3):
            p,q,r=v[ix[i]],v[ix[i+1]],v[ix[i+2]]
            vol+=p[0]*(q[1]*r[2]-q[2]*r[1])+p[1]*(q[2]*r[0]-q[0]*r[2])+p[2]*(q[0]*r[1]-q[1]*r[0])
    out=[]
    for v,ix in F:
        if vol<0:ix=[ix[j] for i in range(0,len(ix),3) for j in(i,i+2,i+1)]
        out.append({'v':[round(c,4) for p in v for c in p],'i':ix})
    return out
def qm(a,b):
    x,y,z,w=a;X,Y,Z,W=b
    return(w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z)
def rot(q,v):
    r=qm(qm(q,(*v,0)),(-q[0],-q[1],-q[2],q[3]));return r[:3]
import base64,re,json,zlib,collections as C,math,struct,hashlib
def raw(u):
    d=A.get(u)
    if d is None and u in LIB and os.path.exists(LIB[u]):d=open(LIB[u],'rb').read()
    return bytes(d) if d is not None else None
ALL={k.replace('-',''):bytes(d) for k,d in a.execute('select UUID,Data from assets')}
# ---------- UV por face (convenção do Second Life)
def uvs(k,faces):
    """refaz a grade de cada face para obter UV; segue a mesma ordem de shape()"""
    circ,prof,hole,b,e,h,pb,pe=k[:8];lod=k[15];N=[24,12,8][lod]
    n=N if prof==0 else max(6,N//2) if prof==5 else 4 if prof==1 else 3
    sides=[(0,1)] if prof in(0,5) else [(i/n,(i+1)/n) for i in range(n)]
    if h and hole==1 and prof!=0:n*=4
    us=sorted({b,e}|{i/n for i in range(n+1) if b<i/n<e})
    if circ:
        m=max(3,math.ceil((pe-pb)*N));ts=[pb+(pe-pb)*i/m for i in range(m+1)]
    else: ts=[pb,pe] if k[12]==k[13] else [pb+(pe-pb)*i/8 for i in range(9)]
    capped=not circ or pe-pb<1;out=[]
    sq={1:lambda u:ngon(4,.5**.5,1.25*math.pi,u),0:lambda u:(.5*math.cos(2*math.pi*u),.5*math.sin(2*math.pi*u)),5:lambda u:(.5*math.cos(math.pi*u),.5*math.sin(math.pi*u)),3:lambda u:ngon(3,.5,0,u)}.get(prof,lambda u:ngon(3,.5,0,u))
    inn=(lambda u:(h*.5*math.cos(2*math.pi*u+1.25*math.pi),h*.5*math.sin(2*math.pi*u+1.25*math.pi))) if h and hole==1 and prof!=0 else (lambda u:tuple(c*h for c in sq(u)))
    O=[sq(u) for u in us];I=[inn(u) for u in us]
    if capped:out.append([(x+.5,y+.5) for P in(I,O) for x,y in P])
    for s0,s1 in sides:
        js=[j for j,u in enumerate(us) if s0-1e-9<=u<=s1+1e-9]
        if len(js)>1 and us[js[-1]]>us[js[0]]:out.append([((us[j]-s0)/(s1-s0),t) for t in ts for j in range(js[0],js[-1]+1)])
    if h:out.append([(u,t) for t in ts for u in us[::-1]])
    if capped:out.append([(x+.5,.5-y) for P in(O,I) for x,y in P])
    if b>0 or e<1:out+= [[(c,t) for t in ts for c in(0,1)],[(c,t) for t in ts for c in(0,1)]]
    assert [len(f['v'])//3 for f in faces]==[len(x) for x in out],(k,[len(f['v'])//3 for f in faces],[len(x) for x in out])
    for f,x in zip(faces,out):f['u']=[round(c,4) for p in x for c in p]
    return faces
# ---------- sculpt e mesh
def sculpt(u,t):
    d=raw(u)
    if d is None:return None
    im=Image.open(io.BytesIO(d)).convert('RGB');w,h=im.size;px=im.load();ty=t&7;G=16;H=min(64,G*h//w) if h>w else G
    R=[[tuple(c/255-.5 for c in px[min(w-1,i*w//G),min(h-1,j*h//H)]) for i in range(G+1)] for j in range(H+1)]
    if ty!=3:
        for r in R:r[G]=r[0]
    if ty in(0,1):
        for j,y in((0,0),(H,h-1)):
            p=tuple(c/255-.5 for c in px[w//2,y]);R[j]=[p]*(G+1)
    if ty==2:R[H]=R[0]
    if t&128:R=[[(-x,y,z) for x,y,z in r] for r in R]
    v=[c for r in R for p in r for c in p];uv=[c for j in range(H+1) for i in range(G+1) for c in(i/G,1-j/H)];ix=[]
    P=[p for r in R for p in r]
    for j in range(H):
        for i in range(G):
            q=j*(G+1)+i
            for T in((q,q+1,q+G+2),(q,q+G+2,q+G+1)):
                if len({P[z] for z in T})==3:ix+=T
    vol=0
    for i in range(0,len(ix),3):
        p,q,r=P[ix[i]],P[ix[i+1]],P[ix[i+2]];vol+=p[0]*(q[1]*r[2]-q[2]*r[1])+p[1]*(q[2]*r[0]-q[0]*r[2])+p[2]*(q[0]*r[1]-q[1]*r[0])
    if (vol<0)!=bool(t&64) and ty!=3 or ty==3 and t&64:ix=[ix[j] for i in range(0,len(ix),3) for j in(i,i+2,i+1)]
    return [{'v':[round(c,3) for c in v],'u':[round(c,4) for c in uv],'i':ix}]
def llsd(b,p):
    c=b[p:p+1];p+=1
    if c==b'{':
        n=struct.unpack('>I',b[p:p+4])[0];p+=4;d={}
        for _ in range(n):
            assert b[p:p+1]==b'k';l=struct.unpack('>I',b[p+1:p+5])[0];k=b[p+5:p+5+l].decode();v,p=llsd(b,p+5+l);d[k]=v
        return d,p+1
    if c==b'[':
        n=struct.unpack('>I',b[p:p+4])[0];p+=4;L=[]
        for _ in range(n):v,p=llsd(b,p);L.append(v)
        return L,p+1
    if c==b'i':return struct.unpack('>i',b[p:p+4])[0],p+4
    if c in b'rd':return struct.unpack('>d',b[p:p+8])[0],p+8
    if c in b'sbl':l=struct.unpack('>I',b[p:p+4])[0];return b[p+4:p+4+l],p+4+l
    if c==b'u':return b[p:p+16],p+16
    return {b'1':True,b'0':False}.get(c),p
def mesh(u):
    d=ALL.get(u)
    if d is None:return None
    s=d.find(b'{');hd,p=llsd(d,s)
    for lod in('high_lod','medium_lod','low_lod'):
        L=hd.get(lod)
        if not L or not L.get('size'):continue
        F,_=llsd(zlib.decompress(d[p+L['offset']:p+L['offset']+L['size']]),0);out=[];n=0
        for f in F:
            if f.get('NoGeometry'):out.append({'v':[],'u':[],'i':[]});continue
            q=struct.unpack('<%dH'%(len(f['Position'])//2),f['Position']);D=f['PositionDomain'];mn,mx=D['Min'],D['Max']
            v=[round(mn[i%3]+c/65535*(mx[i%3]-mn[i%3]),4) for i,c in enumerate(q)]
            if 'TexCoord0' in f:
                q=struct.unpack('<%dH'%(len(f['TexCoord0'])//2),f['TexCoord0']);D=f['TexCoord0Domain'];uv=[round(D['Min'][i%2]+c/65535*(D['Max'][i%2]-D['Min'][i%2]),4) for i,c in enumerate(q)]
            else:uv=[0]*(len(v)//3*2)
            ix=list(struct.unpack('<%dH'%(len(f['TriangleList'])//2),f['TriangleList']));n+=len(ix)//3
            out.append({'v':v,'u':uv,'i':ix})
        if n<2600 or lod=='low_lod':return out
    return out
# ---------- TextureEntry completo
def te(b,n):
    b=bytes(b);p=0
    def field(sz,df):
        nonlocal p
        if p+sz>len(b):return [df]*n
        d=b[p:p+sz];p+=sz;f=[d]*n
        while p<len(b):
            m=0
            while p<len(b):
                c=b[p];p+=1;m=m<<7|c&127
                if not c&128:break
            if not m:break
            v=b[p:p+sz];p+=sz
            for i in range(n):
                if m>>i&1:f[i]=v
        return f
    f1=struct.pack('<f',1)
    T=field(16,b'\0'*16);K=field(4,b'\0'*4);U=field(4,f1);V=field(4,f1);X=field(2,b'\0\0');Y=field(2,b'\0\0');R=field(2,b'\0\0');M=field(1,b'\0');E=field(1,b'\0')
    g=lambda s,x:struct.unpack(s,x)[0]
    return [(t.hex(),bytes(255-x for x in k).hex(),round(g('<f',u),4),round(g('<f',v),4),round(g('<h',x)/32767,4),round(g('<h',y)/32767,4),round(g('<h',r)/32768*2*math.pi,4),(1 if m[0]&32 else 0)|(2 if e[0]&6==2 else 0)) for t,k,u,v,x,y,r,m,e in zip(T,K,U,V,X,Y,R,M,E)]
S=lambda v:(v if v<128 else v-256)
cols='PathCurve,ProfileCurve,PathBegin,PathEnd,PathScaleX,PathScaleY,PathShearX,PathShearY,PathSkew,PathTwist,PathTwistBegin,ProfileBegin,ProfileEnd,ProfileHollow,ScaleX,ScaleY,ScaleZ,Texture,ExtraParams,PCode'
rows=o.execute(f'select p.UUID,p.SceneGroupID,p.GroupPositionX,p.GroupPositionY,p.GroupPositionZ,p.PositionX,p.PositionY,p.PositionZ,p.RotationX,p.RotationY,p.RotationZ,p.RotationW,p.ObjectFlags,p.Text,p.Name,p.TextureAnimation,p.SitTargetOffsetX,p.SitTargetOffsetY,p.SitTargetOffsetZ,p.SitTargetOrientX,p.SitTargetOrientY,p.SitTargetOrientZ,p.SitTargetOrientW,{",".join("s."+c for c in cols.split(","))} from prims p join primshapes s on s.UUID=p.UUID order by p.rowid').fetchall()
root={r[0]:r for r in rows if r[0]==r[1]}
scr=C.defaultdict(list)
for pid,n,aid,t in o.execute('select primID,name,assetID,assetType from primitems'):
    if t==10:scr[pid].append(re.sub(r'(?m)^\s*//.*$','',ALL.get(aid.replace('-',''),b'').decode('utf8','replace').rstrip('\0')))
gscr=C.defaultdict(list)
for r in rows:
    for s in scr.get(r[0],[]):gscr[r[1]].append((r[0],s))
STR=r'"((?:[^"\\]|\\.)*)"'
un=lambda s:re.sub(r'[ \t]*\n[ \t]*','\n',s.replace('\\n','\n').replace('\\"','"')).strip()
sounds={}
def snd(s):
    m=re.search(r'llPlaySound\(\s*"([0-9a-f-]{36})"',s)
    if not m:return None
    u=m[1].replace('-','')
    if u not in ALL:return None
    return sounds.setdefault(u,len(sounds))
def act(gid,name):
    ss=[s for _,s in gscr.get(gid,[])];J='\n'.join(ss)
    if re.match(r'(Professor|Professora) \d|.*avatar$',name,re.I) and 'llGiveInventoryList' in J:return {'t':'avatar','nome':name}
    if name.startswith('carrinho'):return {'t':'dirigir'}
    st=[s for s in ss if re.search(r'^state \w+',s,re.M) and 'llSetLinkPrimitiveParamsFast' in s]
    if st:
        L=[]
        for blk in re.split(r'(?m)^(?=(?:default|state \w+)\s*(?:\n|\{|$))',st[0]):
            if 'state_entry' not in blk and not blk.startswith('default'):continue
            b=blk.split('touch_start')[0];tx=re.search(r'llSetText\s*\(\s*'+STR,b);sy=re.search(r'llSay\(\s*0\s*,\s*'+STR,b,re.S)
            L.append({'r':un(tx[1]) if tx else '','x':un(sy[1]) if sy else '','s':snd(b),'c':[[int(m[0]),*[round(float(v),2) for v in m[1:]]] for m in re.findall(r'llSetLinkPrimitiveParamsFast\((\d+),\[PRIM_COLOR, ALL_SIDES,\s*<([\d.]+), ([\d.]+), ([\d.]+)>,([\d.]+)\]',b)]})
        return {'t':'estados','e':L}
    m=re.search(r'llDialog\(avatar,\s*'+STR+r',\s*\[',J,re.S)
    if m:
        T=un(m[1]);iq=re.search(r'(?m)^\s*1\)',T).start();q=re.sub(r'\n?\s*Al?ternativas:?\s*$','',T[:iq].strip());alt=T[iq:];ok=re.search(r'escolha == (\d)',J);fb=re.findall(r'llDialog\(id,\s*(?:"Resposta escolhida: " \+ escolha \+ )?'+STR,J)
        return {'t':'quiz','q':q.strip(),'a':[x.strip() for x in re.findall(r'(?m)^\s*\d\)\s*(.+?)\s*$',alt)],'ok':int(ok[1])-1,'f':[un(x) for x in fb]}
    m=re.search(r'youtube\.com/embed/([\w-]+)',J)
    if m:return {'t':'video','id':m[1]}
    m=re.search(r'localizou o elemento (\w+)',J,re.I)
    if m:return {'t':'molecula','nome':m[1]}
    if 'llApplyImpulse' in J or 'llMoveToTarget' in J:return {'t':'pular' if 'Impulse' in J else 'mover'}
    m=re.search(r'touch_start.*?ll(?:Say|Whisper)\(\s*0\s*,\s*'+STR,J,re.S)
    if m and 'llGetInventory' not in J and len(m[1])>20:
        ti=re.search(r'state_entry.*?llWhisper\(\s*0\s*,\s*'+STR,J,re.S);return {'t':'fala','n':ti[1] if ti else '','x':un(m[1]),'s':snd(J)}
    if 'llPlaySound' in J and 'touch_start' in J and snd(J) is not None:return {'t':'som','s':snd(J)}
    if 'llLoadURL' in J:
        m=re.search(r'"(https?://[^"]+)"',J);return {'t':'link','u':m[1]}
def omega(gid):
    for pid,s in gscr.get(gid,[]):
        if pid!=gid:continue
        m=re.search(r'vector axis = <([\d.,-]+)>;\s*float spinrate = ([\d.]+)',s) or re.search(r'llTargetOmega\(<([\d.,-]+)>, ([\d.]+)',s)
        if m:return [round(float(c)*float(m[2]),3) for c in m[1].split(',')]
shapes=[];sh={};fc={};faces=[];tex={};G=[];gi={};TT=[x.replace('-','') for x in o.execute('select terrain_texture_1,terrain_texture_2,terrain_texture_3,terrain_texture_4 from regionsettings').fetchone()]
print('terreno',TT,[raw(x) is not None for x in TT],o.execute('select elevation_1_nw,elevation_2_nw,elevation_1_ne,elevation_2_ne,elevation_1_se,elevation_2_se,elevation_1_sw,elevation_2_sw from regionsettings').fetchone())
G=[];P=[];stat=C.Counter();tris=0
def tid(u):return tex.setdefault(u,len(tex))
def add(k,mk):
    if k not in sh:
        m=mk()
        if m is None:return None
        sh[k]=len(shapes);shapes.append(m)
    return sh[k]
for r in rows:
    d=dict(zip(cols.split(','),r[23:]));gid=r[1];R=root[gid];rq=R[8:12];q=r[8:12];pos=r[2:5];nm=R[14]
    if r[0]!=gid:pos=tuple(x+y for x,y in zip(pos,rot(rq,r[5:8])));q=qm(rq,q)
    if gid not in gi:
        ac=act(gid,nm);om=omega(gid);gi[gid]=len(G);tx=(R[13] or '').strip()
        g={'p':[round(x,3) for x in R[2:5]],'q':[round(x,4) for x in rq],'m':1 if om or ac and ac['t'] in('estados','dirigir','pular','mover','molecula') else 0,'n':nm if not re.match(r'Object|Primitive',nm) else ''}
        if ac:g['a']=ac
        if om:g['w']=om
        G.append(g);G[-1]['links']=0
    g=G[gi[gid]];g['links']+=1;link=g['links']
    if not(-10<pos[0]<266 and -10<pos[1]<266 and -5<pos[2]<200) or d['PCode']!=9:stat['fora/planta']+=1;continue
    kind=None;e=bytes(d['ExtraParams'] or b'\0');p=1
    for _ in range(e[0]):
        t=int.from_bytes(e[p:p+2],'little');l=int.from_bytes(e[p+2:p+6],'little');x=e[p+6:p+6+l];p+=6+l
        if t==0x30:kind=(x[:16].hex(),x[16])
    sc=[d['ScaleX'],d['ScaleY'],d['ScaleZ']];m=max(sc);lod=0 if m>3 else 1 if m>.5 else 2
    if kind and kind[1]&7==5:s=add(kind,lambda:mesh(kind[0]));stat['mesh']+=1
    elif kind:s=add(kind,lambda:sculpt(*kind));stat['sculpt']+=1
    else:
        circ=d['PathCurve']==32;prof=d['ProfileCurve']&7;hol=d['ProfileCurve']>>4
        k=(circ,prof,hol,d['ProfileBegin']*2e-5,1-d['ProfileEnd']*2e-5,d['ProfileHollow']*2e-5,d['PathBegin']*2e-5,1-d['PathEnd']*2e-5,d['PathScaleX']/100,d['PathScaleY']/100,S(d['PathShearX'])/100,S(d['PathShearY'])/100,S(d['PathTwistBegin'])*1.8,S(d['PathTwist'])*1.8,S(d['PathSkew'])/100,0 if prof==1 and not circ and hol!=1 else lod)
        if k[4]<=k[3] or k[7]<=k[6]:continue
        s=add(k,lambda:uvs(k,shape(k)))
    if s is None:stat['sem modelo']+=1;continue
    pg=gi[gid]
    if kind and 'Turbine' in nm:
        n_=rot(q,(0,0,1));pg=len(G);G.append({'p':[round(x,3) for x in pos],'q':[round(x,4) for x in q],'m':1,'n':'pás','w':[0,0,-.95 if n_[1]>0 else .95],'links':0})
    F=te(d['Texture'],max(1,len(shapes[s])));keep=g['m'] and g.get('a',{}).get('t')=='estados'
    if all(int(f[1][6:],16)<13 for f in F) and not keep:stat['invisivel']+=1;continue
    ids=[]
    for f in F:
        f=(tid(f[0]),)+f[1:]
        if f not in fc:fc[f]=len(faces);faces.append(list(f))
        ids.append(fc[f])
    if len(set(ids))==1:ids=ids[:1]
    ex={}
    an=base64.b64decode(r[15] or '') if isinstance(r[15],str) else bytes(r[15] or b'')
    if len(an)>=16 and an[0]&1:ex['t']=[an[2],an[3],round(struct.unpack('<f',an[12:16])[0],3),an[0]]
    if any('llSitTarget' in s_ or 'sit' in s_[:300].lower() and 'llSetSitText' in s_ for s_ in scr.get(r[0],[])) and any(abs(v)>1e-4 for v in r[16:19]):
        off=rot(q,r[16:19]);ex['s']=[round(a_+b_,3) for a_,b_ in zip(pos,off)]+[round(v,4) for v in qm(q,r[19:23])];stat['assento']+=1
    if keep:ex['l']=link
    tris+=sum(len(f['i'])//3 for f in shapes[s])
    P.append([s,pg,*[round(x,3) for x in pos],*[round(x,4) for x in q],*[round(x,3) for x in sc],1 if r[12]&0x400 else 0,ids]+([ex] if ex else []))
# pás no fim da lista: os números dos outros grupos são usados no progresso salvo e não podem mudar
ordem=[i for i,g in enumerate(G) if g['n']!='pás']+[i for i,g in enumerate(G) if g['n']=='pás'];novo={v:i for i,v in enumerate(ordem)}
G=[G[i] for i in ordem];gi={k:novo[v] for k,v in gi.items()}
for p_ in P:p_[1]=novo[p_[1]]
for g in G:del g['links']
FIX=[('atomic number','Número atômico'),('NIVEIS ATOMICOS\nAtomic levels','NÍVEIS ATÔMICOS'),('TRÍTIUM','TRÍTIO'),('no nível positivo\nexterno','no nível mais externo'),('nesta forma (PRÓTIO','nesta forma (prótio).'),('Aufbaum','Aufbau'),('assícronas','assíncronas'),('Certa a resposta!','Resposta certa!'),('Thomsom','Thomson'),('Helsenberg','Heisenberg'),('libera o oxigênio','liberam o oxigênio'),('ja está','já está')]
def fix(x):
    if isinstance(x,str):
        for a_,b_ in FIX:x=x.replace(a_,b_)
        return x
    return [fix(y) for y in x] if isinstance(x,list) else {k_:fix(v_) for k_,v_ in x.items()} if isinstance(x,dict) else x
for g in G:
    if 'a' in g:
        g['a']=fix(g['a']);a_=g['a']
        if a_['t']=='quiz' and 'nitrogenadas' in a_['q']:
            a_['a'][0]+='₃.';a_['ok']=0;a_['nota']='Com pH elevado, predomina a amônia (NH₃), que é mais tóxica que o íon amônio. Já a desnitrificação é favorecida por pouco oxigênio.'
# rótulos
lab=[]
for r in rows:
    t=(r[13] or '').strip();g=G[gi[r[1]]]
    if not t or re.search(r'firmino|click|seat',t,re.I) or g.get('a',{}).get('t') in('estados',) and r[0]==r[1]:continue
    pos=r[2:5]
    if r[0]!=r[1]:pos=tuple(x+y for x,y in zip(pos,rot(root[r[1]][8:12],r[5:8])))
    if 0<pos[0]<256 and pos[2]<200:lab.append([t,*[round(x,2) for x in pos],gi[r[1]]])
# emissores de partículas
emit=[]
for pid,n,aid in o.execute("select primID,name,assetID from primitems where assetType=0 and name in('o2','agua','gas-co2')"):
    r=next(x for x in rows if x[0]==pid);emit.append([tid(aid.replace('-','')),*[round(x,2) for x in r[2:5]],n])
w=lambda n,L:open(OUT+n,'w',encoding='utf8').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in L)+'\n]\n')
# orientação: faz as faces de cada forma concordarem e marca as formas fechadas
def orientar(sh_):
    T=[]
    for fi,f in enumerate(sh_):
        k=[tuple(round(c,3) for c in f['v'][i:i+3]) for i in range(0,len(f['v']),3)]
        for i in range(0,len(f['i']),3):
            t=[k[j] for j in f['i'][i:i+3]]
            if len(set(t))==3:T.append((fi,t))
    E=C.defaultdict(list)
    for n_,(fi,t) in enumerate(T):
        for j in range(3):
            x,y=t[j],t[(j+1)%3];E[(min(x,y),max(x,y))].append((fi,1 if x<y else -1))
    G_=C.defaultdict(C.Counter)
    for v in E.values():
        if len(v)==2 and v[0][0]!=v[1][0]:G_[v[0][0]][v[1][0]]+=v[0][1]*v[1][1];G_[v[1][0]][v[0][0]]+=v[0][1]*v[1][1]
    sg={}
    for s0 in range(len(sh_)):
        if s0 in sg:continue
        sg[s0]=1;L=[s0]
        while L:
            u=L.pop()
            for w_,c in G_[u].items():
                if w_ not in sg and c:sg[w_]=sg[u]*(-1 if c>0 else 1);L.append(w_)
    for fi,f in enumerate(sh_):
        if sg.get(fi)==-1:f['i']=[f['i'][j] for i in range(0,len(f['i']),3) for j in(i,i+2,i+1)]
    vol=0
    for f in sh_:
        v=f['v']
        for i in range(0,len(f['i']),3):
            p_,q_,r_=[v[j*3:j*3+3] for j in f['i'][i:i+3]];vol+=p_[0]*(q_[1]*r_[2]-q_[2]*r_[1])+p_[1]*(q_[2]*r_[0]-q_[0]*r_[2])+p_[2]*(q_[0]*r_[1]-q_[1]*r_[0])
    if vol<0:
        for f in sh_:f['i']=[f['i'][j] for i in range(0,len(f['i']),3) for j in(i,i+2,i+1)]
    abertas=sum(len(v)!=2 for v in E.values());ruim=0
    return 1 if E and abertas<=len(E)*.004 and abs(vol)>1e-7 else 0
nm=[0]*len(shapes)
for i_,k_ in enumerate(sh):
    prim=len(k_)>4;o_=orientar(shapes[sh[k_]]) if prim else 0;nm[sh[k_]]=o_
print('formas fechadas',sum(nm),'de',sum(len(k_)>4 for k_ in sh),'pecas',sum(nm[p_[0]] for p_ in P),'de',len(P))
w('pecas.json',P);w('formas.json',shapes);w('faces.json',faces);w('grupos.json',G);w('rotulos.json',lab)
tt=[tid(x) for x in TT]
# ---------- folhas de textura
QC=C.Counter(faces[p[13][0]][0] for p in P if G[p[1]]['n']=='cubo_quest').most_common(1)[0][0]
info=[None]*len(tex);ims=[]
import subprocess,cv2,numpy as np
# repintura das texturas de material; placas, cartazes e logotipos ficam intactos
GRUPO={}
for L,k in(([26,27,29,35,38,39,72,96,133,142,143,32,5,20,110,118],'pedra'),([33,141,87,65,86,134],'escura'),([59,69,90,92,66,84],'madeira'),([23,111,68],'palha'),([0,9,14,1,3,64,136,61,15,78],'metal'),([146,147,25,150,70,152],'forte'),([24,85],'folha'),([93,173,62],'forte')):
    for i in L:GRUPO[i]=k
def kuwa(a,r):
    h,w=a.shape[:2];P=r*3;b=cv2.copyMakeBorder(a,P,P,P,P,cv2.BORDER_WRAP);k=(r+1,r+1);best=None
    m=cv2.boxFilter(b,-1,k,anchor=(0,0));q=cv2.boxFilter((b*b).sum(2),-1,k,anchor=(0,0));v=q-(m*m).sum(2);M=[];V=[]
    for dx in(0,-r):
        for dy in(0,-r):M.append(np.roll(m,(-dy,-dx),(0,1)));V.append(np.roll(v,(-dy,-dx),(0,1)))
    V=1/(np.maximum(np.stack(V),0)+2e-5)**4;V/=V.sum(0);return (np.stack(M)*V[...,None]).sum(0)[P:-P,P:-P]
def pintar(i,im):
    k=GRUPO.get(i)
    if not k:return im
    al=im.getchannel('A') if im.mode=='RGBA' else None;a=np.asarray(im.convert('RGB'),np.float32)/255;S=max(a.shape)
    r=max(2,S//(70 if k in('folha',) else 52))
    if k=='folha':
        m=np.asarray(al,np.float32)[...,None]/255;a=a*m;w=cv2.GaussianBlur(m,(0,0),5)[...,None]+1e-3;bl=cv2.GaussianBlur(a,(0,0),5)/w;a=np.where(m>.5,a,bl)
    if k in('pedra','escura','madeira','palha'):
        mu=a.mean((0,1));a=mu+(a-mu)*1.35
    for _ in range(2):a=kuwa(np.clip(a,0,1).astype(np.float32),r)
    L=a.mean(2,keepdims=True)
    # pinceladas largas, contínuas nas bordas
    rg=np.random.default_rng(i);n=cv2.resize(rg.random((12,12)).astype(np.float32),(12,12));n=np.tile(n,(3,3));n=cv2.resize(n,(a.shape[1]*3,a.shape[0]*3),interpolation=cv2.INTER_CUBIC)[a.shape[0]:2*a.shape[0],a.shape[1]:2*a.shape[1],None]-.5
    if k=='pedra':a=a*np.array([1.03,.985,.9],np.float32)*(1+.13*n)+n*np.array([.02,.0,-.03],np.float32)
    elif k=='escura':a=(a*.75+.17)*np.array([.86,.98,1.14],np.float32)*(1+.3*n)
    elif k=='madeira':a=np.clip(L+(a-L)*1.35,0,1)*(1+.2*n)
    elif k=='palha':a=np.clip(L+(a-L)*1.3,0,1)*np.array([1.22,1.08,.8],np.float32)*(1+.2*n)
    elif k=='metal':a=(.16+a*.8)*(1+.1*n)
    elif k=='forte':a=np.clip(L+(a-L)*1.35,0,1)*1.06
    elif k=='folha':a=np.clip(.05+L*2.1,0,1)*np.array([.62,1.0,.36],np.float32)*(1+.35*n)+np.array([.03,.07,.0],np.float32)
    o=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
    if al:o.putalpha(al)
    return o
for u,i in tex.items():
    d=raw(u) or ALL.get(u)
    im=None
    for red in(0,1,2,3):
        try:
            im=Image.open(io.BytesIO(d));im.reduce=red;im.load();break
        except Exception as ex_:im=None;print('textura',u,type(ex_).__name__,red,d and len(d)) if d else None
    if im is None:
        try:
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i','-',TMP+'/x.png'],input=d,check=True);im=Image.open(TMP+'/x.png');im.load()
        except Exception:im=None
    if im is None:im=Image.new('RGB',(8,8),(255,255,255) if u.startswith('5748decc') else (205,205,200));stat['textura ausente']+=1
    al=0
    if i==QC:
        from PIL import ImageDraw,ImageFont
        im=Image.new('RGB',(256,256),(255,255,255));dr=ImageDraw.Draw(im);dr.rounded_rectangle((14,14,241,241),34,fill=(224,224,224));dr.ellipse((44,44,212,212),fill=(255,255,255))
        import glob as gg;fo=sorted(x for x in gg.glob('/usr/share/fonts/**/*Bold.ttf',recursive=True) if 'Sans' in x)[0];dr.text((128,126),'?',font=ImageFont.truetype(fo,130),fill=(20,40,60),anchor='mm')
    if im.mode in('RGBA','LA'):
        im=im.convert('RGBA');h=im.getchannel('A').histogram();T=sum(h)
        if sum(h[:250])>T*.004:al=1 if sum(h[:40])+sum(h[215:])>T*.8 else 2
    if not al:im=im.convert('RGB')
    M=1024 if G and max(im.size)>=1024 and False else 512
    if max(im.size)>M:im.thumbnail((M,M),Image.LANCZOS)
    im=pintar(i,im)
    ims.append((im.size[1],im.size[0],i,al,im))
sheets=[]
for alpha in(0,1):
    L=sorted((x for x in ims if bool(x[3])==bool(alpha)),key=lambda x:(-x[0],-x[1]));W=2048;x=y=rowh=0;cur=None
    for h,w_,i,al,im in L:
        if cur is None or x+w_>W:
            y+=rowh if cur else 0;x=0;rowh=h
        if cur is None or y+h>W:
            cur=Image.new('RGBA' if alpha else 'RGB',(W,W));sheets.append(cur);x=y=0;rowh=h
        cur.paste(im,(x,y));info[i]=[len(sheets)-1,x,y,w_,h,al];x+=w_
for i,s in enumerate(sheets):
    if s.mode=='RGBA' or True:s.save(OUT+f'texturas{i}.webp',quality=80,method=4,exact=True)
w('texturas.json',info)
# ---------- áudio em uma faixa
lst=[];tm=0;au=[]
import subprocess
for u,i in sorted(sounds.items(),key=lambda x:x[1]):
    open(f'{TMP}/{i}.ogg','wb').write(ALL[u]);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{TMP}/{i}.ogg','-af','apad=pad_dur=0.25','-ar','32000','-ac','1',f'{TMP}/{i}.wav'],check=True)
    n=(os.path.getsize(f'{TMP}/{i}.wav')-78)/64000;au.append([round(tm,3),round(n-.2,3)]);tm+=n;lst.append(f"file '{TMP}/{i}.wav'")
open(TMP+'/l.txt','w').write('\n'.join(lst));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',TMP+'/l.txt','-b:a','64k',OUT+'audio.mp3'],check=True)
json.dump({'sons':au,'emissores':emit,'terreno':tt,'fechadas':nm},open(OUT+'extras.json','w'))
print(dict(stat),'pecas',len(P),'formas',len(shapes),'faces',len(faces),'tex',len(tex),'folhas',len(sheets),'tris',tris,'sons',len(au),round(tm),'s')

# ---------- terreno e plantas
h=struct.unpack('<65536f',gzip.decompress(bytes(o.execute('select Heightfield from terrain').fetchone()[0]))[8:])
w('terreno.json',[[round(v,2) for v in h[i*256:i*256+256]] for i in range(256)])
plantas=[]
for r in rows:
    d=dict(zip(cols.split(','),r[23:]))
    if d['PCode']==9:continue
    pos=r[2:5]
    if r[0]!=r[1]:pos=tuple(x+y for x,y in zip(pos,rot(root[r[1]][8:12],r[5:8])))
    if -10<pos[0]<266 and -10<pos[1]<266 and -5<pos[2]<200:plantas.append([round(x,2) for x in pos]+[round(d['ScaleZ'],2)])
w('plantas.json',plantas)
import shutil;shutil.rmtree(TMP)
