// Runs shaders/panel.metal on a CPU, so the window's picture can be looked at and checked where
// there is no Metal: the shader's own source is compiled as C++ against the few types and
// functions it uses. Development tooling; nothing here ships.
//
//   sed -E 's/\.(xy|zw|yzw|rgb|xyz)\b/.\1()/g' shaders/panel.metal > build/panel_cpu.h      (and drop its first lines: see scripts/check_trace.sh)
//   g++ -O2 -fopenmp -fsingle-precision-constant -Ibuild tools/trace_preview.cpp -o build/trace_preview
//   build/trace_preview build/editor_scene.bin assets OUT.ppm [WIDTH [X0 Y0 X1 Y1]]
// WIDTH is the whole panel's, in pixels; the last four cut a piece out of it, in panel units.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <string>
#include <vector>
typedef unsigned int uint;
struct float2 { float x, y; float2() : x(0), y(0) {} float2(float a, float b) : x(a), y(b) {} };
struct float3 { float x, y, z; float3() : x(0), y(0), z(0) {} explicit float3(float a) : x(a), y(a), z(a) {} float3(float a, float b, float c) : x(a), y(b), z(c) {}
    float3(float2 a, float c) : x(a.x), y(a.y), z(c) {} float2 xy() const { return float2(x, y); } float3 rgb() const { return *this; } };
struct float4 { float x, y, z, w; float4() : x(0), y(0), z(0), w(0) {} float4(float a, float b, float c, float d) : x(a), y(b), z(c), w(d) {}
    float4(float2 a, float c, float d) : x(a.x), y(a.y), z(c), w(d) {} float4(float3 a, float d) : x(a.x), y(a.y), z(a.z), w(d) {}
    float2 xy() const { return float2(x, y); } float2 zw() const { return float2(z, w); } float3 yzw() const { return float3(y, z, w); }
    float3 rgb() const { return float3(x, y, z); } float3 xyz() const { return rgb(); } };
#define OPS(T, EXPR_A, EXPR_S) \
    static inline T operator+(T a, T b) { return EXPR_A(+); } static inline T operator-(T a, T b) { return EXPR_A(-); } \
    static inline T operator*(T a, T b) { return EXPR_A(*); } static inline T operator/(T a, T b) { return EXPR_A(/); } \
    static inline T operator*(T a, float b) { return EXPR_S(*); } static inline T operator/(T a, float b) { return EXPR_S(/); } \
    static inline T operator*(float b, T a) { return EXPR_S(*); } static inline T &operator+=(T &a, T b) { a = a + b; return a; }
#define A2(o) float2(a.x o b.x, a.y o b.y)
#define S2(o) float2(a.x o b, a.y o b)
#define A3(o) float3(a.x o b.x, a.y o b.y, a.z o b.z)
#define S3(o) float3(a.x o b, a.y o b, a.z o b)
#define A4(o) float4(a.x o b.x, a.y o b.y, a.z o b.z, a.w o b.w)
#define S4(o) float4(a.x o b, a.y o b, a.z o b, a.w o b)
OPS(float2, A2, S2) OPS(float3, A3, S3) OPS(float4, A4, S4)
namespace metal {
using std::abs;
static inline float min(float a, float b) { return a < b ? a : b; }
static inline int min(int a, int b) { return a < b ? a : b; }
static inline float max(float a, float b) { return a > b ? a : b; }
static inline float2 max(float2 a, float2 b) { return float2(max(a.x, b.x), max(a.y, b.y)); }
static inline float3 max(float3 a, float3 b) { return float3(max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)); }
static inline float2 abs(float2 a) { return float2(std::fabs(a.x), std::fabs(a.y)); }
static inline float sqrt(float a) { return std::sqrt(a); }
static inline float floor(float a) { return std::floor(a); }
static inline float2 floor(float2 a) { return float2(std::floor(a.x), std::floor(a.y)); }
static inline float fract(float a) { return a - std::floor(a); }
static inline float sin(float a) { return std::sin(a); }
static inline float cos(float a) { return std::cos(a); }
static inline float exp(float a) { return std::exp(a); }
static inline float log2(float a) { return std::log2(a); }
static inline float atan2(float a, float b) { return std::atan2(a, b); }
static inline float pow(float a, float b) { return std::pow(a, b); }
static inline float3 pow(float3 a, float3 b) { return float3(std::pow(a.x, b.x), std::pow(a.y, b.y), std::pow(a.z, b.z)); }
static inline float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float dot(float2 a, float2 b) { return a.x * b.x + a.y * b.y; }
static inline float length(float2 a) { return std::sqrt(dot(a, a)); }
static inline float length(float3 a) { return std::sqrt(dot(a, a)); }
static inline float3 normalize(float3 a) { return a / length(a); }
static inline float clamp(float v, float lo, float hi) { return min(max(v, lo), hi); }
static inline float mix(float a, float b, float t) { return a + (b - a) * t; }
static inline float3 mix(float3 a, float3 b, float t) { return a + (b - a) * t; }
static inline float smoothstep(float e0, float e1, float v) { float t = clamp((v - e0) / (e1 - e0), 0.0f, 1.0f); return t * t * (3.0f - 2.0f * t); }
enum class filter { linear }; enum class mip_filter { linear }; enum class address { clamp_to_edge };
struct sampler { constexpr sampler(filter, mip_filter, address) {} };
struct level { float v; explicit level(float a) : v(a) {} };
// A picture with its smaller copies, filtered between them as the system's sampler does.
template <typename T> struct texture2d {
    struct Size { int w, h; std::vector<float4> px; };
    std::shared_ptr<std::vector<Size>> all = std::make_shared<std::vector<Size>>();      // a handle, as the system's are: it is passed by value
    float4 at(int q, float2 uv) const {
        const Size &s = (*all)[q];
        float x = uv.x * s.w - 0.5f, y = uv.y * s.h - 0.5f, fx = x - std::floor(x), fy = y - std::floor(y);
        int x0 = (int)std::floor(x), y0 = (int)std::floor(y);
        auto p = [&](int i, int j) { i = i < 0 ? 0 : i >= s.w ? s.w - 1 : i; j = j < 0 ? 0 : j >= s.h ? s.h - 1 : j; return s.px[(size_t)j * s.w + i]; };
        return (p(x0, y0) * (1 - fx) + p(x0 + 1, y0) * fx) * (1 - fy) + (p(x0, y0 + 1) * (1 - fx) + p(x0 + 1, y0 + 1) * fx) * fy;
    }
    float4 sample(sampler, float2 uv, level l) const {
        float v = clamp(l.v, 0.0f, (float)all->size() - 1.0f); int q = (int)v; float f = v - q;
        return f > 0 ? at(q, uv) * (1 - f) + at(q + 1, uv) * f : at(q, uv);
    }
};
}
#define constant const
#define device
#define thread
#define vertex
#define fragment
#pragma GCC diagnostic ignored "-Wattributes"
#include "panel_cpu.h"

static std::vector<unsigned char> slurp(const std::string &path) {
    FILE *f = fopen(path.c_str(), "rb"); if (!f) { printf("FAIL cannot read %s\n", path.c_str()); exit(1); }
    fseek(f, 0, SEEK_END); std::vector<unsigned char> b(ftell(f)); rewind(f);
    if (fread(b.data(), 1, b.size(), f) != b.size()) exit(1); fclose(f); return b;
}
static texture2d<float> picture(const std::string &path, int w, int h, int ch, bool srgb) {
    std::vector<unsigned char> b = slurp(path);
    if (b.size() != (size_t)w * h * ch) { printf("FAIL %s is %zu bytes\n", path.c_str(), b.size()); exit(1); }
    float lin[256]; for (int i = 0; i < 256; i++) { float v = i / 255.0f; lin[i] = !srgb ? v : v <= 0.04045f ? v / 12.92f : std::pow((v + 0.055f) / 1.055f, 2.4f); }
    texture2d<float> t; t.all->push_back({w, h, std::vector<float4>((size_t)w * h)});
    for (size_t i = 0; i < (size_t)w * h; i++) { const unsigned char *p = &b[i * ch]; (*t.all)[0].px[i] = ch == 1 ? float4(lin[p[0]], 0, 0, 1) : float4(lin[p[0]], lin[p[1]], lin[p[2]], ch == 4 ? p[3] / 255.0f : 1.0f); }
    while (w > 1 || h > 1) {
        const auto &a = t.all->back(); int pw = w, ph = h; w = w > 1 ? w / 2 : 1; h = h > 1 ? h / 2 : 1;
        texture2d<float>::Size s{w, h, std::vector<float4>((size_t)w * h)};
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { int x1 = 2 * x + 1 < pw ? 2 * x + 1 : pw - 1, y1 = 2 * y + 1 < ph ? 2 * y + 1 : ph - 1;
            s.px[(size_t)y * w + x] = (a.px[(size_t)2 * y * pw + 2 * x] + a.px[(size_t)2 * y * pw + x1] + a.px[(size_t)y1 * pw + 2 * x] + a.px[(size_t)y1 * pw + x1]) * 0.25f; }
        t.all->push_back(std::move(s));
    }
    return t;
}

int main(int argc, char **argv) {
    if (argc < 4) return 2;
    std::vector<unsigned char> b = slurp(argv[1]); std::string d = std::string(argv[2]) + "/";
    int w = argc > 4 ? atoi(argv[4]) : 2232; float scale = w / 2232.0f;
    float box[4] = {0, 0, 2232, 1512}; for (int i = 0; i < 4 && argc > 5 + i; i++) box[i] = (float)atof(argv[5 + i]);
    texture2d<float> plate = picture(d + "panel_key.rgb", 4464, 3024, 3, true), plate_side = picture(d + "panel_side.rgb", 2232, 1512, 3, true),
        keys = picture(d + "parts_key.rgba", 1024, 656, 4, true), sides = picture(d + "parts_side.rgb", 1024, 656, 3, true), font = picture(d + "font_fine.a8", 5320, 72, 1, false);
    Frame &frame = *(Frame *)b.data(); frame.h[0].w = scale;
    auto rows = [&](size_t at) { return (const float4 *)(b.data() + at); }; auto words = [&](size_t at) { return (const uint *)(b.data() + at); };
    int x0 = (int)(box[0] * scale), y0 = (int)(box[1] * scale), x1 = (int)(box[2] * scale), y1 = (int)(box[3] * scale), ow = x1 - x0, oh = y1 - y0;
    std::vector<unsigned char> out(3 * (size_t)ow * oh);
    #pragma omp parallel for schedule(dynamic, 8)
    for (int y = 0; y < oh; y++) for (int x = 0; x < ow; x++) {
        VOut v; v.pos = float4(x0 + x + 0.5f, y0 + y + 0.5f, 0, 1); v.uv = float2(v.pos.x / (2232 * scale), v.pos.y / (1512 * scale));
        float4 c = fmain(v, plate, plate_side, keys, sides, font, frame, rows(256), rows(48384), rows(53504), rows(186624), words(190976), words(223744));
        unsigned char *p = &out[3 * ((size_t)y * ow + x)];
        p[0] = (unsigned char)(clamp(c.x, 0, 1) * 255 + 0.5f); p[1] = (unsigned char)(clamp(c.y, 0, 1) * 255 + 0.5f); p[2] = (unsigned char)(clamp(c.z, 0, 1) * 255 + 0.5f);
    }
    FILE *f = fopen(argv[3], "wb"); if (!f) return 1;
    fprintf(f, "P6\n%d %d\n255\n", ow, oh); fwrite(out.data(), 1, out.size(), f); fclose(f);
    return 0;
}
