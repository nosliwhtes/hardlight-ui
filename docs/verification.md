# Verification notebook · 0.3.0

**What changed:** a local process can now propose and challenge a concrete interaction without loading a Python design engine. In the measured Hermes host, registration and first dispatch still cost far more than a warm lookup. Do not extrapolate CLI gains to the whole agent.

## Protocol and control

Frozen [v0.2.0](https://github.com/nosliwhtes/hardlight-ui/tree/2254efe3ba6df2fa5962cd8ed352b5fad80306d4) supplied the original. A 68-file inventory protected the control. An independent Python oracle imported that tree only. The release keeps all original `tests/` files unchanged. [Measured inputs](evidence/tested-inputs.sha256) identify the source and compiled runtime used for the final measurements. For a local replay, build in a new checkout with an empty compiler cache. Incremental builds can change output hashes even with unchanged source.

Run: 2026-12-28, Linux x86-64, AMD Ryzen 9 9950X3D, glibc 2.39, Blood 0.0.25, Clang 18.1.3, Python 3.14.9 for the control and Hermes. A second run on macOS arm64 with Blood 0.0.25, Clang and Python 3.14.6 built the native CLI and dylib, passed 246 tests with 21 skipped, and installed the macOS wheel in a clean virtual environment. The local installed Hermes distribution metadata reported 1.0.6; the clean host source at `064c0c9df2d1df27a813b5978bcd11fd757dcb2d` reported 1.1.0 through its CLI. The schema floor `>=0.21.0` follows the published version; this run did not exercise every intermediate version. Browser checks used Python 3.11.16, pytest 9.1.1, Playwright 1.64.0 and Chrome 158.0.8127.36.

## Fresh processes

Each cell gives **median (minimum–maximum)**. GNU time measured peak resident memory of the child. Blood measured monotonic wall time around the same GNU time wrapper, including spawn, argument parsing, output capture and exit. Each pair alternated order. One warm-up pair preceded 15 measured pairs per workload. File caches stayed warm. No privileged eviction, no physical cold boot, no model call. The executable comparison includes Python startup on the control side. Both implementations received the same command arguments, synthetic data and user environment. Help measures entry and rendering only; text differs. Other rows required the expected exit, a matching `ok` value and equal parsed JSON every time.

| Workload | v0.2 ms | Blood ms | v0.2 peak MiB | Blood peak MiB |
| --- | ---: | ---: | ---: | ---: |
| Help / process startup | 31.789 (27.167–36.210) | 0.569 (0.477–1.338) | 16.85 (16.29–17.15) | 2.84 (2.45–2.95) |
| Motion article | 30.390 (27.396–38.892) | 0.809 (0.676–3.523) | 17.08 (16.14–17.66) | 3.21 (2.40–3.27) |
| Style index | 31.625 (27.531–36.237) | 0.840 (0.685–1.369) | 17.14 (16.05–17.65) | 3.20 (2.98–3.27) |
| Quiet craft style | 30.353 (27.406–34.144) | 0.797 (0.665–1.482) | 17.09 (16.24–17.66) | 3.21 (2.93–3.26) |
| Incident desk, legacy | 29.603 (27.389–32.456) | 0.820 (0.683–1.194) | 17.34 (16.83–17.63) | 3.13 (2.63–3.23) |
| Four original example files | 32.657 (29.633–34.107) | 0.702 (0.606–0.958) | 17.06 (16.58–17.41) | 2.94 (2.68–3.14) |
| Unknown style, exit 1 | 30.560 (27.872–36.296) | 0.725 (0.618–1.152) | 17.00 (16.23–17.66) | 3.19 (2.97–3.28) |

[All fresh-process samples](evidence/fresh.jsonl) · [Blood driver](../validation/measure/measure.blood)

## Inside Hermes

Eleven separate managers per version, one process per manager, alternating order. Each measured a first call followed by 35 repeated dispatches per input. The driver required identical raw responses within each series, rejected bad inputs and unloaded the tools. It compared canonical JSON for eight common calls across versions before timing. Both control and candidate produced SHA-256 `bb67a4696bb75a50ec0c5f324dfa4eef92499c961659b33aa2a0fa591b442f5a` for that normalized set. This probe isolates the real registry and does not include inference, network service or fresh-session prompt costs.

| Complete process / host phase | v0.2 | Blood plugin |
| --- | ---: | ---: |
| Registration, ms | 100.78 (95.79–103.97) | 96.14 (90.66–112.98) |
| First dispatch: motion, ms | 303.30 (295.15–318.86) | 301.38 (293.40–337.86) |
| Peak RSS through common calls, MiB | 72.98 (72.45–74.15) | 74.12 (73.22–75.07) |

**Tradeoff:** a fresh CLI process and a full agent response measure different work. The first dispatch includes lazy host and library initialization. Registration excludes that dispatch. RSS covers the complete process at the same point, not just the library. These samples do not establish a faster first agent response.

Warm cells below show median (min–max) of the 11 per-manager averages, in **microseconds per dispatch**. `inspect` uses four original example files, not an arbitrary repository. Only the last four rows use new operations; do not treat missing baselines as zero.

| Registry operation | v0.2 µs | Blood plugin µs |
| --- | ---: | ---: |
| `motion` | 128.19 (126.73–142.59) | 74.17 (71.35–84.76) |
| `styles` | 122.36 (118.20–124.69) | 92.57 (90.69–95.14) |
| `style` | 118.59 (116.02–122.89) | 98.65 (97.40–104.00) |
| `direction` | 409.69 (400.75–413.31) | 214.04 (211.26–224.41) |
| `inspect` | 3048.83 (3026.10–3173.45) | 70.90 (68.76–80.67) |
| `contrast` | 11.94 (11.76–13.51) | 10.89 (10.78–18.06) |
| `navigation` | 13.32 (13.02–14.54) | 11.25 (11.12–15.84) |
| `invalid` | 111.80 (110.63–117.07) | 64.75 (60.99–86.90) |
| `discovery` | No equivalent | 140.02 (136.98–161.35) |
| `cue` | No equivalent | 361.59 (354.94–373.62) |
| `guarded` | No equivalent | 419.94 (408.87–516.95) |
| `review` | No equivalent | 349.34 (341.95–390.29) |

[Host samples, first calls, byte counts and repetitions](evidence/host.jsonl)

## Cost of the optional local catalog

A separate follow-up repeated identical candidate calls seven times per configuration, alternating the order. Each new host performed a first call and 35 repeats per workload. The table shows the median (minimum–maximum) of per-host averages in **milliseconds**. Both trees used the same core, library, tools and 120 authored notes. Only the extended tree supplied the separately authorized private projection. Results describe different lookup scopes, not a same-work speedup. No third-party metadata or recordings appear in the [raw timing rows](evidence/index-scope.jsonl).

| Request | Curated | With 2,978 local records |
| --- | ---: | ---: |
| Swipe picker search | 0.137 (0.137–0.166) | 1.946 (1.908–2.482) |
| Short audio brief | 0.367 (0.356–0.383) | 1.598 (1.552–1.646) |
| Guarded request plan | 0.423 (0.413–0.478) | 3.227 (3.175–3.745) |
| Review a timeout trace | 0.347 (0.341–0.391) | 2.833 (2.752–2.966) |

The engine reads and validates the local index on each call. The full-process peak RSS medians reached 73.66 (73.36–74.92) MiB for the curated scope and 76.11 (75.73–77.21) MiB for the extended scope. No search process stays resident.

## Correctness and failure behavior

- The original browser-enabled suite passed 163 tests and 91 subtests. Its one opt-in native case passed separately. The expanded release suite passed 308 tests and 91 subtests with the native test selected separately. The native run exercised all five tools, the skill, a command, an optional discovery section, negative dispatch and clean unload. Separate test selections and subtests do not count as additional products or users.
- Blood check and lint passed. The native engine passed 61 tests in release, guard, AddressSanitizer and UndefinedBehaviorSanitizer configurations. The default Clang lacked the sanitizer runtime, so the latter two used the installed Clang 21 compiler-rt. These configurations exercise the same tests. The Studio source selection passed 12 tests, the illustration/HTML packer one and the measurement tools two. Some shared tests overlap. No formal verification or race-freedom claim.
- [Blood Anything receipt](evidence/parity.json): 122/122 replays, 16/16 generated additional comparisons. Separate local runs of `blood-anything fuzz parity --iterations 200 --seed 42` matched 200/200 fresh inputs. The canary accepted 122 genuine answers and rejected 122 changed outputs and 122 changed exit codes. The four stateless comparison functions covered reference, direction, contrast and navigation. The oracle returns a string sentinel for invalid envelopes, not a nonzero process status. Its source digest covers the harness; use the additional input manifest for the integrated engine.
- [Actual executable replay](evidence/wire.json): 85 real JSON responses matched original compact JSON bytes plus the CLI newline, including 47 successful results and 38 errors. Another 37 malformed envelopes produced explicit JSON errors instead of the harness sentinel. This test also checked stdout, empty stderr, timeouts and exits. Host inspections, format-specific direct input validation and browser behavior have separate checks; no universal byte-equivalence claim.
- [MCP SDK matrix](evidence/mcp.jsonl): four real client configurations on `2025-11-25` and `2026-07-28`, with and without an inspection grant. All 18 positive calls, negative controls and pings completed. Older advertised versions did not receive the same SDK matrix. Tests also cover traversal, symlinks, malformed frames, missing resources, oversize messages and recovery.
- The 35 Studio browser cases run in offline browser contexts. They include ten viewport widths, reduced motion, forced colors, 200% text, keyboard and touch emulation, held-pointer cancellation, denied audio, replay selection, Back, reload and a fee change. They compare 13 full brief results with the CLI. The 32 [explicit atlas color pairs](evidence/atlas-contrast.json) passed their supplied thresholds. These tests do not measure user comprehension or replace assistive-technology or physical-device checks.

### Release corrections

The original registration code could expose a command and a prompt with no tools after an interrupted metadata copy left a valid, empty JSON array. Dropping or duplicating one row yielded just four tools. We reproduced all three outcomes using the real loader in an isolated profile. Hardlight now verifies the reviewed declaration before registration, including on module reuse. The optional native MCP pipe also refuses damaged declarations before advertising tools. [The 18 added tests](../validation/test_registration_integrity.py) include restoration, partial lists, module reuse, ordinary malformed input, symlinks and a non-regular file. The original tests remain unchanged.

The stable build also emits `id: null` for uncorrelated JSON-RPC errors. A real Python MCP SDK rejected the missing ID in RC2 and accepted the corrected error. Numeric zero and string identifiers retained their values. A valid notification produced no response.

The optional capture adapter retries one precise Chromium error, `Page.captureScreenshot: Unable to capture screenshot`, after a new animation frame on the same page. Both attempts share five seconds. Four controlled Chrome cases cover recovery with real PNGs, persistent failure, an unrelated error and navigation. The two initial RC2 hosted failures omitted detailed reports; no common cause claimed. The optional capture command still requires a trusted local target.

[Read the interaction log](evidence/interaction.jsonl): an independent browser driver activated ten visible controls on the transfer drill by tap at 320 px and keyboard at 1,440 px. It mapped visible headings and counters, not engine forecasts, to a trace. The native reviewer returned `partial` on both runs. Substituting only the displayed competing count for the guarded count changed both results to `revise` at the eighth action, the blind retry. The UI simulates all attempts. The check proves no real payment, settlement or network behavior.

## Design quality: decision usefulness, not a beauty score

The [rubric](../validation/RUBRIC.md) and [28 development briefs](../validation/briefs.json) define a transparent, **seen** development set. A separate contributor wrote the briefs before implementation. The engine author saw them during revision. The checks measure task selection, motion policy and usable decision fields, not human preference. The unchanged v0.2 worksheet never promised to automate these decisions.

| Check | Result |
| --- | --- |
| v0.3 legacy worksheet versus original on identical input | 28/28 JSON values equal |
| Selected job family against the rubric mapping | 28/28, spanning 15 returned labels |
| Motion category where the rubric chose one | 26/26; two `depends` cases excluded |
| Concrete anchor, commitment, cancellation, keyboard path, alternative and downside | Original 0/28; rehearsal 27/28 |
| Two linked notes with adaptations and a separating model trace | 27/28; the remaining brief asks for clarification |
| Compact serialized bytes across the set | Original 472,697; implementation brief 136,837; cue 45,476 |

The cue reduces serialized output by 90.38% on these inputs. It also omits detail. This comparison does not count model tokens, API cost or note usefulness. Three prompts surface questions, including one that defers design completely. The evaluator does not automatically grade every free-text `must` clause. See [raw rows](evidence/design.jsonl), [evaluation source](../validation/measure/score.blood) and the [two actual control comparisons](cases.md).

### Where the first version failed

The most concerning miss put a celebratory flourish ahead of sending money. A pre-repair **Blood prototype**, not v0.2, satisfied only 15 of 32 adjacent wordings. A revised consequence check, negation scope and object-specific controls reached 32/32 on that same development set. [Per-case before and after](evidence/adjacent-diff.json)

A later probe found a subtler contradiction: the engine described a temporary note correctly, then forecast a server acknowledgment. The new draft lifecycle keeps edits through interruptions, emits no request and clears at reload. A further compound request, “Keep a handoff note while I compare other orders,” still selected comparison. The final resolver weighs the main action separately from secondary activity without relaxing financial or destructive gates. [Before](evidence/temporary-before.json) · [After](evidence/temporary-after.json) · [Counterexamples](../engine/goal_tests.blood)

The remaining weakness: short or multi-intent English can still yield a wrong primary job. Repeat the request with a named actor, the first task and the permissible change. Never use this model to authorize a real operation. A [human evaluation protocol](design-evaluation.md) covers the questions these checks cannot decide.

## Reproduce

Use the [build instructions](../INSTALL.md) and an isolated HOME. The repository includes the synthetic fixtures, raw timing series and Blood measurement programs. The host timings and differential comparison used a separate local test harness, not a runtime dependency. The legacy contrast calculation follows CPython 3.12+ compensated summation; earlier versions can differ in the last digits. The tested threshold verdict did not change.

```sh
make native check studio studio-check bench-tools
python3 -m ruff check hardlight bindings validation tests __init__.py
HARDLIGHT_BROWSER_TESTS=1 HARDLIGHT_CHROME=/absolute/path/to/chrome python3 -m pytest -p no:cacheprovider -q -m 'not native' tests validation
# Use the matching Hermes interpreter with pytest and its checkout on PYTHONPATH.
HERMES_SOURCE=/absolute/path/to/hermes-source python3 -m pytest -p no:cacheprovider -q -m native -s tests/test_registration.py
# With a local MCP SDK supporting both protocols:
python3 validation/mcp_probe.py .
# Against a clean, independent v0.2 export. Supply absolute paths.
build/measure /absolute/path/to/python /absolute/path/to/control "$PWD"
build/score /absolute/path/to/python /absolute/path/to/control "$PWD" /absolute/path/to/new-empty-dir
```

The [source and release notes](../CHANGELOG.md) describe compatibility changes. The local proof does not cover publication, public attestations, hosted CI, live-profile activation, other glibc versions, Intel Macs, other operating systems, a screen-reader study or production financial behavior.
