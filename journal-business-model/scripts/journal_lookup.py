#!/usr/bin/env python3
"""Collect public facts about a journal from OpenAlex, DOAJ and Crossref.

Usage:
    python journal_lookup.py "Behavior Research Methods"
    python journal_lookup.py 1554-3528
    python journal_lookup.py 2003-2714 --json

It reports facts and gaps, not a verdict: none of these databases says who owns
a title or where the surplus goes. Only the journal name or ISSN is sent.
Standard library only. An OpenAlex key is optional (env OPENALEX_API_KEY).
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ISSN = re.compile(r"^\d{4}-?\d{3}[\dXx]$")


def get(url, problems, label):
    req = urllib.request.Request(url, headers={"User-Agent": "journal-lookup/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            problems.append(f"{label}: HTTP {e.code} (not consulted, not 'absent')")
    except Exception as e:
        problems.append(f"{label}: {type(e).__name__} (not consulted, not 'absent')")
    return None


def norm(s):
    s = (s or "").lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def latest(c):
    years = (c or {}).get("breakdowns", {}).get("dois-by-issued-year", [])
    return max(([y, n] for y, n in years), default=[0, 0])


def openalex(query, problems):
    key = os.environ.get("OPENALEX_API_KEY")
    tail = f"&api_key={urllib.parse.quote(key)}" if key else ""
    base = "https://api.openalex.org/sources"
    if ISSN.match(query):
        d = get(f"{base}/issn:{query}?{tail.lstrip('&')}", problems, "OpenAlex")
        return d, []
    d = get(f"{base}?search={urllib.parse.quote(query)}&per-page=10{tail}", problems, "OpenAlex")
    hits = (d or {}).get("results", [])
    exact = [h for h in hits if norm(h["display_name"]) == norm(query)]
    exact = [h for h in exact if h.get("issn_l")] or exact  # ignore records without ISSN
    others = [f"{h['display_name']} ({h.get('issn_l')}, {h.get('host_organization_name')})"
              for h in hits]
    # Same-name journals exist: choose only when the exact match is unique.
    return (exact[0] if len(exact) == 1 else None), others


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("journal", help="exact title or ISSN")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    q = a.journal.strip()
    if ISSN.match(q):
        q = q.upper()
        q = q if "-" in q else q[:4] + "-" + q[4:]
    problems = []
    oa, others = openalex(q, problems)
    issns = (oa or {}).get("issn") or ([q] if ISSN.match(q) else [])
    doaj = cross = None
    for i in issns:
        if doaj is None:
            res = (get(f"https://doaj.org/api/search/journals/issn:{i}", problems, "DOAJ") or {})
            doaj = (res.get("results") or [{}])[0].get("bibjson")
        # A title can carry the ISSN of its predecessor: keep the record with the latest output.
        c = (get(f"https://api.crossref.org/journals/{i}", problems, "Crossref") or {}).get("message")
        if c and latest(c) > latest(cross):
            cross = c
    out = {"query": a.journal, "found": bool(oa or doaj or cross), "problems": sorted(set(problems))}
    if not out["found"]:
        out["candidates"] = others
        out["note"] = "No unique match. Retry with the ISSN printed on the journal's own site."
    if oa:
        out["openalex"] = {
            "title": oa["display_name"], "issn": oa.get("issn"),
            "publisher_or_host": oa.get("host_organization_name"),
            "homepage": oa.get("homepage_url"),
            "fully_open_access": oa.get("is_oa"), "in_doaj": oa.get("is_in_doaj"),
            "apc_list_prices": oa.get("apc_prices"),
            "works_by_year": {c["year"]: c["works_count"]
                              for c in (oa.get("counts_by_year") or [])[:7]}}
    if cross:
        years = cross.get("breakdowns", {}).get("dois-by-issued-year", [])
        out["crossref"] = {"title": cross.get("title"), "publisher": cross.get("publisher"),
                           "dois_by_year": dict(sorted(years, reverse=True)[:7])}
    if doaj:
        out["doaj"] = {
            "publisher": doaj.get("publisher"), "institution": doaj.get("institution"),
            "apc": doaj.get("apc"), "other_charges": doaj.get("other_charges"),
            "review_process": doaj.get("editorial", {}).get("review_process"),
            "weeks_to_publication": doaj.get("publication_time_weeks"),
            "license": [x.get("type") for x in doaj.get("license", [])],
            "waiver": doaj.get("waiver")}
    out["still_to_establish"] = [
        "legal owner of the title (copyright line, society page, 'About')",
        "legal form of the publisher and destination of surplus",
        "current APC and submission fees on the journal's own page",
        "ownership or publisher changes in the last two years"]
    if oa or cross:
        out["caution"] = ("The current year is incomplete and databases may disagree on it; "
                          "counts can include abstracts or versions. Compare complete years.")
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"\n[{k}]")
            for kk, vv in v.items():
                print(f"  {kk}: {json.dumps(vv, ensure_ascii=False) if isinstance(vv, (dict, list)) else vv}")
        elif isinstance(v, list):
            if v:
                print(f"\n[{k}]")
                for x in v:
                    print(f"  - {x}")
        else:
            print(f"{k}: {v}")


if __name__ == "__main__":
    main()
