// SpaceLab's panel renderer. The panel and its parts are path traced once, offline, under each
// group of lights by itself (tools/bake.sh). This shader puts them together every frame, in linear
// light: the key light, and three soft boxes whose reflections are balanced anew as the viewer
// moves. Knob markings, lamps, displays, meters, button light and legends are drawn here from
// numbers, so they are sharp at any size and move smoothly. The patch cables are ray traced:
// chains of capsules above the panel, with a shadow ray toward the key light.
//
// The panel is divided into cells of 32 units. Each cell lists the parts, the lamps and the pieces
// of cable that can show or cast a shadow in it, so that a pixel looks at those alone.
//
// It also runs on a CPU, for the checks and the pictures: tools/trace_preview.cpp.
#include <metal_stdlib>
using namespace metal;

struct VOut { float4 pos [[position]]; float2 uv; };

vertex VOut vmain(uint vid [[vertex_id]]) {
    float2 p = float2(float((vid << 1) & 2), float(vid & 2));
    VOut o;
    o.pos = float4(p.x * 2.0 - 1.0, p.y * 2.0 - 1.0, 0.0, 1.0);
    o.uv = float2(p.x, 1.0 - p.y);
    return o;
}

// h[0]: the direction to the key light; w: pixels a panel unit.
// h[1]: how much of each light there is: key, left, top, right.
// h[2]: xy: how far the view leans, panel units a unit of height.
// h[3]: x: how far the lights in the cables have run, in the distance between two; y: how far the panel
// has lit up since the window opened, 0 to 1, or 0 once it has.
// h[4] and on: the colour scheme, in the order of src/palette.blood.
struct Frame { float4 h[14]; };
constant int MAIN = 4;
constant int TEXT = 5;
constant int LIT = 6;
constant int CORE = 7;
constant int ACCENT = 8;
constant int SOCKET = 9;
constant int CV = 10;
constant int PULSE = 11;
constant int METER = 12;
constant int WARM = 13;

// How much of its light something at `at` gives while the panel lights up: a front runs across it
// from the left, and what it reaches flares and settles. src/scene.blood does the same to the lamps.
static float awake(constant Frame &f, float2 at) {
    if (f.h[3].y <= 0.0) return 1.0;
    float front = f.h[3].y * 3100.0 - 60.0 - at.x - 0.25 * at.y;
    return smoothstep(0.0, 60.0, front) * (1.0 + 1.1 * exp(-max(front, 0.0) * 0.010));
}

// What a frame is made of. Parts are three rows each, lamps two; nodes are 32 a cable, x, y, height
// and how far along the cable they are, in the distance between two of the lights that run in it; cables one row: kind, how solid, a number of its own, and how strong its signal is, or -1
// for one that is not plugged in. cells holds three tables of
// where each cell's list starts, for parts, lamps and cable pieces, and then the lists.
struct Scene {
    device const float4 *parts;
    device const float4 *lamps;
    device const float4 *nodes;
    device const float4 *cables;
    device const uint *chars;
    device const uint *cells;
};

constant int COLUMNS = 70;
constant int ROWS = 48;
constant int TABLE = 3361;
constant float RADIUS = 5.0;
constant float PLUG = 13.0;
constant float PLUG_HEIGHT = 17.0;
constant int LAST_NODE = 28;

// A dot-matrix letter: five columns of seven dots, lowest bit at the top, from space to underscore.
constant uint DOTS[64 * 5] = {
    0,0,0,0,0, 0,0,95,0,0, 0,7,0,7,0, 20,127,20,127,20, 36,42,127,42,18, 35,19,8,100,98, 54,73,85,34,80, 0,5,3,0,0,
    0,28,34,65,0, 0,65,34,28,0, 20,8,62,8,20, 8,8,62,8,8, 0,80,48,0,0, 8,8,8,8,8, 0,96,96,0,0, 32,16,8,4,2,
    62,81,73,69,62, 0,66,127,64,0, 66,97,81,73,70, 33,65,69,75,49, 24,20,18,127,16, 39,69,69,69,57, 60,74,73,73,48, 1,113,9,5,3,
    54,73,73,73,54, 6,73,73,41,30, 0,54,54,0,0, 0,86,54,0,0, 8,20,34,65,0, 20,20,20,20,20, 0,65,34,20,8, 2,1,81,9,6,
    50,73,121,65,62, 126,17,17,17,126, 127,73,73,73,54, 62,65,65,65,34, 127,65,65,34,28, 127,73,73,73,65, 127,9,9,9,1, 62,65,73,73,122,
    127,8,8,8,127, 0,65,127,65,0, 32,64,65,63,1, 127,8,20,34,65, 127,64,64,64,64, 127,2,12,2,127, 127,4,8,16,127, 62,65,65,65,62,
    127,9,9,9,6, 62,65,81,33,94, 127,9,25,41,70, 70,73,73,73,49, 1,1,127,1,1, 63,64,64,64,63, 31,32,64,32,31, 63,64,56,64,63,
    99,20,8,20,99, 7,8,112,8,7, 97,81,73,69,67, 0,127,65,65,0, 2,4,8,16,32, 0,65,65,127,0, 4,2,1,2,4, 64,64,64,64,64
};

constant float3 RED = float3(1.00, 0.055, 0.022);

static float luma(float3 c) { return dot(c, float3(0.30, 0.59, 0.11)); }

// How much of a pixel a rounded box covers: p from its middle, half its size, its corners' radius.
static float box_cover(float2 p, float2 size, float corner, float scale) {
    float2 q = abs(p) - size + float2(corner, corner);
    float d = length(max(q, float2(0.0, 0.0))) + min(max(q.x, q.y), 0.0) - corner;
    return clamp(0.5 - d * scale, 0.0, 1.0);
}

// How far p is outside a box, 0 inside it.
static float box_gap(float2 p, float2 size) {
    return length(max(abs(p) - size, float2(0.0, 0.0)));
}

// How much of the light a capsule lets through to a ray from ro toward the light: 0 in full
// shadow, 1 clear, with a penumbra that widens with the distance to the capsule.
static float light_within(float3 ro, float3 rd, float3 a, float3 b, float r, float reach) {
    float3 ba = b - a;
    float3 oa = ro - a;
    float baba = dot(ba, ba);
    float bard = dot(ba, rd);
    float baoa = dot(ba, oa);
    float rdoa = dot(rd, oa);
    float den = max(baba - bard * bard, 1.0e-6);
    float th = clamp((baoa - rdoa * bard) / den, 0.0, 1.0);
    float3 pc = a + th * ba;
    float t = clamp(dot(pc - ro, rd), 0.0, reach);
    float d = length(ro + t * rd - pc);
    float soft = 0.8 + 0.085 * t;
    return smoothstep(r - soft, r + soft, d);
}

// Ray against a capsule from a to b with radius r: distance along the ray, or -1.
static float hit_capsule(float3 ro, float3 rd, float3 a, float3 b, float r) {
    float3 ba = b - a;
    float3 oa = ro - a;
    float baba = dot(ba, ba);
    float bard = dot(ba, rd);
    float baoa = dot(ba, oa);
    float rdoa = dot(rd, oa);
    float oaoa = dot(oa, oa);
    float qa = baba - bard * bard;
    float qb = baba * rdoa - baoa * bard;
    float qc = baba * oaoa - baoa * baoa - r * r * baba;
    float h = qb * qb - qa * qc;
    if (h < 0.0 || qa < 1.0e-6) return -1.0;
    float t = (-qb - sqrt(h)) / qa;
    float y = baoa + t * bard;
    if (y > 0.0 && y < baba) return t;
    float3 oc = (y <= 0.0) ? oa : ro - b;
    float b2 = dot(rd, oc);
    float c2 = dot(oc, oc) - r * r;
    float h2 = b2 * b2 - c2;
    return h2 > 0.0 ? -b2 - sqrt(h2) : -1.0;
}

// A surface point: what each light group gives back from it, what it gives out, its height.
struct Surface { float3 key; float3 side; float3 glow; float z; };

static void lay(thread Surface &s, float4 key, float4 side) {
    s.key = s.key * (1.0 - key.w) + key.rgb * 2.0;
    s.side = s.side * (1.0 - key.w) + side.rgb * 2.0;
    s.glow = s.glow * (1.0 - key.w);
}

static void ink(thread Surface &s, float3 colour, float cover) {
    s.key = mix(s.key, colour, cover);
    s.side = s.side * (1.0 - 0.9 * cover);
}

// Where the parts' pictures are in their sheet, in units of a quarter of a texel's size; the sheet
// is four texels a panel unit.
static float2 sheet(float2 corner, float2 half_size, float2 p) {
    return (corner + p + half_size) * float2(1.0 / 256.0, 1.0 / 164.0);
}

// The pulse sockets' collars are rendered in red. How much of that red there is at a point, on the
// collar or thrown from it on the metal, is taken out and the scheme's colour put in; the white
// of a reflection stays. Brass and the cream collars are redder than green too, but not bluer.
constant float3 COLLAR = float3(0.44, 0.042, 0.036);
static float3 recolour(float3 c, float3 socket) {
    float red = max(c.x - c.y - 0.25 * max(c.y - c.z, 0.0), 0.0) * (1.0 / (COLLAR.x - COLLAR.y));
    return max(c + (socket - COLLAR) * red, float3(0.0, 0.0, 0.0));
}

static void knob(thread Surface &s, constant Frame &f, float2 xy, float4 a, float4 b, float4 c, float2 lean, float scale, float lod, texture2d<float> keys, texture2d<float> sides) {
    constexpr sampler smp(filter::linear, mip_filter::linear, address::clamp_to_edge);
    bool big = a.z < 0.5;
    float2 p = xy - a.xy;
    float outer = big ? 38.6 : 26.6;
    float cap = big ? 24.2 : 20.9;          // the part that stands up
    float top = big ? 30.0 : 23.0;
    // the cap leans over the skirt with the view
    float2 q = p - lean * top;
    float r = length(q);
    bool on_cap = r < cap;
    if (!on_cap) {
        q = p - lean * 4.0;
        r = length(q);
        if (r < cap + 0.5) { q = q * ((cap + 0.5) / max(r, 0.01)); r = cap + 0.5; }
    }
    if (r < outer + 2.0) {
        float2 corner = big ? float2(0.0, 0.0) : (a.z < 1.5 ? float2(92.0, 0.0) : float2(160.0, 0.0));
        float half_cell = big ? 46.0 : 34.0;
        float2 uv = sheet(corner, float2(half_cell, half_cell), q);
        float4 k = keys.sample(smp, uv, level(lod));
        float4 m = sides.sample(smp, uv, level(lod));
        float own = 1.0 + 0.10 * (c.x - 0.5);       // no two parts are quite the same
        k = float4(k.rgb * own, k.w);
        lay(s, k, m);
        if (k.w > 0.5) s.z = on_cap ? top : 4.0;
        // A turned face mirrors the room in streaks that stand across its grooves, and they swing round as
        // the view leans. The small silver caps are satin, and show less.
        if (on_cap && a.z < 1.5) {
            float round_ = atan2(q.y, q.x);
            float way = -0.75 + lean.x * 9.0 + lean.y * 5.0 + 0.25 * (c.x - 0.5);
            float wide = pow(abs(cos(round_ - way)), 22.0);
            float thin = pow(abs(cos(round_ - way - 1.25)), 60.0);
            float face = smoothstep(1.0, 5.0, r) * (1.0 - smoothstep(cap - 3.5, cap - 1.5, r)) * (big ? 1.0 : 0.35);
            s.key = s.key * (1.0 - 0.22 * face * (1.0 - wide));
            s.side += float3(0.97, 0.98, 1.0) * (face * (1.30 * wide + 0.45 * thin));
        }
        // The markings are what turns. The light on them is the light on what they are cut in.
        float turn = (a.w * 270.0 - 135.0) * 0.01745329;
        float2 along = float2(sin(turn), -cos(turn));
        float2 mark = float2(q.x * along.y * -1.0 + q.y * along.x, dot(q, along));
        if (on_cap) {
            float white = a.z > 1.5 ? 1.0 : 0.0;
            float from = big ? 0.6 : 3.0;
            float to = big ? 19.4 : 16.2;
            float2 at = float2(mark.x, mark.y - 0.5 * (from + to));
            float2 size = float2(big ? 1.3 : 1.15, 0.5 * (to - from));
            // the far edge of the cut catches the light
            float lip = box_cover(at - float2(along.y * -0.45 + along.x * 0.6, 0.0), size, 0.5, scale) * (1.0 - white);
            s.key = s.key * (1.0 + 0.35 * lip);
            ink(s, mix(float3(0.010, 0.010, 0.011), float3(0.50, 0.50, 0.49), white), box_cover(at, size, 0.5, scale));
            s.side = s.side * (1.0 - 0.8 * (1.0 - white) * box_cover(at, size, 0.5, scale));      // a filled cut mirrors nothing
        } else if (big) {
            float shade = clamp(luma(k.rgb) * 2.0 / 0.030, 0.40, 1.15);
            float around = atan2(mark.x, mark.y) * 57.29578;
            float n = clamp(floor(around / 30.0 + 0.5), -4.0, 4.0);
            float w = n * 30.0 * 0.01745329;
            float2 t = float2(mark.x * cos(w) - mark.y * sin(w), mark.x * sin(w) + mark.y * cos(w));
            bool longer = abs(n) > 3.5 || abs(n) < 0.5;
            ink(s, float3(0.92, 0.92, 0.89) * shade, box_cover(float2(t.x, t.y - 31.0), float2(0.95, longer ? 4.1 : 2.7), 0.3, scale));
        }
    }
    // Where a control voltage has moved the value: a lit arc from where the knob stands.
    if (b.z > 0.01) {
        float rad = big ? 43.5 : 31.5;
        float at = atan2(p.x, -p.y) * 57.29578;
        float w = clamp(at, b.x * 270.0 - 135.0, b.y * 270.0 - 135.0) * 0.01745329;
        float d = length(p - float2(sin(w), -cos(w)) * rad);
        float pipe = b.z * clamp(0.5 + (1.35 - d) * scale, 0.0, 1.0);
        ink(s, float3(0.03, 0.03, 0.03), 0.92 * pipe);
        s.glow += f.h[ACCENT].rgb * (0.72 * pipe + b.z * 0.085 * exp(-d * d * 0.045)) + float3(0.10, 0.08, 0.08) * (pipe * exp(-d * d * 2.2));
    }
}

static void lever(thread Surface &s, float2 xy, float4 a, float2 lean, float lod, texture2d<float> keys, texture2d<float> sides) {
    constexpr sampler smp(filter::linear, mip_filter::linear, address::clamp_to_edge);
    float2 p = xy - a.xy;
    float tip = (a.w - 0.5) * 36.0;
    p = p - lean * (8.0 + 26.0 * clamp(p.x * tip / 260.0, 0.0, 1.0));
    if (abs(p.x) > 31.0 || abs(p.y) > 11.5) return;
    float f = clamp(a.w, 0.0, 1.0) * 8.0;
    float n = min(floor(f), 7.0);
    float4 k = float4(0.0, 0.0, 0.0, 0.0);
    float4 m = float4(0.0, 0.0, 0.0, 0.0);
    for (int q = 0; q < 2; q++) {       // between two of the nine pictures of its throw
        float i = n + float(q);
        float w = q == 0 ? 1.0 - (f - n) : f - n;
        float across = i - 3.0 * floor(i / 3.0);
        float2 uv = sheet(float2(across * 64.0, 92.0 + 24.0 * floor(i / 3.0)), float2(32.0, 12.0), p);
        k = k + keys.sample(smp, uv, level(lod)) * w;
        m = m + sides.sample(smp, uv, level(lod)) * w;
    }
    lay(s, k, m);
    if (k.w > 0.5) s.z = 20.0;
}

static void button(thread Surface &s, constant Frame &f, float2 xy, float4 a, float4 b, float2 lean, float scale, float lod, texture2d<float> keys, texture2d<float> sides) {
    constexpr sampler smp(filter::linear, mip_filter::linear, address::clamp_to_edge);
    bool head = a.z > 4.5;
    float down = b.x;
    float2 size = head ? float2(11.0, 5.25) : float2(13.0, 7.5);
    float2 p = xy - a.xy - lean * (4.0 * (1.0 - down));
    // pressed, the cap goes down into its well: a little smaller and in its shade
    float2 q = p * (1.0 + 0.05 * down);
    if (abs(q.x) < 16.0 && abs(q.y) < 10.0) {
        float2 uv = sheet(float2(192.0, head ? 112.0 : 92.0), float2(16.0, 10.0), q);
        float4 k = keys.sample(smp, uv, level(lod));
        float4 m = sides.sample(smp, uv, level(lod));
        float shade = 1.0 - 0.40 * down;
        float lit = a.w;
        lay(s, float4(k.rgb * shade * (1.0 - 0.85 * lit), k.w), m * (shade * (1.0 - 0.5 * lit)));
        if (k.w > 0.5) s.z = 4.0;
        // smoked plastic with a lamp behind it: brightest in the middle, and its edges glow
        float2 e = q / size;
        float core = exp(-1.9 * dot(e, e));
        float cover = box_cover(q, size - float2(0.7, 0.7), 1.6, scale);
        s.glow += (f.h[LIT].rgb * (0.42 + 0.75 * core) + f.h[CORE].rgb * (core * core * core)) * (lit * cover);
    }
    float gap = box_gap(p, size - float2(1.0, 1.0));
    s.glow += f.h[LIT].rgb * (a.w * 0.085 * exp(-gap * 0.22));
}

// A display: a field of dots behind glass. Every dot shows a little, lit or not; lit ones shine
// through the glass round them.
static void matrix_field(thread Surface &s, constant Frame &f, float2 xy, float4 a, float4 b, float4 c, float2 lean, float scale, device const uint *chars) {
    if (xy.x < b.x || xy.y < b.y || xy.x > b.z || xy.y > b.w) return;
    float pitch = a.w;
    int columns = int(c.y);
    int first = int(c.x);
    float2 p = xy - a.xy + lean * 3.0;    // the dots lie under the glass
    float2 g = p / pitch;
    float2 dot_at = float2(floor(g.x), floor(g.y));
    float3 inks[4] = { f.h[MAIN].rgb, f.h[TEXT].rgb, f.h[MAIN].rgb * 0.28, f.h[MAIN].rgb * 0.28 };
    float3 sum = float3(0.0, 0.0, 0.0);
    for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++) {
        float2 at = dot_at + float2(float(dx), float(dy));
        if (at.x < 0.0 || at.y < 0.0 || at.y > 6.5) continue;
        int column = int(at.x);
        int letter = column / 6;
        int within = column - letter * 6;
        if (letter >= columns || within > 4) continue;
        uint ch = chars[first + letter];
        uint code = ch & 255u;
        uint tint = (ch >> 8) & 3u;
        bool on = code >= 32u && code < 96u && ((DOTS[(code - 32u) * 5u + uint(within)] >> uint(at.y)) & 1u) != 0u;
        float2 d = g - at - float2(0.5, 0.5);
        float r2 = dot(d, d);
        if (dx == 0 && dy == 0) {
            float2 e = abs(d);
            float cover = clamp(0.5 + (0.41 - max(e.x, e.y)) * pitch * scale, 0.0, 1.0);
            sum += on ? float3(0.0, 0.0, 0.0) : float3(0.012, 0.012, 0.013) * cover;
            if (on) sum += inks[tint] * (0.98 * cover);
        }
        if (on) sum += inks[tint] * (0.060 * exp(-r2 * 0.75));
    }
    s.glow += sum * c.z;
    // the room in the glass: a soft window's edge, which slides as the viewer moves
    float slide = (xy.x - b.x) + (xy.y - b.y) * 0.9 - (b.z - b.x) * 0.62 - lean.x * 900.0;
    float band = smoothstep(0.0, 3.0, slide) * (1.0 - smoothstep(70.0, 74.0, slide)) + 0.6 * smoothstep(82.0, 85.0, slide) * (1.0 - smoothstep(96.0, 99.0, slide));
    float upper = 1.0 - smoothstep(b.y, b.w, xy.y);
    s.side += float3(0.078, 0.083, 0.094) * (band * (0.35 + 0.65 * upper)) + float3(0.018, 0.019, 0.022) * upper;
}

// Thirty light-emitting diodes, the last three red. b: how many are lit, and the one held.
static void meter(thread Surface &s, constant Frame &f, float2 xy, float4 a, float4 b, float scale) {
    float2 p = xy - a.xy;
    if (p.x < -24.0 || p.x > 354.0 || p.y < -22.0 || p.y > 30.0) return;
    float n = clamp(floor(p.x / 11.0), 0.0, 29.0);
    float hot = n > 26.5 ? 1.0 : 0.0;
    float warm = n > 20.5 ? 1.0 - hot : 0.0;
    float3 colour = f.h[METER].rgb * (1.0 - hot - warm) + f.h[WARM].rgb * warm + RED * hot;
    float on = max(clamp(b.x - n, 0.0, 1.0), abs(b.y - n) < 0.5 ? b.z : 0.0);
    float2 q = float2(p.x - n * 11.0 - 4.0, p.y - 3.7);
    float2 e = q / float2(4.0, 3.7);
    s.glow += (colour * 0.85 + float3(0.10, 0.10, 0.08) * exp(-2.5 * dot(e, e))) * (on * box_cover(q, float2(3.8, 3.5), 0.7, scale));
    // what the lit part of the row throws round it
    float end = b.x * 11.0;
    if (end > 1.0) {
        float gap = length(float2(max(max(-p.x, p.x - end), 0.0), max(abs(p.y - 3.7) - 3.5, 0.0)));
        s.glow += colour * (0.055 * exp(-gap * 0.16) * smoothstep(-22.0, -6.0, p.y));
    }
}

// Letters from the font's sheet: 95 cells of 14 by 18 units at four texels a unit. Returns cover.
static float letters(float2 xy, float4 a, float4 c, device const uint *chars, texture2d<float> font, float lod) {
    constexpr sampler smp(filter::linear, mip_filter::linear, address::clamp_to_edge);
    float2 p = (xy - a.xy) / a.w;
    if (p.y < -9.0 || p.y > 9.0 || p.x < -2.0 || p.x > c.z + 2.0) return 0.0;
    float cover = 0.0;
    int first = int(c.x);
    int count = int(c.y);
    for (int i = 0; i < count; i++) {
        uint ch = chars[first + i];
        float x = p.x - float(ch >> 16) * 0.0625 + 1.5;
        if (x < 0.25 || x > 13.75) continue;
        float2 uv = float2((float((ch & 255u) - 32u) * 14.0 + x) / 1330.0, (p.y + 9.0) / 18.0);
        cover = max(cover, font.sample(smp, uv, level(lod)).x);
    }
    return cover;
}

// A plug seen from above is a body of revolution: a knurled metal nut against the panel, the
// moulded barrel with a rounded shoulder and a grip groove in its top, and the strain relief
// the cable leaves by. Returns the height at radius r, its slope, and the part: 0 nut,
// 1 barrel, 2 strain relief.
constant float NUT_TOP = 4.6;
constant float BARREL = 11.0;
constant float BOOT = 6.6;
constant float BOOT_TOP = 23.0;
static float3 plug_shape(float r) {
    if (r > 11.6) {
        if (r > 12.3) return float3(NUT_TOP - 2.0 * (r - 12.3), -2.0, 0.0);
        return float3(NUT_TOP, 0.0, 0.0);
    }
    if (r > BARREL) return float3(mix(14.0, NUT_TOP, (r - BARREL) / 0.6), -11.5, 1.0);
    if (r > 8.4) {
        float x = r - 8.4;
        float y = sqrt(max(2.6 * 2.6 - x * x, 0.0));
        return float3(14.4 + y, -x / max(y, 0.3), 1.0);
    }
    if (r > BOOT) {
        float x = (r - 7.5) / 0.45;
        float g = exp(-x * x);
        return float3(PLUG_HEIGHT - 0.5 * g, 0.5 * g * 2.0 * x / 0.45, 1.0);
    }
    if (r > 5.4) return float3(mix(BOOT_TOP, PLUG_HEIGHT, (r - 5.4) / 1.2), -5.0, 2.0);
    return float3(BOOT_TOP + 0.9 * (1.0 - r * r / 29.16), -1.8 * r / 29.16, 2.0);
}

static float3 tangent_at(Scene w, int cable, int n) {
    int lo = n > 0 ? n - 1 : 0;
    int hi = n < LAST_NODE ? n + 1 : LAST_NODE;
    float3 d = w.nodes[cable * 32 + hi].xyz - w.nodes[cable * 32 + lo].xyz;
    return d * (1.0 / max(length(d), 1.0e-4));
}

// How much of the key light reaches a point past the cables in its cell. `mine` and `piece` leave
// out the piece of cable the point is on and its neighbours.
static float past_cables(Scene w, int from, int to, float3 point, float3 light, int mine, int piece) {
    float lit = 1.0;
    for (int i = from; i < to; i++) {
        int id = int(w.cells[i]);
        int cable = id >> 5;
        int n = id & 31;
        if (cable == mine && (piece >= 29 || n >= 29 || abs(n - piece) < 4)) continue;
        float solid = w.cables[cable].y;
        float through;
        if (n >= 29) {
            float3 foot = float3(w.nodes[cable * 32 + (n == 29 ? 0 : LAST_NODE)].xy, 0.0);
            through = min(light_within(point, light, foot, foot + float3(0.0, 0.0, 9.0), 10.6, 1.0e9),
                          light_within(point, light, foot, foot + float3(0.0, 0.0, BOOT_TOP - 4.0), 5.6, 1.0e9));
        } else {
            through = light_within(point, light, w.nodes[cable * 32 + n].xyz, w.nodes[cable * 32 + n + 1].xyz, RADIUS, 1.0e9);
        }
        lit = min(lit, mix(1.0, through, solid));
    }
    return lit;
}

// The light of the lit lamps on a point that faces `normal`, past the knobs that stand between.
static float3 lamp_light(Scene w, int cell, float3 point, float3 normal) {
    float3 sum = float3(0.0, 0.0, 0.0);
    int from = int(w.cells[TABLE + cell]);
    int to = int(w.cells[TABLE + cell + 1]);
    for (int i = from; i < to; i++) {
        int n = int(w.cells[i]);
        float4 at = w.lamps[2 * n];
        float3 d = float3(at.xy, 7.0) - point;
        float dist = length(d);
        float3 dir = d * (1.0 / max(dist, 1.0e-3));
        float strength = at.z * 62.0 * max(dot(normal, dir), 0.0) / (dist * dist + 46.0) * (1.0 - smoothstep(50.0, 88.0, dist));
        if (strength < 0.002) continue;
        float seen = 1.0;
        for (int k = int(w.cells[cell]); k < int(w.cells[cell + 1]); k++) {
            float4 a = w.parts[3 * int(w.cells[k])];
            if (a.z > 2.5) continue;
            float r = a.z < 0.5 ? 37.0 : 25.0;
            float2 off = point.xy - a.xy;
            if (dot(off, off) < (r + 1.0) * (r + 1.0)) continue;
            float3 foot = float3(a.xy, 0.0);
            seen = min(seen, light_within(point + normal * 0.6, dir, foot, foot + float3(0.0, 0.0, 8.0), r, dist));
        }
        sum += w.lamps[2 * n + 1].rgb * (strength * seen);
    }
    return sum;
}

// What a cable or plug shows at a point. xyz: colour; w: how much of the pixel it takes.
static float4 cable_at(Scene w, constant Frame &f, float2 xy, int cell, int from, int to) {
    float3 light = f.h[0].xyz;
    float2 lean = f.h[2].xy;
    float3 rd = normalize(float3(lean, -1.0));
    float3 ro = float3(xy - lean * 200.0, 200.0);
    float best = 1.0e9;
    int cable = -1;
    int piece = 0;
    for (int i = from; i < to; i++) {
        int id = int(w.cells[i]);
        int c = id >> 5;
        int n = id & 31;
        float t = -1.0;
        if (n >= 29) {
            float2 d = xy - lean * 14.0 - w.nodes[c * 32 + (n == 29 ? 0 : LAST_NODE)].xy;
            float r = length(d);
            if (r < PLUG) t = 200.0 - plug_shape(r).x;
        } else {
            t = hit_capsule(ro, rd, w.nodes[c * 32 + n].xyz, w.nodes[c * 32 + n + 1].xyz, RADIUS);
        }
        if (t > 0.0 && t < best) { best = t; cable = c; piece = n; }
    }
    if (cable < 0) return float4(0.0, 0.0, 0.0, 0.0);
    float4 info = w.cables[cable];
    float3 tint = info.x < 0.5 ? float3(0.014, 0.014, 0.016) : (info.x < 1.5 ? f.h[CV].rgb : f.h[PULSE].rgb);
    tint = tint * (0.82 + 0.40 * info.z);
    float3 point;
    float3 normal;
    float part = -1.0;
    float r = 0.0;
    if (piece >= 29) {
        float2 middle = w.nodes[cable * 32 + (piece == 29 ? 0 : LAST_NODE)].xy;
        float2 d = xy - lean * 14.0 - middle;
        r = max(length(d), 1.0e-4);
        float3 sh = plug_shape(r);
        float2 out = d * (1.0 / r);
        part = sh.z;
        point = float3(middle + d, sh.x);
        normal = normalize(float3(out * -sh.y, 1.0));
        if (part < 0.5) normal = normalize(normal + float3(-out.y, out.x, 0.0) * (0.55 * sin(26.0 * atan2(d.y, d.x))));
    } else {
        point = ro + best * rd;
        float3 a = w.nodes[cable * 32 + piece].xyz;
        float3 ba = w.nodes[cable * 32 + piece + 1].xyz - a;
        float h = clamp(dot(point - a, ba) / max(dot(ba, ba), 1.0e-6), 0.0, 1.0);
        normal = point - a - h * ba;
        // the chain's pieces are straight: take the slope out of the smooth curve they stand for
        float3 along = normalize(mix(tangent_at(w, cable, piece), tangent_at(w, cable, piece + 1), h));
        normal = normalize(normal - along * dot(normal, along));
    }
    float sun = past_cables(w, from, to, point + normal * 0.7, light, cable, piece);
    for (int k = int(w.cells[cell]); k < int(w.cells[cell + 1]); k++) {
        float4 a = w.parts[3 * int(w.cells[k])];
        if (a.z > 2.5) continue;
        float rad = a.z < 0.5 ? 38.0 : 26.0;
        float2 off = point.xy - a.xy;
        if (dot(off, off) < (rad + RADIUS) * (rad + RADIUS)) continue;
        float3 foot = float3(a.xy, 0.0);
        sun = min(sun, light_within(point, light, foot, foot + float3(0.0, 0.0, 8.0), rad * 0.95, 1.0e9));
    }
    if (piece >= 29 && part < 1.5) {
        float3 middle = float3(w.nodes[cable * 32 + (piece == 29 ? 0 : LAST_NODE)].xy, 0.0);
        sun = min(sun, light_within(point + normal * 0.6, light, middle + float3(0.0, 0.0, PLUG_HEIGHT + 1.0), middle + float3(0.0, 0.0, BOOT_TOP - 3.0), BOOT - 1.0, 60.0));
        if (part < 0.5) sun = min(sun, light_within(point + normal * 0.6, light, middle + float3(0.0, 0.0, NUT_TOP), middle + float3(0.0, 0.0, 10.0), BARREL - 0.4, 60.0));
    }
    float key = f.h[1].x;
    float3 boxes = f.h[1].yzw;
    float facing = max(dot(normal, light), 0.0);
    float dome = 0.5 + 0.5 * normal.z;
    // the three soft boxes as long highlights, sharper on plastic and metal than on rubber
    float hard = part < -0.5 ? 9.0 : (part < 0.5 ? 26.0 : (part < 1.5 ? 34.0 : 7.0));
    float3 shine = float3(pow(max(dot(normal, float3(-0.42, 0.0, 0.908)), 0.0), hard), pow(max(dot(normal, float3(0.0, -0.40, 0.917)), 0.0), hard), pow(max(dot(normal, float3(0.42, 0.0, 0.908)), 0.0), hard));
    float3 half_way = normalize(light + float3(0.0, 0.0, 1.0));
    float spark = pow(max(dot(normal, half_way), 0.0), hard * 5.0) * sun;
    float soft = dot(shine, boxes);
    float rim = pow(1.0 - clamp(normal.z, 0.0, 1.0), 3.0);
    float3 glow = lamp_light(w, cell, point, normal);
    float3 colour;
    if (part > -0.5 && part < 0.5) {
        float under = mix(0.35, 1.0, smoothstep(BARREL, BARREL + 1.5, r));
        colour = float3(0.62, 0.62, 0.64) * (under * (key * (0.22 + 0.55 * facing * sun) + 2.2 * soft) + 0.9 * spark * key) + glow * 0.5;
    } else {
        float gloss = part < -0.5 ? 0.10 : (part < 1.5 ? 0.85 : 0.16);
        float groove = part > 0.5 && part < 1.5 ? (1.0 - 0.45 * exp(-(r - 7.5) * (r - 7.5) / 0.2)) * mix(0.55, 1.0, smoothstep(BOOT, BOOT + 1.4, r)) : 1.0;
        float3 body = part > 1.5 ? tint * 0.75 : tint;
        colour = body * (groove * key * (0.42 * dome + 1.00 * facing * sun)) + float3(1.0, 1.0, 1.02) * (gloss * (soft + 0.30 * spark * key) + 0.022 * rim * key) + (body + float3(0.02, 0.02, 0.02)) * glow;
    }
    // The signal in the cable: lights that run from the output to the input, dim on the cable's sides,
    // with a tail behind them.
    if (piece < 29 && info.w > 0.0) {
        float4 from_ = w.nodes[cable * 32 + piece];
        float4 to_ = w.nodes[cable * 32 + piece + 1];
        float3 run = to_.xyz - from_.xyz;
        float way = mix(from_.w, to_.w, clamp(dot(point - from_.xyz, run) / max(dot(run, run), 1.0e-6), 0.0, 1.0));
        float turn = way - f.h[3].x - info.z;
        turn = turn - floor(turn);
        float light_ = turn < 0.86 ? exp(-(0.86 - turn) * 8.0) : exp(-(turn - 0.86) * 55.0);
        light_ = light_ * smoothstep(0.0, 0.12, way) * (1.0 - smoothstep(-0.12, 0.0, way - w.nodes[cable * 32 + LAST_NODE].w));
        colour += (info.x < 1.5 ? f.h[MAIN].rgb : f.h[ACCENT].rgb) * (light_ * info.w * awake(f, xy) * (0.10 + 0.75 * pow(max(normal.z, 0.0), 3.0)));
    }
    return float4(colour, piece >= 29 ? max(info.y, 0.9) : info.y);
}

// A little glass box standing over the panel, for a knob's tag and for the scope.
static float3 glass(float3 lin, float2 p, float2 size, float out_, float scale) {
    lin = lin * (1.0 - 0.5 * out_ * exp(-box_gap(p - float2(5.0, 8.0), size) * 0.13));
    lin = mix(lin, float3(0.035, 0.036, 0.040) * (p.y < 0.0 ? 1.9 : 0.8), out_ * box_cover(p, size + float2(2.5, 2.5), 5.0, scale));
    float slide = p.x + p.y * 0.9 - size.x * 0.35;
    float band = smoothstep(0.0, 2.0, slide) * (1.0 - smoothstep(26.0, 28.0, slide));
    float3 inside = float3(0.0055, 0.006, 0.007) + float3(0.010, 0.0105, 0.012) * (band * (0.5 - 0.5 * p.y / size.y));
    return mix(lin, inside, out_ * box_cover(p, size, 3.0, scale));
}

// Dot-matrix letters by themselves, with the light round each dot: p from their upper left corner.
static float dots(float2 p, float4 a, float4 c, float scale, device const uint *chars) {
    float pitch = a.w;
    int first = int(c.x);
    int count = int(c.y);
    float2 g = p * (1.0 / pitch);
    float2 dot_at = float2(floor(g.x), floor(g.y));
    float sum = 0.0;
    for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++) {
        float2 at = dot_at + float2(float(dx), float(dy));
        if (at.x < 0.0 || at.y < 0.0 || at.y > 6.5) continue;
        int column = int(at.x);
        int letter = column / 6;
        int within = column - letter * 6;
        if (letter >= count || within > 4) continue;
        if (((DOTS[(chars[first + letter] - 32u) * 5u + uint(within)] >> uint(at.y)) & 1u) == 0u) continue;
        float2 d = g - at - float2(0.5, 0.5);
        float2 e = abs(d);
        if (dx == 0 && dy == 0) sum += 0.98 * clamp(0.5 + (0.41 - max(e.x, e.y)) * pitch * scale, 0.0, 1.0);
        sum += 0.06 * exp(-dot(d, d) * 0.75);
    }
    return sum;
}

// The scope's lines and its trace of 160 points: how much of its colour there is at p from its middle.
// The points are 16 bits each, from -1.25 to 1.25 of the scale, which is 32 units each way.
constant int POINTS = 160;
constant float SCALE = 32.0;
static float on_scope(float2 p, float4 a, float4 c, float scale, device const uint *chars) {
    float2 size = float2(c.x - 3.0, c.y - 3.0);
    if (abs(p.x) > size.x || abs(p.y) > size.y) return 0.0;
    int first = int(c.z);
    int from = int(a.w);
    float2 q = float2(p.x, p.y - 6.0);
    float across = abs(q.x / 23.0 - floor(q.x / 23.0 + 0.5)) * 23.0;
    float down = abs(q.y / 16.0 - floor(q.y / 16.0 + 0.5)) * 16.0;
    float sum = 0.030 * (clamp(0.5 + (0.35 - across) * scale, 0.0, 1.0) + clamp(0.5 + (0.35 - down) * scale, 0.0, 1.0));
    float step_ = 2.0 * size.x / float(POINTS - 1);
    int at = int((q.x + size.x) / step_);
    float best = 1.0e9;
    for (int i = at - 8; i <= at + 8; i++) {
        if (i < from || i >= POINTS - 1) continue;
        float2 u = float2(-size.x + float(i) * step_, -SCALE * 1.25 * (float(chars[first + i]) * (2.0 / 65535.0) - 1.0));
        float2 v = float2(-size.x + float(i + 1) * step_, -SCALE * 1.25 * (float(chars[first + i + 1]) * (2.0 / 65535.0) - 1.0));
        float2 uv = v - u;
        float h = clamp(dot(q - u, uv) / max(dot(uv, uv), 1.0e-6), 0.0, 1.0);
        best = min(best, length(q - u - h * uv));
    }
    return sum + 0.95 * clamp(0.5 + (0.9 - best) * scale, 0.0, 1.0) + 0.16 * exp(-best * 0.42);
}

// Film's way with light: even up to the middle greys, then ever less for more.
static float shoulder(float x) { return x < 0.55 ? x : 0.55 + 0.45 * (1.0 - exp((0.55 - x) / 0.45)); }

fragment float4 fmain(VOut in [[stage_in]],
                      texture2d<float> plate [[texture(0)]], texture2d<float> plate_side [[texture(1)]],
                      texture2d<float> keys [[texture(2)]], texture2d<float> sides [[texture(3)]], texture2d<float> font [[texture(4)]],
                      constant Frame &f [[buffer(0)]], device const float4 *parts [[buffer(1)]], device const float4 *lamps [[buffer(2)]],
                      device const float4 *nodes [[buffer(3)]], device const float4 *cables [[buffer(4)]],
                      device const uint *chars [[buffer(5)]], device const uint *cells [[buffer(6)]]) {
    constexpr sampler smp(filter::linear, mip_filter::linear, address::clamp_to_edge);
    Scene w = { parts, lamps, nodes, cables, chars, cells };
    float2 xy = in.uv * float2(2232.0, 1512.0);
    float scale = f.h[0].w;
    float2 lean = f.h[2].xy;
    float3 light = f.h[0].xyz;
    int cell = min(int(xy.y / 32.0), ROWS - 1) * COLUMNS + min(int(xy.x / 32.0), COLUMNS - 1);
    float fine = max(log2(4.0 / scale) - 0.35, 0.0);         // for pictures of four texels a unit

    Surface s;
    s.key = recolour(plate.sample(smp, in.uv, level(max(fine - 1.0, 0.0))).rgb * 2.0, f.h[SOCKET].rgb);
    s.side = plate_side.sample(smp, in.uv, level(max(fine - 2.0, 0.0))).rgb * 2.0;
    s.glow = float3(0.0, 0.0, 0.0);
    s.z = 0.0;

    int part_from = int(cells[cell]);
    int part_to = int(cells[cell + 1]);
    float stick = 1.0;              // the levers' shadows
    bool over = false;              // a page lies over the panel here
    for (int i = part_from; i < part_to; i++) {
        int n = int(cells[i]);
        float4 a = parts[3 * n];
        float4 b = parts[3 * n + 1];
        float4 c = parts[3 * n + 2];
        if (a.z < 2.5) knob(s, f, xy, a, b, c, lean, scale, fine, keys, sides);
        else if (a.z < 3.5) {
            float turn = (a.w - 0.5) * 1.0472;
            float3 foot = float3(a.xy, 7.0);
            float3 tip = float3(a.x + sin(turn) * 34.0, a.y, 3.9 + cos(turn) * 32.0);
            if (s.z < 1.0) stick = min(stick, light_within(float3(xy, 0.5), light, foot, tip, 4.3, 1.0e9));
            lever(s, xy, a, lean, fine, keys, sides);
        }
        else if (a.z < 5.5) button(s, f, xy, a, b, lean, scale, fine, keys, sides);
        else if (a.z < 6.5) matrix_field(s, f, xy, a, b, c, lean, scale, chars);
        else if (a.z < 7.5) meter(s, f, xy, a, b, scale);
        else if (a.z < 8.5) ink(s, b.rgb, letters(xy, a, c, chars, font, fine) * b.w);
        else if (a.z < 13.5) over = true;
        else {
            // light round a control or a socket
            float gap = (c.x > 0.0 ? box_gap(xy - a.xy, c.xy) : length(xy - a.xy)) - a.w;
            s.glow += b.rgb * (c.z > 0.5 ? exp(-abs(gap) * b.w) : clamp(gap * scale, 0.0, 1.0) * exp(-max(gap, 0.0) * b.w));
        }
    }

    // The lamps: their light on what is round them, the glow in the eye, and the lens itself.
    float3 thrown = lamp_light(w, cell, float3(xy, s.z), float3(0.0, 0.0, 1.0));
    float3 halo = float3(0.0, 0.0, 0.0);
    for (int i = int(cells[TABLE + cell]); i < int(cells[TABLE + cell + 1]); i++) {
        int n = int(cells[i]);
        float4 at = lamps[2 * n];
        float4 colour = lamps[2 * n + 1];
        if (colour.w < 0.5) continue;
        float2 d = xy - at.xy - lean * 2.0;
        float r = length(d);
        float lens = clamp(0.5 + (4.0 - r) * scale, 0.0, 1.0);
        float core = exp(-r * r * 0.16);
        halo += (colour.rgb * (lens * (0.30 + 1.05 * core)) + float3(0.55, 0.50, 0.45) * core * core * lens) * at.z;
        halo += colour.rgb * (at.z * (0.16 * exp(-r * 0.30) + 0.035 * exp(-r * 0.09)));
    }

    // The cables' shadows, and the room they keep out close under them.
    int seg_from = int(cells[2 * TABLE + cell]);
    int seg_to = int(cells[2 * TABLE + cell + 1]);
    float sun = min(stick, past_cables(w, seg_from, seg_to, float3(xy, s.z + 0.5), light, -1, 0));
    float open = 1.0;
    for (int i = seg_from; i < seg_to; i++) {
        int id = int(cells[i]);
        int c = id >> 5;
        int n = id & 31;
        float2 p;
        float above;
        if (n >= 29) { p = nodes[c * 32 + (n == 29 ? 0 : LAST_NODE)].xy; above = 5.0; }
        else {
            float3 a = nodes[c * 32 + n].xyz;
            float3 b = nodes[c * 32 + n + 1].xyz;
            float2 ba = b.xy - a.xy;
            float h = clamp(dot(xy - a.xy, ba) / max(dot(ba, ba), 1.0e-6), 0.0, 1.0);
            p = a.xy + h * ba;
            above = max(mix(a.z, b.z, h) - s.z, 2.0);
        }
        float wide = (n >= 29 ? PLUG : RADIUS);
        float shut = 0.34 * (1.0 - smoothstep(0.0, wide + min(1.1 * above, 18.0), length(xy - p))) * min(12.0 / above, 1.0);
        open = min(open, 1.0 - shut * cables[c].y);
    }

    // The case stands in a room: a little brighter toward the key light than away from it.
    float2 place = in.uv - float2(0.34, 0.30);
    float fall = 1.07 - 0.30 * dot(place, place);
    // and its brushed metal has the windows in it, as two broad bands that cross it as the view leans
    float sheen = (xy.x + 0.55 * xy.y - 1380.0 - lean.x * 14000.0) / 2232.0;
    fall = fall * (0.90 + 0.20 * exp(-sheen * sheen * 42.0) + 0.09 * exp(-(sheen - 0.27) * (sheen - 0.27) * 420.0));
    float on = awake(f, xy);
    float3 boxes = f.h[1].yzw;
    float3 lin = s.key * (f.h[1].x * fall * open * mix(0.56, 1.0, sun))
               + float3(1.0, 1.0, 1.01) * (dot(s.side, boxes) * mix(0.75, 1.0, open) * fall)
               + s.key * thrown * 1.5 + s.glow * on + halo;

    // The rings of light round the plugs, each as strong as its cable's signal. Where several cables
    // share a socket the strongest shows.
    float groove = 0.0;
    float3 ringed = float3(0.0, 0.0, 0.0);
    for (int i = seg_from; i < seg_to; i++) {
        int id = int(cells[i]);
        int c = id >> 5;
        int n = id & 31;
        if (n < 29 || cables[c].w < 0.0) continue;
        float r = length(xy - nodes[c * 32 + (n == 29 ? 0 : LAST_NODE)].xy);
        float off = abs(r - 15.6);
        groove = max(groove, clamp(0.5 + (2.7 - off) * scale, 0.0, 1.0));
        float much = cables[c].w * cables[c].y * cables[c].y;
        float ring = 0.95 * clamp(0.5 + (1.3 - off) * scale, 0.0, 1.0) + 0.24 * exp(-off * 0.25) * (r > 15.6 ? 1.0 : 0.5);
        ringed = max(ringed, (cables[c].x < 1.5 ? f.h[MAIN].rgb : f.h[ACCENT].rgb) * (much * ring));
    }
    lin = mix(lin, float3(0.012, 0.012, 0.015), 0.95 * groove) + ringed * on;

    // The cables over it, four rays a pixel.
    if (seg_to > seg_from) {
        float step_ = 1.0 / scale;
        float3 sum = float3(0.0, 0.0, 0.0);
        for (int q = 0; q < 4; q++) {
            float2 off = q == 0 ? float2(-0.375, -0.125) : (q == 1 ? float2(0.125, -0.375) : (q == 2 ? float2(0.375, 0.125) : float2(-0.125, 0.375)));
            float4 over_it = cable_at(w, f, xy + off * step_, cell, seg_from, seg_to);
            sum += lin * (1.0 - over_it.w) + over_it.rgb * over_it.w;
        }
        lin = sum * 0.25;
    }

    // Over the panel: a knob's tag, the scope, and the pages with the preset list and the settings.
    if (over) for (int i = part_from; i < part_to; i++) {
        int n = int(cells[i]);
        float4 a = parts[3 * n];
        if (a.z < 8.5 || a.z > 13.5) continue;
        float4 b = parts[3 * n + 1];
        float4 c = parts[3 * n + 2];
        if (a.z < 9.5) {
            float2 middle = 0.5 * (a.xy + c.xy);
            lin = mix(lin, b.rgb, b.w * box_cover(xy - middle, 0.5 * (c.xy - a.xy), c.z, scale));
        } else if (a.z > 12.5) lin += b.rgb * on_scope(xy - a.xy, a, c, scale, chars);
        else if (a.z > 11.5) lin += b.rgb * dots(xy - a.xy, a, c, scale, chars);
        else if (a.z > 10.5) lin = glass(lin, xy - a.xy, c.xy, a.w, scale);
        else lin = mix(lin, b.rgb, b.w * letters(xy, a, c, chars, font, fine));
    }

    lin = lin * 1.08;
    float3 shown = pow(float3(shoulder(lin.x), shoulder(lin.y), shoulder(lin.z)), float3(1.0 / 2.2));
    // a hair of noise, so that dark gradients do not show steps
    float grain = fract(sin(dot(floor(in.pos.xy), float2(12.9898, 78.233))) * 43758.5453) - 0.5;
    return float4(shown + float3(grain, grain, grain) * (1.0 / 255.0), 1.0);
}
