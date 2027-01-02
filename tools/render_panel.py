"""SpaceLab panel: original design, modelled in 3D and path-traced with Cycles.
Usage: python3 build.py OUT.png [percent] [samples] [x0 y0 x1 y1 crop in design px]
Design units: 1 unit = 1 design pixel, built under a root scaled to metres (1 px = 1 mm).
"""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

if '--' in sys.argv: sys.argv = ['x'] + sys.argv[sys.argv.index('--') + 1:]      # run by Blender itself: blender -b -P render_panel.py -- OUT ...
OUT = sys.argv[1]
PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 32
CROP = [float(v) for v in sys.argv[4:8]] if len(sys.argv) > 7 else None
import os
# The look: bright brushed aluminium that is real metal, lit by a small hard sun and a large
# soft box; black plastics matte enough to stay black beside it; lathe-turned, satin caps with a
# cut chamfer on the big knobs (SPUNV) and moulded plastic small knobs. Each value can be overridden from the environment.
for _k, _v in dict(VIEW='Standard', LOOK='None', EXPO='-0.1', PCOL='#F4F5F7', PMET='1.0', GRAIN='1.5', BUMP='0.35', WEAR='0.35',
                   SOFT='160', SUN='2.4', SUNANG='5', SUNX='-34', SUNY='-30', SBOX='30', WORLD='0.03',
                   SPEC='0.16', DEEP='0.6', CAPC='#A9ABAF', CAPR='0.42', CAPA='0.85', SPUN='0.25', DISH='1.6', SPUNV='2').items():
    os.environ.setdefault(_k, _v)
SOFT = float(os.environ.get('SOFT', 210)); SUN = float(os.environ.get('SUN', 1.6))

import json, glob
# BAKE=plate, big, silver, black, lever, button or hbutton renders one layer of the pictures the
# window's renderer puts together (tools/bake.sh runs them all): the scene under one group of
# lights alone, LIGHTS=key, left, top or right, in linear light. What moves is left out of the
# plate (caps and levers, though the knobs' shadows are in it), and the knobs have no markings:
# the renderer draws those, since they are all that changes when a knob is turned.
BAKE = os.environ.get('BAKE'); LIGHTS = os.environ.get('LIGHTS', 'key')
if BAKE:
    os.environ['PLATE'] = '1'
MODDIR = os.environ.get('MODDIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modules'))
ORDER = [['helix', 'prism', 'flux', 'sideband', 'aperture'], ['relay', 'cadence', 'arc', 'dock', 'vector']]
UNITS = {}
AUD = {'helix': {'MOD FM', 'MAIN FM', 'MOD SINE', 'MOD WAVE', 'MAIN SINE', 'MAIN WAVE'},
       'prism': {'MOD FM IN', 'FM IN', 'MOD OUT', 'OUT 1', 'OUT 2'},
       'flux': {'LOW', 'FLAT', 'HIGH', 'IN A', 'IN B', 'OUT A', 'OUT B', 'MOD A', 'MOD B'},
       'sideband': {'SIG IN', 'REF IN', 'FM IN', 'DOWN 1', 'DOWN 2', 'UP 1', 'UP 2', 'MOD IN', 'CAR IN', 'CAR FM', 'RING 1', 'RING 2', 'BLEND 1', 'BLEND 2'},
       'aperture': {'IN A', 'IN B', 'IN C', 'IN D', 'OUT A', 'OUT B', 'OUT C', 'OUT D', 'MIX'},
       'dock': {'IN 1', 'IN 2', 'IN 3', 'IN 4', 'IN 5', 'IN 6', 'OUT L', 'OUT R', 'MON L', 'MON R', 'EXT IN', 'PRE A', 'PRE B'}}
RHT = {'knobs_big': 108, 'knobs_small': 80, 'switches': 44, 'buttons': 40, 'display': 40, 'meter': 44, 'jacks': 58, 'steps': 100}
MAXN = {'knobs_big': 4, 'knobs_small': 6, 'switches': 4, 'buttons': 8, 'jacks': 8}
def rkey(r):
    return 'knobs_' + r.get('size', 'small') if r['type'] == 'knobs' else r['type']
def rowh(r):
    if r['type'] == 'mixed':
        ks = [i['kind'] for i in r['items']]
        if any(i['kind'] == 'knob' and i.get('size') == 'big' for i in r['items']): return 108
        return 80 if 'knob' in ks else 58 if 'jack' in ks else 44
    return RHT[rkey(r)]
def reflow(rows, u=1):
    out = []
    for r in rows:
        it = r.get('items'); mx = MAXN.get(rkey(r)); mx = mx * u + (u - 1) if mx else mx
        if it and mx and len(it) > mx:
            k = int(math.ceil(len(it) / float(mx))); per = int(math.ceil(len(it) / float(k)))
            for q in range(k):
                rr = dict(r); rr['items'] = it[q * per:(q + 1) * per]; out.append(rr)
        else:
            out.append(r)
    return out
MODS = {}
for f in glob.glob(MODDIR + '/*.json'):
    m = json.load(open(f))
    def _k(items, kind): return [dict(i, kind=kind) for i in items]
    if m['id'] == 'relay':
        J = lambda names: [{'label': n, 'dir': 'out'} for n in names]
        K = lambda names, vals: [{'label': n, 'value': v} for n, v in zip(names, vals)]
        m['sections'] = [
            {'title': 'NOTE BUSES', 'rows': [
                {'type': 'display', 'left': 'BUS E  CH 1  MONO', 'right': 'XPOSE 0  VEL LIN'},
                {'type': 'knobs', 'size': 'small', 'items': K(['NOTE BUS', 'SETTING', 'VALUE'], [0.5, 0.0, 0.06])},
                {'type': 'jacks', 'items': J(['PITCH E', 'VEL E', 'GATE E', 'PITCH F', 'VEL F', 'GATE F', 'PITCH G', 'VEL G', 'GATE G', 'PITCH H', 'VEL H', 'GATE H'])}]},
            {'title': 'CONTROLLERS + CLOCK', 'rows': [
                {'type': 'knobs', 'size': 'small', 'items': K(['CTRL BUS', 'SETTING', 'VALUE'], [0.0, 0.2, 0.33])},
                {'type': 'jacks', 'items': J(['1A', '1B', '2A', '2B', '3A', '3B', '4A', '4B', '5A', '5B', '6A', '6B'])}]},
            {'title': 'PRESETS', 'rows': [
                {'type': 'display', 'left': '07 LOW TIDE', 'right': 'SLOT 08  EMPTY'},
                {'type': 'mixed', 'items': [{'label': 'PRESET', 'value': 0.24, 'kind': 'knob'}] + [{'label': n, 'lit': n == 'REMOTE', 'kind': 'button'} for n in ['STORE', 'RECALL', 'PREV', 'NEXT', 'REMOTE', 'RESET']]},
                {'type': 'jacks', 'items': [{'label': n, 'dir': 'in'} for n in ['PREV IN', 'NEXT IN', 'PICK CV', 'PICK TRIG']]}]}]
    if m['id'] == 'arc':
        r = m['sections'][2]['rows']; b, k, j = r[0]['items'], r[1]['items'], r[2]['items']
        m['sections'][2]['rows'] = [{'type': 'mixed', 'items': _k([b[0]], 'button') + _k([k[0]], 'knob') + _k([j[0]], 'jack') + _k([b[1]], 'button') + _k([k[1]], 'knob') + _k([j[1]], 'jack')}]
    if m['id'] == 'dock':
        o = m['sections'][1]['rows']
        m['sections'][1]['rows'] = [o[0], {'type': 'mixed', 'items': _k(o[2]['items'][:2], 'jack') + _k(o[1]['items'], 'button') + _k(o[2]['items'][2:], 'jack')}]
        e = m['sections'][2]['rows']
        m['sections'][2]['rows'] = [{'type': 'mixed', 'items': _k(e[0]['items'], 'knob') + _k(e[1]['items'], 'switch')}, e[2], e[3]]
    if m['id'] == 'prism':
        r = m['sections'][0]['rows']
        m['sections'][0]['rows'] = [{'type': 'mixed', 'items': [dict(i, kind='knob', size='big') for i in r[0]['items']] + _k(r[2]['items'], 'switch')}, r[1], r[3]]
    if m['id'] == 'flux':
        r = m['sections'][2]['rows']; kn = r[0]['items']; bt = r[1]['items']
        m['sections'][2]['rows'] = [{'type': 'knobs', 'size': 'big', 'items': [kn[0], kn[1], kn[3], kn[4]]},
                                    {'type': 'mixed', 'items': _k([kn[2]], 'knob') + _k(bt[:3], 'button') + _k([kn[5]], 'knob') + _k(bt[3:], 'button')}, r[2]]
    if m['id'] == 'sideband':
        for sec in m['sections']:
            r = sec['rows']
            sec['rows'] = [r[0], {'type': 'mixed', 'items': _k(r[1]['items'], 'knob') + _k(r[2]['items'], 'switch')}, r[3]]
    for sec in m['sections']:
        for r in sec['rows']:
            for it in r.get('items', []):
                if (m['id'], it.get('label')) in (('helix', 'NOTES'), ('prism', 'NOTES'), ('aperture', 'NOTE VEL')): it['lit'] = True
    for sec in m['sections']: sec['rows'] = reflow(sec['rows'], UNITS.get(m['id'], 1))
    MODS[m['id']] = m
MODS['_blank'] = {'id': '_blank', 'name': '', 'sections': []}
_J = lambda names, d: [{'label': n, 'dir': d} for n in names]
_K = lambda pairs: [{'label': n, 'value': v} for n, v in pairs]
MODS['vector'] = {'id': 'vector', 'name': 'VECTOR', 'sections': [
    {'title': 'EXPRESSION', 'rows': [
        {'type': 'knobs', 'size': 'small', 'items': _K([('SMOOTH', 0.2), ('BEND RANGE', 0.04), ('VIEW VOICE', 0.0)])},
        {'type': 'jacks', 'items': _J(['PRESSURE', 'SLIDE', 'BEND', 'LIFT'], 'out')}]},
    {'title': 'ARPEGGIATOR', 'rows': [
        {'type': 'knobs', 'size': 'big', 'items': _K([('RATE', 0.5), ('GATE', 0.5), ('OCTAVES', 0.0)])},
        {'type': 'mixed', 'items': [{'label': 'SWING', 'value': 0.0, 'kind': 'knob'}, {'label': 'ORDER', 'positions': ['UP', 'DOWN', 'RANDOM'], 'pos': 0, 'kind': 'switch'}, {'label': 'CLOCK', 'positions': ['HOST', 'FREE', 'JACK'], 'pos': 0, 'kind': 'switch'}]},
        {'type': 'buttons', 'items': [{'label': 'ARP ON', 'lit': False}, {'label': 'HOLD', 'lit': False}, {'label': 'LATCH', 'lit': False}, {'label': 'TO BUS A', 'lit': True}]},
        {'type': 'jacks', 'items': _J(['CLOCK IN', 'RESET'], 'in') + _J(['ARP PITCH', 'ARP VEL', 'ARP GATE'], 'out')}]},
    {'title': 'VOICES', 'rows': [
        {'type': 'display', 'left': '4 VOICES', 'right': 'ROTATE'},
        {'type': 'mixed', 'items': [{'label': 'VOICES', 'value': 1.0, 'kind': 'knob'}, {'label': 'SPREAD', 'value': 0.0, 'kind': 'knob'}, {'label': 'ASSIGN', 'positions': ['ROTATE', 'LOWEST', 'UNISON'], 'pos': 0, 'kind': 'switch'}]}]}]}
for _s in MODS['helix']['sections']:
    for _r in _s['rows']:
        if _r['type'] == 'buttons' and [i['label'] for i in _r['items']] == ['NOTES']: _r['items'].append({'label': 'BUS', 'lit': False})
for _mid, _lab in (('dock', 'RECALL'), ('relay', 'REMOTE')):
    for _s in MODS[_mid]['sections']:
        for _r in _s['rows']: _r['items'] = [i for i in _r.get('items', []) if i.get('label') != _lab] if 'items' in _r else None
        for _r in _s['rows']:
            if _r.get('items') is None: _r.pop('items', None)
ROWS = [[MODS[i] for i in row] for row in ORDER]
def content_h(m):
    return sum(18 + sum(rowh(r) for r in sec['rows']) for sec in m['sections'])
PW, PH, HEAD, FR, TOP = 440, 725, 42, 16, 46
W = 5 * PW + 2 * FR
H = 2 * PH + TOP + FR
BUD = PH - HEAD - 12
for m in MODS.values():
    for sec in reversed(m['sections']):
        for r in reversed(sec['rows']):
            if content_h(m) > BUD and r['type'] == 'knobs' and r.get('size') == 'big': r['size'] = 'small'
RH = PH
for row in ROWS:
    for m in row: print(m['id'], content_h(m), 'of', PH - HEAD - 12)
print('CANVAS', W, H, 'RH', RH)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection
root = bpy.data.objects.new('root', None)
col.objects.link(root)
root.scale = (0.001, 0.001, 0.001)

FB = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-Bold.otf')
FS = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf')


def lin(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1)


def mat(name, color, rough=0.5, metal=0.0, emit=None, estr=0.0, coat=0.0, aniso=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = color if len(color) == 4 else lin(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Anisotropic'].default_value = aniso
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = estr
    return m


def brushed(m, sx, sy, strength, radial=False):
    """Brushed-metal look: stretched noise into bump, tangent for anisotropy."""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    bp = nt.nodes.new('ShaderNodeBump')
    nz.inputs['Scale'].default_value = 1.0
    nz.inputs['Detail'].default_value = 6
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = 0.2
    if radial:
        sx_, at, cb = nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeMath'), nt.nodes.new('ShaderNodeCombineXYZ')
        ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        at.operation = 'ARCTAN2'
        nt.links.new(tc.outputs['Object'], sx_.inputs[0])
        nt.links.new(sx_.outputs['Y'], at.inputs[0]); nt.links.new(sx_.outputs['X'], at.inputs[1])
        nt.links.new(tc.outputs['Object'], ln.inputs[0])
        # Round the axis by a point on a circle and not by the angle itself, which jumps where it wraps.
        fl_ = nt.nodes.new('ShaderNodeCombineXYZ'); nm = nt.nodes.new('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'; sn = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(sx_.outputs['X'], fl_.inputs['X']); nt.links.new(sx_.outputs['Y'], fl_.inputs['Y']); nt.links.new(fl_.outputs[0], nm.inputs[0]); nt.links.new(nm.outputs['Vector'], sn.inputs[0])
        nt.links.new(sn.outputs['X'], cb.inputs['X']); nt.links.new(sn.outputs['Y'], cb.inputs['Y']); nt.links.new(ln.outputs['Value'], cb.inputs['Z'])
        nt.links.new(cb.outputs[0], mp.inputs['Vector'])
        tg = nt.nodes.new('ShaderNodeTangent'); tg.direction_type = 'RADIAL'; tg.axis = 'Z'
    else:
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        tg = nt.nodes.new('ShaderNodeTangent'); tg.direction_type = 'RADIAL'; tg.axis = 'Y'
    mp.inputs['Scale'].default_value = (sx, sx, sy) if radial else (sx, sy, 1)
    nt.links.new(mp.outputs[0], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs[0], b.inputs['Normal'])
    nt.links.new(tg.outputs[0], b.inputs['Tangent'])
    # slight roughness variation
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = b.inputs['Roughness'].default_value - 0.03
    mr.inputs['To Max'].default_value = b.inputs['Roughness'].default_value + 0.04
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs[0], b.inputs['Roughness'])


M = {}
PCOL = os.environ.get('PCOL', '#E9EBED'); GRAIN = float(os.environ.get('GRAIN', 1.0)); GSC = float(os.environ.get('GSC', 1.0))
def grain(m, base):
    """Fine brushed grain that survives denoising: streaks drive colour, roughness and bump at two scales."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    for l in list(b.inputs['Roughness'].links) + list(b.inputs['Normal'].links): nt.links.remove(l)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    def streak(sx, sy, detail):
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx * GSC, sy * GSC, 1)
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = detail
        nz.inputs['Roughness'].default_value = 0.7
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], nz.inputs['Vector'])
        return nz
    fine, mid = streak(0.05, 60.0, 8), streak(0.02, 14.0, 5)
    mx = nt.nodes.new('ShaderNodeMix'); mx.inputs['Factor'].default_value = 0.4
    nt.links.new(fine.outputs['Fac'], mx.inputs['A']); nt.links.new(mid.outputs['Fac'], mx.inputs['B'])
    c = lin(base)
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.3; cr.inputs['From Max'].default_value = 0.7
    cr.inputs['To Min'].default_value = 1 - 0.16 * GRAIN; cr.inputs['To Max'].default_value = 1 + 0.05 * GRAIN
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    mul.inputs['A'].default_value = c
    cb = nt.nodes.new('ShaderNodeCombineColor')
    nt.links.new(mx.outputs['Result'], cr.inputs['Value'])
    for k in ('Red', 'Green', 'Blue'): nt.links.new(cr.outputs[0], cb.inputs[k])
    nt.links.new(cb.outputs[0], mul.inputs['B']); nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 0.3; rr.inputs['From Max'].default_value = 0.7
    rr.inputs['To Min'].default_value = 0.24; rr.inputs['To Max'].default_value = 0.40
    nt.links.new(mx.outputs['Result'], rr.inputs['Value'])
    WEAR = float(os.environ.get('WEAR', 1.0))
    sm = nt.nodes.new('ShaderNodeTexNoise'); sm.inputs['Scale'].default_value = 0.012; sm.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], sm.inputs['Vector'])
    smr = nt.nodes.new('ShaderNodeMapRange'); smr.inputs['From Min'].default_value = 0.35; smr.inputs['From Max'].default_value = 0.75
    smr.inputs['To Min'].default_value = 0.0; smr.inputs['To Max'].default_value = 0.10 * WEAR
    nt.links.new(sm.outputs['Fac'], smr.inputs['Value'])
    acc = nt.nodes.new('ShaderNodeMath'); acc.operation = 'ADD'
    nt.links.new(rr.outputs[0], acc.inputs[0]); nt.links.new(smr.outputs[0], acc.inputs[1])
    last = acc
    for ang, sc in ((0.5, 0.9), (-0.9, 0.6), (1.4, 1.3)):
        mp2 = nt.nodes.new('ShaderNodeMapping'); mp2.inputs['Rotation'].default_value = (0, 0, ang); mp2.inputs['Scale'].default_value = (0.004 * sc, 1.6 * sc, 1)
        nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 1.0; nz2.inputs['Detail'].default_value = 1
        nt.links.new(tc.outputs['Object'], mp2.inputs['Vector']); nt.links.new(mp2.outputs[0], nz2.inputs['Vector'])
        th = nt.nodes.new('ShaderNodeMapRange'); th.inputs['From Min'].default_value = 0.735; th.inputs['From Max'].default_value = 0.75
        th.inputs['To Min'].default_value = 0.0; th.inputs['To Max'].default_value = -0.10 * WEAR
        nt.links.new(nz2.outputs['Fac'], th.inputs['Value'])
        a2 = nt.nodes.new('ShaderNodeMath'); a2.operation = 'ADD'
        nt.links.new(last.outputs[0], a2.inputs[0]); nt.links.new(th.outputs[0], a2.inputs[1]); last = a2
    nt.links.new(last.outputs[0], b.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = float(os.environ.get('BUMP', 0.12)); bp.inputs['Distance'].default_value = 0.2
    nt.links.new(mx.outputs['Result'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
M['panel'] = mat('panel', PCOL, 0.32, float(os.environ.get('PMET', 0.5)), aniso=0.7); brushed(M['panel'], 0.03, 9.0, 0.12); grain(M['panel'], PCOL)
M['rail'] = mat('rail', '#D6D8DB', 0.32, float(os.environ.get('PMET', 0.5)), aniso=0.7); brushed(M['rail'], 0.03, 9.0, 0.12); grain(M['rail'], '#D6D8DB')
M['back'] = mat('back', '#020203', 0.9)
M['ivory'] = mat('ivory', '#040506', 0.7)
M['mute'] = mat('mute', '#14171C', 0.7)
M['ink'] = mat('ink', '#F2F2EF', 0.55)
M['steel'] = mat('steel', '#C9CCD2', 0.24, 1.0)
M['black'] = mat('black', '#050506', 0.5)
M['body'] = mat('body', '#0D0E12', 0.36, 0.0, coat=0.25)
# The silver cap is matte too: a satin metal with no brushing and no bright ring of reflection.
M['cap'] = mat('cap', '#B9BCC2', 0.62, 0.55)
M['glass'] = mat('glass', '#020304', 0.06, 0.0, coat=1.0)
M['lens'] = mat('lens', '#020304', 0.06, 0.0, coat=1.0)
if BAKE:      # a coated display glass: it must not mirror the soft box overhead, or it reads as grey
    M['glass'] = mat('glass', '#030405', 0.10); M['glass'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.10
M['val'] = mat('val', '#8A2E00', 0.55)
for _k in ('ivory', 'mute', 'val'):
    M[_k].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.03
    M[_k].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
M['off'] = mat('ledoff', '#1A2230', 0.3)
SIG = {'a': '#F29A1F', 'c': '#1FC4BC', 'g': '#F0447A'}
for k, v in SIG.items():
    M['col_' + k] = mat('col_' + k, v, 0.32, coat=0.4)
    M['cab_' + k] = mat('cab_' + k, v, 0.42, coat=0.15)
    M['lit_' + k] = mat('lit_' + k, v, 0.3, emit=v, estr=5.0)
CAB = ['#E3B21C', '#C63A2B', '#2A63B8', '#2E8B57', '#D8D9DB', '#1C1D20']
for i, v in enumerate(CAB):
    M['cab%d' % i] = mat('cab%d' % i, v, 0.5, coat=0.08)
    _nt = M['cab%d' % i].node_tree; _n = _nt.nodes.new('ShaderNodeTexNoise'); _n.inputs['Scale'].default_value = 900; _n.inputs['Detail'].default_value = 2
    _b = _nt.nodes.new('ShaderNodeBump'); _b.inputs['Strength'].default_value = 0.25; _b.inputs['Distance'].default_value = 0.002
    _nt.links.new(_n.outputs['Fac'], _b.inputs['Height']); _nt.links.new(_b.outputs[0], _nt.nodes['Principled BSDF'].inputs['Normal'])
M['col_n'] = mat('col_n', '#101114', 0.3, coat=0.5)
M['lit_w'] = mat('lit_w', '#F6F0DC', 0.3, emit='#F6F0DC', estr=6.0)
M['scr_t'] = mat('scr_t', '#1FC4BC', 0.5, emit='#45E0D8', estr=3.5)
M['scr_w'] = mat('scr_w', '#EDE6D2', 0.5, emit='#F3EDDc'.upper(), estr=2.8)
# fluted grip on the knob body
nt = M['body'].node_tree; b = nt.nodes['Principled BSDF']
tc = nt.nodes.new('ShaderNodeTexCoord'); sx_ = nt.nodes.new('ShaderNodeSeparateXYZ')
at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'
mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 36
sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'
geo = nt.nodes.new('ShaderNodeNewGeometry'); sz = nt.nodes.new('ShaderNodeSeparateXYZ')
ms = nt.nodes.new('ShaderNodeMath'); ms.operation = 'LESS_THAN'; ms.inputs[1].default_value = 0.6
mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 1.4
nt.links.new(tc.outputs['Object'], sx_.inputs[0]); nt.links.new(sx_.outputs['Y'], at.inputs[0]); nt.links.new(sx_.outputs['X'], at.inputs[1])
nt.links.new(at.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], sn.inputs[0])
nt.links.new(geo.outputs['Normal'], sz.inputs[0]); nt.links.new(sz.outputs['Z'], ms.inputs[0])
nt.links.new(sn.outputs[0], mm.inputs[0]); nt.links.new(ms.outputs[0], mm.inputs[1])
nt.links.new(mm.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])


def P(x, y, z=0.0):
    return Vector((x - W / 2, H / 2 - y, z))


def add(name, data, x, y, z=0.0, rot=0.0, mats=None):
    o = bpy.data.objects.new(name, data)
    col.objects.link(o)
    o.parent = root
    o.location = P(x, y, z)
    o.rotation_euler = (0, 0, rot)
    return o


def lathe(bm, prof, mi, segs=64, smooth=True):
    rings = []
    for r, z in prof:
        if r <= 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b_ in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1 and len(b_) == 1: continue
            if len(a) == 1: vs = [a[0], b_[i], b_[j]]
            elif len(b_) == 1: vs = [a[i], a[j], b_[0]]
            else: vs = [a[i], a[j], b_[j], b_[i]]
            f = bm.faces.new(vs); f.material_index = mi; f.smooth = smooth


def box(bm, cx, cy, cz, sx, sy, sz, mi, rotz=0.0, tilt=None):
    r = bmesh.ops.create_cube(bm, size=1.0)
    m = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rotz, 4, 'Z')
    if tilt is not None: m = m @ tilt
    m = m @ Matrix.Diagonal((sx, sy, sz, 1))
    bmesh.ops.transform(bm, matrix=m, verts=r['verts'])
    for v in r['verts']:
        for f in v.link_faces: f.material_index = mi


def mesh(name, build, mats):
    bm = bmesh.new(); build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    return me


STYLE = os.environ.get('STYLE', 'A')
M['k_teal'] = mat('k_teal', '#1E6E78', 0.46, coat=0.2)
M['k_ochre'] = mat('k_ochre', '#C08A2B', 0.46, coat=0.2)
M['k_skirt'] = mat('k_skirt', '#2A2B30', 0.62, coat=0.0)   # matte moulded finish
_nt = M['k_skirt'].node_tree; _n = _nt.nodes.new('ShaderNodeTexNoise'); _n.inputs['Scale'].default_value = 2400; _n.inputs['Detail'].default_value = 1
_b = _nt.nodes.new('ShaderNodeBump'); _b.inputs['Strength'].default_value = 0.12; _b.inputs['Distance'].default_value = 0.001
_nt.links.new(_n.outputs['Fac'], _b.inputs['Height']); _nt.links.new(_b.outputs[0], _nt.nodes['Principled BSDF'].inputs['Normal'])
M['k_knurl'] = mat('k_knurl', '#B4B7BC', 0.3, 1.0)
_nt = M['k_knurl'].node_tree; _b = _nt.nodes['Principled BSDF']
_tc = _nt.nodes.new('ShaderNodeTexCoord'); _sx = _nt.nodes.new('ShaderNodeSeparateXYZ')
_at = _nt.nodes.new('ShaderNodeMath'); _at.operation = 'ARCTAN2'
_mu = _nt.nodes.new('ShaderNodeMath'); _mu.operation = 'MULTIPLY'; _mu.inputs[1].default_value = 64
_sn = _nt.nodes.new('ShaderNodeMath'); _sn.operation = 'SINE'
_bp = _nt.nodes.new('ShaderNodeBump'); _bp.inputs['Strength'].default_value = 1.0; _bp.inputs['Distance'].default_value = 1.0
_nt.links.new(_tc.outputs['Object'], _sx.inputs[0]); _nt.links.new(_sx.outputs['Y'], _at.inputs[0]); _nt.links.new(_sx.outputs['X'], _at.inputs[1])
_nt.links.new(_at.outputs[0], _mu.inputs[0]); _nt.links.new(_mu.outputs[0], _sn.inputs[0]); _nt.links.new(_sn.outputs[0], _bp.inputs['Height']); _nt.links.new(_bp.outputs[0], _b.inputs['Normal'])
def knob_std(R, h, cap='cap'):
    # the small knobs are moulded plastic all through: cap and body
    if 'pl_silver' not in M:
        M['pl_silver'] = mat('pl_silver', '#C4C6CA', 0.45, 0.0, coat=0.0)
        M['pl_black'] = mat('pl_black', '#0E0F11', 0.45, 0.0, coat=0.0)
    capm = M['pl_black'] if cap == 'cap_amount' else M['pl_silver']
    def build(bm):
        k = R / 30.0
        lathe(bm, [(R, 0), (R, 4 * k), (R - 0.8 * k, 5.2 * k), (R - 3.6 * k, 6.2 * k), (R - 4.4 * k, 6.6 * k), (R - 5.6 * k, h - 2.2 * k), (R - 6.4 * k, h - 0.7 * k), (R - 7.6 * k, h), (R - 9.5 * k, h)], 0)
        _d = 0.0
        lathe(bm, [(R - 9.5 * k, h), (R - 9.9 * k, h - 0.5 * k), (R - 10.4 * k, h - 0.5 * k), ((R - 10.4 * k) * 0.66, h - 0.5 * k - 0.45 * _d), ((R - 10.4 * k) * 0.33, h - 0.5 * k - 0.85 * _d), (0, h - 0.5 * k - _d)], 1)
        if BAKE: return
        box(bm, 0, (R - 10.4 * k) * 0.56, h - 0.3 * k, 2.6 * k, (R - 10.4 * k) * 0.8, 0.6 * k, 2)
        box(bm, 0, R - 2.2 * k, 5.5 * k, 2.6 * k, 3.6 * k, 1.2 * k, 2)
    return mesh('knob%d%s' % (R, cap), build, [M['body'], capm, M['ink' if cap == 'cap_level' else 'ivory']])


SPUNV = int(os.environ.get('SPUNV', 0) or 0)       # which lathe-turned finish the big caps have; 0: the plain radial brushing
# Colours are well under aluminium's own: the soft box mirrored in a smooth cap is brighter than
# the picture's white, and a turned face photographed under one is exposed down the same way.
SPUN_FINISH = {1: dict(col='#6E7074', rough=0.28, aniso=0.95, fine=0.10, dr=0.06, coat=0.0),      # turned on a lathe, left bare
               2: dict(col='#74767A', rough=0.38, aniso=0.80, fine=0.06, dr=0.04, coat=0.2),      # turned, then satin anodised
               3: dict(col='#6E7074', rough=0.20, aniso=0.97, fine=0.08, dr=0.05, coat=0.0)}      # diamond cut: crisp and bright
if BAKE:      # the window's lights are softer and its tones roll off: aluminium's own colour, or the caps look like gunmetal
    SPUN_FINISH[2] = dict(col='#C2C4C8', rough=0.30, aniso=0.97, fine=0.06, dr=0.04, coat=0.0)


def spun(m, f):
    """A face turned on a lathe: concentric grooves too fine to count, a few broader bands where
    the tool fed unevenly, and highlights that fan out from the centre because every groove
    reflects along its own direction."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; new = nt.nodes.new; link = nt.links.new
    tc = new('ShaderNodeTexCoord'); sp = new('ShaderNodeSeparateXYZ'); fl = new('ShaderNodeCombineXYZ')
    ln = new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    link(tc.outputs['Object'], sp.inputs[0]); link(sp.outputs['X'], fl.inputs['X']); link(sp.outputs['Y'], fl.inputs['Y']); link(fl.outputs[0], ln.inputs[0])
    def rings(per_unit, detail):
        mu = new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = per_unit
        cb = new('ShaderNodeCombineXYZ'); nz = new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = detail
        link(ln.outputs['Value'], mu.inputs[0]); link(mu.outputs[0], cb.inputs['X']); link(cb.outputs[0], nz.inputs['Vector'])
        return nz
    fine, broad = rings(9.0, 2.0), rings(1.3, 1.0)
    b1 = new('ShaderNodeBump'); b1.inputs['Strength'].default_value = f['fine']; b1.inputs['Distance'].default_value = 0.05
    b2 = new('ShaderNodeBump'); b2.inputs['Strength'].default_value = f['fine'] * 0.6; b2.inputs['Distance'].default_value = 0.12
    link(fine.outputs['Fac'], b1.inputs['Height']); link(broad.outputs['Fac'], b2.inputs['Height'])
    link(b1.outputs[0], b2.inputs['Normal']); link(b2.outputs[0], b.inputs['Normal'])
    mr = new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = f['rough'] - f['dr']; mr.inputs['To Max'].default_value = f['rough'] + f['dr']
    link(broad.outputs['Fac'], mr.inputs['Value']); link(mr.outputs[0], b.inputs['Roughness'])
    tg = new('ShaderNodeTangent'); tg.direction_type = 'RADIAL'; tg.axis = 'Z'; link(tg.outputs[0], b.inputs['Tangent'])
    b.inputs['Coat Roughness'].default_value = 0.2


def knob_mesh(R, h, cap='cap'):
    k = R / 30.0
    if R <= 30: return knob_std(R, h, cap)
    def build(bm):         # C: wide indexed skirt, slim pointer cap
        lathe(bm, [(R, 0), (R, 2.2 * k), (R - 1 * k, 3.2 * k), (R - 11 * k, 4.6 * k)], 0)
        lathe(bm, [(R - 11 * k, 4.6 * k), (R - 11.6 * k, h - 2 * k), (R - 13 * k, h)], 0)
        _d = float(os.environ.get('DISH', 0.0)) * k
        if SPUNV and cap != 'cap':
            # The cap as a turned disc standing a little proud of its bezel: a polished chamfer
            # round the edge, a shallow dish, and the pointer as a filled engraving that follows it.
            rc = R - 13 * k; ch = (1.5 if SPUNV == 3 else 1.0) * k; rf = rc - ch; top = h + 0.3 * k + ch * 0.8
            lathe(bm, [(rc, h), (rc, h + 0.3 * k), (rf, top)], 4)
            dish = lambda r: top - _d * 0.6 * (1.0 - (r / rf) ** 2)
            lathe(bm, [(rf * (1.0 - q / 12.0), dish(rf * (1.0 - q / 12.0))) for q in range(13)], 1)
            w = 1.0 * k; row = []
            for q in range(0 if BAKE else 13):
                y = rf * 0.96 * q / 12.0; z = dish(y) + 0.05 * k
                row.append((bm.verts.new((-w, y, z)), bm.verts.new((w, y, z))))
            for (a0, a1), (b0, b1) in zip(row, row[1:]):
                fc = bm.faces.new([a0, a1, b1, b0]); fc.material_index = 2
        else:
            # The dish as a smooth bowl in many rings: in a few conical bands, each band mirrored
            # the sun along one radius, a thin bright line from the centre that did not turn with the knob.
            rf = R - 13.9 * k
            lathe(bm, [(R - 13 * k, h), (R - 13.3 * k, h - 0.15 * k)] + [(rf * (1.0 - q / 16.0), h - 0.4 * k - _d * (1.0 - (1.0 - q / 16.0) ** 2)) for q in range(17)], 1)
            box(bm, 0, (R - 13 * k) * 0.5, h - 0.1 * k, 2.6 * k, (R - 13 * k) * 0.95, 0.6 * k, 2)
        for q in range(0 if BAKE else 9):
            a = math.radians(-120 + 30 * q)
            box(bm, (R - 5.5 * k) * math.sin(a), (R - 5.5 * k) * math.cos(a), 3.9 * k, 1.5 * k, (6.5 if q % 4 == 0 else 4.2) * k, 0.5 * k, 3, -a)
    if 'cap_edge' not in M: M['cap_edge'] = mat('cap_edge', '#D8DADC', 0.12, 1.0)      # the chamfer, cut bright
    return mesh('knobC%d%s' % (R, cap), build, [M['k_skirt'], M[cap], M['ink' if cap == 'cap_level' else 'ivory'], M['ink'], M['cap_edge']])


def jack_mesh(t):
    def build(bm):
        lathe(bm, [(13.2, 0), (13.2, 1.4), (12.4, 2.0), (6, 2.0)], 0, 48)
        lathe(bm, [(10.4, 2.0), (10.4, 5.0), (9.9, 5.6), (6.4, 5.6)], 1, 6, smooth=False)
        lathe(bm, [(6.4, 5.6), (6.4, 7.6), (5.9, 8.1), (4.3, 8.1), (4.0, 7.6), (4.0, 0.6), (0, 0.6)], 1, 32)
        lathe(bm, [(4.0, 0.7), (0, 0.7)], 2, 32)
    return mesh('jack_' + t, build, [M['col_n'], M['steel'], M['black']])


def plug_mesh(t):
    def build(bm):
        lathe(bm, [(8.6, 8.2), (8.6, 9.4), (9.6, 10.2), (9.6, 30), (8.8, 31.2), (5.2, 36), (4.2, 44), (0, 44)], 0, 40)
        lathe(bm, [(9.75, 14), (9.75, 16.5)], 1, 40)
    return mesh('plug_%s' % t, build, [M['cab%s' % t], M['steel']])


def toggle_mesh(pos, nut=True, lever=True):
    def build(bm):
        if nut: lathe(bm, [(8.2, 0), (8.2, 2.6), (7.6, 3.2), (5, 3.2)], 0, 6, smooth=False)
        if nut: lathe(bm, [(5, 3.2), (5, 4.6), (4.2, 5.4), (0, 5.8)], 0, 24)
        if not lever: return
        a = math.radians((pos - 1) * 30)
        tilt = Matrix.Rotation(a, 4, 'Y')
        n0 = len(bm.verts)
        lathe(bm, [(2.6, 4), (2.9, 14), (3.9, 24), (3.6, 26.4), (2.2, 27.8), (0, 28)], 0, 20)
        bm.verts.ensure_lookup_table()
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, 3)) @ tilt @ Matrix.Translation((0, 0, -3)), verts=bm.verts[n0:])
    return mesh('tog%g' % pos, build, [M['steel']])


def simple(name, build, mats):
    return mesh(name, build, mats)

M['ban_in'] = mat('ban_in', '#0C0D10', 0.32, coat=0.5)
M['ban_out'] = mat('ban_out', '#D8D5CC', 0.34, coat=0.4)
M['nickel'] = mat('nickel', '#B9B4A6', 0.28, 1.0)
M['aud_plug'] = mat('aud_plug', '#131417', 0.38, coat=0.3)
M['aud_cab'] = mat('aud_cab', '#17181B', 0.5, coat=0.1)
def mini_mesh():
    def build(bm):
        lathe(bm, [(21, 0), (21, 0.8), (19.6, 1.3), (12, 1.3)], 0, 48)
        lathe(bm, [(18.8, 1.3), (18.8, 8.2), (17.6, 9.2), (12.2, 9.2)], 1, 6, smooth=False)
        lathe(bm, [(12.2, 9.2), (12.2, 12.2), (11.4, 13.2), (7.7, 13.2), (7.1, 12.6), (7.1, 1.0), (0, 1.0)], 1, 36)
        lathe(bm, [(7.1, 1.1), (0, 1.1)], 2, 32)
    return mesh('minijack', build, [M['steel'], M['steel'], M['black']])
def banana_mesh(out):
    def build(bm):
        lathe(bm, [(21.4, 0), (21.4, 9.0), (19.6, 11.6), (11.4, 11.6)], 0, 56)
        lathe(bm, [(11.4, 11.6), (11.4, 12.8), (10.6, 13.4), (8.5, 13.4), (8.15, 12.8), (8.15, 1.0), (0, 1.0)], 1, 40)
        lathe(bm, [(8.15, 1.1), (0, 1.1)], 2, 32)
    return mesh('banana_%s' % out, build, [M['ban_time'] if out == 't' else M['ban_out' if out else 'ban_in'], M['nickel'], M['black']])
def side_relief(bm, r, z, x0, mi):
    n0 = len(bm.verts)
    lathe(bm, [(r, 0), (r, 9), (r * 0.8, 15), (0, 15)], mi, 24)
    bm.verts.ensure_lookup_table()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((x0, 0, z)) @ Matrix.Rotation(math.radians(90), 4, 'Y'), verts=bm.verts[n0:])
def aud_plug_mesh():
    def build(bm):
        lathe(bm, [(12.6, 13.4), (12.6, 16), (16.5, 18), (16.5, 48), (15.2, 50), (6.2, 50), (6.2, 44), (0, 44)], 0, 40)
        lathe(bm, [(16.7, 21), (16.7, 24.5)], 1, 40)
        lathe(bm, [(6.2, 44.2), (0, 44.2)], 2, 24)
        side_relief(bm, 6.2, 34, 15.5, 0)
    return mesh('aud_plug', build, [M['aud_plug'], M['steel'], M['black']])
def ban_plug_mesh(i):
    def build(bm):
        lathe(bm, [(11.2, 13.4), (11.2, 15), (19.4, 17), (19.4, 55), (18, 57), (9, 57), (9, 49), (0, 49)], 0, 44)
        lathe(bm, [(19.6, 20), (19.6, 22.5)], 1, 44)
        lathe(bm, [(9, 49.2), (0, 49.2)], 2, 24)
        side_relief(bm, 7.4, 38, 18.4, 0)
    return mesh('ban_plug%d' % i, build, [M['cab%d' % i], M['nickel'], M['black']])
# colour code by function: SpaceLab's own palette and mapping
# Knob caps say what a knob is for: slate blue for pitch and rate, ochre for timbre and shape,
# graphite for the small amount knobs beside a control input, and plain metal for levels and the rest.
CODE = [('rate', 'PITCH / RATE', os.environ.get('CAPC', '#C9CBCF')), ('timbre', 'TIMBRE', os.environ.get('CAPC', '#C9CBCF')), ('amount', 'AMOUNT', '#101114')]
for cid, _n, _hx in CODE:
    if cid == 'amount':
        M['cap_' + cid] = mat('cap_' + cid, _hx, float(os.environ.get('CAPR', 0.55)), 0.0, coat=0.0)
    else:
        # bead-blasted aluminium: matte, but metal
        M['cap_' + cid] = mat('cap_' + cid, _hx, float(os.environ.get('CAPR', 0.55)), float(os.environ.get('CAPM', 1.0)), coat=0.0, aniso=float(os.environ.get('CAPA', 0.0)))
        if SPUNV:
            _f = SPUN_FINISH[SPUNV]
            if os.environ.get('SPUNC'): _f = dict(_f, col=os.environ['SPUNC'])
            for _q in ('rough', 'aniso', 'fine', 'dr'):
                if os.environ.get('SPUN_' + _q): _f = dict(_f, **{_q: float(os.environ['SPUN_' + _q])})
            M['cap_' + cid] = mat('cap_' + cid, _f['col'], _f['rough'], 1.0, coat=_f['coat'], aniso=_f['aniso']); spun(M['cap_' + cid], _f)
        elif os.environ.get('SPUN'): brushed(M['cap_' + cid], 0.3, 55.0, float(os.environ.get('SPUN')), radial=True)
import re as _re
def code_of(mid, lb):
    lb = lb.upper()
    if mid in ('relay',) or lb in ('VIEW VOICE', 'VOICES', 'STAGE', 'LOOP END', 'START COUNT', 'OCTAVES', 'PRESET', 'BEND RANGE', 'INTERVAL', 'VOLTAGE', 'CENTS'): return None
    if _re.search(r'(AMT| CV| FM|^FM$|^CV$)$', lb) or lb in ('MOD FM', 'MOD CV', 'DEPTH CV'): return 'amount'
    if _re.search(r'PITCH|FINE|TRIM|FREQ|SHIFT|CARRIER', lb): return 'rate'
    if _re.search(r'ATTACK|DECAY|RATE|TEMPO|DELAY|SMOOTH|SWING|^GATE$', lb): return 'rate'
    if _re.search(r'LEVEL|PAN|MONITOR|GAIN|MIX|BLEND', lb): return None
    if _re.search(r'TIMBRE|SYMMETRY|ORDER|SHAPE|INDEX|MORPH|WARP|WIDTH|DEPTH|RANDOM|SPREAD|SKEW|Q', lb): return 'timbre'
    return None
KNOB = {76: knob_mesh(38, 30, 'cap_rate'), 52: knob_mesh(26, 23)}      # every big silver cap is the same spun one
KNOBC = {(sz, cid): knob_mesh(sz // 2, 30 if sz == 76 else 23, 'cap_' + cid) for sz in (76, 52) for cid, _n, _c in CODE}
CODED = []
JACK = {t: jack_mesh(t) for t in 'acg'}
PLUG = {i: ban_plug_mesh(i) for i in range(len(CAB))}
APLUG = aud_plug_mesh(); MINI = mini_mesh(); M['ban_time'] = mat('ban_time', '#B3261E', 0.42, 0.0, coat=0.3)
BAN = {0: banana_mesh(0), 1: banana_mesh(1), 't': banana_mesh('t')}
import re as _re2
def is_timing(lb): return bool(_re2.match(r'(TRIG|GATE|START|STOP|PULSE|END) [A-H]$|CLOCK IN$|RESET$|NEXT IN$|PREV IN$|PICK TRIG$|SAMPLE [AB]$|ARP GATE$', lb.upper()))
TOG = [toggle_mesh(i) for i in range(3)]
NUT = toggle_mesh(1, lever=False)
TICK = simple('tick', lambda bm: box(bm, 0, 0, 0.12, 1.3, 4.0, 0.24, 0), [M['ivory']])
TICKL = simple('tickl', lambda bm: box(bm, 0, 0, 0.12, 1.7, 6.0, 0.24, 0), [M['ivory']])
SCREW = simple('screw', lambda bm: (lathe(bm, [(9.2, 0), (9.2, 1.2), (8.6, 2.2), (6.8, 3.1), (3.5, 3.6), (0, 3.7)], 0, 40), box(bm, 0, 0, 3.55, 10.5, 1.9, 0.5, 1), box(bm, 0, 0, 3.55, 1.9, 10.5, 0.5, 1), box(bm, 0, 0, 3.6, 3.4, 3.4, 0.5, 1, math.radians(45))), [M['steel'], M['black']])


LEGEND = float(os.environ.get('LEGEND', 1.27))      # how much larger the small legends are set than first drawn

def fit(lb, nominal, cw, per):
    """A small legend's size and its squeeze along the line, so that it is LEGEND times as tall
    and still stays inside its cell `cw` wide (`per` is its width a letter at `nominal`)."""
    size = nominal * LEGEND
    natural = len(lb) * per * LEGEND
    if natural <= cw: return size, 1.0
    squeeze = cw / natural
    if squeeze < 0.80: size *= squeeze / 0.80; squeeze = 0.80
    return size, squeeze

def text(s, x, y, size, m, align='CENTER', font=FB, z=0.22, spacing=1.06, squeeze=1.0, small=False):
    if os.environ.get('PLATE') and (m is M['val'] or m is M['scr_t'] or m is M['scr_w']): return None
    # Small legends are set a size larger and in the full-black ink, so they hold up at 100% scale.
    if size <= 9.5 and m is M['mute']: size = size * 1.13; m = M['ivory']
    if small: size = size * LEGEND
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body = s; cu.font = font; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.space_character = spacing; cu.extrude = 0.14 if BAKE else 0.0
    cu.materials.append(m)
    o = add('t', cu, x, y, z)
    if squeeze != 1.0: o.scale = (squeeze, 1.0, 1.0)
    return o


def slab(x0, y0, x1, y1, z0, z1, m, bevel=0.0, name='slab'):
    me = simple(name, lambda bm: box(bm, 0, 0, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, 0), [m])
    o = add(name, me, (x0 + x1) / 2, (y0 + y1) / 2)
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = 3
    return o



slab(-30, -30, W + 30, H + 30, -6, -4.5, M['back'], name='back')
slab(0, 0, W, H, -5, -1.2, M['rail'], 0.6, 'frame')
# A dark recess under the modules: it shows in the gaps between them as seams and rails.
M['recess'] = mat('recess', '#16181C', 0.6)
slab(FR - 1, TOP - 1, W - FR + 1, TOP + 2 * PH + 1, -1.2, -0.75, M['recess'], 0.0, 'recess')
BTN = simple('btn', lambda bm: box(bm, 0, 0, 1.6, 26, 15, 3.2, 0), [M['off']])
add('logo', simple('logo', lambda bm: lathe(bm, [(6, 0), (6, 0.6), (4.5, 2.2), (0, 2.8)], 0, 32), [M['ivory']]), 40, 23, -1.2)
ring = add('ring', simple('ring', lambda bm: lathe(bm, [(12.6, 0), (12.6, 0.7), (14.4, 0.7), (14.4, 0)], 0, 64), [M['val']]), 40, 23, -1.0, math.radians(28))
ring.scale = (1, 0.42, 1)
text('SPACELAB', 68, 23, 22, M['ivory'], 'LEFT', FB, z=-1.0, spacing=1.55)
text('zerosize audio', 262, 24, 11, M['mute'], 'LEFT', FS, z=-1.0)
_kx = 560
for cid, _n, _col in (CODE if os.environ.get('KEY') else []):
    add('key', simple('key' + cid, lambda bm: lathe(bm, [(6.5, 0), (6.5, 1.2), (5.5, 2.0), (0, 2.2)], 0, 28), [M['cap_' + cid]]), _kx, 23, -1.2)
    text(_n, _kx + 14, 23.5, 11.5, M['ivory'], 'LEFT', FB, z=-1.0, spacing=1.12); _kx += 42 + len(_n) * 10.5
def display(x0, y0, x1, y1, z):
    """A display let into the panel: glass at the bottom of a shallow black frame, which shades it."""
    slab(x0, y0, x1, y1, z, z + 0.6, M['glass'], 0.25, 'glass')
    if not BAKE: return
    if 'frame' not in M: M['frame'] = mat('frame', '#0B0C0E', 0.42)
    f, h = 2.4, 3.4
    for a in ((x0 - f, y0 - f, x1 + f, y0), (x0 - f, y1, x1 + f, y1 + f), (x0 - f, y0, x0, y1), (x1, y0, x1 + f, y1)): slab(*a, z, z + h, M['frame'], 0.7, 'bezel')
display(W - 330, 7, W - 30, 39, -1.2)
if BAKE:      # the case strip's other displays: where src/ui.blood has them
    for _a, _b in ((1500, 1624), (440, 564), (580, 826), (842, 930), (946, 1232)): display(_a, 7, _b, 39, -1.2)
text('012', W - 316, 23, 13, M['scr_t'], 'LEFT', FS, -0.5)
text('Perihelion', W - 280, 23, 13, M['scr_w'], 'LEFT', FS, -0.5)
text('4 VOICES', W - 44, 23, 10, M['scr_t'], 'RIGHT', FS, -0.5)
text('INTERNAL ROUTES', W - 540, 17, 8, M['mute'], 'LEFT', FB, z=-1.0, spacing=1.1, small=True)
text('SHOWN', W - 520, 30, 8, M['val'], 'LEFT', FB, z=-1.0, spacing=1.1)
add('tog', TOG[2], W - 400, 23, -1.2).scale = (1.3, 1.3, 1.3)
HOSTSRC = (W - 400, 23)
PLATE = bool(os.environ.get('PLATE')); KOBJ = {}; KALL = []      # two knobs of a module can share a label: KALL has every one
jl = {}; bpos = {}; dpos = {}; kpos = {}; MODX = {}
SUB = {'helix': 'COMPLEX OSCILLATOR', 'prism': 'WAVETABLE OSCILLATOR', 'flux': 'NOISE / RANDOM / FILTERS', 'sideband': 'SHIFTER / RING MOD', 'aperture': 'GATES', 'relay': 'MIDI / PRESETS', 'cadence': 'SEQUENCER', 'arc': 'ENVELOPES', 'dock': 'MIXER / OUTPUTS', 'vector': 'EXPRESSION / ARP / VOICES'}
for ri, row in enumerate(ROWS):
    mx = FR
    for ci_, d in enumerate(row):
        w = PW * UNITS.get(d['id'], 1); my = TOP + ri * PH
        if ci_: mx += PW * UNITS.get(row[ci_ - 1]['id'], 1)
        slab(mx + 2.2, my + 2.2, mx + w - 2.2, my + PH - 2.2, -4, 0, M['panel'], 0.7, 'panel_' + d['id'])
        for sxp, syp in ((12, 12), (w - 12, 12), (12, PH - 12), (w - 12, PH - 12)):
            add('screw', SCREW, mx + sxp, my + syp, 0, (mx + sxp * 7 + syp) % 3.1)
        jl[d['id']] = []; MODX[d['id']] = (mx, my, w)
        if d['id'] == '_blank':
            add('logo', simple('logo2', lambda bm: lathe(bm, [(15, 0), (15, 1.2), (11, 5), (0, 6.5)], 0, 48), [M['ivory']]), mx + w / 2, my + PH / 2)
            rg = add('ring', simple('ring2', lambda bm: lathe(bm, [(31, 0), (31, 1.2), (35, 1.2), (35, 0)], 0, 96), [M['val']]), mx + w / 2, my + PH / 2, 0.2, math.radians(28))
            rg.scale = (1, 0.42, 1)
            continue
        slab(mx + w - 56, my + 16, mx + w - 30, my + 30, 0, 0.5, M['black'], 0.2, 'well')
        if not BAKE: add('btn', simple('hbtn', lambda bm: box(bm, 0, 0, 1.4, 22, 10.5, 2.8, 0), [M['off']]), mx + w - 43, my + 23, 0.3)
        if not BAKE: slab(mx + w - 48, my + 19, mx + w - 38, my + 21.5, 2.9, 3.4, M['glass'] if PLATE else M['lit_a'], 0.0, 'bled')
        text('RECALL', mx + w - 62, my + 23, 7.8, M['mute'], 'RIGHT', FB, spacing=1.08, small=True)
        text(d['name'], mx + 30, my + 23, 17, M['ivory'], 'LEFT', FB, spacing=1.3)
        if d['id'] in SUB: text(SUB[d['id']], mx + 30 + len(d['name']) * 16.2 + 14, my + 24, 9.0, M['mute'], 'LEFT', FB, spacing=1.14, small=True)
        slab(mx + 22, my + 35.6, mx + w - 22, my + 36.6, 0, 0.2, M['ivory'], name='rule')
        y = HEAD
        ch = content_h(d); fz = min(1.0, BUD / float(ch))
        gap = max(0.0, (BUD - ch)) / len(d['sections'])
        def d_knob(k, cx, ytop, s, cw):
            cy = ytop + 9 + s / 2
            kpos[(d['id'], k['label'])] = (cx, cy, s)
            v = float(k.get('value', 0.5))
            _c = code_of(d['id'], k['label']); CODED.append((d['id'], k['label'], _c))
            KALL.append(None); KOBJ[(d['id'], k['label'])] = KALL[-1] = add('knob', KNOBC[(s, _c)] if _c else KNOB[s], cx, cy, 0, -math.radians(-135 + 270 * v))
            for q_ in (range(11) if s < 76 else ()):
                a = math.radians(-135 + 27 * q_)
                rr = s / 2 + (6.6 if q_ % 5 == 0 else 5.6)
                add('tick', TICKL if q_ % 5 == 0 else TICK, cx + rr * math.sin(a), cy - rr * math.cos(a), 0, -a)
            lb = k['label'].upper()
            _fs, _sq = fit(lb, 10.0, cw, 6.4)
            text(lb, cx, cy + s / 2 + 15.7, _fs, M['ivory'], font=FB, spacing=1.06, squeeze=_sq)
        def d_switch(k, cx, ytop):
            ps = k.get('positions', ['OFF', 'ON']); p = min(int(k.get('pos', 0)), len(ps) - 1)
            text(k['label'].upper(), cx - 24, ytop + 12.5, 9.0, M['mute'], 'CENTER', FB, spacing=1.08, small=True, squeeze=0.9)
            text(str(ps[p]).upper(), cx - 44, ytop + 27.5, 9.0, M['val'], 'LEFT', FB, spacing=1.08)
            tp = 1 if len(ps) == 1 else (0 if p == 0 else 2 if p == len(ps) - 1 else 1)
            add('tog', NUT if BAKE else TOG[tp], cx + 30, ytop + 21).scale = (1.3, 1.3, 1.3)
        def d_button(k, cx, ytop, cw):
            slab(cx - 15, ytop + 3, cx + 15, ytop + 22, 0, 0.5, M['black'], 0.2, 'well')
            if not BAKE: add('btn', BTN, cx, ytop + 12.5, 0.3)
            if not BAKE: slab(cx - 6, ytop + 7, cx + 6, ytop + 10, 3.3, 3.8, M['lit_a'] if (k.get('lit') and not PLATE) else M['glass'], 0.0, 'bled')
            bpos[(d['id'], k['label'])] = (cx, ytop + 12.5)
            lb = k['label'].upper()
            _fs, _sq = fit(lb, 8.4, cw, 5.5)
            text(lb, cx, ytop + 32, _fs, M['ivory'], font=FB, spacing=1.05, squeeze=_sq)
        def d_jack(j, cx, ytop, cw, i):
            cy = ytop + 23
            isaud = j['label'] in AUD.get(d['id'], ())
            jl[d['id']].append((j['label'], j.get('dir', 'in'), cx, cy, isaud))
            add('jack', MINI if isaud else BAN['t' if is_timing(j['label']) else (1 if j.get('dir') == 'out' else 0)], cx, cy, 0, (i * 0.37) % 1.0)
            lb = j['label'].upper()
            fs, _sq = fit(lb, 8.6, cw - 3, 5.6)
            if j.get('dir') == 'out':
                hw = min(cw / 2 - 0.8, fs * _sq * 0.36 * len(lb) + 3.5)
                slab(cx - hw, cy + 23.2, cx + hw, cy + 36.4, 0, 0.18, M['ivory'], 0.0, 'plate')
                text(lb, cx, cy + 29.8, fs, M['ink'], font=FB, z=0.45, spacing=1.04, squeeze=_sq)
            else:
                text(lb, cx, cy + 29.8, fs, M['ivory'], font=FB, spacing=1.04, squeeze=_sq)
        for si, sec in enumerate(d['sections']):
            if si: y += gap
            text(sec['title'].upper(), mx + 22, my + y + 10, 9.2, M['ivory'], 'LEFT', FB, spacing=1.18, small=True)
            tw = 22 + len(sec['title']) * 7.2 * LEGEND + 10
            slab(mx + tw, my + y + 9.7, mx + w - 22, my + y + 10.3, 0, 0.2, M['mute'], name='rule')
            y += 18 * fz
            for r in sec['rows']:
                t = r['type']; items = r.get('items', [])
                n = max(1, len(items)); cw = (w - 24) / n; rh = rowh(r); yt = my + y
                for i, k in enumerate(items):
                    cx = mx + 12 + cw * (i + 0.5)
                    kind = k.get('kind') if t == 'mixed' else {'knobs': 'knob', 'switches': 'switch', 'buttons': 'button', 'jacks': 'jack'}.get(t)
                    if kind == 'knob': d_knob(k, cx, yt, 76 if (k.get('size') == 'big' if t == 'mixed' else r.get('size') == 'big') else 52, cw)
                    elif kind == 'switch': d_switch(k, cx, yt + (rh - 44) / 2)
                    elif kind == 'button': d_button(k, cx, yt + (rh - 40) / 2, cw)
                    elif kind == 'jack': d_jack(k, cx, yt + (rh - 58) / 2, cw, i)
                if t == 'display':
                    dpos.setdefault(d['id'], (mx + w / 2, yt + 19.5))
                    display(mx + 22, yt + 4, mx + w - 22, yt + 35, 0)
                    text(str(r.get('left', '')), mx + 32, yt + 19.5, 11.5, M['scr_t'], 'LEFT', FS, 0.7)
                    text(str(r.get('right', '')), mx + w - 32, yt + 19.5, 11.5, M['scr_w'], 'RIGHT', FS, 0.7)
                elif t == 'meter':
                    nled = int((w - 110) / 11)
                    for c in range(2):
                        text('LR'[c], mx + 34, yt + 14 + c * 13, 7.4, M['mute'])
                        for q_ in range(nled):
                            on = q_ < nled * (0.72 if c else 0.66) and not PLATE
                            m = M['off'] if not on else M['lit_g'] if q_ > nled * 0.88 else M['lit_a'] if q_ > nled * 0.7 else M['lit_c']
                            x0, y0 = mx + 52 + q_ * 11, yt + 10 + c * 13
                            slab(x0, y0, x0 + 8, y0 + 7.5, 0, 1.2, m, 0.3, 'led')
                y += rh * fz

def find(mid, dr, label):
    for j in jl.get(mid, []):
        if j[1] == dr and j[0] == label: return j
    return None
WANT = [('relay', 'PITCH E', 'helix', 'MAIN CV'), ('relay', 'GATE E', 'cadence', 'START A'), ('relay', 'GATE E', 'arc', 'TRIG A'),
        ('helix', 'MAIN WAVE', 'flux', 'IN A'), ('flux', 'OUT A', 'aperture', 'IN A'),
        ('arc', 'OUT A', 'aperture', 'CV A'), ('arc', 'OUT A', 'flux', 'FRQ CV A'), ('arc', 'OUT A', 'prism', 'MORPH IN'),
        ('flux', 'MIX A', 'prism', 'MORPH IN'), ('aperture', 'OUT A', 'dock', 'IN 6'), ('aperture', 'OUT A', 'sideband', 'SIG IN')]
stack = {}; n = 0
if PLATE: WANT = []
for (ma, la, mb, lb_) in WANT:
    a = find(ma, 'out', la); b_ = find(mb, 'in', lb_)
    if not a or not b_: print('NO JACK', ma, la, mb, lb_); continue
    aud = a[4]
    x1, y1, x2, y2 = a[2], a[3], b_[2], b_[3]
    dist = math.hypot(x2 - x1, y2 - y1)
    ci = 0 if dist < 300 else 1 if dist < 650 else 2 if dist < 1100 else 3 if dist < 1500 else (4 + n % 2)
    step, zc, rx = (36.6, 34, 30) if aud else (43.6, 38, 33)
    ends = []
    for (mid, lab, x, y_, ox, oy) in ((ma, la, x1, y1, x2, y2), (mb, lb_, x2, y2, x1, y1)):
        k = stack.get((mid, lab), 0); stack[(mid, lab)] = k + 1
        ang = math.atan2(-(oy - y_), ox - x) + (k * 0.5 - 0.25 if k else 0.0)
        o = add('plug', APLUG if aud else PLUG[ci], x, y_, k * step, ang)
        c = P(x, y_, zc + k * step) + Vector((math.cos(ang) * rx, math.sin(ang) * rx, 0))
        ends.append((c, Vector((math.cos(ang), math.sin(ang), 0))))
    sag = max(10, min(18 + dist * 0.07, (H - 24 - max(y1, y2)) / 0.75))
    cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = 5.4 if aud else 6.6; cu.bevel_resolution = 6; cu.resolution_u = 64; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1)
    hl = 40 + dist * 0.28
    for bp_, (c, dv) in zip(sp.bezier_points, ends):
        h = dv * hl + Vector((0, -sag, 22 + (n % 4) * 9))
        bp_.co = c
        if bp_ == sp.bezier_points[0]: bp_.handle_right = c + h; bp_.handle_left = c - h
        else: bp_.handle_left = c + h; bp_.handle_right = c - h
    cu.materials.append(M['aud_cab'] if aud else M['cab%d' % ci])
    o = bpy.data.objects.new('cable', cu); col.objects.link(o); o.parent = root
    n += 1
print('CABLES', n)

# internal routing: a lamp beside each replaceable destination, and the active routes as dashed lines
M['route'] = mat('route', '#0E8C86', 0.5, emit='#16B3AB', estr=1.6)
LAMP = simple('lamp', lambda bm: lathe(bm, [(4.2, 0), (4.2, 1.4), (3.2, 2.2), (0, 2.5)], 0, 20), [M['lit_a']])
LAMPOFF = simple('lampoff', lambda bm: lathe(bm, [(4.2, 0), (4.2, 1.4), (3.2, 2.2), (0, 2.5)], 0, 20), [M['lens']])
DASH = simple('dash', lambda bm: box(bm, 0, 0, 0, 13, 3.2, 0.6, 0), [M['route']])
def jpos(mid, label):
    for j in jl.get(mid, []):
        if j[0] == label: return (j[2], j[3])
def dashed(p, q):
    if PLATE: return
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); n_ = max(2, int(L / 22))
    ang = math.atan2(-dy, dx)
    for i in range(1, n_):
        t_ = i / float(n_)
        o = add('dash', DASH, p[0] + dx * t_, p[1] + dy * t_, 150, ang)
        o.visible_shadow = False
SEAM = TOP + PH
def route(a, mid, p, dy=-24):
    """Internal route drawn along the seams between panels, so it crosses as few controls as possible."""
    gx = MODX[mid][0] + 1.5; hy = p[1] + dy
    sy = 23 if a[1] < TOP else SEAM
    pts = [a, (a[0], sy), (gx, sy), (gx, hy), (p[0] - 12, hy)]
    for u, v in zip(pts, pts[1:]):
        if math.hypot(v[0] - u[0], v[1] - u[1]) > 30: dashed(u, v)
DEST = [('arc', 'TRIG %s' % c, True) for c in 'ABCD'] + [('aperture', 'VEL %s' % c, True) for c in 'ABCD'] + [('flux', 'IN A', True), ('flux', 'IN B', ('flux', 'IN B') not in stack and True), ('dock', 'EXT IN', True)]
src = dpos.get('relay')
for mid, lab, enabled in DEST:
    p = jpos(mid, lab)
    if not p: print('NO DEST', mid, lab); continue
    on = enabled and (mid, lab) not in stack
    add('lamp', LAMP if (on and not PLATE) else LAMPOFF, p[0] - 21, p[1] - 21)
    if not on: continue
    if mid in ('arc', 'aperture'): route(src, mid, (p[0] - 21, p[1] + 3))
    elif lab == 'IN B': dashed(jpos('flux', 'IN A'), p)
    elif lab == 'EXT IN': route(HOSTSRC, mid, (p[0] - 21, p[1] + 3))
    elif lab == 'IN A': dashed(jpos('flux', 'FLAT'), p)
for mid in ('helix', 'prism'):
    if (mid, 'NOTES') in bpos: route(src, mid, bpos[(mid, 'NOTES')], -16)

# activity lamps: teal, upper right of the jack they report on
LAMPT = simple('lampt', lambda bm: lathe(bm, [(4.2, 0), (4.2, 1.4), (3.2, 2.2), (0, 2.5)], 0, 20), [M['lit_c']])
ACT = [('arc', 'OUT %s' % c, c in 'AB') for c in 'ABCD'] + [('aperture', 'OUT %s' % c, c == 'A') for c in 'ABCD'] + \
      [('cadence', 'PULSE %s' % c, c == 'A') for c in 'ABCD'] + [('flux', 'HOLD A', True), ('flux', 'HOLD B', False), ('vector', 'ARP GATE', False)]
for mid, lab, on in ACT:
    p = jpos(mid, lab)
    if not p: print('NO ACT', mid, lab); continue
    add('lamp', LAMPT if (on and not PLATE) else LAMPOFF, p[0] + 21, p[1] - 21)
if ('helix', 'MOD PITCH') in kpos:
    cx, cy, sz = kpos[('helix', 'MOD PITCH')]
    add('lamp', LAMPOFF, cx + sz / 2 + 6, cy - sz / 2 + 2)

K = W / 1600.0
cam = bpy.data.cameras.new('cam'); cam.lens = 135; cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL'; cam.clip_end = 200
co = bpy.data.objects.new('cam', cam); col.objects.link(co)
co.location = (0, 0, (W / 2000.0) / (18 / 135)); scene.camera = co

def light(name, loc, size, power, color=(1, 1, 1), sy=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); col.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
soft = light('soft', (0.0, 0.0, 3.2 * K), 9.0 * K, SOFT * K * K)
soft.visible_camera = False
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = SUN; sun.angle = math.radians(float(os.environ.get('SUNANG', 14)))
so = bpy.data.objects.new('sun', sun); col.objects.link(so)
so.rotation_euler = (math.radians(float(os.environ.get('SUNX', -28))), math.radians(float(os.environ.get('SUNY', -22))), 0)
def softbox(name, loc, sx, sy, strength, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata([(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength; o_ = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o_.inputs['Surface']); me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.visible_camera = False; o.visible_diffuse = False; o.visible_shadow = False
    return o
SB = float(os.environ.get('SBOX', 5.0))
softbox('sb_l', (-1.7 * K, 0.2 * K, 2.2 * K), 0.28 * K, 1.5 * K, SB, (0, math.radians(38), 0))
softbox('sb_r', (1.7 * K, 0.2 * K, 2.2 * K), 0.22 * K, 1.5 * K, SB * 0.6, (0, math.radians(-38), 0))
softbox('sb_t', (0, 1.5 * K, 2.4 * K), 1.8 * K, 0.18 * K, SB * 0.8, (math.radians(35), 0, 0))
# black plastics are matte: they give back less of the light than a polished plastic would
for _nm in ('body', 'k_skirt', 'pl_black', 'black', 'cap_amount', 'aud_plug', 'ban_in', 'mute', 'recess', 'col_n', 'aud_cab'):
    if _nm in M:
        _b = M[_nm].node_tree.nodes['Principled BSDF']
        _b.inputs['Specular IOR Level'].default_value = float(os.environ.get('SPEC', 0.5))
        if os.environ.get('DEEP'):
            _c = _b.inputs['Base Color'].default_value; _k = float(os.environ['DEEP'])
            _b.inputs['Base Color'].default_value = (_c[0] * _k, _c[1] * _k, _c[2] * _k, 1)
            _b.inputs['Coat Weight'].default_value = 0.0
world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (float(os.environ.get('WORLD', 0.05)),) * 3 + (1,)
r = scene.render
r.engine = 'CYCLES'; r.resolution_x = W; r.resolution_y = H; r.resolution_percentage = PCT
r.image_settings.file_format = 'PNG'; r.filepath = OUT
c = scene.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.caustics_reflective = False; c.caustics_refractive = False
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
if os.environ.get('GPU'):       # GPU=METAL (or OPTIX, ...) renders on the graphics card
    _cp = bpy.context.preferences.addons['cycles'].preferences
    _cp.compute_device_type = os.environ['GPU']; _cp.get_devices()
    for _d in _cp.devices: _d.use = True
    c.device = 'GPU'; print('GPU', [(_d.name, _d.type) for _d in _cp.devices])
scene.view_settings.view_transform = os.environ.get('VIEW', 'AgX'); scene.view_settings.exposure = float(os.environ.get('EXPO', 0.0))
try: scene.view_settings.look = os.environ.get('LOOK', 'AgX - Medium High Contrast')
except Exception: pass
if os.environ.get('NOKNOBS'):
    # the plate by itself: the knobs are drawn over it from their own frames
    # (they stay in the scene, unseen by the camera: their soft shadows and their reflections in
    # the metal are part of the plate, since a knob's body does not move when it is turned)
    for ko_ in KALL: ko_.visible_camera = False
GPASS = os.environ.get('GPASS')
if GPASS:
    # What the real-time renderer shades from: every surface gives out, unlit, its colour
    # (albedo), the direction it faces after its bumps (normal), or how metallic, rough and
    # brushed it is (props). One sample is exact; no light, no denoising.
    for m in bpy.data.materials:
        if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
        nt = m.node_tree; b = nt.nodes['Principled BSDF']
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if out is None: continue
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.0
        def feed(sock, to):
            if sock.is_linked: nt.links.new(sock.links[0].from_socket, to)
            else: to.default_value = sock.default_value
        if GPASS == 'albedo':
            if b.inputs['Base Color'].is_linked: nt.links.new(b.inputs['Base Color'].links[0].from_socket, e.inputs['Color'])
            else: e.inputs['Color'].default_value = b.inputs['Base Color'].default_value
        elif GPASS == 'normal':
            if b.inputs['Normal'].is_linked: src = b.inputs['Normal'].links[0].from_socket
            else: src = nt.nodes.new('ShaderNodeNewGeometry').outputs['Normal']
            ma = nt.nodes.new('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'
            nt.links.new(src, ma.inputs[0]); ma.inputs[1].default_value = (0.5, 0.5, 0.5); ma.inputs[2].default_value = (0.5, 0.5, 0.5)
            nt.links.new(ma.outputs[0], e.inputs['Color'])
        else:
            cb = nt.nodes.new('ShaderNodeCombineColor')
            feed(b.inputs['Metallic'], cb.inputs[0]); feed(b.inputs['Roughness'], cb.inputs[1]); feed(b.inputs['Anisotropic'], cb.inputs[2])
            nt.links.new(cb.outputs[0], e.inputs['Color'])
        nt.links.new(e.outputs[0], out.inputs['Surface'])
    for ob in scene.objects:
        if ob.type == 'LIGHT': ob.hide_render = True
    world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    c.use_denoising = False; c.use_adaptive_sampling = False; c.max_bounces = 0
    scene.view_settings.view_transform = 'Standard' if GPASS == 'albedo' else 'Raw'
    try: scene.view_settings.look = 'None'
    except Exception: pass
if BAKE:
    # A scale mark that lands on a legend of the row above it is left out.
    bpy.context.view_layer.update()
    words = []
    for ob in scene.objects:
        if ob.type == 'FONT':
            c_ = [ob.matrix_world @ Vector(v) for v in ob.bound_box]
            words.append((min(v.x for v in c_), max(v.x for v in c_), min(v.y for v in c_), max(v.y for v in c_)))
    for ob in scene.objects:
        if ob.name.startswith('tick'):
            p_ = ob.matrix_world.translation; m_ = 0.0025
            if any(a - m_ < p_.x < b + m_ and c_ - m_ < p_.y < d_ + m_ for a, b, c_, d_ in words): ob.hide_render = True
    # Straight down, so that every part lands where its design position says at any height.
    cam.type = 'ORTHO'; cam.ortho_scale = W / 1000.0
    scene.view_settings.view_transform = 'Raw'; scene.view_settings.look = 'None'; scene.view_settings.exposure = -1.0      # half scale: room for highlights
    r.image_settings.color_depth = '16'
    for ob in scene.objects:
        if ob.name.startswith('sb_') or ob.type == 'LIGHT':
            ob.hide_render = {'sb_l': 'left', 'sb_t': 'top', 'sb_r': 'right'}.get(ob.name, 'key') != LIGHTS
    if LIGHTS != 'key': world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    for ko_ in KALL: ko_.visible_camera = False
    if BAKE != 'plate':
        scene.render.film_transparent = True; r.image_settings.color_mode = 'RGBA'
        for ob in scene.objects:
            if ob.type in ('MESH', 'FONT'): ob.visible_camera = False
        r.use_border = True; r.use_crop_to_border = True
        def shot(cx, cy, hw, hh, path):
            r.border_min_x, r.border_max_x = (cx - hw) / W, (cx + hw) / W
            r.border_min_y, r.border_max_y = 1 - (cy + hh) / H, 1 - (cy - hh) / H
            r.filepath = path; bpy.ops.render.render(write_still=True)
        if BAKE in ('big', 'silver', 'black'):
            at = {'big': ('helix', 'SHAPE'), 'silver': ('dock', 'GAIN'), 'black': ('helix', 'SHAPE AMT')}[BAKE]
            KOBJ[at].visible_camera = True; KOBJ[at].rotation_euler = (0, 0, 0)
            cx, cy, sz = kpos[at]; half = 46 if BAKE == 'big' else 34
            shot(cx, cy, half, half, OUT)
        elif BAKE == 'lever':
            x, y = 1116, 1120      # where nothing stands near it, over bare panel
            for ob in scene.objects:
                if ob.parent is root and ob.type in ('MESH', 'FONT') and abs(ob.location.x - P(x, y).x) < 60 and abs(ob.location.y - P(x, y).y) < 60 and not ob.name.startswith('panel'): ob.hide_render = True
            for f in range(9):
                o = add('lever', toggle_mesh(f / 4.0, nut=False), x, y); o.scale = (1.3, 1.3, 1.3)
                bpy.context.view_layer.update()
                shot(x, y, 32, 12, '%s_%d.png' % (OUT[:-4], f)); o.hide_render = True
        else:
            x, y = 1116, 1120
            for ob in scene.objects:
                if ob.parent is root and ob.type in ('MESH', 'FONT') and abs(ob.location.x - P(x, y).x) < 60 and abs(ob.location.y - P(x, y).y) < 60 and not ob.name.startswith('panel'): ob.hide_render = True
            M['cap_off'] = mat('cap_off', '#3A3C42', 0.34, coat=0.35)
            w_, h_ = (26, 15) if BAKE == 'button' else (22, 10.5)
            o = slab(x - w_ / 2, y - h_ / 2, x + w_ / 2, y + h_ / 2, 0.3, 4.6, M['cap_off'], 1.3, 'cap'); o.modifiers['bev'].segments = 6
            bpy.context.view_layer.update()
            shot(x, y, 16, 10, OUT)
        print('DONE', BAKE, LIGHTS); sys.exit(0)
if CROP:
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = CROP[0] / W, CROP[2] / W
    r.border_min_y, r.border_max_y = 1 - CROP[3] / H, 1 - CROP[1] / H
if os.environ.get('STRIP'):
    kind, want = os.environ['STRIP'].split(':')
    key = next((m_, l_) for (m_, l_, c_) in CODED if (c_ or 'plain') == want and (kpos[(m_, l_)][2] >= 70) == (kind == 'big'))
    # A smooth metal cap mirrors the lights differently from place to place on the panel, so a
    # strip looks like the knob it was rendered from. STRIPAT=module:LABEL picks that knob.
    if os.environ.get('STRIPAT'): key = tuple(os.environ['STRIPAT'].split(':'))
    print('strip of', key)
    ko = KOBJ[key]; cx, cy, sz = kpos[key]; half = 46 if kind == 'big' else 34
    if os.environ.get('ALPHA'):
        # The knob alone on a clear background: everything else still lights it and shows in it,
        # but the camera does not see the plate, so the knob's shadow is left for the renderer
        # that draws it in real time.
        scene.render.film_transparent = True; r.image_settings.color_mode = 'RGBA'
        for ob in scene.objects:
            if ob is not ko and ob.type == 'MESH': ob.visible_camera = False
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = (cx - half) / W, (cx + half) / W
    r.border_min_y, r.border_max_y = 1 - (cy + half) / H, 1 - (cy - half) / H
    r.use_persistent_data = True      # keep the scene on the render device between the 64 frames
    for f in range(64):
        ko.rotation_euler = (0, 0, -math.radians(-135 + 270 * f / 63.0))
        r.filepath = '%s_%02d.png' % (OUT[:-4], f)
        bpy.ops.render.render(write_still=True)
    print('DONE strip', kind); sys.exit(0)
if os.environ.get('ROLES'):
    import json as _j2
    _j2.dump([[m_, l_, c_ or 'plain', kpos[(m_, l_)][2] >= 70] for (m_, l_, c_) in CODED], open(os.environ['ROLES'], 'w'))
bpy.ops.render.render(write_still=True)
print('DONE', OUT)
import collections
_g = collections.defaultdict(list)
for m_, l_, c_ in CODED: _g[c_].append(m_[:3] + ':' + l_)
for c_, v_ in _g.items(): print(c_, len(v_), ' '.join(v_))
