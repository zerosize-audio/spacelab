/* SpaceLab: the one non-Blood file.
 *
 * Blood 0.0.19 can export functions but not data symbols, and CLAP finds a plugin through the
 * exported data symbol `clap_entry` and through constant tables of function pointers. This file
 * holds those tables and nothing else: every function they point at is written in Blood
 * (src/plugin.blood). The only logic here is get_factory's string compare, because only C can
 * take the address of the factory table. Remove this file when Blood can export data.
 */
#include <clap/clap.h>
#include <string.h>

/* Blood exports (see src/plugin.blood). Declared with CLAP's pointer types; the Blood side
 * receives the same addresses as its own @repr(C) records. */
extern uint32_t spl_factory_count(const clap_plugin_factory_t *);
extern const clap_plugin_descriptor_t *spl_factory_desc(const clap_plugin_factory_t *, uint32_t);
extern const clap_plugin_t *spl_create_plugin(const clap_plugin_factory_t *, const clap_host_t *, const char *);
extern bool spl_plugin_init(const clap_plugin_t *);
extern void spl_plugin_destroy(const clap_plugin_t *);
extern bool spl_plugin_activate(const clap_plugin_t *, double, uint32_t, uint32_t);
extern void spl_plugin_deactivate(const clap_plugin_t *);
extern bool spl_plugin_start(const clap_plugin_t *);
extern void spl_plugin_stop(const clap_plugin_t *);
extern void spl_plugin_reset(const clap_plugin_t *);
extern clap_process_status spl_plugin_process(const clap_plugin_t *, const clap_process_t *);
extern const void *spl_plugin_extension(const clap_plugin_t *, const char *);
extern void spl_plugin_main_thread(const clap_plugin_t *);
extern uint32_t spl_audio_ports_count(const clap_plugin_t *, bool);
extern bool spl_audio_ports_get(const clap_plugin_t *, uint32_t, bool, clap_audio_port_info_t *);
extern uint32_t spl_note_ports_count(const clap_plugin_t *, bool);
extern bool spl_note_ports_get(const clap_plugin_t *, uint32_t, bool, clap_note_port_info_t *);
extern uint32_t spl_params_count(const clap_plugin_t *);
extern bool spl_params_info(const clap_plugin_t *, uint32_t, clap_param_info_t *);
extern bool spl_params_value(const clap_plugin_t *, clap_id, double *);
extern bool spl_params_to_text(const clap_plugin_t *, clap_id, double, char *, uint32_t);
extern bool spl_params_from_text(const clap_plugin_t *, clap_id, const char *, double *);
extern void spl_params_flush(const clap_plugin_t *, const clap_input_events_t *, const clap_output_events_t *);
extern bool spl_state_save(const clap_plugin_t *, const clap_ostream_t *);
extern bool spl_state_load(const clap_plugin_t *, const clap_istream_t *);
extern bool spl_patch_connect(const clap_plugin_t *, uint32_t, uint32_t);
extern bool spl_patch_disconnect(const clap_plugin_t *, uint32_t, uint32_t);
extern bool spl_patch_clear(const clap_plugin_t *);
extern void spl_patch_flush(const clap_plugin_t *);
extern uint32_t spl_patch_count(const clap_plugin_t *);

static const char *const spl_features[] = {
    CLAP_PLUGIN_FEATURE_INSTRUMENT, CLAP_PLUGIN_FEATURE_SYNTHESIZER, CLAP_PLUGIN_FEATURE_STEREO, NULL};

static const clap_plugin_descriptor_t spl_descriptor = {
    .clap_version = CLAP_VERSION_INIT,
    .id = "audio.zerosize.spacelab",
    .name = "SpaceLab",
    .vendor = "Zerosize Audio",
    .url = "https://zerosize.dev",
    .manual_url = "",
    .support_url = "",
    .version = "0.1.0",
    .description = "Patchable modular synthesizer",
    .features = spl_features,
};

static const clap_plugin_audio_ports_t spl_audio_ports = {spl_audio_ports_count, spl_audio_ports_get};
static const clap_plugin_note_ports_t spl_note_ports = {spl_note_ports_count, spl_note_ports_get};
static const clap_plugin_params_t spl_params = {
    spl_params_count, spl_params_info, spl_params_value, spl_params_to_text, spl_params_from_text, spl_params_flush};
static const clap_plugin_state_t spl_state = {spl_state_save, spl_state_load};

/* SpaceLab's own extension for editing cables: "spacelab.patch/1". */
typedef struct {
    bool (*connect)(const clap_plugin_t *, uint32_t output, uint32_t input);
    bool (*disconnect)(const clap_plugin_t *, uint32_t output, uint32_t input);
    bool (*clear)(const clap_plugin_t *);
    uint32_t (*count)(const clap_plugin_t *);
    void (*flush)(const clap_plugin_t *); /* only while audio is stopped */
} spl_patch_ext_t;
static const spl_patch_ext_t spl_patch = {spl_patch_connect, spl_patch_disconnect, spl_patch_clear, spl_patch_count, spl_patch_flush};

/* The factory, extended with everything a new instance needs. Blood reads the extra fields. */
typedef struct {
    clap_plugin_factory_t factory;
    const clap_plugin_descriptor_t *desc;
    clap_plugin_t tmpl;
    const void *ext[5]; /* audio ports, note ports, params, state, patch */
} spl_factory_t;

static const spl_factory_t spl_factory = {
    .factory = {spl_factory_count, spl_factory_desc, spl_create_plugin},
    .desc = &spl_descriptor,
    .tmpl = {
        .desc = &spl_descriptor,
        .plugin_data = NULL,
        .init = spl_plugin_init,
        .destroy = spl_plugin_destroy,
        .activate = spl_plugin_activate,
        .deactivate = spl_plugin_deactivate,
        .start_processing = spl_plugin_start,
        .stop_processing = spl_plugin_stop,
        .reset = spl_plugin_reset,
        .process = spl_plugin_process,
        .get_extension = spl_plugin_extension,
        .on_main_thread = spl_plugin_main_thread,
    },
    .ext = {&spl_audio_ports, &spl_note_ports, &spl_params, &spl_state, &spl_patch},
};

static bool spl_entry_init(const char *path) { (void)path; return true; }
static void spl_entry_deinit(void) {}
static const void *spl_entry_factory(const char *id) {
    return strcmp(id, CLAP_PLUGIN_FACTORY_ID) == 0 ? &spl_factory : NULL;
}

CLAP_EXPORT const clap_plugin_entry_t clap_entry = {
    .clap_version = CLAP_VERSION_INIT,
    .init = spl_entry_init,
    .deinit = spl_entry_deinit,
    .get_factory = spl_entry_factory,
};
