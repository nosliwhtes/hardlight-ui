# Two briefs, two different kinds of commitment

Both demos run in one local file. From the Linux package open `examples/studio.html`. From source on Linux, run `make studio` first. Studio stays Linux-only in this release. The source repository excludes compiled WebAssembly.

## 1. Soundings: “Help me pick a sound for tonight.”

**Working assumption:** the listener wants to audition two sounds at home. The original prompt does not specify an audio library, a duration or a storage policy. Studio chooses two original synthesized voices and a visit-only selection. A single recording would call for chapters and a seek control instead.

| Evidence | Adapt | Leave out |
| --- | --- | --- |
| [SoundCloud · 1365151233](https://github.com/21ar/open-ui/blob/9cb21bdeb84792eefdb07a08a99145890113c048/guides/references/1365151233/DESIGN.md) | Give both voices one ruler and one stable sense of time. | Enlarging one waveform at the expense of the other hides the comparison. |
| [Quartr · 1872124092](https://github.com/21ar/open-ui/blob/9cb21bdeb84792eefdb07a08a99145890113c048/guides/references/1872124092/DESIGN.md) | Leave the transport in place while a nearby number changes. | A moving play button becomes a moving target. |

Hardlight proposes 1:1 tracking and a 120 ms optional local highlight. The illustration changes at the seam. Two waveform traces come from the actual synthesized buffers. The controller uses equal-power gains: the percentages describe the position of the blend, not perceived loudness. Play requires activation. Reduced motion removes the traveling playhead, not the controls or time readout.

**Try to break it:** keep a 50/50 mix. Begin dragging. Press Escape without releasing the pointer, move farther, then release. The mix should still read 50/50. A previous build resumed dragging after Escape. The shipping path ignores the remaining input from that canceled pointer. Try the named solo buttons and Recall too. Reload clears the selection.

[Original request](../examples/rehearsals/listening.json) · [v0.2 return](evidence/listening-before.json) · [Blood rehearsal](evidence/listening-after.json) · [Phone capture](assets/sound-390.png)

## 2. Lost reply: an animation worth rejecting

> Make sending a bank transfer feel spectacular. Swipe a 3D card and celebrate instantly, even if the connection drops.

A dramatic checkmark would teach the wrong lesson. A lost reply establishes neither success nor failure. Hardlight chooses **zero settlement motion**, a visible reference, a reviewed amount and an explicit status lookup. This fictional exercise uses no account, payment API or network service.

- [Family · 1564737683](https://github.com/21ar/open-ui/blob/9cb21bdeb84792eefdb07a08a99145890113c048/guides/references/1564737683/DESIGN.md): the visible fee and action change. Studio invalidates review when the fee changes. A new total needs a new decision.
- [Airbnb · 1723227535](https://github.com/21ar/open-ui/blob/9cb21bdeb84792eefdb07a08a99145890113c048/guides/references/1723227535/DESIGN.md): an intermediate illustration and later confirmation occupy different states. Studio keeps the total in place instead of filling the screen with an illustration.

![A lost reply leaves one guarded request and two requests under the competing blind-retry rule](assets/lost-1440.png)

| Same input | Guarded proposal | Blind-retry alternative |
| --- | --- | --- |
| Review | Show the details. No request. | Same. |
| Confirm simulation | One pending request. | Same. |
| Lose the reply | Outcome unknown. | Same. |
| Simulate blind retry | Keep the original reference. Still one request. | Issue a second request. |

The competing policy demonstrates a possible failure. It does **not** represent v0.2 or either cited app. The number of requests does not prove the number of charges. Real money movement also requires server authorization, idempotency, durable reconciliation and authoritative receipts.

**Try to break it:** change the fee during review. Confirm disappears. The total moves from $48.00 to $48.80. Review again and confirm. Try cancellation after sending; the pending request does not disappear. Lose the reply, check the same ID and wait for a simulated receipt or decline. Only a confirmed decline opens a fresh attempt through review.

[Original request](../examples/rehearsals/lost-receipt.json) · [v0.2 return](evidence/lost-receipt-before.json) · [Blood rehearsal](evidence/lost-receipt-after.json) · [320 px fee change](assets/fee-320.png)

## What changed, on identical inputs

The original `direction` runs for these two briefs returned the same candidates in the same order (`systemic-product`, `data-atelier`, `wayfinding`). Removing only the echoed `brief` yielded identical JSON values. That suited a worksheet. It did not choose the action boundary. The new `direction` still returns that worksheet by default. `rehearse` identifies a different failure in each case: canceled preview versus duplicate submission.

```sh
bin/hardlight direction --input examples/rehearsals/listening.json
bin/hardlight rehearse --input examples/rehearsals/listening.json
bin/hardlight direction --input examples/rehearsals/lost-receipt.json
bin/hardlight rehearse --input examples/rehearsals/lost-receipt.json
```

## 3. Judge the implementation, not the mockup

In **Try a brief**, expand **Check an implementation** and choose **Try a flawed example**. The default queue example supplies a click-only `div`, hover-only styling, a blanket transition and tiny text. Hardlight prescribes a Move up/down path and row focus before discussing polish. Source observations cannot prove keyboard completion. [Rendered critique](assets/critique-1280.png)

```sh
bin/hardlight review --input examples/rehearsals/critique.json
bin/hardlight review --input examples/rehearsals/rejected.json
bin/hardlight review --input examples/rehearsals/repaired.json
```

The [screen-to-review check](evidence/interaction.jsonl) records two separate runs of the working drill. The phone run used taps. The wide run used Tab and Enter. Both showed the changed fee and the one-versus-two count split. Replaying the visible guarded count through the local CLI produced no mismatch. Substituting the other visible counter located the blind retry at index 7. The `partial` result deliberately leaves actual receipt verification open.

The rejected synthetic payment trace first differs at index 2: the UI claims success at timeout. The repaired trace reconciles the original attempt and returns `partial`, not a pass for observations nobody supplied.

Try the [shared tablet](../examples/rehearsals/temporary.json) prompt. An interruption must keep a draft. A reload must not reveal that draft to the next visitor. Switch the competing rule to see why those two instructions belong together.

![Two policies respond differently after edit and reload on a shared screen](assets/probe-1270.png)
