# Contributing

SpaceLab is pre-alpha. Issues and pull requests are welcome.

- **Language.** The plugin is written in Blood. Anything else needs a reason that goes in the
  README's "Where it is not Blood" section.
- **Before a pull request.** Run `blood test`, `sh scripts/build.sh`, the test host and
  `host/check_render.py` (the README has the commands). CI runs the same on Linux and macOS.
- **Audio thread.** Nothing on the render path may allocate; `@budget(max_heap_allocs: 0)`
  tests enforce it. Changes from the editor go through the edit queue in `src/plugin.blood`.
- **Panel changes.** Edit `panel.json`, then run `python3 scripts/gen_panel.py`. Do not edit
  `src/panel_gen.blood` by hand.
- **Sources.** Module behaviour must come from published documentation. Add the source to
  `docs/module-specs.md`. Do not copy another maker's panel artwork, layouts or legends.
- **Licence.** Contributions are accepted under MIT OR Apache-2.0, the project's licence.
- **Releases.** On the Actions page, run the `build` workflow by hand and give it a tag such as
  `v0.1.0`, or push a `v*` tag. CI builds, then publishes a pre-release with what was built.
