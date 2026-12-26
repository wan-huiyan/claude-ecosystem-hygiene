# Claude Code Ecosystem Hygiene

> **Archived on 26 December 2026.** The plugins can still be installed and read, and the ones kept
> here get no more updates. context-police, memory-hygiene and test-effectiveness-auditor live in their own repositories, which
> go on: install them from there.

**Does your Claude Code setup improve results?** [`ab-harness`](plugins/ab-harness/) helps you find out: it
runs the same tasks with your setup and without it, then compares turns, tool calls, cost and the known
mistakes each side avoided. For people who have built up their own `CLAUDE.md`, skills, hooks and
memory, and want to know whether they help.

What it gives you. These figures are from one real run on one person's setup (2026-04-21, three tasks,
project names replaced):

| Three tasks in total | Without the setup | With it |
|---|---|---|
| Turns | 27 | 30 |
| Tool calls | 48 | 48 |
| Cost of the task runs | $0.71 | $1.00 |
| Known mistakes avoided | 2 of 3 | 3 of 3 |

The setup cost more and was not faster; it avoided one more mistake. Three hand-picked tasks, one run
each and keyword scoring make this a pilot, not proof. The full write-up, with its limits, is in
[`binary_ab_example.md`](plugins/ab-harness/examples/binary_ab_example.md); the run logs are not in this
repo. Before spending anything, a free script shows
[what each way of switching the setup off removes](plugins/ab-harness/examples/isolation_check_output.md).

[![license](https://img.shields.io/github/license/wan-huiyan/claude-ecosystem-hygiene)](LICENSE)
[![last commit](https://img.shields.io/github/last-commit/wan-huiyan/claude-ecosystem-hygiene)](https://github.com/wan-huiyan/claude-ecosystem-hygiene/commits)
[![Claude Code](https://img.shields.io/badge/Claude_Code-marketplace-orange)](https://claude.com/claude-code)

## The setup checks

For which skills get used and what they cost, run Claude Code's own `/skill-doctor` and `/doctor` first.
These five plugins check other things:

| Plugin | The question it answers | What it does |
|--------|-------------------------|--------------|
| [`ab-harness`](plugins/ab-harness/) | Does the setup improve results? | Runs each task with the setup on and off, or strips one layer at a time. **Costs money:** budget $10 or more and 30 minutes to 3 hours. |
| [`ecosystem-audit`](plugins/ecosystem-audit/) | What is stale or broken? | Checks memory, handoffs, ADRs, docs and worktrees, plus overlapping skills and skills that do not fire. Writes an HTML report ([example, made-up data](docs/demo-screenshot.png)). |
| [`doc-freshness-reverse-lint`](plugins/doc-freshness-reverse-lint/) | Do project docs still say what you have since ruled out? | When you add a "don't X" rule to `lessons.md`, `axioms.md` or a feedback file, lists the lines in `docs/` that still say X. Never edits. Needs a hook to run by itself (below). |
| [`context-police`](https://github.com/wan-huiyan/context-police) | How do I shrink the skill listing without deleting skills? | Hides skills per project or everywhere, and writes a recap of what it hid and why. Kept in [its own repo](https://github.com/wan-huiyan/context-police). |
| [`memory-hygiene`](https://github.com/wan-huiyan/memory-hygiene) | Is the memory system bloated or contradicting itself? | Audits `MEMORY.md`, axioms, lessons and ADRs. Kept in [its own repo](https://github.com/wan-huiyan/memory-hygiene). |

A common order: `/skill-doctor` to see what is used, `ab-harness` to see whether it helps,
`memory-hygiene` to prune, `doc-freshness-reverse-lint` to keep the project docs in step.

## Installation

```bash
claude plugin marketplace add wan-huiyan/claude-ecosystem-hygiene
claude plugin install ab-harness@claude-ecosystem-hygiene
claude plugin install ecosystem-audit@claude-ecosystem-hygiene
claude plugin install doc-freshness-reverse-lint@claude-ecosystem-hygiene
claude plugin install context-police@claude-ecosystem-hygiene
claude plugin install memory-hygiene@claude-ecosystem-hygiene
```

`memory-hygiene`, `context-police` and `test-effectiveness-auditor` are kept in their own
repos. This marketplace lists them and Claude Code fetches them from there.

### Or copy the skills by hand

```bash
git clone --depth 1 https://github.com/wan-huiyan/claude-ecosystem-hygiene.git /tmp/claude-ecosystem-hygiene
mkdir -p ~/.claude/skills
cp -R /tmp/claude-ecosystem-hygiene/plugins/ab-harness ~/.claude/skills/ab-harness
cp -R /tmp/claude-ecosystem-hygiene/plugins/ecosystem-audit ~/.claude/skills/ecosystem-audit
cp -R /tmp/claude-ecosystem-hygiene/plugins/doc-freshness-reverse-lint ~/.claude/skills/doc-freshness-reverse-lint
```

Two more come from their own repos:

```bash
mkdir -p ~/.claude/skills
git clone --depth 1 https://github.com/wan-huiyan/context-police.git /tmp/context-police
cp -R /tmp/context-police/plugins/context-police/skills/context-police ~/.claude/skills/context-police
git clone --depth 1 https://github.com/wan-huiyan/memory-hygiene.git /tmp/memory-hygiene
cp -R /tmp/memory-hygiene/plugins/memory-hygiene ~/.claude/skills/memory-hygiene
```

> **`doc-freshness-reverse-lint` needs a hook** to trigger automatically. After
> install, follow the `PostToolUse` hook wiring in its
> [README](plugins/doc-freshness-reverse-lint/README.md#hook-wiring-required-for-event-driven-mode)
> and put it in your `~/.claude/settings.json`. **Print the installed path first
> and paste that** — a hook `command` is a literal string, and a plugin install
> puts the dispatcher under `~/.claude/plugins/cache/…`, not under
> `~/.claude/skills/…`, so a hardcoded `~/.claude/skills/` path makes the hook
> fail silently. Without the hook, it still runs on demand via the weekly audit
> script — you just lose the event-driven surfacing.

## Also here

These check your project's tests or help you publish plugins. They are not setup checks.

| Plugin | What it does |
|--------|--------------|
| [`test-effectiveness-auditor`](https://github.com/wan-huiyan/test-effectiveness-auditor) | Would today's tests catch an old bug if it came back? Undoes past fixes on current code and reports caught, missed or could not apply. Kept in [its own repo](https://github.com/wan-huiyan/test-effectiveness-auditor). |
| [`green-gate-never-examined-the-case`](plugins/green-gate-never-examined-the-case/) | A check that reported clean without looking at the case it exists for. Five ways this happens and a review checklist. |
| [`plugin-repo-ci-release`](plugins/plugin-repo-ci-release/) | A structure validator on every pull request, and a GitHub Release whenever `VERSION` changes, for a plugin marketplace repo. |

```bash
claude plugin install test-effectiveness-auditor@claude-ecosystem-hygiene
claude plugin install green-gate-never-examined-the-case@claude-ecosystem-hygiene
claude plugin install plugin-repo-ci-release@claude-ecosystem-hygiene
```

By hand:

```bash
git clone --depth 1 https://github.com/wan-huiyan/claude-ecosystem-hygiene.git /tmp/claude-ecosystem-hygiene-extra
mkdir -p ~/.claude/skills
cp -R /tmp/claude-ecosystem-hygiene-extra/plugins/green-gate-never-examined-the-case ~/.claude/skills/green-gate-never-examined-the-case
cp -R /tmp/claude-ecosystem-hygiene-extra/plugins/plugin-repo-ci-release ~/.claude/skills/plugin-repo-ci-release
git clone --depth 1 https://github.com/wan-huiyan/test-effectiveness-auditor.git /tmp/test-effectiveness-auditor
cp -R /tmp/test-effectiveness-auditor/plugins/test-effectiveness-auditor ~/.claude/skills/test-effectiveness-auditor
```

### Upgrading from 1.13 or earlier

- `claude-plugin-repo-ci-release` is now `plugin-repo-ci-release` (`claude plugin validate` reserves the
  `claude-` prefix). Run `claude plugin marketplace update claude-ecosystem-hygiene`, then start a new
  session: Claude Code moves an installed copy to the new name and keeps it enabled. If you copied it by
  hand, delete `~/.claude/skills/claude-plugin-repo-ci-release` and copy the new one.
- `repo-hygiene` and `skill-portfolio-repo-placement-scan` left the marketplace; their files are in
  [`archive/`](archive/). Placement is now part of the existence review in
  [agent-review-panel](https://github.com/wan-huiyan/agent-review-panel). An installed copy stays
  on your machine, turned off; `claude plugin uninstall <name>@claude-ecosystem-hygiene` removes it.

> **Moved:** `skill-trigger-eval-subprocess-blindness` lived here in v1.0.0 but has been
> folded into [`publish-skill`](https://github.com/wan-huiyan/publish-skill) as its note on testing
> when a skill triggers. Remove your old copy if you had it.

## What to do with A/B harness results

The A/B harness emits a ranked layer-contribution list — e.g., on one real run
(see [`plugins/ab-harness/examples/layered_ablation_example.md`](plugins/ab-harness/examples/layered_ablation_example.md))
only 2 of 10 ablated layers had measurable pitfall-prevention loss at n=1.
The other 8 were zero-delta strips. That's the signal `memory-hygiene` is
designed to consume:

- **Δ pitfalls = 0 AND Δ cost > 0 when stripped** → layer adds cost without catching anything on the measured task set. Candidate for consolidation.
- **Δ pitfalls < 0** → layer earned its keep. Keep (or invest more in it).
- **Δ pitfalls = 0 AND Δ cost ≤ 0 when stripped** → layer costs nothing to keep but didn't provably help either. Leave alone, re-evaluate next audit.

Remember the limitations: n=1 rankings tie within noise below the top two slots, and the task set upward-biases pitfall-prevention. Use the harness as evidence for pruning decisions, not proof.

## What the audit writes

When you ask Claude to audit your ecosystem, you get:

- **Markdown report** at `docs/handoffs/ecosystem_audit_report.md` with summary tables and cleanup actions
- **Interactive HTML report** at `docs/handoffs/ecosystem_audit_report.html` featuring:
  - Radar chart showing health % across 5 areas (memory, handoffs, ADRs, docs, worktrees)
  - Sortable tables per category
  - Priority-coded action cards (P0 red, P1 amber, P2 blue)
  - Ready-to-run cleanup script in a code block
- **Cleanup script** ready to paste into your terminal

## Decision Criteria

Thresholds in **bold** are grounded in published sources.
Thresholds in *italic* are practitioner heuristics — adjust for your domain.

| Metric | Threshold | Source |
|--------|-----------|--------|
| MEMORY.md bloat | **>200 lines = truncation risk** | Claude Code platform limit |
| Axioms count | **12 items max** | [Cowan (2001)](https://doi.org/10.1017/S0140525X01003922) — working memory capacity |
| Position decay in long context | **>30% accuracy loss mid-context** | [Liu et al. (2024) TACL](https://arxiv.org/abs/2307.03172) |
| Worktree "abandoned" | *unmerged + >14 days* | Practitioner heuristic |
| Session compression | *>30 days + >50 lines + unreferenced* | memory-hygiene convention |

## Limitations

- **No skill use counts.** The audit does not count which skills are used; `/skill-doctor` does.
- **No monthly automation.** The audit runs on demand. There's no built-in cron — if you want it scheduled, combine with the `schedule` skill.
- **Worktree lifecycle scoring is age-based.** A "hot" worktree on a 20-day-old branch that's actively being committed to gets scored as ABANDONED. The metric favors conventional workflows.
- **HTML template styling is opinionated.** The dark terminal theme (GitHub-dark background, Fira Code headings, teal accent) is intentional. Rewrite the template if you want a different aesthetic.
- **Not a replacement for `schliff:doctor` or individual skill tooling.** These checks cover ecosystem-level breadth. For per-skill structural quality, pair with [schliff](https://github.com/Zandereins/schliff).

## Related Skills & Sibling Repos

Two siblings are load-bearing, not just adjacent:

- **[session-handoff](https://github.com/wan-huiyan/session-handoff)** — The capture end of the pipeline, and a two-way dependency of this bundle. It doesn't just create the handoff docs that `ecosystem-audit` classifies: session-handoff **Phase 4 invokes `doc-freshness-reverse-lint`** at end-of-session (step 24 runs `reverse_lint.py` on every memory file touched; step 24b runs the skill-freshness audit when a SKILL.md was edited — that script ships with **session-handoff itself**, not with this bundle, so step 24b works normally; this bundle simply does not implement the equivalent mechanism 3), and **`memory-hygiene` v3.3 is the source-of-truth for the 7-bucket `docs/` taxonomy that session-handoff dispatches output into** (§1j) — while memory-hygiene in turn **invokes session-handoff's `label_audit.py`** for label-table integrity (§1i). Both directions degrade gracefully when the other side isn't installed, but you get the full loop only with both.
- **[token-torch](https://github.com/wan-huiyan/token-torch)** — A command that reads the same session logs and shows what each merged pull request cost at list prices. It does not measure catalog overhead; for that, use the count `context-police` prints before and after a clean-up.

**Pipeline:** `session-handoff` captures each session's output into the canonical `docs/` taxonomy → `memory-hygiene` prunes the persistent knowledge that accumulates there → `context-police` curates the always-injected skills catalog down to what earns its tokens → `token-torch` shows what the merged work cost.

Adjacent tooling:

- **[schliff](https://github.com/Zandereins/schliff)** — Per-skill structural quality scoring on 7 dimensions. Run it on the skills `/skill-doctor` flags to judge whether they're worth keeping.
- **[publish-skill](https://github.com/wan-huiyan/publish-skill)** — Runs every install line in a published repo's README, compares its version fields and release, and reports where your local copy differs.
- **[skill-anonymizer](https://github.com/wan-huiyan/skill-anonymizer)** — Scans skills for client-specific data and anonymizes them for safe public sharing.

### Shared internals contract

Every repo in this family depends on Claude Code internals — transcript JSONL schema, `~/.claude/projects/` layout, the MEMORY.md 200-line/25KB load limit, hook payload contracts, settings precedence, skill-listing budget defaults. These assumptions used to be hardcoded independently in each repo, with different staleness. They now live in one versioned reference: [`contracts/claude-code-internals.md`](contracts/claude-code-internals.md), each entry tagged docs-backed / observed / reverse-engineered with a verified-as-of date and re-verification steps. Run [`contracts/probe_internals.py`](contracts/probe_internals.py) against a live `~/.claude` to get an OK / DRIFT / UNKNOWN report on the locally-checkable subset. When a Claude Code release moves the ground, update the contract first, then propagate to token-torch, context-police, memory-hygiene, session-handoff, and this bundle's plugins.

## Quality Checklist

<details>
<summary>What this bundle guarantees</summary>

- [x] **No client data in any published artifact.** Examples use made-up or replaced project names.
- [x] **Canonical plugin layout.** `marketplace.json` in `.claude-plugin/`, plugin manifests in `plugins/<name>/.claude-plugin/plugin.json`, source paths start with `./plugins/`, except the three plugins fetched from their own repos (`git-subdir`). Folders in `archive/` are not listed.
- [x] **Per-plugin version tracking.** Each plugin has independent `version` in `plugin.json` and marketplace entry.
- [x] **Every skill description fits the skill-listing cap.** CI runs `.github/scripts/check_skill_descriptions.py` (vendored from [`context-police`](https://github.com/wan-huiyan/context-police)) — over `skillListingMaxDescChars` (1536) the harness keeps `full[:1535]` and appends an ellipsis, so every trigger phrase past the cut is silently dead. It covers the skills kept in this repo, not the three fetched from their own repos. **Necessary, not sufficient:** under the cap means *not truncated*, not *guaranteed visible* — `skillListingBudgetFraction` (1% of context) is shared across every installed skill and collapses descriptions to bare names by usage rank when the whole listing is over budget.
- [x] **MIT licensed.** Free to fork, modify, and redistribute.
- [x] **Published thresholds are cited.** Cowan, Liu et al., and platform limits link to sources. Heuristics are labeled as such.
- [x] **The HTML report is one file.** It loads its fonts from Google Fonts.

</details>

## Version History

- **v1.14.2** (2026-12-24) — Shorter descriptions for the five plugins kept here: 5,745 to 3,589 characters, which every session loads. The quoted trigger phrases are all still there. `ab-harness` 1.2.3, `doc-freshness-reverse-lint` 1.4.1, `ecosystem-audit` 1.3.1, `green-gate-never-examined-the-case` 1.0.2, `plugin-repo-ci-release` 1.1.2.
- **v1.14.1** (2026-12-24) — `plugin-repo-ci-release` 1.1.1 stages the files it adds by name instead of `git add -A`, which could publish stray files.
- **v1.14.0** (2026-12-24) — The setup checks are the product: `ab-harness`, `ecosystem-audit`, `doc-freshness-reverse-lint`, `context-police` and `memory-hygiene`. `ecosystem-audit` 1.3.0 leaves skill use and cost to Claude Code's `/skill-doctor` and `/doctor`, and its example report is updated for the five areas. `claude-plugin-repo-ci-release` is renamed to `plugin-repo-ci-release` (1.1.0), whose validator now rejects reserved plugin names. `repo-hygiene` and `skill-portfolio-repo-placement-scan` are moved to `archive/`; placement lives on in `agent-review-panel`. `ab-harness` 1.2.2 takes use counts from `/skill-doctor`.

- **v1.13.0** (2026-12-23) — `memory-hygiene`, `context-police` and `test-effectiveness-auditor` are no longer copied into this repo. The marketplace now points at their own repos, under the same plugin names, so existing installs keep working. The three weekly copy workflows are removed. `ab-harness` 1.2.1 adds a free check of what `--safe-mode`, `--bare` and an empty config folder each remove. `ecosystem-audit` 1.2.4 drops pointers to ab-harness sections that do not exist. `repo-hygiene` 1.2.1 replaces example figures with placeholders.

- **v1.12.0** (2026-08-12) — **The release workflow's `paths: ['VERSION']` filter is gone, and a gate now asserts that a release was actually cut.** v1.11.0 recorded this repo as carrying instance 5 of `green-gate-never-examined-the-case` and left the fix out; this is the fix. **The cost here was and remains nil, re-verified rather than inherited:** `309d720` (2026-05-29) introduced `VERSION` and `release.yml` in the *same* commit at `VERSION=1.7.0`, and all nine values VERSION has held since have a release — git tags likewise start at `v1.7.0`, so there are no orphan tags either. **Why remove a filter that has cost nothing:** (1) it converts any *transient* miss into a permanent one, which is the general form of the upstream v1.13.0 bug rather than a special case — filtered, the job's only retry is the next change to `VERSION`, by which time `VERSION` holds a different value and the skipped one can never be cut; unfiltered, every later push to `main` re-attempts it, so a run lost to a token blip or a runner outage self-heals. (2) **The guard that caught it upstream does not exist here.** `validate_plugins.py`'s VERSION drift guard only compares `VERSION` against a plugin version in a *single-plugin* repo (its rule 7); this bundle ships ten plugins, so a commit bumping the manifests and this changelog while leaving `VERSION` behind produces **no red guard at all** — not even the belated signal that fired upstream on `43f4d62`. **New gate:** `.github/scripts/check_release_parity.py`, vendored byte-identical from [`agent-traffic-control`](https://github.com/wan-huiyan/agent-traffic-control) `0b9ac0a` (upstream v1.23.1, sha256 `9afdae47…`) behind the usual `--8<--` markers, wired into `ci.yml` and **`fetch-depth: 0` added to the checkout it depends on** — without it `git log --follow VERSION` sees one commit and the VERSION half of the gate's union contributes nothing while staying green (measured upstream at 26 claimed versions on the runner against 28 locally). It unions VERSION history with this changelog because **neither source alone** sees the failure it was written for. Baselined in `.release-parity-accepted`: seven accepted holes, `v1.0.0`–`v1.6.0`, every one dated 2026-04-16 to 2026-04-25 and therefore before `309d720`. Deliberately **not** copied from upstream's baseline is its "cause unestablished" wording — there, `release.yml` demonstrably existed for three of its holes and the misses are unexplained; here the workflow's own introducing commit set `VERSION=1.7.0` and `v1.7.0` has a release, so no such window exists and a borrowed reason would have been a confident wrong note. **The gate was made to fail on purpose before it shipped** — injecting a changelog bullet for an unreleased `v1.99.0` took it 0 → 1 with the version named, and removing it took it back to 0; the transcript is in the PR. (Written without the bold markers on purpose — the gate's entry regex is line-anchored so a mid-sentence mention cannot match it, but a bullet-shaped one could if this paragraph were ever reflowed.) **Known limit, recorded in the vendoring note:** the changelog half needs an exactly-`## Version history` heading *and* `- **vX.Y.Z**` bullets, so a table, an emoji heading or a per-component changelog silently parses to zero entries. Measured across eleven repos, five read zero — which is why this file lands here, where the README satisfies both conditions and 16 entries are read, and **not** in the sibling repos that share the workflow bug. Tracked as [`agent-traffic-control#41`](https://github.com/wan-huiyan/agent-traffic-control/issues/41). No skill description changed; the listing total is unchanged.

- **v1.11.0** (2026-08-11) — **NEW `green-gate-never-examined-the-case`: five ways a check reports clean without ever examining the case it exists for.** All five were measured in one session, which is the reason to treat them as a family. **(1) Scope excludes the case** — a description gate building `live = [s for s in skills if not s.disabled]` reported `over: False` for a **disabled** skill's 1,548-char description against a 1,536 cap; deactivating a thing deactivates its guard, and deactivation is when nobody looks. **(2) Malformed input succeeds trivially** — a test named for a corrupt base64 payload never reached the decode branch, because `%` falls outside the alphabet, the capture group matched empty, and `b64decode("")` returned cleanly. **(3) The error lands on a channel nobody reads** — `git diff --diff-filter=D --name-only a...b` across unrelated histories exits **128** with **empty stdout**, so `if [ -z "$(git diff …)" ]` reads a clean bill from a comparison that never ran; the two-dot form reports normally there, so the two fail in opposite directions. **(4) A plumbing default kills one input** — a gate unioning VERSION history with a README changelog was reduced to its changelog half by `actions/checkout@v4` without `fetch-depth: 0`: **26 claimed versions on the runner against 28 locally, green either way**, found on that gate's own introducing CI run by reading the step's output instead of its tick. **(5) The guard fires, is acted on correctly, and the damage still stands** — the worst and least visible, because every signal behaved properly: a release workflow filtered `paths: ['VERSION']`, a commit shipped v1.13.0 in the manifests while VERSION stayed 1.12.0 so the job **never ran**, the drift guard *did* go red on that very commit, and the human fix bumped to 1.14.0 — stepping **over** a value no push can ever cut now. Hence the framing: **a guard tells you a state is wrong; it does not tell you what that wrong state already cost.** The skill carries the two-clause test (make it fail on purpose once; check what the failure already cost before clearing it), a six-item review checklist, and a section on **baselining a gate that ships red** — one that cannot go green gets muted inside a week, and a muted gate looks like coverage — including the rule that a baseline must record what was **verified** rather than what was plausible, because a confident wrong note is what the next person trusts instead of re-checking. **This repo has instance 5's latent bug too**: `release.yml` here also filters `paths: ['VERSION']`. Checked rather than assumed — cost so far is **nil**, because VERSION and the workflow arrived in the same commit (`309d720`) and every version since v1.7.0 has a release. Bug present, damage none; the fix is not in this PR. Description deliberately trimmed to **674 chars**, about half its siblings, because this repo's listing is already over budget — it costs 713 chars and takes description survival from 76% to 71%.

- **v1.10.4** (2026-08-06) — **`doc-freshness-reverse-lint` v1.4.0: the skill could not reach its own scripts on a plugin install, and its hook would never have fired.** A plugin installs to `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/` and creates **neither** `~/.claude/skills/<plugin>/` **nor** a set `$CLAUDE_PLUGIN_ROOT` (that variable is usually unset in the shell a step actually runs in, and it points at the *calling* plugin's root, so it can never reach a sibling). Five invocations in `SKILL.md`, one in the plugin `README.md`, and one inside `scripts/hook_dispatch.sh` reached their target through the `~/.claude/skills/` root **alone**, so on the recommended install path every one of them missed. The failure is silent in both directions: the documented fallback is "log and continue", and a `settings.json` hook whose `command` string does not exist simply never produces output. **Fixed by resolving across all three roots before invoking** — `$CLAUDE_PLUGIN_ROOT/scripts/`, then `~/.claude/skills/<plugin>/scripts/`, then a `find` over the plugin cache. Four details are load-bearing and each came from a real defect: rank on the **version segment alone** (`awk -F/ '{print $(NF-2)"\t"$0}' | sort -V -k1,1`), because the marketplace name precedes the version in the path and a plain `sort -V` over whole paths would let `aaa-mkt/2.5.0` lose to `zzz-mkt/1.0.0`; use `find`, **not a shell glob**, because zsh fails a non-matching glob at expansion time, before `2>/dev/null` can apply; **guard before redirecting**, because `> "$OUT"` truncates the file before the command is exec'd and leaves a 0-byte file that reads as a real record; and report **"not found - tried &lt;paths&gt;"**, never a bare "not installed" — a failed lookup is not evidence about install state, and that exact wording has already been misread by a human as proof a skill was absent. `hook_dispatch.sh` additionally tries its **own directory first** (`reverse_lint.py` is its sibling), which is correct under every install method; the three roots are its fallback. Verified on this machine: from a copy outside the bundle the resolver picks `…/doc-freshness-reverse-lint/1.3.0/scripts/reverse_lint.py` over the co-installed `1.2.0`, and against an empty `$HOME` it prints the not-found line and exits 0. The hook-wiring instructions in both READMEs and `SKILL.md` now say **print the resolved path, then paste it**, with a warning to re-run after every upgrade because the cache path carries the version segment. Same bug class as [`session-handoff#13`](https://github.com/wan-huiyan/session-handoff/pull/13). **Also recorded, not fixed:** `skill_freshness_audit.py` (mechanism 3) **has never existed in this repo** — note this does *not* affect `session-handoff` Phase 4 step 24b, which resolves its own bundled copy and works normally — no commit in the history ever added it, and it is absent from both installed copies. Three places that implied it was runnable now say plainly that it is not bundled; the frontmatter and marketplace descriptions still advertise the mechanism and are left for a separate pass, because editing them moves the trigger surface the description-cap gate measures.
- **v1.10.3** (2026-08-05) — *(backfilled 2026-08-06; the release shipped without a version-history entry)* **`skill-portfolio-repo-placement-scan` v1.0.1: a "don't use for" list routed the reader to `skill-portfolio-audit`, a skill that does not exist** — not in this repo, not in any installed plugin, not under `~/.claude/skills`. The distinction the clause draws is worth keeping and was kept; only the dead name went. Description 1,304 → 1,278 chars (headroom 232 → 258), `--compare` reported 0 dropped / 0 narrowed / 5 triggers unchanged.
- **v1.10.2** (2026-08-05) — **Accuracy pass over v1.10.1, plus the gate re-vendored at upstream v2.2.1.** Four corrections, each re-measured rather than inherited. **(1) The "9 artifact categories" list named two categories the audit has never scanned.** Both READMEs listed `(… plans, reviews, worktrees, automation, provenance)`; `provenance` appears **zero** times in `ecosystem-audit/SKILL.md` and `automation` only inside an unrelated P0 example. The nine are **skills, memory, handoffs, ADRs, plans, reviews, findings, tasks, worktrees** — `SKILL.md`'s scoring section defines `Docs` as `plans + reviews + findings + tasks`, which is also why "9 categories" and the radar's "6 axes" were both correct and read as a contradiction: those four roll up into one `Docs` axis. Corrected in both READMEs and annotated in the v1.0.0 CHANGELOG entry that introduced it. **(2) `ecosystem-audit` v1.2.1 shipped in `d556709` with no CHANGELOG entry**, leaving a gap between v1.2.0 and v1.2.2; backfilled. **(3) The v1.10.1 note below said upstream `context-police` was still over cap and its fix unmerged.** [`context-police#6`](https://github.com/wan-huiyan/context-police/pull/6) has since merged as `eedad0f`; annotated in place rather than rewritten. **(4) `.github/scripts/check_skill_descriptions.py` re-vendored** from `context-police@eedad0f` (version **2.2.1**), whose `find_wrap_corruption()` no longer reports a bogus `BROKEN BY LINE-WRAP` on skills written `description: >-` — measured over `~/.claude/plugins/cache`, v2.2.0 reports 11 wrap hits and v2.2.1 reports 7, the four dropped all false positives. The vendoring note is now machine-strippable (`--8<--` markers) so a parity digest can be pinned, and records that `2.2.0`/`2.2.1` are context-police *plugin* versions, not git tags. **The cap arithmetic did not change** between v2.2.0 and v2.2.1 — `desc_chars - (MAX_DESC_CHARS - 1)` was already in `4dc1a62` — so no "N chars discarded" figure in this repo moves. No skill description changed; all nine still exit the gate 0, listing total unchanged at 10,435 chars.
- **v1.10.1** (2026-08-04) — **Skill-listing description cap: two skills were over it, and CI now blocks regressions before they land.** Claude Code injects each model-invocable skill's `name + description` into context every turn and caps the entry at `skillListingMaxDescChars` (default 1536); over the cap it keeps `full[:1535]` and appends an ellipsis — it truncates mid-word, with no warning. A description *is* trigger text, so anything past char 1535 is already dead, and the dead tail is `len(desc) - 1535` — one char more than the naive `len(desc) - 1536`. **`ecosystem-audit` was 1694 chars (159 invisible) since its very first commit** (`bd256ab`, 2026-04-17) — the dead tail was the entire proactive-invocation instruction ("Use this proactively whenever the user describes ANY ecosystem-level symptom, even if they don't explicitly ask for an 'audit'"), which had therefore never fired. Retrimmed to **1495** (41 under cap), keeping **every** quoted trigger phrase and the `schliff:doctor` / `memory-hygiene` positioning that disambiguates it from its siblings, and adding `lessons` / `feedbacks` / `ADRs` / `docs` / `"give me a cleanup script"` / `"regenerate my stale audit"`. Coverage measured against the *truncated* baseline the model actually saw, with the harness committed at `plugins/ecosystem-audit/scripts/score_trigger_coverage.py` so the figures re-run from a clean checkout: positive-prompt coverage 0.497 → 0.520, negative 0.192 → 0.204, separation 0.305 → 0.316, 4 better / 6 same / 0 worse on positives (and 4/6/0 again with the stopword filter off). **`context-police` was 1636 chars (101 invisible)** — re-breached by the 2026-07-06 upstream sync `28236bf` (it had been fixed at 1349 by the 2026-06-22 sync); the dead tail was the history footnote. Retrimmed to **1454** (82 under cap) by cutting prose only. **This bundle's `context-police` is a mirror, and it does not self-heal:** `sync-context-police.yml` clones upstream's *default* branch, and upstream `main` @ `47a24fd` is still 1,636 chars (measured 2026-08-04; the 1,533-char fix is on the open PR [`context-police#6`](https://github.com/wan-huiyan/context-police/pull/6)). So until that merges the sync does **not** reconcile — with this release's hardening in place it **fails and pushes nothing**, leaving the trim intact but freezing the mirror; without it, it would have overwritten the trim. **[Updated 2026-08-05: `context-police#6` merged as `eedad0f`. Upstream `main` is now 1,533 chars, under the cap, so the sync now passes the gate and reconciles — the next run replaces this bundle's locally-retrimmed 1,454-char mirror with upstream's 1,533. Both are under cap; the mirror is upstream's payload, not a second source of truth.]** **New CI gate:** `.github/scripts/check_skill_descriptions.py` (vendored from [`wan-huiyan/context-police`](https://github.com/wan-huiyan/context-police) at upstream v2.2.0) runs on every PR and push — exit 1 on any skill over cap or on hyphen tokens broken by a folded-scalar re-wrap, `--triggers` prints the phrases truncation would destroy, `--compare OLD NEW` diffs the trigger surface for phrases a coverage metric cannot see. **And the same check now runs inside all three `sync-*.yml` workflows immediately before their `git push`** — the ci.yml gate alone fires on `push: main`, i.e. after a bad bundle has already landed, which is reporting, not prevention. Arriving just in time: `doc-freshness-reverse-lint` v1.3.0 (`da5cd1a`, merged in #13 at `502555b` — two merges back on `main`, with #15 `af97fee` in between) grew its description from 1193 to **1465** — 71 chars from the cliff, and nothing would have told anyone. **Under the cap is not the same as visible:** `skillListingBudgetFraction` (1% of context) is a second, shared limit — this bundle's nine descriptions total 10,435 chars against an 8,000-char listing budget at 200k context, and that budget is shared with every *other* skill installed, so the collapse-to-bare-name behaviour (usage-ranked, not length-ranked) still applies. Out of scope for this release; the gate reports it and does not fail on it.
- **v1.10.0** (2026-07-03) — **`context-police` synced to v2.0.0 + new shared internals contract + README ecosystem map.** Retroactive note: two upstream sync commits after the v1.9.0 release bumped the bundled `context-police` from v1.8.0 to v2.0.0 without a version-history entry — this entry records that drift; the v1.9.0 entry below describes v1.8.0 as shipped at the time. **New `contracts/claude-code-internals.md`:** a single versioned reference consolidating the Claude Code internal assumptions the whole tool family relies on (transcript JSONL location + subagent layout, `message.usage` token fields, MEMORY.md 200-line/25KB load limit, skills/`skillOverrides`/skill-listing-budget defaults, hook events + `hookSpecificOutput.additionalContext`, settings precedence), each tagged docs-backed / observed / reverse-engineered with verified-as-of dates — plus `contracts/probe_internals.py` (stdlib, `--json`) that reports OK / DRIFT / UNKNOWN per locally-checkable assumption. Consumed by token-torch, context-police, memory-hygiene, session-handoff, and this bundle's plugins. **README ecosystem map updated:** added [`token-torch`](https://github.com/wan-huiyan/token-torch) as the measurement node (quantifies whether the hygiene pays off; already consumes context-police output), promoted [`session-handoff`](https://github.com/wan-huiyan/session-handoff) from passing reference to load-bearing sibling (it invokes `doc-freshness-reverse-lint` in Phase 4; `memory-hygiene` v3.3 defines the 7-bucket `docs/` taxonomy it dispatches to and invokes its `label_audit.py`), and added the capture → prune → curate → measure pipeline paragraph.
- **v1.9.0** (2026-06-05) — **Added `context-police` v1.8.0** as the context-budget "curate" tool — the fix for the root cause `ecosystem-audit` surfaces. Measures the skills/agents-catalog token tax (paid every turn + into every subagent, `×N` on fan-out), trims it per-project (`skillOverrides`) or globally (`disable-model-invocation: true`) without deleting any skill, and emits an interactive HTML recap. Ships the actionable flip applier (`scripts/apply_disable_model_invocation.py`) + the genericized retrieval-pilot harness (`scripts/pilot/`) that proved a retrieval hook **cannot** replace force-load — a base-rate wall kills both keyword and embedding gates (precision-when-firing <0.5%). Bundled from the standalone [`wan-huiyan/context-police`](https://github.com/wan-huiyan/context-police) and kept in sync by `.github/workflows/sync-context-police.yml`. Bundle now 9 plugins. README intro, What's-Inside table, and install commands updated.
- **v1.8.0** (2026-06-01) — **Added the authoring track (2 plugins): `skill-portfolio-repo-placement-scan` v1.0.0 and `claude-plugin-repo-ci-release` v1.0.0.** Placement-scan maps a portfolio of authored skills to target repos (ADD / UPDATE-with-direction / CROSS-LINK) using per-repo function bars + dedup + version-divergence checks; ci-release wires structure-validation + release-on-version-bump GitHub Actions into plugin/marketplace repos. **`repo-hygiene` bumped to v1.2.0** — folded in the repo-review pattern (item 10): probe live CI (`gh run list`) + run the repo's own tests *before* eyeballing files, with the malformed-semver (`.1.9.1`) check. Bundle now 8 plugins across three tracks (Claude-ecosystem 4 + project-quality 2 + authoring 2). README intro, What's-Inside table, and install commands updated.
- **v1.7.0** (2026-05-29) — **Added `repo-hygiene` v1.1.0** as the project-quality track's "clean" tool — sibling to `test-effectiveness-auditor` (which measures the same repo's tests). Pre-PR / pre-handover checklist that catches repo-level mistakes that cost hours later: data files committed to git (`.csv`/`.db`/`.parquet`), hardcoded `/Users/` paths, tracked runtime artifacts, branch-ownership confusion, internal docs drifting from deliverables, and **client data in public repos**. Bundle now 6 plugins (Claude-ecosystem track 4 + project-quality track 2). README "two tracks" framing, What's-Inside table, fit-together diagram, and install commands updated. Also added a `skill-anonymizer` cross-link (the skill-level companion to `repo-hygiene`'s repo-level client-data check).
- **v1.6.0** (2026-04-25) — **ecosystem-audit bumped to v1.2.0** with two changes motivated by v3 layered-ablation findings (240 cells, n=15). **Change A:** T1 tier now requires A/B evidence (`ab_evidence.delta_vs_noop_se >= 1.0`) or an explicit `reference-count-only` disclaimer — "frequently referenced" no longer equals T1, following the v3 finding that `lessons.md` (highest-ref layer) had Δ within noise while `skills+plugins` (C4) dominated. `score_health.py` emits `t1_warnings` for undocumented T1 layers. **Change B:** each skill-type layer now carries `latency_cost` and `trigger_surface_match` annotations; new report section "Skills with mismatched trigger surface" lists high-ref / low-A/B-signal skills (the v3 pattern that adds latency without pitfall benefit). Recommendation engine updated to mine session prompts for task-type distribution before suggesting skills. Plugin adds `README.md`, `CHANGELOG.md`, and standalone `marketplace.json`. Two new evals (IDs 8–9) covering T1 warning and mismatch explanations. Cross-references ab-harness v1.2.0 §"Noise floor" and §"C11 saturation."
- **v1.5.0** (2026-04-24) — **Added `test-effectiveness-auditor` v1.0.0** as the project-quality measurement track. Sibling 'measure' tool to `ab-harness`: ab-harness measures whether your Claude Code stack improves outcomes, this measures whether your project's own automated tests catch bugs. Mines `docs/findings|issues|diagnostics|audits` + git log fix commits, replays each incident at pre-fix SHA in a temp worktree, runs the project test command, classifies caught / gap_testable / gap_hard / unrunnable. Method 2 secondary: classify CI history (gh actions / gcloud builds). Bundled from [`wan-huiyan/test-effectiveness-auditor`](https://github.com/wan-huiyan/test-effectiveness-auditor) via `sync-test-effectiveness-auditor.yml` (cron Mon 09:05 UTC, repository_dispatch on `test-effectiveness-auditor-updated`). README updated to call out the new "two tracks" framing — Claude-ecosystem track (4 plugins) and project-quality track (1 plugin).
- **v1.4.0** (2026-04-24) — **Naming cleanup.** Marketplace renamed `wan-huiyan-ecosystem-hygiene` → `claude-ecosystem-hygiene` (matches repo). Plugin `claude-code-ab-harness` → `ab-harness` (dropped redundant `claude-code-` prefix; now parallel with the other three plugin names). Real-name references (`Huiyan Wan`) replaced with the `wan-huiyan` GitHub handle across marketplace/plugin manifests and one SKILL.md frontmatter. **Breaking:** existing installs referring to `@wan-huiyan-ecosystem-hygiene` or `claude-code-ab-harness@...` will need to be reinstalled with the new names. `ab-harness` plugin bumped to v1.2.0 to signal the rename.
- **v1.3.0** (2026-04-24) — **Added `doc-freshness-reverse-lint` v1.0.0** as the "stay-consistent" step. Event-driven PostToolUse hook on `lessons.md`/`axioms.md`/`feedback_*.md` + weekly cron safety net. Catches project `docs/` that still recommend approaches the user has since retracted in memory. Conservative guardrails (explicit negation, multi-token phrase, one phrase per rule, silent on zero hits) validated against 93 real negation rules × 43 docs → 0 false positives on a live causal-impact project.
- **v1.2.0** (2026-04-24) — **Added `ab-harness` v1.1.0** to complete the audit → measure → clean pipeline. The harness is heavyweight ($10–$80, 30min–3hrs) but converts `ecosystem-audit`'s reference-count signals into real outcome measurements, and produces a ranked layer-contribution list that `memory-hygiene` can consume. Includes sanitized example outputs from the 2026-04-21 binary A/B (27 vs 30 turns, 1 of 3 pitfalls prevented) and the 2026-04-23 layered ablation (skills+plugins −2/3 and lessons.md −1/3 were the only non-zero-Δ strips). Marketplace copy is canonical for this plugin — no cross-repo sync job.
- **v1.1.0** (2026-04-17) — **ecosystem-audit bumped to v1.1.0** (memory-hygiene v3.0 alignment): Memory subagent now delegates to memory-hygiene Phase 1 (single source of truth; prevents drift); T1.5 tier coverage added (`~/.claude/templates/phase_*.md` + `.claude/rules/phase-*.md` with `paths:` glob validity); axiom health now checks classification (Universal/Role/Phase), not just raw count vs Cowan cap; staleness expanded from 2 to 4 signals + agency-aware detection via `user_role.md`; radar chart renders `N/A` with hatched pattern when sub-checks can't compute (no fabricated scores); Memory weighting rebalanced to 6 inputs (25/15/15/10/20/15). Also moved `skill-trigger-eval-subprocess-blindness` to [`claude-skill-authoring`](https://github.com/wan-huiyan/claude-skill-authoring); it was out of scope for this marketplace.
- **v1.0.0** (2026-04-16) — Initial bundle release. Contains ecosystem-audit v1.0.0, memory-hygiene v3.0.0, skill-trigger-eval-subprocess-blindness v1.0.0.

## License

MIT. See [LICENSE](LICENSE).
