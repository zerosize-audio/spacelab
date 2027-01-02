/* Test host for SpaceLab: loads the plugin as a CLAP host would, plays notes, writes a WAV
 * and prints checks. Test tooling only; not part of the plugin. */
#ifdef __APPLE__
#include <objc/runtime.h>
#include <objc/message.h>
#include <CoreFoundation/CoreFoundation.h>
#endif
#include <clap/clap.h>
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../build/spacelab.h"
#include "panel_ids.h"
#include <time.h>

_Static_assert(sizeof(spacelab_plugin_Process) == sizeof(clap_process_t), "process");
_Static_assert(sizeof(spacelab_plugin_PluginHead) == sizeof(clap_plugin_t), "plugin");
_Static_assert(offsetof(spacelab_plugin_State, queue) == 96, "queue offset");
_Static_assert(sizeof(spacelab_plugin_AudioPortInfo) == sizeof(clap_audio_port_info_t), "audio port");
_Static_assert(sizeof(spacelab_plugin_NotePortInfo) == sizeof(clap_note_port_info_t), "note port");
_Static_assert(sizeof(spacelab_plugin_ParamInfo) == sizeof(clap_param_info_t), "param info");
_Static_assert(offsetof(spacelab_plugin_ParamInfo, min_value) == offsetof(clap_param_info_t, min_value), "param min");

typedef struct { const clap_event_header_t *ev[64]; uint32_t n; } evlist;
static uint32_t ev_size(const clap_input_events_t *l) { return ((evlist *)l->ctx)->n; }
static const clap_event_header_t *ev_get(const clap_input_events_t *l, uint32_t i) { return ((evlist *)l->ctx)->ev[i]; }
static int out_values, out_begin, out_end; static double out_last;
static bool ev_push(const clap_output_events_t *l, const clap_event_header_t *e) {
    (void)l;
    if (e->type == CLAP_EVENT_PARAM_VALUE) { out_values++; out_last = ((const clap_event_param_value_t *)e)->value; }
    if (e->type == CLAP_EVENT_PARAM_GESTURE_BEGIN) out_begin++;
    if (e->type == CLAP_EVENT_PARAM_GESTURE_END) out_end++;
    return true;
}
/* The record layouts shim/clap_tables.c restates, checked against the real headers. */
typedef struct { unsigned major, minor, revision; } shim_version;
typedef struct { shim_version v; const char *s[8]; const char *const *features; } shim_descriptor;
typedef struct { const void *desc; void *data; void (*f[10])(void); } shim_plugin;
typedef struct { shim_version v; void *a, *b, *c; } shim_entry;
_Static_assert(sizeof(shim_descriptor) == sizeof(clap_plugin_descriptor_t), "descriptor");
_Static_assert(sizeof(shim_plugin) == sizeof(clap_plugin_t), "plugin table");
_Static_assert(sizeof(shim_entry) == sizeof(clap_plugin_entry_t), "entry");
_Static_assert(sizeof(clap_plugin_gui_t) == 15 * sizeof(void *), "gui table");
_Static_assert(sizeof(clap_plugin_params_t) == 6 * sizeof(void *), "params table");

typedef struct { uint8_t data[1 << 20]; uint64_t len, pos; } membuf;
static int64_t mem_write(const clap_ostream_t *s, const void *b, uint64_t n) { membuf *m = s->ctx; if (n > 777) n = 777; /* short writes on purpose */ if (m->len + n > sizeof m->data) return -1; memcpy(m->data + m->len, b, n); m->len += n; return (int64_t)n; }
static int64_t mem_read(const clap_istream_t *s, void *b, uint64_t n) { membuf *m = s->ctx; if (n > m->len - m->pos) n = m->len - m->pos; if (n > 555) n = 555; memcpy(b, m->data + m->pos, n); m->pos += n; return (int64_t)n; }

static const void *host_ext(const clap_host_t *h, const char *id) { (void)h; (void)id; return NULL; }
static void host_noop(const clap_host_t *h) { (void)h; }

static clap_event_note_t note(uint16_t type, uint32_t time, int16_t key, double vel) {
    clap_event_note_t e = {{sizeof e, time, CLAP_CORE_EVENT_SPACE_ID, type, 0}, -1, 0, 0, key, vel};
    return e;
}
static clap_event_param_value_t param(uint32_t time, clap_id id, double v) {
    clap_event_param_value_t e = {{sizeof e, time, CLAP_CORE_EVENT_SPACE_ID, CLAP_EVENT_PARAM_VALUE, 0}, id, NULL, -1, -1, -1, -1, v};
    return e;
}

int main(int argc, char **argv) {
    /* the checks compare with exact pitches and a perfectly periodic reference, so HELIX's
       pitch movement (src/wander.blood) is off here unless SPACELAB_STEADY is already set */
    setenv("SPACELAB_STEADY", "1", 0);
    setenv("SPACELAB_FLAT", "1", 0);        /* the render checks compare with the engine alone, without the tone match */
    const char *path = argc > 1 ? argv[1] : "build/SpaceLab.clap";
    const char *wav = argc > 2 ? argv[2] : "build/render.wav";
    /* settings are a file under the home folder: give the test a home of its own */
    char home[] = "/tmp/spacelab-home-XXXXXX";
    if (!mkdtemp(home)) { printf("FAIL mkdtemp\n"); return 1; }
    setenv("HOME", home, 1);
    void *lib = dlopen(path, RTLD_NOW);
    if (!lib) { printf("FAIL dlopen: %s\n", dlerror()); return 1; }
    const clap_plugin_entry_t *entry = dlsym(lib, "clap_entry");
    /* A host passes the plugin's path as the user sees it: on macOS that is the bundle, not the
       binary inside it that dlopen needs. */
    char shown[1024]; snprintf(shown, sizeof shown, "%s", path);
    { char *in = strstr(shown, ".clap/Contents/MacOS/"); if (in) in[5] = 0; }
    if (!entry || !entry->init(shown)) { printf("FAIL entry\n"); return 1; }
    const clap_plugin_factory_t *fac = entry->get_factory(CLAP_PLUGIN_FACTORY_ID);
    if (!fac || fac->get_plugin_count(fac) != 1) { printf("FAIL factory\n"); return 1; }
    const clap_plugin_descriptor_t *d = fac->get_plugin_descriptor(fac, 0);
    printf("descriptor: %s | %s | %s\n", d->id, d->name, d->version);
    clap_host_t host = {CLAP_VERSION_INIT, NULL, "spl-test-host", "zerosize", "", "0", host_ext, host_noop, host_noop, host_noop};
    if (fac->create_plugin(fac, &host, "some.other.plugin")) { printf("FAIL: created a foreign id\n"); return 1; }
    const clap_plugin_t *p = fac->create_plugin(fac, &host, d->id);
    if (!p || !p->init(p)) { printf("FAIL create/init\n"); return 1; }

    const clap_plugin_audio_ports_t *ap = p->get_extension(p, CLAP_EXT_AUDIO_PORTS);
    const clap_plugin_note_ports_t *np = p->get_extension(p, CLAP_EXT_NOTE_PORTS);
    const clap_plugin_params_t *pp = p->get_extension(p, CLAP_EXT_PARAMS);
    const clap_plugin_state_t *sp = p->get_extension(p, CLAP_EXT_STATE);
    typedef struct { bool (*connect)(const clap_plugin_t *, uint32_t, uint32_t); bool (*disconnect)(const clap_plugin_t *, uint32_t, uint32_t); bool (*clear)(const clap_plugin_t *); uint32_t (*count)(const clap_plugin_t *); void (*flush)(const clap_plugin_t *); bool (*random)(const clap_plugin_t *, uint32_t, uint32_t); bool (*undo)(const clap_plugin_t *); uint32_t (*rolled)(const clap_plugin_t *); } patch_ext;
    const patch_ext *px = p->get_extension(p, "spacelab.patch/1");
    typedef struct { void (*size)(const clap_plugin_t *, uint32_t *, uint32_t *); bool (*attach)(const clap_plugin_t *, const char *); void (*mouse)(const clap_plugin_t *, uint32_t, double, double, bool); const uint8_t *(*frame)(const clap_plugin_t *); uint32_t (*trace)(const clap_plugin_t *, uint8_t *, const char **); void (*wheel)(const clap_plugin_t *, double, double, double, bool); uint32_t (*pointer)(const clap_plugin_t *); } editor_ext;
    const editor_ext *ed = p->get_extension(p, "spacelab.editor/1");
#ifdef __APPLE__
    const bool want_gui = true;      /* the editor window exists on macOS only */
#else
    const bool want_gui = false;
#endif
    if (!ap || !np || !pp || !sp || !px || !ed || (p->get_extension(p, "clap.gui") != NULL) != want_gui) { printf("FAIL extensions\n"); return 1; }
    clap_audio_port_info_t ai; ap->get(p, 0, false, &ai);
    clap_note_port_info_t ni; np->get(p, 0, true, &ni);
    printf("audio ports out %u in %u: '%s' %u ch type %s | note in ports %u: '%s' dialects %u\n",
           ap->count(p, false), ap->count(p, true), ai.name, ai.channel_count, ai.port_type, np->count(p, true), ni.name, ni.supported_dialects);
    uint32_t np_count = pp->count(p);
    printf("controls: %u\n", np_count);
    for (uint32_t i = 0; i < np_count; i += 37) {
        clap_param_info_t pi; double v; char txt[32];
        pp->get_info(p, i, &pi); pp->get_value(p, pi.id, &v); pp->value_to_text(p, pi.id, v, txt, sizeof txt);
        printf("  param %2u %-18s [%g..%g] default %g value %s%s\n", pi.id, pi.name, pi.min_value, pi.max_value, pi.default_value, txt, (pi.flags & CLAP_PARAM_IS_STEPPED) ? " stepped" : "");
    }
    double parsed = 0; if (!pp->text_to_value(p, K_HELIX_TIMBRE, " 0.75 ", &parsed) || fabs(parsed - 0.75) > 1e-12) { printf("FAIL text_to_value\n"); return 1; }

    const double sr = 48000.0; const uint32_t block = 480; const uint32_t blocks = 400; /* 4 s */
    p->activate(p, sr, 1, block); p->start_processing(p);
    float *L = calloc(block * blocks, sizeof(float)), *R = calloc(block * blocks, sizeof(float));
    float bl[480], br[480]; float *chans[2] = {bl, br};
    clap_audio_buffer_t out = {chans, NULL, 2, 0, 0};
    evlist list; clap_input_events_t in = {&list, ev_size, ev_get}; clap_output_events_t oe = {NULL, ev_push};
    clap_event_note_t n1, n2, n3, n4; clap_event_param_value_t pv, pv2;
    struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
    for (uint32_t b = 0; b < blocks; b++) {
        list.n = 0;
        if (b == 0)   { pv = param(0, K_HELIX_TIMBRE, 0.0); list.ev[list.n++] = &pv.header;            /* timbre 0: pure sine */
                        n1 = note(CLAP_EVENT_NOTE_ON, 100, 69, 0.8); list.ev[list.n++] = &n1.header; }
        if (b == 100) { n2 = note(CLAP_EVENT_NOTE_OFF, 0, 69, 0.0); list.ev[list.n++] = &n2.header; }
        if (b == 200) { pv2 = param(0, K_HELIX_TIMBRE, 1.0); list.ev[list.n++] = &pv2.header;          /* timbre 1: full fold */
                        n3 = note(CLAP_EVENT_NOTE_ON, 0, 45, 0.8); list.ev[list.n++] = &n3.header; }
        if (b == 300) { n4 = note(CLAP_EVENT_NOTE_OFF, 0, 45, 0.0); list.ev[list.n++] = &n4.header; }
        clap_process_t pr = {b * (int64_t)block, block, NULL, NULL, &out, 0, 1, &in, &oe};
        if (p->process(p, &pr) == CLAP_PROCESS_ERROR) { printf("FAIL process\n"); return 1; }
        memcpy(L + b * block, bl, sizeof bl); memcpy(R + b * block, br, sizeof br);
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double el = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) * 1e-9;
    printf("speed: %.2f s of audio in %.3f s = %.1fx real time, one voice at a time\n", blocks * block / sr, el, blocks * block / sr / el);
    /* cables */
    uint32_t c0 = px->count(p);
    px->connect(p, O_HELIX_MAIN_WAVE, I_APERTURE_IN_A); /* duplicate: queued, then ignored by the engine */
    px->connect(p, O_FLUX_OUT_A, I_DOCK_IN_2);
    uint32_t queued = px->count(p);
    { list.n = 0; clap_process_t pr = {0, 16, NULL, NULL, &out, 0, 1, &in, &oe}; p->process(p, &pr); } /* the audio thread applies them */
    printf("cables: init patch %u, still %u while queued, %u after the next block (duplicate ignored), out-of-range refused: %s\n", c0, queued, px->count(p), px->connect(p, 9999, 0) ? "NO" : "yes");
    /* state round trip */
    static membuf mb, bad; memset(&mb, 0, sizeof mb); memset(&bad, 0, sizeof bad);
    clap_ostream_t os = {&mb, mem_write}; clap_istream_t is = {&mb, mem_read};
    double before, after, wiped;
    pp->get_value(p, K_HELIX_TIMBRE, &before);
    bool saved = sp->save(p, &os);
    list.n = 0; clap_event_param_value_t z = param(0, K_HELIX_TIMBRE, 0.123); list.ev[list.n++] = &z.header; pp->flush(p, &in, &oe);
    pp->get_value(p, K_HELIX_TIMBRE, &wiped);
    px->clear(p); px->flush(p);
    uint32_t cleared = px->count(p);
    bool loaded = sp->load(p, &is);
    pp->get_value(p, K_HELIX_TIMBRE, &after);
    printf("state: saved %d (%llu bytes) loaded %d  timbre %.3f -> %.3f -> %.3f, cables %u after clear, %u after load\n", saved, (unsigned long long)mb.len, loaded, before, wiped, after, cleared, px->count(p));
    /* A state from before there were 128 slots: the same bytes, cut at the old length, under the
       old name. It must load, with the preset selector, which counted 64 slots then, on the same slot. */
    {
        static membuf old; memcpy(old.data, mb.data, 236396); old.len = 236396; old.pos = 0;
        memcpy(old.data, "900BALPS", 8);                       /* "SPLAB009" as a little-endian word */
        double half = 0.5; memcpy(old.data + 16 + 8 * K_RELAY_PRESET, &half, 8);   /* slot 33 of 64 */
        clap_istream_t ois = {&old, mem_read}; double sel = 0;
        bool took = sp->load(p, &ois); pp->get_value(p, K_RELAY_PRESET, &sel);
        printf("state: 64-slot state loaded: %s, preset selector %.4f (slot %d)\n", took ? "yes" : "NO", sel, (int)(sel * 127 + 0.5) + 1);
        if (!took || fabs(sel - 32.0 / 127.0) > 1e-9) { printf("FAIL old state\n"); return 1; }
        mb.pos = 0; if (!sp->load(p, &is)) { printf("FAIL reload\n"); return 1; }
    }
    clap_istream_t bis = {&bad, mem_read};
    printf("state: load of empty stream refused: %s\n", sp->load(p, &bis) ? "NO" : "yes");
    /* the editor, driven the way a window would drive it */
    {
        uint32_t ew = 0, eh = 0; ed->size(p, &ew, &eh);
        bool noimg = ed->frame(p) == NULL, miss = !ed->attach(p, "no/such/folder"), att = ed->attach(p, "assets");
        printf("editor: %ux%u, no frame before attach: %s, missing folder refused: %s, attached: %s\n", ew, eh, noimg ? "yes" : "NO", miss ? "yes" : "NO", att ? "yes" : "NO (run scripts/make_assets.py)");
        if (att) {
            double v0, v1; pp->get_value(p, K_HELIX_SYMMETRY, &v0);
            /* positions come from panel_geometry.json through the generator */
            extern const double spl_test_xy[][2];
            ed->mouse(p, 0, spl_test_xy[0][0], spl_test_xy[0][1], false);
            ed->mouse(p, 1, spl_test_xy[0][0], spl_test_xy[0][1] - 120.0, false);
            ed->mouse(p, 2, spl_test_xy[0][0], spl_test_xy[0][1] - 120.0, false);
            ed->mouse(p, 0, spl_test_xy[1][0], spl_test_xy[1][1], false);      /* PRISM OUT 1 ... */
            ed->mouse(p, 2, spl_test_xy[2][0], spl_test_xy[2][1], false);      /* ... to DOCK IN 5 */
            uint32_t before_c = px->count(p); out_values = out_begin = out_end = 0;
            { list.n = 0; clap_process_t pr = {0, 16, NULL, NULL, &out, 0, 1, &in, &oe}; p->process(p, &pr); }
            pp->get_value(p, K_HELIX_SYMMETRY, &v1);
            printf("editor: knob drag moved SYMMETRY %.2f -> %.2f; host told: %d value, %d begin, %d end (last %.2f); cable drag: %u -> %u cables\n", v0, v1, out_values, out_begin, out_end, out_last, before_c, px->count(p));
            /* the wheel turns the same knob in one gesture, which ends by itself; a double click resets it */
            { out_values = out_begin = out_end = 0; double v2, v3, kx = spl_test_xy[0][0], ky = spl_test_xy[0][1];
              { list.n = 0; clap_process_t pr = {0, 16, NULL, NULL, &out, 0, 1, &in, &oe}; for (int q = 0; q < 300; q++) p->process(p, &pr); }  /* the drag's value is reached in steps, over some 50 ms */
              ed->mouse(p, 1, kx, ky, false); uint32_t shape = ed->pointer(p);
              for (int q = 0; q < 5; q++) ed->wheel(p, kx, ky, 0.02, false);
              list.n = 0; clap_process_t pr = {0, 16, NULL, NULL, &out, 0, 1, &in, &oe}; p->process(p, &pr);
              int open = out_begin == 1 && out_end == 0; for (int q = 0; q < 300; q++) p->process(p, &pr);
              pp->get_value(p, K_HELIX_SYMMETRY, &v2);
              for (int q = 0; q < 60; q++) ed->frame(p);
              p->process(p, &pr); int closed = out_end == 1;
              ed->mouse(p, 3, kx, ky, false); ed->mouse(p, 2, kx, ky, false); for (int q = 0; q < 300; q++) p->process(p, &pr);
              pp->get_value(p, K_HELIX_SYMMETRY, &v3);
              ed->mouse(p, 4, 0, 0, false);
              int good = shape == 1 && fabs(v2 - v1 - 0.10) < 1e-3 && open && closed && v3 == 0.0;
              printf("editor: wheel moved SYMMETRY %.2f -> %.2f in one gesture, double click put it back to %.2f: %s\n", v1, v2, v3, good ? "yes" : "NO"); if (!good) return 1; }
            const uint8_t *fb = ed->frame(p);
            FILE *pf = fopen("build/host_frame.ppm", "wb"); fprintf(pf, "P6\n%u %u\n255\n", ew, eh);
            for (uint32_t i = 0; i < ew * eh; i++) fwrite(fb + 4 * i, 1, 3, pf);
            fclose(pf);
        }
    }
    /* four voices, every optional module patched in */
    px->connect(p, O_PRISM_OUT_1, I_SIDEBAND_SIG_IN); px->connect(p, O_SIDEBAND_UP_1, I_DOCK_IN_3);
    px->connect(p, O_CADENCE_CV_A, I_PRISM_WARP_IN); px->connect(p, O_FLUX_HOLD_A, I_FLUX_FRQ_CV_A);
    px->connect(p, O_DOCK_PRE_A, I_DOCK_IN_4);
    clap_event_note_t ch[4]; list.n = 0;
    for (int k = 0; k < 4; k++) { ch[k] = note(CLAP_EVENT_NOTE_ON, 0, (int16_t)(48 + 5 * k), 0.8); list.ev[list.n++] = &ch[k].header; }
    float xin[480]; float *xch[2] = {xin, xin}; clap_audio_buffer_t inb = {xch, NULL, 2, 0, 0};
    clap_event_transport_t tr = {{sizeof tr, 0, CLAP_CORE_EVENT_SPACE_ID, CLAP_EVENT_TRANSPORT, 0}, CLAP_TRANSPORT_HAS_TEMPO}; tr.tempo = 137.0;
    /* Timed three times over: a shared machine can lose a third of a run to its neighbours, and
       the quickest run is the least disturbed. All three are printed. */
    double pk = 0, runs[3] = {0, 0, 0}; bool finite = true;
    for (int rep = 0; rep < 3; rep++) {
    clock_gettime(CLOCK_MONOTONIC, &t0);
    for (uint32_t b = 0; b < 200; b++) {
        for (uint32_t i = 0; i < block; i++) xin[i] = 0.1f * (float)sin(2 * M_PI * 330.0 * i / sr);
        clap_process_t pr = {0, block, &tr, &inb, &out, 1, 1, &in, &oe};
        p->process(p, &pr); list.n = 0;
        for (uint32_t i = 0; i < block; i++) { if (!isfinite(bl[i]) || !isfinite(br[i])) finite = false; if (fabs(bl[i]) > pk) pk = fabs(bl[i]); }
    }
    clock_gettime(CLOCK_MONOTONIC, &t1); runs[rep] = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) * 1e-9;
    }
    el = runs[0] < runs[1] ? runs[0] : runs[1]; if (runs[2] < el) el = runs[2];
    printf("four voices, all modules, %u cables: 2.00 s of audio in %.2f, %.2f and %.2f s; the quickest is %.1f times faster than real time (the target is 1.0 or more), peak %.3f, finite: %s\n", px->count(p), runs[0], runs[1], runs[2], 2.0 / el, pk, finite ? "yes" : "NO");
#ifdef __APPLE__
    {   /* The macOS window, without a screen: give the plugin a parent view, let the run loop
           fire its redraw timer, and look for a child view whose layer has been given a frame. */
        const clap_plugin_gui_t *gui = p->get_extension(p, CLAP_EXT_GUI);
        if (!gui->is_api_supported(p, CLAP_WINDOW_API_COCOA, false) || !gui->create(p, CLAP_WINDOW_API_COCOA, false)) { printf("FAIL gui create\n"); return 1; }
        uint32_t gw = 0, gh = 0; gui->get_size(p, &gw, &gh);
        id (*send)(id, SEL) = (id (*)(id, SEL))objc_msgSend;
        id parent = send(send((id)objc_getClass("NSView"), sel_registerName("alloc")), sel_registerName("init"));
        clap_window_t win; win.api = CLAP_WINDOW_API_COCOA; win.cocoa = parent;
        bool par = gui->set_parent(p, &win);
        gui->show(p);
        CFRunLoopRunInMode(kCFRunLoopDefaultMode, 0.5, false);
        id subs = send(parent, sel_registerName("subviews"));
        unsigned long nsub = ((unsigned long (*)(id, SEL))objc_msgSend)(subs, sel_registerName("count"));
        id child = nsub ? ((id (*)(id, SEL, unsigned long))objc_msgSend)(subs, sel_registerName("objectAtIndex:"), 0) : NULL;
        id layer = child ? send(child, sel_registerName("layer")) : NULL;
        id contents = layer ? send(layer, sel_registerName("contents")) : NULL;
        /* On a Metal layer the frames go to drawables and the layer has no contents image. */
        bool metal = layer && strcmp(object_getClassName(layer), "CAMetalLayer") == 0;
        printf("gui: %ux%u, parent accepted: %s, child views: %lu, layer: %s, frame on it: %s\n", gw, gh, par ? "yes" : "NO", nsub,
               layer ? object_getClassName(layer) : "none", metal ? "drawn by Metal" : contents ? "yes" : "NO");
        gui->destroy(p);
        if (!par || nsub != 1 || (!contents && !metal)) { printf("FAIL gui\n"); return 1; }
    }
    {   /* The window's renderer without a window: one frame into memory, compared with the plainer
           frame the software compositor draws of the same patch. Both put the same pictures
           together, so nearly all of the panel must be near in both. A machine with no Metal
           device is reported, not failed. */
        uint32_t ew = 0, eh = 0; ed->size(p, &ew, &eh);
        uint8_t *shot = calloc((size_t)ew * eh, 4); const char *why = NULL;
        uint32_t code = ed->trace(p, shot, &why);
        if (code == 1) printf("traced renderer: no Metal device on this machine, not exercised\n");
        else if (code != 0) { printf("FAIL traced renderer: step %u%s%s\n", code, why ? ": " : "", why ? why : ""); return 1; }
        else {
            const uint8_t *soft = ed->frame(p);
            size_t same = 0, near = 0, darker = 0, n = (size_t)ew * eh; double sum = 0;
            for (size_t i = 0; i < n; i++) {
                int dr = shot[4 * i + 2] - soft[4 * i], dg = shot[4 * i + 1] - soft[4 * i + 1], db = shot[4 * i] - soft[4 * i + 2];
                if (abs(dr) <= 6 && abs(dg) <= 6 && abs(db) <= 6) same++;
                if (abs(dr) <= 60 && abs(dg) <= 60 && abs(db) <= 60) near++;
                if (dr + dg + db < -60) darker++;
                sum += shot[4 * i] + shot[4 * i + 1] + shot[4 * i + 2];
            }
            FILE *pf = fopen("build/editor_metal.ppm", "wb");
            if (pf) { fprintf(pf, "P6\n%u %u\n255\n", ew, eh); for (size_t i = 0; i < n; i++) { fputc(shot[4 * i + 2], pf); fputc(shot[4 * i + 1], pf); fputc(shot[4 * i], pf); } fclose(pf); }
            printf("traced renderer: %ux%u drawn by Metal, mean level %.1f, %.1f%% of pixels match the software frame, %.1f%% are near it, %zu darker (shadows)\n",
                   ew, eh, sum / (3.0 * n), 100.0 * same / n, 100.0 * near / n, darker);
            if (sum / (3.0 * n) < 40 || near < n * 8 / 10 || darker < 2000) { printf("FAIL traced frame\n"); return 1; }
        }
        free(shot);
    }
#endif
    { typedef struct { uint32_t (*get)(const clap_plugin_t *); } lat_ext; const lat_ext *lt = p->get_extension(p, "clap.latency");
      printf("latency: %s\n", lt && lt->get(p) == 32 ? "32 samples reported" : "FAIL"); if (!lt || lt->get(p) != 32) return 1; }
    /* clap.render: an offline render runs the engine at the bounce oversampling setting (16x by
       default) and must give the same note at the same level, with the same delay. */
    {
        typedef struct { bool (*hard)(const clap_plugin_t *); bool (*set)(const clap_plugin_t *, int32_t); } render_ext;
        const render_ext *rx = p->get_extension(p, "clap.render");
        if (!rx || rx->hard(p) || rx->set(p, 7)) { printf("FAIL clap.render\n"); return 1; }
        static float take[3][48000]; double secs[3] = {0, 0, 0};
        for (int mode = 0; mode < 3; mode++) {
            if (mode == 2) {
                /* choose 4X on the settings page; the file is written and the next offline render uses it */
                ed->mouse(p, 0, 1560.0, 23.0, false); ed->mouse(p, 2, 1560.0, 23.0, false);
                ed->mouse(p, 0, 1870.0 + 78.0 + 20.0, 105.0, false); ed->mouse(p, 2, 1870.0 + 78.0 + 20.0, 105.0, false);
                /* and the last of the six colour schemes, VIOLET */
                ed->mouse(p, 0, 2100.0, 255.0, false); ed->mouse(p, 2, 2100.0, 255.0, false);
                ed->mouse(p, 0, 300.0, 900.0, false); ed->mouse(p, 2, 300.0, 900.0, false);
            }
            if (!rx->set(p, mode == 0 ? 0 : 1)) { printf("FAIL clap.render set\n"); return 1; }
            p->reset(p);
            px->clear(p); px->connect(p, O_HELIX_MAIN_WAVE, I_DOCK_IN_1);
            clap_event_param_value_t tv = param(0, K_HELIX_TIMBRE, 0.6);
            clap_event_note_t on = note(CLAP_EVENT_NOTE_ON, 0, 81, 0.8);
            struct timespec a, z; clock_gettime(CLOCK_MONOTONIC, &a);
            for (uint32_t b = 0; b < 100; b++) {
                list.n = 0;
                if (b == 0) { list.ev[list.n++] = &tv.header; list.ev[list.n++] = &on.header; }
                clap_process_t pr = {0, block, NULL, NULL, &out, 0, 1, &in, &oe};
                if (p->process(p, &pr) == CLAP_PROCESS_ERROR) { printf("FAIL offline process\n"); return 1; }
                memcpy(take[mode] + b * block, bl, sizeof bl);
            }
            clock_gettime(CLOCK_MONOTONIC, &z); secs[mode] = (z.tv_sec - a.tv_sec) + (z.tv_nsec - a.tv_nsec) * 1e-9;
            clap_event_note_t off = note(CLAP_EVENT_NOTE_OFF, 0, 81, 0.0); list.n = 0; list.ev[list.n++] = &off.header;
            clap_process_t pr = {0, block, NULL, NULL, &out, 0, 1, &in, &oe}; p->process(p, &pr); list.n = 0;
        }
        rx->set(p, 0);
        /* the note's fundamental (880 Hz) and its level over the last half second, and where it starts */
        double mag[3], rms[3]; int first[3];
        for (int m = 0; m < 3; m++) {
            double c = 0, sn = 0, e = 0; first[m] = -1;
            for (int i = 24000; i < 48000; i++) { c += take[m][i] * cos(2 * M_PI * 880.0 * i / sr); sn += take[m][i] * sin(2 * M_PI * 880.0 * i / sr); e += (double)take[m][i] * take[m][i]; }
            mag[m] = sqrt(c * c + sn * sn) / 12000.0; rms[m] = sqrt(e / 24000.0);
            for (int i = 0; i < 48000 && first[m] < 0; i++) if (fabs(take[m][i]) > 1e-4) first[m] = i;
        }
        char sp[1100]; snprintf(sp, sizeof sp, "%s/Library/Application Support/SpaceLab/settings", home);
        FILE *sf = fopen(sp, "rb"); if (!sf) { snprintf(sp, sizeof sp, "%s/.config/SpaceLab/settings", home); sf = fopen(sp, "rb"); }
        char line[32] = {0}, more[32]; bool violet = false;
        if (sf) { if (!fgets(line, sizeof line, sf)) line[0] = 0; while (fgets(more, sizeof more, sf)) if (strcmp(more, "colours=5\n") == 0) violet = true; fclose(sf); }
        bool same = fabs(20 * log10(mag[1] / mag[0])) < 0.5 && fabs(20 * log10(rms[1] / rms[0])) < 1.0 && fabs(20 * log10(mag[2] / mag[0])) < 0.5 && abs(first[1] - first[0]) <= 16 && abs(first[2] - first[0]) <= 16 /* a cable just plugged fades in live; the offline run resets as it changes rate */;
        bool saved = strcmp(line, "bounce=4\n") == 0 && violet && secs[2] < 0.6 * secs[1];
        printf("offline render: one second live in %.2f s, at 16x in %.2f s, at 4x (chosen on the settings page) in %.2f s; fundamental %+.2f and %+.2f dB against live, level %+.2f dB, first sound at sample %d, %d and %d; settings file: %s, colour scheme %s\n",
               secs[0], secs[1], secs[2], 20 * log10(mag[1] / mag[0]), 20 * log10(mag[2] / mag[0]), 20 * log10(rms[1] / rms[0]), first[0], first[1], first[2], line[0] ? "written" : "MISSING", violet ? "kept" : "LOST");
        if (!same || !saved) { printf("FAIL offline render\n"); return 1; }
        remove(sp);
    }
    /* RANDOM, pressed in the editor: every level sounds, by itself or when a key is held, and BACK
       brings the panel back. The buttons' places are in src/ui.blood. */
    {
        const double level_x[6] = {613.0, 664.0, 700.0, 736.0, 772.0, 808.0};
        for (uint32_t level = 0; level <= 5; level++) {
            ed->mouse(p, 0, level_x[level], 23.0, false); ed->mouse(p, 2, level_x[level], 23.0, false);
            ed->mouse(p, 0, 502.0, 23.0, false); ed->mouse(p, 2, 502.0, 23.0, false);
            clap_event_note_t on = note(CLAP_EVENT_NOTE_ON, 0, 57, 0.8), off = note(CLAP_EVENT_NOTE_OFF, 0, 57, 0.0);
            double sum = 0, pk = 0; bool finite = true; uint32_t rolled = 0;
            for (uint32_t b = 0; b < 151; b++) {
                list.n = 0;
                if (b == 1 && !(rolled & 256)) list.ev[list.n++] = &on.header;
                if (b == 150 && !(rolled & 256)) list.ev[list.n++] = &off.header;
                clap_process_t pr = {0, block, NULL, NULL, &out, 0, 1, &in, &oe};
                if (p->process(p, &pr) == CLAP_PROCESS_ERROR) { printf("FAIL random process\n"); return 1; }
                if (b == 0) rolled = px->rolled(p);
                for (uint32_t i = 0; b >= 1 && i < block; i++) { if (!isfinite(bl[i])) finite = false; sum += bl[i] * bl[i]; if (fabs(bl[i]) > pk) pk = fabs(bl[i]); }
            }
            double rms = sqrt(sum / (150.0 * block));
            printf("random: level %u gave a level %u patch of %u cables that %s: RMS %.3f, peak %.3f\n", level, rolled & 255, px->count(p), rolled & 256 ? "plays itself" : "plays from the keys", rms, pk);
            if (!finite || rms < 0.002 || pk > 1.0 || (level && (rolled & 255) != level)) { printf("FAIL random\n"); return 1; }
        }
        ed->attach(p, "assets");
        const uint8_t *fb = ed->frame(p);
        if (fb) {
            uint32_t ew, eh; ed->size(p, &ew, &eh);
            FILE *pf = fopen("build/random_frame.ppm", "wb"); fprintf(pf, "P6\n%u %u\n255\n", ew, eh);
            for (uint32_t i = 0; i < ew * eh; i++) fwrite(fb + 4 * i, 1, 3, pf);
            fclose(pf);
        }
        uint32_t last = px->count(p);
        px->undo(p); px->flush(p); uint32_t back = px->rolled(p) & 255;
        ed->mouse(p, 0, 886.0, 23.0, false); ed->mouse(p, 2, 886.0, 23.0, false); px->flush(p);
        printf("random: back to level %u, and to level %u again\n", back, px->rolled(p) & 255);
        if (back != 4 || (px->rolled(p) & 255) != 5 || px->count(p) != last || px->random(p, 6, 1)) { printf("FAIL random undo\n"); return 1; }
    }
    p->stop_processing(p); p->deactivate(p); p->destroy(p); entry->deinit();

    FILE *f = fopen(wav, "wb"); uint32_t n = block * blocks, bytes = n * 2 * 4, u; uint16_t s;
    fwrite("RIFF", 1, 4, f); u = 36 + bytes; fwrite(&u, 4, 1, f); fwrite("WAVEfmt ", 1, 8, f);
    u = 16; fwrite(&u, 4, 1, f); s = 3; fwrite(&s, 2, 1, f); s = 2; fwrite(&s, 2, 1, f); u = 48000; fwrite(&u, 4, 1, f);
    u = 48000 * 8; fwrite(&u, 4, 1, f); s = 8; fwrite(&s, 2, 1, f); s = 32; fwrite(&s, 2, 1, f); fwrite("data", 1, 4, f); fwrite(&bytes, 4, 1, f);
    for (uint32_t i = 0; i < n; i++) { fwrite(L + i, 4, 1, f); fwrite(R + i, 4, 1, f); }
    fclose(f);
    printf("wrote %s (%u frames)\n", wav, n);
    return 0;
}
