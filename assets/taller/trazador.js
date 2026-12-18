(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const ns = 'http://www.w3.org/2000/svg';
  const speed = .61;
  const clamp = n => Math.min(1, Math.max(0, n));
  const mix = (a,b,t) => a + (b-a)*t;
  const ease = t => t*t*(3-2*t);
  const home = {u:.08,v:.08};
  const {project, unproject, position}=crearTrazadorProyectado();
  const uv = (x,y) => ({u:.06+.88*(x+2.4)/6.6, v:.94-.88*(y+2)/6.4});
  const onPaper = ([x,y]) => { const p=uv(x,y);return project(p.u,p.v); };
  function element(tag,attrs,parent) {
    const node=document.createElementNS(ns,tag);
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value);
    parent.append(node);
    return node;
  }
  const ink=get('ink-layer');
  const outline=get('page-outline'), curl=get('curl-back'), curlShadow=get('curl-shadow');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const navy='#173455', blue='#205ec0', gold='#bf8019';
  const captions=[
    ['Ejemplo de sistema','<span class="brace">{</span><span>2<i>x</i> + <i>y</i> = 5<br><i>x</i> − <i>y</i> = 1</span>','sistemas','Sistemas lineales'],
    ['Ejemplo de vectores','<span><i class="vector-name">v</i> = (1, 3)<br><i class="vector-name">w</i> = (3, 1)</span>','vectores','Vectores en el espacio'],
    ['Ejemplo de secante','<span><i>f</i>(<i>x</i>) = 0.35<i>x</i><sup>2</sup> + 0.6</span>','numericos','Métodos numéricos']
  ];
  function caption(index) {
    const [title,math,id,name]=captions[index];
    get('example-title').textContent=title;
    get('formula').innerHTML=math;
    get('open-example').dataset.open=id;
    get('open-example').firstElementChild.textContent='Abrir en '+name;
  }
  const sample = (a,b,count,fn) => Array.from({length:count+1},(_,i)=>fn(mix(a,b,i/count)));
  const line = (a,b) => sample(0,1,24,t=>[mix(a[0],b[0],t),mix(a[1],b[1],t)]);
  const parabola = x=>.35*x*x+.6;
  function makeScene(index) {
    ink.replaceChildren();
    const strokes=[], marks=[];
    function stroke(points,color,start,end,width=2.6) {
      const pts=points.map(onPaper);
      const path=element('path',{d:pts.map(({x,y},i)=>(i?'L':'M')+x.toFixed(3)+' '+y.toFixed(3)).join(' '),stroke:color,'stroke-width':width,fill:'none','stroke-linecap':'round','stroke-linejoin':'round'},ink);
      const length=path.getTotalLength();
      path.style.strokeDasharray=length+' '+(length+.5);
      const record={path,length,start,end,progress:-1,first:uv(...points[0]),last:uv(...points.at(-1))};
      strokes.push(record);
      return pts;
    }
    function mark(node,time) {node.setAttribute('visibility','hidden');marks.push({node,time,shown:false});}
    function label(text,mathPoint,dx,dy,time,size=20) {
      const p=onPaper(mathPoint);
      const n=element('text',{x:p.x+dx,y:p.y+dy,fill:navy,'font-size':size,'font-family':'Georgia,serif','font-style':'italic','paint-order':'stroke',stroke:'#dfeaf6','stroke-width':2},ink);
      n.textContent=text;mark(n,time);
      if(text==='v'||text==='w'){
        const x=p.x+dx,y=p.y+dy-14;
        mark(element('path',{d:`M${x} ${y}h12l-3 -2`,fill:'none',stroke:navy,'stroke-width':1.3},ink),time);
      }
    }
    function arrow(points,color,time) {
      const p=points.at(-1),prev=points.at(-2),angle=Math.atan2(p.y-prev.y,p.x-prev.x)*180/Math.PI;
      mark(element('path',{d:'M0 0 -12 -4.7 -8 0 -12 4.7Z',fill:color,transform:`translate(${p.x} ${p.y}) rotate(${angle})`},ink),time);
    }
    function dot(coords,time) {
      const p=onPaper(coords);
      mark(element('circle',{cx:p.x,cy:p.y,r:5.4,fill:'#f4b33e',stroke:navy,'stroke-width':1.6},ink),time);
    }
    for (const [a,b,s,e,text,dx,dy] of [
      [[-2.4,0],[4.2,0],.12,.57,'x',3,15],
      [[0,-2],[0,4.4],.71,1.2,'y',-18,1]
    ]) {
      arrow(stroke(line(a,b),navy,s,e,1.9),navy,e);label(text,b,dx,dy,e);
    }
    for (const [axis,time] of [[0,.57],[1,1.2]]) {
      for (const value of [-2,-1,1,2,3,4]) {
        const point=axis===0?[value,0]:[0,value];
        const ends=(axis===0?[[value,-.065],[value,.065]]:[[-.055,value],[.055,value]]).map(onPaper);
        const [a,b]=ends;
        mark(element('path',{d:`M${a.x} ${a.y}L${b.x} ${b.y}`,stroke:navy,'stroke-width':.95,opacity:.78},ink),time);
        if (value===-1||value===1||value===3)label(String(value),point,axis===0?2:-13,axis===0?12:1,time,10);
      }
    }
    if(index===0){
      stroke(line([.3,4.4],[3.5,-2]),blue,1.36,2.6);
      stroke(line([-1,-2],[4.2,3.2]),gold,2.78,4);
      dot([2,1],4.4);label('(2, 1)',[2,1],13,5,4.46);
    }else if(index===1){
      for(const [end,color,s,e,symbol] of [[[1,3],blue,1.36,2.35,'v'],[[3,1],gold,2.56,3.55,'w']]){
        arrow(stroke(line([0,0],end),color,s,e,3),color,e);label(symbol,end,8,-5,e);
      }
      stroke(sample(Math.atan2(1,3),Math.atan2(3,1),24,t=>[.8*Math.cos(t),.8*Math.sin(t)]),navy,3.73,4.25,1.6);
      label('θ',[.55,.55],8,-2,4.25);
    }else{
      stroke(sample(-2.35,3.22,100,x=>[x,parabola(x)]),blue,1.35,2.82);
      const a=[.65,parabola(.65)],b=[3,parabola(3)];
      for (const [point,symbol,s,e] of [[a,'x₀',2.99,3.20],[b,'x₁',3.36,3.65]]){
        stroke(line([point[0],0],point),'#7793b1',s,e,1);
        dot(point,e);label(symbol,[point[0],0],-6,18,e);
      }
      stroke(line(b,a),gold,3.78,4.58);dot(a,4.58);dot(b,4.58);
    }
    return {strokes,marks};
  }
  function pageTurn(k){
    // Clip the unit square against u+v = limit, then project the folded edge.
    const limit=2*(1-k), corners=[[0,0],[1,0],[1,1],[0,1]];
    const visible=[], edge=[];
    for(let i=0;i<4;i++){
      const a=corners[i], b=corners[(i+1)%4], da=a[0]+a[1]-limit, db=b[0]+b[1]-limit;
      if(da<=0) visible.push(a);
      if((da<=0)!==(db<=0)){
        const t=da/(da-db), hit=[mix(a[0],b[0],t),mix(a[1],b[1],t)];
        visible.push(hit);edge.push(hit);
      }
    }
    const xy=p=>p.x+' '+p.y;
    outline.setAttribute('d',visible.length?'M'+visible.map(p=>xy(project(...p))).join('L')+'Z':'M0 0Z');
    if(edge.length!==2 || k===0 || k===1){curl.removeAttribute('d');curlShadow.removeAttribute('d');return;}
    const a=project(...edge[0]),b=project(...edge[1]), swell=Math.sin(k*Math.PI);
    const m={x:(a.x+b.x)/2,y:(a.y+b.y)/2};
    const d=`M${xy(a)} Q${m.x+16*swell} ${m.y-7*swell} ${xy(b)} Q${m.x-125*swell} ${m.y-124*swell} ${xy(a)}Z`;
    curl.setAttribute('d',d);curlShadow.setAttribute('d',d);curlShadow.setAttribute('transform','translate(5 10)');
  }
  class PlotterDirector {
    constructor(){
      this.index=0;this.paused=reduced.matches;this.offscreen=false;this.frame=0;
      this.catalogo=false;this.parqueo=0;this.pose={...home,lift:1};
      this.tick=this.tick.bind(this);this.select(0,true);this.updateButton();
    }
    select(index,preview=false){
      this.index=(index+3)%3;this.scene=makeScene(this.index);
      this.drawTime=[4.8,4.4,4.8][this.index];this.turnStart=this.drawTime+3.25;
      this.duration=this.turnStart+1.3;this.time=this.paused||preview||document.documentElement.dataset.interfaz==='clasica'?this.drawTime:0;
      this.captionIndex=this.index;caption(this.index);pageTurn(0);this.lastK=0;
      this.render();this.restart();
    }
    restart(){
      cancelAnimationFrame(this.frame);this.lastTime=null;
      if(!this.paused && !this.catalogo && !this.parqueo && !document.hidden && !this.offscreen && document.documentElement.dataset.interfaz!=='clasica') this.frame=requestAnimationFrame(this.tick);
    }
    cambiarVista(abierto,animar){
      if(this.catalogo===abierto)return;
      this.catalogo=abierto;
      cancelAnimationFrame(this.frame);
      cancelAnimationFrame(this.parqueo);
      if(abierto){
        this.poseLectura??=this.pose;
        pageTurn(0);this.lastK=0;
      }
      const origen=this.pose,destino=abierto?{...home,lift:1}:this.poseLectura;
      const mover=(p,levantar)=>{
        this.pose={u:mix(origen.u,destino.u,p),v:mix(origen.v,destino.v,p),
          lift:mix(origen.lift,destino.lift,levantar)};
        position(this.pose,this.pose.lift,0);
      };
      const terminar=()=>{
        this.parqueo=0;
        if(!this.catalogo){
          this.poseLectura=null;
          this.render();this.restart();
        }
      };
      if(!animar){mover(1,1);terminar();return;}
      const inicio=performance.now(), duracion=abierto?225:245;
      const paso=now=>{
        const avance=clamp((now-inicio)/duracion);
        const recorrido=abierto?ease(clamp((avance-.20)/.80)):ease(avance);
        const elevacion=abierto?ease(clamp(avance/.24)):ease(clamp((avance-.64)/.36));
        mover(recorrido,elevacion);
        if(avance<1)this.parqueo=requestAnimationFrame(paso);
        else terminar();
      };
      this.parqueo=requestAnimationFrame(paso);
    }
    tick(now){
      if(this.lastTime!==null) this.time+=speed*Math.min(.08,(now-this.lastTime)/1000);
      this.lastTime=now;
      if(this.time>=this.duration){this.select(this.index+1);return;}
      this.render();this.frame=requestAnimationFrame(this.tick);
    }
    render(){
      const t=this.time;let last=home,lastEnd=0,tip=home,lift=1,flash=0,inMotion=false;
      for(const s of this.scene.strokes){
        const progress=clamp((t-s.start)/(s.end-s.start));
        if(progress!==s.progress){
          s.path.style.strokeDashoffset=s.length*(1-progress);
          s.path.style.visibility=progress?'visible':'hidden';s.progress=progress;
        }
        if(!inMotion && t<s.end){
          if(t<s.start){
            const p=ease(clamp((t-lastEnd)/(s.start-lastEnd)));
            tip={u:mix(last.u,s.first.u,p),v:mix(last.v,s.first.v,p)};
            lift=Math.sin(Math.PI*p);
          }else{
            const pt=s.path.getPointAtLength(s.length*progress);
            tip=unproject(pt.x,pt.y);lift=0;flash=clamp(1-progress*11);
          }
          inMotion=true;
        }
        last=s.last;lastEnd=s.end;
      }
      for(const m of this.scene.marks){
        const shown=t>=m.time;
        if(m.shown!==shown){m.node.setAttribute('visibility',shown?'visible':'hidden');m.shown=shown;}
      }
      if(!inMotion){
        const target=this.index===0?uv(2,1):last;
        const p=ease(clamp((t-lastEnd)/.4)),ret=ease(clamp((t-this.drawTime-1.05)/1.05));
        tip={u:mix(mix(last.u,target.u,p),home.u,ret),v:mix(mix(last.v,target.v,p),home.v,ret)};
        lift=clamp(Math.sin(Math.PI*p)+ret*5);flash=this.index===0?clamp(1-Math.abs(t-4.4)*8):0;
      }
      this.pose={...tip,lift};
      position(tip,lift,flash);
      const phase=t-this.turnStart,k=ease(clamp((phase-.2)/.9));
      if(k!==this.lastK){pageTurn(k);this.lastK=k;}
      get('example').classList.toggle('changing',phase>.3 && phase<.64);
      if(phase>=.56 && this.captionIndex===this.index){this.captionIndex=(this.index+1)%3;caption(this.captionIndex);}
    }
    updateButton(){
      const btn=get('pause'),label=this.paused?'Reproducir animación':'Pausar animación';
      btn.setAttribute('aria-label',label);btn.title=label;btn.querySelector('use').setAttribute('href',this.paused?'#i-play':'#i-pause');
    }
    toggle(){this.paused=!this.paused;this.updateButton();this.restart();}
  }
  const director=new PlotterDirector();
  get('prev').onclick=()=>director.select(director.index-1);
  get('next').onclick=()=>director.select(director.index+1);
  get('pause').onclick=()=>director.toggle();
  document.addEventListener('visibilitychange',()=>director.restart());
  document.addEventListener('nexo:catalogo',({detail})=>director.cambiarVista(detail.abierto,detail.animar));
  new IntersectionObserver(([entry])=>{director.offscreen=!entry.isIntersecting;director.restart();}).observe(get('titulo'));
  document.addEventListener('nexo:interfaz',()=>{
    if(!director.catalogo&&document.documentElement.dataset.interfaz==='clasica')director.select(director.index,true);
    else director.restart();
  });
  reduced.addEventListener('change',()=>{
    director.paused=reduced.matches;
    if(!director.catalogo)director.select(director.index);
    director.updateButton();
  });
})();
