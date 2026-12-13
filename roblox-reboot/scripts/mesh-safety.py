"""Small Blender import-safety conversion on derived copies only."""
import bmesh
def seal_for_import(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
 edges=[e for e in bm.edges if e.is_boundary]
 if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
 bmesh.ops.triangulate(bm,faces=list(bm.faces));remaining=sum(1 for e in bm.edges if e.is_boundary)
 bm.to_mesh(o.data);bm.free();o.data.update()
 assert remaining==0,(o.name,remaining)
 o.data.calc_loop_triangles();assert len(o.data.loop_triangles)<=20000
 return len(edges)
