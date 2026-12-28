# Contract for coding agents

Start with the actual user request. Supply only known facts. Preserve the brief, authority and project context across the design and review calls. Keep claims about observation separate from proposals.

## First call

```json
{
  "tool": "hardlight_direction",
  "args": {
    "mode": "rehearse",
    "detail": "cue",
    "brief": "Reorder the print queue. Let me cancel without losing the original order.",
    "authority": "extension",
    "components": ["QueueRow"],
    "tokens": {"text": "--ink", "space": "--row-gap"},
    "context": {"constraints": ["Keyboard and touch", "Narrow panel"]}
  }
}
```

Send one envelope to `bin/hardlight --stdio`. In Hermes or MCP, call the named tool with the contents of `args` only. Look at `intent.inference`, `intent.question`, `intent.conflict`, `probe` and `watch`. A clarification can end the process before a design recommendation. Do not let a keyword authorize a live action.

- Omit `mode` or choose `legacy` for the existing worksheet. Supply `mode: rehearse` for a new decision. Choose `mode: review` and include `evidence` for observed behavior.
- `cue` returns a concise proposal. `brief` adds a competing layout, downsides, visual roles, timing, states, two linked notes by default and a distinguishing sequence. `full` adds alternative probes, predicted example states, implementation structure, scoped CSS guidance and, for a new palette, two color pairs ready for `hardlight_contrast`. `limit` selects 1–4 citations, not a confidence threshold.
- Use `authority: extension` or `refinement` to keep an incumbent. `components` and `tokens` also protect existing roles. A token must name a CSS custom property, not a raw color or CSS fragment. An explicit style supplies a structural lens, never permission to discard the design system. Up to three named styles can enter the legacy comparison. Rehearsal uses the first explicit style.
- For a substantial task, supply `context.audience`, `tasks`, `content`, `assets`, `identity`, `browsers` and `constraints`. The exact types, enums and caps live in [the five schemas](../data/tools.json). The full request accepts up to 4,000 brief characters. A response may abbreviate the echoed brief; keep the original for review.

## Test the boundary

Read `rehearsal.events` from left to right. The safe and competing machines start from the same state. A bounded breadth-first search explores at most six events deep. Declaration order breaks ties. `found: false` means no distinction within that model and bound. It never certifies safety. For broader exploration use `detail: full`, then select one listed `fault` for the next call.

| Flow | What may change | Useful check |
| --- | --- | --- |
| `local` | A preview can differ from a kept choice. | Preview, cancel, then inspect the kept value. |
| `draft` | Editing survives an interruption in this visit, not a reload. | Verify both boundaries, including the next visitor's view. |
| `route` | Detail may open without replacing the earlier context. | Back restores the origin. A stale result must not replace a newer one. |
| `request` | A submitted draft awaits a matching result. | Activate twice, then check the request count. |
| `guarded` | Review precedes commitment. Pending and unknown outcomes remain unresolved. | Change a cost or interrupt the reply. Never infer success from time. |

The `implementation.probe` and `predicted_states` fields describe **predictions**. Record your own implementation's behavior. Translate the UI's names to the documented vocabulary only when they have the same meaning. Use one attempt per trace. Capture state **after** each event. Include only observations you can support.

```json
{
  "brief": "Choose a sound for tonight.",
  "mode": "review",
  "evidence": {
    "trace": [
      {"event": "preview", "state": "preview", "shown": "candidate", "at_ms": 0},
      {"event": "cancel", "state": "ready", "kept": "candidate", "at_ms": 220}
    ]
  }
}
```

This deliberately faulty trace changes the choice on cancel. The expected `kept` value reads `initial`. `review.first_difference` counts from zero. `expected` records the modeled state after each input. A time value describes elapsed milliseconds from one run. Request IDs identify a synthetic attempt, not customers. Use `requests` for cumulative attempts, `receipt` for observed acknowledgment, and `focus` for the semantic destination. Never submit real account data. At most 64 events per trace.

`review.verdict` distinguishes `unverified`, `partial`, `revise` and `matches_supplied_checks`. The last means only that supplied checks agree with the declared model. Recheck runtime state, identity, focus, assistive-technology support, rendering and content separately. A successful shell exit indicates completed analysis, not a favorable verdict. For a CLI gate, inspect the JSON field. For example:

```sh
bin/hardlight review --input examples/rehearsals/rejected.json | jq -e '.review.verdict == "revise" and .review.first_difference == 2'
```

## Use evidence without flooding the model

- Search exact identifiers with `bin/hardlight query --code shots/0448`. Keep leading zeros. Check `kind`, `basis`, `adapt`, `reject`, `source` and `inferred`. Never cite an optional metadata lead as a frame observation. See [fieldwork](fieldwork.md).
- Inspect only the approved directory with `bin/hardlight inspect PATH --max-files 30 --critique`. Read `coverage` first. `design_findings` names the rule, line, concern and recovery. The analyzer detects clues, not AI authorship. Review data belongs to the person who supplied the project.
- For direct opaque sRGB values, call `hardlight_contrast` with `pairs`. Use `text`, `large_text` or `ui`. Compare actual ratios before rounding. For the proposed palette, `implementation.paint_checks` gives initial pairs, not the deployed colors.
- For `hardlight_navigation`, supply `pages`, `tasks` and an optional `home`. A page needs an ID, label and ordered links. A task names its start and goal. Check unknown targets, ambiguous labels, reachability and budgets. Count edges, not pages. A one-step path can still use a confusing label.
- Optional initial-state capture: `python -m hardlight browser examples/studio.html --output-dir NEW_DIRECTORY`. Review that exact report with `bin/hardlight review --input examples/rehearsals/listening.json --report NEW_DIRECTORY/report.json`. A report with a redirect, missing view, inconsistent count or failed cleanup cannot support this comparison. An ancestor color estimate leaves the underlying measurement unknown. Bring back a real interaction trace too.

## Resource boundary

`data/tools.json` supplies the five registered interfaces. Hardlight validates the complete release-specific declaration before it registers any entry or advertises an MCP list. A damaged file must not announce partial capabilities. Restore the reviewed package on a mismatch. For manual imports use `hardlight.direction.make_direction`, `hardlight.library.get_reference`, `hardlight.contrast.check_contrast`, `hardlight.inspection.inspect_project` or `hardlight.navigation.analyze_navigation` on the supported platform.

## Transport

One local MCP client may own one `bin/hardlight mcp` process. The server echoes valid numeric and string IDs. For malformed input with no usable ID it returns `"id": null` per [JSON-RPC 2.0 §5](https://www.jsonrpc.org/specification#response_object). Valid notifications produce no reply. It reads newline-delimited JSON-RPC on stdin, replies on stdout and exits on EOF. No sockets or persistent indexing. `mcp --root /absolute/approved/project` makes the fifth tool available. Pass `root: "."` to inspect the grant. Do not grant a whole home. The Python entry point does not host MCP. Clients that inject schema defaults should omit unrelated options.

The in-process interface exports `hl_abi` (3) and `hl_call`. See the generated `bindings/hardlight.h` after `make native` and the [Python boundary](../hardlight/_abi.py). The caller owns separate input and output buffers. An insufficient output capacity returns the required byte count without partial bytes. The bridge checks the trap code and retries once within its response limit. No retained request state, server or legacy fallback.
