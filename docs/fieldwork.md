# From an interaction to an original decision

[Open UI, revision 9cb21bd](https://github.com/21ar/open-ui/tree/9cb21bdeb84792eefdb07a08a99145890113c048) supplied the research corpus. [Its AI guide](https://github.com/21ar/open-ui/blob/9cb21bdeb84792eefdb07a08a99145890113c048/AI.md) organizes evidence for coding agents. Hardlight takes a different step: identify which rule could fail, run a competing rule on the same inputs, then compare the proposed contract with independent observations.

## What the pin contains

| Source layer | Count | What Hardlight takes from it |
| --- | ---: | --- |
| App interaction clips | 2,177 | Gesture, target, transition and interruption vocabulary |
| Site interaction clips | 99 | Pointer alternatives, layout continuity, dismissal and revisiting |
| Motion pieces | 199 | Timing hierarchy, visual anchors and a deliberate resting state |
| App summaries | 503 | Orientation, not additional recordings |
| **Distinct indexed codes** | **2,978** | **2,475 clips and 503 summaries** |

The directory joins yield 753 app identities, not 753 app summaries. The guide index connects 2,978 code paths, 2,978 qualified legacy keys and 3,501 image keys. The private projection resolves 24,710 directed links and 2,475 windows for closer study. The source marks 34 app labels as inferred. Only 67 shot rows supply psychology labels. Those labels suggest hypotheses, not measured outcomes.

**Coverage matters.** The census covers the pinned metadata, directories, guide relationships and sample traces. It does not imply playback of every recording. The distributed set includes 120 unique original notes for 93 app names in 24 behavior families: 107 guide-based observations and 13 sampled recordings. The latter passed file checks against pinned SHA-256 values before sampling at two frames per second. Contact sheets support observations about visible states, not exact easing, sub-frame gestures, haptics, sound or user psychology. No upstream media ships in the release.

## What changed in the design process

1. **Read the problem first.** A timeline can invite reading, investigation or seeking. Hardlight uses the brief, named tasks, authority and constraints before ranking patterns. A request without a usable job can produce a question and no references.
2. **Look for a stable element.** On a music surface that might mean a shared ruler. On a payment surface that means the reviewed total and request identity. A visual resemblance alone cannot justify transferring the interaction.
3. **Pair two examples.** Compare a close precedent and a different constraint. The rank considers action cues, related terms, family, authored anchors, surface, input and evidence type. It favors different apps and breaks ties by code. A score controls retrieval, not quality. A tilde marks a related word. The default answer cites up to two notes.
4. **Turn observation into a proposal.** Each note distinguishes `basis`, `adapt` and `reject`. Hardlight proposes its own structure, state changes, CSS roles and verification steps, not copied third-party implementation snippets. A linked guide may contain additional context that the local notes do not reproduce.
5. **Look for a counterexample.** A bounded breadth-first search runs competing policies on the same events. The first separating path explains a particular cost. For a draft, interruption should keep the text, but reload must remove it. A missing witness means only that the selected model found no difference within its bound.
6. **Return to the implementation.** Review the actual control, its focus target and its visible outcome. Never feed the forecast back as a successful observation.

The [two case studies](cases.md) show the decisions, alternatives and on-screen checks. For the earlier atlas work and the distinction between standards and inspiration, see the [research map](research.md).

## Optional private projection

The release works without any catalog checkout. If you already hold an authorized local copy of this exact pin, run the following **in a separate trusted build tree**, never inside a public package or a working profile:

```sh
export OPEN_UI=/absolute/path/to/your/authorized/open-ui
(cd "$OPEN_UI" && git rev-parse HEAD)
# Compare with the exact pin above. Do not proceed on a mismatch.
make private-index
bin/hardlight query swipe picker --app Bevel
bin/hardlight query --code shots/0448
bin/hardlight query --related-to 1365151233 --limit 3
bin/hardlight query --section appsites --limit 2
```

The target checks six metadata digests in `validation/open-ui.sha256`, builds the projection in Blood, checks its final digest and refuses to replace an existing `local/open-ui.hlx`. It does not fetch a clip, run an upstream script or require full media. Keep the generated file private. A new revision requires an explicit re-audit and new checksums. Remove only your optional projection from the test tree to return to curated mode. A present, malformed projection returns an error rather than silently claiming full coverage.

- `scope: curated` searches the authored notes. `related_to` compares the same task or overlapping cues. `scope: private` searches the local pin. `related_to` follows source links. The full plan can add `study_next`, a separate lead rather than an observed design rule.
- Both modes require all search terms for a complete match. If none match, a separate `near` list may suggest up to two leads and name missing terms. Exact app, category, section and ID filters still apply. A missing hit does not establish absence outside the reported scope.
- Keep IDs as strings. `shots/0448` resolves to `1365151233`; `shots/448` fails. Two Queue directories describe different products. Never merge them by display title.
- `review_window` locates the largest sampled difference between adjacent observations. Brightness and change labels refer to those samples only. They do not measure motion quality or locate a verified gesture boundary. `publisher_hypothesis` carries no user-study claim.

Source use and exclusions: [THIRD-PARTY.md](../THIRD-PARTY.md).
