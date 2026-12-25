const assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
const P=process.argv[2],scene=JSON.parse(fs.readFileSync(path.join(P,'dist','scene.json'),'utf8'));
const raw=fs.readFileSync(path.join(P,'dist',scene.depth));const depth=new Uint16Array(raw.buffer,raw.byteOffset,raw.byteLength/2);
const m=require('./player/core.js').create(scene,depth),s=scene.spawn;
for(const p of scene.nav.waypoints){assert.ok(m.path(s,p),'all waypoint routes');let q=m.project(...p),r=m.unproject(...q);assert.ok(Math.hypot(r[0]-p[0],r[1]-p[1])<1e-6)}
const ob=scene.nav.obstacles[0],center=[(ob[0]+ob[2])/2,(ob[1]+ob[3])/2];assert.equal(m.nearest(...center,.05),null);
let good=0,bad=0;
for(let y=-7;y<=7;y+=.25)for(let x=-10;x<=10;x+=.25){if(!m.nearest(x,y,.04))continue;let p=m.project(x,y,0);if(m.groundHit(...p))good++;if(m.blockedByScene(...p,x,y,0,.16))bad++}
assert.ok(good>400);assert.ok(bad>10);console.log('PLAYER PASS',good,'walkable visible points and',bad,'depth-blocked points');
