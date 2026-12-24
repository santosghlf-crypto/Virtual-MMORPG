"""Shared factory validation for optional VSCENE v1 lighting metadata."""
import math
import re
DEFAULT_LIGHTING = {
    "background_color":"#10121d", "ambient_color":"#a8b6d2", "ambient_energy":0.75,
    "sun_color":"#e3e7ff", "sun_energy":1.25, "sun_rotation_degrees":[-55,-35,0],
    "shadow_enabled":True, "shadow_max_distance":48.0, "local_lights":[]
}

def validate_lighting(value):
    def require(ok, name):
        if not ok:
            raise ValueError("Invalid lighting: "+name)
    def num(v,lo,hi):
        return type(v) in (int,float) and lo<=v<=hi and math.isfinite(v)
    def vec(v,n,limit):
        return isinstance(v,list) and len(v)==n and all(num(x,-limit,limit) for x in v)
    def color(v):
        return isinstance(v,str) and re.fullmatch(r"#[0-9a-fA-F]{6}",v) is not None
    require(isinstance(value,dict),"object")
    require(set(value)<=set(DEFAULT_LIGHTING),"unknown field")
    for k in ("background_color","ambient_color","sun_color"):
        if k in value: require(color(value[k]),k)
    for k in ("ambient_energy","sun_energy"):
        if k in value: require(num(value[k],0,2),k)
    if "sun_rotation_degrees" in value: require(vec(value["sun_rotation_degrees"],3,360),"sun rotation")
    if "shadow_enabled" in value: require(type(value["shadow_enabled"]) is bool,"shadow enabled")
    if "shadow_max_distance" in value: require(num(value["shadow_max_distance"],8,80),"shadow distance")
    lights=value.get("local_lights",[])
    require(isinstance(lights,list) and len(lights)<=4,"local light count")
    for lamp in lights:
        require(isinstance(lamp,dict) and set(lamp)=={"position","color","energy","range"},"local light fields")
        require(vec(lamp["position"],3,80),"local light position")
        require(color(lamp["color"]),"local light color")
        require(num(lamp["energy"],0,2),"local light energy")
        require(num(lamp["range"],0.5,16),"local light range")
    return value
