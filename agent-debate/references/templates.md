# Templates for agent-debate

## A. Claude Workflow (default standard level)

Pass it inline to the Workflow tool. Plain JavaScript (no TypeScript). Put the SHARED CONTEXT in `CONTEXT`.
- **minimal**: one lens with ROUNDS = 2, or run one critic and have the host defend.
- **standard**: two lenses with ROUNDS = 2 (shown below).
- **intensive**: three lenses with ROUNDS = 3.
- **extended**: four lenses with ROUNDS = 3, plus a separate blind reviewer using B4, exchange 1, with no debate transcripts.

Use Workflow only when its permissions enforce read-only. This example starts a fresh reassessor in a three-pass chain. To keep the original critic, prefer a native route that supports resuming it (A2).

```js
export const meta = {
  name: 'agent-debate',
  description: 'Critics, defenders and reassessing critics debate a document',
  phases: [
    { title: 'Critique' }, { title: 'Response' }, { title: 'Reassess' },
  ],
}

const CONTEXT = `...SHARED CONTEXT (goals, decisions taken, constraints, forbidden files/topics,
quality criteria, optional first review)...
READ-ONLY: do not create, edit or delete files; do not commit. Cite files, lines or output numbers.
Cite literature only if confident it exists. Decisions belong to the authors: frame changes as proposals.
The final plan must stay balanced, streamlined, clear; analyses understandable, standard and defensible;
secondary/robustness analyses go to a supplement. Write in English.`

const ROUNDS = 2   // 2 = critic → defender; 3 = add reassessment
const LENSES = [
  { key: 'method', lens: 'STATISTICAL/PSYCHOMETRIC METHOD: ...specific issues to look at...' },
  { key: 'paper', lens: 'SUBSTANTIVE LITERATURE, FRAMING AND CLARITY from a skeptical reviewer’s perspective: ...' },
]

const critic = (c) => agent(`${CONTEXT}

ROLE: CRITIC (lens: ${c.lens})
Identify the most important weaknesses from your lens (max 8, ranked by how much a competent reviewer
would object). For each: problem, evidence (file/number), why it matters for the conclusions, minimal
fix that does not bloat the plan. Also list 2-4 strengths that should NOT be changed. Max ~900 words.`,
  { label: `critic:${c.key}`, phase: 'Critique' })

const defender = (critique, c) => agent(`${CONTEXT}

ROLE: DEFENDER (lens: ${c.lens})
Check each claim of the critique below against the files, outputs and, if useful, by running code
WITHOUT saving anything. For each point: accept / partly accept / reject, with reasons; push back where
the critic is wrong, overreaching, non-standard or bloating. For accepted points propose the most
streamlined, standard, literature-defensible solution and say main text or supplement. Also propose
simplifications the critic missed (things to cut or move to the supplement). Max ~900 words.

CRITIQUE:
${critique}`, { label: `defender:${c.key}`, phase: 'Response' })
  .then(response => ({ critique, response }))

const reassess = (pair, c) => agent(`${CONTEXT}

ROLE: FRESH CRITIC REASSESSING THE INITIAL CRITIQUE (lens: ${c.lens})
Reassess each solution: does it fix the problem, is it standard and defensible, is the added complexity
worth it, did the defender wrongly dismiss something? Concede where the defender is right. Then FINAL
lists: (A) changes to the main plan (prioritised, one-line justification each), (B) supplement,
(C) cut/simplify, (D) unresolved disagreements with your recommendation. Max ~800 words.

INITIAL CRITIQUE:
${pair.critique}

DEFENDER'S RESPONSE:
${pair.response}`, { label: `reassess:${c.key}`, phase: 'Reassess' })
  .then(final => ({ lens: c.key, ...pair, final }))

const stages = ROUNDS === 3 ? [critic, defender, reassess]
                            : [critic, (cr, c) => defender(cr, c).then(p => ({ lens: c.key, ...p }))]
const results = await pipeline(LENSES, ...stages)
return results.filter(Boolean)
```

Read the result from the output file (JSON with `result`). If it is truncated, read the journal.
On Windows, print to the console with `PYTHONIOENCODING=utf-8`.

## A2. Native subagents with continuation

Use the role prompts from A with the full shared context. Run lenses in parallel and stages within each lens in sequence. Save the original critic’s ID. After the defence, resume that critic and ask it to reassess its own critique, supplying the defender’s response and the four-list format. In Claude Code, use Agent with a resumable agent type and SendMessage if available. In Codex, send a follow-up to the existing agent if the session supports it. If continuation is unavailable, pass both outputs to a fresh reassessor and record that fallback. Use B1 or B2 when native agents or their read-only controls are unavailable.

## B. Launching CLI processes (debate agents or other model)

General rules:
- Write each prompt to a temporary file (scratchpad, or the session's temporary folder) and pass it via stdin. Never pass a long prompt as an argument.
- Each output goes to its own file.
- Launch in the background and in parallel across lenses. Within a lens, wait for the preceding process to exit successfully and check that its output is complete and nonempty before passing it on. Report failed or missing stages and stay within the stated budget.
- Every prompt starts with: "Work READ-ONLY: do not create, edit or delete files; do not commit. Never open <forbidden files>." It then gives the key files and the context. External processes do not see the conversation. Every prompt ends with: "End with a short report: files read, searches done, open doubts. No code listings."

### B1. Codex (read-only sandbox)
PowerShell:
`Get-Content <tmp>\prompt_X.md -Raw | codex exec -C <repo> -s read-only -o <tmp>\out_X.md -`
bash:
`codex exec -C <repo> -s read-only -o <tmp>/out_X.md - < <tmp>/prompt_X.md`

### B2. Claude Code (headless, read-only)
PowerShell (run from the repo folder):
`Get-Content <tmp>\prompt_X.md -Raw | claude -p --tools "Read,Grep,Glob,WebSearch,WebFetch" --disallowedTools "mcp__*" --no-session-persistence --output-format text > <tmp>\out_X.md`
bash:
`cd <repo> && claude -p --tools "Read,Grep,Glob,WebSearch,WebFetch" --disallowedTools "mcp__*" --no-session-persistence --output-format text < <tmp>/prompt_X.md > <tmp>/out_X.md`
- The built-in tool list permits file inspection and web lookup. MCP tools are denied and session persistence is disabled. Apply the host’s workspace and network permissions as well.
- If the defender must run code, use a read-only sandbox such as B1, or have the host run the check. Otherwise give that role to Codex, which has a sandbox.
- Headless sign-in can expire. If `claude -p` fails for authentication, report it and continue without it, or suggest `claude auth login` / `claude setup-token`.
- When the host is Codex, the Claude CLI needs API access. If the current sandbox blocks it, use the environment’s normal approval mechanism where available. If approval or network access is unavailable, use the planned fallback and report it.

### B3. Cross-model chain (one lens)
1. `prompt_critic.md` → engine X → `out_critic.md`.
2. `prompt_defender.md` = CONTEXT + defender role + contents of `out_critic.md` → engine Y → `out_defender.md`.
3. For a three-pass chain, resume the original critic on engine X if continuation is available within the permissions for this run. Otherwise send the context and both outputs to a fresh reassessor on engine X and record the fallback. Save the result to `out_reassess.md`.

## B4. Prompts for the other model as independent reviewer

**Exchange 1, critique and defence.**
"Write in English, being concrete (file names, decision numbers, output numbers):
1. CRITICISMS: the 6-10 most important weaknesses a competent reviewer would raise, each with a minimal standard fix and main text vs supplement.
2. DEFENSE: the strongest arguments for the current plan, the expected criticisms that are actually weak or wrong, and the choices that should not change.
3. TOP RECOMMENDATIONS: at most 8, prioritised. Max ~1500 words."

**Exchange 2, open paths.**
"NOT another list of weaknesses: give OPEN PATHS, i.e. what a reviewer, given the existing literature, might request, expect or find interesting. Cover the substantive literature, the methodological literature and complementary analyses. For each path: (1) what it is and why it may be raised (authors/year only if confident); (2) the ATTACK it implies; (3) a COUNTERATTACK if not added; (4) cost (low/medium/high) and placement (main/supplement/discussion/future work); (5) recommendation. Skip what is already covered in <suggestions file>. 12-18 paths, max ~2000 words."

**Exchange 3, objections and checks.**
"Here are my reactions (A: challenges to your list) and additional paths (B). React to each: agree, refine or push back, with cost and placement. Verify the existence, venue, year and DOI of every reference you cited and of <list>, marking anything unverified. Look for recent applications (last 3 years) in good journals. Then give a FINAL list: (i) recommended additions (max 8), (ii) reserve, (iii) discussion only, (iv) drop. Max ~1800 words."

## C. Checking references

- doi.org with header `Accept: application/x-bibtex` gives the exact BibTeX.
- Crossref search: `https://api.crossref.org/works?rows=2&query.bibliographic=<query>`, with a generic User-Agent and a pause of about 3 s between queries to avoid error 429.
- Online-first years: use the print year (volume and issue). Check pages and article numbers.

## D. Skeleton of the suggestions file

```
### S1. <Title>
- Problem. ...
- Options. (a) ... (b) ...
- Recommendation. ... (why)

### P1. <Path for reviewers>
- What. ...
- Attack. ...
- Counterattack. ...
- Cost and placement. ...
- Recommendation. ...
```
