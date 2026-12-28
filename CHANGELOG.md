# Changelog

## Unreleased

- Add macOS arm64 to the native target. The launcher resolves its own path through `argv0` on macOS and keeps `/proc/self/exe` on Linux. The Makefile selects `libhardlight.dylib` on macOS and `libhardlight.so` on Linux.
- Build and test the native engine, Python host and wheel on macOS arm64 with Blood 0.0.25. The wheel tag `macosx_11_0_arm64` carries the matching shared library. Studio and the private Open UI projection stay Linux-only.

## 0.3.0 · 2026-12-28

**Rehearse the interaction.** Start with a task, find the moment when competing designs diverge and compare the prediction with what happened on screen.

### Release and compatibility

- Ship a native Blood CLI, shared library, offline browser Studio, source package and optional Linux wheel. Keep the five existing Hermes tools and the default v0.2 worksheet.
- Return `id: null` for uncorrelated JSON-RPC errors. Preserve valid request IDs and keep notifications silent.
- Upgrade both checkout steps and Python setup to GitHub Actions with native Node.js 24 support. Pin each action to an immutable commit.

- Require all five intact tool declarations before registration. An empty, partial, reordered or modified schema no longer leaves Hermes advertising a command with an incomplete set of tools. MCP also checks the declaration and refuses startup on damage.
- Identify Linux x86-64 and macOS arm64 support in machine-readable metadata. The public source pin excludes all compiled artifacts.
- Keep the v0.2 direct Python imports on Linux x86-64 and macOS arm64. Add regression coverage for resource restoration, links, non-regular files and repeat registration.

### Added

- `rehearse` and `review` modes on `hardlight_direction`. A short cue leads to an implementation brief or a full probe with predicted states, reusable components, scoped CSS and proposed color checks.
- Five task lifecycles and eleven competing rules. Drafts survive interruption but not an explicit session reset. Guarded actions require separate review. A timeout never supplies a receipt.
- 120 original notes across 24 behavior families. Search by action, app, category, section or ID. Related leads and partial matches carry their own labels. An optional private projection joins the pinned Open UI metadata, sample windows and links.
- Source critique for repetitive composition, weak support for claims and interaction defects. Compare a rendered browser report and supplied event trace to an original brief. Unsupported paint stays unknown even when an ancestor supplies a useful estimate.
- An optional stdio MCP transport, a native library ABI and the standalone Blood/WebAssembly Studio with original sound and vector artwork. Try changed fees, a lost reply, a canceled preview and competing policies for your own request.

### Changed

- Blood now owns the design engine, discovery, legacy contracts, traversal, numerical decisions, command parsing, MCP and replay. Python connects Hermes, legacy imports and Playwright. JavaScript connects the web platform. No legacy Python engine runs on failure.
- The existing five Hermes tool IDs, v0.2 direction default, sixteen style IDs, craft topics and illustrative work remain available on the supported platform. The command handler also accepts a brief. Help and some invalid-command diagnostics differ. The new CLI uses compact JSON.
- Source-first installation: build explicitly after a disabled source install. Build the optional wheel from `bindings/`, not the plugin root. The CLI, library, wheel, private projection and compiled Studio stay out of the catalog source pin.

### Fixed during candidate testing

- A misspelled legacy field no longer passes as an authorized default. The new protocol discovery response includes private cache scope and zero TTL.
- A session-only handoff no longer promises a server acknowledgment. A status lookup no longer automatically becomes a payment. A change of fee invalidates approval. A mismatched in-flight ID triggers review.
- On a transient Chromium frame-capture error, wait for the next frame and try the screenshot once more within the original five-second budget. Never retry navigation. Stop on a page change or a second failure.
- Escape now cancels the rest of a held pointer gesture. The skip link preserves the current view. Studio renders a limited presentation vocabulary rather than injecting unrestricted markup.

### Limits

Native targets: Linux x86-64 with glibc and macOS arm64. Studio and the private Open UI projection stay Linux-only. For the previous Python-only engine on other platforms, keep [v0.2.0](https://github.com/nosliwhtes/hardlight-ui/releases/tag/v0.2.0). The independent Studio uses a browser with WebAssembly. English intent rules, partial accessibility evidence and bounded simulations need human review. Hermes Market follows a separate review and release process.

See [verification](docs/verification.md), [installation and rollback](INSTALL.md) and [dependencies](THIRD-PARTY.md).

## 0.2.0 — 2026-10-23

- Add layout, platform and performance references with an eleven-capability ledger of dated sources, detection, constraints and baseline fallbacks.
- Accept bounded optional context in direction packets and return an explicitly unauthored design contract plus unexecuted verification matrix. Keep existing calls, default style choices and all five native tools compatible.
- Refine Set into a readable container-responsive workbench with shared metadata alignment, rem-based type, logical properties and forced-colors selection/focus treatment.
- Extend example regressions for embedded layouts, 320px reflow, enlarged text, RTL geometry, keyboard preferences and unavailable CSS enhancements. Keep OKLCH and mixed-color contrast unknown in the conservative browser checker.
- Add fixed illustrative briefs and a human review protocol. No model-generation benchmark, artistic-superiority claim, paid inference or live installation is included.

- Declare Hermes >=0.21.0 in the plugin manifest, matching the catalog compatibility floor. Keep standalone Python >=3.10 and no runtime dependencies.
- Align package, plugin, command and bundled-skill versions; include this changelog in the source distribution.
- Restrict the optional Playwright extra to Linux, macOS and Windows so Hermes dependency resolution does not require unsupported mobile wheels.

## 0.1.0

- Add five native Hermes tools for reference lookup, direction planning, bounded source inspection, opaque-sRGB contrast and task-graph navigation.
- Ship sixteen original compositional grammars, nine craft references and a navigation-first frontend-design skill with a mapped research bibliography.
- Add `/hardlight` help, style listing and version, plus an optional stable new-session discovery pointer. No hidden model calls, telemetry or lifecycle hooks.
- Add an optional local Chrome/Playwright evidence runner with responsive/reduced-motion captures, conservative DOM checks, explicit limits and external-request blocking.
- Include three original offline examples with working reading/search, session-only workspace and cultural-program interactions, supported by unit, CLI, native-host and browser tests.

### Limits

Source inspection fails explicitly where safe POSIX descriptor APIs are unavailable. Browser evidence is partial and requires an explicitly installed browser. This release does not establish comparative artistic superiority, full accessibility conformance or field-performance results. Installing it does not remove or rewrite another skill.