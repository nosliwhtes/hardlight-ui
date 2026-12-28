# Contributing to Hardlight UI

Help people build interfaces with a point of view and a clear way through them. Contributions are welcome in art direction, navigation, accessibility, inspection rules, browser verification, examples, documentation and tests.

## Start here

1. Open an issue describing a real task, a concrete failure or a missing artistic approach. Include the relevant surface and what the user should be able to do.
2. Fork the repository and keep your change focused. Existing tests and public data IDs are compatibility contracts, not obstacles to delete.
3. Add a failing regression test or an observable example, implement the smallest complete improvement, and run the checks below.
4. Open a pull request with the problem, design rationale, test output and any limitations. Visual changes need wide and narrow screenshots; interaction changes need keyboard and state evidence.

## Development

Keep all behavioral decisions and state models in Blood. Keep the host interfaces thin. Do not add a Python fallback. See [installation](INSTALL.md) for Linux x86-64 and macOS arm64 native build prerequisites, plus the Linux-only Studio recipe. Use a trusted checkout and a private cache outside its root. Keep your control export independent.

```sh
make native check studio studio-check bench-tools
make test PYTHON=python3
python3 -m ruff check hardlight bindings validation tests __init__.py
python3 -m ruff format --check hardlight bindings validation __init__.py
```

Use pytest 9, packaging, Ruff and a suitable installed browser for the optional browser checks. Run `HARDLIGHT_BROWSER_TESTS=1 HARDLIGHT_CHROME=/absolute/path/to/chrome python3 -m pytest -q -m 'not native' tests validation` in a disposable home. Browser and MCP checks need their own host packages. Keep their installation separate from a runtime plugin installation. Build the optional wheel with `make wheel`; no editable root install.

The native integration test requires the real Hermes loader and a separate isolated `HOME` and `HERMES_HOME`. Never point tests at a production user directory. Run it with the Hermes interpreter, `HERMES_SOURCE` and `PYTHONPATH` pointing at the matching source, and pytest 9 available. Verify source and final extracted-package behavior separately. See [verification](docs/verification.md).

## Change a tool declaration

Treat `data/tools.json` as a versioned interface. Keep LF line endings. Validate the new schemas, intended names and required arguments against the manifest and old callers first. After review, derive the SHA-256, byte count and standard ZIP CRC-32 of the exact file. Update the CPython resource pin in `hardlight/_abi.py` and the Blood MCP pin and shape check in `engine/mcp.blood`. They detect accidental damage in different hosts; neither replaces release provenance. Test `validation/test_registration_integrity.py`, native discovery, a fresh build, malformed packets, an incompatible declaration, restore and repeated registration. Never update pins simply to turn a failure green.

## Add an interaction

Start with a new failure and the nearest case that should not trigger it. Preserve the original validation sets. Put public evidence in your own words and identify an exact source. Do not copy snippets, images, prompts or media. Label a guide as a guide. Give your competing rule a deterministic witness or report the limit. Reject a change that turns a missing observation into a pass. If the evidence count changes, update resource validation, tests and notes together.

## Add a design grammar

Edit `data/atlas.json` and update the engine and schema checks together. Do not add another parallel style registry. Keep IDs stable and unique. Every grammar needs a specific compositional idea, typography roles, palette roles, material/asset treatment, meaningful motion, interaction behavior, mobile adaptation, use/avoid conditions and a signature move. Link source IDs to verified primary sources or clearly labeled visual inspiration.

A new color combination is not a new grammar. Show what changes about hierarchy, composition, information flow or interaction. Do not stereotype a culture, industry or audience into one aesthetic. Do not copy a site's text, code, logo, imagery or trade dress.

Run `python -m pytest tests/test_library_data.py -q`. If your change establishes a new behavior class, extend the tests. Treat normative accessibility requirements separately from original artistic recommendations.

## Add a platform recipe

Keep capability facts in `data/platform-features.json`, not in another style registry. Name the exact subfeature, primary source, checked date, design job, detection, constraints, baseline fallback and observable verification. Adoption tiers are recommendations, not browser compatibility promises. Add an enhancement only when a concrete task benefits; test with the enhancement unavailable. Keep the topic allowlist shared between the native schema and reference lookup, and check packaged resources as well as source files.

Brief-context changes must preserve old calls and explicit style IDs, validate bounds, avoid mutating caller data and distinguish unanswered worksheets from authored design. Use the fixed-brief protocol for human assessment; static tests cannot establish prompt effectiveness or artistic superiority.

## Add an inspection rule or navigation check

Supply a positive fixture, a negative fixture and a case where the answer is unknown. Findings need an actionable explanation and source evidence. Keep scans bounded and read-only; do not execute a project's configuration, follow symlinks, inspect secrets, change files or silently access a network. Never turn heuristic findings into a claim of complete accessibility compliance.

Navigation improvements should explain the task, starting point, destination, labels and recovery path. Do not impose a universal click count. A shorter path is not automatically a clearer path.

## Visual contribution standard

- A product-specific idea, not a template with different colors.
- Real content or clearly labeled illustrative data; no fabricated customers, testimonials, metrics or benchmarks.
- Working controls, native semantics, visible focus and recoverable states.
- Mobile composition and keyboard use tested, not inferred from desktop screenshots.
- Honest performance and accessibility coverage. No numerical beauty or AI-slop score.

No automatic merge bot is used. Maintainers review contributions and retain the release decision. Opening a pull request does not authorize a live installation or any change outside this repository.

By submitting a contribution, you agree it may be distributed under the repository's MIT license. Keep attribution and provenance for any third-party material you are permitted to include.