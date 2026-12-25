extends RefCounted
# Pure world-space navigation and projection from offline render metadata.
var info: Dictionary
var depth_bytes: PackedByteArray
var grid := PackedByteArray()
var cols: int
var rows: int
var step: float
var origin: Vector2
var basis_x: Vector2
var basis_y: Vector2
var basis_z: Vector2
var pixel_origin: Vector2
var dimensions: Vector2i
var depth_coeff: Array
var quant: float

func setup(data: Dictionary, raw: PackedByteArray) -> void:
	info=data
	depth_bytes=raw
	var n: Dictionary=data["nav"]
	cols=int(n["dimensions"][0])
	rows=int(n["dimensions"][1])
	step=float(n["step"])
	origin=vec(n["origin"])
	dimensions=Vector2i(int(data["resolution"][0]),int(data["resolution"][1]))
	pixel_origin=vec(data["projection"][0])
	basis_x=vec(data["projection"][1])
	basis_y=vec(data["projection"][2])
	basis_z=vec(data["projection"][3])
	depth_coeff=data["depth_linear"]
	quant=float(data["depth_quantization"])
	grid.resize(cols*rows)
	grid.fill(0)
	for j in range(rows):
		for pair in n["rows"][j]:
			for i in range(int(pair[0]),int(pair[1])+1):
				grid[j*cols+i]=1

static func vec(a: Array) -> Vector2:
	return Vector2(float(a[0]),float(a[1]))

func project(p: Vector2,z: float=0.0) -> Vector2:
	return pixel_origin+basis_x*p.x+basis_y*p.y+basis_z*z

func unproject(px: Vector2,z: float=0.0) -> Vector2:
	var v:=px-pixel_origin-basis_z*z
	var det:=basis_x.cross(basis_y)
	return Vector2(v.cross(basis_y)/det,basis_x.cross(v)/det)

func depth_at(p: Vector2,z: float=0.0) -> float:
	return float(depth_coeff[0])+float(depth_coeff[1])*p.x+float(depth_coeff[2])*p.y+float(depth_coeff[3])*z

func pixel_depth(px: Vector2) -> float:
	var q:=Vector2i(roundi(px.x),roundi(px.y))
	if q.x<0 or q.y<0 or q.x>=dimensions.x or q.y>=dimensions.y:
		return INF
	return float(depth_bytes.decode_u16((q.y*dimensions.x+q.x)*2))/quant

func is_occluded(px: Vector2,p: Vector2,z: float=0.0,epsilon:=0.13) -> bool:
	return pixel_depth(px)+epsilon<depth_at(p,z)

func point(cell: int) -> Vector2:
	@warning_ignore("integer_division")
	return origin+Vector2(float(cell%cols),float(cell/cols))*step

func cell(p: Vector2) -> Vector2i:
	return Vector2i(roundi((p.x-origin.x)/step),roundi((p.y-origin.y)/step))

func nearest(p: Vector2,max_distance:=0.55) -> Variant:
	var c:=cell(p)
	var radius:=ceili(max_distance/step)
	var best: Variant=null
	var distance:=max_distance*max_distance+0.000001
	for y in range(maxi(0,c.y-radius),mini(rows-1,c.y+radius)+1):
		for x in range(maxi(0,c.x-radius),mini(cols-1,c.x+radius)+1):
			var i:=y*cols+x
			if grid[i]==0:
				continue
			var q:=point(i)
			var d:=p.distance_squared_to(q)
			if d<=distance:
				best=q
				distance=d
	return best

func ground_hit(px: Vector2) -> Variant:
	var p:=unproject(px)
	if is_occluded(px,p,0,0.16):
		return null
	return nearest(p,0.40)

func route(a: Vector2,b: Vector2) -> PackedVector2Array:
	var aa: Variant=nearest(a)
	var bb: Variant=nearest(b)
	var empty:=PackedVector2Array()
	if aa==null or bb==null:
		return empty
	var ac:=cell(aa)
	var bc:=cell(bb)
	var start:=ac.y*cols+ac.x
	var end:=bc.y*cols+bc.x
	var prev:=PackedInt32Array()
	prev.resize(grid.size())
	prev.fill(-1)
	var queue:=PackedInt32Array()
	queue.resize(grid.size())
	queue[0]=start
	prev[start]=start
	var head:=0
	var tail:=1
	var dirs: Array[Vector2i]=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN,Vector2i(1,1),Vector2i(1,-1),Vector2i(-1,1),Vector2i(-1,-1)]
	while head<tail:
		var k:=queue[head]
		head+=1
		if k==end:
			break
		@warning_ignore("integer_division")
		var x:=k%cols
		@warning_ignore("integer_division")
		var y:=k/cols
		for dir in dirs:
			var xx:=x+dir.x
			var yy:=y+dir.y
			if xx<0 or yy<0 or xx>=cols or yy>=rows:
				continue
			var q:=yy*cols+xx
			if grid[q]==0 or prev[q]>=0:
				continue
			if dir.x!=0 and dir.y!=0 and (grid[y*cols+xx]==0 or grid[yy*cols+x]==0):
				continue
			prev[q]=k
			queue[tail]=q
			tail+=1
	if prev[end]<0:
		return empty
	var result:=PackedVector2Array()
	var i:=end
	while i!=start:
		result.append(point(i))
		i=prev[i]
	result.append(point(start))
	result.reverse()
	return result
