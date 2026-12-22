# Changelog

## 1.2.0 - 2026-12-22

- Continue an event on the new object after `instance_change` and keep functions declared in events callable (#956).
- Run modern script startup code and global pragmas before the first room. Improve constructor statics, nullish assignments and number formatting.
- Support more GameMaker functions, including `string_count`, `array_set`, `point_in_rectangle`, `object_get_name` and `sprite_exists`.
- Compile longer GML expressions without exhausting the Python stack. Report malformed numeric literals that could previously stall conversion.
- Consolidate GML translation and resource discovery, and update the pinned Pillow, certifi and setuptools dependencies.

## 1.1.0 - 2026-10-13

- Make converted games play like GameMaker: GameMaker's step order, depth-ordered drawing, mask-based collisions with both instances getting the event, tilemap collisions, views, the GUI layer and baked bitmap fonts (#953).
- Follow the runner on rooms, room changes, timelines, game speed, paths, Variable Definitions, instance deactivation, Clean Up and instance destruction.
- Match GameMaker values and GML: real division, epsilon comparisons, banker's rounding, int64 edge cases, `undefined` for unset values, `variable_instance_exists`, semicolon-less statements, macros, try/catch in methods and script functions registered at start-up.
- Speed up large rooms with per-object instance lists and cached collision boxes; Monophobia's busiest room runs at about 60 fps and all seven of its endings play through.
- Track the remaining parity work in #954.

## 1.0.0 - 2026-10-05

- Publish the 1.0 release with the conversion, generated-runtime, diagnostics, packaging and dependency fixes delivered throughout the 0.8 series.
- Include optional Codex-backed Deep conversion using an existing signed-in Codex account, alongside the documented GameMaker LTS 2026 and Godot 4.7.2 compatibility limits.
- Synchronize the source version, release examples and maintained Wiki documentation to 1.0.0.
- Retain the existing macOS distribution and serialized release publisher. Developer ID signing/notarization (#737) and expanded publisher queuing (#741) were closed as not planned.

## 0.8.48 - 2026-10-05

- Add a protected, main-only manual workflow that acquires exact-source Mac build inputs and retains verification-only signing evidence.
- Keep Developer ID signing, notarization and final-byte verification separate from release publication; signed release wiring still requires genuine native proof.

## 0.8.47 - 2026-10-04

- Reconcile architecture and testing checklists with the reviewed CLI, Godot, packaging, release-quality and diagnostic ownership features.
- Keep package-import cleanup and unrelated compatibility roadmap work explicitly incomplete.

## 0.8.46 - 2026-10-04

- Record four resource-index warnings as typed diagnostics before the original raw callback.
- Preserve atomic normalized-message deduplication, empty-message filtering, report bytes and callback failure ordering.

## 0.8.45 - 2026-10-04

- Route both missing-project.godot callbacks through the supplied diagnostic collector before raw delivery.
- Retain existing English/German classification, same-message report deduplication, callback exceptions and failed-operation results.

## 0.8.44 - 2026-10-04

- Record startup-scene warnings in the supplied diagnostic collector before delivering the original raw callback.
- Preserve warning text, callback order and exceptions, and wrapped or preseeded same-message report deduplication.

## 0.8.43 - 2026-10-04

- Require successful exact-source main quality workflows and every selected job before release publication.
- Retain native build and release preflight prerequisites with bounded read-only quality checks.

## 0.8.42 - 2026-10-04

- Add Python distribution metadata and installed `gm2godot` and `gm2godot-gui` launchers, with bundled GDScript, icons and language assets.
- Keep installed language preferences in the user's `~/.gm2godot` directory while retaining source and frozen application paths.

## 0.8.41 - 2026-10-04

- Reuse shared Godot smoke-test utilities in 44 more compatible modules while preserving live discovery, fixture bytes, assertions and skip policies.
- Keep specialized capability checks, process environments, working directories, timeouts and lifecycle handling with their existing test owners.

## 0.8.40 - 2026-10-04

- Share Godot binary discovery, fixture text writing and standard headless scene invocation across six smoke-test modules while preserving their fixtures and assertions.
- Verify live discovery priority, file-write failures and caller-controlled process results and timeouts.

## 0.8.39 - 2026-10-04

- Enforce a fixed function-complexity threshold with individually reviewed removal plans and ceilings that must shrink when existing code improves.
- Reject new or increased complexity and stale exception records in the required local and Code Health checks.

## 0.8.38 - 2026-10-04

- Combine identical GML accessor branches in special-value detection and array assignment without changing emitted code.

## 0.8.37 - 2026-10-04

- Give CLI signal installation, restoration and cancellation state a dedicated typed session owner while preserving live bindings, summaries, reports and error precedence.

## 0.8.36 - 2026-10-04

- Simplify the README into a project overview with GUI and CLI getting-started instructions and links to detailed guides.
- Keep installation, compatibility and report guidance in the Wiki; preserve the existing development account in a separate document.

## 0.8.35 - 2026-10-04

- Give CLI report checkpointing, restoration and publication a dedicated typed owner while preserving report bytes, summaries, cancellation and error precedence.

## 0.8.34 - 2026-10-04

- Enforce 26 focused Ruff bug-risk rules locally and in CI with regression and suppression-bypass checks.
- Preserve explicit ZIP truncation and immutable default values; strengthen malformed Mac archive and room metadata assertions without changing conversion behavior.

## 0.8.33 - 2026-10-04

- Enforce Ruff import placement locally and in CI without new suppressions; preserve intentional repository-path setup and Godot discovery before runtime imports.
- Remove redundant event-test path injection and document repository-root unittest commands; retain existing test cases and standalone verifier entrypoints.

## 0.8.32 - 2026-10-04

- Enforce Ruff import sorting locally and in the required Code Health workflow; sort existing imports while preserving bootstrap, environment setup and local import stages.
- Document the tracked-source lint gate and test that unsorted imports cannot bypass CI through local configuration or suppression comments.

## 0.8.31 - 2026-10-04

- Complete the Included Files ownership refactor with dedicated planning, source access, worker, staging, locking, publication, recovery and driver modules behind the stable converter facade.
- Split Included Files tests by responsibility with shared fixtures and explicit native workflow selectors; enforce the complete dependency graph and transaction boundaries while preserving generated output and recovery behavior.

## 0.8.30 - 2026-10-04

- Separate included-files source snapshots, guarded filesystem mutations, canonical record I/O and recorded cleanup into dedicated owners while preserving transaction and recovery behavior.
- Verify live owner calls, bounded recovery records, durable quarantine hooks and borrowed POSIX descriptors and Windows bindings; retain existing transaction and Godot coverage.

## 0.8.29 - 2026-10-04

- Move included-files POSIX and Windows primitives behind a finite typed filesystem interface, preserving native flags, ownership and transaction behavior.
- Verify live native delegation, late platform selection, borrowed descriptors and Windows cleanup-parent lifecycle; keep existing recovery and transaction tests.

## 0.8.28 - 2026-10-04

- Separate included-files path validation, metadata checks and recovery codecs into dedicated owners, preserving conversion output and transaction guarantees.
- Keep recovery formats and canonical bytes unchanged; verify late owner calls, shared size limits, borrowed descriptors and acyclic helper dependencies.

## 0.8.27 - 2026-10-04

- Move included-files transaction records and constants into dedicated modules, preserving the converter API, helper patch points, and transaction behavior.
- Define the dependency boundary for these modules and verify facade identity, record reflection, and borrowed-descriptor ownership.

## 0.8.26 - 2026-10-04

- Finish the GameMaker JSON migration with consumed typed room, sequence, timeline and particle views, preserving each owner's field defaults, numeric rules and callback order.
- Remove the unbounded legacy JSON aliases and redundant transport casts; keep unknown source fields in recursive JSON raw metadata.
- Type generated reports and Deep inventory snapshots recursively while retaining their existing formats and conversion output.

## 0.8.25 - 2026-10-04

- Route the remaining GameMaker resource reads through the shared validated JSON boundary and consume typed sprite, object and resource-reference views, including existing animation-curve and extension models.
- Use typed font and sound registry planning at the original callback stages, retaining source validation, field defaults and generated output.
- Continue issue #797; nested resource consumers and final legacy JSON alias retirement remain follow-up work.

## 0.8.24 - 2026-10-04

- Route the shared resource reader through the validated GameMaker JSON boundary and extract typed parent metadata while preserving fresh reads, folder formatting and existing exception policies.
- Continue issue #797; remaining source readers, nested resource consumers and legacy JSON aliases still require migration. The current GameMaker decoding dialect retains nonfinite numeric values.

## 0.8.23 - 2026-10-04

- Share typed GameMaker tileset metadata between resource summaries and conversion, preserving sprite-reference diagnostics, ordered coercions, mutable metadata lists and generated output.
- Continue issue #797’s JSON migration; remaining resource readers, registry planning, legacy aliases and numeric-finiteness policy remain follow-up work.

## 0.8.22 - 2026-10-03

- Share typed GameMaker sound metadata between resource summaries and audio conversion, preserving source validation, ordered coercions, audio-group errors and fresh folder reads.
- Continue issue #797’s JSON migration; registry planning, remaining resource readers, legacy aliases and numeric-finiteness policy remain follow-up work.

## 0.8.21 - 2026-10-03

- Share typed GameMaker font metadata between aggregate parsing and font conversion, retaining unknown source fields, ordered converter coercions and fresh folder reads.
- Continue issue #797’s JSON migration; remaining resource readers, registry font planning, legacy aliases and numeric-finiteness policy remain follow-up work.

## 0.8.20 - 2026-10-03

- Share typed GameMaker path metadata between aggregate parsing and path output, preserving unknown fields, source rereads, generated bytes and existing numeric/error policies.
- Continue issue #797’s JSON migration; remaining resource readers, legacy aliases and numeric-finiteness policy remain follow-up work.

## 0.8.19 - 2026-10-03

- Add a shared recursive GameMaker JSON boundary and typed field accessors, preserving original source text and existing lenient decoding behavior.
- Migrate project manifests and fresh options validation to the typed boundary while retaining unknown metadata and existing diagnostics; remaining resource readers and legacy JSON aliases remain follow-up work in issue #797.

## 0.8.18 - 2026-10-03

- Reconcile contributor and installation guidance with the published native arm64 and Intel Mac downloads, and retain each release audit as version-specific evidence.

## 0.8.17 - 2026-10-03

- Publish separate native arm64 and x86_64 macOS ZIP/DMG pairs alongside Linux and Windows archives; require six canonical checksum rows and seven verified release assets.
- Select the matching canonical Mac ZIP in the updater, with a release-page fallback for unknown machines or missing, ambiguous, or invalid matches.

## 0.8.16 - 2026-10-03

- Build separate native arm64 and x86_64 macOS app, ZIP and DMG artifacts on matching runners and Python interpreters.
- Require matching bundle metadata and native inventories plus a bounded GUI launch from a fresh extraction of the final ZIP before CI upload; keep release publication blocked until the architecture-aware release contract in issue #857 is implemented.

## 0.8.15 - 2026-10-03

- Select Deep 0.2.2 for normal GUI and CLI downloads so new jobs receive the published Codex detection and account-status improvements.
- Preserve explicit manifest overrides and saved jobs pinned to their original verified installation when updating components.

## 0.8.14 - 2026-10-03

- Prove the native Intel Mac dependency graph on CPython 3.12.10 and retain the shared Mac version lock after byte-for-byte arm64/x64 reproduction.
- Commit four independently observed wheel hash locks and require matching native offline complete-graph proofs on pull requests and main.
- Add the Intel receipt and dependency snapshot lane, validate four original platform artifacts before submission, and document Intel source installation separately from packaged releases.

## 0.8.13 - 2026-10-03

- Verify every bundled macOS native binary and internal link across the app, ZIP, and DMG before upload; require the selected thin architecture and exact macOS 15.0 minimum policy.
- Bound archive inspection and private DMG copying, retain physical input bindings, and synchronize the installation guide’s GUI version example.

## 0.8.12 - 2026-10-02

- Enforce Ruff's complete E7 correctness family and replace assigned callbacks with typed functions while preserving provider binding and artifact mode restoration.

## 0.8.11 - 2026-10-02

- Enforce Ruff's ambiguous-variable rule after correcting eight local test bindings; retain the complete Pyflakes and fatal-error checks.
- Verify the locked Ruff test tool before full Linux discovery so the actual rule and bypass checks run in a clean environment.

## 0.8.10 - 2026-10-02

- Require native receipt publication tests in the Linux, macOS and Windows test and dependency-lock jobs, with exact test coverage and runtime receipts.
- Publish required-test and parity receipts through the anchored no-overwrite writer, preserving identical files and reporting interrupted or failed writes.

## 0.8.9 - 2026-10-02

- Bind Wiki publication to the reviewed source tree and exact pushed commit with concurrent update checks.

## 0.8.8 - 2026-10-02

- Preserve the supported GML transpiler facade while enforcing explicit phase boundaries and removing legacy private exports.

## 0.8.7 - 2026-10-02

- Add particle systems, types, and emitters to conversion-mismatch issue reporting and Wiki guidance.

## 0.8.6 - 2026-10-02

- Preserve captured Godot diagnostics when process-group cleanup fails, retain process ownership until signaling finishes, and bound reader shutdown and child reaping.

## 0.8.5 - 2026-10-02

- Release the Included Files project lock after interrupted recovery or snapshot capture, preserving the original failure when lock release also fails.

## 0.8.4 - 2026-10-02

- Pin urllib3 2.8.0 for runtime installs and refresh native dependency locks to fix the proxy TLS handling, chunked response buffering and deflate decoding vulnerabilities reported by Dependabot.

## 0.8.3 - 2026-10-02

- Detect local Codex installations for Deep conversion, including desktop app and common installation locations when the GUI has a minimal PATH, and allow a custom executable in setup, saved jobs and CLI preferences.
- Reuse Codex-managed ChatGPT or API key sign-in, show detected installation and account status, preserve the configured model provider, and disable Codex hooks, plugins, notifications and saved MCP servers for Deep sessions.

## 0.8.2 - 2026-10-02

- Reject non-object path resource rereads with a source-specific input error before writing any path output, while preserving skipped null, malformed and unreadable sources and existing conversion behavior.

## 0.8.1 - 2026-09-14

- Added a live Deep progress workspace with searchable agent, research and implementation lists, task details, saved findings and explicit attention states.
- Added adjustable research concurrency while a job runs, graceful pause and checkpoint recovery, and model switching after rate limits without discarding completed research.
- Replaced model ID guesswork with provider model discovery, authentication status and role-aware selection. Authenticated OpenCode Go installations prefer a discovered DeepSeek V4.1 Flash model for paid-provider jobs; free-only jobs retain verified free-model rules.
- Kept Settings accessible during conversion and fixed active conversion time so it continues across baseline, research and implementation while excluding paused and review time.
- Progress now retains fractional updates and displays percentages to two decimal places in ordinary and Deep conversion.

## 0.8.0 - 2026-09-14

- Added optional Deep conversion with a downloadable engine and bundled Node runtime. Ordinary conversion remains independent of AI accounts and tools; users do not need a second repository, Git or npm.
- Added provider and model selection for API providers, Codex, Claude Code and OpenCode, optional role overrides, private OpenCode installation, and evaluated automatic free-model selection without paid fallback.
- Added parallel project research with complete source-read receipts, dependency analysis, official GameMaker/Godot documentation citations, project contracts and actionable conversion instructions.
- Added plan review, bounded resumable jobs, progress and usage provenance, conservative accounting after interrupted model calls, and validated candidate output in a separate sibling directory.
- Added GUI and CLI setup, OS credential storage, versioned Python/TypeScript host contracts, checksum-verified extension installation and native Windows x64, macOS arm64 and Linux x64 bundle tests.
- Changed source or baseline requires a new research job. Free model availability can change; native-agent usage may be unknown. Reports distinguish simulated research, file accounting, conversion, engine checks and behavioral evidence.

## 0.7.74 - 2026-09-04

- Published the exact three-operation typed package-internal GML statement API: `collect_static_declarations`, `parse_gml_statements`, and `static_scope_id`. The frozen `GMLStatementRequest` names every orchestration input, the frozen `GMLStatementResult` makes emitted lines and final local, instance, scope, enum, and macro state explicit, and the frozen `ControlFlowCapture` replaces private cross-module control-flow state.
- Routed top-level orchestration and nested expression function bodies through the cycle-safe statement boundary while keeping parser cursors and matching, generated-name counters, recursive statement lowering, and static-declaration mechanics private. Mutable caller-visible instance-variable effects and shared enum/macro propagation retain their existing identities and behavior without adding a top-level facade export.
- Advanced the architecture baseline from 60 to 31 private edges and from 14 to 4 owner/consumer pairs while keeping all 60 production imports and all 4 remaining private production import edges, and reduced tracked private-usage suppressions from 8 to 3. Transpiled GDScript, ordering and indentation, source-map JSON, diagnostics and parser locations, static scope IDs, golden output, and all 74 facade exports/signatures remain unchanged.

## 0.7.73 - 2026-09-04

- Published the exact 17-operation typed package-internal GML expression API for parsing, normal and truthiness-aware emission, instance/constructor/static lowering, enum and constant validation, and direct-member/name-resolution queries while keeping recursive parser and emitter mechanics private.
- Replaced cross-phase raw expression-emission tuples with the frozen `GMLExpressionEmission` result, retained the canonical #816 AST union through its `GMLExpression` alias, and migrated all higher-level expression consumers without adding a top-level facade export.
- Advanced the architecture baseline from 96 to 60 private edges across 14 module pairs while keeping all 60 production imports, reducing private production import edges from 7 to 4 and tracked private-usage suppressions from 12 to 8, with generated bytes, diagnostics, locations, source maps, static IDs, golden output, and all 74 facade exports/signatures unchanged.

## 0.7.72 - 2026-09-04

- Published the exact 15-operation typed GML lexical phase API for complete-source and expression tokenization, both preprocessing contracts, identifier operations, and the shared ordinary, verbatim, and template-string operations while keeping cursor, numeric, delimiter, newline-search, and template-expression mechanics private.
- Migrated 15 higher-level source modules to the lexical facade and advanced the architecture baseline from 135 to 96 private edges across 32 module pairs, while keeping all 60 production imports and reducing private production import edges from 16 to 7 and tracked private-usage suppressions from 15 to 12.
- Preserved preprocessed bytes and layout, exact token values and locations, identifier diagnostics, exception text and locations, source maps, transpiled GDScript, golden output, shared model identities, and all 74 top-level facade exports and signatures.

## 0.7.71 - 2026-09-04

- Published the exact 64-name GML language-metadata surface with `Final` annotations, read-only mapping proxies, frozen sets, and immutable registry values, retaining only `_BUILTIN_VARIABLE_REGISTRY` as the private facade compatibility alias assigned to #820.
- Migrated all 13 production consumers to the public names and advanced the architecture baseline from 209 to 135 private edges across 53 module pairs, while keeping 60 production imports and reducing private production import edges from 22 to 16 and private-usage suppressions from 17 to 15.
- Preserved preprocessed source, token values and locations, transpiled GDScript, source-map JSON, diagnostics, parser errors, golden output, runtime bytes, top-level facade exports, and signatures while making the shared metadata immutable.

## 0.7.70 - 2026-09-04

- Replaced the mutable GameMaker monthly-manual root in generated GML compatibility evidence with one canonical `https://manual.gamemaker.io/lts/en/` source shared by API entries, manual-scope entries, function descriptors, and the runtime API index.
- Verified all 233 referenced evidence topics against the 3,311-topic official GameMaker LTS 2026 manual tree pinned at commit `bb7dc2165b6bd77eedfe4dd5afe3445ef53a4601`, remapping monthly-only paths to exact LTS topics or explicitly documented compatibility-extension fallbacks.
- Intentionally changed evidence-link/report bytes while preserving support classifications, lowering, diagnostics semantics, generated GDScript/resource bytes, runtime behavior, GameMaker fixture revisions, and exact Godot `4.7.2.stable.official.ed1daf0bf` validation.

## 0.7.69 - 2026-09-04

- Retargeted generated output and runtime validation to exact Godot `4.7.2.stable.official.ed1daf0bf`, with the official Linux archive and SHA-256 pinned in both Godot workflows.
- Made every workflow installation fail closed on the complete engine build string and updated live guards, assertions, diagnostics, policies, issue examples, and current documentation without changing the Godot 4.7 project feature.
- Preserved generated GDScript/resource bytes, golden snapshots, GameMaker LTS 2026 fixture revisions, conversion counts, diagnostic codes/counts/semantics, resource loading, and runtime behavior; only required target-version labels now name 4.7.2, while prior 4.7.1 release records remain historical evidence.

## 0.7.68 - 2026-09-03

- Bound dependency-receipt publication to the physical filesystem root and every output ancestor, creating missing parents only through retained descriptors or handles.
- Added identical-only publication with private staging, no-replace installation, exact byte/mode/link/identity verification, and fail-closed cleanup across POSIX, macOS ACLs, and modeled Windows mutation boundaries.
- Preserved receipt schemas, dependency resolution, GameMaker LTS 2026 conversion behavior, and generated Godot output; native Windows proof remains isolated in its dedicated follow-up gate.

## 0.7.67 - 2026-09-03

- Extracted dependency snapshot publication into one private, stdlib-only anchored byte publisher loaded directly from its sibling path in isolated mode.
- Preserved snapshot JSON bytes, containment rules, no-overwrite behavior, stable error codes, and POSIX and Windows anchoring while expanding direct and isolated-loader coverage.
- Kept GameMaker LTS 2026 conversion behavior and exact Godot 4.7.1 output unchanged.

## 0.7.66 - 2026-09-03

- Enabled Ruff's complete Pyflakes (`F`) rule family while retaining the existing fatal-error checks, and added executable policy coverage that rejects whole-family, individual-rule, per-file, and `ALL` escapes.
- Removed one duplicate identical manifest key and nine redundant constant f-string prefixes without changing generated sprite scenes, project settings, manifest output, or GUI presentation.
- Documented the enforced lint policy and kept GameMaker LTS 2026 conversion behavior plus exact Godot 4.7.1 output unchanged.

## 0.7.65 - 2026-09-03

- Reused retained, verified Windows cleanup-parent bindings across present Included Files trees instead of recapturing and reverifying the same ancestor chain for every child.
- Made nested Windows cleanup perform an iterative full-tree preflight followed by bottom-up removal with live native handles bounded by directory depth, while preserving exact identity, no-follow, reparse/junction, mount, hard-link, digest, read-only, relocation/replacement, tombstone, and rollback defenses.
- Added deterministic flat, nested, and deep-tree operation-count and adversarial coverage for the optimized fallback while preserving GameMaker LTS 2026 conversion behavior and exact Godot 4.7.1 output.

## 0.7.64 - 2026-09-03

- Documented `particles/` and `particlesystems/` in the complete generated-project tree and converter-managed output-root list.
- Bound the marked canonical Wiki list to the production `MANAGED_OUTPUT_DIRECTORIES` order with an executable documentation-health check so future ownership changes cannot silently drift from user guidance.
- Kept GameMaker LTS 2026 conversion behavior and exact Godot 4.7.1 output unchanged while preparing the reviewed Wiki source for publication.

## 0.7.63 - 2026-09-03

- Normalized only CRLF and lone-CR line endings when the privileged dependency-submission validator compares native lock artifacts with canonical Git blob bytes.
- Kept native receipt hashes bound to the exact generated bytes and continued rejecting every non-newline content, provenance, pin, and ordering difference.
- Added executable LF, CRLF, lone-CR, and content-mutation coverage while preserving GameMaker LTS 2026 conversion behavior and exact Godot 4.7.1 output.

## 0.7.62 - 2026-09-02

- Made `requirements-bootstrap.txt` the single reviewed source for the exact pip/pip-tools pair, moved generated native constraints to Dependabot-invisible `.lock` paths, and limited bot bootstrap proposals to that authored source.
- Added fail-closed stable and source-transition preflights plus a native compatibility probe that installs, verifies, and self-hosts the proposed pair before generating complete Linux, macOS, or Windows dependency graphs.
- Preserved transitive vulnerability coverage with verified per-platform dependency snapshots submitted only from successful main-branch native-lock runs, while retaining mandatory candidate, self-host, two-clean-install, receipt, GameMaker LTS 2026, and exact Godot 4.7.1 gates.

## 0.7.61 - 2026-09-02

- Made intentional Linux packaged-GUI timeout and cleanup tests wait for a bounded child PID readiness receipt before starting their short runtime deadline.
- Moved receipt and loader-diagnostic policy coverage to direct deterministic helpers while retaining representative real-process, process-group, output-limit, and Xvfb integration coverage under a named 15-second non-timeout budget.
- Kept the production Linux release verifier fail-closed at 60 seconds and preserved GameMaker LTS 2026 conversion behavior plus exact Godot 4.7.1 output.

## 0.7.60 - 2026-09-02

- Raised only the native Windows managed-output crash-recovery job timeout from 20 to 30 minutes so its exhaustive subprocess matrix has room for normal runner variance.
- Kept the Windows artifact-transaction and Included Files scale jobs at 20 minutes, with workflow policy tests enforcing exactly one top-level timeout for each shard.
- Preserved GameMaker LTS 2026 conversion behavior and exact Godot 4.7.1 output while changing CI scheduling only.

## 0.7.59 - 2026-09-02

- Performed one final nonblocking Godot-output read attempt when validation shutdown begins, so buffered warning/error diagnostics cannot be mistaken for clean import-only timeouts.
- Kept shutdown bounded for inherited or continuously writing stdout descendants, and surfaced timeout-path reader errors as capture failures with their original cause.
- Added deterministic deferred-reader, error-injection, timeout-diagnostic, and continuous-writer coverage while preserving GameMaker LTS 2026 conversion behavior and exact Godot 4.7.1 output.

## 0.7.58 - 2026-09-02

- Revalidated every staged artifact backup after its observable hook, across the complete set before the first public mutation, and again at each commit boundary so in-place or identity-replacement tampering fails closed without changing public output.
- Made backup-hook failures durably remove only the exact owned private stage, preserve changed or same-name replacement paths for inspection, and surface incomplete publication, restoration, or stale-artifact cleanup instead of returning success.
- Preserved established operation-versus-control-flow precedence while retaining later cleanup context, with focused ordinary-exception, `KeyboardInterrupt`, `SystemExit`, multi-entry, durability, recovery, and native Windows coverage; GameMaker LTS 2026 conversion and exact Godot 4.7.1 output remain unchanged.

## 0.7.57 - 2026-09-02

- Upgraded the reviewed bootstrap toolchain atomically to `pip==26.2.1` and `pip-tools==7.6.1`, covering the pip 26.2 security fixes and the matching pip-tools compatibility release across every live build, CI, policy, and documentation surface.
- Regenerated the Linux x64, macOS arm64, and Windows x64 constraints on their exact native Python baselines, with candidate/self-hosted equality and two identical clean-install receipts per platform.
- Retained the trusted-index, isolated, no-cache, wheel-only installation policy, documented the explicit build-constraint requirement for any future source-build path, and left GameMaker LTS 2026 conversion behavior plus exact Godot 4.7.1 output unchanged.

## 0.7.56 - 2026-09-02

- Preserved the exact first `KeyboardInterrupt` or `SystemExit` object through artifact publication, restoration, rollback, and cleanup instead of replacing the control signal with an aggregate `OSError`.
- Kept deterministic chronological precedence while attaching later rollback and cleanup failures as notes, and completed mutation ownership plus required durability work before re-raising a post-operation control signal.
- Retained ordinary-exception aggregation and rollback compatibility across present and absent publication, both rollback directions, recovery cleanup, and native Windows behavior with focused identity and failure-order coverage.

## 0.7.55 - 2026-09-02

- Revalidated the immutable staged source and expected destination identity, mode, bytes, and SHA-256 after the observable replace/unlink hook and immediately before each namespace mutation.
- Made publish, absent publish, restore displacement, and both rollback directions preserve same-inode external changes while retaining exact recovery material when a safe rollback cannot proceed.
- Preserved deliberate native-Windows writable-mode preparation and restored the original mode through hard-link races, with deterministic equal-size, restored-mtime, constant-ctime, and native Windows transaction coverage.

## 0.7.54 - 2026-08-10

- Skipped recorded file cleanup below a directory that was already identity-verified absent after Included Files generation publication.
- Kept modeled Windows fallback ancestor work constant across flat absent subtrees instead of repeating missing-parent state probes for every recorded descendant.
- Added deterministic operation-count coverage across different entry counts and preserved any directory that reappears after the absence proof as unknown external state.

## 0.7.53 - 2026-08-03

- Split the native Windows 10,000-entry Included Files stress test from the broader artifact-transaction suite so both retain substantial margin under the unchanged 20-minute timeout.
- Kept ordinary and local unittest discovery running the scale test while allowing only its paired GitHub Actions job to skip that exact case.
- Added a fail-closed dedicated runner that requires exactly one executed passing scale test with zero skips, plus workflow-policy coverage for the pinned Windows runner, Python, dependency constraints, timeout, flags, and locked invocation.

## 0.7.52 - 2026-07-23

- Extracted dependency-only `shared_models`, `expression_models`, and `result_models` owners for cross-phase tokens/context/static metadata, the complete expression AST union, and preprocessing/diagnostic/source-map/transpile results.
- Migrated phase, converter, and test consumers to non-underscore typed exports while retaining only the frozen top-level facade's private model aliases for #820; the #815 baseline dropped exactly 120 internal private model edges and replaced four production private model imports.
- Preserved dataclass fields, defaults, frozen/equality behavior, error locations/messages, result serialization, supported facade identities/signatures, transpiled GDScript, source maps, diagnostics, and generated project output while removing four model-only private-usage suppressions.

## 0.7.51 - 2026-07-23

- Added an AST-based GML transpiler boundary inventory covering every private facade/phase imported-name edge and every production import from the facade or phase package, with exact owner, consumer, classification, and staged #816–#820 disposition.
- Froze the 44 supported non-underscore facade exports and callable signatures separately from 30 legacy private exports, and made new, missing, stale, or unclassified boundary edges fail focused architecture tests.
- Recorded the transitional private-usage suppressions without broadening them and documented the no-growth baseline and ordered migration non-goals; transpilation, diagnostics, source maps, and generated project output remain unchanged.

## 0.7.50 - 2026-07-23

- Added pinned coverage.py line and branch measurement for `main.py`, `src/`, and maintained `scripts/`, collecting the existing full unittest suite once and publishing JSON and Cobertura XML reports from required pull-request CI.
- Enforced the measured clean-main overall floor plus separate converter-orchestration, manifest/diagnostic, project-parsing, and GML-transpiler line and branch floors with exact production-source inventory validation and actionable diagnostics.
- Added controlled below-floor, source-scope, branch-configuration, dependency-lock, workflow, and artifact-publication tests, plus contributor guidance for reproducing and intentionally raising the reviewed floors.

## 0.7.49 - 2026-07-22

- Expanded the clickable release-notes view from the latest release to the ten newest published GitHub release changelogs, each labeled and linked to its release.
- Added a localized **Show more** action that requests subsequent ten-release pages, appends them without discarding visible history, and remains retryable after a transient failure.
- Added strict GitHub response validation plus focused network, pagination, rendering, localization, and failure-preservation tests.

## 0.7.48 - 2026-07-22

- Replaced heuristic shader substitutions with a tokenized GameMaker GLSL ES declaration parser that handles multi-line, array, and comma-separated attributes, varyings, uniforms, constants, and precision declarations before merging paired stages.
- Mapped supported 2D position, colour, texture-coordinate, base-texture, varying, and world/view/projection semantics to Godot 4.7.1 CanvasItem shaders while retaining custom uniforms instead of guessing time semantics.
- Added source-linked fail-closed diagnostics and failed-resource accounting for unsupported attributes, matrix/clip-space paths, scalar matrix constructors, Godot built-in name collisions, preprocessor directives, conflicting declarations/functions, and unlinked varyings, plus a provenance-pinned real shader corpus compiled and loaded by exact Godot 4.7.1.

## 0.7.47 - 2026-07-22

- Converted supported authored GameMaker sprite, instance, audio, text, nested-sequence, and audio-effect tracks into deterministic managed sequence descriptors with ordered asset/parameter keys, assign/linear interpolation, transforms, playback speed modes, draw order, and nested runtime evaluation.
- Converted sequence moments and broadcast keyframes plus legacy timeline GML moments into deterministic GameMaker frame order, including broadcast `event_data`, eager object-track creation, managed per-track audio buses/effects, and exact cleanup.
- Added source-linked partial-conversion diagnostics for every unsupported sequence track/key/effect or timeline action type, mixed current-LTS fixtures, and exact Godot 4.7.1 resource/playback/order coverage. Runtime-authored tracks, object overrides, animation-curve keys, clip masks/groups, particle sequence tracks, and unmapped audio/text effects remain explicit non-goals.

## 0.7.46 - 2026-07-22

- Converted authored GameMaker particle systems into stable generated Godot resources and normalized runtime descriptors for embedded particle types, emitters, origins, draw order, regions, timing, secondary-spawn metadata, and supported visual properties.
- Instantiated asset-backed particle systems from GML and room particle-layer elements with preserved layer visibility/depth and element transforms, mapped lifetime, shape, motion, colour/alpha, scale, textures, blend and stream/burst behavior to Godot 4.7.1 particles, and cleaned up room-owned systems, emitters, types, and nodes.
- Added source-linked diagnostics for unsupported attractor, destroyer, deflector, and changer data plus a current authored asset/room fixture and exact Godot 4.7.1 descriptor, lifecycle, and leak coverage.

## 0.7.45 - 2026-07-22

- Converted GameMaker Precise masks into alpha-tolerance-clipped pixel geometry, compositing all subimages for static masks and generating independently switchable geometry for Precise Per Frame sprites.
- Kept active masks aligned with sprite origin, frame, `sprite_index`, `image_index`, scale, and rotation, and made collision events, movement checks, and point/rectangle/line/circle query variants consume the same transformed geometry.
- Added structured safe-fallback diagnostics for masks that cannot be represented exactly plus focused conversion tests and an exact Godot 4.7.1 fixture distinguishing rectangle, static precise, and per-frame outcomes.

## 0.7.44 - 2026-07-22

- Made generated bound methods receive invocation-time `other` from the calling `self` through nested dynamic calls, `method_call`, script dispatch, and array/struct callbacks instead of retaining declaration-time scope.
- Replaced custom-versus-standard `Callable` arity inference with explicit generated receiver metadata, preserved that metadata when rebinding script references and constructors, and fail closed when an unmarked custom Godot callable cannot be safely rebound.
- Added a focused GameMaker fixture plus exact Godot 4.7.1 coverage for nested `self`/`other`, normal and rebound script calls, callback context, constructor `other`, single receiver injection, generated output, and unsupported metadata paths.

## 0.7.43 - 2026-07-21

- Added explicit logical output ownership for objects, rooms, sprites, shaders, and timeline action scripts; selected converters now rebuild those outputs from the authoritative YYP instead of carrying their prior inventory entries into a successful or partial candidate.
- Made successful publication delete unavailable, blocked, skipped, and removed resources through the existing recoverable old-or-new transaction, reconcile aggregate registry/manifest references to the frozen files that remain, and clear only a stale GM2Godot-managed room startup scene.
- Added repeat-conversion, source-loss, transpile-blocker, multi-file cleanup, cancellation, rollback, fail-closed user-file, disabled-converter compatibility, and exact Godot 4.7.1 validation coverage without changing failed/cancelled preservation or unrelated-file guarantees.

## 0.7.42 - 2026-07-21

- Added a classified, deterministic subprocess hard-exit matrix over real project-setting, script, object, registry, canonical-evidence, forward commit, reverse rollback, restart recovery, and private cleanup boundaries; every interruption now proves an exact inventory/manifest/attempt-consistent previous or desired generation and idempotent recovery.
- Made crash-interrupted cleanup remove only the journal-identity-bound detached stage on restart, including read-only native Windows trees, and made repeated pre-commit recovery accept an already-removed created directory only after every managed transition verifies the complete prior generation.
- Added strict real-mutation recovery-artifact, ambiguity, independent recovery-failure, CLI `SIGINT`, GUI stop-event, direct-library cancellation, same-filesystem, Linux bind-mount, Windows junction/reparse/write-through, and native Linux/macOS/Windows CI gates while retaining the #715 stale-resource policy and live-writer guarantees as non-goals.

## 0.7.41 - 2026-07-21

- Routed `Converter.convert()`, GUI/library callers, CLI-managed reports, every selected converter and project-setting operation, architecture/diagnostic finalizers, inventory validation, and canonical-manifest construction through one destination-local managed-output workspace.
- Made runtime, cancellation, finalizer, staged-validation, and ordinary publication failures preserve the prior managed generation byte- and mode-exact while publishing only a separate attempt ledger whose preserved canonical output is transactionally verified; the final cooperative cancellation check now precedes the durable generation decision.
- Added real project-setting/script/registry mutation coverage for successful publication, failure rollback, cancellation during converter/finalizer/validation work, the pre-decision boundary, user sentinels, and native Windows integration, without adding the exhaustive hard-exit matrix or stale logical-resource invalidation policy.

## 0.7.40 - 2026-07-21

- Added a destination-wide publisher that consumes one verified `ManagedOutputWorkspace` and frozen previous/desired inventories, durably journals identity-bound same-filesystem stages and backups before public mutation, installs managed creates/replacements/removals with canonical attempt/manifest evidence last, and selects the complete new generation through one durable commit pointer.
- Added reverse ordinary rollback and idempotent pre-/post-decision recovery with byte- and mode-exact verification, attempt-only publication after prior-generation verification, strict bounded records, and a separate machine-readable recovery artifact that preserves ambiguous material and reports the transaction, affected paths, selected generation, and safe retry action.
- Added focused synthetic multi-directory, stage/commit/rollback/cleanup failure, recovery retry, concurrent replacement, no-follow, symlink, hard-link, mount, POSIX directory-swap, native Windows junction/read-only/write-through, bounded-parser, and deterministic evidence coverage without routing production converters or implementing stale logical-resource cleanup.

## 0.7.39 - 2026-07-21

- Added one immutable, deterministically sorted managed-generation inventory with normalized destination-relative paths, output kinds, converter-step or explicit shared ownership, byte counts, SHA-256 receipts, and exact rollback modes.
- Made format-v2 canonical manifests render their additive format-v1 `generation_inventory` and complete backward-compatible `generated_files` view from the same frozen model, including disabled-converter carry-forward and jointly managed `project.godot`, while excluding attempt, lock, recovery, workspace, `.godot/`, and unrelated state.
- Added bounded legacy-manifest migration, pre/post-publication digest validation, and focused ordering, worker-count, separator, repeated-run, `--only`, collision, malformed/oversized, same-size mutation, POSIX link/mount, and native Windows junction/read-only coverage without routing converters to staging or implementing destination-wide commit/recovery.

## 0.7.38 - 2026-07-20

- Added a reusable destination-wide managed-output workspace session with a non-blocking operating-system lock, destination-local private stages, explicit same-filesystem proof, and retained no-follow destination, staging-parent, and stage bindings.
- Added exact allowlist snapshot and streaming-copy primitives plus bounded identity-bound ownership markers and fail-closed cleanup that preserves redirected, mounted, hard-linked, replaced, or unknown lookalike state without changing public destination bytes or modes.
- Added focused cancellation, staging-failure, lock-contention, cleanup-retry, POSIX path-swap/symlink/hard-link/mount, and native Windows junction/read-only coverage while preserving GameMaker LTS 2026 and exact Godot 4.7.1 behavior; production converters are intentionally not routed through this foundation yet.

## 0.7.37 - 2026-07-20

- Moved format-v2 Included File integrity establishment into the generated `GMRuntime` autoload startup, before script initialization or the main scene, so normal exact-path, canonical-path, `file_exists`, text-read, and buffer-load calls perform no full-payload checksum.
- Made startup verification an all-or-nothing generation gate with deterministic sequential 1 MiB SHA-256 chunks, bounded memory, strict registry receipts, and fail-closed handling for missing, malformed, incomplete, or same-size-modified loose payloads.
- Added a deterministic 64 MiB first-access measurement, pre-trust mutation and missing-registry adversarial coverage, and exact Godot 4.7.1/GameMaker LTS 2026 validation.

## 0.7.36 - 2026-07-20

- Reused immutable source and staged-output content receipts during changed Included Files publication while binding them to the exact source path and handle, assigned path, output identities, transaction, and generation.
- Retained final source and published-tree SHA-256 validation before the commit marker, so same-size mutation, replacement, redirection, mount, hard-link, and directory-swap failures still restore the previous complete root/registry generation.
- Bounded the deterministic 64 MiB changed-payload path to at most 8x payload reads while retaining the existing 5x initial and 4x unchanged bounds, with focused receipt-boundary, rollback, and exact Godot 4.7.1/GameMaker LTS 2026 coverage.

## 0.7.35 - 2026-07-20

- Added deterministic format-v2 Included Files recovery records with compact fixed-width tree rows while retaining strict canonical parsing and recovery for existing format-v1 journals and commit markers.
- Preflighted the byte-exact journal and commit serialization before creating a payload stage, publishing recovery state, or changing the public generation, without increasing the 16 MiB canonical-record limit.
- Added malformed and bounded-parser coverage, old/new-format interruption recovery at every publication boundary, a deterministic 13,866,493-byte changed-generation preflight, and 10,000-file publication/recovery under exact Godot 4.7.1 and GameMaker LTS 2026 validation.

## 0.7.34 - 2026-07-20

- Replaced recursively nested ancestor checks during descriptor-pinned Included Files capture with direct parent/child verification over the retained descriptor chain, reducing binding work from quadratic to linear in tree depth.
- Applied equivalent current-directory identity verification to the path fallback used on native Windows while retaining no-follow opens, mount rejection, deterministic ordering, pre/post binding checks, and fail-closed handling of directory replacement and concurrent mutation.
- Added deterministic depth-scaling bounds, descriptor/fallback snapshot equivalence, deep ancestor-swap coverage, and exact GameMaker LTS 2026 and Godot 4.7.1 compatibility validation.

## 0.7.33 - 2026-07-20

- Bounded unchanged-generation receipt validation and changed-generation Included Files staging to at most twice the configured worker count, so future and submission bookkeeping no longer scales with the complete source set.
- Stopped admitting work after cancellation or the first observed terminal worker failure, then cancelled or drained only the bounded remainder while preserving the previous complete root/registry generation.
- Added a deterministic 10,000-source window probe, failure/cancellation admission tests, cross-worker output/receipt/diagnostic equivalence coverage, and exact Godot 4.7.1 and GameMaker LTS 2026 compatibility validation.

## 0.7.32 - 2026-07-19

- Published `conversion_attempt.json` and the optional canonical `conversion_manifest.json` as one recoverable generation using a durable transaction journal and persistent commit pointer while preserving both stable public paths and JSON schemas.
- Added a project-local operating-system lock, bounded canonical recovery records, strict legacy digest migration, and fail-closed handling for malformed, redirected, mounted, hard-linked, replaced, or unknown recovery state.
- Added POSIX and native Windows subprocess hard-exit coverage across every journal, artifact, pointer, rollback, and cleanup decision boundary, plus exact Godot 4.7.1 and GameMaker LTS 2026 compatibility validation.

## 0.7.31 - 2026-07-19

- Anchored the four CLI static compatibility reports to one shared verified-directory byte-artifact transaction for exact snapshots, private staging, backups, deterministic ordered commits, durability barriers, rollback, cleanup, and final receipt validation.
- Replaced destructive report-set invalidation with exact prior-byte and mode restoration after render, stage, replacement, sync, interruption, or validation failure, including portable mode preservation when descriptor chmod is unavailable.
- Added focused failure, ordering, hard-link, physical POSIX directory-replacement, native Windows relocation, and exact Godot 4.7.1 regression coverage while preserving the stable report paths and GameMaker LTS 2026 compatibility surface.

## 0.7.30 - 2026-07-19

- Anchored conversion-attempt and canonical-manifest staging, backup reads, attempt-first replacement, rollback, recovery retention, stale cleanup, durability barriers, and final receipts to one shared verified-directory byte-artifact transaction.
- Preserved stable artifact paths, exact modes, Windows read-only behavior, asset-registry revalidation, the `updated` / `preserved` / `absent` trust contract, and canonical SHA verification while rejecting physical directory replacement at every publication boundary.
- Added adversarial POSIX replacement and hard-link sentinel coverage across staging, backup, both commits, every sync, rollback, recovery and cleanup, plus native Windows relocation coverage and exact Godot 4.7.1 validation.

## 0.7.29 - 2026-07-19

- Anchored diagnostic JSON/Markdown capture, publication, restoration, invalidation, rollback, recovery retention and cleanup to the shared verified-directory byte-artifact transaction.
- Bound snapshots and receipts to both the report root and `gm2godot/` identities, with component-by-component creation and parent durability barriers for missing external report roots.
- Preserved stable paths, Markdown-first ordered commit, exact modes, read-only handling and ordinary-failure rollback; added physical replacement coverage across pair phases and documented that hard-crash pair atomicity remains future work.

## 0.7.28 - 2026-07-19

- Anchored architecture-policy publication and restoration to one retained destination-directory binding, using descriptor-relative POSIX operations, no-delete-share Win32 handles, write-through Windows moves, and an explicit verified-path fallback.
- Added a reusable ordered byte-artifact transaction with exact snapshots, receipts, modes, per-entry concurrency checks, reverse rollback continuation, recovery retention, cleanup, and write-through absence tombstones on Windows.
- Added adversarial directory-replacement, rollback, receipt-drift, read-only hardlink, native junction, relocation, Unicode long-path, and exact Godot 4.7.1 validation coverage.

## 0.7.27 - 2026-07-19

- Published the Included Files root and runtime registry as one journaled, recoverable generation: interruption before the durable commit marker restores the exact previous pair, while interruption after it verifies and finalizes the complete new pair on the next conversion.
- Serialized recovery and publication with a persistent project-local operating-system lock, durable POSIX directory synchronization and Windows write-through moves, strict size-bounded record recovery, cross-device and mount-boundary rejection, confined Windows recovery paths, and bounded-memory snapshot-driven tombstones that preserve unknown reserved-path replacements.
- Added format-v2 runtime registry content receipts so Godot 4.7.1 verifies each packaged file's byte count and SHA-256 before exposing it, plus subprocess hard-exit coverage across every forward publication boundary and the owned cleanup quarantine/removal boundaries.

## 0.7.26 - 2026-07-19
- Hardened native Windows Included Files cleanup so identity-verified read-only transaction files and directories are made writable only inside recoverable quarantine, with attributes restored when deletion fails and shared hard-link aliases preserved fail-closed.
- Added native NTFS junction and read-only transaction tests covering managed roots, nested trees, registry and staging directories, backup destinations, successful cleanup, commit failure, cancellation, and rollback.

## 0.7.25 - 2026-07-19

- Skipped unchanged Included Files publication only after the complete planned output topology, rendered registry bytes, and two stable source-content receipts match the descriptor-captured public generation.
- Kept the initial transaction at five full payload reads and bounded a deterministic 64 MiB unchanged generation to four, while pinned no-follow tree, registry, source-path, directory-identity, and final metadata checks make changed or concurrently mutated candidates use the normal transaction or fail closed without staging.

## 0.7.24 - 2026-07-19

- Reused attempt-local Included File receipts across asset-registry and manifest publication, reducing successful matching Included File validation from 12x payload reads to at most 6x while binding reuse to the exact source, generated output, assigned path, and output generation.
- Preserved final SHA-256 and path-versus-handle identity checks, with Win32 read handles denying concurrent write/delete sharing while the final receipts are hashed, so content mutation, path replacement, hard-link substitution, redirected paths, and directory swaps still fail closed.

## 0.7.23 - 2026-07-19

- Replaced read-only generated text outputs on Windows through identity-bound handles, no-replace quarantine moves, and POSIX-style read-only disposition without path-level chmod or cleanup races.
- Restored the exact prior identity and bytes on every pre-commit failure, preserved unknown namespace replacements, retained exact POSIX modes, and added native Windows coverage for the shared registry, group-report, and timeline writers.

## 0.7.22 - 2026-07-19

- Declared Ubuntu 24.04 x86_64 as the packaged Linux baseline, supplied QtGui's required EGL/GL providers and XCB libraries during dependency analysis, and intentionally excluded the unused Qt TIFF plugin whose obsolete `libtiff.so.5` ABI is unavailable on that baseline.
- Made the release build fail on unresolved shared-library warnings and validate the extracted Linux archive under the real `qxcb` platform in Xvfb, including bundled-library inventory, executable permissions, GUI readiness, fatal loader diagnostics, and bounded process cleanup.

## 0.7.21 - 2026-07-19

- Forwarded exact terminal conversion outcomes through the GUI worker so partial, failed, and cancelled runs no longer collapse into the green success state.
- Added localized resource-count and diagnostic-report guidance with distinct success, partial, failed, and cancelled presentation.

## 0.7.20 - 2026-07-19

- Stamped the macOS app bundle with the stable `land.infi.gm2godot` identifier and exact three-component release version from `src/version.py` for both its short and build versions.
- Added fail-closed metadata checks for the source `.app`, release ZIP, and DMG so inconsistent, missing, malformed, or placeholder bundle metadata stops artifact publication.

## 0.7.19 - 2026-07-19

- Pinned the complete CPython 3.12 runtime and tooling dependency graphs for the exact Linux x64, macOS arm64, and Windows x64 release tuples, with native pip-tools generation, self-hosted regeneration, strict installed-distribution receipts, `pip check`, and two fresh empty-cache installs per platform.
- Constrained every CI, release, Godot 4.7.1, GameMaker LTS 2026 fixture, and supported local-build install site to reviewed wheel-only pins; added fail-closed inventory and adversarial transitive-drift tests plus reproducible installation and refresh guidance.

## 0.7.18 - 2026-07-19

- Made each pre-mutation ownership gate tolerate only well-formed authenticated release listings whose exact-tag match set is temporarily empty, using seven bounded full-gate snapshots with exponential backoff; every retry revalidates the exact tag, run-owned draft by ID, uploaded asset prefix, published-tag absence, and complete draft-aware listing before any mutation.
- Persisted every empty-match retry, terminal visibility exhaustion, and nonempty identity drift decision in the ownership receipt while keeping foreign IDs, malformed responses, mutation failures, and ambiguous outcomes immediately terminal and never retrying uploads or publication.

## 0.7.17 - 2026-07-19

- Replaced the update-capable release action with a create-only publisher that seals the exact `main` event SHA and five local asset receipts, claims the tag through one validated `201 Created` response, and derives the only writable release ID from this run's validated draft-creation response.
- Bound every asset upload and finalization request to that run-owned numeric release ID, with draft-aware uniqueness, exact tag-target, owned-state, and uploaded-prefix gates before each mutation; collisions, ambiguous responses, and drift fail closed without retry, adoption, deletion, replacement, or automatic rollback.
- Added an atomic recovery receipt plus final release-by-ID, release-by-tag, tag, asset, and paginated uniqueness verification, and replaced the third-party publisher smoke with a local pre-network rejection check.

## 0.7.16 - 2026-07-18

- Added an operationally read-only audit for existing-tag release reruns: it requires one exact published release, verifies the exact five uploaded assets through independent paginated API state, downloads by asset ID into a private temporary directory, and checks sizes plus GitHub SHA-256 digests.
- Made the rerun audit enforce the canonical four-payload `SHA256SUMS` bytes, recheck the exact tag/release/asset receipt after downloads, fail closed on API/schema/download/concurrent-state errors, and leave builds and publication skipped.

## 0.7.15 - 2026-07-18

- Validated every release artifact ZIP member table against exact flat regular-file allowlists before extraction, rejecting unsafe or alternate-path metadata, duplicate, extra, symlink, directory, and special-file entries while preserving the verified payload bytes.

## 0.7.14 - 2026-07-18

- Added a deterministic `SHA256SUMS` release asset for the four final platform payloads, with fail-closed file validation and executable manifest regression coverage.

## 0.7.13 - 2026-07-18

- Upgraded archived GitHub Actions artifact transport to immutable `actions/upload-artifact` v7.0.1 across release builds, release smoke, and bounded LTS failure reports, preserving the verified nested archive layout consumed by the v8 downloader.

## 0.7.12 - 2026-07-18

- Added a pull-request-only release-action smoke that round-trips and verifies a deterministic artifact through the production pins, then proves the release publisher loaded and stopped at a credentialless pre-network boundary without changing tags or releases.

## 0.7.11 - 2026-07-18

- Enabled weekly Dependabot checks for SHA-pinned GitHub Actions while preserving immutable references and their same-line release-version comments.

## 0.7.10 - 2026-07-18

- Serialized the two-run workflow publisher race across tag checks, builds, and publication without blocking pull-request validation; the surviving waiter rechecks the exact tag, same-version release state detected without that tag fails before builds with manual-recovery guidance, and asset collisions are non-overwriting.

## 0.7.9 - 2026-07-18

- Made release reruns idempotent through an authoritative exact remote-tag check: existing versions skip builds and publication without changing assets, absent tags proceed, and lookup failures stop the workflow; updated maintainer guidance to match.

## 0.7.8 - 2026-07-18

- Aligned Included File emission, asset registry and conversion-manifest paths, and generated GML file APIs on `res://included_files/`, using GameMaker packaged-name normalization (ASCII `A`–`Z` to lowercase and spaces to underscores) with deterministic collision-safe suffixes and diagnostics.
- Preserved `user://gm2godot/`-first relative read precedence over packaged defaults and added exact Godot 4.7.1 end-to-end coverage for nested `file_exists()`, text-file reads, and `buffer_load()`.
- Confined Included File publication against redirected or non-regular destination paths, hardlink referent mutation, and tested late path swaps while preserving binary bytes and source metadata.
- Made Included File integrity checks portable across Windows path and handle metadata while retaining exact same-handle and SHA-256 source/output mutation detection, and expanded the native Windows transaction regression job.
- Made `res://included_files/` and its generated runtime registry one converter-owned output set whose previous pair survives ordinary conversion failures and cancellation. Its separate publication steps are not process-crash-atomic, so conversion must not run alongside a live game or another converter until [#727](https://github.com/Infiland/GM2Godot/issues/727) is implemented.

## 0.7.7 - 2026-07-18

- Upgraded the release-only artifact download action to immutable v8.0.1, retained fail-closed SHA-256 digest verification, and bypassed its deprecated Node extraction dependency before native archive extraction.
- Added regression coverage for the verified-archive download mode and the exact Linux, macOS, and Windows extraction layout consumed by the release publisher.

## 0.7.6 - 2026-07-18

- Pinned every GitHub Actions dependency to an immutable commit backed by a Node 24-native release, eliminating mutable tag drift and retired Node 20 runtime warnings.
- Added repository policy checks that reject unpinned or non-Node-24-native action references before workflow changes can merge.

## 0.7.5 - 2026-07-18

- Added reviewable GitHub Wiki sources with installation, conversion, compatibility, diagnostics, generated-runtime, contributor, and maintainer guidance for GameMaker LTS 2026 and Godot 4.7.1.
- Corrected stale destination, localization, UI, support, code-of-conduct, and license documentation, and added a versioned release/Wiki review checklist with local link coverage.

## 0.7.4 - 2026-07-18

- Added format-v2 trusted conversion manifests with terminal outcomes and plan-ordered requested, executed, completed, skipped, and failed step names for successful and partial conversions.
- Added a per-run `conversion_attempt.json` outcome ledger after destination preflight for success, partial, failure, and cancellation, preserving an existing canonical manifest as an explicitly unverified historical baseline after unsuccessful attempts.

## 0.7.3 - 2026-07-18

- Added explicit `success`, `partial`, `failed`, and `cancelled` conversion outcomes with machine-readable converter/resource counts, deterministic CLI summaries, and an opt-in for automation that accepts partial output.
- Hardened current GameMaker LTS resource accounting and output publication, including Included Files paths, extension and timeline collisions, reusable converter runs, and transactional no-follow report writes.

## 0.7.2 - 2026-07-17

- Confined nested GameMaker `.yy` sidecar and fallback-scan paths to the declared project root, rejecting traversal, absolute-path, drive-relative, NUL, and symlink escapes with source-linked diagnostics.

## 0.7.1 - 2026-07-17

- Added immutable GameMaker LTS 2026 SNAP and Adding fixtures to CI with exact Godot 4.7.1 conversion, generated-resource validation, short runtime boot checks, and bounded failure reports.

## 0.7.0 - 2026-07-17

- Retargeted generated projects and CI to GameMaker LTS 2026 and exact Godot 4.7.1 compatibility, with locally pinned SNAP and Adding fixture conversions and runtime boots used as release evidence.
- Expanded current GML syntax and runtime support for constructors, preprocessors, macros, enums, strings, arrays, data structures, top-level initialization, tilemaps, and source maps.
- Hardened deterministic asset output, project path containment, atomic manifests and project settings, update integrity, process shutdown, diagnostics, and CLI/GUI completion handling.
- Added broad unit and Godot-backed regression coverage for the completed compatibility-hardening work tracked by issues #653, #700, #701, and #703, plus foundations for the remaining follow-ups.

## 0.6.1 - 2026-05-28

- Added CLI version output, converter inventory discovery, JSON inventory output for automation, and direct `python -m src.cli` execution.
- Documented the new CLI commands and incremented the source version for issue #660.

## 0.6.0 - 2026-05-28

Milestone 7: GML Transpiler Part 2.

- Expanded current GMS2+ GML compatibility indexing, diagnostics, CLI reporting, source maps, runtime segment validation, and generated-output manifests.
- Added broad Part 2 transpiler/runtime coverage for value semantics, dynamic variables, accessors, constructors, control flow, macros, project metadata, rooms, layers, paths, tilesets, timelines, sequences, particles, async queues, draw phases, input events, collisions, data structures, files, buffers, networking, audio, cameras, display/window APIs, movement, physics, platform services, and runtime managers.
- Added pinned Godot smoke validation, external project conversion gates, golden conversion snapshots, Ruff code-health checks, fixture corpus coverage, architecture policy reports, and contributor/runtime documentation.
- Milestone audit: implementation issues #575 through #612 plus #642, #643, and #644 are closed and merged with green checks. The release PR closes the Milestone 7 master tracker (#574) and release issue (#613).
