// Review implementation only. One view shared by compact and expanded maps.
const WIDTH=1000,HEIGHT=788,MAX_ZOOM=3;
const clamp=(value,min,max)=>Math.max(min,Math.min(max,value));
export function createMapViewport(){
 let zoom=1,cx=WIDTH/2,cy=HEIGHT/2,dispose=()=>{};
 return {
  connect(root){
   dispose();
   const maps=[...root.querySelectorAll('.regional-map')],controls=[...root.querySelectorAll('.map-viewport-controls')],listeners=[];
   let dragging=null,dragged=false;
   const on=(target,name,fn,options)=>{target.addEventListener(name,fn,options);listeners.push(()=>target.removeEventListener(name,fn,options));};
   const apply=()=>{
    const w=WIDTH/zoom,h=HEIGHT/zoom;
    cx=clamp(cx,w/2,WIDTH-w/2);cy=clamp(cy,h/2,HEIGHT-h/2);
    maps.forEach(map=>{map.setAttribute('viewBox',`${cx-w/2} ${cy-h/2} ${w} ${h}`);map.dataset.zoomed=String(zoom>1);});
    controls.forEach(control=>{control.querySelector('output').textContent=`${Math.round(zoom*100)}%`;control.querySelector('[data-map-zoom="out"]').disabled=zoom===1;control.querySelector('[data-map-zoom="in"]').disabled=zoom===MAX_ZOOM;});
   };
   const change=(next,anchor)=>{
    const old=zoom;zoom=clamp(Math.round(next*100)/100,1,MAX_ZOOM);
    if(anchor){cx=anchor.x-(anchor.x-cx)*old/zoom;cy=anchor.y-(anchor.y-cy)*old/zoom;}
    apply();
   };
   for(const control of controls) on(control,'click',event=>{
    const button=event.target.closest('[data-map-zoom]');if(!button)return;
    if(button.dataset.mapZoom==='fit'){zoom=1;cx=WIDTH/2;cy=HEIGHT/2;apply();}
    else change(zoom+(button.dataset.mapZoom==='in'?.25:-.25));
   });
   for(const map of maps){
    on(map,'keydown',event=>{
     if(event.target!==map)return;
     const step=70/zoom;
     if(['+','=','-','_','Home','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key)) event.preventDefault();else return;
     if(['+','='].includes(event.key))change(zoom+.25);
     else if(['-','_'].includes(event.key))change(zoom-.25);
     else if(event.key==='Home'){zoom=1;cx=WIDTH/2;cy=HEIGHT/2;apply();}
     else{if(event.key==='ArrowLeft')cx-=step;if(event.key==='ArrowRight')cx+=step;if(event.key==='ArrowUp')cy-=step;if(event.key==='ArrowDown')cy+=step;apply();}
    });
    on(map,'wheel',event=>{
     if(!event.ctrlKey&&!event.metaKey)return;
     event.preventDefault();
     const matrix=map.getScreenCTM();if(!matrix)return;
     const p=new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse());
     change(zoom+(event.deltaY<0?.1:-.1),p);
    },{passive:false});
    on(map,'pointerdown',event=>{
     if(zoom===1||event.button!==0||event.isPrimary===false||event.target.closest('button'))return;
     dragging={id:event.pointerId,x:event.clientX,y:event.clientY,cx,cy,scale:map.getScreenCTM()?.a||1,map};dragged=false;
     map.classList.add('is-panning');
    });
    on(map,'pointermove',event=>{
     if(!dragging||dragging.map!==map||dragging.id!==event.pointerId)return;
     const dx=event.clientX-dragging.x,dy=event.clientY-dragging.y;
     if(Math.hypot(dx,dy)<4&&!dragged)return;
     dragged=true;if(!map.hasPointerCapture(event.pointerId))map.setPointerCapture(event.pointerId);event.preventDefault();cx=dragging.cx-dx/dragging.scale;cy=dragging.cy-dy/dragging.scale;apply();
    });
    const end=event=>{if(dragging?.map!==map||dragging.id!==event.pointerId)return;dragging=null;map.classList.remove('is-panning');if(map.hasPointerCapture(event.pointerId))map.releasePointerCapture(event.pointerId);};
    for(const type of ['pointerup','pointercancel','lostpointercapture'])on(map,type,end);
    on(map,'click',event=>{if(dragged){event.preventDefault();event.stopImmediatePropagation();dragged=false;}},true);
    on(map,'focusin',event=>{
     if(zoom===1||event.target===map)return;
     const target=event.target.closest('[data-desk-region],foreignObject');if(!target)return;
     const bounds=target.getBBox();cx=bounds.x+bounds.width/2;cy=bounds.y+bounds.height/2;apply();
    });
   }
   apply();
   dispose=()=>{for(const remove of listeners)remove();if(dragging)dragging.map.classList.remove('is-panning');dragging=null;};
  },
  stop(){dispose();}
 };
}
