// CG-42 original station scene generator; Node 22, no external dependencies.
function generate(){
const W=76,D=68,X=W/2,Z=D/2,S=48, fw=W*S,fh=D*S;
const enc=s=>Uint8Array.from([...s].map(c=>c.charCodeAt(0))), bytes=a=>Uint8Array.from(a), le=n=>bytes([n,n>>>8,n>>>16,n>>>24]),be=n=>bytes([n>>>24,n>>>16,n>>>8,n]);
function cat(a){let b=new Uint8Array(a.reduce((s,v)=>s+v.length,0)),p=0;for(let v of a){b.set(v,p);p+=v.length}return b}
let seed=42017;function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
let pal=[],cmap={};function c(h){if(h in cmap)return cmap[h];if(pal.length>=256)throw Error("palette");cmap[h]=pal.length;pal.push([0,2,4].map(i=>parseInt(h.slice(i,i+2),16)));return cmap[h]}
const table=Array.from({length:256},(_,i)=>{for(let j=0;j<8;j++)i=(i>>>1)^((i&1)?0xedb88320:0);return i>>>0});
function crc(a){let x=0xffffffff;for(let b of a)x=(x>>>8)^table[(x^b)&255];return (x^0xffffffff)>>>0}
function deflate(a){let out=[],v=0,k=0;function wr(x,n){for(let i=0;i<n;i++){v|=((x>>i)&1)<<k;if(++k===8){out.push(v);v=k=0}}}function rev(x,n){let y=0;for(let i=0;i<n;i++)y=(y<<1)|((x>>i)&1);return y}function sym(x){let q,n;if(x<144){q=x+48;n=8}else if(x<256){q=x+256;n=9}else if(x<280){q=x-256;n=7}else{q=x-88;n=8}wr(rev(q,n),n)}const L=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],E=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];wr(1,1);wr(1,2);for(let i=0;i<a.length;){let n=0;if(i)while(n<258&&i+n<a.length&&a[i+n]===a[i-1])n++;if(n>=3){let j=L.length-1;while(L[j]>n)j--;sym(j+257);wr(n-L[j],E[j]);wr(0,5);i+=n}else sym(a[i++])}sym(256);if(k)out.push(v);let A=1,B=0;for(let x of a){A=(A+x)%65521;B=(B+A)%65521}return cat([bytes([120,1]),bytes(out),be((B<<16)|A)])}
class Art{
constructor(w,h,col){this.w=w;this.h=h;this.p=new Uint8Array(w*h).fill(c(col))}
r(x,y,w,h,col){let x0=Math.max(0,Math.floor(x)),x1=Math.min(this.w,Math.ceil(x+w)),y0=Math.max(0,Math.floor(y)),y1=Math.min(this.h,Math.ceil(y+h));if(x1<=x0||y1<=y0)return;let t=c(col);for(let j=y0;j<y1;j++)this.p.fill(t,j*this.w+x0,j*this.w+x1)}
l(x,y,a,b,col,w=1){let n=Math.max(1,Math.ceil(Math.hypot(a-x,b-y)));for(let i=0;i<=n;i++)this.r(x+(a-x)*i/n-w/2,y+(b-y)*i/n-w/2,w,w,col)}
poly(p,col){for(let y=Math.max(0,Math.floor(Math.min(...p.map(a=>a[1]))));y<=Math.min(this.h-1,Math.ceil(Math.max(...p.map(a=>a[1]))));y++){let xs=[];for(let i=0;i<p.length;i++){let a=p[i],b=p[(i+1)%p.length];if((a[1]<=y&&b[1]>y)||(b[1]<=y&&a[1]>y))xs.push(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]))}xs.sort((a,b)=>a-b);for(let j=0;j+1<xs.length;j+=2)this.r(xs[j],y,xs[j+1]-xs[j],1,col)}}
ring(x,y,r,col,w=1){for(let i=0;i<120;i++){let a=i*Math.PI/60,b=(i+1)*Math.PI/60;this.l(x+r*Math.cos(a),y+r*Math.sin(a),x+r*Math.cos(b),y+r*Math.sin(b),col,w)}}
png(){let raw=new Uint8Array((this.w+1)*this.h);for(let y=0;y<this.h;y++)raw.set(this.p.subarray(y*this.w,(y+1)*this.w),y*(this.w+1)+1);function chunk(t,d){let q=cat([enc(t),d]);return cat([be(d.length),q,be(crc(q))])}return cat([bytes([137,80,78,71,13,10,26,10]),chunk("IHDR",cat([be(this.w),be(this.h),bytes([8,3,0,0,0])])),chunk("PLTE",bytes(pal.flat())),chunk("IDAT",deflate(raw)),chunk("IEND",bytes([]))])}}
const letters={A:0x11f1,B:0x1e9e,C:0x0f0f,D:0x1e9e,E:0x1f9f}; // floor lettering uses 5x7 glyph rows
const glyph={A:"01110 10001 10001 11111 10001 10001 10001",B:"11110 10001 10001 11110 10001 10001 11110",C:"01111 10000 10000 10000 10000 10000 01111",D:"11110 10001 10001 10001 10001 10001 11110",E:"11111 10000 10000 11110 10000 10000 11111",F:"11111 10000 10000 11110 10000 10000 10000",G:"01111 10000 10000 10111 10001 10001 01111",H:"10001 10001 10001 11111 10001 10001 10001",I:"111 010 010 010 010 010 111",J:"00111 00010 00010 00010 10010 10010 01100",K:"10001 10010 10100 11000 10100 10010 10001",L:"10000 10000 10000 10000 10000 10000 11111",M:"10001 11011 10101 10101 10001 10001 10001",N:"10001 11001 10101 10011 10001 10001 10001",O:"01110 10001 10001 10001 10001 10001 01110",P:"11110 10001 10001 11110 10000 10000 10000",Q:"01110 10001 10001 10001 10101 10010 01101",R:"11110 10001 10001 11110 10100 10010 10001",S:"01111 10000 10000 01110 00001 00001 11110",T:"11111 00100 00100 00100 00100 00100 00100",U:"10001 10001 10001 10001 10001 10001 01110",V:"10001 10001 10001 10001 10001 01010 00100",W:"10001 10001 10001 10101 10101 11011 10001",X:"10001 10001 01010 00100 01010 10001 10001",Y:"10001 10001 01010 00100 00100 00100 00100",Z:"11111 00001 00010 00100 01000 10000 11111"," ":"000 000 000 000 000 000 000"};
function text(a,x,y,s,k,col){x-=s.length*3*k;for(let ch of s){let f=(glyph[ch]||glyph[" "]).split(" ");for(let j=0;j<7;j++)for(let i=0;i<f[j].length;i++)if(f[j][i]==="1")a.r(x+i*k,y+j*k,k,k,col);x+=6*k}}
// Draw at 3x native resolution rather than resampling old pixels.
const ATLAS_SCALE=3;
const atlasImage=new Art(768*ATLAS_SCALE,512*ATLAS_SCALE,"263137");
const atlas={w:768,h:512,
 r:(x,y,w,h,c)=>atlasImage.r(x*ATLAS_SCALE,y*ATLAS_SCALE,w*ATLAS_SCALE,h*ATLAS_SCALE,c),
 l:(x,y,a,b,c,w=1)=>atlasImage.l(x*ATLAS_SCALE,y*ATLAS_SCALE,a*ATLAS_SCALE,b*ATLAS_SCALE,c,w*ATLAS_SCALE),
 ring:(x,y,r,c,w=1)=>atlasImage.ring(x*ATLAS_SCALE,y*ATLAS_SCALE,r*ATLAS_SCALE,c,w*ATLAS_SCALE),
 png:()=>atlasImage.png()
},tile={};
const styles=[["hull","46535a","78898a","29373f","bc9f68"],["wall","3a4b52","647b80","203139","b4c0ad"],["trim","776b52","bba579","443d34","e0b76a"],["console","28414a","427881","142b36","8ed4cc"],["seat","3a565b","71908f","253841","c5c7a7"],["lounge","70463e","9b6e56","392c31","d0a878"],["cargo","6e6350","a39877","3e3e37","d1b17a"],["bed","52716e","a1b6aa","30484a","d6dfc6"],["machine","424e54","788589","29363b","d9a060"],["wood","6a5142","a37b59","423931","cdb080"],["glass","254c5b","4d8491","182f3a","a6dcd7"],["light","bc7d38","e8ba76","6b442f","ffe5ac"]];
for(let j=0;j<styles.length;j++){let [n,b,l,s,a]=styles[j],x=j%4*192,y=Math.floor(j/4)*170;tile[n]=[x,y];atlas.r(x,y,192,170,b);atlas.r(x+5,y+5,182,160,s);atlas.r(x+9,y+9,174,152,b);for(let i=0;i<130;i++){let q=x+13+rnd()*161,p=y+13+rnd()*139;let end=Math.min(x+177,q+3+rnd()*18),dy=rnd()*2,stroke=rnd()<.5?l:s;
 // Preserve PRNG sequence so existing object layout is unchanged.
 if(i%5===0)atlas.l(q,p,end,p+dy,stroke,.38);
}
for(let i=0;i<18;i++){let q=x+16+(i*37)%156,p=y+16+(i*53)%137;atlas.l(q,p,q+Math.min(6,175-(q-x)),p+.5,l,.45)}atlas.l(x+11,y+12,x+180,y+12,l,2);atlas.l(x+11,y+157,x+180,y+157,s,3);
if(n==="console"||n==="glass"){atlas.r(x+19,y+17,154,95,s);atlas.r(x+25,y+23,142,83,b);for(let i=0;i<5;i++)atlas.l(x+28,y+31+i*16,x+163,y+31+i*16,l,1);atlas.ring(x+96,y+65,27,a,2);for(let i=0;i<7;i++)atlas.r(x+22+i*21,y+128,15,13,i%3?a:l)}
else if(["seat","lounge","bed"].includes(n)){atlas.r(x+24,y+21,144,128,l);atlas.r(x+29,y+27,134,115,b);for(let i=0;i<5;i++)atlas.l(x+34,y+40+i*21,x+157,y+43+i*21,s,2);if(n==="bed")atlas.r(x+36,y+32,120,33,a)}
else if(n==="cargo"){for(let q of [x+33,x+151]){atlas.r(q,y+13,10,144,s);atlas.l(q+2,y+13,q+2,y+157,a,2)}atlas.r(x+67,y+53,58,34,a);for(let i=0;i<4;i++)atlas.l(x+72,y+92+i*4,x+120,y+92+i*4,l,1)}
else if(n==="trim"){atlas.r(x+11,y+20,170,130,b);atlas.l(x+12,y+25,x+180,y+25,l,2);atlas.l(x+12,y+144,x+180,y+144,s,3);for(let i=0;i<4;i++){atlas.r(x+26+i*45,y+76,5,5,s);atlas.r(x+27+i*45,y+76,2,2,l)}}
else if(n==="light"){atlas.r(x+14,y+15,164,140,a);atlas.r(x+24,y+25,144,120,l);atlas.r(x+34,y+35,124,100,a)}
else if(n==="wall"||n==="hull"){atlas.r(x+16,y+24,160,114,s);atlas.r(x+20,y+28,152,106,b);for(let i=0;i<3;i++){let q=x+27+i*47;atlas.r(q,y+41,42,79,s);atlas.r(q+3,y+45,36,70,b);atlas.l(q+4,y+46,q+38,y+46,l,1);atlas.l(q+4,y+113,q+38,y+113,s,2);atlas.r(q+6,y+51,3,3,l);atlas.r(q+32,y+105,3,3,l)}atlas.l(x+17,y+134,x+175,y+134,l,1)}
else{for(let i=0;i<7;i++){atlas.r(x+20+i*22,y+37,15,70,s);atlas.l(x+21+i*22,y+39,x+21+i*22,y+105,l,2)}atlas.l(x+14,y+126,x+178,y+126,a,2);for(let i=0;i<5;i++)atlas.r(x+24+i*32,y+139,5,5,l)}}
const floor=new Art(fw,fh,"27343b"),sky=new Art(1024,1024,"12192b"),xy=(x,z)=>[(x+X)*S,(z+Z)*S],rect=(x,z,w,d,col)=>floor.r(...xy(x,z),w*S,d*S,col),line=(x,z,a,b,col,w=.07)=>floor.l(...xy(x,z),...xy(a,b),col,w*S),poly=(p,col)=>floor.poly(p.map(q=>xy(...q)),col),ring=(x,z,r,col,w=.08)=>floor.ring(...xy(x,z),r*S,col,w*S),label=(x,z,s,k=2)=>text(floor,...xy(x,z),s,k*3,"c5c9b7");
for(let i=0;i<1300;i++){let x=rnd()*1024,y=rnd()*1024,bright=rnd()<.08,col=["394e65","74899d","bac5cc"][Math.floor(rnd()*3)];sky.r(x,y,bright?2:1,bright?2:1,col);if(bright)sky.r(x-1,y+1,4,1,"394e65")}for(let i=0;i<5;i++)sky.ring(140,140,154+i*12,"2c3c55",2);
const hull=[[-38,-22],[-25,-34],[25,-34],[38,-22],[38,22],[25,34],[-25,34],[-38,22]];
poly(hull,"414c51");for(let z=-34;z<34;z+=2)for(let x=-38;x<38;x+=3){rect(x+.035,z+.035,2.94,1.94,["414c51","475156","3b464d","465155"][Math.floor(rnd()*4)]);line(x+.1,z+.1,x+2.9,z+.1,"636e6c",.04);for(let j=0;j<3;j++){let a=x+.2+rnd()*2.4,b=z+.2+rnd()*1.5;line(a,b,a+.2+rnd()*.4,b+.02,"536164",.045)}}
const groups={};for(let k of ["atlas","floor","amber","cyan","sky"])groups[k]={p:[],n:[],u:[],i:[]};
function face(pts,k,t="hull",uv=null){let g=groups[k],a=pts[0],b=pts[1],d=pts[2],p=b.map((v,i)=>v-a[i]),q=d.map((v,i)=>v-a[i]),n=[p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]],l=Math.hypot(...n);if(l<1e-8)throw Error("degenerate polygon");let o=g.p.length/3;for(let j=0;j<pts.length;j++){g.p.push(...pts[j]);g.n.push(...n.map(x=>x/l));let u=uv?uv[j]:[[0,1],[0,0],[1,0],[1,1]][j]||[.5,.5];if(["atlas","amber","cyan"].includes(k)){let [x,y]=tile[t];u=[(x+4+184*u[0])/atlas.w,(y+4+162*u[1])/atlas.h]}g.u.push(...u)}for(let j=1;j<pts.length-1;j++)g.i.push(o,o+j,o+j+1)}
function cham(x,z,w,d,b=.25){b=Math.min(b,w/3,d/3);return[[x-w/2+b,z-d/2],[x+w/2-b,z-d/2],[x+w/2,z-d/2+b],[x+w/2,z+d/2-b],[x+w/2-b,z+d/2],[x-w/2+b,z+d/2],[x-w/2,z+d/2-b],[x-w/2,z-d/2+b]]}
function prism(p,y,h,t="hull",side=t,k="atlas"){let rev=p.slice().reverse(),x0=Math.min(...p.map(v=>v[0])),x1=Math.max(...p.map(v=>v[0])),z0=Math.min(...p.map(v=>v[1])),z1=Math.max(...p.map(v=>v[1]));face(rev.map(([x,z])=>[x,y+h,z]),k,t,rev.map(([x,z])=>[(x-x0)/(x1-x0),(z-z0)/(z1-z0)]));for(let i=0;i<p.length;i++){let a=p[i],b=p[(i+1)%p.length];face([[a[0],y,a[1]],[a[0],y+h,a[1]],[b[0],y+h,b[1]],[b[0],y,b[1]]],k,side)}}
let ob=[],points=[],rooms=[];
function block(x,z,w,d){ob.push([x-w/2,z-d/2,w,d].map(v=>+v.toFixed(4)))}
function prop(x,z,w,d,h,t="machine",side="hull",y=0,solid=true){prism(cham(x,z,w,d,.2),y,h,t,side);if(solid){block(x,z,w,d);rect(x-w/2-.12,z-d/2-.12,w+.24,d+.24,"2a373c")}}
function cyl(x,z,r,y,h,t="machine",k="atlas",n=20){prism(Array.from({length:n},(_,i)=>[x+r*Math.cos(i*2*Math.PI/n),z+r*Math.sin(i*2*Math.PI/n)]),y,h,t,t,k)}
// Long architectural surfaces are mapped in physical-length panels.
// Only split the visible skin, not collision rectangles or interior faces.
let maxPanelLength=0;
function bar(a,b,w,y,h,t="wall",k="atlas"){
 let dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<.03)return;
 let u=-dz/l*w/2,v=dx/l*w/2,n=Math.ceil(l/2.0);
 let at=(s,side,Y)=>[a[0]+dx*s+u*side,Y,a[1]+dz*s+v*side];
 let topV=Math.min(1,Math.max(.06,w/(l/n)));
 let vv0=.5-topV/2,vv1=.5+topV/2;
 for(let i=0;i<n;i++){
  let s=i/n,e=(i+1)/n;
  maxPanelLength=Math.max(maxPanelLength,l/n);
  face([at(s,1,y+h),at(e,1,y+h),at(e,-1,y+h),at(s,-1,y+h)],k,t,[[0,vv1],[1,vv1],[1,vv0],[0,vv0]]);
  let sideV=Math.min(1,Math.max(.06,h/(l/n))),v0=.5-sideV/2,v1=.5+sideV/2;
  face([at(s,-1,y),at(s,-1,y+h),at(e,-1,y+h),at(e,-1,y)],k,t,[[0,v1],[0,v0],[1,v0],[1,v1]]);
  face([at(e,1,y),at(e,1,y+h),at(s,1,y+h),at(s,1,y)],k,t,[[0,v1],[0,v0],[1,v0],[1,v1]]);
 }
 face([at(0,1,y),at(0,1,y+h),at(0,-1,y+h),at(0,-1,y)],k,t);
 face([at(1,-1,y),at(1,-1,y+h),at(1,1,y+h),at(1,1,y)],k,t);
}
function wall(a,b,h=1.25){bar(a,b,.35,0,h,"wall");bar(a,b,.43,h,.13,"trim");block((a[0]+b[0])/2,(a[1]+b[1])/2,Math.abs(a[0]-b[0])+.38,Math.abs(a[1]-b[1])+.38)}
function door(a,b){let dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz),ux=dx/l,uz=dz/l,m=[(a[0]+b[0])/2,(a[1]+b[1])/2],q=[m[0]-ux*1.5,m[1]-uz*1.5],r=[m[0]+ux*1.5,m[1]+uz*1.5];wall(a,q);wall(r,b);bar(q,r,.42,.01,.04,"trim");for(let p of [q,r])cyl(p[0],p[1],.18,1.38,.18,"light","amber",8);return m}
function room(name,x,z,w,d,doors,col){let p=cham(x,z,w,d,1.05);poly(p,col);for(let a=x-w/2+1;a<x+w/2-1;a+=2.8)line(a,z-d/2+1,a,z+d/2-1,"58676a",.06);for(let a=z-d/2+1;a<z+d/2-1;a+=2.5)line(x-w/2+1,a,x+w/2-1,a,"58676a",.06);for(let i=0;i<8;i++){let a=p[i],b=p[(i+1)%8],dir=["N","-","E","-","S","-","W","-"][i];if(doors.includes(dir)){let m=door(a,b),dx=x-m[0],dz=z-m[1],l=Math.hypot(dx,dz);points.push({name:name+" "+dir,p:[m[0]+dx/l*1.0,m[1]+dz/l*1.0]})}else wall(a,b)}rooms.push(name);label(x,z+d/2-2,name,2)}
face([[-40,-1.2,40],[40,-1.2,40],[40,-1.2,-40],[-40,-1.2,-40]],"sky","hull",[[0,1],[1,1],[1,0],[0,0]]);prism(hull,-.9,.85,"hull");let rev=hull.slice().reverse();face(rev.map(([x,z])=>[x,0,z]),"floor","hull",rev.map(([x,z])=>[(x+X)/W,(z+Z)/D]));
for(let i=0;i<8;i++){let a=hull[i],b=hull[(i+1)%8];bar(a,b,.72,0,.82,"hull");bar(a,b,.85,.82,.14,"trim");let l=Math.hypot(b[0]-a[0],b[1]-a[1]);for(let t=1.5;t<l-1;t+=3.8){let x=a[0]+(b[0]-a[0])*t/l,z=a[1]+(b[1]-a[1])*t/l;prop(x,z,.55,.55,.22,"machine","hull",.95,false);bar([x-.20,z],[x+.20,z],.12,1.18,.09,"glass","cyan")}}
for(let sx of [-1,1])for(let sz of [-1,1])for(let j=0;j<6;j++){let w=(j+1)*13/6+.12;block(sx*(38-w/2),sz*(23+j*2),w,2)}
block(-37.7,0,.6,44);block(37.7,0,.6,44);block(0,-33.7,50,.6);block(0,33.7,50,.6);
for(let r of [11.8,13,14.2])ring(0,0,r,"a58f65",.09);for(let i=0;i<32;i++){let a=i*Math.PI/16;line(12*Math.cos(a),12*Math.sin(a),12.5*Math.cos(a),12.5*Math.sin(a),"c5a875",.09)}
// Central circular reactor, four entrance gaps, raised machinery not walkable.
for(let i=0;i<24;i++){if([0,5,6,11,12,17,18,23].includes(i))continue;let a=i*Math.PI/12,b=(i+1)*Math.PI/12;wall([10.5*Math.cos(a),10.5*Math.sin(a)],[10.5*Math.cos(b),10.5*Math.sin(b)],1.05)}
for(let r of [4.6,7.6,9.3])ring(0,0,r,"b8955e",.12);label(0,6.4,"NUCLEO QUANTICO",3);cyl(0,0,4,0,.45);cyl(0,0,3.4,.45,.55,"trim");cyl(0,0,2.7,1,1.35);cyl(0,0,2,2.35,.8,"light","amber");cyl(0,0,1.1,3.15,.7,"glass","cyan");block(0,0,8,8);for(let i=0;i<12;i++){let a=i*Math.PI/6,x=3.2*Math.cos(a),z=3.2*Math.sin(a);cyl(x,z,.22,.45,2.9,"trim","atlas",8);bar([x,z],[2*Math.cos(a),2*Math.sin(a)],.13,3.1,.1,"light","amber")}points.push({name:"NUCLEO",p:[0,7]});
room("OBSERVATORIO",-26,-16,15,12,["E","S"],"354f58");room("COMANDO",-27,0,16,13,["E","N"],"3b5059");room("LOUNGE",-26,14,15,11,["E","N"],"5a4a46");room("COMUNICACOES",-12,-24,11,12,["S"],"3b5054");room("SEGURANCA",1,-24,12,12,["S"],"424f54");room("ENFERMARIA",15,-24,12,12,["S"],"4d6361");room("TRIPULACAO",28,-15,13,12,["W","S"],"4c504e");room("PASSAGEIROS",27,0,16,13,["W","N"],"405054");room("REFEITORIO",27,14,16,11,["W","S"],"5b5147");room("ENGENHARIA",-19,26,14,10,["N","E"],"484a46");room("CARGA",-2,26,14,10,["N","E"],"464f50");room("DOCAGEM",16,26,17,10,["N","W"],"405057");
function seat(x,z,t="seat",s=.83){prop(x,z,s,.82,.43,t,"machine",0,false);prop(x,z+.31,s,.19,1.04,t,"machine",0,false);for(let a of [-1,1])prop(x+a*s*.5,z,.11,.7,.65,"trim","machine",0,false)}
function console(x,z,w=2,d=1){prop(x,z,w,d,.83,"console","machine");bar([x-w*.36,z-d*.22],[x+w*.36,z-d*.22],.12,.83,.08,"glass","cyan")}
function tab(x,z,w,d,t="wood"){prop(x,z,w,d,.16,t,"trim",.75);for(let a of [-1,1])for(let b of [-1,1])prop(x+a*w*.34,z+b*d*.3,.13,.13,.75,"machine","hull",0,false)}
function bed(x,z){prop(x,z,1.25,2.6,.5,"bed","machine");prop(x,z-.83,1.03,.57,.13,"bed","bed",.5,false)}
function crate(x,z,w=1.15,d=1.15,h=.8){prop(x,z,w,d,h,"cargo","cargo");bar([x-w*.35,z-d*.3],[x+w*.35,z-d*.3],.08,h,.03,"trim")}
cyl(-26,-16,2.1,0,.68,"machine");cyl(-26,-16,1.7,.68,.14,"glass","cyan");block(-26,-16,4.2,4.2);for(let i=0;i<12;i++){let a=i*Math.PI/6,b=(i+1)*Math.PI/6;bar([-26+1.5*Math.cos(a),-16+1.5*Math.sin(a)],[-26+1.5*Math.cos(b),-16+1.5*Math.sin(b)],.12,1.2,.1,"glass","cyan")}for(let x of [-31,-21])console(x,-19.6,1.8,.85);
for(let z of [-3.5,0,3.5]){console(-32.7,z,1.35,1.6);seat(-31.3,z);block(-31.3,z,.93,.95)}cyl(-27,0,1.8,0,.85,"console");cyl(-27,0,1.55,.85,.14,"glass","cyan");block(-27,0,3.6,3.6);seat(-27,3.2,"lounge",1.1);block(-27,3.2,1.1,.95);console(-23.5,-4.6,2.4,.9);
for(let x of [-31.8,-29.8,-27.8])seat(x,11,"lounge",1.4);block(-29.8,11,5.6,1.1);for(let x of [-30,-26,-22]){tab(x,14,1.8,1.3);seat(x,15.25,"lounge",.85);block(x,15.25,.95,.95)}prop(-30,17.8,5,1.1,.93,"wood","machine");
for(let x of [-15.5,-12,-8.5])console(x,-28,2,.9);tab(-12,-23.6,3.6,1.25,"console");seat(-12,-21.8);block(-12,-21.8,.93,.95);
for(let x of [-2.7,1,4.7])console(x,-28,2.1,1);prop(-3,-23.5,1.2,2.4,1.35,"machine","wall");prop(5,-23.5,1.2,2.4,1.35,"machine","wall");tab(1,-23,2.2,1.4,"console");
for(let x of [11,15,19])bed(x,-26.4);console(11,-21.2,1.6,.8);prop(19,-21.2,1.6,.8,1.2,"bed","wall");
for(let x of [24.2,28,31.8]){bed(x,-18);prop(x,-20.1,1.15,.6,1.35,"machine","wall",0,false);bed(x,-12.2)}
for(let z of [-4.3,-2.1,.1,2.3])for(let s of [-1,1]){for(let j=0;j<3;j++)seat(27+s*(2.35+j*1.25),z);block(27+s*3.6,z,3.6,.95)}
for(let x of [23,29.3])for(let z of [11.2,15.8]){tab(x,z,3.1,1.4);for(let j=-1;j<=1;j++){seat(x+j*.9,z-1.25,"lounge",.65);seat(x+j*.9,z+1.25,"seat",.65);cyl(x+j*.8,z,.19,.91,.04,"bed","atlas",8)}block(x,z-1.25,2.6,.85);block(x,z+1.25,2.6,.85)}
for(let x of [-23,-19,-15]){cyl(x,25.5,1.2,0,1.4);cyl(x,25.5,.88,1.4,.22,"light","amber");block(x,25.5,2.4,2.4)}prop(-23.5,29,3.2,.8,.85,"console","machine");prop(-15,29,2.3,.8,.9);
for(let x of [-6.5,-4.9])for(let z of [23,24.7,28.1])crate(x,z,1.3,1.3,.7+rnd()*.6);for(let x of [1.1,2.7])for(let z of [23,28.1])crate(x,z,1.25,1.25,.7+rnd()*.7);
ring(17,26,3.7,"bca069",.13);line(17,22.4,17,29.5,"bca069",.1);
// Convex shuttle hull and separate wing surfaces avoid invalid concave fan.
prism([[17,22.8],[18.15,24.3],[18.1,27.9],[17,28.6],[15.9,27.9],[15.85,24.3]],.1,.68,"hull","machine");prism([[15.9,25.2],[15.9,27.9],[14.4,28.2]],.18,.25,"hull");prism([[18.1,25.2],[19.6,28.2],[18.1,27.9]],.18,.25,"hull");prism([[17,23.4],[17.6,24.7],[17.6,26.1],[16.4,26.1],[16.4,24.7]],.78,.33,"glass","hull");block(17,26,5.2,5.8);crate(10.3,28.6);console(22.7,28.5,1.3,.7);
for(let a=0;a<Math.PI*2;a+=Math.PI/8){let x=13.2*Math.cos(a),z=13.2*Math.sin(a);cyl(x,z,.17,.012,.065,"light","amber",8)}
for(let [a,b] of [[[-36,-20],[-36,19]],[[36,-20],[36,19]],[[-24,-32],[24,-32]],[[-24,32],[24,32]]])bar(a,b,.18,.08,.14,"machine");
const spawn=[0,15],step=.5,ww=W*2+1,hh=D*2+1,seen=new Uint8Array(ww*hh),queue=[];
function clear(x,z){return Math.abs(x)<X-.35&&Math.abs(z)<Z-.35&&!ob.some(([a,b,w,d])=>x>=a-.32&&x<=a+w+.32&&z>=b-.32&&z<=b+d+.32)}
function visit(x,z){if(Math.abs(x)>X*2||Math.abs(z)>Z*2)return;let i=(z+Z*2)*ww+x+X*2;if(seen[i]||!clear(x*step,z*step))return;seen[i]=1;queue.push([x,z])}
visit(spawn[0]*2,spawn[1]*2);for(let i=0;i<queue.length;i++){let [x,z]=queue[i];visit(x-1,z);visit(x+1,z);visit(x,z-1);visit(x,z+1)}let free=0;for(let z=-Z*2;z<=Z*2;z++)for(let x=-X*2;x<=X*2;x++)if(clear(x*step,z*step))free++;
let reached=points.map(p=>({...p,reached:queue.some(([x,z])=>Math.hypot(x*.5-p.p[0],z*.5-p.p[1])<=.85)}));
const pngs=[atlas.png(),floor.png(),sky.png()];const d={asset:{version:"2.0",generator:"Chronus Gate CG42"},scene:0,scenes:[{nodes:[]}],nodes:[],meshes:[],materials:[],accessors:[],bufferViews:[],buffers:[],images:[],textures:[],samplers:[{magFilter:9729,minFilter:9987,wrapS:33071,wrapT:33071}]};let parts=[],offset=0;
function view(b,target){let n=(-offset)&3;if(n){parts.push(new Uint8Array(n));offset+=n}let v={buffer:0,byteOffset:offset,byteLength:b.length};if(target)v.target=target;parts.push(b);offset+=b.length;return d.bufferViews.push(v)-1}
for(let i=0;i<3;i++){d.images.push({name:["Object artwork atlas","Painted deck","Space"][i],mimeType:"image/png",bufferView:view(pngs[i])});d.textures.push({source:i,sampler:0})}
function acc(a,n,index=false){let t=index?new Uint32Array(a):new Float32Array(a),v={bufferView:view(new Uint8Array(t.buffer),index?34963:34962),componentType:index?5125:5126,count:a.length/n,type:index?"SCALAR":"VEC"+n};if(!index&&n===3){v.min=[Infinity,Infinity,Infinity];v.max=[-Infinity,-Infinity,-Infinity];for(let i=0;i<a.length;i++){let j=i%3;v.min[j]=Math.min(v.min[j],t[i]);v.max[j]=Math.max(v.max[j],t[i])}}return d.accessors.push(v)-1}
let tris=0;for(let [n,g] of Object.entries(groups)){if(!g.i.length)continue;let ti=n==="floor"?1:n==="sky"?2:0;let m={name:n,pbrMetallicRoughness:{baseColorTexture:{index:ti},metallicFactor:0,roughnessFactor:.93}};if(n==="amber")m.emissiveFactor=[.8,.3,.06];if(n==="cyan")m.emissiveFactor=[.06,.36,.5];if(n==="sky"){m.emissiveFactor=[.5,.5,.5];m.emissiveTexture={index:2}}let mi=d.materials.push(m)-1,p={attributes:{POSITION:acc(g.p,3),NORMAL:acc(g.n,3),TEXCOORD_0:acc(g.u,2)},indices:acc(g.i,1,true),material:mi},mesh=d.meshes.push({name:n,primitives:[p]})-1;d.scenes[0].nodes.push(d.nodes.push({name:n,mesh})-1);tris+=g.i.length/3}
let padding=(-offset)&3;if(padding){parts.push(new Uint8Array(padding));offset+=padding}d.buffers=[{byteLength:offset}];let j=enc(JSON.stringify(d)),jp=new Uint8Array((j.length+3)&~3).fill(32);jp.set(j);let bin=cat(parts),glb=cat([le(0x46546c67),le(2),le(28+jp.length+bin.length),le(jp.length),le(0x4e4f534a),jp,le(bin.length),le(0x004e4942),bin]);
function b64(a){let A="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",s=[];for(let i=0;i<a.length;i+=3){let v=(a[i]<<16)|((a[i+1]||0)<<8)|(a[i+2]||0);s.push(A[(v>>18)&63]+A[(v>>12)&63]+(i+1<a.length?A[(v>>6)&63]:"=")+(i+2<a.length?A[v&63]:"="))}return s.join("")}
let scene=JSON.stringify({format:"virtual-tabletop",version:1,name:"CG-42 | Estacao Astral HD+",bounds:[X,Z],spawn,boxes:[],obstacles:ob,glb:b64(glb),lighting:{background_color:"#11192c",ambient_color:"#a1b1be",ambient_energy:.69,sun_color:"#e3d3b8",sun_energy:.85,sun_rotation_degrees:[-55,-35,0],shadow_enabled:true,shadow_max_distance:72,local_lights:[{position:[0,3.8,0],color:"#ffac48",energy:1.25,range:12},{position:[-26,3,-16],color:"#55c7ff",energy:.85,range:9},{position:[-26,3,14],color:"#ffb16a",energy:.75,range:8},{position:[15,3,-24],color:"#8be3d0",energy:.7,range:8}]}});
let report={bounds:[W,D],sectors:rooms.length+1,triangles:tris,meshes:d.meshes.length,images:3,textureDimensions:[[2304,1536],[3648,3264],[1024,1024]],maxArchitecturalPanelMeters:maxPanelLength,obstacles:ob.length,accessors:d.accessors.reduce((n,x)=>n+x.count,0),glbBytes:glb.length,vsceneBytes:scene.length,spawnClear:clear(...spawn),reachableFraction:queue.length/free,waypoints:reached,art:"Original procedural object illustrations and real geometry. Brushstroke not used.",status:"Generator validation only; Godot import and previews require CI."};report.failed=maxPanelLength>2.00001||!report.spawnClear||report.reachableFraction<.85||reached.some(p=>!p.reached)||ob.length>256||report.accessors>1200000||glb.length>16*1024*1024||scene.length>24*1024*1024;return {scene,glb,report,deck:pngs[1],atlas:pngs[0]}
}
import fs from 'node:fs';
import path from 'node:path';
const dir=process.argv[2]||'dist/astral';
const result=generate();
console.log(JSON.stringify(result.report,null,2));
if(result.report.failed)throw new Error('Navigation or mobile budget failure');
fs.mkdirSync(dir,{recursive:true});
for(const [name,data] of [['CG42_Estacao_Astral.vscene',result.scene],['CG42_Estacao_Astral.glb',result.glb],['deck.png',result.deck],['atlas.png',result.atlas],['report.json',JSON.stringify(result.report,null,2)]])fs.writeFileSync(path.join(dir,name),data);
