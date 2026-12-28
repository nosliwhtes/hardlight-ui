# Install, upgrade and roll back

**Hardlight UI 0.3.0 · Linux x86-64 with glibc or macOS arm64.** Start with the standalone Studio. Nothing in this package installs itself, enables tools, downloads a model or changes a Hermes profile.

## 1. Pick a starting point

| Goal | Action |
| --- | --- |
| Try the product | Open `Hardlight-Studio.html` in a modern browser with JavaScript and WebAssembly. Web Audio enables optional sound. No installer or network. |
| Run the CLI immediately | Verify the Linux ZIP against the separately delivered `SHA256SUMS`, extract into a fresh folder, then enter `hardlight-ui/`. Keep `bin/`, `data/` and `references/` together. |
| Use Hermes | Review the source checkout. Install that exact revision **disabled** in a separate profile, build locally, then enable there. See §3. |
| Use another coding agent | Point its local stdio transport at `bin/hardlight mcp`. No Hermes account or service required. See §4. |
| Use Python imports | Install the optional wheel into a dedicated environment. The wheel does not register a plugin. See §5. |

Verify the relevant line in `SHA256SUMS` before extracting. If you downloaded all the listed files together, run `sha256sum --strict -c SHA256SUMS` from that directory. On macOS use `shasum -a 256 -c SHA256SUMS`. A digest checks consistency, not publisher identity. For an unfamiliar binary, prefer a build from reviewed source. Never accept unexpected executable files or skip a host warning.

The standalone text skill supports cross-platform reading. The native plugin targets Linux x86-64 with glibc or macOS arm64. The Python wheel, MCP, plugin, CLI and skill now report `0.3.0`. Check for `channel: stable` in the CLI, then verify the full commit and download digest. The earlier candidates shared the numeric plugin version.

From the extracted Linux archive:

```sh
cd hardlight-ui
sha256sum --strict -c PAYLOAD.sha256
bin/hardlight --version
bin/hardlight rehearse 'Help me pick a sound for tonight.' --cue
bin/hardlight review --input examples/rehearsals/rejected.json
```

Look for `0.3.0`, `stable`, `Blood`, then a `listen` hypothesis and a `revise` verdict. For a successful command, check `ok` as well as the actual result. The JSON CLI uses exit 1 for rejected requests. The `mcp` transport has its own framing and usage errors.

## 2. Build from source

Use a clean, trusted, writable tree in a **new** directory. Do not build inside a live plugin installation. Clone the tagged source and compare `HEAD` to the commit on the [release page](https://github.com/nosliwhtes/hardlight-ui/releases/tag/v0.3.0). Do not use an unverified moving branch for an upgrade.

```sh
git clone --branch v0.3.0 --single-branch https://github.com/nosliwhtes/hardlight-ui.git reviewed
git -C reviewed rev-parse HEAD
```

Requirements: Linux x86-64 with glibc or macOS arm64, Clang and a working native linker, GNU Make/Bash, Git and [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25). The macOS compiler archive carries SHA-256 `d480f13c805a11a829297fd5dcc9cb0cef71fbcbbacae87725dd3edaabdbe566`. Verify the compiler version. No automatic toolchain installation. Keep `BLOOD_DB` unset. Choose a private cache **outside the checkout**. If an enclosing Git repository would absorb a loose extraction, use the standalone checkout instead.

```sh
cd reviewed
unset BLOOD_DB
export BLOOD_OFFLINE=1 BLOOD_TOOLCHAIN_AUTO=0
export BLOOD_CACHE_DIR="$(mktemp -d ../hardlight-cache.XXXXXXXX)"
export BLOOD_CACHE_DIR="$(realpath "$BLOOD_CACHE_DIR")"
blood --version
make native check
bin/hardlight --version
```

On macOS arm64, use the macOS compiler archive and the same offline build. The Makefile selects `libhardlight.dylib` and rejects other architectures.

```sh
cd reviewed
unset BLOOD_DB
export BLOOD_OFFLINE=1 BLOOD_TOOLCHAIN_AUTO=0
export BLOOD_CACHE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/hardlight-build.XXXXXXXX")"
export BLOOD_CACHE_DIR="$(realpath "$BLOOD_CACHE_DIR")"
blood --version
make native check test wheel PYTHON=/opt/homebrew/bin/python3
bin/hardlight --version
```

Only Studio needs `wasm-ld`. If the linker does not sit on your path, set `BLOOD_WASM_LD` to its verified absolute executable. An installed Rust toolchain may provide it under `lib/rustlib/x86_64-unknown-linux-gnu/bin/gcc-ld/wasm-ld` on Linux. Studio builds stay Linux-only in this release.

```sh
make studio studio-check
# Open examples/studio.html directly.
```

`make test PYTHON=/path/to/test/python` needs pytest 9 and packaging. To exercise Chrome, the MCP SDK, the real Hermes manager, or reproduce timings, follow [verification](docs/verification.md). To enable optional, privately held Open UI metadata, see [fieldwork](docs/fieldwork.md). Nothing else needs that index.

## 3. Hermes: install from reviewed source

The catalog name and plugin ID remain `hardlight-ui`. A GitHub release does not change the Hermes Market pin. Check `hermes plugins info hardlight-ui` and compare the exact commit before upgrading. Hermes needs its own prepared environment. A new machine may request dependency preparation. If it lacks approved software or reports a block, stop and resolve the host requirement rather than forcing installation.

Use an approved **disposable** Hermes profile with no existing Hardlight entry. Confirm the effective home and stop if it points to a working profile. The commands below assume a verified Git checkout at `$PWD/reviewed` and `HERMES_HOME` already pointing at that disposable profile. Run from its parent directory.

```sh
: "${HERMES_HOME:?Select a disposable Hermes profile first}"
SRC="$(realpath reviewed)"
PIN="$(git -C "$SRC" rev-parse HEAD)"
hermes config path
hermes plugins validate "$SRC" --json
# Check the full revision against your trusted receipt. Require a safe source scan.
hermes plugins install "file://$SRC" --ref "$PIN" --no-enable
DEST="$HERMES_HOME/plugins/hardlight-ui"
test "$(git -C "$DEST" rev-parse HEAD)" = "$PIN"
hermes plugins validate "$DEST" --json
unset BLOOD_DB
export BLOOD_CACHE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/hardlight-build.XXXXXXXX")"
make -C "$DEST" native
"$DEST/bin/hardlight" rehearse 'Show a refund status without sending money.' --cue
hermes plugins doctor hardlight-ui --ci
```

An explicit `file://` URL produces a local/custom-source notice. Check the path, pin, provenance and all findings. A compiled directory can trigger a binary caution for `libhardlight.so`; the reviewed **source** contains no such file. Do not override any caution or block. A registration-only validation cannot prove a native call. Missing libraries return a structured error; no automatic build or fallback runs.

Only after reviewing the above outputs and obtaining approval for the intended target:

```sh
hermes plugins enable hardlight-ui --no-allow-tool-override
```

Open a fresh session in that profile. Verify the skill `hardlight-ui:frontend-design`, all five tools, a rehearsal and a malformed contrast call. Expect `listen` for the Soundings prompt and `ok: false` for `pairs: []`. Some command routers do not expose `/hardlight`. Use the tools directly in that case. A running process can cache the old library, command handlers and prompt. Do not hot-swap a shared object in a running host.

### Recovery checks

A missing or altered `data/tools.json` must stop registration before the first tool, skill, command or prompt. The native MCP process exits with code 2 before advertising any tools. Restore the **entire matching, reviewed tree**, verify its checksums and use a fresh process. Do not edit the declarations or disable verification. A library error after registration needs a matching local build. Never reuse an older shared library merely because it loads.

For browser checks, keep the absolute temporary directory short and private. On Linux a long `TMPDIR` can exceed Chromium’s UNIX socket limit before it opens the page. Pick a short directory inside your disposable test area and rerun without changing browser security flags. Some ZIP extractors discard Unix execute bits. Prefer `unzip` on Linux; compare both the digest and the `755` mode of `bin/hardlight` against the release manifest.

## 4. Local MCP

Use an absolute command and an argument vector, not an interpolated shell string. Replace the example path. Do not add a server entry if the same agent already loads the native plugin.

```json
{"mcpServers":{"hardlight":{"command":"/absolute/path/to/hardlight-ui/bin/hardlight","args":["mcp"]}}}
```

The default exposes reference, direction, contrast and navigation. For an approved project only, add `"--root", "/absolute/path/to/project"` to `args`. Then `hardlight_inspect` accepts `root: "."` or a plain relative descendant. The command opens no port. Closing stdin ends the process.

## 5. Python binding

Use a new environment running Python 3.10 or later on Linux x86-64. From the directory containing the wheel:

```sh
python3 -m venv hardlight-env
hardlight-env/bin/python -m pip install --no-index ./hardlight_ui-0.3.0-py3-none-linux_x86_64.whl
hardlight-env/bin/hardlight query swipe picker --app Bevel
```

From reviewed source, `make wheel PYTHON=/path/to/python` uses `wheel>=0.48,<1`. The dedicated PEP 517 frontend lives in `bindings/`; run `python -m build --no-isolation --wheel bindings` after `make native` with the build requirements present. Do not install the plugin root with `pip install -e .`. Separating the wheel builder avoids adding a package-build step to the Hermes dependency graph. For optional browser capture use a dedicated, approved environment with Playwright and a locally installed supported Chromium. No CLI or embedded plugin downloads the browser.

## 6. Upgrade and rollback

1. Record the original profile, `hermes plugins info hardlight-ui` where available, installer source, exact commit, enablement, local changes, file modes and dependency selection. Preserve a separate, private backup and a working copy of the prior environment. Never copy secrets into a report. The reference for this comparison uses [`2254efe3ba6df2fa5962cd8ed352b5fad80306d4`](https://github.com/nosliwhtes/hardlight-ui/commit/2254efe3ba6df2fa5962cd8ed352b5fad80306d4). Your actual previous pin takes precedence.
2. Run the release side by side in a disposable profile. Compare the same brief and one failed action. Check the new library digest and the real tools. A dirty checkout or unexplained change stops the update. Rebuild after **every** source change in a fresh checkout. A retained untracked `bin/` may otherwise load an old library.
3. Treat a switch of working profiles or an in-place replacement as a separate deployment decision. Hardlight performs neither. After authorization, follow the host's normal admission, scan, dependency consent and refresh procedure. Never place two copies of the same plugin in one profile.
4. **Side-by-side rollback:** stop using the test profile. In that profile only, run `hermes plugins disable hardlight-ui`. Verify a fresh session no longer offers its command or tools. Return to the untouched original profile; check its recorded pin, enablement and normal tool calls. A v0.2.0 installation does not need Blood.
5. **If an approved replacement already happened:** quiesce that isolated target, preserve post-update work, and restore its complete known-good backup with the original dependency selection through the supported host process. Alternatively, install the exact prior reviewed source into a fresh profile, disabled first. Check the previous version and dispatch before switching back. Do not overwrite unknown files or remove the backup just because a command returned zero.

For the standalone CLI, point the caller back to the prior verified directory. For MCP, close the test process and select the previous command. For the wheel, return to the prior environment. Hardlight keeps no project database to migrate.