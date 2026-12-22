// Executado por testar.py dentro da página. Devolve um JSON com os resultados.
(()=>{const O={},S=estado,pen=(x,y,z)=>empurrar(x,y,z,CORPO,RC-.04).mexeu;let rnd=(()=>{let a=7;return()=>{a=(a*16807)%2147483647;return a/2147483647}})();
      // A/B: assentos
      const ruins=[],lev=[],cont={};assentos.forEach((a,i)=>{const n=grupos[a.gi].n.slice(0,22);if(grupos[a.gi].a?.t==='dirigir')return;sentar(i);const A=assento,c=Math.cos(A.g),s_=Math.sin(A.g),t=empurrar(A.x+c*.06,A.y+s_*.06,A.z,[.38,.62],.1),cab=empurrar(A.x+c*.08,A.y+s_*.08,A.z,[.75],.1).mexeu,h=a.f[4];
        if(t.mexeu>.05||cab>.02||h<.2||h>1.1){ruins.push(n+' '+i+' tronco '+t.mexeu.toFixed(2)+' cabeca '+cab.toFixed(2)+' piso '+h.toFixed(2));}
        const o=lugarLivre(a.f[0]+c*.8,a.f[1]+s_*.8,a.f[2]-a.f[4]);S.x=o.x;S.y=o.y;S.z=o.z;assento.volta=[o.x,o.y,o.z];levantar();if(!cabe(S.x,S.y,S.z))lev.push(n+' '+i)});O.assentos=assentos.length;O.ruins=ruins.slice(0,25);O.nruins=ruins.length;O.levantar=lev.slice(0,10);
      // C: lugares
      O.lugares=LUGARES.map(l=>{ir(l[0]);return l[0]+' '+cabe(S.x,S.y,S.z)+' '+Math.hypot(S.x-l[3],S.y-l[4]).toFixed(1)});
      // D: caminhadas aleatórias
      let passos=0,atr=0,abaixo=0,maxp=0,ex=[],presos=0;const t0=performance.now();
      for(let w=0;w<90;w++){if(w<LUGARES.length*4)ir(LUGARES[w%LUGARES.length][0]);else{Object.assign(S,lugarLivre(10+rnd()*236,10+rnd()*236,chao(0,0,0)));const X=10+rnd()*236,Y=10+rnd()*236;Object.assign(S,lugarLivre(X,Y,chao(X,Y,alt(X,Y)+1.2)))}
        queda=0;vel2.x=vel2.y=0;voar(w%6===5);let xi=S.x,yi=S.y;for(const k in tec)delete tec[k];
        for(let i=0;i<260;i++){if(i%35===0){for(const k in tec)delete tec[k];tec.w=1;if(rnd()<.4)tec.shift=1;if(rnd()<.3)tec.a=1;S.g+=(rnd()-.5)*200;S.i=(rnd()-.5)*50;if(!S.voo&&noChao&&rnd()<.5){queda=-4.6;noChao=false}}
          mover(i%7===0?.05:1/30);passos++;if(!S.voo&&noChao){const h=S.z+1.2-raio(S.x,S.y,S.z+1.2,0,0,-1,1.3);if(h>S.z+.09){O.enterrado=(O.enterrado||0)+1;(O.exe=O.exe||[]).length<12&&O.exe.push([S.x,S.y,S.z,h].map(v=>v.toFixed(2)).join(' '))}}const p=pen(S.x,S.y,S.z);if(p>maxp)maxp=p;if(p>.06){atr++;if(ex.length<14)ex.push([S.x.toFixed(2),S.y.toFixed(2),S.z.toFixed(2),p.toFixed(2),S.voo?'voo':noChao?'chao':'ar'].join(' '))}if(S.z<alt(S.x,S.y)-.06)abaixo++;if(!isFinite(S.x+S.y+S.z))O.nan=1}
        if(Math.hypot(S.x-xi,S.y-yi)<.3)presos++}
      for(const k in tec)delete tec[k];voar(false);O.andar={passos,atr,maxp:+maxp.toFixed(2),abaixo,presos,ms:+((performance.now()-t0)/passos).toFixed(2),ex};
      // E: carrinhos
      let cp=0,cn=0,dm=0;for(const m of moveis.values()){if(grupos[m.gi].a?.t!=='dirigir')continue;entrar(m);const x=m.no.position.x,y=m.no.position.y;for(let i=0;i<500;i++){if(i%60===0){for(const k in tec)delete tec[k];tec[rnd()<.85?'w':'s']=1;tec[rnd()<.5?'a':'d']=1}mover(1/30);cn++;const p=m.no.position;for(const e of[.95,-.95]){const q_=empurrar(p.x+Math.cos(m.g)*e,p.y+Math.sin(m.g)*e,p.z-m.h,[1.05,1.5],.8).mexeu;if(q_>.12){cp++;break}}}dm+=Math.hypot(m.no.position.x-x,m.no.position.y-y);sair();if(!cabe(S.x,S.y,S.z))O.saiu=(O.saiu||0)+1}O.carro={passos:cn,atravessou:cp,distancia:+(dm/6).toFixed(1)};for(const k in tec)delete tec[k];
      // F: alcance das interações a pé
      const semacesso=[];grupos.forEach((g,gi)=>{if(!g.a||g.a.t==='link')return;const n=moveis.get(gi),b=caixa[gi],p=n?n.no.position:{x:(b[0]+b[3])/2,y:(b[1]+b[4])/2,z:(b[2]+b[5])/2};let ok=false;for(let R_=.6;R_<5&&!ok;R_+=.6)for(let i=0;i<14&&!ok;i++){const X=p.x+Math.cos(i*.449)*R_,Y=p.y+Math.sin(i*.449)*R_;for(const dz of[-.6,.3,1.5,3]){const c=chao(X,Y,p.z-dz);if(!cabe(X,Y,c))continue;S.x=X;S.y=Y;S.z=c;assento=carro=null;$('painel').hidden=true;S.g=Math.atan2(p.y-Y,p.x-X)*57.3;S.i=Math.atan2(p.z-c-1.4,Math.hypot(p.x-X,p.y-Y))*57.3;perto();if(sug&&sug.gi===gi){ok=true;break}}}if(!ok)semacesso.push(g.a.t+' '+g.n.slice(0,16)+' '+[p.x,p.y,p.z].map(v=>v.toFixed(0)))});O.semacesso=semacesso;
      return JSON.stringify(O)})()
