/* Natural Earth relief, spherical projection and great-circle enterprise routes. */
const radians = Math.PI / 180;
const tau = Math.PI * 2;
const clamp = (x, min, max) => Math.max(min, Math.min(max, x));
const reliefURL = size => new URL(`./world/earth-${size}.webp`, import.meta.url).href;

const locations = {
  SanFrancisco: [-122.42, 37.78], NewYork: [-74.01, 40.71], Toronto: [-79.38, 43.65],
  MexicoCity: [-99.13, 19.43], SaoPaulo: [-46.63, -23.55], London: [-0.13, 51.51],
  Paris: [2.35, 48.86], Frankfurt: [8.68, 50.11], Dubai: [55.27, 25.20],
  Bengaluru: [77.59, 12.97], Singapore: [103.82, 1.35], Tokyo: [139.69, 35.68],
  Sydney: [151.21, -33.87], CapeTown: [18.42, -33.92], Lagos: [3.38, 6.52]
};
const connections = [
  ['NewYork','London'], ['Toronto','Frankfurt'], ['SanFrancisco','NewYork'], ['MexicoCity','SaoPaulo'],
  ['SaoPaulo','Paris'], ['London','Lagos'], ['CapeTown','Dubai'], ['Paris','Dubai'],
  ['Dubai','Bengaluru'], ['Bengaluru','Singapore'], ['Singapore','Tokyo'], ['Singapore','Sydney']
];
const sites = Object.fromEntries(Object.entries(locations).map(([name,[lon,lat]])=>{
  const a = lon*radians, b = lat*radians;
  return [name,[Math.cos(b)*Math.sin(a),Math.sin(b),Math.cos(b)*Math.cos(a)]];
}));
function routePoint(route, t) {
  const [a,b] = route.map(name=>sites[name]);
  const theta = Math.acos(clamp(a[0]*b[0]+a[1]*b[1]+a[2]*b[2],-1,1));
  const base = 1/Math.sin(theta);
  const u = Math.sin((1-t)*theta)*base, v = Math.sin(t*theta)*base;
  const height = 1.003 + Math.sin(t*Math.PI) * (.026+.064*theta);
  return [0,1,2].map(i=>(a[i]*u+b[i]*v)*height);
}
const paths = connections.map(route=>Array.from({length:93},(_,i)=>routePoint(route,i/92)));
const nodes = Object.values(sites).map(a=>a.map(n=>n*1.006));

const vertex = `
attribute vec2 position;
varying vec2 clip;
void main() {
  clip = position;
  gl_Position = vec4(position, 0., 1.);
}`;
const surface = `
precision highp float;
varying vec2 clip;
uniform vec2 resolution, angles;
uniform float radius;
uniform sampler2D relief;
const float pi=3.14159265359;
void main() {
  vec2 world = clip * resolution * .5 / radius;
  float rr = dot(world,world);
  if(rr>1.017) discard;
  if(rr>1.) {
    float edge = 1.-smoothstep(1.,1.017,rr);
    gl_FragColor=vec4(.45,.67,.78,.36*edge*edge);
    return;
  }
  float z = sqrt(max(0.,1.-rr));
  vec3 n=vec3(world,z);
  float tiltedY=n.y*cos(angles.y)+z*sin(angles.y);
  float tiltedZ=z*cos(angles.y)-n.y*sin(angles.y);
  float lon=atan(n.x,tiltedZ)+angles.x;
  float lat=asin(clamp(tiltedY,-1.,1.));
  vec2 uv=vec2(fract(lon/(2.*pi)+.5),.5-lat/pi);
  vec3 color=texture2D(relief,uv).rgb;
  float land = 1.-smoothstep(.01,.11,color.b-color.r);
  vec2 grid = abs(sin(vec2(lon*12.,lat*12.)));
  float thin = clamp(1.7/(radius*max(.25,z)),.001,.022);
  float engraving = 1.-smoothstep(thin,thin*2.1,min(grid.x,grid.y));
  color = mix(color,vec3(.78,.83,.80),engraving*mix(.22,.11,land));
  vec3 light=normalize(vec3(-.55,.72,.69));
  float direct=max(dot(n,light),0.);
  float illumination=.42+.68*direct;
  float fresnel=pow(1.-z,3.4);
  color=color*illumination+vec3(.16,.25,.30)*fresnel;
  float spec=pow(max(dot(n,normalize(light+vec3(0.,0.,1.))),0.),36.);
  color+=vec3(.16,.20,.21)*spec*(1.-land);
  gl_FragColor=vec4(color,1.);
}`;
const routeVert = `
attribute vec3 xyz;
uniform vec2 resolution, angles;
uniform float radius, dotSize;
varying vec3 view;
void main() {
  float x=xyz.x*cos(angles.x)-xyz.z*sin(angles.x);
  float z=xyz.z*cos(angles.x)+xyz.x*sin(angles.x);
  view=vec3(x,xyz.y*cos(angles.y)-z*sin(angles.y),xyz.y*sin(angles.y)+z*cos(angles.y));
  gl_Position=vec4(view.xy*radius*2./resolution,0.,1.);
  gl_PointSize=dotSize;
}`;
const routeFrag = `
precision highp float;
uniform vec4 paint;
uniform float pointStyle;
varying vec3 view;
void main(){
  float rr=dot(view.xy,view.xy);
  if(rr<1. && view.z<sqrt(1.-rr)-.001) discard;
  float opacity=1.;
  if(pointStyle>.5){
    float r=length(gl_PointCoord-.5)*2.;
    if(r>1.)discard;
    opacity=1.-smoothstep(.76,1.,r);
    if(pointStyle>1.5)opacity*=smoothstep(.46,.64,r);
  }
  gl_FragColor=vec4(paint.rgb,paint.a*opacity);
}`;
function program(gl, vs, fs) {
  const shaders=[vs,fs].map((source,index)=>{
    const shader=gl.createShader(index===0?gl.VERTEX_SHADER:gl.FRAGMENT_SHADER);
    gl.shaderSource(shader,source); gl.compileShader(shader);
    if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
    return shader;
  });
  const result=gl.createProgram();
  shaders.forEach(sh=>gl.attachShader(result,sh));
  gl.linkProgram(result);shaders.forEach(sh=>gl.deleteShader(sh));
  if(!gl.getProgramParameter(result,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(result));
  return result;
}
function makeWebGL(canvas) {
  const gl=canvas.getContext('webgl',{alpha:true,antialias:true,premultipliedAlpha:false,depth:false,powerPreference:'low-power'});
  if(!gl) return null;
  const globe=program(gl,vertex,surface), lines=program(gl,routeVert,routeFrag);
  const buffer=(data,usage=gl.STATIC_DRAW)=>{
    const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(data),usage);return b;
  };
  const vertices=buffer([-1,-1,1,-1,-1,1,1,1]);
  const track=buffer(paths.flat(2));
  const station=buffer(nodes.flat());
  const moving=buffer(new Float32Array(connections.length*3),gl.DYNAMIC_DRAW);
  const attr=(p,k)=>gl.getAttribLocation(p,k);
  const attrQuad=attr(globe,'position'),attrLine=attr(lines,'xyz');
  const globals=(p)=>Object.fromEntries(['resolution','angles','radius','paint','dotSize','pointStyle','relief'].map(k=>[k,gl.getUniformLocation(p,k)]));
  const gu=globals(globe),lu=globals(lines);
  const globeTexture=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,globeTexture);
  // The source is non-power-of-two; WebGL1 requires clamp and a non-mipmap filter.
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  const pointCache=new Float32Array(connections.length*3);
  const bind=(b,id,n)=>{gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(id);gl.vertexAttribPointer(id,n,gl.FLOAT,false,0,0);};
  const common=(u,w,h,r,yaw,tilt)=>{gl.uniform2f(u.resolution,w,h);gl.uniform1f(u.radius,r);gl.uniform2f(u.angles,yaw,tilt);};
  const marker=(rgba,pointSize,type)=>{gl.uniform4fv(lu.paint,rgba);gl.uniform1f(lu.dotSize,pointSize);gl.uniform1f(lu.pointStyle,type);};
  return {
    maxTexture: gl.getParameter(gl.MAX_TEXTURE_SIZE),
    texture(image){gl.bindTexture(gl.TEXTURE_2D,globeTexture);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,image);},
    draw(w,h,r,yaw,tilt,time,dpr){
      gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
      gl.disable(gl.BLEND);gl.useProgram(globe);common(gu,w,h,r,yaw,tilt);
      gl.bindTexture(gl.TEXTURE_2D,globeTexture);gl.uniform1i(gu.relief,0);
      bind(vertices,attrQuad,2);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);gl.disableVertexAttribArray(attrQuad);
      gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
      gl.useProgram(lines);common(lu,w,h,r,yaw,tilt);bind(track,attrLine,3);
      marker([.68,.84,.94,.85],1,0);
      paths.forEach((_,index)=>gl.drawArrays(gl.LINE_STRIP,index*93,93));
      bind(station,attrLine,3);marker([.03,.12,.19,.9],8.8*dpr,1);gl.drawArrays(gl.POINTS,0,nodes.length);
      marker([.87,.95,1.,1],7.2*dpr,2);gl.drawArrays(gl.POINTS,0,nodes.length);
      marker([.16,.55,.96,1],3.8*dpr,1);gl.drawArrays(gl.POINTS,0,nodes.length);
      connections.forEach((route,i)=>pointCache.set(routePoint(route,(time*(.055+i*.0015)+i*.317)%1),i*3));
      bind(moving,attrLine,3);gl.bufferSubData(gl.ARRAY_BUFFER,0,pointCache);
      marker([.9,.97,1.,.96],4.4*dpr,1);gl.drawArrays(gl.POINTS,0,connections.length);gl.disableVertexAttribArray(attrLine);
    },
    release(){[vertices,track,station,moving].forEach(b=>gl.deleteBuffer(b));gl.deleteProgram(globe);gl.deleteProgram(lines);gl.deleteTexture(globeTexture);}
  };
}

function makeSoftware(canvas) {
  const ctx=canvas.getContext('2d');
  if(!ctx)return null;
  const stencil=document.createElement('canvas'),out=stencil.getContext('2d');
  const source=document.createElement('canvas'),src=source.getContext('2d',{willReadFrequently:true});
  let pixels, projection, bitmap, lastKey;
  function project(a,yaw,tilt){
    const x=a[0]*Math.cos(yaw)-a[2]*Math.sin(yaw),z=a[2]*Math.cos(yaw)+a[0]*Math.sin(yaw);
    return [x,a[1]*Math.cos(tilt)-z*Math.sin(tilt),a[1]*Math.sin(tilt)+z*Math.cos(tilt)];
  }
  function visible(p){const d=p[0]*p[0]+p[1]*p[1];return d>=1 || p[2]>=Math.sqrt(1-d)-.001;}
  return {
    maxTexture:1536,
    texture(image){source.width=1024;source.height=512;src.drawImage(image,0,0,1024,512);pixels=src.getImageData(0,0,1024,512).data;lastKey=null;},
    draw(w,h,r,yaw,tilt,time,dpr){
      if(!pixels)return;
      const n=Math.min(520,Math.ceil(r*1.8));
      if(stencil.width!==n){
        stencil.width=stencil.height=n;
        bitmap=out.createImageData(n,n);projection=[];
        for(let y=0;y<n;y++)for(let x=0;x<n;x++){
          const vx=(x+.5-n/2)/(n/2),vy=(n/2-y-.5)/(n/2),sq=1-vx*vx-vy*vy;
          if(sq<=0)continue;
          const z=Math.sqrt(sq),light=.42+.68*Math.max(0,(-.55*vx+.72*vy+.69*z)/1.139);
          projection.push([4*(x+y*n),vx,vy,z,light]);
        }
        lastKey=null;
      }
      const key=[Math.round(yaw*170),Math.round(tilt*170)].join('/');
      if(key!==lastKey){
        for(const [i,x,y,z,light] of projection){
          const lat=Math.asin(clamp(y*Math.cos(tilt)+z*Math.sin(tilt),-1,1));
          const lon=Math.atan2(x,z*Math.cos(tilt)-y*Math.sin(tilt))+yaw;
          const px=Math.floor((lon/tau+1.5)*1024)%1024,py=clamp(Math.floor((.5-lat/Math.PI)*512),0,511);
          const j=4*(px+py*1024);for(let c=0;c<3;c++)bitmap.data[i+c]=pixels[j+c]*light;
          bitmap.data[i+3]=255;
        }
        out.putImageData(bitmap,0,0);lastKey=key;
      }
      ctx.clearRect(0,0,w,h);ctx.drawImage(stencil,w/2-r,h/2-r,2*r,2*r);
      const xy=p=>[w/2+r*p[0],h/2-r*p[1]];
      ctx.strokeStyle='rgba(179,216,240,.85)';ctx.lineWidth=Math.max(1,dpr);
      for(const path of paths){
        ctx.beginPath();let pen=false;
        for(const q of path){const p=project(q,yaw,tilt);if(!visible(p)){pen=false;continue;}const [x,y]=xy(p);if(pen)ctx.lineTo(x,y);else ctx.moveTo(x,y);pen=true;}
        ctx.stroke();
      }
      const dot=(v,size,fill)=>{const p=project(v,yaw,tilt);if(!visible(p))return;const [x,y]=xy(p);ctx.fillStyle=fill;ctx.beginPath();ctx.arc(x,y,size*dpr,0,tau);ctx.fill();};
      nodes.forEach(n=>{dot(n,3.9,'#f4faff');dot(n,2,'#2277c5');});
      connections.forEach((route,i)=>dot(routePoint(route,(time*(.055+i*.0015)+i*.317)%1),1.8,'white'));
    },
    release(){}
  };
}
function loadImage(url){
  return new Promise((resolve,reject)=>{const image=new Image();image.decoding='async';image.onload=()=>resolve(image);image.onerror=()=>reject(Error('World relief failed to load'));image.src=url;});
}
export function mountWorld(canvas){
  let renderer;
  try{renderer=makeWebGL(canvas);}catch{
    const fallback=canvas.cloneNode(false);canvas.replaceWith(fallback);canvas=fallback;
  }
  const software=!renderer;canvas.dataset.renderer=software?"software":"webgl";
  renderer ||= makeSoftware(canvas);
  if(!renderer)return {setProgress(){},destroy(){},ready:Promise.resolve(false)};
  let destroyed=false,visible=true,pointer=null,lastX=0,lastY=0,yawOffset=0,tiltOffset=0,progress=0,clock=0,last=0,raf=0,textureReady=false,dirty=true;
  const captions=[['NewYork','New York'],['London','London'],['Bengaluru','Bengaluru'],['Singapore','Singapore']].map(([key,name])=>{
    const label=document.createElement('span');label.className='map-city';label.textContent=name;label.setAttribute('aria-hidden','true');canvas.parentElement.append(label);return [sites[key],label];
  });
  function positionLabels(w,h,r,yaw,tilt,ratio){
    for(const [a,el] of captions){
      const x=a[0]*Math.cos(yaw)-a[2]*Math.sin(yaw),z=a[2]*Math.cos(yaw)+a[0]*Math.sin(yaw);
      const y=a[1]*Math.cos(tilt)-z*Math.sin(tilt),front=a[1]*Math.sin(tilt)+z*Math.cos(tilt);
      el.hidden=front<.21||w/ratio<510;
      if(!el.hidden)el.style.transform='translate('+((w/2+r*x)/ratio+8)+'px,'+((h/2-r*y)/ratio+7)+'px)';
    }
  }
  function rotateKeys(event){
    const offset={ArrowLeft:[-.12,0],ArrowRight:[.12,0],ArrowUp:[0,-.1],ArrowDown:[0,.1]}[event.key];
    if(!offset)return;event.preventDefault();yawOffset+=offset[0];tiltOffset=clamp(tiltOffset+offset[1],-.65,.65);refresh();
  }
  canvas.addEventListener('keydown',rotateKeys);
  const reduce=window.matchMedia('(prefers-reduced-motion: reduce)');
  canvas.style.touchAction='pan-y';
  function paint(now){
    raf=0;if(destroyed||!visible||!textureReady)return;
    const dt=last?Math.min((now-last)/1000,.1):0;last=now;
    if(!reduce.matches)clock+=dt;
    const rect=canvas.getBoundingClientRect();
    if(!rect.width||!rect.height)return;
    const dpr=Math.min(window.devicePixelRatio||1,2,4096/Math.max(rect.width,rect.height));
    const w=Math.round(rect.width*dpr),h=Math.round(rect.height*dpr);
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;dirty=true;}
    // Scroll changes the sphere's true camera heading, elevation and distance.
    const yaw=(-11+progress*70)*radians+yawOffset+Math.sin(clock*.058)*.065;
    const tilt=(25-progress*12)*radians+tiltOffset;
    const radius=Math.min(w,h)*(.447+.05*progress);
    if(dirty||!reduce.matches)renderer.draw(w,h,radius,yaw,tilt,clock,dpr);
    positionLabels(w,h,radius,yaw,tilt,dpr);dirty=false;
    if(!reduce.matches)request();
  }
  function request(){if(!raf&&visible&&!destroyed)raf=requestAnimationFrame(paint);}
  function refresh(){dirty=true;request();}
  function down(e){if(e.button!==0)return;pointer=e.pointerId;lastX=e.clientX;lastY=e.clientY;canvas.setPointerCapture?.(pointer);}
  function move(e){if(e.pointerId!==pointer)return;yawOffset+=(lastX-e.clientX)*.006;tiltOffset=clamp(tiltOffset+(e.clientY-lastY)*.004,-.65,.65);lastX=e.clientX;lastY=e.clientY;refresh();}
  function up(e){if(e.pointerId===pointer)pointer=null;}
  canvas.addEventListener('pointerdown',down);canvas.addEventListener('pointermove',move);
  canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up);
  const resize=new ResizeObserver(refresh);resize.observe(canvas);
  const observer=new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;last=0;if(visible)refresh();else {cancelAnimationFrame(raf);raf=0;}});observer.observe(canvas);
  reduce.addEventListener?.('change',refresh);
  const small=loadImage(reliefURL(1536));
  const ready=small.then(image=>{
    if(destroyed)return false;
    renderer.texture(image);canvas.dataset.textureWidth=image.naturalWidth;textureReady=true;dirty=true;cancelAnimationFrame(raf);paint(performance.now());
    if(!software && renderer.maxTexture>=6144 && canvas.getBoundingClientRect().width>650){
      loadImage(reliefURL(6144)).then(master=>{if(!destroyed){renderer.texture(master);canvas.dataset.textureWidth=master.naturalWidth;refresh();}}).catch(()=>{});
    }
    canvas.dataset.worldReady='true';
    return true;
  }).catch(()=>{canvas.dataset.worldReady='false';return false;});
  return {
    ready,
    setProgress(value){const next=clamp(Number(value)||0,0,1);if(next!==progress){progress=next;refresh();}},
    destroy(){captions.forEach(([,e])=>e.remove());canvas.removeEventListener('keydown',rotateKeys);destroyed=true;cancelAnimationFrame(raf);observer.disconnect();resize.disconnect();reduce.removeEventListener?.('change',refresh);canvas.removeEventListener('pointerdown',down);canvas.removeEventListener('pointermove',move);canvas.removeEventListener('pointerup',up);canvas.removeEventListener('pointercancel',up);renderer.release();}
  };
}
