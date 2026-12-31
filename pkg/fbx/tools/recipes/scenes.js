// The scenes that pkg/fbx is held against, built in Baku and written twice: as FBX, which this package reads, and as GLB, which pkg/glb reads.
// Run by pkg/fbx/tools/make.sh. params: {dir}. Metres, z up, as Baku has them.
import bpy from 'bpy';

const D = bpy.data, C = bpy.context;
const dir = params.dir;
const out = [];

function clear() {
  for (const o of [...D.objects]) D.objects.remove(o, { do_unlink: true });
  for (const k of ['meshes', 'materials', 'armatures', 'actions', 'images']) for (const x of [...D[k]]) D[k].remove(x);
}
function add(name, verts, faces, parent) {
  const m = D.meshes.new(name);
  m.from_pydata(verts, [], faces);
  m.update();
  const o = D.objects.new(name, m);
  C.scene.collection.objects.link(o);
  if (parent) o.parent = parent;
  return o;
}
function paint(name, colour, rough, metal) {
  const k = D.materials.new(name);
  k.use_nodes = true;
  const b = [...k.node_tree.nodes].find(n => n.type === 'BSDF_PRINCIPLED');
  b.inputs.get('Base Color').default_value = [...colour, 1];
  b.inputs.get('Roughness').default_value = rough;
  b.inputs.get('Metallic').default_value = metal;
  return k;
}
const box = (x, y, z) => [[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z], [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]];
const SIDES = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]];
// A drum whose two ends are one polygon of `n` corners each.
function drum(n, r, h) {
  const v = [], f = [[], []];
  for (let i = 0; i < n; i++) { const a = 2 * Math.PI * i / n; v.push([-h, r * Math.cos(a), r * Math.sin(a)], [h, r * Math.cos(a), r * Math.sin(a)]); }
  for (let i = 0; i < n; i++) { const k = (i + 1) % n; f.push([2 * i, 2 * k, 2 * k + 1, 2 * i + 1]); f[0].unshift(2 * i); f[1].push(2 * i + 1); }
  return [v, f];
}
async function write(name, more = {}) {
  C.view_layer.update();
  for (const end of ['fbx', 'glb']) out.push((await ba.asset.export({ path: `${dir}/${name}.${end}`, export_animations: false, ...more })).path);
}

// A car: a body, and four wheels with names, each with its own place, turn and size.
clear();
{
  const red = paint('red', [0.6, 0.05, 0.04], 0.4, 0), rubber = paint('rubber', [0.02, 0.02, 0.02], 0.9, 0);
  const body = add('body', box(0.8, 1.9, 0.35), SIDES);
  body.location = [0, 0, 0.75];
  body.data.materials.append(red);
  for (const [name, x, y] of [['wheel_front_left', 1, -1.2], ['wheel_front_right', -1, -1.2], ['wheel_back_left', 1, 1.2], ['wheel_back_right', -1, 1.2]]) {
    const w = add(name, ...drum(12, 0.35, 0.1), body);
    w.location = [x * 0.85, y, -0.4];
    w.rotation_euler = [0.3, 0, x > 0 ? 0 : Math.PI];
    w.scale = [1, 1.1, 1.1];
    w.data.materials.append(rubber);
  }
  await write('car');
}

// A block with an L of six corners for its ends, two surfaces, painted corners, a picture, and nodes in nodes, turned and stretched.
clear();
{
  const L = [[0, 0], [3, 0], [3, 1], [1, 1], [1, 3], [0, 3]], v = [], f = [[], []];
  for (const [x, y] of L) v.push([x * 0.1, y * 0.1, 0], [x * 0.1, y * 0.1, 0.2]);
  for (let i = 0; i < 6; i++) { const k = (i + 1) % 6; f.push([2 * i, 2 * k, 2 * k + 1, 2 * i + 1]); f[0].unshift(2 * i); f[1].push(2 * i + 1); }
  const holder = D.objects.new('holder', null);
  C.scene.collection.objects.link(holder);
  holder.location = [0.5, 0.25, 0.1];
  holder.rotation_euler = [0.2, -0.4, 0.9];
  holder.scale = [2, 2, 2];
  const o = add('ell', v, f, holder);
  o.location = [0.1, 0.2, 0.3];
  o.rotation_euler = [1.1, 0.3, -0.6];
  o.scale = [1, 1.5, 0.7];
  const uv = o.data.uv_layers.new({ name: 'UVMap' });
  for (const q of o.data.loops) { const p = o.data.vertices[q.vertex_index].co; uv.data[q.index].uv = [p.x * 3, p.y * 3 + p.z]; }
  const c = o.data.color_attributes.new({ name: 'Col', type: 'FLOAT_COLOR', domain: 'CORNER' });
  for (const q of o.data.loops) c.data[q.index].color = [q.index % 3 / 2, 0.5, 1, 1];
  const plain = paint('plain', [0.2, 0.5, 0.3], 0.25, 1), pictured = paint('pictured', [1, 1, 1], 0.5, 0);
  const image = D.images.new('squares', { width: 4, height: 4 });
  const px = [];
  for (let i = 0; i < 16; i++) px.push((i + (i >> 2)) % 2, i / 16, 0.25, 1);
  image.pixels = px;
  await ba.image.save({ image: 'squares', path: `${dir}/squares.png` });
  image.source = 'FILE';
  image.filepath = `${dir}/squares.png`;
  const nodes = pictured.node_tree.nodes, t = nodes.new('ShaderNodeTexImage');
  t.image = image;
  pictured.node_tree.links.new(t.outputs.get('Color'), [...nodes].find(n => n.type === 'BSDF_PRINCIPLED').inputs.get('Base Color'));
  o.data.materials.append(plain);
  o.data.materials.append(pictured);
  for (const p of o.data.polygons) p.material_index = p.index % 2;
  await write('ell');
  // The GLB once more, with the painted corners as its first colours: else it has white ones there, for no surface here uses them, and the FBX says nothing of that.
  bpy.ops.export_scene.gltf({ filepath: `${dir}/ell.glb`, export_format: 'GLB', export_vertex_color: 'ACTIVE', export_animations: false });
}

// An arm of two bones with a skin, and two takes: it bends, and it waves.
clear();
{
  const v = [], f = [], rings = 9, r = 0.1;
  for (let i = 0; i < rings; i++) for (const [x, y] of [[-r, -r], [r, -r], [r, r], [-r, r]]) v.push([x, y, i * 0.125]);
  for (let i = 0; i + 1 < rings; i++) for (let k = 0; k < 4; k++) f.push([4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k]);
  f.push([3, 2, 1, 0], [32, 33, 34, 35]);
  const a = D.armatures.new('bones'), rig = D.objects.new('rig', a);
  C.scene.collection.objects.link(rig);
  C.view_layer.objects.active = rig;
  bpy.ops.object.mode_set({ mode: 'EDIT' });
  const up = a.edit_bones.new('upper'), low = a.edit_bones.new('lower');
  up.head = [0, 0, 0]; up.tail = [0, 0, 0.5];
  low.head = [0, 0, 0.5]; low.tail = [0, 0, 1];
  low.parent = up;
  bpy.ops.object.mode_set({ mode: 'OBJECT' });
  const arm = add('arm', v, f, rig);
  const g = [arm.vertex_groups.new({ name: 'upper' }), arm.vertex_groups.new({ name: 'lower' })];
  for (let i = 0; i < v.length; i++) { const w = Math.min(1, Math.max(0, (v[i][2] - 0.25) * 2)); if (w < 1) g[0].add([i], 1 - w, 'REPLACE'); if (w > 0) g[1].add([i], w, 'REPLACE'); }
  arm.modifiers.new('skin', 'ARMATURE').object = rig;
  arm.data.materials.append(paint('cloth', [0.1, 0.2, 0.6], 0.8, 0));
  C.scene.frame_start = 0; C.scene.frame_end = 30; C.scene.render.fps = 30;
  const upper = rig.pose.bones.get('upper'), lower = rig.pose.bones.get('lower');
  upper.rotation_mode = lower.rotation_mode = 'XYZ';
  rig.animation_data_create();
  for (const [name, bone, axis, angle] of [['bend', lower, 0, 1.4], ['wave', upper, 2, -0.8]]) {
    upper.rotation_euler = [0, 0, 0]; lower.rotation_euler = [0, 0, 0];
    const act = D.actions.new(name);
    rig.animation_data.action = act;
    for (const [frame, k] of [[0, 0], [15, 1], [30, 0]]) { const e = [0, 0, 0]; e[axis] = angle * k; bone.rotation_euler = e; bone.keyframe_insert('rotation_euler', { frame }); upper.keyframe_insert('location', { frame }); }
    rig.animation_data.action = null;
    const t = rig.animation_data.nla_tracks.new();
    t.name = name;
    t.strips.new(name, 0, act).name = name;
  }
  upper.rotation_euler = [0, 0, 0]; lower.rotation_euler = [0, 0, 0];
  C.scene.frame_set(0);
  await write('arm', { export_animations: true });
}

// A block that can grow wide and tall: two shapes, one of them half there.
clear();
{
  const o = add('face', box(0.5, 0.5, 0.5), SIDES);
  o.data.materials.append(paint('clay', [0.7, 0.4, 0.3], 0.7, 0));
  o.shape_key_add({ name: 'Basis' });
  const wide = o.shape_key_add({ name: 'wide' }), tall = o.shape_key_add({ name: 'tall' });
  for (const i of [1, 2, 5, 6]) wide.data[i].co = [1.25, wide.data[i].co.y, wide.data[i].co.z];
  for (const i of [4, 5, 6, 7]) tall.data[i].co = [tall.data[i].co.x, tall.data[i].co.y, 1.5];
  tall.value = 0.5;
  await write('face', { apply_modifiers: false });
}
return out;
