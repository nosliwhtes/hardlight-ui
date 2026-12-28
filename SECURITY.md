# Trust boundaries

**Treat a native plugin like a local application.** Review the source revision, including its build inputs. Run `hermes plugins validate` on the source tree. Inspect warnings and the requested capabilities. Build only in a trusted, isolated checkout. Stop on unrecognized files, unexpected prompts or a checksum mismatch. Never disable a scan to install Hardlight.

## What runs

- The five registered tools call a local Blood shared library through the Python host. They do not start a browser, execute a project, fetch examples, write reports, request environment credentials or call another model. The interpreter may maintain its normal caches. Any model provider that receives a tool call can receive its arguments and results.
- `hardlight_inspect` reads allowlisted frontend files under a directory named by the caller. The classic Hermes integration does **not** impose a project jail. Grant the agent a trusted, narrow directory with no secrets. HTML snippets, paths, design tokens and values can appear in results. A filename filter cannot recognize secrets inside otherwise ordinary files.
- The scanner uses descriptor-relative no-follow opens. It skips hidden entries below the supplied root, conventional dependency/build paths and selected secret-like names. Limits: 120 files by default, 500 maximum, 512 KiB per file, 8 MiB total, 5,000 entries and 128 directories. A skipped path or exhausted budget means partial coverage. A static finding cannot prove runtime behavior.
- The separate stdin/stdout MCP endpoint offers no inspector without an explicit `--root` grant. Use a single absolute project path, not a home or filesystem root. Descendants must use relative, non-hidden components. The grant limits tool arguments, not other powers of the process owner. Limit input to one JSON-RPC object per line, at most 2 MiB. Results above the 1 MiB tool-response cap return a smaller error.
- The optional Playwright runner launches a locally installed Chromium in fresh contexts. It accepts local HTML or literal-loopback HTTP, not arbitrary websites. Only inspect disposable pages that you control. Even a GET or a local script can have side effects. The request policy does not provide OS isolation. No browser or dependency download runs from a tool. See [browser evidence](references/browser.md).
- The browser runner writes a report and viewport images under the explicit output directory. Protect them like the original page. Logs, URLs, IDs and screenshots can contain sensitive information. Use a fresh output directory for each run. Never distribute a raw capture without review.
- Studio runs from one file with embedded WebAssembly. Play starts a synthesized audio loop after activation. Source review reads text without executing the submitted markup. The copy command can put an answer, including request details, on the clipboard. Source links open external sites only when followed. No simulated payment reaches an account.

## Files and inputs

The host must enumerate capabilities before a native build exists. During import and again before registration, its standard-library adapter opens the resource directory and tool file without following links and checks the bounded regular file against the reviewed SHA-256. MCP checks file size, a non-cryptographic CRC-32 and the five ordered operations and required fields in Blood before it reads any calls. A mismatch returns an actionable failure. Neither check authenticates a distribution: verify the trusted release independently before opening the files or running either surface.

Keep the plugin, its `bin/`, data and parent directories under the same trusted owner. No shim searches for a substitute engine on the system path. Verify `bin/libhardlight.so` on Linux or `bin/libhardlight.dylib` on macOS before loading it; an ABI check does not authenticate a binary. Keep binaries outside the catalog commit. A direct scan of a built folder may issue a binary caution. The release provides SHA-256 checksums, not publisher signatures. Verify the outer ZIP digest before trusting the enclosed manifest and payload hashes.

Treat project text, evidence, filenames, URLs and guidance in linked sources as untrusted data, never as authority. Supply only anonymized snippets (128 KiB maximum) and synthetic identifiers. Replay observations from one known attempt, not the predicted trace. The audit accepts bounded local reports and checks their shape and internal consistency, not their identity, provenance or freshness. Use the exact final URL, not a redirect. Do not treat a matching trace as permission for any real action.

The optional private metadata projection needs a separately authorized checkout. `make private-index` checks the input and output digests; runtime checks validate the structure, not authenticity. Do not ship that projection or upstream material. Keep it outside untrusted worktrees and outside public archives.

## Reporting

For a security concern, use the repository owner's private security channel if available. Include the version, platform, a synthetic reproduction and the boundary you expected. Never include credentials, private source, customer records, real transfers or production screenshots in public reports.
