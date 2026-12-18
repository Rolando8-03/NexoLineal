/* Mecanizado virtual. Las superficies son mallas en XYZ proyectadas como trazos SVG. */
'use strict';

function crearCabezal3D({escena, lapiz, project, camera, crearPieza}) {

  const svgNS='http://www.w3.org/2000/svg';
  const normalize=([x,y,z])=>{
    const distance=Math.hypot(x,y,z)||1;
    return [x/distance,y/distance,z/distance];
  };
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const key=normalize([-4,-5,7]), fill=normalize([6,3,5]);
  const tableBounce=normalize([-1,-4,-3.3]);
  const materials={
    laton:{color:[211,155,76],highlight:[255,232,174],gloss:22,metal:.84},
    moleteado:{color:[131,87,38],highlight:[243,191,106],gloss:19,metal:.77},
    acero:{color:[120,144,164],highlight:[226,243,251],gloss:31,metal:.84},
    grafito:{color:[42,49,62],highlight:[132,155,174],gloss:15,metal:.12},
    negro:{color:[47,58,69],highlight:[145,171,192],gloss:20,metal:.41}
  };

  function surface(parent,options={}) {
    const el=document.createElementNS(svgNS,'path');
    for(const [k,v] of Object.entries(options))el.setAttribute(k,v);
    parent.append(el);
    return el;
  }
  function shape(points){
    return 'M'+points.map(({x,y})=>x.toFixed(2)+' '+y.toFixed(2)).join('L')+'Z';
  }
  function lighting(eye){
    const half=light=>normalize(light.map((value,index)=>value+eye[index]));
    return [half(key),half(fill),half(tableBounce)];
  }
  function tone(normal,[h1,h2,h3],material,roughness=1) {
    const {color,highlight,gloss,metal}=material;
    const diffuse=.47+.45*Math.max(0,dot(normal,key))+.21*Math.max(0,dot(normal,fill));
    const shine=metal*roughness*(
      .63*Math.pow(Math.max(0,dot(normal,h1)),gloss)
      +.24*Math.pow(Math.max(0,dot(normal,h2)),gloss*.62)
      +.93*Math.pow(Math.max(0,dot(normal,h3)),gloss*.68)
    );
    const channels=color.map((value,i)=>Math.min(255,Math.round(value*diffuse+highlight[i]*shine*.64)));
    return 'rgb('+channels.join(',')+')';
  }
  function panel(parent,size,color){
    const {x1,x2,y1,y2,z1,z2}=size;
    const sliver=Math.min(.06,(z2-z1)/3);
    const coords=[
      [x1,y1+sliver,z1],[x2,y1+sliver,z1],[x2,y1,z1+sliver],[x2,y1,z2-sliver],
      [x2,y1+sliver,z2],[x1,y1+sliver,z2],[x1,y1,z2-sliver],[x1,y1,z1+sliver]
    ];
    const faces=[
      [[0,1,2,7],[0,-.7,-.7]],[[7,2,3,6],[0,-1,0]],[[6,3,4,5],[0,-.7,.7]]
    ];
    const front=faces.map(([indices,n])=>[indices,normalize(n),surface(parent)]);
    const sides=[
      [[coords[1],[x2,y2,z1],[x2,y2,z2],coords[4],coords[3],coords[2]],[1,0,0],surface(parent)],
      [[coords[5],coords[4],[x2,y2,z2],[x1,y2,z2]],[0,0,1],surface(parent)]
    ];
    return (x,y,z,light)=>{
      for(const [positions,normal,node] of [...front.map(([ids,n,node])=>[ids.map(i=>coords[i]),n,node]),...sides]){
        node.setAttribute('d',shape(positions.map(p=>project(x+p[0],y+p[1],z+p[2]))));
        node.setAttribute('fill',tone(normal,light,color));
      }
    };
  }
  function fastener(parent,offsetX,offsetZ,yFront){
    const base=surface(parent,{fill:'#3d301f',stroke:'#323845','stroke-width':.45});
    const disk=surface(parent,{fill:'url(#rig-laton)',stroke:'#e8c689','stroke-width':.55});
    const socket=surface(parent,{fill:'#2a2726'});
    const ring=(x,y,z,r,steps)=>Array.from({length:steps},(_,i)=>{
      const angle=Math.PI*2*i/steps;
      return project(x+offsetX+Math.cos(angle)*r,y+yFront,z+offsetZ+Math.sin(angle)*r);
    });
    return (x,y,z)=>{
      base.setAttribute('d',shape(ring(x,y,z,.090,18)));
      disk.setAttribute('d',shape(ring(x,y-.004,z,.074,18)));
      socket.setAttribute('d',shape(ring(x,y-.009,z,.035,6)));
    };
  }

  // Perfil torneado, medido desde el vértice que entra en contacto con el papel.
  // El tercer valor especifica el material del torno hasta el siguiente anillo.
  const profile=[
    [0,0,'grafito'],[.133,.026,'grafito'],[.192,.052,'acero'],
    [.24,.066,'acero'],[.34,.075,'acero'],[.43,.116,'laton'],
    [.50,.139,'laton'],[.59,.147,'laton'],[1.04,.147,'laton'],
    [1.13,.165,'laton'],[1.16,.197,'laton'],[1.20,.207,'moleteado'],
    [1.44,.207,'moleteado'],[1.48,.200,'laton'],[1.52,.165,'negro'],
    [1.59,.164,'laton'],[2.35,.164,'laton'],[2.39,.181,'acero'],
    [2.42,.183,'acero'],[2.45,.189,'laton'],[2.48,.191,'moleteado'],
    [2.66,.191,'laton'],[2.71,.175,'laton'],[2.74,.155,'acero'],[2.75,0,'laton']
  ];
  const sectors=36;
  const angles=Array.from({length:sectors},(_,i)=>{
    const theta=i*Math.PI*2/sectors;
    return [Math.cos(theta),Math.sin(theta)];
  });
  const strips=profile.slice(0,-1).map(([z,radius,name],ring)=>{
    const [upperZ,upperRadius]=profile[ring+1];
    const vertical=(radius-upperRadius)/(upperZ-z);
    const material=materials[name];
    return angles.map((_,i)=>{
      const middle=(i+.5)*Math.PI*2/sectors;
      const normal=normalize([Math.cos(middle),Math.sin(middle),vertical]);
      const facet=surface(lapiz,{'stroke-width':.29,'stroke-linejoin':'round'});
      return {facet,normal,material,knurl:name==='moleteado'&&i%2!==0,visible:null,color:null};
    });
  });

  const guide=crearPieza(escena,'carro del cabezal',['#233949','#102331','url(#rig-canto)']);
  const flange=panel(escena,{x1:-.41,x2:.41,y1:-.119,y2:.045,z1:-.354,z2:.389},materials.laton);
  const bolts=[-.295,.295].flatMap(x=>[-.23,.25].map(z=>fastener(escena,x,z,-.122)));
  escena.append(lapiz);

  let last;
  function posicionar({x,y,beamY,z,paperZ,lift}) {
    if(last&&x===last.x&&y===last.y&&lift===last.lift)return last.tip;
    const headZ=paperZ+.14*lift;
    const eye=normalize([camera[0]-x,camera[1]-y,camera[2]-z]);
    const light=lighting(eye);
    guide(x-.47,x+.47,beamY-.32,beamY+.12,z-.43,z+.427);
    const mountY=beamY-.23;
    flange(x,mountY,z,light);
    for(const bolt of bolts)bolt(x,mountY,z);

    const projected=profile.map(([height,radius,name])=>angles.map(([cos,sin],i)=>{
      const r=name==='moleteado'&&i%2!==0?radius-.008:radius;
      return project(x+cos*r,y+sin*r,headZ+height);
    }));
    for(let j=0;j<strips.length;j++){
      for(let i=0;i<sectors;i++){
        const side=strips[j][i];
        const {facet,normal,material,knurl}=side;
        const visible=dot(normal,eye)>-.009;
        if(side.visible!==visible){
          side.visible=visible;
          if(visible)facet.removeAttribute('display');
          else facet.setAttribute('display','none');
        }
        if(!visible)continue;
        const next=(i+1)%sectors;
        const color=tone(normal,light,material,knurl?.58:1);
        facet.setAttribute('d',shape([projected[j][i],projected[j][next],projected[j+1][next],projected[j+1][i]]));
        if(side.color!==color){
          side.color=color;
          facet.setAttribute('fill',color);
          facet.setAttribute('stroke',color);
        }
      }
    }
    const tip=project(x,y,headZ);
    last={x,y,lift,tip};
    return tip;
  }
  return {posicionar};
}
