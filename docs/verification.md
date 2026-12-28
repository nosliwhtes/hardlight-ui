# Verification notebook · 0.3.0 RC 2

**What changed:** a local process can now propose and challenge a concrete interaction without loading a Python design engine. In the measured Hermes host, registration and first dispatch still cost far more than a warm lookup. Do not extrapolate CLI gains to the whole agent.

## Protocol and control

Frozen [v0.2.0](https://github.com/nosliwhtes/hardlight-ui/tree/2254efe3ba6df2fa5962cd8ed352b5fad80306d4) supplied the original. A 68-file inventory protected the control. An independent Python oracle imported that tree only. The candidate and its tests keep all original `tests/` files unchanged. [Measured inputs](evidence/tested-inputs.sha256) identify the source and compiled runtime used for the final measurements. For a local replay, build in a new checkout with an empty compiler cache. Incremental builds can change output hashes even with unchanged source.

Run: 2026-12-28, Linux x86-64, AMD Ryzen 9 9950X3D, glibc 2.39, Blood 0.0.25, Clang 18.1.3, Python 3.14.9 for the control and Hermes. The local installed Hermes distribution metadata reported 1.0.6; the clean host source at `064c0c9df2d1df27a813b5978bcd11fd757dcb2d` reported 1.1.0 through its CLI. The schema floor `>=0.21.0` follows the published version; this run did not exercise every intermediate version. Browser checks used Python 3.11.16, pytest 9.1.1, Playwright 1.64.0 and Chrome 158.0.8127.36.

## Fresh processes

Each cell gives **median (minimum–maximum)**. GNU time measured peak resident memory of the child. Blood measured monotonic wall time around the same GNU time wrapper, including spawn, argument parsing, output capture and exit. Each pair alternated order. One warm-up pair preceded 15 measured pairs per workload. File caches stayed warm. No privileged eviction, no physical cold boot, no model call. The executable comparison includes Python startup on the control side. Both implementations received the same command arguments, synthetic data and user environment. Help measures entry and rendering only; text differs. Other rows required the expected exit, a matching `ok` value and equal parsed JSON every time.

| Workload | v0.2 ms | Blood ms | v0.2 peak MiB | Blood peak MiB |
| --- | ---: | ---: | ---: | ---: |
| Help / process startup | 28.311 (26.757–30.910) | 0.624 (0.533–0.886) | 16.91 (16.27–17.23) | 2.98 (2.77–3.11) |
| Motion article | 27.663 (26.036–29.344) | 0.853 (0.689–0.982) | 17.15 (16.44–17.60) | 3.27 (3.05–3.36) |
| Style index | 28.006 (25.714–29.362) | 0.770 (0.571–1.092) | 16.95 (16.00–17.62) | 3.21 (3.03–3.36) |
| Quiet craft style | 26.972 (26.359–29.383) | 0.858 (0.660–1.059) | 17.20 (16.38–17.75) | 3.27 (2.72–3.30) |
| Incident desk, legacy | 26.916 (26.239–28.628) | 0.989 (0.882–1.277) | 17.38 (16.62–17.74) | 3.24 (2.99–3.36) |
| Four original example files | 30.880 (29.570–31.744) | 0.853 (0.731–1.032) | 16.96 (16.70–17.49) | 3.04 (2.83–3.11) |
| Unknown style, exit 1 | 26.960 (26.026–28.328) | 0.850 (0.716–0.957) | 17.19 (16.50–17.60) | 3.26 (3.09–3.39) |

[All fresh-process samples](evidence/fresh.jsonl) · [Blood driver](../validation/measure/measure.blood)

## Inside Hermes

Eleven separate managers per version, one process per manager, alternating order. Each measured a first call followed by 35 repeated dispatches per input. The driver required identical raw responses within each series, rejected bad inputs and unloaded the tools. It compared canonical JSON for eight common calls across versions before timing. Both control and candidate produced SHA-256 `bb67a4696bb75a50ec0c5f324dfa4eef92499c961659b33aa2a0fa591b442f5a` for that normalized set. This probe isolates the real registry and does not include inference, network service or fresh-session prompt costs.

| Complete process / host phase | v0.2 | Blood plugin |
| --- | ---: | ---: |
| Registration, ms | 91.59 (89.30–93.75) | 85.99 (84.88–104.44) |
| First dispatch: motion, ms | 275.50 (270.25–285.97) | 273.81 (271.27–285.38) |
| Peak RSS through common calls, MiB | 74.29 (72.88–74.85) | 75.03 (73.92–75.36) |

**Tradeoff:** the first dispatch medians differ by less than two milliseconds and the ranges overlap. Do not claim a faster first agent response. The common workload used about 0.74 MiB more median peak RSS in the host. Registration excludes the first lazy native call. RSS covers the complete process at the same point, not an estimate of private library memory.

Warm cells below show median (min–max) of the 11 per-manager averages, in **microseconds per dispatch**. `inspect` uses four original example files, not an arbitrary repository. Only the last four rows use new operations; do not treat missing baselines as zero.

| Registry operation | v0.2 µs | Blood plugin µs |
| --- | ---: | ---: |
| `motion` | 125.37 (124.17–132.22) | 71.01 (69.15–74.62) |
| `styles` | 119.43 (115.83–123.80) | 91.19 (89.20–105.37) |
| `style` | 117.28 (112.56–134.45) | 97.04 (94.24–104.68) |
| `direction` | 400.90 (398.22–415.31) | 208.45 (205.00–213.16) |
| `inspect` | 2960.30 (2922.25–3076.20) | 68.61 (67.28–71.15) |
| `contrast` | 11.80 (11.49–16.02) | 10.84 (10.69–15.02) |
| `navigation` | 12.93 (12.59–13.12) | 11.24 (11.02–11.40) |
| `invalid` | 110.47 (108.09–113.62) | 61.16 (60.08–64.64) |
| `discovery` | No equivalent | 136.30 (135.21–144.81) |
| `cue` | No equivalent | 350.21 (345.37–364.04) |
| `guarded` | No equivalent | 412.14 (401.29–422.95) |
| `review` | No equivalent | 336.17 (334.10–353.74) |

[Host samples, first calls, byte counts and repetitions](evidence/host.jsonl)

## Cost of the optional local catalog

A separate follow-up repeated identical candidate calls seven times per configuration, alternating the order. Each new host performed a first call and 35 repeats per workload. The table shows the median (minimum–maximum) of per-host averages in **milliseconds**. Both trees used the same core, library, tools and 120 authored notes. Only the extended tree supplied the separately authorized private projection. Results describe different lookup scopes, not a same-work speedup. No third-party metadata or recordings appear in the [raw timing rows](evidence/index-scope.jsonl).

| Request | Curated | With 2,978 local records |
| --- | ---: | ---: |
| Swipe picker search | 0.137 (0.136–0.163) | 1.928 (1.916–2.034) |
| Short audio brief | 0.352 (0.349–0.387) | 1.614 (1.563–1.654) |
| Guarded request plan | 0.410 (0.403–0.470) | 3.217 (3.172–3.359) |
| Review a timeout trace | 0.338 (0.334–0.365) | 2.784 (2.753–2.923) |

The extra work includes reading and validating the local index on each call. Querying the larger set costs more. The full-process peak RSS medians reached 73.51 (72.83–73.97) MiB versus 76.13 (75.22–76.73) MiB, respectively. No search process stays resident.

## Correctness and failure behavior

- The original browser-enabled suite passed 163 tests and 91 subtests. Its one opt-in native case passed separately. The expanded candidate suite passed 304 tests and 91 subtests with the native test selected separately. The native run exercised all five tools, the skill, a command, an optional discovery section, negative dispatch and clean unload. Separate test selections and subtests do not count as additional products or users.
- Blood check and lint passed. The native engine passed 60 tests in release, guard, AddressSanitizer and UndefinedBehaviorSanitizer configurations. The default Clang lacked the sanitizer runtime, so the latter two used the installed Clang 21 compiler-rt. These configurations exercise the same tests. The Studio source selection passed 12 tests, the illustration/HTML packer one and the measurement tools two. Some shared tests overlap. No formal verification or race-freedom claim.
- [Blood Anything receipt](evidence/parity.json): 122/122 replays, 16/16 generated additional comparisons. 200/200 fresh mutations matched at seed 42. The canary accepted 122 genuine answers and rejected 122 changed outputs and 122 changed exit codes. The four stateless comparison functions covered reference, direction, contrast and navigation. The oracle returns a string sentinel for invalid envelopes, not a nonzero process status. Its source digest covers the harness; use the additional input manifest for the integrated engine.
- [Actual executable replay](evidence/wire.json): 85 real JSON responses matched original compact JSON bytes plus the CLI newline, including 47 successful results and 38 errors. Another 37 malformed envelopes produced explicit JSON errors instead of the harness sentinel. This test also checked stdout, empty stderr, timeouts and exits. Host inspections, format-specific direct input validation and browser behavior have separate checks; no universal byte-equivalence claim.
- [MCP SDK matrix](evidence/mcp.jsonl): four real client configurations on `2025-11-25` and `2026-07-28`, with and without an inspection grant. All 18 positive calls, negative controls and pings completed. Older advertised versions did not receive the same SDK matrix. Tests also cover traversal, symlinks, malformed frames, missing resources, oversize messages and recovery.
- The 35 Studio browser cases run in offline browser contexts. They include ten viewport widths, reduced motion, forced colors, 200% text, keyboard and touch emulation, held-pointer cancellation, denied audio, replay selection, Back, reload and a fee change. They compare 13 full brief results with the CLI. The 32 [explicit atlas color pairs](evidence/atlas-contrast.json) passed their supplied thresholds. These tests do not measure user comprehension or replace assistive-technology or physical-device checks.

### What the second candidate corrected

The original registration code could expose a command and a prompt with no tools after an interrupted metadata copy left a valid, empty JSON array. Dropping or duplicating one row yielded just four tools. We reproduced all three outcomes using the real loader in an isolated profile. RC 2 verifies the reviewed declaration before registration, including on module reuse. The optional native MCP pipe also refuses damaged declarations before advertising tools. [The 18 added tests](../validation/test_registration_integrity.py) include restoration, partial lists, module reuse, ordinary malformed input, symlinks and a non-regular file. The original tests remain unchanged.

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
