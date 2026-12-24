// SpaceLab's cable renderer. The panel is a path-traced image; this shader ray traces the patch
// cables over it every frame: primary rays straight down onto the panel and its knobs, each
// cable a chain of capsules lifted above them, and a shadow ray from every visible point toward
// the key light. Cables cast soft shadows on the panel, on the knobs' caps at their height and
// on each other, and the knobs shade the cables that pass them.
#include <metal_stdlib>
using namespace metal;

struct VOut { float4 pos [[position]]; float2 uv; };

vertex VOut vmain(uint vid [[vertex_id]]) {
    float2 p = float2(float((vid << 1) & 2), float(vid & 2));
    VOut o;
    o.pos = float4(p * 2.0 - 1.0, 0.0, 1.0);
    o.uv = float2(p.x, 1.0 - p.y);
    return o;
}

// head: x = number of cables, yzw = direction to the light.
// c[2 i]: start xy, end xy.  c[2 i + 1]: control point xy, kind, opacity.
struct Cables { float4 head; float4 c[514]; };

// The panel's raised parts, as geometry: head.x = how many, then one row for each knob,
// centre xy, radius and height. Their own shadows on the panel are in the rendered image; here
// they catch the cables' shadows at their own height and shade the cables that pass them.
struct Posts { float4 head; float4 p[128]; };

// The lamps that are lit: head.x = how many, then two rows each, xy and brightness, and colour.
// They are small lights just above the panel: what they reach is lit in their colour, and what
// stands between them and a surface shades it.
struct Lamps { float4 head; float4 l[192]; };

constant int SEGMENTS = 14;
constant float RADIUS = 4.6;
constant float PLUG = 12.0;
constant float PLUG_HEIGHT = 15.0;

// A point on cable `i` at t: a quadratic curve in the panel plane, lifted in the middle.
static float3 on_cable(float4 ends, float4 mid, float t) {
    float u = 1.0 - t;
    float2 p = u * u * ends.xy + 2.0 * t * u * mid.xy + t * t * ends.zw;
    float lift = PLUG_HEIGHT + 20.0 * 4.0 * t * u;
    return float3(p, lift);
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
    if (h >= 0.0 && qa > 1.0e-6) {
        float t = (-qb - sqrt(h)) / qa;
        float y = baoa + t * bard;
        if (y > 0.0 && y < baba) return t;
        float3 oc = (y <= 0.0) ? oa : ro - b;
        float b2 = dot(rd, oc);
        float c2 = dot(oc, oc) - r * r;
        float h2 = b2 * b2 - c2;
        if (h2 > 0.0) return -b2 - sqrt(h2);
    }
    if (qa <= 1.0e-6) {
        // The ray runs along the capsule, as a ray from above does down a plug: it can only
        // meet the round end that faces it.
        float3 oc = (bard < 0.0) ? ro - b : oa;
        float b2 = dot(rd, oc);
        float c2 = dot(oc, oc) - r * r;
        float h2 = b2 * b2 - c2;
        if (h2 > 0.0) return -b2 - sqrt(h2);
    }
    return -1.0;
}

static float3 capsule_normal(float3 p, float3 a, float3 b) {
    float3 ba = b - a;
    float3 pa = p - a;
    float h = clamp(dot(pa, ba) / max(dot(ba, ba), 1.0e-6), 0.0, 1.0);
    return normalize(pa - h * ba);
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
    float soft = 0.8 + 0.055 * t;
    return smoothstep(r - soft, r + soft, d);
}

static float light_past(float3 ro, float3 rd, float3 a, float3 b, float r) {
    return light_within(ro, rd, a, b, r, 1.0e9);
}

// What the lit lamps add at a point with the given normal: each lamp's colour, falling off with
// the square of the distance and with the angle, where a ray to the lamp passes the knobs and
// the cables.
static float3 lamp_light(float3 point, float3 normal, constant Cables &u, constant Posts &k, constant Lamps &m) {
    float3 sum = float3(0.0);
    int lamps = int(m.head.x);
    int cables = int(u.head.x);
    int posts = int(k.head.x);
    for (int i = 0; i < lamps; i++) {
        float4 at = m.l[2 * i];
        float2 d2 = at.xy - point.xy;
        if (abs(d2.x) > 70.0 || abs(d2.y) > 70.0) continue;
        float3 to = float3(at.xy, 7.0) - point;
        float dist = length(to);
        float3 dir = to / max(dist, 1.0e-3);
        float facing = max(dot(normal, dir), 0.0);
        float strength = at.z * 110.0 * facing / (dist * dist + 40.0) * smoothstep(70.0, 45.0, length(d2));
        if (strength < 0.002) continue;
        float seen = 1.0;
        float3 from = point + normal * 0.6;
        for (int p = 0; p < posts; p++) {
            float4 post = k.p[p];
            float2 off = point.xy - post.xy;
            if (abs(off.x) > 110.0 || abs(off.y) > 110.0) continue;
            if (dot(off, off) < post.z * post.z) continue;       // standing on it
            float3 foot = float3(post.xy, 0.0);
            seen = min(seen, light_within(from, dir, foot, foot + float3(0.0, 0.0, post.w - post.z * 0.55), post.z * 0.93, dist));
        }
        for (int c = 0; c < cables && seen > 0.01; c++) {
            float4 ends = u.c[2 * c];
            float4 mid = u.c[2 * c + 1];
            float2 lo = min(min(ends.xy, ends.zw), mid.xy) - 80.0;
            float2 hi = max(max(ends.xy, ends.zw), mid.xy) + 80.0;
            if (point.x < lo.x || point.y < lo.y || point.x > hi.x || point.y > hi.y) continue;
            float3 prev = on_cable(ends, mid, 0.0);
            for (int q = 1; q <= SEGMENTS; q++) {
                float3 next = on_cable(ends, mid, float(q) / float(SEGMENTS));
                if (distance(prev, point) > RADIUS * 1.5 && distance(next, point) > RADIUS * 1.5)
                    seen = min(seen, mix(1.0, light_within(from, dir, prev, next, RADIUS, dist), mid.w));
                prev = next;
            }
        }
        sum += m.l[2 * i + 1].rgb * (strength * seen);
    }
    return sum;
}

// The colour of the panel point under `xy`, or of the cable over it, lit by the key light.
static float3 shade(float2 xy, float3 base, constant Cables &u, constant Posts &k, constant Lamps &m) {
    float3 light = normalize(u.head.yzw);
    int count = int(u.head.x);
    float3 up = float3(0.0, 0.0, PLUG_HEIGHT);

    // Primary ray: straight down.
    float3 ro = float3(xy, 400.0);
    float3 rd = float3(0.0, 0.0, -1.0);
    float best = 1.0e9;
    float3 hit_a = float3(0.0);
    float3 hit_b = float3(0.0);
    float hit_kind = 0.0;
    float hit_alpha = 1.0;
    float hit_plug = 0.0;
    for (int i = 0; i < count; i++) {
        float4 ends = u.c[2 * i];
        float4 mid = u.c[2 * i + 1];
        float2 lo = min(min(ends.xy, ends.zw), mid.xy) - 14.0;
        float2 hi = max(max(ends.xy, ends.zw), mid.xy) + 14.0;
        if (xy.x < lo.x || xy.y < lo.y || xy.x > hi.x || xy.y > hi.y) continue;
        float3 prev = on_cable(ends, mid, 0.0);
        for (int k = 1; k <= SEGMENTS; k++) {
            float3 next = on_cable(ends, mid, float(k) / float(SEGMENTS));
            float t = hit_capsule(ro, rd, prev, next, RADIUS);
            if (t > 0.0 && t < best) { best = t; hit_a = prev; hit_b = next; hit_kind = mid.z; hit_alpha = mid.w; hit_plug = 0.0; }
            prev = next;
        }
        // The plugs: a short barrel standing in each socket.
        float3 pa = float3(ends.xy, 0.0);
        float3 pb = float3(ends.zw, 0.0);
        float t1 = hit_capsule(ro, rd, pa, pa + up, PLUG);
        if (t1 > 0.0 && t1 < best) { best = t1; hit_a = pa; hit_b = pa + up; hit_kind = mid.z; hit_alpha = mid.w; hit_plug = 1.0; }
        float t2 = hit_capsule(ro, rd, pb, pb + up, PLUG);
        if (t2 > 0.0 && t2 < best) { best = t2; hit_a = pb; hit_b = pb + up; hit_kind = mid.z; hit_alpha = mid.w; hit_plug = 1.0; }
    }

    bool on_surface = best < 1.0e8;
    // Where no cable is in the way the ray lands on the panel, or on a knob's cap above it.
    int posts = int(k.head.x);
    float ground = 0.0;
    int standing = -1;
    if (!on_surface) {
        for (int i = 0; i < posts; i++) {
            float2 d = xy - k.p[i].xy;
            if (dot(d, d) < k.p[i].z * k.p[i].z) { ground = k.p[i].w; standing = i; break; }
        }
    }
    float3 point = on_surface ? ro + best * rd : float3(xy, ground);
    float3 normal = on_surface ? capsule_normal(point, hit_a, hit_b) : float3(0.0, 0.0, 1.0);

    // Shadow ray from the visible point toward the light, against every cable and plug.
    float lit = 1.0;
    float3 so = point + normal * 0.6;
    float2 reach = abs(light.xy / max(light.z, 0.05)) * 40.0 + 18.0;
    for (int i = 0; i < count; i++) {
        float4 ends = u.c[2 * i];
        float4 mid = u.c[2 * i + 1];
        float2 lo = min(min(ends.xy, ends.zw), mid.xy) - reach;
        float2 hi = max(max(ends.xy, ends.zw), mid.xy) + reach;
        if (xy.x < lo.x || xy.y < lo.y || xy.x > hi.x || xy.y > hi.y) continue;
        float through = 1.0;
        float3 prev = on_cable(ends, mid, 0.0);
        for (int k = 1; k <= SEGMENTS; k++) {
            float3 next = on_cable(ends, mid, float(k) / float(SEGMENTS));
            bool same = on_surface && distance(prev, hit_a) < 0.01 && distance(next, hit_b) < 0.01;
            if (!same) through = min(through, light_past(so, light, prev, next, RADIUS));
            prev = next;
        }
        float3 pa = float3(ends.xy, 0.0);
        float3 pb = float3(ends.zw, 0.0);
        if (!(on_surface && distance(pa, hit_a) < 0.01 && hit_plug > 0.5)) through = min(through, light_past(so, light, pa, pa + up, PLUG));
        if (!(on_surface && distance(pb, hit_a) < 0.01 && hit_plug > 0.5)) through = min(through, light_past(so, light, pb, pb + up, PLUG));
        lit = min(lit, mix(1.0, through, mid.w));
    }

    if (!on_surface) {
        // Where the frame shows the knobs alone, their shadows on the panel are cast here: a ray
        // from the panel toward the light against every knob near enough, and the dimming of
        // the sky close under a knob's edge.
        float knob_light = 1.0;
        if (k.head.y > 0.5 && standing < 0) {
            for (int i = 0; i < posts; i++) {
                float4 post = k.p[i];
                float2 d = xy - post.xy;
                float far = post.z + post.w * 1.3 + 10.0;
                if (abs(d.x) > far || abs(d.y) > far) continue;
                float3 foot = float3(post.xy, 0.0);
                // the cap stands on a skirt that slopes away: a rounded top casts the shadow
                float through = light_past(so, light, foot, foot + float3(0.0, 0.0, post.w - post.z * 0.55), post.z * 0.93);
                knob_light = min(knob_light, mix(0.62, 1.0, through));
                float gap = length(d) - post.z;
                knob_light = min(knob_light, mix(0.80, 1.0, smoothstep(0.0, 7.0, gap)));
            }
        }
        return base * (mix(0.40, 1.0, lit) * knob_light + lamp_light(point, normal, u, k, m));
    }
    // A knob beside the cable stands in its light.
    for (int i = 0; i < posts; i++) {
        float4 post = k.p[i];
        float2 d = point.xy - post.xy;
        float far = post.z + post.w * 1.2 + 8.0;
        if (abs(d.x) > far || abs(d.y) > far) continue;
        // a cable lying across the knob itself is on top of it, not behind it
        if (dot(d, d) < (post.z + RADIUS) * (post.z + RADIUS)) continue;
        float3 foot = float3(post.xy, 0.0);
        lit = min(lit, mix(1.0, light_past(so, light, foot, foot + float3(0.0, 0.0, post.w - post.z * 0.3), post.z), 0.85));
    }
    float3 tint = hit_kind < 0.5 ? float3(0.275, 0.286, 0.314) : (hit_kind < 1.5 ? float3(0.149, 0.557, 0.588) : float3(0.784, 0.196, 0.165));
    // A plug is the cable's colour at its skirt and dark at its crown.
    if (hit_plug > 0.5) tint = mix(tint, float3(0.10, 0.10, 0.11), smoothstep(0.35, 0.75, normal.z));
    float diffuse = max(dot(normal, light), 0.0);
    float3 half_way = normalize(light + float3(0.0, 0.0, 1.0));
    float shine = pow(max(dot(normal, half_way), 0.0), 40.0);
    float3 surface = tint * (0.32 + 0.85 * diffuse * lit) + float3(0.35) * shine * lit + (tint + 0.15) * lamp_light(point, normal, u, k, m);
    // What lies under a see-through cable is the panel in that cable's own shadow.
    return mix(base * 0.72, surface, hit_plug > 0.5 ? max(hit_alpha, 0.9) : hit_alpha);
}

fragment float4 fmain(VOut in [[stage_in]], texture2d<float> panel [[texture(0)]], constant Cables &u [[buffer(0)]], constant Posts &k [[buffer(1)]], constant Lamps &m [[buffer(2)]]) {
    constexpr sampler smp(filter::linear, address::clamp_to_edge);
    float3 base = panel.sample(smp, in.uv).rgb;
    float2 xy = in.uv * float2(2232.0, 1512.0);
    // Four rays a pixel on a rotated grid, so cable edges are smooth at any window size.
    float3 sum = shade(xy + float2(-0.375, -0.125), base, u, k, m) + shade(xy + float2(0.125, -0.375), base, u, k, m)
               + shade(xy + float2(0.375, 0.125), base, u, k, m) + shade(xy + float2(-0.125, 0.375), base, u, k, m);
    return float4(sum * 0.25, 1.0);
}
