# -*- coding: utf-8 -*-
"""
Comprehensive Test Suite for `jurisatlas-mcp` v2.0.1.

Covers:
1. Loading all 42 built-in jurisdictions + Türkiye (`tr`) 43rd jurisdiction & metadata integrity
2. Extensible registry (`register_jurisdiction`, `register_external_provider`, `EXTERNAL_PROVIDERS`)
3. `--countries` & `JURISATLAS_COUNTRIES` filtering, regional presets, and resolution safeguards
4. Exact 7-tool FastMCP registration + read-only annotations
5. Exact 3 `@mcp.prompt` registration & rendering
6. Honest citation verification semantics (`VERIFIED_OFFICIAL_RECORD` vs `UNCONFIRMED_WEB_MATCH` vs `NOT_FOUND`)
7. Transparent portal error `warnings` propagation (timeouts, HTTP 429, HTTP 503, connect errors)
8. Multi-API coverage across UK, US, CH, DE, AT, NL, PL, EU, and multi-tier BA search
9. CLI argument parsing (stdio + Streamable HTTP + env vars + `--list-jurisdictions`)
10. Claude Desktop `.mcpb` v0.4 bundle builder & ZIP/manifest validation
"""
from __future__ import annotations

import json
import pathlib
import sys
import zipfile
from typing import Any, Dict, List
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from jurisatlas_mcp import (
    EXTERNAL_PROVIDERS,
    JURISDICTIONS,
    PROMPT_NAMES,
    SOURCE_TIER_OFFICIAL,
    SOURCE_TIER_WEB_FALLBACK,
    STATUS_NOT_FOUND,
    STATUS_UNCONFIRMED_WEB,
    STATUS_VERIFIED_OFFICIAL,
    TOOL_NAMES,
    JurisdictionNotFoundError,
    create_server,
    parse_args,
    parse_country_filter,
    register_external_provider,
    register_jurisdiction,
    resolve_jurisdiction,
    search_case_law_for_jurisdiction,
    search_legislation_for_jurisdiction,
    search_tiered_court_decisions_for_jurisdiction,
    unregister_jurisdiction,
    verify_citation_for_jurisdiction,
)
from jurisatlas_mcp._catalog_data import BUILTIN_JURISDICTIONS
from jurisatlas_mcp import engine, server as server_mod

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_mcpb as mcpb_builder  # noqa: E402


EXPECTED_42_CODES = {
    "uk", "us", "au", "nz", "eu",
    "no", "is", "li", "ch",
    "ba", "rs", "me", "mk", "xk", "al",
    "at", "be", "bg", "hr", "cy", "cz", "dk", "ee", "fi",
    "fr", "de", "gr", "hu", "ie", "it", "lv", "lt", "lu",
    "mt", "nl", "pl", "pt", "ro", "sk", "si", "es", "se",
}


# ---------------------------------------------------------------------------
# Helpers for Async HTTP Mocking
# ---------------------------------------------------------------------------


def _mock_response(
    status_code: int = 200,
    *,
    text: str = "",
    json_data: Any = None,
    url: str = "https://example.gov/",
) -> httpx.Response:
    req = httpx.Request("GET", url)
    if json_data is not None:
        return httpx.Response(status_code, json=json_data, request=req)
    return httpx.Response(status_code, text=text, request=req)


def _mock_client(get_side_effect=None, post_side_effect=None) -> MagicMock:
    client = MagicMock(spec=httpx.AsyncClient)
    client.is_closed = False
    client.get = AsyncMock(side_effect=get_side_effect)
    client.post = AsyncMock(side_effect=post_side_effect)
    return client


async def _empty_archive(*_args: Any, **_kwargs: Any) -> Dict[str, Any]:
    return {"results": [], "warnings": []}


def _web_fallback_archive(hits: List[Dict[str, Any]]) -> Any:
    async def _fake(*_args: Any, **_kwargs: Any) -> Dict[str, Any]:
        tagged = []
        for h in hits:
            item = dict(h)
            item["source_tier"] = SOURCE_TIER_WEB_FALLBACK
            tagged.append(item)
        return {"results": tagged, "warnings": []}

    return _fake


# ---------------------------------------------------------------------------
# 1. Jurisdiction Catalog & Extensibility Tests
# ---------------------------------------------------------------------------


def test_all_42_builtin_jurisdictions_and_turkiye_loaded() -> None:
    assert len(BUILTIN_JURISDICTIONS) == 42
    assert set(BUILTIN_JURISDICTIONS.keys()) == EXPECTED_42_CODES

    # Türkiye (`tr`) is registered via register_jurisdiction as the 43rd jurisdiction
    assert "tr" in JURISDICTIONS
    assert len(JURISDICTIONS) >= 43

    for code in EXPECTED_42_CODES | {"tr"}:
        spec = JURISDICTIONS[code]
        assert spec["code"] == code
        assert spec["code_upper"] == code.upper()
        assert spec["name"]
        assert spec["leg_url"]
        assert spec["case_url"]
        assert isinstance(spec["courts"], list) and len(spec["courts"]) >= 1

        hierarchy = spec["court_hierarchy"]
        for key in (
            "tier_1_first_instance",
            "tier_2_appellate_regional",
            "tier_3_supreme_constitutional",
            "tiered_database_name",
            "tiered_database_url",
            "sub_portals",
        ):
            assert key in hierarchy and hierarchy[key], f"{code} missing hierarchy.{key}"

        archive = spec["archive_profile"]
        for key in ("leg_sites", "case_sites", "tier_keywords"):
            assert key in archive and archive[key], f"{code} missing archive.{key}"


def test_resolution_case_insensitive_aliases_and_no_false_substring() -> None:
    assert resolve_jurisdiction("uk")["code"] == "uk"
    assert resolve_jurisdiction("UK")["code"] == "uk"
    assert resolve_jurisdiction("United Kingdom")["code"] == "uk"
    assert resolve_jurisdiction("Switzerland")["code"] == "ch"
    assert resolve_jurisdiction("Schweiz")["code"] == "ch"
    assert resolve_jurisdiction("European Union")["code"] == "eu"
    assert resolve_jurisdiction("USA")["code"] == "us"
    assert resolve_jurisdiction("Türkiye")["code"] == "tr"
    assert resolve_jurisdiction("Turkey")["code"] == "tr"
    assert resolve_jurisdiction("uyap")["code"] == "tr"

    # Unknown 2-letter token must NEVER substring-match Austria/Australia/etc.
    with pytest.raises(JurisdictionNotFoundError):
        resolve_jurisdiction("zz")
    with pytest.raises(JurisdictionNotFoundError):
        resolve_jurisdiction("au_invalid")


@pytest.mark.asyncio
async def test_extensible_registry_and_external_provider_dispatch() -> None:
    """Verify register_jurisdiction + EXTERNAL_PROVIDERS seamlessly plug in custom providers."""

    class MockTurkiyeProvider:
        async def search_legislation(
            self, query: str, year: int | None = None, limit: int = 10
        ) -> Dict[str, Any]:
            return {
                "results": [
                    {
                        "id": "TBK-6098-m344",
                        "title": f"6098 sayılı Türk Borçlar Kanunu — {query}",
                        "url": "https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=6098",
                        "source": "mevzuat.gov.tr",
                        "source_tier": SOURCE_TIER_OFFICIAL,
                    }
                ],
                "warnings": [],
            }

        async def search_case_law(
            self, query: str, court: str = "", limit: int = 10
        ) -> Dict[str, Any]:
            return {
                "decisions": [
                    {
                        "id": "YARGITAY-HGK-2023-123",
                        "title": f"Yargıtay HGK Kararı ({query})",
                        "url": "https://karararama.yargitay.gov.tr/karar/123",
                        "source": "karararama.yargitay.gov.tr",
                        "source_tier": SOURCE_TIER_OFFICIAL,
                    }
                ],
                "warnings": [],
            }

    register_external_provider("tr", MockTurkiyeProvider())
    try:
        assert "tr" in EXTERNAL_PROVIDERS
        leg = await search_legislation_for_jurisdiction("tr", "TBK 344")
        assert leg["code"] == "TR"
        assert leg["count"] == 1
        assert leg["results"][0]["source_tier"] == SOURCE_TIER_OFFICIAL

        ver = await verify_citation_for_jurisdiction("Türkiye", "Yargıtay HGK 2023/123")
        assert ver["status"] == STATUS_VERIFIED_OFFICIAL
        assert ver["verified_in_official_registry"] is True
        assert ver["official_match_count"] >= 1
    finally:
        EXTERNAL_PROVIDERS.pop("tr", None)

    # Also test registering and cleanly removing a brand-new synthetic jurisdiction
    register_jurisdiction(
        {
            "code": "jp",
            "name": "Japan",
            "group": "Asia-Pacific",
            "leg_url": "https://laws.e-gov.go.jp",
            "case_url": "https://www.courts.go.jp",
            "courts": ["Supreme Court of Japan"],
        },
        aliases=["nippon"],
    )
    try:
        assert resolve_jurisdiction("nippon")["code"] == "jp"
    finally:
        unregister_jurisdiction("jp")
    assert "jp" not in JURISDICTIONS


# ---------------------------------------------------------------------------
# 2. Country Filtering Tests
# ---------------------------------------------------------------------------


def test_parse_country_filter_variants() -> None:
    assert parse_country_filter(None) is None
    assert parse_country_filter("") is None
    assert parse_country_filter("all") is None
    assert parse_country_filter("*") is None
    assert parse_country_filter("${user_config.countries}") is None

    assert parse_country_filter("uk,ch,eu") == ["uk", "ch", "eu"]
    assert parse_country_filter("UK, Switzerland, European Union") == ["uk", "ch", "eu"]
    assert parse_country_filter("uk ch tr") == ["uk", "ch", "tr"]
    assert parse_country_filter("dach") == ["de", "at", "ch"]
    assert parse_country_filter("tr+eu") == ["tr", "eu"]
    assert parse_country_filter("eu+uk+ch") == ["eu", "uk", "ch"]
    assert len(parse_country_filter("eu-27") or []) == 27

    with pytest.raises(JurisdictionNotFoundError):
        parse_country_filter("uk,nonexistent_country")


@pytest.mark.asyncio
async def test_countries_filter_enforced_by_server() -> None:
    srv = create_server(countries="uk,ch,eu")
    tools = {t.name: t for t in await srv.list_tools()}

    res_obj = await srv.call_tool("list_jurisdictions", {})
    payload = json.loads(res_obj.content[0].text)
    assert payload["filter_active"] is True
    assert payload["count"] == 3
    assert [j["code"] for j in payload["jurisdictions"]] == ["uk", "ch", "eu"]

    # Calling an enabled jurisdiction works
    hier_res = await srv.call_tool("list_court_hierarchy", {"jurisdiction": "ch"})
    hier_payload = json.loads(hier_res.content[0].text)
    assert hier_payload["code"] == "CH"
    assert "Bundesgericht" in hier_payload["hierarchy"]["tier_3_supreme_constitutional"]

    # Calling a disabled jurisdiction raises clear error
    with pytest.raises(Exception, match="disabled"):
        await srv.call_tool("list_court_hierarchy", {"jurisdiction": "de"})

    assert len(tools) == 7


# ---------------------------------------------------------------------------
# 3. Tool Count, Names, Annotations & @mcp.prompt Registration Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_exact_7_tools_and_3_prompts_registered() -> None:
    srv = create_server(countries="all")

    tools = await srv.list_tools()
    tool_names = [t.name for t in tools]
    assert len(tool_names) == 7
    assert set(tool_names) == set(TOOL_NAMES)

    for tool in tools:
        assert tool.annotations is not None
        read_only = getattr(tool.annotations, "read_only_hint", None)
        if read_only is None:
            read_only = getattr(tool.annotations, "readOnlyHint", None)
        destructive = getattr(tool.annotations, "destructive_hint", None)
        if destructive is None:
            destructive = getattr(tool.annotations, "destructiveHint", None)
        assert read_only is True
        assert destructive is False

    prompts = await srv.list_prompts()
    prompt_names = [p.name for p in prompts]
    assert len(prompt_names) == 3
    assert set(prompt_names) == set(PROMPT_NAMES)

    # Render all 3 prompts and verify structured guidance content
    p1 = await srv.render_prompt(
        "verify_citations_in_draft",
        {"jurisdiction": "uk", "draft_text": "See [2024] UKSC 12 and UKPGA 2018/12."},
    )
    p1_text = " ".join(getattr(m.content, "text", str(m.content)) for m in p1.messages)
    assert "United Kingdom (UK)" in p1_text
    assert "VERIFIED_OFFICIAL_RECORD" in p1_text
    assert "UNCONFIRMED_WEB_MATCH" in p1_text
    assert "NOT_FOUND" in p1_text

    p2 = await srv.render_prompt(
        "research_statute_and_precedent",
        {"jurisdiction": "ch", "legal_issue": "Breach of contract under OR Art. 97"},
    )
    p2_text = " ".join(getattr(m.content, "text", str(m.content)) for m in p2.messages)
    assert "Switzerland (CH)" in p2_text
    assert "search_legislation" in p2_text
    assert "verify_citation" in p2_text

    p3 = await srv.render_prompt(
        "map_court_hierarchy",
        {"jurisdiction": "de", "dispute_type": "commercial contract"},
    )
    p3_text = " ".join(getattr(m.content, "text", str(m.content)) for m in p3.messages)
    assert "Germany (DE)" in p3_text
    assert "list_court_hierarchy" in p3_text
    assert "commercial contract" in p3_text


# ---------------------------------------------------------------------------
# 4. Honest Citation Trust Semantics Tests (verify_citation)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_verify_citation_verified_official_record() -> None:
    uk_atom = """<?xml version="1.0" encoding="utf-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>https://caselaw.nationalarchives.gov.uk/uksc/2024/12</id>
        <title>Test v Example [2024] UKSC 12</title>
        <updated>2024-04-10T10:00:00Z</updated>
      </entry>
    </feed>"""

    def fake_get(url: str, **_kwargs: Any) -> httpx.Response:
        if "caselaw.nationalarchives.gov.uk" in url:
            return _mock_response(200, text=uk_atom, url=url)
        if "judiciary.uk" in url:
            return _mock_response(200, json_data=[], url=url)
        if "legislation.gov.uk" in url:
            return _mock_response(200, text="<feed></feed>", url=url)
        return _mock_response(200, text="", url=url)

    client = _mock_client(get_side_effect=fake_get)
    with patch.object(engine, "_live_archive_search", side_effect=_empty_archive):
        res = await verify_citation_for_jurisdiction("uk", "[2024] UKSC 12", client=client)

    assert res["status"] == STATUS_VERIFIED_OFFICIAL
    assert res["verified_in_official_registry"] is True
    assert res["official_match_count"] == 1
    assert res["web_fallback_match_count"] == 0
    assert res["matches"][0]["source_tier"] == SOURCE_TIER_OFFICIAL
    assert res["warnings"] == []


@pytest.mark.asyncio
async def test_verify_citation_unconfirmed_web_match_only() -> None:
    """When ONLY DDGS/Yahoo web fallback returns matches, status MUST be UNCONFIRMED_WEB_MATCH."""
    client = _mock_client(
        get_side_effect=lambda url, **_kw: _mock_response(
            200, json_data=[] if "judiciary" in url else None, text="<feed></feed>", url=url
        )
    )
    fallback_hits = [
        {
            "id": "https://www.bailii.org/uk/cases/UKSC/2024/99.html",
            "title": "Unconfirmed Web Mirror [2024] UKSC 99",
            "url": "https://www.bailii.org/uk/cases/UKSC/2024/99.html",
            "snippet": "Excerpt from web index",
            "is_pdf": False,
            "source": "www.bailii.org",
        }
    ]

    with patch.object(engine, "_live_archive_search", side_effect=_web_fallback_archive(fallback_hits)):
        res = await verify_citation_for_jurisdiction("uk", "[2024] UKSC 99", client=client)

    assert res["status"] == STATUS_UNCONFIRMED_WEB
    assert res["verified_in_official_registry"] is False
    assert res["official_match_count"] == 0
    assert res["web_fallback_match_count"] >= 1
    assert all(m["source_tier"] == SOURCE_TIER_WEB_FALLBACK for m in res["matches"])
    assert "web search fallback" in res["verification_note"].lower()
    assert any("web search fallback" in w.lower() for w in res["warnings"])


@pytest.mark.asyncio
async def test_verify_citation_not_found() -> None:
    client = _mock_client(
        get_side_effect=lambda url, **_kw: _mock_response(
            200, json_data=[] if "judiciary" in url else None, text="<feed></feed>", url=url
        )
    )
    with patch.object(engine, "_live_archive_search", side_effect=_empty_archive):
        res = await verify_citation_for_jurisdiction(
            "uk", "[2099] UKSC 999999 FAKE", client=client
        )

    assert res["status"] == STATUS_NOT_FOUND
    assert res["verified_in_official_registry"] is False
    assert res["match_count"] == 0
    assert res["matches"] == []


@pytest.mark.asyncio
async def test_verify_citation_mixed_official_and_web_prefers_official() -> None:
    """If >=1 official API match exists alongside web matches, status is VERIFIED_OFFICIAL_RECORD
    and every match preserves its own honest source_tier."""
    de_case_json = {
        "member": [
            {
                "item": {
                    "@id": "/v1/case/BGH-2024-12",
                    "documentNumber": "KORE12345",
                    "ecli": "ECLI:DE:BGH:2024:100124UVIII_ZR_12.23.0",
                    "headline": "BGH Urteil VIII ZR 12/23",
                    "courtName": "BGH",
                    "decisionDate": "2024-01-10",
                }
            }
        ]
    }

    def fake_get(url: str, **_kw: Any) -> httpx.Response:
        if "rechtsprechung" in url:
            return _mock_response(200, json_data=de_case_json, url=url)
        return _mock_response(200, json_data={"member": []}, url=url)

    client = _mock_client(get_side_effect=fake_get)
    web_hits = [
        {
            "id": "https://openjur.de/u/999.html",
            "title": "openJur mirror",
            "url": "https://openjur.de/u/999.html",
            "snippet": "Mirror snippet",
            "is_pdf": False,
            "source": "openjur.de",
        }
    ]
    with patch.object(engine, "_live_archive_search", side_effect=_web_fallback_archive(web_hits)):
        res = await verify_citation_for_jurisdiction(
            "de", "ECLI:DE:BGH:2024:100124UVIII_ZR_12.23.0", client=client
        )

    assert res["is_valid_ecli_syntax"] is True
    assert res["status"] == STATUS_VERIFIED_OFFICIAL
    assert res["verified_in_official_registry"] is True
    assert res["official_match_count"] == 1
    assert res["web_fallback_match_count"] >= 1
    assert res["matches"][0]["source_tier"] == SOURCE_TIER_OFFICIAL
    assert any(m["source_tier"] == SOURCE_TIER_WEB_FALLBACK for m in res["matches"])


# ---------------------------------------------------------------------------
# 5. Transparent Portal Error Warning Propagation Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_portal_timeout_emits_transparent_warning() -> None:
    client = _mock_client(
        get_side_effect=httpx.ReadTimeout("Read timed out after 30s")
    )
    with patch.object(engine, "_live_archive_search", side_effect=_empty_archive):
        res = await search_legislation_for_jurisdiction("uk", "Data Protection Act", client=client)

    assert res["count"] == 0
    assert len(res["warnings"]) >= 1
    assert any("timed out" in w.lower() and "legislation.gov.uk" in w for w in res["warnings"])


@pytest.mark.asyncio
async def test_portal_rate_limit_429_and_503_emit_warnings() -> None:
    client_429 = _mock_client(
        get_side_effect=lambda url, **_kw: _mock_response(429, text="Too Many Requests", url=url)
    )
    with patch.object(engine, "_live_archive_search", side_effect=_empty_archive):
        res_429 = await search_case_law_for_jurisdiction("us", "Roe v. Wade", client=client_429)

    assert res_429["count"] == 0
    assert any("429" in w and "rate-limited" in w.lower() for w in res_429["warnings"])

    client_503 = _mock_client(
        post_side_effect=lambda url, **_kw: _mock_response(503, text="Service Unavailable", url=url)
    )
    with patch.object(engine, "_live_archive_search", side_effect=_empty_archive):
        res_503 = await search_case_law_for_jurisdiction("ch", "BGE 149 III 12", client=client_503)

    assert res_503["count"] == 0
    assert any("503" in w and "mcp.entscheidsuche.ch" in w for w in res_503["warnings"])


@pytest.mark.asyncio
async def test_verify_citation_propagates_connect_error_warnings() -> None:
    client = _mock_client(
        get_side_effect=httpx.ConnectError("DNS lookup failed"),
    )
    with patch.object(engine, "_live_archive_search", side_effect=_empty_archive):
        res = await verify_citation_for_jurisdiction("pl", "I CSK 123/23", client=client)

    assert res["status"] == STATUS_NOT_FOUND
    assert len(res["warnings"]) >= 2
    assert any("saos.org.pl" in w and "unreachable" in w.lower() for w in res["warnings"])
    assert any("api.sejm.gov.pl" in w and "unreachable" in w.lower() for w in res["warnings"])


# ---------------------------------------------------------------------------
# 6. Multi-API & Tiered Judicial Hierarchy Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_ch_entscheidsuche_jsonrpc_and_ba_tiered_search() -> None:
    inner_hits = json.dumps(
        {
            "hits": [
                {
                    "id": "CH_BGer_001_4A_123_2024",
                    "title": "BGer 4A_123/2024",
                    "court": "BGer",
                    "canton": "CH",
                    "decision_date": "2024-06-01",
                    "abstract": "OR Art. 97 breach of contract",
                    "text": "Full judgment excerpt...",
                    "document_url": "https://entscheidsuche.ch/docs/CH_BGer/4A_123_2024.html",
                    "is_pdf": False,
                }
            ]
        }
    )
    rpc_payload = {"jsonrpc": "2.0", "id": 1, "result": {"content": [{"text": inner_hits}]}}
    client = _mock_client(
        post_side_effect=lambda url, **_kw: _mock_response(200, json_data=rpc_payload, url=url)
    )
    with patch.object(engine, "_live_archive_search", side_effect=_empty_archive):
        ch_res = await search_case_law_for_jurisdiction("ch", "OR Art. 97", court="BGer", client=client)

    assert ch_res["count"] == 1
    assert ch_res["decisions"][0]["source"] == "mcp.entscheidsuche.ch"
    assert ch_res["decisions"][0]["source_tier"] == SOURCE_TIER_OFFICIAL

    # Test Bosnian tiered sub-court search (Cantonal Court Sarajevo)
    ba_hits = [
        {
            "id": "https://katsud-sarajevo.pravosudje.ba/decision/1",
            "title": "Presuda Kantonalnog suda u Sarajevu",
            "url": "https://katsud-sarajevo.pravosudje.ba/decision/1",
            "snippet": "Zakon o obligacionim odnosima",
            "is_pdf": False,
            "source": "katsud-sarajevo.pravosudje.ba",
        }
    ]
    with patch.object(engine, "_live_archive_search", side_effect=_web_fallback_archive(ba_hits)):
        ba_res = await search_tiered_court_decisions_for_jurisdiction(
            "ba",
            "naknada štete",
            tier="appellate_regional",
            sub_court="kantonalni_sud_sarajevo_ks",
        )

    assert ba_res["code"] == "BA"
    assert ba_res["matched_sub_court"] == "kantonalni_sud_sarajevo_ks"
    assert ba_res["official_tiered_portal"] == "https://katsud-sarajevo.pravosudje.ba"
    assert ba_res["count"] == 1
    assert ba_res["decisions"][0]["source_tier"] == SOURCE_TIER_WEB_FALLBACK


@pytest.mark.asyncio
async def test_additional_native_apis_and_document_markdown() -> None:
    """Verify US (USC + eCFR + CourtListener), EU (HUDOC), NL (Rechtspraak), and CH doc fetch."""

    def fake_get(url: str, **_kw: Any) -> httpx.Response:
        if "uscode.house.gov/us/usc/t42/s1983" in url:
            return _mock_response(200, text="<html><title>42 U.S.C. 1983</title><body>Civil action for deprivation of rights</body></html>", url=url)
        if "ecfr.gov/api/search" in url:
            return _mock_response(
                200,
                json_data={
                    "results": [
                        {
                            "hierarchy": {"title": "21", "section": "314.50"},
                            "headings": {"section": "Content and format of an NDA"},
                            "full_text_excerpt": "Application requirements...",
                            "starts_on": "2024-01-01",
                        }
                    ]
                },
                url=url,
            )
        if "courtlistener.com" in url:
            return _mock_response(
                200,
                json_data={
                    "results": [
                        {
                            "cluster_id": 108713,
                            "caseName": "Roe v. Wade",
                            "court": "scotus",
                            "dateFiled": "1973-01-22",
                            "citation": ["410 U.S. 113"],
                            "absolute_url": "/opinion/108713/roe-v-wade/",
                            "snippet": "Supreme Court opinion",
                        }
                    ]
                },
                url=url,
            )
        if "hudoc.echr.coe.int" in url:
            return _mock_response(
                200,
                json_data={
                    "results": [
                        {
                            "columns": {
                                "itemid": "001-12345",
                                "docname": "CASE OF EXAMPLE v. STATE",
                                "kpdate": "2024-02-01",
                                "ecli": "ECLI:CE:ECHR:2024:0201JUD0012345",
                            }
                        }
                    ]
                },
                url=url,
            )
        if "data.rechtspraak.nl" in url:
            atom = "<feed><entry><id>ECLI:NL:HR:2024:100</id><title>Hoge Raad</title><summary>Civil law</summary></entry></feed>"
            return _mock_response(200, text=atom, url=url)
        return _mock_response(200, text="<html></html>", url=url)

    doc_inner = json.dumps(
        {
            "title": "BGE 149 III 12",
            "abstract": "Contract damages under OR Art. 97.",
            "text": "Erwägung 1. " + ("Swiss Federal Court reasoning. " * 250),
            "document_url": "https://entscheidsuche.ch/docs/CH_BGE/149_III_12.html",
        }
    )
    rpc_doc = {"jsonrpc": "2.0", "id": 1, "result": {"content": [{"text": doc_inner}]}}

    client = _mock_client(
        get_side_effect=fake_get,
        post_side_effect=lambda url, **_kw: _mock_response(200, json_data=rpc_doc, url=url),
    )

    with patch.object(engine, "_live_archive_search", side_effect=_empty_archive):
        us_leg = await search_legislation_for_jurisdiction("us", "42 U.S.C. § 1983", limit=2, client=client)
        assert us_leg["official_api_count"] == 2
        assert all(r["source_tier"] == SOURCE_TIER_OFFICIAL for r in us_leg["results"])

        us_case = await search_case_law_for_jurisdiction("us", "410 U.S. 113", court="scotus", client=client)
        assert us_case["count"] == 1
        assert us_case["decisions"][0]["source_tier"] == SOURCE_TIER_OFFICIAL

        eu_case = await search_case_law_for_jurisdiction("eu", "Article 6", client=client)
        assert eu_case["count"] == 1
        assert eu_case["decisions"][0]["ecli"] == "ECLI:CE:ECHR:2024:0201JUD0012345"
        assert eu_case["decisions"][0]["source_tier"] == SOURCE_TIER_OFFICIAL

        nl_case = await search_case_law_for_jurisdiction("nl", "ECLI:NL:HR:2024:100", client=client)
        assert nl_case["count"] == 1
        assert nl_case["decisions"][0]["source_tier"] == SOURCE_TIER_OFFICIAL

        ch_doc = await engine.get_legal_document_markdown_for_jurisdiction(
            "ch", "CH_BGE_149_III_12", page=1, client=client
        )
        assert ch_doc["source_tier"] == SOURCE_TIER_OFFICIAL
        assert ch_doc["total_pages"] >= 2
        assert "BGE 149 III 12" in ch_doc["markdown_content"]
        assert ch_doc["warnings"] == []


# ---------------------------------------------------------------------------
# 7. CLI Argument Parsing & Streamable HTTP Transport Tests
# ---------------------------------------------------------------------------


def test_cli_parse_args_stdio_and_streamable_http(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "JURISATLAS_COUNTRIES",
        "JURISATLAS_TRANSPORT",
        "JURISATLAS_HOST",
        "JURISATLAS_PORT",
        "JURISATLAS_HTTP_PATH",
        "HOST",
        "PORT",
    ):
        monkeypatch.delenv(var, raising=False)

    default_args = parse_args([])
    assert default_args.countries == "all"
    assert default_args.transport == "stdio"
    assert default_args.host == "127.0.0.1"
    assert default_args.port == 8000
    assert default_args.path == "/mcp"

    http_args = parse_args(
        [
            "--countries",
            "uk,ch,eu",
            "--transport",
            "streamable-http",
            "--host",
            "0.0.0.0",
            "--port",
            "9090",
            "--path",
            "/legal-mcp",
        ]
    )
    assert http_args.countries == "uk,ch,eu"
    assert http_args.transport == "streamable-http"
    assert http_args.host == "0.0.0.0"
    assert http_args.port == 9090
    assert http_args.path == "/legal-mcp"

    # Platform $PORT (Render / Fly.io / Docker) works automatically
    monkeypatch.setenv("PORT", "10000")
    port_args = parse_args(["--transport", "streamable-http"])
    assert port_args.port == 10000
    assert port_args.transport == "streamable-http"

    # Explicit JURISATLAS_* env vars take precedence over $PORT
    monkeypatch.setenv("JURISATLAS_COUNTRIES", "dach")
    monkeypatch.setenv("JURISATLAS_TRANSPORT", "streamable-http")
    monkeypatch.setenv("JURISATLAS_PORT", "8123")
    env_args = parse_args([])
    assert env_args.countries == "dach"
    assert env_args.transport == "streamable-http"
    assert env_args.port == 8123


def test_hosting_kit_and_fastmcp_cloud_entrypoint() -> None:
    """Verify FastMCP Cloud top-level `mcp` export + Dockerfile, render.yaml, fly.toml."""
    import tomllib
    import yaml
    from fastmcp import FastMCP

    assert isinstance(server_mod.mcp, FastMCP)
    assert server_mod.mcp.name == "jurisatlas-mcp"

    dockerfile = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "python:3.12-slim" in dockerfile
    assert "uv" in dockerfile
    assert "--transport streamable-http" in dockerfile
    assert "--host 0.0.0.0" in dockerfile
    assert "${PORT:-8000}" in dockerfile

    render_cfg = yaml.safe_load((REPO_ROOT / "render.yaml").read_text(encoding="utf-8"))
    assert isinstance(render_cfg, dict) and render_cfg.get("services")
    svc = render_cfg["services"][0]
    assert svc["type"] == "web"
    assert svc["runtime"] == "docker"
    assert svc["plan"] == "free"

    fly_cfg = tomllib.loads((REPO_ROOT / "fly.toml").read_text(encoding="utf-8"))
    assert fly_cfg["app"] == "jurisatlas-mcp"
    assert fly_cfg["http_service"]["internal_port"] == 8000
    assert fly_cfg["http_service"]["force_https"] is True

    # Ensure zero git-based pip URLs anywhere in package docs/configs
    forbidden_git_url = "git+" + "https://"
    for rel in ("README.md", "Dockerfile", "render.yaml", "fly.toml", "manifest.json", "pyproject.toml"):
        assert forbidden_git_url not in (REPO_ROOT / rel).read_text(encoding="utf-8")


def test_cli_main_list_and_streamable_http_dispatch(capsys: pytest.CaptureFixture[str]) -> None:
    server_mod.main(["--countries", "uk,ch,eu", "--list-jurisdictions"])
    out = capsys.readouterr().out
    assert "3 enabled jurisdiction(s)" in out
    assert "United Kingdom" in out
    assert "Switzerland" in out
    assert "European Union" in out

    fake_server = MagicMock()
    with patch.object(server_mod, "create_server", return_value=fake_server) as mock_create:
        server_mod.main(
            [
                "--countries",
                "uk,eu",
                "--transport",
                "streamable-http",
                "--host",
                "127.0.0.1",
                "--port",
                "8765",
                "--path",
                "/mcp",
            ]
        )
    mock_create.assert_called_once_with(countries="uk,eu")
    fake_server.run.assert_called_once_with(
        transport="streamable-http",
        host="127.0.0.1",
        port=8765,
        path="/mcp",
    )


# ---------------------------------------------------------------------------
# 8. Claude Desktop `.mcpb` Bundle Build & Validation Tests
# ---------------------------------------------------------------------------


def test_mcpb_build_and_zip_manifest_validation(tmp_path: pathlib.Path) -> None:
    out_bundle = tmp_path / "jurisatlas-mcp.mcpb"
    built = mcpb_builder.build_mcpb(REPO_ROOT, out_bundle)
    assert built.is_file()

    summary = mcpb_builder.validate_mcpb(built)
    assert summary["manifest_version"] == "0.4"
    assert summary["package_version"] == "2.0.1"
    assert summary["server_type"] == "uv"
    assert summary["entry_point"] == "src/jurisatlas_mcp/server.py"
    assert set(summary["tools"]) == set(TOOL_NAMES)
    assert set(summary["prompts"]) == set(PROMPT_NAMES)

    with zipfile.ZipFile(built, "r") as zf:
        members = set(zf.namelist())
        assert "manifest.json" in members
        assert "pyproject.toml" in members
        assert "LICENSE" in members
        assert "README.md" in members
        assert "SKILL.md" in members
        assert "src/jurisatlas_mcp/server.py" in members
        assert "src/jurisatlas_mcp/engine.py" in members
        assert "src/jurisatlas_mcp/jurisdictions.py" in members
        assert "src/jurisatlas_mcp/_catalog_data.py" in members
        assert all("__pycache__" not in m for m in members)
        assert all(not m.startswith("tests/") for m in members)

        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert manifest["user_config"]["countries"]["default"] == "all"
        assert manifest["license"] == "MIT"
        assert manifest["privacy_policies"]

        license_text = zf.read("LICENSE").decode("utf-8")
        assert "MIT License" in license_text
        assert "Permission is hereby granted, free of charge" in license_text
        assert "THE SOFTWARE IS PROVIDED \"AS IS\"" in license_text
