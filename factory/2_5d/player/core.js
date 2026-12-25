(function(root){
function create(scene,depth){
 const nav=scene.nav,[cols,rows]=nav.dimensions,[ox,oy]=nav.origin,S=nav.step,mat=scene.projection,dc=scene.depth_linear,[W,H]=scene.resolution;
 const grid=new Uint8Array(cols*rows);nav.rows.forEach((row,j)=>row.forEach(([a,b])=>{for(let i=a;i<=b;i++)grid[j*cols+i]=1}));
 const pos=i=>[ox+(i%cols)*S,oy+Math.floor(i/cols)*S],id=(x,y)=>Math.round((y-oy)/S)*cols+Math.round((x-ox)/S);
 function project(x,y,z=0){return [mat[0][0]+mat[1][0]*x+mat[2][0]*y+mat[3][0]*z,mat[0][1]+mat[1][1]*x+mat[2][1]*y+mat[3][1]*z]}
 function unproject(px,py,z=0){let a=px-mat[0][0]-mat[3][0]*z,b=py-mat[0][1]-mat[3][1]*z;let det=mat[1][0]*mat[2][1]-mat[1][1]*mat[2][0];if(Math.abs(det)<1e-8)throw Error("Singular projection");return [(a*mat[2][1]-b*mat[2][0])/det,(mat[1][0]*b-mat[1][1]*a)/det]}
 function depthAt(x,y,z=0){return dc[0]+dc[1]*x+dc[2]*y+dc[3]*z}
 function pixelDepth(px,py){let x=Math.round(px),y=Math.round(py);return x<0||x>=W||y<0||y>=H?Infinity:depth[y*W+x]/scene.depth_quantization}
 function blockedByScene(px,py,x,y,z=0,epsilon=.13){return pixelDepth(px,py)+epsilon<depthAt(x,y,z)}
 function nearest(x,y,max=.55){let i=Math.round((x-ox)/S),j=Math.round((y-oy)/S),radius=Math.ceil(max/S),best=null,dd=max*max+1e-8;for(let b=Math.max(0,j-radius);b<=Math.min(rows-1,j+radius);b++)for(let a=Math.max(0,i-radius);a<=Math.min(cols-1,i+radius);a++){let k=b*cols+a;if(!grid[k])continue;let p=pos(k),d=(x-p[0])**2+(y-p[1])**2;if(d<=dd){dd=d;best=p}}return best}
 function path(a,b){let aa=nearest(...a),bb=nearest(...b);if(!aa||!bb)return null;let s=id(...aa),e=id(...bb),prev=new Int32Array(grid.length),q=new Int32Array(grid.length);prev.fill(-1);prev[s]=s;let start=0,end=0;q[end++]=s;while(start<end){let k=q[start++];if(k===e)break;let i=k%cols,j=Math.floor(k/cols);for(let[di,dj]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){let x=i+di,y=j+dj;if(x<0||y<0||x>=cols||y>=rows)continue;let n=y*cols+x;if(!grid[n]||prev[n]>=0)continue;if(di&&dj&&(!grid[j*cols+x]||!grid[y*cols+i]))continue;prev[n]=k;q[end++]=n}}if(prev[e]<0)return null;let p=[],v=e;while(v!==s){p.push(pos(v));v=prev[v]}p.push(pos(s));return p.reverse()}
 function groundHit(px,py){let p=unproject(px,py);if(blockedByScene(px,py,p[0],p[1],0,.16))return null;return nearest(p[0],p[1],.40)}
 return{scene,grid,project,unproject,depthAt,pixelDepth,blockedByScene,nearest,path,groundHit}
}
root.Map25D={create};if(typeof module!=="undefined")module.exports=root.Map25D;
})(typeof globalThis!=="undefined"?globalThis:this);
