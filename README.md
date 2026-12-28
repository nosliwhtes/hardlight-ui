# Hardlight UI

**Frontend interaction engine written in [Blood](https://github.com/anomalyco/blood).** [Engine source](engine/) · [Offline Studio](studio/blood/) · [Releases](https://github.com/nosliwhtes/hardlight-ui/releases)

## Rehearse the failure before you build the interface

Give your coding agent a task in plain English. Hardlight identifies what the user needs to keep in view, compares two ways to handle the interaction, and finds a short sequence of inputs that makes them disagree. Once you have a working screen, bring back the observations. Hardlight pinpoints the first mismatch.

![A single coastal scene changes from a sunset harbor to the open sea at night. A draggable seam controls the mix.](docs/assets/showcase.png)

[**Download v0.3.0**](https://github.com/nosliwhtes/hardlight-ui/releases/tag/v0.3.0) · [Offline Studio](https://github.com/nosliwhtes/hardlight-ui/releases/download/v0.3.0/Hardlight-Studio.html) · [Linux x86-64 ZIP](https://github.com/nosliwhtes/hardlight-ui/releases/download/v0.3.0/Hardlight-UI-0.3.0-linux-x86_64.zip) · [Checksums](https://github.com/nosliwhtes/hardlight-ui/releases/download/v0.3.0/SHA256SUMS)

macOS arm64 runs the same native engine from a reviewed source build. No macOS release archive ships yet. See [install and roll back](INSTALL.md).

Native Blood · Hermes Agent, CLI and MCP · No account, model service or background daemon

[Try the cases](docs/cases.md) · [Install and roll back](INSTALL.md) · [Measure the difference](docs/verification.md) · [Read the source](engine/rehearse.blood)

## Try it in one minute

**No setup:** open `examples/studio.html` in the Linux release package, or open the standalone `Hardlight-Studio.html`. The source repository deliberately excludes compiled files. From a reviewed source checkout, run `make studio` first.

1. **Soundings.** Press Play. Drag the seam between the harbor and open water. Keep a mix, change it, then recall it. A preview should never overwrite a choice.
2. **Transfer drill.** Review the total, simulate a fee change and review again. Confirm the simulation, lose the reply and try the blind retry. Both policies receive the same inputs. One issues a single request. The other issues two. No money moves.
3. **Try a brief.** Type a task. Change the competing rule and step through its consequences. Expand **Check an implementation** to inspect a snippet or a trace. Expand **Build this version** for component guidance and scoped CSS.

![Soundings in the offline Studio, with a live mixer and the reference decisions beside it](docs/assets/sound-1440.png)

## Ask for the outcome

> Help me pick a sound for tonight.

Hardlight proposes a shared time ruler, two audible choices and an explicit Keep action. It borrows the stable ruler from a [SoundCloud interaction](https://github.com/21ar/open-ui/blob/9cb21bdeb84792eefdb07a08a99145890113c048/guides/references/1365151233/DESIGN.md) and the stationary transport from [Quartr](https://github.com/21ar/open-ui/blob/9cb21bdeb84792eefdb07a08a99145890113c048/guides/references/1872124092/DESIGN.md). It rejects a spinning sleeve: a rotating object tells the listener little about the difference between two sounds.

Try a different problem:

```sh
bin/hardlight rehearse 'People keep clicking twice on save.' --cue
```

The shortest distinguishing sequence uses `commit → repeat`. Check the request count, not just the disabled appearance of a button. A different brief can deserve a different answer: `Make it pop` gets a question rather than a guessed theme.

## One workflow, five existing tools

| When | Tool | Result |
| --- | --- | --- |
| Before editing | `hardlight_direction` with `mode: rehearse` | A hypothesis, a tradeoff, the failure to test and cited examples. `detail: cue` keeps the first response small. |
| Inside a project | `hardlight_inspect` with `critique: true` | A bounded read of frontend sources with token names, line references, missed coverage and specific repairs. |
| When choosing a precedent | `hardlight_reference` | Action and visual search, exact codes, comparison leads, sixteen original visual grammars and twelve craft topics. |
| When deciding on color or routes | `hardlight_contrast` and `hardlight_navigation` | Explicit opaque pairs, unrounded thresholds, task paths, ambiguity, dead ends and missing destinations. |
| After implementation | `hardlight_direction` with `mode: review` | Differences between the design contract and supplied observations. A missing check stays unverified. |

Hermes receives a short discovery prompt and a bundled `hardlight-ui:frontend-design` skill. Existing direction calls without `mode` keep the v0.2 worksheet. Use the command handler `/hardlight` where your client supports plugin commands; direct tools work independently of that router.

```sh
# From a release archive, or after make native
bin/hardlight query swipe picker --app Bevel
bin/hardlight rehearse --input examples/rehearsals/temporary.json
bin/hardlight review --input examples/rehearsals/rejected.json
bin/hardlight review --input examples/rehearsals/repaired.json
```

For another coding agent, point its local stdio MCP client at `/absolute/path/to/bin/hardlight` with `args: ["mcp"]`. Four tools appear without filesystem inspection. Add `--root /absolute/path/to/a/trusted/project` for the fifth. See the [tool and trace guide](docs/contract.md).

## Where the code lives

Hardlight’s [engine](engine/), [Studio model](studio/blood/) and [offline packer](studio/pack/) use **Blood**. Python connects Hermes and Playwright to the native library. JavaScript connects the browser to WebAssembly. No Python design engine runs as a fallback.

GitHub [Linguist](https://github.com/github-linguist/linguist/blob/main/docs/overrides.md#detectable) does not yet recognize `.blood`. The repository scopes its language chart to the native and browser engines, not test drivers or bindings. The source includes **45 Blood files**: 34 in `engine/`, 7 in `studio/` and 4 in `validation/measure/`. Of the 30 Python files, 17 support tests and validation. The other 13 provide packaging and host integration. Check the counts with `git ls-files '*.blood' '*.py' | cut -d. -f2- | sort | uniq -c`.

## What earns trust

Hardlight separates what a reference shows, what it proposes, what its model predicts and what you actually observed. The offline release carries **120 original, source-linked notes**. An optional, separately authorized local index provides access to the pinned catalog of **2,475 clips and 503 summaries**. Hardlight neither downloads the media nor pretends to have watched every clip. [Coverage, attribution and limits](docs/fieldwork.md)

Existing Python callers can keep importing `make_direction`, `get_reference`, `inspect_project`, `check_contrast` and `analyze_navigation` from their original modules on Linux x86-64 and macOS arm64. A damaged tool declaration stops registration rather than exposing a partial set. See [recovery checks](INSTALL.md#recovery-checks).

The [matched comparison](docs/verification.md) includes startup, first and repeated Hermes calls, memory, rejected inputs and the original Python control. The native executable needs no Python. The Hermes registration uses Python and `ctypes`. The browser uses JavaScript bindings and compiled Blood WebAssembly. The optional local capture command needs Playwright and an installed Chromium. No Python design fallback runs.

**Limits:** English-language rules and bounded counterexamples, not unrestricted language understanding or a usability study. A successful tool call means the analysis ran. Check the verdict, skipped coverage and manual tasks. Keep an existing installation intact until your target passes [verification](INSTALL.md).

[Changes](CHANGELOG.md) · [Security](SECURITY.md) · [Third-party notices](THIRD-PARTY.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)
