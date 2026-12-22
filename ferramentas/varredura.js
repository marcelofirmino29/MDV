// Executado por testar.py dentro da página. Devolve um JSON com os resultados.
(()=>{const O={},S=estado,pen=(x,y,z)=>empurrar(x,y,z,CORPO,RC-.04).mexeu;let rnd=(()=>{let a=7;return()=>{a=(a*16807)%2147483647;return a/2147483647}})();
const ruim={},niveis=[0,1.6,3.2];let pts=0,pas=0,ent=0,cai=0,atrav=0;const t0=performance.now();for(const k in tec)delete tec[k];
      for(let X=3;X<253;X+=2.1)for(let Y=3;Y<253;Y+=2.1){const usados=[];for(const nz of niveis){const z=chao(X,Y,alt(X,Y)+.6+nz);if(z<19.5||usados.some(u=>Math.abs(u-z)<.2)||!cabe(X,Y,z))continue;usados.push(z);pts++;
        for(let d=0;d<360;d+=45){Object.assign(S,{x:X,y:Y,z,g:d,i:0});queda=0;vel2.x=vel2.y=0;noChao=true;tec.w=1;
          for(let i=0;i<22;i++){const zx=S.z;mover(.05);pas++;if(noChao){const h=S.z+1.2-raio(S.x,S.y,S.z+1.2,0,0,-1,1.3);if(h>S.z+.09){ent++;const k=(S.x>>3)*8+','+(S.y>>3)*8;ruim[k]=ruim[k]||[0,S.x.toFixed(2)+' '+S.y.toFixed(2)+' '+S.z.toFixed(2)+' topo '+h.toFixed(2)+' '+(achado>=0?pecas.indexOf(pecas[TP[achado]])+grupos[pecas[TP[achado]][1]].n.slice(0,14):'terreno')];ruim[k][0]++;break}}
            if(empurrar(S.x,S.y,S.z,CORPO,RC-.09).mexeu>.05)atrav++;if(S.z<alt(S.x,S.y)-.08)cai++}}}}
      delete tec.w;O.varredura={pontos:pts,passos:pas,enterrado:ent,dentroDeParede:atrav,abaixoDoTerreno:cai,s:((performance.now()-t0)/1000).toFixed(0)};O.ruim=Object.values(ruim).sort((a,b)=>b[0]-a[0]).slice(0,25);
      // praça amarela, vindo de todos os lados
      O.praca=[0,45,90,135,180,225,270,315].map(d=>{const a=d/57.3;Object.assign(S,{x:52-Math.cos(a)*13,y:151-Math.sin(a)*15,g:d,i:0});S.z=chao(S.x,S.y,21.4);queda=0;vel2.x=vel2.y=0;noChao=true;tec.w=1;let mz=0;for(let i=0;i<150;i++){mover(.04);mz=Math.max(mz,S.z)}delete tec.w;return d+': subiu a '+mz.toFixed(2)});
      return JSON.stringify(O)})()
