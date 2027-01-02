/* SpaceLab: the one non-Blood file.
 *
 * Blood 0.0.19 can export functions but not data symbols, and CLAP finds a plugin through the
 * exported data symbol `clap_entry` and through constant tables of function pointers. This file
 * holds those tables and nothing else: every function they point at is written in Blood
 * (src/plugin.blood, src/gui.blood). The only logic is get_factory's string compare, because only
 * C can take the address of the factory table. Remove this file when Blood can export data.
 *
 * It includes no headers at all, so it cross-compiles without a C library. The record layouts
 * below restate CLAP 1.2's (clap/entry.h, plugin.h, factory/plugin-factory.h and the extension
 * headers); the test host checks them against the real headers.
 */
typedef void fn(void); /* every table slot is a function pointer; Blood owns the real signatures */
#define F(name) extern void name(void)
F(spl_factory_count); F(spl_factory_desc); F(spl_create_plugin);
F(spl_plugin_init); F(spl_plugin_destroy); F(spl_plugin_activate); F(spl_plugin_deactivate);
F(spl_plugin_start); F(spl_plugin_stop); F(spl_plugin_reset); F(spl_plugin_process);
F(spl_plugin_extension); F(spl_plugin_main_thread);
F(spl_audio_ports_count); F(spl_audio_ports_get); F(spl_note_ports_count); F(spl_note_ports_get);
F(spl_params_count); F(spl_params_info); F(spl_params_value); F(spl_params_to_text);
F(spl_params_from_text); F(spl_params_flush); F(spl_state_save); F(spl_state_load);
F(spl_patch_connect); F(spl_patch_disconnect); F(spl_patch_clear); F(spl_patch_count); F(spl_patch_flush);
F(spl_patch_random); F(spl_patch_undo); F(spl_patch_rolled);
F(spl_gui_is_api_supported); F(spl_gui_get_preferred_api); F(spl_gui_create); F(spl_gui_destroy);
F(spl_gui_set_scale); F(spl_gui_get_size); F(spl_gui_can_resize); F(spl_gui_get_resize_hints);
F(spl_gui_adjust_size); F(spl_gui_set_size); F(spl_gui_set_parent); F(spl_gui_set_transient);
F(spl_gui_suggest_title); F(spl_gui_show); F(spl_gui_hide);
F(spl_editor_size); F(spl_editor_attach); F(spl_editor_mouse); F(spl_editor_frame); F(spl_editor_trace); F(spl_editor_wheel); F(spl_editor_pointer);
F(spl_latency_get); F(spl_render_hard_rt); F(spl_render_set);

typedef struct { unsigned major, minor, revision; } version_t;
#define SPL_CLAP_VERSION {1, 2, 11}

typedef struct {
    version_t clap_version;
    const char *id, *name, *vendor, *url, *manual_url, *support_url, *version, *description;
    const char *const *features;
} descriptor_t;

typedef struct {
    const descriptor_t *desc;
    void *plugin_data;
    fn *init, *destroy, *activate, *deactivate, *start_processing, *stop_processing, *reset, *process,
        *get_extension, *on_main_thread;
} plugin_t;

static const char *const spl_features[] = {"instrument", "synthesizer", "stereo", 0};

static const descriptor_t spl_descriptor = {
    SPL_CLAP_VERSION, "audio.zerosize.spacelab", "SpaceLab", "Zerosize Audio", "https://zerosize.dev",
    "", "", "0.1.29", "Patchable modular synthesizer", spl_features};

static fn *const spl_audio_ports[] = {spl_audio_ports_count, spl_audio_ports_get};
static fn *const spl_note_ports[] = {spl_note_ports_count, spl_note_ports_get};
static fn *const spl_params[] = {spl_params_count, spl_params_info, spl_params_value, spl_params_to_text,
                                 spl_params_from_text, spl_params_flush};
static fn *const spl_state[] = {spl_state_save, spl_state_load};
/* SpaceLab's own extension for editing cables, "spacelab.patch/1":
 * connect(plugin, output, input), disconnect, clear, count, flush (only while audio is stopped),
 * random(plugin, level 0..5, seed), undo, rolled. */
static fn *const spl_patch[] = {spl_patch_connect, spl_patch_disconnect, spl_patch_clear, spl_patch_count, spl_patch_flush,
                                spl_patch_random, spl_patch_undo, spl_patch_rolled};
/* clap.gui, in clap_plugin_gui_t's order. */
static fn *const spl_gui[] = {spl_gui_is_api_supported, spl_gui_get_preferred_api, spl_gui_create, spl_gui_destroy,
                              spl_gui_set_scale, spl_gui_get_size, spl_gui_can_resize, spl_gui_get_resize_hints,
                              spl_gui_adjust_size, spl_gui_set_size, spl_gui_set_parent, spl_gui_set_transient,
                              spl_gui_suggest_title, spl_gui_show, spl_gui_hide};
/* SpaceLab's own extension for a window layer or a test to drive the editor, "spacelab.editor/1":
 * size(plugin, &w, &h), attach(plugin, assets_dir) -> bool, mouse(plugin, kind, x, y, fine) with kind 0 down, 1 move, 2 up,
 * 3 double click, 4 left the window,
 * frame(plugin) -> RGBA8 pixels, composed now, trace(plugin, dst, &why) -> 0 when the Metal
 * renderer drew a frame into dst (BGRA8), wheel(plugin, x, y, share of travel, fine), pointer(plugin)
 * -> its shape. */
static fn *const spl_editor[] = {spl_editor_size, spl_editor_attach, spl_editor_mouse, spl_editor_frame, spl_editor_trace, spl_editor_wheel, spl_editor_pointer};

/* clap.latency */
static fn *const spl_latency[] = {spl_latency_get};

/* clap.render: has_hard_realtime_requirement, set */
static fn *const spl_render[] = {spl_render_hard_rt, spl_render_set};

/* The factory, extended with everything a new instance needs. Blood reads the extra fields. */
typedef struct {
    fn *get_plugin_count, *get_plugin_descriptor, *create_plugin;
    const descriptor_t *desc;
    plugin_t tmpl;
    const void *ext[9]; /* audio ports, note ports, params, state, patch, gui, editor, latency, render */
    char path[1024];    /* where the host loaded the plugin from, set by init */
} spl_factory_t;

static spl_factory_t spl_factory = {
    spl_factory_count, spl_factory_desc, spl_create_plugin,
    &spl_descriptor,
    {&spl_descriptor, 0, spl_plugin_init, spl_plugin_destroy, spl_plugin_activate, spl_plugin_deactivate,
     spl_plugin_start, spl_plugin_stop, spl_plugin_reset, spl_plugin_process, spl_plugin_extension,
     spl_plugin_main_thread},
    {spl_audio_ports, spl_note_ports, spl_params, spl_state, spl_patch, spl_gui, spl_editor, spl_latency, spl_render},
    {0}};

static _Bool spl_entry_init(const char *path) {
    unsigned i = 0;
    for (; path && path[i] && i < sizeof spl_factory.path - 1; i++) spl_factory.path[i] = path[i];
    spl_factory.path[i] = 0;
    return 1;
}
static void spl_entry_deinit(void) {}
static const void *spl_entry_factory(const char *id) {
    const char *want = "clap.plugin-factory";
    while (*id && *id == *want) { id++; want++; }
    return *id == *want ? &spl_factory : 0;
}

typedef struct {
    version_t clap_version;
    _Bool (*init)(const char *path);
    void (*deinit)(void);
    const void *(*get_factory)(const char *id);
} entry_t;

__attribute__((visibility("default"))) const entry_t clap_entry = {SPL_CLAP_VERSION, spl_entry_init, spl_entry_deinit, spl_entry_factory};
