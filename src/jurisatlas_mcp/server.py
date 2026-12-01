# -*- coding: utf-8 -*-
"""
JurisAtlas Unified Multi-Jurisdiction Legal Research MCP Server (`jurisatlas-mcp`).

Exposes 7 clean, read-only MCP tools (instead of 252 per-country duplicate tools) and
3 native `@mcp.prompt` legal research templates across all 42+ JurisAtlas jurisdictions.

Supports:
- Country filtering via `--countries uk,ch,eu` or `JURISATLAS_COUNTRIES=uk,ch,eu` (default `all`)
- Local `stdio` transport (Claude Desktop, Cursor, VS Code, Windsurf, Antigravity, Codex CLI)
- Hosted/remote `streamable-http` transport (`--transport streamable-http --host 127.0.0.1 --port 8000`)
"""
from __future__ import annotations

import argparse
import logging
import os
import pathlib
import sys
from typing import Any, Dict, List, Optional

# Support direct script execution (e.g. `uv run src/jurisatlas_mcp/server.py` from MCPB bundles)
if __package__ in (None, ""):
    _src_root = str(pathlib.Path(__file__).resolve().parents[1])
    if _src_root not in sys.path:
        sys.path.insert(0, _src_root)
    from jurisatlas_mcp.engine import (  # type: ignore[no-redef]
        get_legal_document_markdown_for_jurisdiction,
        list_court_hierarchy_for_jurisdiction,
        search_case_law_for_jurisdiction,
        search_legislation_for_jurisdiction,
        search_tiered_court_decisions_for_jurisdiction,
        verify_citation_for_jurisdiction,
    )
    from jurisatlas_mcp.jurisdictions import (  # type: ignore[no-redef]
        JURISDICTIONS,
        REGIONAL_PRESETS,
        list_jurisdictions_data,
        parse_country_filter,
        resolve_jurisdiction,
    )
else:
    from .engine import (
        get_legal_document_markdown_for_jurisdiction,
        list_court_hierarchy_for_jurisdiction,
        search_case_law_for_jurisdiction,
        search_legislation_for_jurisdiction,
        search_tiered_court_decisions_for_jurisdiction,
        verify_citation_for_jurisdiction,
    )
    from .jurisdictions import (
        JURISDICTIONS,
        REGIONAL_PRESETS,
        list_jurisdictions_data,
        parse_country_filter,
        resolve_jurisdiction,
    )

from fastmcp import FastMCP
from pydantic import Field

__version__ = "2.0.1"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("jurisatlas_mcp.server")

READ_ONLY_ANNOTATIONS: Dict[str, Any] = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": True,
}

TOOL_NAMES = (
    "list_jurisdictions",
    "search_legislation",
    "search_case_law",
    "get_legal_document_markdown",
    "list_court_hierarchy",
    "search_tiered_court_decisions",
    "verify_citation",
)

PROMPT_NAMES = (
    "verify_citations_in_draft",
    "research_statute_and_precedent",
    "map_court_hierarchy",
)


def create_server(countries: Optional[str] = None) -> FastMCP:
    """
    Create a configured JurisAtlas FastMCP 2.x server instance.

    Parameters
    ----------
    countries:
        Comma-separated ISO codes, country names, regional presets (e.g. `'uk,ch,eu'`,
        `'dach'`), or `'all'` / `None` to enable all registered jurisdictions.
    """
    enabled_codes: Optional[List[str]] = parse_country_filter(countries)
    enabled_count = len(enabled_codes) if enabled_codes is not None else len(JURISDICTIONS)
    scope_desc = (
        ", ".join(c.upper() for c in enabled_codes)
        if enabled_codes is not None
        else f"all {enabled_count} registered jurisdictions"
    )

    server = FastMCP(
        name="jurisatlas-mcp",
        instructions=(
            f"JurisAtlas v{__version__} — Unified read-only official legal research, multi-tier "
            f"judicial hierarchy search, and honest citation verification MCP server covering "
            f"{scope_desc}. Always call `list_jurisdictions` if unsure of a country code, pass "
            f"`jurisdiction` (e.g. 'uk', 'ch', 'eu', 'de', 'us') to every legal tool, respect "
            f"`source_tier` ('official_registry_api' vs 'web_search_fallback') and `verify_citation` "
            f"statuses ('VERIFIED_OFFICIAL_RECORD', 'UNCONFIRMED_WEB_MATCH', 'NOT_FOUND'), and "
            f"always surface any `warnings` returned by official portals."
        ),
    )

    # Store configuration metadata on the server object for clean inspection & testing
    server._jurisatlas_enabled_codes = enabled_codes  # type: ignore[attr-defined]

    @server.tool(
        description=(
            "List enabled JurisAtlas jurisdictions with ISO codes, regional groups, official "
            "legislation & case law portals, native API coverage, and citation examples. "
            "Call this first whenever you need to know which country codes are available."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    async def list_jurisdictions(
        group: str = Field(
            "",
            description=(
                "Optional regional group filter (e.g. 'Common Law', 'EFTA', 'EU Member State', "
                "'Western Balkans', 'European Union')."
            ),
        ),
        search: str = Field(
            "",
            description="Optional keyword filter matching country name, ISO code, or portal name.",
        ),
    ) -> Dict[str, Any]:
        group = group if isinstance(group, str) else ""
        search = search if isinstance(search, str) else ""
        items = list_jurisdictions_data(
            enabled_codes=enabled_codes,
            group=group,
            search=search,
        )
        return {
            "server": "jurisatlas-mcp",
            "version": __version__,
            "filter_active": enabled_codes is not None,
            "enabled_filter_codes": enabled_codes if enabled_codes is not None else "all",
            "regional_presets": list(REGIONAL_PRESETS.keys()),
            "count": len(items),
            "jurisdictions": items,
        }

    @server.tool(
        description=(
            "Search official national legislation (statutes, acts, codes, regulations, official "
            "gazettes) for a given jurisdiction (e.g. 'uk', 'us', 'ch', 'de', 'eu', 'at', 'pl', "
            "'se', 'no', 'ee', 'ie', or country name). Every result includes `source_tier` "
            "('official_registry_api' or 'web_search_fallback') and transparent portal `warnings`."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    async def search_legislation(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction ISO code or country name (e.g. 'uk', 'ch', 'eu', 'de', 'us', 'Switzerland').",
        ),
        query: str = Field(
            ...,
            description="Keywords, statute title, section, or citation number to search.",
        ),
        year: Optional[int] = Field(
            None,
            description="Optional enactment year filter.",
        ),
        limit: int = Field(
            10,
            ge=1,
            le=50,
            description="Maximum number of legislative records to return (1-50).",
        ),
    ) -> Dict[str, Any]:
        return await search_legislation_for_jurisdiction(
            jurisdiction=jurisdiction,
            query=query,
            year=year,
            limit=limit,
            enabled_codes=enabled_codes,
        )

    @server.tool(
        description=(
            "Search court decisions and binding precedents via official judicial APIs and indexed "
            "national court archives for a specified jurisdiction. Every decision includes "
            "`source_tier` ('official_registry_api' or 'web_search_fallback') and transparent `warnings`."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    async def search_case_law(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction ISO code or country name (e.g. 'uk', 'ch', 'eu', 'de', 'us').",
        ),
        query: str = Field(
            ...,
            description="Legal issue, keywords, party name, ECLI, or case number.",
        ),
        court: str = Field(
            "",
            description="Optional court or canton/circuit filter (e.g. 'UKSC', 'scotus', 'BGer', 'ZH', 'BGH').",
        ),
        limit: int = Field(
            10,
            ge=1,
            le=50,
            description="Maximum number of decisions to return (1-50).",
        ),
    ) -> Dict[str, Any]:
        return await search_case_law_for_jurisdiction(
            jurisdiction=jurisdiction,
            query=query,
            court=court,
            limit=limit,
            enabled_codes=enabled_codes,
        )

    @server.tool(
        description=(
            "Retrieve full Markdown text of a legislation document or court judgment (HTML or PDF) "
            "for a specified jurisdiction using its URL, ECLI, ELI, or official identifier. "
            "Supports 5,000-character pagination and surfaces transparent `warnings` if blocked."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    async def get_legal_document_markdown(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction ISO code or country name (e.g. 'uk', 'ch', 'eu', 'us').",
        ),
        document_id_or_url: str = Field(
            ...,
            description="Document URL (.html or .pdf), ECLI, ELI, U.S.C. citation, or ID returned by search tools.",
        ),
        page: int = Field(
            1,
            ge=1,
            description="Page number (5,000 characters per page).",
        ),
    ) -> Dict[str, Any]:
        return await get_legal_document_markdown_for_jurisdiction(
            jurisdiction=jurisdiction,
            document_id_or_url=document_id_or_url,
            page=page,
            enabled_codes=enabled_codes,
        )

    @server.tool(
        description=(
            "Return the complete 3-tier judicial hierarchy for a specified jurisdiction: "
            "Tier 1 (First Instance / Trial / Municipal / District Courts), "
            "Tier 2 (Regional / Cantonal / County / Appellate Courts), "
            "Tier 3 (Supreme / Cassation / Constitutional Courts), and official court sub-portals."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    async def list_court_hierarchy(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction ISO code or country name (e.g. 'uk', 'ch', 'ba', 'de', 'us').",
        ),
    ) -> Dict[str, Any]:
        return await list_court_hierarchy_for_jurisdiction(
            jurisdiction=jurisdiction,
            enabled_codes=enabled_codes,
        )

    @server.tool(
        description=(
            "Search court decisions in a specified jurisdiction filtered by judicial tier "
            "('first_instance', 'appellate_regional', 'supreme_constitutional', or 'all') "
            "or a specific regional/sub-court key from `list_court_hierarchy`."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    async def search_tiered_court_decisions(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction ISO code or country name (e.g. 'uk', 'ch', 'ba', 'de').",
        ),
        query: str = Field(
            ...,
            description="Legal issue, statute article, case number, or keywords.",
        ),
        tier: str = Field(
            "appellate_regional",
            description="Judicial tier: 'first_instance', 'appellate_regional', 'supreme_constitutional', or 'all'.",
        ),
        sub_court: str = Field(
            "",
            description="Optional specific court/canton/region key from `list_court_hierarchy`.",
        ),
        limit: int = Field(
            10,
            ge=1,
            le=50,
            description="Maximum number of decisions to return (1-50).",
        ),
    ) -> Dict[str, Any]:
        return await search_tiered_court_decisions_for_jurisdiction(
            jurisdiction=jurisdiction,
            query=query,
            tier=tier,
            sub_court=sub_court,
            limit=limit,
            enabled_codes=enabled_codes,
        )

    @server.tool(
        description=(
            "No-Hallucination Citation Verifier for any enabled jurisdiction. "
            "Returns `status: 'VERIFIED_OFFICIAL_RECORD'` ONLY when confirmed directly against an "
            "official government or court registry API (`source_tier == 'official_registry_api'`). "
            "Returns `'UNCONFIRMED_WEB_MATCH'` with a disclaimer if matches came ONLY from web "
            "search fallback, or `'NOT_FOUND'` if no record was found."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    async def verify_citation(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction ISO code or country name (e.g. 'uk', 'ch', 'eu', 'de', 'us').",
        ),
        citation: str = Field(
            ...,
            description="Case citation, ECLI, ELI, or statute reference to verify (e.g. '[2024] UKSC 12', 'BGE 149 III 12', '42 U.S.C. § 1983').",
        ),
    ) -> Dict[str, Any]:
        return await verify_citation_for_jurisdiction(
            jurisdiction=jurisdiction,
            citation=citation,
            enabled_codes=enabled_codes,
        )

    # --- 3 Native @mcp.prompt Legal Research Templates ---

    @server.prompt(
        name="verify_citations_in_draft",
        description=(
            "Audit every statutory and case law citation inside a legal draft against official "
            "registries and produce a clear trust-labeled Verification Table."
        ),
    )
    def verify_citations_in_draft(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction code or name (e.g. 'uk', 'ch', 'eu', 'de', 'us').",
        ),
        draft_text: str = Field(
            ...,
            description="Draft brief, memo, contract, or legal text containing citations to verify.",
        ),
    ) -> str:
        resolved_label = jurisdiction
        try:
            spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
            resolved_label = f"{spec['name']} ({spec['code_upper']})"
        except ValueError:
            pass

        return (
            f"You are conducting a strict no-hallucination citation audit for **{resolved_label}**.\n\n"
            "Follow these exact steps:\n"
            "1. Extract every statute, code article, regulation, ECLI/ELI, and court case citation "
            "referenced in the draft text below.\n"
            f"2. For each citation, call `verify_citation(jurisdiction='{jurisdiction}', citation=...)`.\n"
            "3. Classify each citation strictly according to the tool's returned `status`:\n"
            "   - `VERIFIED_OFFICIAL_RECORD` — confirmed directly via an official government/court API (`official_registry_api`).\n"
            "   - `UNCONFIRMED_WEB_MATCH` — found ONLY via web search fallback (`web_search_fallback`); flag clearly as requiring manual verification at the official portal.\n"
            "   - `NOT_FOUND` — no matching record found; flag as high-risk / potentially inaccurate or hallucinated.\n"
            "4. If any tool response includes non-empty `warnings` (e.g. official portal timeout or HTTP 429/503), "
            "report those portal warnings explicitly in a dedicated **Portal Availability Notes** section.\n"
            "5. Present a clean Markdown **Citation Verification Table** with columns: "
            "`Citation` | `Status` | `Source Tier` | `Official Link` | `Action Needed`.\n"
            "Never invent or alter citations to make them pass.\n\n"
            f"### Draft Text to Audit\n\n{draft_text}"
        )

    @server.prompt(
        name="research_statute_and_precedent",
        description=(
            "Run structured statutory and multi-tier case law research on a legal issue in a target "
            "jurisdiction, ending with verified authorities and official links."
        ),
    )
    def research_statute_and_precedent(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction code or name (e.g. 'uk', 'ch', 'eu', 'de', 'us').",
        ),
        legal_issue: str = Field(
            ...,
            description="The legal question, doctrine, or dispute to research.",
        ),
        court_tier: str = Field(
            "supreme_constitutional",
            description="Preferred judicial tier: 'first_instance', 'appellate_regional', 'supreme_constitutional', or 'all'.",
        ),
    ) -> str:
        resolved_label = jurisdiction
        try:
            spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
            resolved_label = f"{spec['name']} ({spec['code_upper']})"
        except ValueError:
            pass

        return (
            f"Conduct structured legal research for **{resolved_label}** on the following issue:\n"
            f"> {legal_issue}\n\n"
            "Follow this research workflow:\n"
            f"1. Call `list_court_hierarchy(jurisdiction='{jurisdiction}')` to identify the exact binding courts and official portals.\n"
            f"2. Call `search_legislation(jurisdiction='{jurisdiction}', query=...)` to locate governing statutes, codes, or regulations.\n"
            f"3. Call `search_case_law(jurisdiction='{jurisdiction}', query=...)` and "
            f"`search_tiered_court_decisions(jurisdiction='{jurisdiction}', query=..., tier='{court_tier}')` "
            "to gather relevant judicial decisions.\n"
            "4. For the 1-3 most relevant authorities, call `get_legal_document_markdown` to inspect the actual statutory text or judgment reasoning.\n"
            "5. Before citing any authority in your final memorandum, call `verify_citation` and label every citation "
            "with its trust status (`VERIFIED_OFFICIAL_RECORD` vs `UNCONFIRMED_WEB_MATCH`).\n"
            "6. Structure your final answer with: **Executive Summary**, **Applicable Legislation**, "
            "**Key Precedents**, **Official Sources & Verification Status**, and **Portal Warnings (if any)**."
        )

    @server.prompt(
        name="map_court_hierarchy",
        description=(
            "Map a jurisdiction's 3-tier court hierarchy, appellate pathway, and official court portals."
        ),
    )
    def map_court_hierarchy(
        jurisdiction: str = Field(
            ...,
            description="Target jurisdiction code or name (e.g. 'uk', 'ch', 'ba', 'de', 'us').",
        ),
        dispute_type: str = Field(
            "",
            description="Optional dispute category (e.g. 'commercial contract', 'employment', 'administrative appeal', 'criminal').",
        ),
    ) -> str:
        resolved_label = jurisdiction
        try:
            spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
            resolved_label = f"{spec['name']} ({spec['code_upper']})"
        except ValueError:
            pass

        dispute_clause = (
            f" focusing specifically on **{dispute_type}** matters"
            if dispute_type.strip()
            else ""
        )

        return (
            f"Map the complete judicial hierarchy for **{resolved_label}**{dispute_clause}.\n\n"
            "Follow these steps:\n"
            f"1. Call `list_court_hierarchy(jurisdiction='{jurisdiction}')`.\n"
            "2. Present a clear 3-tier overview:\n"
            "   - **Tier 1 — First Instance (Trial / Municipal / District Courts)**\n"
            "   - **Tier 2 — Regional / Cantonal / Appellate Courts**\n"
            "   - **Tier 3 — Supreme & Constitutional Courts**\n"
            "3. Explain the typical appeal pathway from Tier 1 to Tier 3 for this jurisdiction"
            f"{dispute_clause}.\n"
            "4. List the official court portal links and any regional sub-portals returned by the tool."
        )

    return server


# Top-level FastMCP server instance (standard FastMCP Cloud entrypoint: `src/jurisatlas_mcp/server.py:mcp`).
# Honors JURISATLAS_COUNTRIES env var when set (defaults to all registered jurisdictions).
mcp = create_server(countries=os.environ.get("JURISATLAS_COUNTRIES"))


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments with environment variable fallbacks (including platform `$PORT`)."""
    env_countries = os.environ.get("JURISATLAS_COUNTRIES", "all")
    env_transport = os.environ.get("JURISATLAS_TRANSPORT", "stdio")
    env_host = os.environ.get("JURISATLAS_HOST") or os.environ.get("HOST") or "127.0.0.1"
    raw_port = os.environ.get("JURISATLAS_PORT") or os.environ.get("PORT") or "8000"
    env_port = int(raw_port)
    env_path = os.environ.get("JURISATLAS_HTTP_PATH", "/mcp")

    parser = argparse.ArgumentParser(
        prog="jurisatlas-mcp",
        description=(
            "JurisAtlas Unified Multi-Jurisdiction Legal Research MCP Server "
            "(42+ Jurisdictions, 7 Read-Only Tools, 3 Legal Prompts)."
        ),
    )
    parser.add_argument(
        "--countries",
        default=env_countries,
        help=(
            "Comma-separated country codes, names, or presets (e.g. 'uk,ch,eu', 'dach', 'all'). "
            "Overrides JURISATLAS_COUNTRIES env var. Default: 'all'."
        ),
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default=env_transport,
        help="MCP transport mode: 'stdio' (local AI apps) or 'streamable-http' (remote HTTP). Default: 'stdio'.",
    )
    parser.add_argument(
        "--host",
        default=env_host,
        help="Bind host when using --transport streamable-http. Default: '127.0.0.1'.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=env_port,
        help="Bind port when using --transport streamable-http. Default: 8000.",
    )
    parser.add_argument(
        "--path",
        default=env_path,
        help="HTTP endpoint path when using --transport streamable-http. Default: '/mcp'.",
    )
    parser.add_argument(
        "--list-jurisdictions",
        action="store_true",
        help="Print enabled jurisdictions and exit without starting the MCP server.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"jurisatlas-mcp {__version__}",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> None:
    """CLI entrypoint for `jurisatlas-mcp`."""
    args = parse_args(argv)
    enabled_codes = parse_country_filter(args.countries)

    if args.list_jurisdictions:
        items = list_jurisdictions_data(enabled_codes=enabled_codes)
        print(f"JurisAtlas MCP v{__version__} — {len(items)} enabled jurisdiction(s):")
        for item in items:
            print(f"  {item['code']:<4} | {item['name']:<26} | {item['group']}")
        return

    server = create_server(countries=args.countries)
    if args.transport == "streamable-http":
        logger.info(
            "Starting jurisatlas-mcp v%s over Streamable HTTP on http://%s:%d%s",
            __version__,
            args.host,
            args.port,
            args.path,
        )
        server.run(
            transport="streamable-http",
            host=args.host,
            port=args.port,
            path=args.path,
        )
    else:
        server.run(transport="stdio")


if __name__ == "__main__":
    main()
