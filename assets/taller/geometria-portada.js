/* The SVG and the workstation render share Blender's camera and coordinates. */
function crearTrazadorProyectado() {
  'use strict';

  const get = id => document.getElementById(id);
  const {viewBox, matrix, bed, eye} = JSON.parse(get('camara-portada').textContent);
  const {halfWidth, halfDepth, paperZ, railX, railZ, bridgeZ} = bed;
  const [, , width, height] = viewBox;
  const [columnX, columnY, , denominator] = matrix;
  const dot = (row,x,y,z) => row[0]*x+row[1]*y+row[2]*z+row[3];
  const projectWorld = (x,y,z) => {
    const w = dot(denominator,x,y,z);
    return {x:(1+dot(columnX,x,y,z)/w)*width/2,y:(1-dot(columnY,x,y,z)/w)*height/2};
  };
  const worldX = u => halfWidth*(2*u-1);
  const worldY = v => halfDepth*(1-2*v);
  const project = (u,v) => projectWorld(worldX(u),worldY(v),paperZ);

  function unproject(x,y) {
    const sx = 2*x/width-1, sy = 1-2*y/height;
    const a = columnX[0]-sx*denominator[0], b = columnX[1]-sx*denominator[1];
    const c = columnY[0]-sy*denominator[0], d = columnY[1]-sy*denominator[1];
    const e = sx*(denominator[2]*paperZ+denominator[3])-columnX[2]*paperZ-columnX[3];
    const f = sy*(denominator[2]*paperZ+denominator[3])-columnY[2]*paperZ-columnY[3];
    const determinant = a*d-b*c;
    return {u:.5+(e*d-b*f)/(2*halfWidth*determinant), v:.5-(a*f-e*c)/(2*halfDepth*determinant)};
  }

  const ns = 'http://www.w3.org/2000/svg';
  function append(parent,tag,attrs={}) {
    const node=document.createElementNS(ns,tag);
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value);
    parent.append(node);
    return node;
  }
  const coord = point => point.x.toFixed(2)+' '+point.y.toFixed(2);
  const line = (a,b) => 'M'+coord(a)+'L'+coord(b);
  const polygon = points => 'M'+points.map(p=>coord(projectWorld(...p))).join('L')+'Z';
  const plane = (l,r,back,front,z) => [[l,front,z],[r,front,z],[r,back,z],[l,back,z]];
  const paperPath = 'M'+[[0,0],[1,0],[1,1],[0,1]].map(([u,v])=>coord(project(u,v))).join('L')+'Z';
  get('page-outline').setAttribute('d',paperPath);
  get('sheet-shade').setAttribute('d',paperPath);

  const thin=[], thick=[];
  for (const [axis,count] of [[0,40],[1,28]]) {
    for (let i=1;i<count;i++) {
      const step=i/count, bounds=[.012,.988];
      const points=bounds.map(e=>axis===0?project(step,e):project(e,step));
      (i%5===0?thick:thin).push(line(...points));
    }
  }
  get('sheet-grid-minor').setAttribute('d',thin.join(''));
  get('sheet-grid-major').setAttribute('d',thick.join(''));

  const supports = get('soportes-puente'), gantry = get('gantry-y');
  const bridgeShadow = get('sombra-puente'), cableLayer = get('cable-capa');
  const tipShadow=get('tip-shadow'), contact=get('contact');
  const punta=get('punta-proyectada');
  const cableParts=[...cableLayer.querySelectorAll('path')];
  const steel=['url(#rig-canto)','url(#rig-lateral)','url(#rig-plateado)'];
  const dark=['#122537','#07131f','url(#rig-canto)'];
  const blue=['url(#rig-cobalto)','#132f50','url(#rig-azul-luz)'];
  const gasket=['#102031','#071320','#263548'];

  function machinedPart(parent,name,colors) {
    const group=append(parent,'g',{'data-pieza':name});
    const faces=colors.map(fill=>append(group,'path',{fill,stroke:'#132537','stroke-width':.85}));
    return (x1,x2,y1,y2,z1,z2) => {
      const bottom=plane(x1,x2,y2,y1,z1), top=plane(x1,x2,y2,y1,z2);
      faces[0].setAttribute('d',polygon([bottom[0],bottom[1],top[1],top[0]]));
      faces[1].setAttribute('d',polygon([bottom[1],bottom[2],top[2],top[1]]));
      faces[2].setAttribute('d',polygon(top));
    };
  }
  function screw(parent) {
    const use=append(parent,'use',{href:'#rig-tornillo'});
    return (x,y,z,scale=1)=>use.setAttribute('transform','translate('+coord(projectWorld(x,y,z))+') scale('+scale+')');
  }
  function bearing(x,name) {
    const group=append(supports,'g',{'data-guia':name});
    const shadow=append(group,'path',{fill:'#0a1929',opacity:.57,filter:'url(#rig-contacto)'});
    const foot=machinedPart(group,'patín',gasket);
    const plate=machinedPart(group,'placa de fijación',steel);
    const brace=append(group,'path',{fill:'url(#rig-lateral)',stroke:'#1f3345','stroke-width':.9});
    const column=machinedPart(group,'montante',steel);
    const cap=machinedPart(group,'mordaza',blue);
    const screws=Array.from({length:4},()=>screw(group));
    return y=>{
      const shaft=railZ+.22;
      shadow.setAttribute('d',polygon(plane(x-.38,x+.43,y+.51,y-.54,railZ)));
      foot(x-.276,x+.276,y-.40,y+.40,railZ,railZ+.13);
      plate(x-.33,x+.33,y-.43,y+.43,railZ+.11,railZ+.24);
      brace.setAttribute('d',polygon([[x+.185,y-.39,shaft],[x+.185,y+.24,shaft],
        [x+.185,y+.24,bridgeZ-.24],[x+.185,y-.015,bridgeZ-.04]]));
      column(x-.19,x+.19,y-.18,y+.21,shaft,bridgeZ+.22);
      cap(x-.34,x+.34,y-.235,y+.24,bridgeZ-.37,bridgeZ+.25);
      for (let i=0;i<2;i++){
        const sign=i===0?-1:1;
        screws[i](x+sign*.236,y-.31,railZ+.278,.76);
        screws[i+2](x+sign*.231,y+.06,bridgeZ+.29,.78);
      }
    };
  }

  const left=bearing(-railX,'izquierda'), right=bearing(railX,'derecha');
  const body=machinedPart(gantry,'puente de aluminio',blue);
  const bottomTrim=machinedPart(gantry,'bisel bajo',steel);
  const upperTrim=machinedPart(gantry,'bisel alto',steel);
  const inset=append(gantry,'path',{fill:'url(#rig-azul-inset)',stroke:'#6e9abe','stroke-opacity':.55,'stroke-width':.7});
  const ribs=[
    [+.151,'#83c4e6',.72],[+.126,'#144868',.75],[+.097,'#72accb',.48],
    [-.089,'#74a9c3',.50],[-.133,'#11283e',.73],[-.163,'#6184a0',.56]
  ].map(([z,stroke,opacity])=>[z,append(gantry,'path',{fill:'none',stroke,'stroke-opacity':opacity,'stroke-width':.73})]);
  const ticks=append(gantry,'path',{fill:'none',stroke:'#c9e6f5','stroke-opacity':.7,'stroke-width':.63});
  const motor=machinedPart(gantry,'motor',dark);
  const motorCover=machinedPart(gantry,'tapa del motor',steel);
  const motorScrews=[screw(gantry),screw(gantry)];
  const motorRibs=append(gantry,'path',{fill:'none',stroke:'#809bb0','stroke-opacity':.65,'stroke-width':.68});
  const motorCollar=machinedPart(gantry,'acople del motor',steel);

  const facePoint = (x,y,z) => projectWorld(x,y-.277,z);
  function updateBridge(y) {
    const z=bridgeZ, start=-railX-.14, end=railX+.14;
    body(start,end,y-.27,y+.26,z-.304,z+.31);
    bottomTrim(start,end,y-.289,y-.259,z-.305,z-.259);
    upperTrim(start,end,y-.286,y-.249,z+.224,z+.27);
    inset.setAttribute('d',polygon([[start,y-.275,z-.24],[end,y-.275,z-.24],
      [end,y-.275,z+.185],[start,y-.275,z+.185]]));
    for(const [level,rib] of ribs)rib.setAttribute('d',line(facePoint(start,y,z+level),facePoint(end,y,z+level)));
    const graduations=[];
    for(let i=0;i<131;i++){
      const x=-5.82+i*.0895;
      graduations.push(line(facePoint(x,y,z-.197),facePoint(x,y,z-(i%10===0?.013:i%5===0?.068:.116))));
    }
    ticks.setAttribute('d',graduations.join(''));
    motor(-7.38,-6.11,y-.32,y+.37,z-.34,z+.52);
    motorCover(-7.47,-7.32,y-.36,y+.408,z-.388,z+.58);
    motorCollar(-6.24,-5.978,y-.29,y+.32,z-.327,z+.46);
    motorScrews[0](-7.38,y-.21,z+.617,.72);
    motorScrews[1](-7.38,y+.27,z+.617,.72);
    motorRibs.setAttribute('d',Array.from({length:13},(_,i)=>{
      const p=-7.27+i*.073;
      return line(projectWorld(p,y-.28,z+.527),projectWorld(p,y+.308,z+.527));
    }).join(''));
    bridgeShadow.setAttribute('d',polygon(plane(-railX-.15,railX+.15,y-.26,y-.97,railZ)));
  }

  const head=crearCabezal3D({
    escena:get('carriage-x'), lapiz:get('pen-stylus'), project:projectWorld, camera:eye,
    crearPieza:machinedPart
  });
  let vistaAnterior;
  function position({u,v}, lift, flash) {
    const x=worldX(u), y=worldY(v);
    // The stylus sits against the front face, clear of the beam and its guide.
    const beamY=Math.min(3.16,y+.44);
    if (vistaAnterior!==beamY){
      left(beamY);right(beamY);updateBridge(beamY);
      vistaAnterior=beamY;
    }
    const surface=projectWorld(x,y,paperZ);
    const tip=head.posicionar({x,y,beamY,z:bridgeZ,paperZ,lift});
    punta.setAttribute('cx',tip.x);
    punta.setAttribute('cy',tip.y);

    const a=projectWorld(-6.40,beamY+.25,bridgeZ+.50);
    const b=projectWorld(-5.98,beamY+.51,bridgeZ+1.61);
    const c=projectWorld(x-.69,beamY+.48,bridgeZ+1.45);
    const d=projectWorld(x+.32,beamY+.33,bridgeZ+1.27);
    const e=projectWorld(x+.46,beamY+.21,bridgeZ+.88);
    const f=projectWorld(x+.36,beamY-.17,bridgeZ+.42);
    const cable='M'+coord(a)+'C'+coord(b)+' '+coord(c)+' '+coord(d)+'C'+coord(e)+' '+coord(e)+' '+coord(f);
    for(const part of cableParts)part.setAttribute('d',cable);
    tipShadow.setAttribute('transform',`translate(${surface.x+2} ${surface.y+1})`);
    tipShadow.setAttribute('opacity',.4-lift*.20);
    contact.setAttribute('transform',`translate(${surface.x} ${surface.y})`);
    contact.setAttribute('opacity',flash);
  }

  return {project,unproject,position};
}
