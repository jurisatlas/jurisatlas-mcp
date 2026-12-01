---
name: jurisatlas-mcp-skill
description: Unified official multi-jurisdiction legal research, 3-tier court precedent lookup, and honest citation verification across 43 jurisdictions (including Türkiye).
version: 2.0.1
author: JurisAtlas
license: MIT
---

# JurisAtlas Unified Legal Research & Citation Verification Skill (`jurisatlas-mcp`)

Use this skill whenever the user asks a legal research question, drafts a pleading, memo, or contract, maps a country's court hierarchy, or needs to verify statutory or case citations in any of JurisAtlas's 43 supported jurisdictions (42 European/Common Law jurisdictions + Türkiye `tr`, extensible via `register_jurisdiction`).

## Available Tools (7 Unified Read-Only Tools)

1. `list_jurisdictions` — Check enabled ISO country codes, official portals, and native API coverage.
2. `search_legislation` — Search enacted statutes, codes, regulations, and official gazettes for a target `jurisdiction`.
3. `search_case_law` — Search court decisions and precedents for a target `jurisdiction`.
4. `get_legal_document_markdown` — Fetch full Markdown text (HTML or PDF) from an official URL, ECLI, ELI, or document ID.
5. `list_court_hierarchy` — Retrieve the complete 3-tier court hierarchy (First Instance, Regional/Appellate, Supreme/Constitutional) and official sub-portals.
6. `search_tiered_court_decisions` — Search judicial decisions filtered by tier (`first_instance`, `appellate_regional`, `supreme_constitutional`) or specific regional court.
7. `verify_citation` — Verify citations with strict no-hallucination trust semantics.

## Mandatory Trust & Accuracy Rules

1. **Always check `source_tier`:**
   - `official_registry_api`: Confirmed directly from an official government or court API/portal.
   - `web_search_fallback`: Returned from indexed web search fallback (DDGS/Yahoo) — NEVER represent this as an officially verified registry record.
2. **Respect `verify_citation` statuses strictly:**
   - `VERIFIED_OFFICIAL_RECORD`: Officially confirmed in a government or court registry API.
   - `UNCONFIRMED_WEB_MATCH`: Found only via web search fallback — warn the user to verify manually at the official portal before filing.
   - `NOT_FOUND`: Not found in official registries or indexed archives — never fabricate or guess citations.
3. **Always surface `warnings`:**
   - If any tool returns non-empty `warnings` (such as an official portal timeout, HTTP 429 rate limit, or 5xx outage), inform the user plainly so they know why results may be partial.
4. **Built-In Prompt Templates:**
   - Use `verify_citations_in_draft`, `research_statute_and_precedent`, and `map_court_hierarchy` for structured legal workflows.
