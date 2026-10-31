# Papers and Manuscripts: apaquarto by Default

## When this applies

Use the Quarto extension **`wjschne/apaquarto`** as the default authoring system whenever Enrico asks to:

- draft, sketch, or set up a **paper**, article, manuscript, commentary, or reply;
- write a **report that is clearly in the form of a scientific paper** (title page, abstract, keywords, Introduction/Method/Results/Discussion-like sections, references), even if he calls it a "report";
- produce anything that must follow **APA style**. This is the strongest trigger: APA requested means apaquarto, unless Enrico says otherwise.

It does **not** apply to websites, dashboards, supplementary microsites, teaching material, or technical reports that do not read as papers: for those, use the general Quarto conventions in `SKILL.md`.

Apply the usual priority order: an explicit different request from Enrico, or a coherent existing manuscript in another system (e.g. `papaja`, a journal LaTeX template, a Word file under revision), wins over this default. A supplement attached to an apaquarto paper may also use apaquarto when it should look like part of the manuscript.

## Reference examples on Enrico's machine

These projects show how Enrico wants papers drafted. Read one or two of them before setting up a new manuscript, and imitate their structure rather than inventing a new one:

- `C:\Users\enric\Desktop\LINK FUNCTION\paper\paper-v2.qmd`: full empirical/simulation paper; multi-author YAML with affiliation ids, `floatsintext`, PDF-specific LaTeX fixes for tables and floats, inline R values, `@fig-`/`@tbl-` cross-references, separate supplement `.qmd`.
- `C:\Users\enric\Desktop\Paper Taxometrics Neurodevelopmental\__GITHUB\Paper-v0\Paper.qmd`: systematic review plus simulation; structured abstract; `author-note` disclosures filled in; `Figures/` and `Tables/` folders; all four output formats.
- `C:\Users\enric\Desktop\traits-not-composites\revision\R1\commentary_R1.qmd` (with `response_R1.qmd`): short commentary with subtitle, one figure produced by a sibling `.R` script, rendered `--to all`.
- `C:\Users\enric\OneDrive - Università degli Studi di Padova\Documents\PAPERS\Paper Grassi Musicians Commentary\musicians-commentary\Revision\Commentary R1.qmd`: commentary rendered to PDF and Word in `man` mode.
- `C:\Users\enric\Desktop\IDS-2\IDS-2-ITA\_GITHUB\report-IAC\index.qmd`: an Italian-language report written as a paper; HTML with a table of contents next to PDF and Word.

If these paths no longer exist, search for `_extensions/wjschne/apaquarto` under the user folder to find current examples.

## Installing the extension

apaquarto is a Quarto extension, not an R package. It lives in `_extensions/wjschne/apaquarto/` inside each project folder.

- In a new paper folder, install the current version with `quarto add wjschne/apaquarto` (run from that folder; answer the prompts non-interactively if needed, e.g. `quarto add wjschne/apaquarto --no-prompt`).
- Prefer a fresh install over copying `_extensions/` from an old project, because older copies lag behind (local copies range from 5.0.1 to 5.0.16).
- In an existing manuscript, do not upgrade the extension unprompted: a version change can alter the rendering of a paper already in review. Suggest `quarto update wjschne/apaquarto` if there is a reason.

## Folder layout

Keep it flat and small, as in the examples:

```text
paper.qmd              # the manuscript (one file)
references.bib
_extensions/wjschne/apaquarto/
figures/  or figure1.R + figure1.png   # whichever is simpler
tables/                # only if tables come from external files
scripts/ or R/         # analysis code, only if it exists
supplement.qmd         # optional, also apaquarto
response_R1.qmd        # revisions: response letter next to the revised manuscript
```

Revisions go in a sibling folder (e.g. `revision/R1/`) with their own copy of the manuscript, the extension, and the bibliography, so that each submitted version renders on its own.

## YAML front matter

Start from this template and remove fields that are not needed:

```yaml
---
title: "Full Title in Title Case"
shorttitle: "Running Head"
author:
  - name: Enrico Toffalini
    corresponding: true
    orcid: 0000-0002-1404-5133
    email: enrico.toffalini@unipd.it
    affiliations:
      - name: University of Padova
        department: Department of General Psychology
        address: Via Venezia 8
        city: Padova
        country: Italy
        postal-code: 35131
        id: dpg
  - name: Second Author
    orcid: ~
    email: ~
    affiliations:
      - ref: dpg
author-note:
  status-changes:
    affiliation-change: ~
    deceased: ~
  disclosures:
    study-registration: ~
    data-sharing: ~
    related-report: ~
    conflict-of-interest: ~
    financial-support: ~
    gratitude: ~
    authorship-agreements: ~
abstract: "..."
keywords: [keyword one, keyword two, keyword three]
bibliography: references.bib
floatsintext: true
format:
  apaquarto-pdf:
    documentmode: man
  apaquarto-docx: default
  apaquarto-html: default
  apaquarto-typst: default
---
```

Notes:

- Enrico's ORCID is `0000-0002-1404-5133` and his email is `enrico.toffalini@unipd.it`. Ask for or leave `~` placeholders for co-authors' details rather than inventing them.
- Use `affiliations` with an `id` for the first occurrence and `- ref: <id>` afterwards, to avoid repeating the same address.
- Keep the empty `author-note` fields as `~` placeholders in a draft: they remind the authors what must be declared before submission.
- A structured abstract uses bold run-in labels inside the string: `"**Background.** ... **Methods.** ..."`.
- Use `subtitle:` for commentaries ("A Commentary on Author (Year)").
- `floatsintext: true` places figures and tables in the text, which is how Enrico usually reads drafts. Leave it out only if a journal requires figures and tables at the end.
- Enable every output format that is actually needed. PDF in `documentmode: man` is the main reading format; Word is usually needed for co-authors and journals. Render all of them with `quarto render paper.qmd --to all`, and note this in a comment next to `format:`.
- For papers in Italian, write the content in Italian; apaquarto handles the language via `lang: it` if the localized labels are wanted.

## PDF fixes Enrico already uses

When tables or floats render badly in `apaquarto-pdf`, add targeted LaTeX like this (taken from the LINK FUNCTION paper) rather than switching framework:

```yaml
  apaquarto-pdf:
    documentmode: man
    keep-tex: true
    fig-pos: "h"
    header-includes:
      - \usepackage{float}
      - \raggedbottom
    include-in-header:
      text: |
        \usepackage{etoolbox}
        \usepackage{array}
        % apaquarto writes tables without a position, i.e. [tbp]: tall
        % tables are then deferred to the end.
        \floatplacement{table}{!htbp}
        \AtBeginEnvironment{longtable}{%
          \linespread{0.95}\selectfont
          \setlength{\extrarowheight}{6pt}}
        \AtBeginEnvironment{tabular}{%
          \linespread{0.95}\selectfont
          \setlength{\extrarowheight}{6pt}}
```

For revisions where changes must be visible in the PDF, the same block can define `\newcommand{\revstart}{\color{red}}` and `\newcommand{\revend}{\color{black}}` (with `\usepackage{xcolor}`). See `pdf-style.md` for the table-spacing principle.

## Body conventions

- Do not write an "Introduction" heading: apaquarto repeats the title above the introduction, as APA requires. Start with the text, then use `# Method`, `# Results`, `# Discussion` (or topic-based level-1 headings), with `##` for subsections.
- First chunk: a `setup` chunk with `include: false` setting `echo = FALSE`, `message = FALSE`, `warning = FALSE`; then a `packages` chunk. Load results from scripts or saved files rather than running heavy analyses during rendering.
- Report numbers with inline R (`` `r ...` ``) where they come from data or simulations, so that text and results stay in sync.
- Figures and tables are labelled chunks (`#| label: fig-...` with `#| fig-cap:`, `#| label: tbl-...` with `#| tbl-cap:`) or images with `{#fig-...}`, and are cited in the text as `@fig-...` / `@tbl-...`. Captions describe what the reader sees and how to read it.
- Citations use Pandoc keys (`@key`, `[@key1; @key2]`) from `references.bib`. Do not invent references: leave a visible placeholder such as `[@CITATION-NEEDED]` or a comment when a source is not known.
- End with the declarations the journal needs (e.g. data availability, preregistration, conflicts) and then:

  ```markdown
  # References

  ::: {#refs}
  :::
  ```

- Appendices, if any, go after the references with `# Appendix` headings, as apaquarto expects.

## Render and check

Render the real outputs (at least PDF in `man` mode, plus Word if it is needed) and inspect them: title page and author note, running head, placement of figures and tables, table readability (see `pdf-style.md`), cross-references resolved (no `??`), citations resolved, and reference list in APA format.
