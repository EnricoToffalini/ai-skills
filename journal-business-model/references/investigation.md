# Investigating a journal

Goal: name the owner, the publisher, the payer and the beneficiary, each with a
source. Ten minutes are usually enough.

## Order of work

1. **Identify the exact title and ISSN.** Similar names hide different models:
   *Intelligence* (Elsevier) and *Journal of Intelligence* (MDPI); *Cognition*
   (Elsevier) and *Journal of Cognition* (a society, through Ubiquity Press). If
   the name is ambiguous, ask or show the candidates.
2. **Run `scripts/journal_lookup.py`.** Read the `problems` line: a database that
   failed to answer is not evidence of absence.
3. **Open the journal's own site.** Look at "About", the copyright line at the
   foot of recent articles ("© 2026 The Psychonomic Society" names the owner),
   the fee page and the editorial board.
4. **Open the society's site**, if one appears. Search for "our journals",
   "publications", "annual report", "royalties".
5. **Establish the publisher's legal nature.** Is it a listed company, a private
   company, a charity, a university department, a public institute?
6. **Search for recent changes**: journal name with "moves to", "new publisher",
   "editors resign", "acquired".
7. **Look at behaviour** if the question is about quality or incentives: output by
   year, special issues, turnaround.

Stop when the missing information would no longer change the advice.

## Where each fact lives

| Fact | Source |
|---|---|
| Publisher, output by year, list APC | OpenAlex, Crossref (the script) |
| OA status, APC, licence, society name | DOAJ (https://doaj.org). The "society or institution" field often reveals the owner |
| Current APC | the journal's own fee page, always preferred |
| Listed companies' profits | annual reports: RELX (Elsevier), Springer Nature, Informa (Taylor & Francis), Wiley |
| US non-profits' income | ProPublica Nonprofit Explorer, Form 990 |
| UK charities and companies | Charity Commission, Companies House, https://opencharities.uk. Society accounts may have a line for journal income |
| Editors' resignations | Retraction Watch Mass Resignations List |
| Special-issue patterns | Strain Explorer, linked from Hanson et al. (see `evidence.md`) |
| What authors may deposit | Open Policy Finder |
| APC agreements | the library of the person's university |

## Traps

- **Ownership memory goes stale.** Four cases in under three years: PeerJ, long seen as
  independent, has belonged to Taylor & Francis since March 2024. Karger,
  described nearly everywhere as a family company, has belonged to Oxford
  University Press since December 2025. Emerald was bought by Wiley in June 2026.
  *Child Development* is now published by Oxford, not Wiley. Check the owner
  *today*.
- **The society in the title or logo may be a sponsor**, not the owner. "Official
  journal of", "in association with" and "affiliated with" can mean little. Look
  for the copyright holder.
- **A non-profit name is not a legal status.** "Institute", "Foundation" or
  "Society" can appear in the name of a company. MDPI's full name is
  Multidisciplinary Digital Publishing Institute; it is MDPI AG, a Swiss company.
- **A company can be owned by a non-profit.** BMJ Group is a company wholly owned
  by the British Medical Association. Follow the chain to the last beneficiary.
- **A platform is not always the publisher.** OJS, Scholastica, ScholarOne and
  Editorial Manager are software. An invitation from `@editorialmanager.com` says
  nothing about who owns the journal.
- **Volume counts need care.** Databases may include abstracts, reviews and
  preprint versions. eLife and *Critical Care Medicine* show inflated counts in
  OpenAlex for this reason. The current year is incomplete, and the
  databases may disagree on it: use complete years, and at least five of them.
- **APCs in databases lag and conflict**, even by a factor of two. The journal's own
  page decides. Otherwise quote them as indicative, with the date.
- **Invented revenue estimates.** Business-profile sites (ZoomInfo, Owler,
  Growjo) give figures for MDPI that range from 100 million to 10 billion dollars.
  They are unusable. MDPI, Frontiers and Sage are private, and no reliable public
  profit figure was found for them.
- **Critics and publishers both have an interest.** A resignation letter and a
  press release are each one side. Attribute them.

## When the evidence stays incomplete

Say what is known, what is missing, and whether it matters. Example: "The title
belongs to the society; Wiley publishes it; I found no public figure for how they
share revenue. A private company gets part of it in any case."
