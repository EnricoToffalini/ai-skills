---
name: agent-debate
description: >-
  Run a structured multi-agent debate on a research plan, manuscript, grant proposal, or reply to reviewers. Claude Code or Codex can host, verify the evidence, arbitrate, and optionally consult the other model. Use only on explicit invocation or an explicit request for a debate or multi-agent review. For a general review request, offer the debate only if useful and wait for explicit confirmation.
---

# Agent debate for improving plans and papers

This skill is **host-symmetric**. The same file is installed for Claude Code (`~/.claude/skills/agent-debate/`) and for Codex (`~/.codex/skills/agent-debate/`). Keep the two copies identical.
- **Host**: whichever agent runs this skill, Claude Code or Codex. The host orchestrates, verifies and arbitrates.
- **Other model**: the other CLI, if installed (`codex` when the host is Claude Code, `claude` when the host is Codex). It acts as an independent second opinion or fills some debate roles.

Goal: get criticisms, defences and open paths from independent agents and models. The host then verifies them, throws out the bad ones, settles the disagreements and leaves the user with an ordered, short, defensible result. The agents only make proposals; the host decides what survives.

Lessons behind this skill (first use, Dec 2026, jingle-jangle project):
- Critics make mistakes: they misread scripts and overstate effects.
- Defenders who check claims against real files, data or code catch those mistakes, and the corrections often reveal the real problem.
- Critics tend to bloat the plan with extra analyses.
- Agreement between independent models is a good test of what is solid.
- Unresolved disagreements must end with a recommendation.

## 0. Start only on explicit request, and confirm when in doubt

- Run the skill without asking only if the user invoked it by name or explicitly asked, in their own words, for a debate, multi-agent review or subagent critique.
- Otherwise do NOT start it. Do a normal review and, if useful, offer it in one line, for example: "I could run an agent debate (level X, about N agents plus <other model>, roughly K tokens): start it?" Wait for a clear yes.
- Calling it is the user's opt-in to multi-agent orchestration (in Claude Code, also to the Workflow tool). Without it, spawn no agents and no external CLI processes.

## 1. Settings (the user can change them; defaults in brackets)

Ask only for what is missing and cannot be inferred. Before launching, state the level, lenses, planned debate passes (including any blind reviewer), planned other-model calls and their roles, and the estimated cost. Distinguish the debate token estimate from separately billed CLI calls. Proceed on an explicit request within its scope and budget.

| Setting | Options |
|---|---|
| Level | `minimal`, [`standard`], `intensive`, `extended`, or an explicit number of debate passes |
| Lenses | 1–4 angles, according to level and topic. For research papers, choose from statistical method, substantive literature, and paper design and clarity; combine closely related angles where appropriate. |
| Passes per lens | Set by the level. 2 = critic → defender; 3 = critic → defender → reassess. |
| Other model | [`yes` if its CLI is available] / `no`; role: [independent reviewer] or cross-model pairing (section 3). Independent review defaults to one exchange for weaknesses and fixes, two if open paths are requested; add a third for consolidation if requested or included in the stated budget. |
| Goal | [weaknesses + fixes], open paths for reviewers, or both |
| Edits | [proposals only]; or update the main document with the solid parts (only if the user authorises it) |
| Effort | inherited; lower for cheap stages if the user wants to save |

Levels count debate passes. Resuming a critic counts as one pass. A CLI call filling a debate role counts in the total and is separately billed to its provider. Independent other-model exchanges are extra and must appear in the upfront budget.

| Level | Structure | Debate passes | Indicative debate tokens |
|---|---|---|---|
| minimal | 1 lens: critic → defender (the host or the other model may defend) | 1–2 | ~50–120k |
| standard (default) | 2 lenses × (critic → defender) | 4 | ~150–250k |
| intensive | 3 lenses × (critic → defender → reassess) | 9 | ~500–600k (570k in the original Claude Code run) |
| extended | 4 lenses × 3 + 1 blind reviewer | 13 | ~800k+ |

Treat an explicit pass count as a cap. Fit the requested lenses and rounds within it and reserve a pass for any planned fallback reviewer. If a stage cannot run within the budget, the host handles it or reports the gap. If the user gives a token budget, use the estimates to select a configuration that fits. Arbitration is mandatory at every level.

## 2. Reconnaissance and shared context (host, no agents)

Read the target document and the essential context: AGENTS.md/CLAUDE.md, the plan, key outputs. Write a **SHARED CONTEXT** block of about one page, in English, that goes into every prompt:
- the document's goals and the decisions already made;
- fixed constraints: topics not to raise, forbidden files (obsolete archives, scripts holding secrets), files that must not be modified;
- quality criteria: "the final plan must stay balanced, streamlined and clear; analyses must be understandable, standard and defensible in light of the literature; secondary or robustness analyses go to a supplement";
- if the host has already given a first review, its points, to be confirmed or knocked down;
- rules: "READ-ONLY: do not create, edit or delete files; do not commit. Cite files, lines or output numbers. Cite literature only if confident it exists. Decisions belong to the authors: frame changes as proposals."

External processes do not see the conversation: their prompt must be self-contained.

## 3. Debate: who plays the roles

Role formats are the same whatever the engine (prompts in `references/templates.md`):
- **Critic**: at most 8 ranked weaknesses. For each: the problem, evidence (file or number), the consequence for the conclusions, and a minimal fix that does not bloat the plan. Plus 2-4 strengths not to change. About 900 words.
- **Defender**: accept, partly accept or reject each point, after verifying the numbers. It may run code without saving anything. For accepted points it proposes the most standard solution and says whether it goes in the main text or the supplement, and it proposes cuts the critic missed. About 900 words.
- **Reassessment** (if there are 3 passes): resume the original critic and give it the defence when the engine supports continuation. Otherwise, give both outputs to a fresh critic and report that fallback. Ask for concessions and four lists: (A) main plan, (B) supplement, (C) cut or simplify, (D) unresolved disagreements, with a recommendation. About 800 words.

Choose an engine that can enforce the required tool restrictions. For three-pass chains, prefer a route that can resume the original critic.

| | Host = Claude Code | Host = Codex |
|---|---|---|
| Native debate agents | Workflow tool: `pipeline()` over lenses (template A); or Agent with continuation for three-pass chains | Native subagents, if enabled; reuse the critic’s agent ID for reassessment if supported |
| Fallback debate agents | parallel `claude -p` processes in read-only configuration (template B2) | parallel `codex exec -s read-only` processes (template B1) |
| Other model | `codex exec -s read-only` (template B1) | `claude -p` in read-only configuration (template B2) |

**Cross-model pairing (optional, more independent).** Within a lens, give the roles to different models, for example a Claude critic with a Codex defender and a Claude reassessment, or the other way round. Errors made by one model are then less likely to be confirmed by the same model. It costs a little more coordination: run the chain with files, where each step's output becomes the next step's input file.

Read-only configurations:
- Codex: `-s read-only` (sandbox: it can read and run commands, it cannot write).
- Claude CLI: use the restricted tool list and deny MCP tools (template B2). Keep unrestricted shells out of the toolset.
- Native agents: use tool restrictions or a read-only sandbox that covers the agent and its commands. When the native tool cannot enforce read-only, use a CLI fallback. Run R/Python checks in a read-only sandbox or have the host verify the claim with a read-only check.

At the minimal level the host may verify and defend directly after one critic pass. If the other model defends against that critique, count its contribution as a debate pass. It can count as an independent review only in a separate exchange that has not seen the debate.

## 4. Other model as independent reviewer (optional, in parallel)

Launch it in the background while the debate runs (commands in `references/templates.md`, B1/B2). Prompts go through a file or stdin, never as long arguments.
- **Exchange 1**: criticisms + defence + top recommendations, without seeing the debate.
- **Exchange 2** (if the goal includes open paths): what a reviewer might ask for or find interesting given the literature. For each path: attack, counterattack, cost, placement, recommendation.
- **Exchange 3**: pass it the host's objections and any added paths; ask for a consolidated final list and for a check of every cited reference (venue, year, DOI), with unverified ones marked.

If the other CLI is unavailable or unauthenticated, use a blind reviewer only if the stated budget includes one. Reuse an already planned blind reviewer for this purpose. If the user declines the other model, respect that choice and use only the planned reviews. Report what actually ran.

## 5. Arbitration and synthesis (host, MANDATORY)

This is the core of the skill. Never pass the debate on unfiltered.

1. **Read everything**: the full outputs (result files, journal, `-o` reports), not truncated previews.
2. **Verify the claims that change conclusions**. Count what can be counted (N, coverage, numbers cited), reopen the files, run quick read-only checks. Check new references on Crossref or doi.org.
3. **Discard bad suggestions.** A suggestion goes if it:
   - rests on a factual error or an unverified number;
   - is non-standard or not defensible in the literature;
   - adds complexity disproportionate to its value;
   - contradicts a decision already made without a strong reason, or raises a topic marked as excluded;
   - duplicates something already planned, or targets a problem that doesn't exist;
   - is not feasible with the available data or design.

   Keep a short list of discarded items with one line of reason each.
4. **Settle every disagreement** with a reasoned recommendation, citing the stronger argument. Never leave two options as equals. The host does not favour its own model: weigh the arguments, not where they came from.
5. **Sort**:
   - **Solid**: agreed by independent sources (debate + other model), or verified by the host. It goes into the main document only if the user authorised edits, marked with date and "revised", next to the original text.
   - **Open**: choices that belong to the author, or real disagreements. They go in a suggestions file (e.g. `SUGGERIMENTI.md`, in the project's language), each with problem, options and recommendation.
   - **Reviewer paths** (if requested): recommended / reserve / discussion only / ready answers for analyses not done (attack + counterattack).
   - **Main text vs supplement vs cut**.
6. **Mark provisional results** in every deliverable that cites them. Identify which estimates must be rechecked after the analysis is rerun. Keep unverified references flagged in the suggestions and out of the manuscript and bibliography until verified.

## 6. Output and reporting

- Files: the main document (only if authorised), the suggestions file, and optionally the .bib updated with verified new entries. No commits, no changes to scripts or data; flag those as things to do.
- In chat, a short summary:
  - up to 15 surviving proposals, prioritised;
  - what was discarded and why, in brief;
  - corrections to the host's own earlier review;
  - the decisions that belong to the user;
  - the actual cost (debate passes, distinct agents if known, tokens if known, and external calls), including any fresh-critic fallback;
  - the engines used (native, CLI, cross-model);
  - the path to the full transcripts.

## What not to do

- Start without an explicit request or confirmation.
- Exceed the stated budget without asking.
- Use overlapping lenses.
- Let agents or external processes write in the repo.
- Report the whole debate instead of the synthesis.
- Accept numbers or references without checking.
- Turn the plan into a list of every proposed check.
- Leave disagreements without a recommendation.
- Edit one copy of this skill without the other (Claude and Codex copies must stay identical).
