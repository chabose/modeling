import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def stl_import(path):
    bpy.ops.wm.stl_import(filepath=path); return bpy.context.selected_objects[0]

def bm_of(obj):
    bm=bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    return bm

def components(bm):
    visited=set(); comps=[]
    for f in bm.faces:
        if f.index in visited: continue
        stack=[f]; comp=[]; visited.add(f.index)
        while stack:
            cur=stack.pop(); comp.append(cur)
            for e in cur.edges:
                for lf in e.link_faces:
                    if lf.index not in visited: visited.add(lf.index); stack.append(lf)
        comps.append(comp)
    comps.sort(key=lambda c:-len(c)); return comps

def report(tag, bm):
    vol=sum(f.calc_area()*f.normal.dot(f.calc_center_median())/3 for f in bm.faces)
    print(f"[{tag}] faces={len(bm.faces)} parts={len(components(bm))} non-manifold={sum(1 for e in bm.edges if not e.is_manifold)} volume={vol:.1f}")

def hits(t,o,d,n=8):
    out=[];o=Vector(o);d=Vector(d)
    for _ in range(n):
        h,_,_,_=t.ray_cast(o,d)
        if h is None: break
        out.append(h); o=h+d*1e-4
    return out

def obj_from_bm(b,name):
    bmesh.ops.recalc_face_normals(b, faces=b.faces); me=bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o

def revolve(prof,name,seg=128):
    b=bmesh.new(); rings=[]
    for (r,y) in prof:
        rings.append([b.verts.new((0,y,0))]*seg if r==0 else [b.verts.new((r*math.cos(2*math.pi*k/seg),y,r*math.sin(2*math.pi*k/seg))) for k in range(seg)])
    for i in range(len(prof)):
        a=rings[i]; c=rings[(i+1)%len(prof)]
        for k in range(seg):
            u=[]
            for v in [a[k],a[(k+1)%seg],c[(k+1)%seg],c[k]]:
                if v not in u: u.append(v)
            if len(u)>=3:
                try: b.faces.new(u)
                except ValueError: pass
    return obj_from_bm(b,name)

def box(x0,x1,y0,y1,z0,z1,name):
    b=bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
    for v in b.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    return obj_from_bm(b,name)

def boolean(target, other, op, solver='EXACT'):
    m=target.modifiers.new("b","BOOLEAN"); m.operation=op; m.solver=solver; m.object=other
    bpy.ops.object.select_all(action='DESELECT'); target.select_set(True); bpy.context.view_layer.objects.active=target
    bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(other)

def finish(o,path,blend=None):
    bm=bm_of(o); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    report("書き出し "+path.split('/')[-1], bm); bm.to_mesh(o.data); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True)
    if blend: bpy.ops.wm.save_as_mainfile(filepath=blend)

def setup(res=(1000,800)):
    scene=bpy.context.scene; scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='STUDIO'; scene.display.shading.color_type='SINGLE'; scene.display.shading.single_color=(0.8,0.75,0.6); scene.display.shading.show_cavity=True
    scene.render.resolution_x, scene.render.resolution_y = res
    cam=bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera=cam
    return scene,cam

def shoot(scene,cam,loc,target,path,ortho=None):
    cam.location=loc; cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale=ortho
    scene.render.filepath=path; bpy.ops.render.render(write_still=True)
