# Verification notebook · 0.3.0 RC 1

**What changed:** a local process can now propose and challenge a concrete interaction without loading a Python design engine. In the measured Hermes host, registration and first dispatch still cost far more than a warm lookup. Do not extrapolate CLI gains to the whole agent.

## Protocol and control

Frozen [v0.2.0](https://github.com/nosliwhtes/hardlight-ui/tree/2254efe3ba6df2fa5962cd8ed352b5fad80306d4) supplied the original. A 68-file inventory protected the control. An independent Python oracle imported that tree only. The candidate and its tests keep all original `tests/` files unchanged. [Measured inputs](evidence/tested-inputs.sha256) identify the source and compiled runtime used for the final measurements. For a local replay, build in a new checkout with an empty compiler cache. Incremental builds can change output hashes even with unchanged source.

Run: 2026-12-28, Linux x86-64, AMD Ryzen 9 9950X3D, glibc 2.39, Blood 0.0.25, Clang 18.1.3, Python 3.14.9 for the control and Hermes. The local installed Hermes distribution metadata reported 1.0.6; the clean host source at `064c0c9df2d1df27a813b5978bcd11fd757dcb2d` reported 1.1.0 through its CLI. The schema floor `>=0.21.0` follows the published version; this run did not exercise every intermediate version. Browser checks used Python 3.11.16, pytest 9.1.1, Playwright 1.64.0 and Chrome 158.0.8127.36.

## Fresh processes

Each cell gives **median (minimum–maximum)**. GNU time measured peak resident memory of the child. Blood measured monotonic wall time around the same GNU time wrapper, including spawn, argument parsing, output capture and exit. Each pair alternated order. One warm-up pair preceded 15 measured pairs per workload. File caches stayed warm. No privileged eviction, no physical cold boot, no model call. The executable comparison includes Python startup on the control side. Both implementations received the same command arguments, synthetic data and user environment. Help measures entry and rendering only; text differs. Other rows required the expected exit, a matching `ok` value and equal parsed JSON every time.

| Workload | v0.2 ms | Blood ms | v0.2 peak MiB | Blood peak MiB |
| --- | ---: | ---: | ---: | ---: |
| Help / process startup | 28.919 (26.527–30.281) | 0.532 (0.419–0.637) | 16.79 (16.23–17.30) | 2.81 (2.71–2.99) |
| Motion article | 28.374 (26.222–30.184) | 0.634 (0.551–0.879) | 16.95 (16.33–17.52) | 3.21 (3.00–3.32) |
| Style index | 27.927 (25.720–30.268) | 0.684 (0.618–0.876) | 16.80 (16.16–17.30) | 3.03 (2.71–3.29) |
| Quiet craft style | 28.124 (26.100–29.197) | 0.702 (0.576–0.948) | 16.99 (16.22–17.60) | 3.05 (3.01–3.34) |
| Incident desk, legacy | 28.290 (26.037–30.955) | 0.756 (0.667–1.174) | 17.34 (16.68–17.61) | 3.23 (2.91–3.31) |
| Four original example files | 32.011 (29.297–32.805) | 0.643 (0.584–0.831) | 16.80 (16.55–17.33) | 2.99 (2.73–3.09) |
| Unknown style, exit 1 | 28.764 (26.585–29.893) | 0.657 (0.542–0.874) | 16.79 (16.47–17.60) | 3.16 (2.86–3.28) |

[All fresh-process samples](evidence/fresh.jsonl) · [Blood driver](../validation/measure/measure.blood)

## Inside Hermes

Eleven separate managers per version, one process per manager, alternating order. Each measured a first call followed by 35 repeated dispatches per input. The driver required identical raw responses within each series, rejected bad inputs and unloaded the tools. It compared canonical JSON for eight common calls across versions before timing. Both control and candidate produced SHA-256 `bb67a4696bb75a50ec0c5f324dfa4eef92499c961659b33aa2a0fa591b442f5a` for that normalized set. This probe isolates the real registry and does not include inference, network service or fresh-session prompt costs.

| Complete process / host phase | v0.2 | Blood plugin |
| --- | ---: | ---: |
| Registration, ms | 94.10 (91.73–103.94) | 92.17 (88.66–101.61) |
| First dispatch: motion, ms | 287.03 (276.56–300.83) | 291.68 (284.90–303.75) |
| Peak RSS through common calls, MiB | 73.60 (72.61–74.52) | 73.82 (73.25–74.52) |

**Tradeoff:** the first dispatch median increased slightly, and the common workload used about 0.22 MiB more median peak RSS in the host. The ranges overlap. Registration excludes the first lazy native call. RSS covers the complete process at the same point, not an estimate of private library memory.

Warm cells below show median (min–max) of the 11 per-manager averages, in **microseconds per dispatch**. `inspect` uses four original example files, not an arbitrary repository. Only the last four rows use new operations; do not treat missing baselines as zero.

| Registry operation | v0.2 µs | Blood plugin µs |
| --- | ---: | ---: |
| `motion` | 126.83 (124.95–128.66) | 72.28 (70.83–74.16) |
| `styles` | 120.82 (118.06–127.42) | 92.48 (91.55–99.70) |
| `style` | 118.50 (115.81–124.39) | 98.07 (96.78–99.75) |
| `direction` | 403.20 (398.53–412.94) | 210.59 (207.05–234.88) |
| `inspect` | 2992.93 (2963.55–3151.00) | 68.81 (67.99–78.44) |
| `contrast` | 11.78 (11.36–13.27) | 11.02 (10.89–13.43) |
| `navigation` | 13.15 (12.87–15.21) | 11.46 (11.14–14.93) |
| `invalid` | 110.44 (109.33–117.95) | 61.80 (60.72–63.21) |
| `discovery` | No equivalent | 139.91 (137.23–152.84) |
| `cue` | No equivalent | 360.92 (354.48–431.57) |
| `guarded` | No equivalent | 416.40 (409.15–440.50) |
| `review` | No equivalent | 344.20 (340.80–380.21) |

[Host samples, first calls, byte counts and repetitions](evidence/host.jsonl)

## Correctness and failure behavior

- The original browser-enabled suite passed 163 tests and 91 subtests. Its one opt-in native case passed separately. The expanded candidate suite passed 286 tests and 91 subtests with the native test selected separately. The native run exercised all five tools, the skill, a command, an optional discovery section, negative dispatch and clean unload. Separate test selections and subtests do not count as additional products or users.
- Blood check and lint passed. The native engine passed 59 tests in release, guard, AddressSanitizer and UndefinedBehaviorSanitizer configurations. The default Clang lacked the sanitizer runtime, so the latter two used the installed Clang 21 compiler-rt. These configurations exercise the same tests. The Studio source selection passed 12 tests, the illustration/HTML packer one and the measurement tools two. Some shared tests overlap. No formal verification or race-freedom claim.
- [Blood Anything receipt](evidence/parity.json): 122/122 replays, 16/16 generated additional comparisons. 200/200 fresh mutations matched at seed 42. The canary accepted 122 genuine answers and rejected 122 changed outputs and 122 changed exit codes. The four stateless comparison functions covered reference, direction, contrast and navigation. The oracle returns a string sentinel for invalid envelopes, not a nonzero process status. Its source digest covers the harness; use the additional input manifest for the integrated engine.
- [Actual executable replay](evidence/wire.json): 85 real JSON responses matched original compact JSON bytes plus the CLI newline, including 47 successful results and 38 errors. Another 37 malformed envelopes produced explicit JSON errors instead of the harness sentinel. This test also checked stdout, empty stderr, timeouts and exits. Host inspections, format-specific direct input validation and browser behavior have separate checks; no universal byte-equivalence claim.
- [MCP SDK matrix](evidence/mcp.jsonl): four real client configurations on `2025-11-25` and `2026-07-28`, with and without an inspection grant. All 18 positive calls, negative controls and pings completed. Older advertised versions did not receive the same SDK matrix. Tests also cover traversal, symlinks, malformed frames, missing resources, oversize messages and recovery.
- The 35 Studio browser cases run in offline browser contexts. They include ten viewport widths, reduced motion, forced colors, 200% text, keyboard and touch emulation, held-pointer cancellation, denied audio, replay selection, Back, reload and a fee change. They compare 13 full brief results with the CLI. The 32 [explicit atlas color pairs](evidence/atlas-contrast.json) passed their supplied thresholds. These tests do not measure user comprehension or replace assistive-technology or physical-device checks.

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

Use the [build instructions](../INSTALL.md) and an isolated HOME. The private verification kit contains the independent host probe, the Python control oracle and the Make targets. The repository includes synthetic fixtures and the Blood measurement code; the plugin does not import the private test harness.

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

The [source and release notes](../CHANGELOG.md) describe compatibility changes. The local proof does not cover publication, public attestations, hosted CI, live-profile activation, other glibc versions, other operating systems, a screen-reader study or production financial behavior.
