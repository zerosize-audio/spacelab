// Runs shaders/cables.metal on a CPU, so the traced cables can be looked at and checked where
// there is no Metal: the shader's own source is compiled as C++ against the few types and
// functions it uses. Development tooling; nothing here ships.
//
//   sed -E 's/\.(xy|zw|yzw|rgb)\b/.\1()/g' shaders/cables.metal > build/cables_cpu.h
//   g++ -O2 -fopenmp -Ibuild tools/trace_preview.cpp -o build/trace_preview
//   build/trace_preview build/editor_bare.ppm build/editor_cables.f32 build/editor_posts.f32 build/editor_lamps.f32 build/editor_traced.ppm
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
typedef unsigned int uint;
struct float2 { float x, y; float2() : x(0), y(0) {} float2(float a) : x(a), y(a) {} float2(float a, float b) : x(a), y(b) {} };
struct float3 { float x, y, z; float3() : x(0), y(0), z(0) {} float3(float a) : x(a), y(a), z(a) {} float3(float a, float b, float c) : x(a), y(b), z(c) {}
    float3(float2 a, float c) : x(a.x), y(a.y), z(c) {} float2 xy() const { return float2(x, y); } float3 rgb() const { return *this; } };
struct float4 { float x, y, z, w; float4(float3 a_, double d_) : x(a_.x), y(a_.y), z(a_.z), w((float)d_) {} float4() : x(0), y(0), z(0), w(0) {} float4(float a, float b, float c, float d) : x(a), y(b), z(c), w(d) {}
    float4(float2 a, float c, float d) : x(a.x), y(a.y), z(c), w(d) {} float4(float3 a, float d) : x(a.x), y(a.y), z(a.z), w(d) {}
    float2 xy() const { return float2(x, y); } float2 zw() const { return float2(z, w); } float3 yzw() const { return float3(y, z, w); } float3 rgb() const { return float3(x, y, z); } };
#define OPS(T, EXPR_A, EXPR_S) \
    static inline T operator+(T a, T b) { return EXPR_A(+); } static inline T operator-(T a, T b) { return EXPR_A(-); } \
    static inline T operator*(T a, T b) { return EXPR_A(*); } static inline T operator/(T a, T b) { return EXPR_A(/); } \
    static inline T operator*(T a, float b) { return EXPR_S(*); } static inline T operator/(T a, float b) { return EXPR_S(/); } \
    static inline T operator+(T a, float b) { return EXPR_S(+); } static inline T operator-(T a, float b) { return EXPR_S(-); } \
    static inline T operator*(float b, T a) { return EXPR_S(*); }
#define A2(o) float2(a.x o b.x, a.y o b.y)
#define S2(o) float2(a.x o b, a.y o b)
#define A3(o) float3(a.x o b.x, a.y o b.y, a.z o b.z)
#define S3(o) float3(a.x o b, a.y o b, a.z o b)
OPS(float2, A2, S2) OPS(float3, A3, S3)
static inline float3 &operator+=(float3 &a, float3 b) { a = a + b; return a; }
static inline float min(float a, float b) { return a < b ? a : b; }
static inline float max(float a, float b) { return a > b ? a : b; }
static inline float2 min(float2 a, float2 b) { return float2(min(a.x, b.x), min(a.y, b.y)); }
static inline float2 max(float2 a, float2 b) { return float2(max(a.x, b.x), max(a.y, b.y)); }
static inline float2 abs(float2 a) { return float2(std::fabs(a.x), std::fabs(a.y)); }
static inline float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float dot(float2 a, float2 b) { return a.x * b.x + a.y * b.y; }
static inline float length(float2 a) { return std::sqrt(dot(a, a)); }
using std::abs;
static inline float length(float3 a) { return std::sqrt(dot(a, a)); }
static inline float distance(float3 a, float3 b) { return length(a - b); }
static inline float3 normalize(float3 a) { return a / length(a); }
static inline float clamp(float v, float lo, float hi) { return min(max(v, lo), hi); }
static inline float mix(float a, float b, float t) { return a + (b - a) * t; }
static inline float3 mix(float3 a, float3 b, float t) { return a + (b - a) * t; }
static inline float3 max(float3 a, float3 b) { return float3(max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)); }
static inline float3 pow(float3 a, float3 b) { return float3(std::pow(a.x, b.x), std::pow(a.y, b.y), std::pow(a.z, b.z)); }
static inline float3 operator*(float3 a, double b) { return a * (float)b; }
static inline float smoothstep(float e0, float e1, float v) { float t = clamp((v - e0) / (e1 - e0), 0.0f, 1.0f); return t * t * (3.0f - 2.0f * t); }
using std::sqrt; using std::pow;
enum class filter { linear }; enum class address { clamp_to_edge };
struct sampler { constexpr sampler(filter, address) {} };
template <typename T> struct texture2d {
    const unsigned char *px; int w, h, ch;      // ch bytes a pixel: 3, or 4 with the flat-drawn share last
    float4 sample(sampler, float2 uv) const {   // nearest is exact here: one texel per pixel
        int x = (int)clamp(uv.x * w, 0.0f, w - 1.0f), y = (int)clamp(uv.y * h, 0.0f, h - 1.0f);
        const unsigned char *p = px + ch * (y * w + x);
        return float4(p[0] / 255.0f, p[1] / 255.0f, p[2] / 255.0f, ch == 4 ? p[3] / 255.0f : 1.0f);
    }
};
#define constant const
#define vertex
#define fragment
#define metal std
#pragma GCC diagnostic ignored "-Wattributes"
#include "cables_cpu.h"

int main(int argc, char **argv) {
    if (argc < 6) return 2;
    FILE *f = fopen(argv[1], "rb"); if (!f) { printf("FAIL no frame at %s: run the unit tests first\n", argv[1]); return 1; }
    int w, h; if (fscanf(f, "P6 %d %d 255", &w, &h) != 2) return 1; fgetc(f);
    std::vector<unsigned char> in(3 * w * h), out(3 * w * h);
    if (fread(in.data(), 1, in.size(), f) != in.size()) return 1; fclose(f);
    static Cables u; memset(&u, 0, sizeof u);
    f = fopen(argv[2], "rb"); if (!f) return 1;
    size_t got = fread(&u, 1, sizeof u, f); fclose(f);
    printf("%d x %d, %zu bytes of cable list, %d cables\n", w, h, got, (int)u.head.x);
    static Posts k; memset(&k, 0, sizeof k);
    f = fopen(argv[3], "rb"); if (!f) return 1;
    got = fread(&k, 1, sizeof k, f); fclose(f);
    printf("%d knobs\n", (int)k.head.x);
    static Lamps lm; memset(&lm, 0, sizeof lm);
    f = fopen(argv[4], "rb"); if (!f) return 1;
    got = fread(&lm, 1, sizeof lm, f); fclose(f);
    printf("%d lamps lit\n", (int)lm.head.x);
    // With two more arguments the panel is shaded live: the unlit frame and its shape, raw RGBA.
    std::vector<unsigned char> flat4, shape4(4 * (size_t)w * h, 128);
    texture2d<float> panel{in.data(), w, h, 3};
    texture2d<float> facing{shape4.data(), w, h, 4};
    if (argc >= 8) {
        flat4.resize(4 * (size_t)w * h);
        f = fopen(argv[6], "rb"); if (!f || fread(flat4.data(), 1, flat4.size(), f) != flat4.size()) return 1; fclose(f);
        f = fopen(argv[7], "rb"); if (!f || fread(shape4.data(), 1, shape4.size(), f) != shape4.size()) return 1; fclose(f);
        panel = texture2d<float>{flat4.data(), w, h, 4};
    }
    #pragma omp parallel for schedule(dynamic, 8)
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        VOut v; v.uv = float2((x + 0.5f) / w, (y + 0.5f) / h);
        float4 c = fmain(v, panel, facing, u, k, lm);
        unsigned char *p = out.data() + 3 * (y * w + x);
        p[0] = (unsigned char)(clamp(c.x, 0.0f, 1.0f) * 255.0f + 0.5f); p[1] = (unsigned char)(clamp(c.y, 0.0f, 1.0f) * 255.0f + 0.5f); p[2] = (unsigned char)(clamp(c.z, 0.0f, 1.0f) * 255.0f + 0.5f);
    }
    f = fopen(argv[5], "wb"); fprintf(f, "P6\n%d %d\n255\n", w, h); fwrite(out.data(), 1, out.size(), f); fclose(f);
    return 0;
}
