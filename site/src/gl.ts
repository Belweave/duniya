/// A small WebGL2 painter: instanced shapes, one sun with a shadow, lamps, and an ink line where one thing meets the next.
/// Two pictures come of every pass: the painted one, and one that says which thing each dot belongs to.
import { meshes, type Shape } from "./mesh"

export const FLOATS = 20
const LIGHTS = 14
export const RIPPLES = 6
export type M4 = Float32Array

type Rows = { buf: Float32Array; n: number }
/// Instances, written straight into one block of floats per shape, so that a frame makes no garbage.
export class Batch {
  rows = Object.fromEntries(Object.keys(meshes).map(k => [k, { buf: new Float32Array(FLOATS * 16), n: 0 }])) as Record<Shape, Rows>
  clear() { for (const k in this.rows) this.rows[k as Shape].n = 0 }
  next(shape: Shape): [Float32Array, number] {
    const r = this.rows[shape]
    if ((r.n + 1) * FLOATS > r.buf.length) { const big = new Float32Array(r.buf.length * 2); big.set(r.buf); r.buf = big }
    return [r.buf, r.n++ * FLOATS]
  }
}

export function mul(a: M4, b: M4): M4 {
  const o = new Float32Array(16)
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r]! * b[c * 4]! + a[4 + r]! * b[c * 4 + 1]! + a[8 + r]! * b[c * 4 + 2]! + a[12 + r]! * b[c * 4 + 3]!
  return o
}
export function lookAt(e: number[], t: number[]): M4 {
  let zx = e[0]! - t[0]!, zy = e[1]! - t[1]!, zz = e[2]! - t[2]!
  let l = Math.hypot(zx, zy, zz); zx /= l; zy /= l; zz /= l
  let xx = zz, xz = -zx; l = Math.hypot(xx, xz); xx /= l; xz /= l
  const yx = zy * xz, yy = zz * xx - zx * xz, yz = -zy * xx
  return new Float32Array([xx, yx, zx, 0, 0, yy, zy, 0, xz, yz, zz, 0, -(xx * e[0]! + xz * e[2]!), -(yx * e[0]! + yy * e[1]! + yz * e[2]!), -(zx * e[0]! + zy * e[1]! + zz * e[2]!), 1])
}
/// `sx`, `sy` slide the picture across the screen without turning the camera.
export function lens(fov: number, aspect: number, near: number, far: number, sx = 0, sy = 0): M4 {
  const f = 1 / Math.tan(fov / 2), m = new Float32Array(16)
  m[0] = f / aspect; m[5] = f; m[8] = -sx; m[9] = -sy; m[10] = (far + near) / (near - far); m[11] = -1; m[14] = 2 * far * near / (near - far)
  return m
}
function ortho(s: number, near: number, far: number): M4 {
  const m = new Float32Array(16); m[0] = 1 / s; m[5] = 1 / s; m[10] = 2 / (near - far); m[14] = (far + near) / (near - far); m[15] = 1
  return m
}

const inst = `
layout(location=0) in vec3 aPos; layout(location=1) in vec3 aNor;
layout(location=2) in vec4 r0; layout(location=3) in vec4 r1; layout(location=4) in vec4 r2;
layout(location=5) in vec4 aCol; layout(location=6) in vec4 aEx;
uniform mat4 uVP; uniform float uT; uniform vec4 uTouch, uDrop, uPoke; uniform vec2 uWob;
// the great drop: drawn out or pressed flat (x), leaning (y, z), letting go of a smaller one (w), and rung like a bell where it is touched
vec3 liquid(vec3 l){
  float h=l.y/1.28, a=atan(l.x,l.z), r=length(l.xz), up=sin(clamp(h,0.,1.)*3.1416);
  float s=1.+uDrop.x; l.y=.5+(l.y-.5)*s; l.xz/=sqrt(s);
  l.xz*=1.+up*(.012*sin(3.*a+uT*2.1)+.014*sin(2.*a-uT*1.3+h*5.)+uWob.x*cos(2.*(a-uWob.y))*.5)+.018*sin(h*7.-uT*2.6)*up;
  l.xz+=uDrop.yz*h*h;
  l.y-=uDrop.w*exp(-r*r*46.)*step(h,.5);
  vec3 q=normalize(vec3(l.x,l.y-.5,l.z)+1e-5); float d=distance(q,uPoke.xyz), t=uPoke.w;
  float w=sin(d*15.-t*15.)*exp(-t*1.9)*smoothstep(0.,.25,t*2.6-d)*exp(-d*.7); return l+q*w*.034;
}
float wind(vec2 p){ return sin(uT*1.7+p.y*.6+p.x*.3)*.6+sin(uT*2.9+p.x*.9-p.y*.4)*.25+sin(uT*.6+p.x*.1)*.5; }
vec3 place(){
  vec3 l=aPos; float m=aCol.w;
  if(m>6.5&&m<7.5&&aEx.z<.5) l=liquid(l);
  else if(m>11.5&&m<12.5) l.y+=sin(l.x*11.+uT*4.3+r0.w)*.03*l.z*l.z;
  else if(m>8.5&&m<9.5){ float k=-l.y; l.z+=(sin(l.y*5.+uT*5.2+aEx.z+l.x*2.)*.7+sin(l.y*2.3+uT*3.1+aEx.z)*.5)*aEx.w*k; } // cloth, held along its upper edge
  else if(m>9.5&&m<10.5){ float k=min(1.,-l.y/.7); float q=mix(aEx.w,aEx.z,smoothstep(-.45,.45,l.x)); l.z+=k*q*(q>0.?smoothstep(-1.1,.5,l.z):smoothstep(1.1,-.5,l.z)); } // a skirt, pushed by the knee on either side
  vec4 p=vec4(l,1.); vec3 w=vec3(dot(r0,p),dot(r1,p),dot(r2,p));
  float g=m>1.5&&m<2.5?max(0.,w.y-.5)*.02:m>12.5&&m<13.5?max(0.,l.y)*aEx.z:m>8.5&&m<9.5||m>11.5&&m<12.5?.06:0.; // how far it gives to the wind
  if(g>0.){ float f=wind(w.xz); w.x+=f*g; w.z+=(cos(uT*1.3+w.x*.5)*.7+f*.3)*g;
    vec2 d=w.xz-uTouch.xy; float r=length(d)+1e-4; w.xz+=d/r*exp(-(r-uTouch.z)*(r-uTouch.z)*.8)*uTouch.w*min(g*5.,.5); } // and to a hand
  return w;
}`
const vsMain = `#version 300 es
precision highp float;${inst}
out vec3 vW; out vec3 vN; out vec3 vL; flat out vec4 vC; flat out vec4 vE;
void main(){
  vW=place(); vL=aPos; vC=aCol; vE=aEx;
  vec3 s2=vec3(r0.x*r0.x+r1.x*r1.x+r2.x*r2.x, r0.y*r0.y+r1.y*r1.y+r2.y*r2.y, r0.z*r0.z+r1.z*r1.z+r2.z*r2.z);
  vec3 n=aNor/max(s2,vec3(1e-9)); vN=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n));
  if(vC.w>6.5&&vC.w<7.5&&vE.z<.5){ // the drop's own skin: the slope is felt for, a little to either side
    vec3 t1=normalize(abs(aNor.y)>.95?vec3(1.,0.,0.):cross(vec3(0.,1.,0.),aNor)), t2=cross(aNor,t1), a=liquid(aPos), b=liquid(aPos+t1*.012), c=liquid(aPos+t2*.012); vec3 k=cross((b-a)*vec3(3.5,4.,3.5),(c-a)*vec3(3.5,4.,3.5)); vN=dot(k,aNor)<0.?-k:k; }
  gl_Position=uVP*vec4(vW,1.);
}`
const vsShadow = `#version 300 es
precision highp float;${inst}
void main(){ gl_Position=uVP*vec4(place(),1.); }`
const fsShadow = `#version 300 es
precision mediump float; void main(){}`

const fsMain = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 vW; in vec3 vN; in vec3 vL; flat in vec4 vC; flat in vec4 vE;
uniform sampler2DShadow uShadow; uniform mat4 uSunVP; uniform vec3 uSunDir, uSunCol, uSkyCol, uEye; uniform float uT, uNight;
uniform vec4 uLamp[${LIGHTS}]; uniform vec4 uWave; // radius, strength, how clear the air is
uniform vec4 uRip[${RIPPLES}]; uniform vec3 uHaze; uniform vec4 uAir;
layout(location=0) out vec4 oCol; layout(location=1) out vec4 oId;
float sun(vec3 w, vec3 n){
  vec4 p=uSunVP*vec4(w+n*.06,1.); vec3 q=p.xyz*.5+.5; if(q.z>1.||any(lessThan(q.xy,vec2(0.)))||any(greaterThan(q.xy,vec2(1.)))) return 1.;
  q.z-=.0006; float s=0.; const float e=1./2048.;
  for(int i=-1;i<=1;i+=2) for(int j=-1;j<=1;j+=2) s+=texture(uShadow,vec3(q.xy+vec2(i,j)*e*.75,q.z));
  return s*.25;
}
float star(vec2 p){ p=abs(p); return min(max(p.x,p.y),(p.x+p.y)*.7071); }
void main(){
  vec3 n=normalize(vN), v=normalize(uEye-vW), base=vC.rgb; float m=vC.w, a=1., glow=0., gloss=0.;
  if(m>.5&&m<1.5){ // the river: painted lines that run outward from the source
    bool ax=abs(vW.x)>abs(vW.z); float along=ax?abs(vW.x):abs(vW.z), side=ax?vW.z*sign(vW.x):vW.x*sign(vW.z), bank=abs(side)-.93;
    if(along<2.5){ along=length(vW.xz); side=atan(vW.x,vW.z)*1.6; bank=-1.; }
    float bend=sin(along*1.3-uT*1.5)*.5+sin(along*2.9-uT*2.7+side*2.)*.22, w=sin(side*8.+bend*2.4), k=sin(along*1.15-uT*2.1+sin(side*5.)*1.4);
    float l=smoothstep(.9,.985,w)*smoothstep(.05,.7,k), l2=smoothstep(.93,.99,sin(side*13.-bend*3.+2.))*smoothstep(.4,.9,sin(along*1.9-uT*3.1+side*4.));
    base*=.86+.2*sin(side*3.+bend); base=mix(base,vec3(1.,.34,.3),max(l,l2*.6)*.9);
    base=mix(base,vec3(1.,.62,.52),smoothstep(0.,.04,bank+.035*sin(along*5.-uT*3.)+.02*sin(along*11.-uT*5.))*.85);
    vec2 push=vec2(0.); for(int i=0;i<${RIPPLES};i++){ vec4 r=uRip[i]; if(r.w<=0.) continue; vec2 d=vW.xz-r.xy; float q=length(d)+1e-4, f=sin(q*10.-r.z*12.)*exp(-r.z*1.4-q*.45)*smoothstep(0.,.3,r.z*2.4-q)*r.w; push+=d/q*f; base=mix(base,vec3(1.,.5,.44),smoothstep(.1,.3,f)*.9); }
    gloss=.55; n=normalize(n+vec3(sin(along*5.-uT*4.)*.05+push.x*.7,0.,cos(side*7.+uT*2.)*.05+push.y*.7));
  } else if(m>3.5&&m<4.5){ // tiles
    vec2 p=vW.xz*vE.z; float s=star(fract(p)-.5), t=star(fract(p+.5)-.5);
    base=mix(base,vec3(.045,.085,.36),step(s,.21)); base=mix(base,vec3(1.,.47,.03),step(s,.085)); base=mix(base,vec3(.56,.012,.028),step(t,.09));
  } else if(m>4.5&&m<5.5){ // a fall
    float y=vL.y+.5, x=abs(vN.x)>abs(vN.z)?vW.z:vW.x, fall=vW.y*.9+uT*6.5;
    float w=sin(x*11.+sin(vW.y*.5+uT*2.)*.6), k=sin(fall+sin(x*5.)*2.4), w2=sin(x*23.+sin(vW.y*.7+uT*3.)*.5), k2=sin(fall*1.6+x*9.);
    base*=.85+.25*w; base=mix(base,vec3(1.,.34,.3),smoothstep(.35,.8,w*k)*.8); base=mix(base,vec3(1.,.6,.5),smoothstep(.6,.9,w2*k2)*.7);
    base=mix(base,vec3(1.,.72,.62),smoothstep(.955,.985,y+.012*sin(x*9.+uT*5.))); a=smoothstep(vE.z,vE.z+.62,y+.1*w*k); gloss=.25;
  } else if(m>5.5&&m<6.5){ // lawn, with flowers in rows
    vec2 p=vW.xz*1.35; p.x+=step(1.,mod(p.y,2.))*.5; vec2 q=fract(p)-.5; vec2 c=floor(p); float h=fract(sin(dot(c,vec2(12.9,78.2)))*437.5);
    float d=length(q); base=mix(base,h<.34?vec3(1.,.47,.03):h<.62?vec3(.9,.2,.26):vec3(1.,.86,.66),step(d,.105)*step(.12,h));
    base*=.94+.06*step(.5,fract((vW.x+vW.z)*.35));
  } else if(m>1.5&&m<2.5){ // leaves: scallops, row over row, the edge of each a shade lighter
    vec3 w=abs(n); vec2 p=(w.y>w.x&&w.y>w.z?vW.xz:w.x>w.z?vW.zy:vW.xy)*3.1; p.y+=.12*sin(p.x*3.+uT*1.3); float row=floor(p.y); p.x+=mod(row,2.)*.5; vec2 q=vec2(fract(p.x)-.5,fract(p.y)); float d=length(vec2(q.x,(q.y-.0)*.62));
    float near=1.-smoothstep(18.,52.,distance(vW,uEye)*.4); base*=1.+(smoothstep(.36,.42,d)*(1.-smoothstep(.5,.54,d))*.5-smoothstep(.5,.56,d)*.18)*mix(.45,1.,near); base*=.86+.22*n.y;
  } else if(m>8.5&&m<9.5) n=faceforward(n,-v,n);
  else if(m>6.5&&m<7.5) gloss=1.;
  else if(m>2.5&&m<3.5) glow=vE.z;
  else if(m>10.5&&m<11.5){ // a window: when the light goes, each is lit in its own time
    float on=smoothstep(vE.z,vE.z+.05,uNight*1.1), bar=max(step(.44,abs(fract(vL.x*2.+.5)-.5)),step(.44,abs(fract(vL.y*2.6)-.5))); base=mix(base,mix(vec3(1.,.34,.05),vec3(1.,.6,.16),vL.y),on); base*=1.-.65*bar; glow=on*.95; }
  else if(m>11.5&&m<12.5) base=mix(base,vec3(.98,.86,.68),step(.5,fract(vL.x*vE.z+.25)));
  else if(m>7.5&&m<8.5) base=mix(base,vC.rgb*.35+vec3(.6,.28,.02),step(.5,fract(vL.y*vE.z+vL.x*vE.w)));
  float ndl=dot(n,uSunDir), lit=smoothstep(-.06,.34,ndl)*sun(vW,n);
  vec3 amb=uSkyCol*(.62+.38*n.y)+vec3(.10,.05,.05)*max(0.,-n.y);
  vec3 c=base*(amb+uSunCol*lit*(.55+.45*max(ndl,0.)));
  if(uNight>0.) for(int i=0;i<${LIGHTS};i++){ vec3 d=uLamp[i].xyz-vW; float r2=dot(d,d); if(uLamp[i].w>0.&&r2<60.) c+=base*(i==${LIGHTS - 1}?vec3(1.,.08,.09):vec3(1.,.52,.16))*uLamp[i].w*(.25+.75*max(0.,dot(n,d/sqrt(r2))))*3.2/(1.+r2*.9); }
  float edge=1.-max(dot(n,v),0.); c+=(uSunCol*.5+uSkyCol*.35)*base*edge*edge*edge*(.35+.65*max(0.,n.y+.35))*.8*(1.-smoothstep(.6,.95,n.y)); // a rim
  if(n.y>.6&&gloss<.1){ // light that has come through the drop, and moves as it does
    float r=length(vW.xz); if(r<8.){ vec2 p=vW.xz*1.5; float q=0.; for(int i=0;i<3;i++){ p=mat2(.8,.6,-.6,.8)*p*1.25+vec2(uT*.21,-uT*.17); q+=abs(sin(p.x+sin(p.y+uT*.7))*cos(p.y+sin(p.x-uT*.5))); }
      c+=base*vec3(1.,.07,.08)*(pow(max(0.,1.35-q*.75),3.)*.8+.28)*smoothstep(8.,1.5,r)*(.45+uNight*.35); } }
  if(gloss>0.){
    vec3 r=reflect(-v,n); float f=pow(1.-max(dot(n,v),0.),3.);
    if(gloss>.9){
      vec3 deep=mix(vec3(.16,.0,.014),vec3(.86,.012,.03),smoothstep(-.9,.75,dot(n,normalize(uSunDir+vec3(0.,.5,0.)))));
      c=deep*(.55+.6*(uSunCol*.5+uSkyCol))+vec3(.75,.02,.02)*pow(max(dot(-n,uSunDir),0.),2.)*.55; // light that came through
      c+=(uSkyCol*.9+vec3(.12,.02,.02))*f*.9;
      c+=vec3(.9,.03,.05)*pow(f,1.4)*.6; c+=vec3(1.,.12,.12)*smoothstep(.1,-.9,n.y)*(.18+.12*sin(uT*1.3+vW.x*3.)); vec3 k=normalize(vec3(.35,.75,.55)); float s=dot(r,k); c+=vec3(1.,.93,.86)*(smoothstep(.93,.95,s)*.95+smoothstep(.5,1.,s)*.12);
      vec3 k2=normalize(vec3(-.8,-.1,.5)); c+=vec3(1.,.4,.3)*smoothstep(.9,.96,dot(r,k2))*.35; c+=vec3(.5,.0,.02)*uNight*.5; if(gl_FrontFacing&&vE.z<.5) c=vec3(.34,.004,.02)*(.7+uSunCol*.3);
    } else c+=(uSunCol*.5+.1)*vec3(1.,.7,.6)*(pow(max(dot(r,uSunDir),0.),24.)*lit+f*.22)*gloss+base*uNight*.42;
  }
  c=mix(c,base*2.2+.12,glow);
  float rr=length(vW.xz), ring=smoothstep(1.5,0.,abs(rr-uWave.x))*uWave.y*smoothstep(1.6,.3,vW.y); c=mix(c,vec3(1.,.05,.07),ring*.85);
  float hi=max(max(c.r,c.g),c.b); if(gloss>.9) c=c/(1.+hi*.16)*1.12; else if(hi>.62) c*=(.62+.36*(1.-exp((.62-hi)/.55)))/hi; // bright things keep their colour
  c=pow(max(c,0.),vec3(1./2.2)); c=mix(c,uHaze,smoothstep(uAir.x,uAir.y,distance(vW,uEye))*uAir.z*(1.-glow*.6)); // the air between here and there
  oCol=vec4(c,a);
  vec3 nn=normalize(vN); oId=vec4(nn.xy*.5+.5,vE.x,vE.y);
}`

const vsQuad = `#version 300 es
out vec2 uv; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }`
const fsPost = `#version 300 es
precision highp float; in vec2 uv; uniform sampler2D uCol,uId,uDepth; uniform vec2 uPx; uniform vec3 uInk; uniform float uLine; uniform float uFar,uNear; uniform vec2 uAo; uniform float uInkA;
out vec4 o;
float z(vec2 p){ float d=texture(uDepth,p).r*2.-1.; return 2.*uFar*uNear/(uFar+uNear-d*(uFar-uNear)); }
void main(){
  vec4 c=texture(uCol,uv); vec4 a=texture(uId,uv); float d=z(uv), e=0.;
  for(int i=0;i<4;i++){ vec2 q=uPx*uLine*(i==0?vec2(1,0):i==1?vec2(-1,0):i==2?vec2(0,1):vec2(0,-1));
    vec4 b=texture(uId,uv+q); float g=z(uv+q);
    e=max(e,step(.004,abs(a.z-b.z))*.8*step(d,g+.4)); e=max(e,smoothstep(.22,.5,length(a.xy-b.xy))*.42); e=max(e,smoothstep(.5,1.2,g-d)*.9); }
  if(uAo.x>0.&&c.a>.5){ // where things meet, a soft dark: a few looks round about, nearer things count
    float s=0.; for(int i=0;i<6;i++){ float q=.3+float(i)*2.09, k=.3+.14*float(i); vec2 v=vec2(cos(q),sin(q))*k*uAo.y/d; v.x*=uPx.x/uPx.y; // looked at in pairs, so that a slope is not taken for a corner
      float a=d-z(uv+v), b=d-z(uv-v); s+=smoothstep(.0,.26,.5*(a+b))*smoothstep(.7,.3,max(abs(a),abs(b))); }
    c.rgb*=mix(vec3(1.),vec3(.6,.42,.47),min(1.,s*.42)*uAo.x); }
  c.rgb=mix(c.rgb,uInk,e*.8*step(.5,c.a)*uInkA); o=vec4(c.rgb*c.a,c.a);
}`
// Discs and halos: the sun, the stars, the light round a lamp. `behind` hides them where the world is.
const vsDisc = `#version 300 es
precision highp float; layout(location=0) in vec4 aP; layout(location=1) in vec4 aC; layout(location=2) in vec2 aK; uniform float uAspect; out vec2 q; out vec2 uv; flat out vec4 c; flat out vec2 k;
void main(){ vec2 p=vec2(float(gl_VertexID&1)*2.-1.,float(gl_VertexID>>1)*2.-1.); q=p; c=aC; k=aK; vec2 s=aP.xy+p*vec2(aP.z/uAspect,aP.z); uv=s*.5+.5; gl_Position=vec4(s,0.,1.); }`
const fsDisc = `#version 300 es
precision highp float; in vec2 q; in vec2 uv; flat in vec4 c; flat in vec2 k; uniform sampler2D uCol; out vec4 o;
void main(){ float d=length(q), a; if(k.x>.5) a=smoothstep(1.,1.-k.y,d); else a=pow(max(0.,1.-d),2.4); a*=c.a; if(k.x>.5) a*=1.-texture(uCol,uv).a; o=vec4(c.rgb*a,k.x>.5?a:0.); }`

function program(gl: WebGL2RenderingContext, vs: string, fs: string) {
  const p = gl.createProgram()!
  for (const [t, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]] as const) {
    const s = gl.createShader(t)!; gl.shaderSource(s, src); gl.compileShader(s)
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) ?? "shader")
    gl.attachShader(p, s)
  }
  gl.linkProgram(p)
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) ?? "link")
  const u: Record<string, WebGLUniformLocation | null> = {}
  return { p, u: (n: string) => n in u ? u[n]! : (u[n] = gl.getUniformLocation(p, n)) }
}

type Target = { fb: WebGLFramebuffer; col: WebGLTexture; id: WebGLTexture; depth: WebGLTexture; w: number; h: number }
export type Light = { sunDir: number[]; sunCol: number[]; skyCol: number[]; night: number; ink: number[]; lamps: Float32Array; wave: [number, number]; haze: number[]; ripples: Float32Array; touch: Float32Array; drop: Float32Array; poke: Float32Array; wob: Float32Array }
export type Eye = { eye: number[]; at: number[]; fov: number; sx?: number; sy?: number; near?: number }
export type Disc = [x: number, y: number, r: number, cr: number, cg: number, cb: number, ca: number, behind: number, soft: number]
const FAR = 400

export class Painter {
  gl: WebGL2RenderingContext
  private main; private shadow; private post; private disc
  private vaos: { shape: Shape; count: number; vao: WebGLVertexArrayObject; ib: WebGLBuffer; still: WebGLBuffer; stillN: number; svao: WebGLVertexArrayObject; moving: WebGLBuffer; room: number; movingN: number }[] = []
  private sunTex: WebGLTexture; private sunFb: WebGLFramebuffer
  private screen?: Target; private small?: Target
  private discVao: WebGLVertexArrayObject; private discBuf: WebGLBuffer
  private empty: WebGLVertexArrayObject

  constructor(public canvas: HTMLCanvasElement) {
    const gl = canvas.getContext("webgl2", { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: "high-performance" })
    if (!gl) throw new Error("no WebGL2")
    this.gl = gl
    this.main = program(gl, vsMain, fsMain); this.shadow = program(gl, vsShadow, fsShadow); this.post = program(gl, vsQuad, fsPost); this.disc = program(gl, vsDisc, fsDisc)
    for (const k in meshes) {
      const shape = k as Shape, vb = gl.createBuffer()!, ob = gl.createBuffer()!, data = new Float32Array(meshes[shape].v), order = new Uint16Array(meshes[shape].i)
      gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ob); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, order, gl.STATIC_DRAW)
      const make = () => {
        const vao = gl.createVertexArray()!, ib = gl.createBuffer()!
        gl.bindVertexArray(vao); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ob); gl.bindBuffer(gl.ARRAY_BUFFER, vb)
        gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12)
        gl.bindBuffer(gl.ARRAY_BUFFER, ib)
        for (let i = 0; i < 5; i++) { gl.enableVertexAttribArray(2 + i); gl.vertexAttribPointer(2 + i, 4, gl.FLOAT, false, FLOATS * 4, i * 16); gl.vertexAttribDivisor(2 + i, 1) }
        return [vao, ib] as const
      }
      const [svao, still] = make(), [vao, moving] = make()
      this.vaos.push({ shape, count: order.length, vao, ib: ob, still, stillN: 0, svao, moving, room: 0, movingN: 0 })
    }
    this.empty = gl.createVertexArray()!
    this.sunTex = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, this.sunTex)
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, 2048, 2048)
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]] as const) gl.texParameteri(gl.TEXTURE_2D, k, v)
    this.sunFb = gl.createFramebuffer()!; gl.bindFramebuffer(gl.FRAMEBUFFER, this.sunFb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.sunTex, 0)
    this.discVao = gl.createVertexArray()!; this.discBuf = gl.createBuffer()!
    gl.bindVertexArray(this.discVao); gl.bindBuffer(gl.ARRAY_BUFFER, this.discBuf)
    for (const [i, n, at] of [[0, 4, 0], [1, 4, 16], [2, 2, 32]] as const) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 40, at); gl.vertexAttribDivisor(i, 1) }
    gl.bindVertexArray(null)
  }

  private target(w: number, h: number): Target {
    const gl = this.gl, tex = (f: number, filter: number) => {
      const t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, f, w, h)
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, filter], [gl.TEXTURE_MAG_FILTER, filter], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]] as const) gl.texParameteri(gl.TEXTURE_2D, k, v)
      return t
    }
    const col = tex(gl.RGBA8, gl.LINEAR), id = tex(gl.RGBA8, gl.NEAREST), depth = tex(gl.DEPTH_COMPONENT24, gl.NEAREST), fb = gl.createFramebuffer()!
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, col, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, id, 0)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, depth, 0); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1])
    return { fb, col, id, depth, w, h }
  }
  private drop(t?: Target) { if (t) { const gl = this.gl; gl.deleteFramebuffer(t.fb); gl.deleteTexture(t.col); gl.deleteTexture(t.id); gl.deleteTexture(t.depth) } }

  still(b: Batch) {
    const gl = this.gl
    for (const v of this.vaos) { const r = b.rows[v.shape]; v.stillN = r.n; gl.bindBuffer(gl.ARRAY_BUFFER, v.still); gl.bufferData(gl.ARRAY_BUFFER, r.buf.subarray(0, r.n * FLOATS), gl.STATIC_DRAW) }
  }
  moving(b: Batch) {
    const gl = this.gl
    for (const v of this.vaos) {
      const r = b.rows[v.shape], size = r.n * FLOATS; v.movingN = r.n; if (!r.n) continue
      gl.bindBuffer(gl.ARRAY_BUFFER, v.moving)
      if (size > v.room) { v.room = r.buf.length; gl.bufferData(gl.ARRAY_BUFFER, v.room * 4, gl.DYNAMIC_DRAW) }
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, r.buf, 0, size)
    }
  }
  private all() {
    const gl = this.gl
    for (const v of this.vaos) {
      if (v.stillN) { gl.bindVertexArray(v.svao); gl.drawElementsInstanced(gl.TRIANGLES, v.count, gl.UNSIGNED_SHORT, 0, v.stillN) }
      if (v.movingN) { gl.bindVertexArray(v.vao); gl.drawElementsInstanced(gl.TRIANGLES, v.count, gl.UNSIGNED_SHORT, 0, v.movingN) }
    }
  }
  private sunVP: M4 = new Float32Array(16)
  private springs(m: ReturnType<typeof program>, l: Light) { const gl = this.gl; gl.uniform4fv(m.u("uTouch"), l.touch); gl.uniform4fv(m.u("uDrop"), l.drop); gl.uniform4fv(m.u("uPoke"), l.poke); gl.uniform2fv(m.u("uWob"), l.wob) }
  sun(l: Light, t: number) {
    const gl = this.gl, d = l.sunDir
    this.sunVP = mul(ortho(23.5, 1, 130), lookAt([d[0]! * 60 - 3.5, d[1]! * 60, d[2]! * 60 - 3.5], [-3.5, 0, -3.5]))
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.sunFb); gl.viewport(0, 0, 2048, 2048); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.clear(gl.DEPTH_BUFFER_BIT)
    gl.useProgram(this.shadow.p); gl.uniformMatrix4fv(this.shadow.u("uVP"), false, this.sunVP); gl.uniform1f(this.shadow.u("uT"), t); this.springs(this.shadow, l)
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 3); this.all(); gl.disable(gl.POLYGON_OFFSET_FILL)
  }
  private paint(t: Target, e: Eye, l: Light, time: number) {
    const gl = this.gl, m = this.main, vp = this.vp(e, t.w / t.h)
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, t.w, t.h); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND)
    gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]); gl.clearBufferfv(gl.COLOR, 1, [0, 0, 0, 0]); gl.clearBufferfv(gl.DEPTH, 0, [1])
    gl.useProgram(m.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.sunTex); gl.uniform1i(m.u("uShadow"), 0)
    gl.uniformMatrix4fv(m.u("uVP"), false, vp); gl.uniformMatrix4fv(m.u("uSunVP"), false, this.sunVP); gl.uniform1f(m.u("uT"), time)
    gl.uniform3fv(m.u("uSunDir"), l.sunDir); gl.uniform3fv(m.u("uSunCol"), l.sunCol); gl.uniform3fv(m.u("uSkyCol"), l.skyCol); gl.uniform3fv(m.u("uEye"), e.eye); gl.uniform1f(m.u("uNight"), l.night)
    gl.uniform4fv(m.u("uLamp"), l.lamps); gl.uniform4f(m.u("uWave"), l.wave[0], l.wave[1], 0, 0); gl.uniform4fv(m.u("uRip"), l.ripples); gl.uniform3fv(m.u("uHaze"), l.haze)
    const far = Math.hypot(e.eye[0]!, e.eye[1]!, e.eye[2]!); gl.uniform4f(m.u("uAir"), far + 9, far + 34, .62, 0); this.springs(m, l)
    this.all()
  }
  vp(e: Eye, aspect: number) { return mul(lens(e.fov, aspect, e.near ?? 2, FAR, e.sx, e.sy), lookAt(e.eye, e.at)) }

  frame(e: Eye, l: Light, time: number, scale: number, discs: Disc[], cw: number, ch: number, ao = .8) {
    const gl = this.gl, w = Math.round(cw * scale), h = Math.round(ch * scale)
    if (!w || !h) return
    if (!this.screen || this.screen.w !== w || this.screen.h !== h) { this.drop(this.screen); this.screen = this.target(w, h); this.canvas.width = w; this.canvas.height = h }
    const t = this.screen
    this.paint(t, e, l, time)
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT)
    const p = this.post; gl.useProgram(p.p)
    for (const [i, n, x] of [[0, "uCol", t.col], [1, "uId", t.id], [2, "uDepth", t.depth]] as const) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(p.u(n), i) }
    gl.uniform2f(p.u("uPx"), 1 / w, 1 / h); gl.uniform3fv(p.u("uInk"), l.ink); gl.uniform1f(p.u("uLine"), Math.max(.75, scale * .62)); gl.uniform1f(p.u("uFar"), FAR); gl.uniform1f(p.u("uNear"), e.near ?? 2); gl.uniform2f(p.u("uAo"), ao, .42 / Math.tan(e.fov / 2)); gl.uniform1f(p.u("uInkA"), .82)
    gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLES, 0, 3)
    if (discs.length) {
      const q = this.disc; gl.useProgram(q.p); gl.uniform1i(q.u("uCol"), 0); gl.uniform1f(q.u("uAspect"), w / h)
      const f = new Float32Array(discs.length * 10)
      discs.forEach((d, i) => f.set([d[0], d[1], d[2], 0, d[3], d[4], d[5], d[6], d[7], d[8]], i * 10))
      gl.bindVertexArray(this.discVao); gl.bindBuffer(gl.ARRAY_BUFFER, this.discBuf); gl.bufferData(gl.ARRAY_BUFFER, f, gl.DYNAMIC_DRAW)
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, discs.length); gl.disable(gl.BLEND)
    }
    gl.bindVertexArray(null)
  }

  /// The agent's view: the same world, a small picture, and which thing is in each of its dots.
  look(e: Eye, l: Light, time: number, w: number, h: number) {
    const gl = this.gl
    if (!this.small || this.small.w !== w) { this.drop(this.small); this.small = this.target(w, h) }
    this.paint(this.small, e, l, time)
    const col = new Uint8Array(w * h * 4), id = new Uint8Array(w * h * 4)
    gl.readBuffer(gl.COLOR_ATTACHMENT0); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, col)
    gl.readBuffer(gl.COLOR_ATTACHMENT1); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, id); gl.readBuffer(gl.COLOR_ATTACHMENT0)
    return { col, id }
  }
}
export { LIGHTS }
