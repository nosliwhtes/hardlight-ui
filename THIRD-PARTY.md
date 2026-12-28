# Dependencies, credit and rights

## Distribution

- [Hardlight UI](https://github.com/nosliwhtes/hardlight-ui) and the original Studio, interaction models, field notes, generated drawings, synthesis code, templates and tests: [MIT](LICENSE). The retained atlas and reference articles come from Hardlight UI v0.2.0. The original release remains independently runnable at [`2254efe`](https://github.com/nosliwhtes/hardlight-ui/tree/2254efe3ba6df2fa5962cd8ed352b5fad80306d4).
- [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25), compiler and linked runtime: MIT, copyright Anomaly. See [BLOOD-LICENSE](BLOOD-LICENSE). The HTML carries notices for Hardlight and Blood. The archives do not include a compiler, browser, font, audio recording or operating-system library.
- [Open UI by 21ar](https://github.com/21ar/open-ui/tree/9cb21bdeb84792eefdb07a08a99145890113c048), revision `9cb21bdeb84792eefdb07a08a99145890113c048`, supplied research leads. Hardlight gives credit by stable reference code, app identity and pinned guide link. `data/evidence.json` contains independently written observations, proposed adaptations, counterpoints and short search cues. Read the [study boundaries](docs/fieldwork.md). The inspected upstream tree supplied no blanket reuse grant. No right to redistribute its repository follows from public access. Hardlight’s MIT license does not cover the upstream material, referenced brands or third-party products.
- The source and portable distributions exclude the upstream catalog, private projection, recordings, stills, contact sheets, guide prose, prompts, website code and snippets. Never assume a public screenshot, AI instruction or code example carries permission for reuse. Product names identify examples; no endorsement implied.

## Platform boundaries

| Path | What Blood does | Other software required |
| --- | --- | --- |
| `bin/hardlight` | Parses CLI/JSON, interprets intent, ranks evidence, plans, replays, critiques, reads the project, compares paint and navigation, speaks JSON-RPC | Linux x86-64 with glibc, libm, loader and `/proc/self/exe`; macOS arm64 with libSystem and `argv0` resolution. No Python interpreter for this executable. |
| Classic Hermes plugin | Runs the same native engine in `bin/libhardlight.so` or `bin/libhardlight.dylib` | Hermes Python registration and `ctypes`; the Python transport adapts JSON and manages buffers. No second decision implementation. |
| Python CLI or wheel | Calls the shared library | CPython 3.10+ on Linux x86-64 or macOS arm64. The separate wheel frontend uses `wheel`; it does not install a Hermes plugin. |
| Optional capture | Validates HTTP policy, classifies the observations and calculates contrast | Python Playwright, URL and filesystem checks, Chromium lifecycle, atomic report writes and DOM measurement in JavaScript. Requires an existing sandbox-capable browser. |
| Studio | Computes designs, counterexamples, the transfer drill, mixer states and PCM; generates the coastal vector drawing and single-file bundle | System fonts, HTML/CSS, JavaScript for browser bindings and WebAssembly. Web Audio supplies playback. No microphone. |
| Build and verification | Blood source, native trials, offline metadata compiler and measurement programs | GNU Make/Bash, Clang, optional `wasm-ld` and `wheel`; tests also use Git, `jq`, Python, pytest, Ruff, Playwright, the real Hermes and MCP hosts, GNU time and Blood Anything. The local WebAssembly linker came from a Rust toolchain. Blood Anything provides external differential verification. Neither tool supplies the design engine. |

The Linux binaries link to the system `libc.so.6` and `libm.so.6`; the build machine ran glibc 2.39. The macOS binaries link to libSystem. Rebuild locally against a compatible toolchain instead of assuming support for older glibc, musl, other CPU architectures or operating systems. Python package markers retain the Playwright dependency contract across Linux, macOS and Windows; the native engine targets Linux x86-64 with glibc or macOS arm64.

Installation tools can contact their configured package sources. Runtime offline operation does not imply that a fresh machine already has every build or test dependency. The optional [private index](docs/fieldwork.md) uses local metadata only. The CI definition describes a hosted build, not proof of an upstream run.
