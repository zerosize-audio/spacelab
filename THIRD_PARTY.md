# Third-party material

SpaceLab's own source is under MIT OR Apache-2.0. It contains or builds on the following.

| What | Where | Licence |
|---|---|---|
| CLAP headers 1.2.11 | `third_party/clap-include` | MIT (`third_party/clap-LICENSE`) |
| CB-SPMP oscillator (Zerosize Audio), ported in part | `src/cbspmp.blood` | MIT OR Apache-2.0 |
| EXCO filter (Zerosize Audio), ported in part | `src/exco.blood` | MIT OR Apache-2.0 |
| Inter typeface, as a glyph atlas | `assets/font.png` | SIL Open Font License 1.1 (`assets/font-LICENSE.txt`) |

Fetched at build time by `scripts/build_vst3.sh`, not stored in this repository:

| What | Licence |
|---|---|
| [clap-wrapper](https://github.com/free-audio/clap-wrapper) | MIT |
| [VST3 SDK 3.8.0](https://github.com/steinbergmedia/vst3sdk) | MIT |

VST is a registered trademark of Steinberg Media Technologies GmbH.

The panel artwork in `assets/` is original to this project and is rendered by
`tools/render_panel.py`. The module research in `docs/module-specs.md` cites only published
manuals, reviews and public documentation.
