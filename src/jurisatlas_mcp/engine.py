# -*- coding: utf-8 -*-
"""
JurisAtlas Unified Multi-Jurisdiction Legal Research Engine (v2.0.1).

Refactors the live multi-API national legislation, court decision, PDF/HTML extraction,
and citation verification engine to route dynamically across all 42+ jurisdictions.

Trust & Transparency Guarantees:
1. Honest Citation Trust Semantics:
   - Every search result explicitly carries `source_tier`:
     - `"official_registry_api"`: returned directly from an official government/court API or portal.
     - `"web_search_fallback"`: returned from DDGS/Yahoo web archive search fallback.
   - `verify_citation` returns:
     - `"VERIFIED_OFFICIAL_RECORD"` ONLY when >=1 match has `source_tier == "official_registry_api"`.
     - `"UNCONFIRMED_WEB_MATCH"` when matches came ONLY from `"web_search_fallback"`, with an explicit disclaimer.
     - `"NOT_FOUND"` when no matches exist.
2. Transparent Portal Error Warnings:
   - Official portal HTTP errors (429, 403, 5xx, etc.), timeouts, connection failures, and
     parse errors are NEVER silently swallowed into `count: 0`; they are surfaced as plain-language
     strings in the structured `"warnings"` list on every tool response.
"""
from __future__ import annotations

import asyncio
import inspect
import io
import json
import logging
import os
import re
import time
import urllib.parse
import warnings as py_warnings
from typing import Any, Collection, Dict, List, Optional

import httpx
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

from .jurisdictions import (
    NATIVE_CASELAW_API_MODES,
    get_external_provider,
    resolve_jurisdiction,
)

try:
    from ddgs import DDGS
except ImportError:
    DDGS = None

try:
    import primp
except ImportError:
    primp = None

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

py_warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
logger = logging.getLogger("jurisatlas_mcp.engine")

SOURCE_TIER_OFFICIAL = "official_registry_api"
SOURCE_TIER_WEB_FALLBACK = "web_search_fallback"

STATUS_VERIFIED_OFFICIAL = "VERIFIED_OFFICIAL_RECORD"
STATUS_UNCONFIRMED_WEB = "UNCONFIRMED_WEB_MATCH"
STATUS_NOT_FOUND = "NOT_FOUND"

_http_client: Optional[httpx.AsyncClient] = None


def get_client() -> httpx.AsyncClient:
    """Return a shared async HTTP client configured for public official legal portals."""
    global _http_client
    if _http_client is None or _http_client.is_closed:
        _http_client = httpx.AsyncClient(
            headers={
                "User-Agent": "JurisAtlas-Legal-MCP/2.0 (+https://github.com/jurisatlas/jurisatlas-mcp)",
                "Accept": "application/json, application/xml, text/html, */*",
            },
            timeout=30.0,
            follow_redirects=True,
        )
    return _http_client


def set_client(client: Optional[httpx.AsyncClient]) -> None:
    """Override the shared HTTP client (primarily for dependency injection & testing)."""
    global _http_client
    _http_client = client


async def close_client() -> None:
    """Close the shared async HTTP client cleanly."""
    global _http_client
    if _http_client is not None and not _http_client.is_closed:
        await _http_client.aclose()
    _http_client = None


def _add_warning(warnings_list: List[str], message: str) -> None:
    """Append a plain-language warning without duplicates."""
    clean = message.strip()
    if clean and clean not in warnings_list:
        warnings_list.append(clean)


def _format_http_status_warning(portal_name: str, status_code: int, url: str = "") -> str:
    if status_code == 429:
        return (
            f"Official portal '{portal_name}' rate-limited the request (HTTP 429). "
            "Please wait a moment and retry."
        )
    if status_code in (401, 403):
        return (
            f"Official portal '{portal_name}' denied direct automated access (HTTP {status_code}). "
            "You may verify directly in your browser."
        )
    if status_code >= 500:
        return (
            f"Official portal '{portal_name}' returned a server error (HTTP {status_code}) "
            "and may be temporarily unavailable."
        )
    suffix = f" ({url})" if url else ""
    return f"Official portal '{portal_name}' returned HTTP {status_code}{suffix}."


async def _safe_get(
    client: httpx.AsyncClient,
    url: str,
    *,
    portal_name: str,
    warnings_list: List[str],
    params: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
    warn_on_404: bool = True,
) -> Optional[httpx.Response]:
    """Execute an HTTP GET against an official portal and record transparent warnings on failure."""
    try:
        kwargs: Dict[str, Any] = {}
        if params is not None:
            kwargs["params"] = params
        if headers is not None:
            kwargs["headers"] = headers
        resp = await client.get(url, **kwargs)
    except httpx.TimeoutException as exc:
        _add_warning(
            warnings_list,
            f"Official portal '{portal_name}' timed out while responding ({exc}). "
            "Results may be incomplete or rely on web search fallback.",
        )
        return None
    except httpx.RequestError as exc:
        _add_warning(
            warnings_list,
            f"Official portal '{portal_name}' was unreachable ({type(exc).__name__}: {exc}). "
            "Results may be incomplete or rely on web search fallback.",
        )
        return None
    except Exception as exc:
        _add_warning(
            warnings_list,
            f"Unexpected error contacting official portal '{portal_name}' ({type(exc).__name__}: {exc}).",
        )
        return None

    if resp.status_code != 200:
        if resp.status_code != 404 or warn_on_404:
            _add_warning(
                warnings_list,
                _format_http_status_warning(portal_name, resp.status_code, url),
            )
        return None
    return resp


async def _safe_post(
    client: httpx.AsyncClient,
    url: str,
    *,
    portal_name: str,
    warnings_list: List[str],
    json_body: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
) -> Optional[httpx.Response]:
    """Execute an HTTP POST against an official portal and record transparent warnings on failure."""
    try:
        kwargs: Dict[str, Any] = {}
        if json_body is not None:
            kwargs["json"] = json_body
        if headers is not None:
            kwargs["headers"] = headers
        resp = await client.post(url, **kwargs)
    except httpx.TimeoutException as exc:
        _add_warning(
            warnings_list,
            f"Official portal '{portal_name}' timed out while responding ({exc}). "
            "Results may be incomplete or rely on web search fallback.",
        )
        return None
    except httpx.RequestError as exc:
        _add_warning(
            warnings_list,
            f"Official portal '{portal_name}' was unreachable ({type(exc).__name__}: {exc}). "
            "Results may be incomplete or rely on web search fallback.",
        )
        return None
    except Exception as exc:
        _add_warning(
            warnings_list,
            f"Unexpected error contacting official portal '{portal_name}' ({type(exc).__name__}: {exc}).",
        )
        return None

    if resp.status_code != 200:
        _add_warning(
            warnings_list,
            _format_http_status_warning(portal_name, resp.status_code, url),
        )
        return None
    return resp


def _safe_json(resp: httpx.Response, portal_name: str, warnings_list: List[str]) -> Optional[Any]:
    try:
        return resp.json()
    except Exception as exc:
        _add_warning(
            warnings_list,
            f"Official portal '{portal_name}' returned malformed JSON ({type(exc).__name__}: {exc}).",
        )
        return None


def _parse_soup(markup: str) -> BeautifulSoup:
    with py_warnings.catch_warnings():
        py_warnings.simplefilter("ignore", XMLParsedAsHTMLWarning)
        return BeautifulSoup(markup, "html.parser")


def _clean_html(html: str, max_chars: int = 6000) -> str:
    soup = _parse_soup(html)
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    if "HOLC Statutory Compilations" in text:
        text = text.split("HOLC Statutory Compilations", 1)[-1].strip()
    return text[:max_chars]


def _sync_archive_search(
    query: str,
    sites: List[str],
    jurisdiction_name: str,
    extra_keywords: str = "",
    limit: int = 10,
) -> Dict[str, Any]:
    """
    Perform web search fallback via DDGS/Yahoo.

    Every result returned by this function is explicitly tagged with
    `source_tier = "web_search_fallback"`.
    """
    warnings_list: List[str] = []
    if DDGS is None:
        _add_warning(
            warnings_list,
            "Web search fallback engine (ddgs) is not installed; fallback archive search was skipped.",
        )
        return {"results": [], "warnings": warnings_list}

    results: List[Dict[str, Any]] = []
    seen_urls = set()

    clean_q = query.strip()
    first_kw = extra_keywords.split("OR")[0].strip() if extra_keywords else ""

    def _add_hits(raw_items: Any, default_source: str) -> None:
        for r in raw_items or []:
            href = r.get("href", "")
            if not href or href in seen_urls or href.startswith("https://en.wikipedia.org"):
                continue
            parsed = urllib.parse.urlparse(href)
            if (
                parsed.path.rstrip("/")
                in ("", "/en", "/bg", "/fr", "/de", "/index.faces", "/homepage.html")
                and not parsed.query
            ):
                continue
            seen_urls.add(href)
            domain = parsed.netloc
            results.append(
                {
                    "id": href,
                    "title": r.get("title", ""),
                    "url": href,
                    "snippet": r.get("body", ""),
                    "is_pdf": href.lower().split("?")[0].endswith(".pdf"),
                    "source": domain or default_source,
                    "source_tier": SOURCE_TIER_WEB_FALLBACK,
                }
            )
            if len(results) >= limit:
                break

    last_error: Optional[str] = None

    def _query_ddgs(q_str: str, max_res: int) -> List[Dict[str, Any]]:
        nonlocal last_error
        for attempt in range(3):
            try:
                items = DDGS().text(q_str, backend="yahoo", max_results=max_res)
                if items:
                    return items
                return []
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                logger.debug("DDGS yahoo attempt %d failed: %s", attempt + 1, exc)
                time.sleep(0.35)
        return []

    # Pass 1: Query official national domains directly via web index
    if sites:
        for s_dom in sites[:2]:
            if len(results) >= limit:
                break
            q_dom = f"{s_dom} {clean_q} {first_kw}".strip()
            hits = _query_ddgs(q_dom, min(limit * 2, 10))
            _add_hits(hits, s_dom)

    # Pass 2: Broad national legal search with court/statute keywords
    if len(results) < limit:
        q2 = f"{clean_q} {first_kw} {jurisdiction_name}".strip()
        _add_hits(_query_ddgs(q2, min(limit * 2, 12)), "Open Legal Archive")

    if not results and last_error:
        _add_warning(
            warnings_list,
            f"Web search fallback (DDGS/Yahoo) encountered an error ({last_error}).",
        )

    return {"results": results[:limit], "warnings": warnings_list}


async def _live_archive_search(
    query: str,
    sites: List[str],
    jurisdiction_name: str,
    extra_keywords: str = "",
    limit: int = 10,
) -> Dict[str, Any]:
    """Async wrapper returning {'results': [...], 'warnings': [...]} from web fallback."""
    return await asyncio.to_thread(
        _sync_archive_search,
        query,
        sites,
        jurisdiction_name,
        extra_keywords,
        limit,
    )


def _decode_bytes_smart(raw_bytes: bytes, content_type: str = "") -> str:
    if not raw_bytes:
        return ""
    ct_lower = content_type.lower()
    if "windows-1251" in ct_lower or "cp1251" in ct_lower:
        return raw_bytes.decode("windows-1251", errors="replace")
    if "windows-1250" in ct_lower or "iso-8859-2" in ct_lower:
        return raw_bytes.decode("windows-1250", errors="replace")
    if "iso-8859-7" in ct_lower or "windows-1253" in ct_lower:
        return raw_bytes.decode("windows-1253", errors="replace")
    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        for enc in ("windows-1251", "windows-1250", "iso-8859-2", "windows-1253", "iso-8859-1"):
            try:
                return raw_bytes.decode(enc)
            except UnicodeDecodeError:
                continue
        return raw_bytes.decode("utf-8", errors="replace")


def _sync_fetch_document(target_url: str, jurisdiction_name: str = "") -> Dict[str, Any]:
    raw_bytes = b""
    text_body = ""
    content_type = ""
    status_code = 0
    fetch_warnings: List[str] = []
    portal_host = urllib.parse.urlparse(target_url).netloc or target_url
    last_exc: Optional[str] = None

    if primp is not None:
        try:
            pclient = primp.Client(impersonate="chrome", follow_redirects=True, timeout=25)
            resp = pclient.get(target_url)
            status_code = resp.status_code
            headers = {k.lower(): v for k, v in resp.headers.items()}
            content_type = headers.get("content-type", "")
            raw_bytes = resp.content
            text_body = _decode_bytes_smart(raw_bytes, content_type)
        except Exception as exc:
            last_exc = f"{type(exc).__name__}: {exc}"
            logger.debug("primp fetch fallback: %s", exc)

    if not raw_bytes or status_code >= 400:
        try:
            with httpx.Client(
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                    ),
                },
                follow_redirects=True,
                timeout=20.0,
            ) as hclient:
                resp = hclient.get(target_url)
                status_code = resp.status_code
                content_type = resp.headers.get("content-type", "")
                raw_bytes = resp.content
                text_body = _decode_bytes_smart(raw_bytes, content_type)
                last_exc = None
        except httpx.TimeoutException as exc:
            last_exc = f"TimeoutException: {exc}"
        except Exception as exc:
            last_exc = f"{type(exc).__name__}: {exc}"
            logger.debug("httpx fetch fallback: %s", exc)

    if status_code >= 400:
        _add_warning(fetch_warnings, _format_http_status_warning(portal_host, status_code, target_url))
    elif status_code == 0 and last_exc:
        _add_warning(
            fetch_warnings,
            f"Official portal '{portal_host}' was unreachable while fetching document ({last_exc}).",
        )

    is_pdf = (
        target_url.lower().split("?")[0].endswith(".pdf")
        or "application/pdf" in content_type.lower()
        or raw_bytes[:4] == b"%PDF"
    )

    if is_pdf and PdfReader is not None and raw_bytes and status_code in (0, 200):
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            pages_text = []
            for idx, p in enumerate(reader.pages):
                extracted = p.extract_text() or ""
                if extracted.strip():
                    pages_text.append(
                        f"--- [PDF Page {idx + 1}/{len(reader.pages)}] ---\n{extracted.strip()}"
                    )
            full_text = "\n\n".join(pages_text)
            return {
                "format": "PDF",
                "pdf_pages": len(reader.pages),
                "status_code": status_code,
                "source_tier": SOURCE_TIER_OFFICIAL,
                "warnings": fetch_warnings,
                "text": full_text[:100000],
            }
        except Exception as exc:
            _add_warning(fetch_warnings, f"Failed to parse PDF document from '{portal_host}' ({exc}).")

    cleaned = _clean_html(text_body, max_chars=80000) if text_body else ""
    source_tier = SOURCE_TIER_OFFICIAL

    if "judiciary.uk/judgments/" in target_url and PdfReader is not None and text_body:
        pdf_links = re.findall(
            r"https://www\.judiciary\.uk/wp-content/uploads/[A-Za-z0-9_./\-]+\.pdf",
            text_body,
            re.I,
        )
        if pdf_links:
            try:
                p_doc = _sync_fetch_document(pdf_links[0], jurisdiction_name)
                if p_doc.get("text"):
                    cleaned = (
                        f"{cleaned}\n\n=== [Attached Official Judgment PDF: {pdf_links[0]}] ===\n"
                        f"{p_doc['text']}"
                    )
            except Exception as exc:
                _add_warning(
                    fetch_warnings,
                    f"Could not extract attached judgment PDF ({pdf_links[0]}): {exc}",
                )

    blocked_or_empty = status_code >= 400 or len(cleaned) < 150 or "Just a moment..." in cleaned
    if blocked_or_empty:
        fallback_out = _sync_archive_search(target_url, [], jurisdiction_name, "", limit=5)
        for w in fallback_out.get("warnings", []):
            _add_warning(fetch_warnings, w)
        fallback_hits = fallback_out.get("results", [])
        if fallback_hits:
            source_tier = SOURCE_TIER_WEB_FALLBACK
            _add_warning(
                fetch_warnings,
                f"Direct full-text retrieval from '{portal_host}' was limited or blocked; "
                "indexed web search excerpts were appended as fallback.",
            )
            excerpts = "\n\n".join(
                f"### {h.get('title', '')}\n- URL: {h.get('url', '')}\n- Excerpt: {h.get('snippet', '')}"
                for h in fallback_hits
            )
            cleaned = f"{cleaned}\n\n--- [Indexed Legal Archive Mirror / Excerpts] ---\n{excerpts}".strip()

    return {
        "format": "HTML/XML",
        "status_code": status_code,
        "source_tier": source_tier,
        "warnings": fetch_warnings,
        "text": cleaned,
    }


async def _invoke_external_provider(
    provider: Any, method_name: str, **kwargs: Any
) -> Optional[Dict[str, Any]]:
    """Invoke a method on an external jurisdiction provider (object or dict)."""
    handler = None
    if isinstance(provider, dict):
        handler = provider.get(method_name)
    else:
        handler = getattr(provider, method_name, None)
    if handler is None:
        return None
    res = handler(**kwargs)
    if inspect.isawaitable(res):
        res = await res
    return res


def _ensure_source_tier(items: List[Dict[str, Any]], default_tier: str) -> List[Dict[str, Any]]:
    for item in items:
        if item.get("source_tier") not in (SOURCE_TIER_OFFICIAL, SOURCE_TIER_WEB_FALLBACK):
            item["source_tier"] = default_tier
    return items


def _dedupe_items(items: List[Dict[str, Any]], limit: int) -> List[Dict[str, Any]]:
    """Deduplicate items by url/id while prioritizing official_registry_api results first."""
    ordered = sorted(
        items,
        key=lambda x: 0 if x.get("source_tier") == SOURCE_TIER_OFFICIAL else 1,
    )
    out: List[Dict[str, Any]] = []
    seen = set()
    for item in ordered:
        key = item.get("url") or item.get("id") or json.dumps(item, sort_keys=True, default=str)
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
        if len(out) >= limit:
            break
    return out


async def search_legislation_for_jurisdiction(
    jurisdiction: str,
    query: str,
    year: Optional[int] = None,
    limit: int = 10,
    *,
    enabled_codes: Optional[Collection[str]] = None,
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """Search official national legislation for any enabled jurisdiction."""
    spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
    code = spec["code"]
    code_upper = spec["code_upper"]
    name = spec["name"]
    api_mode = spec["api_mode"]
    archive_profile = spec["archive_profile"]

    year = year if isinstance(year, int) else None
    limit = limit if isinstance(limit, int) else 10
    warnings_list: List[str] = []

    # Check extensible EXTERNAL_PROVIDERS hook (e.g. Türkiye `tr` / `hukuk-mcp`)
    ext_provider = get_external_provider(code)
    if ext_provider is not None:
        try:
            ext_res = await _invoke_external_provider(
                ext_provider, "search_legislation", query=query, year=year, limit=limit
            )
            if ext_res is not None:
                ext_items = _ensure_source_tier(
                    list(ext_res.get("results", [])), SOURCE_TIER_OFFICIAL
                )
                ext_warnings = list(ext_res.get("warnings", []))
                return {
                    "jurisdiction": name,
                    "code": code_upper,
                    "official_portal": spec["leg_url"],
                    "indexed_domains": archive_profile.get("leg_sites", []),
                    "query": query,
                    "count": len(ext_items),
                    "official_api_count": sum(
                        1 for r in ext_items if r.get("source_tier") == SOURCE_TIER_OFFICIAL
                    ),
                    "web_fallback_count": sum(
                        1 for r in ext_items if r.get("source_tier") == SOURCE_TIER_WEB_FALLBACK
                    ),
                    "warnings": ext_warnings,
                    "results": ext_items[:limit],
                }
        except Exception as exc:
            _add_warning(
                warnings_list,
                f"External provider for {name} ({code_upper}) raised an error during legislation search ({type(exc).__name__}: {exc}).",
            )

    http = client or get_client()
    results: List[Dict[str, Any]] = []

    if api_mode == "uk_native":
        url = f"https://www.legislation.gov.uk/all/data.feed?title={urllib.parse.quote(query)}"
        if year:
            url = f"https://www.legislation.gov.uk/all/{year}/data.feed?title={urllib.parse.quote(query)}"
        resp = await _safe_get(
            http, url, portal_name="legislation.gov.uk", warnings_list=warnings_list
        )
        if resp is not None:
            soup = _parse_soup(resp.text)
            for entry in soup.find_all("entry")[:limit]:
                title_el = entry.find("title")
                id_el = entry.find("id")
                sum_el = entry.find("summary")
                results.append(
                    {
                        "id": id_el.get_text(strip=True) if id_el else "",
                        "title": title_el.get_text(strip=True) if title_el else "",
                        "summary": sum_el.get_text(strip=True) if sum_el else "",
                        "url": id_el.get_text(strip=True) if id_el else "",
                        "source": "legislation.gov.uk",
                        "source_tier": SOURCE_TIER_OFFICIAL,
                    }
                )

    elif api_mode == "us_native":
        seen_usc = set()
        usc_target = max(1, (limit + 1) // 2)
        # 1. Direct U.S.C. citation lookup on https://uscode.house.gov
        cit_m = re.search(
            r"\b(\d{1,2})\s*(?:U\.?S\.?C\.?|United States Code|Title)\s*(?:§+|sec(?:tion|\.)?)?\s*([0-9A-Za-z\-]+)",
            query,
            re.I,
        )
        if cit_m:
            t_num, s_num = cit_m.group(1), cit_m.group(2)
            direct_usc_url = f"https://uscode.house.gov/us/usc/t{t_num}/s{s_num}/"
            usc_resp = await _safe_get(
                http,
                direct_usc_url,
                portal_name="uscode.house.gov",
                warnings_list=warnings_list,
                warn_on_404=False,
            )
            if usc_resp is not None:
                soup_u = BeautifulSoup(usc_resp.text, "html.parser")
                t_el = soup_u.find("title")
                results.append(
                    {
                        "id": f"{t_num} U.S.C. § {s_num}",
                        "title": t_el.get_text(strip=True) if t_el else f"{t_num} U.S.C. § {s_num}",
                        "url": direct_usc_url,
                        "snippet": _clean_html(usc_resp.text, 500),
                        "source": "uscode.house.gov",
                        "source_tier": SOURCE_TIER_OFFICIAL,
                    }
                )
                seen_usc.add(direct_usc_url)

        # 2. Live scan of https://uscode.house.gov/browse.html & browse-tree HTML
        if len(results) < usc_target:
            b_resp = await _safe_get(
                http,
                "https://uscode.house.gov/browse.html",
                portal_name="uscode.house.gov",
                warnings_list=warnings_list,
            )
            if b_resp is not None:
                soup_b = BeautifulSoup(b_resp.text, "html.parser")
                q_words = [w.lower() for w in re.findall(r"\w+", query) if len(w) >= 3]
                for det in soup_b.find_all("details", class_="tree-title"):
                    t_num = det.get("data-lazy-title", "")
                    sum_el = det.find("summary")
                    sum_txt = sum_el.get_text(" ", strip=True) if sum_el else ""
                    if t_num and any(w[:5] in sum_txt.lower() for w in q_words):
                        t_resp = await _safe_get(
                            http,
                            f"https://uscode.house.gov/browse-tree/t{t_num}.html",
                            portal_name="uscode.house.gov",
                            warnings_list=warnings_list,
                        )
                        if t_resp is not None:
                            soup_t = BeautifulSoup(t_resp.text, "html.parser")
                            scored_secs = []
                            for a_el in soup_t.find_all("a", class_="section-link", href=True):
                                sec_txt = a_el.get_text(" ", strip=True)
                                sc = sum(1 for w in q_words if w in sec_txt.lower())
                                if sc > 0:
                                    scored_secs.append((sc, sec_txt, a_el["href"]))
                            scored_secs.sort(key=lambda x: x[0], reverse=True)
                            for _sc, sec_txt, href in scored_secs[:usc_target]:
                                h_url = "https://uscode.house.gov/" + href.lstrip("/")
                                if h_url not in seen_usc:
                                    seen_usc.add(h_url)
                                    results.append(
                                        {
                                            "id": f"Title {t_num} {sec_txt.split('—')[0].strip()}",
                                            "title": f"Title {t_num} {sec_txt}",
                                            "url": h_url,
                                            "snippet": f"{sum_txt} -> {sec_txt}",
                                            "source": "uscode.house.gov/browse.html",
                                            "source_tier": SOURCE_TIER_OFFICIAL,
                                        }
                                    )
                                    if len(results) >= usc_target:
                                        break
                    if len(results) >= usc_target:
                        break

        # 3. Electronic Code of Federal Regulations (eCFR REST API)
        params = {"query": query, "per_page": max(2, limit - len(results)), "page": 1}
        resp = await _safe_get(
            http,
            "https://www.ecfr.gov/api/search/v1/results",
            portal_name="ecfr.gov",
            warnings_list=warnings_list,
            params=params,
        )
        if resp is not None:
            data = _safe_json(resp, "ecfr.gov", warnings_list)
            if isinstance(data, dict):
                for item in data.get("results", [])[: max(2, limit - len(results))]:
                    t_cfr = str(item.get("hierarchy", {}).get("title", ""))
                    s_cfr = str(item.get("hierarchy", {}).get("section", ""))
                    raw_sec_title = item.get("headings", {}).get("section", "") or item.get(
                        "headings", {}
                    ).get("part", "")
                    results.append(
                        {
                            "id": f"{t_cfr} C.F.R. § {s_cfr}",
                            "title": _clean_html(raw_sec_title, 300),
                            "url": (
                                f"https://www.ecfr.gov/current/title-{t_cfr}/section-{s_cfr}"
                                if t_cfr and s_cfr
                                else "https://www.ecfr.gov"
                            ),
                            "snippet": _clean_html(item.get("full_text_excerpt", ""), 500),
                            "date": item.get("starts_on"),
                            "source": "ecfr.gov",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "at_ris_native":
        params = {"Suchworte": query, "DokumenteProSeite": "Ten"}
        resp = await _safe_get(
            http,
            "https://data.bka.gv.at/ris/api/v2.6/Bundesrecht",
            portal_name="data.bka.gv.at (RIS Bundesrecht)",
            warnings_list=warnings_list,
            params=params,
        )
        if resp is not None:
            data = _safe_json(resp, "data.bka.gv.at (RIS Bundesrecht)", warnings_list)
            if isinstance(data, dict):
                refs = (
                    data.get("OgdSearchResult", {})
                    .get("OgdDocumentResults", {})
                    .get("OgdDocumentReference", [])
                )
                if isinstance(refs, dict):
                    refs = [refs]
                for ref in refs[:limit]:
                    meta = ref.get("Data", {}).get("Metadaten", {})
                    bund = meta.get("Bundesrecht", {})
                    results.append(
                        {
                            "id": meta.get("Technisch", {}).get("ID", ""),
                            "title": bund.get("Kurztitel", "") or bund.get("Titel", ""),
                            "citation": bund.get("Kundmachungsorgan", ""),
                            "url": bund.get("GesamteRechtsvorschriftUrl", ""),
                            "source": "data.bka.gv.at (RIS)",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "pl_native":
        params: Dict[str, Any] = {"title": query, "limit": limit}
        if year:
            params["year"] = year
        resp = await _safe_get(
            http,
            "https://api.sejm.gov.pl/eli/acts/search",
            portal_name="api.sejm.gov.pl",
            warnings_list=warnings_list,
            params=params,
        )
        if resp is not None:
            data = _safe_json(resp, "api.sejm.gov.pl", warnings_list)
            if isinstance(data, dict):
                for item in data.get("items", [])[:limit]:
                    results.append(
                        {
                            "id": item.get("ELI", ""),
                            "title": item.get("title", ""),
                            "status": item.get("status", ""),
                            "promulgation": item.get("promulgation", ""),
                            "url": f"https://api.sejm.gov.pl/eli/acts/{item.get('ELI', '')}",
                            "source": "api.sejm.gov.pl",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "se_native":
        params = {"sok": query, "doktyp": "sfs", "utformat": "json"}
        resp = await _safe_get(
            http,
            "https://data.riksdagen.se/dokumentlista/",
            portal_name="data.riksdagen.se",
            warnings_list=warnings_list,
            params=params,
        )
        if resp is not None:
            data = _safe_json(resp, "data.riksdagen.se", warnings_list)
            if isinstance(data, dict):
                docs = data.get("dokumentlista", {}).get("dokument", [])
                for d in docs[:limit]:
                    raw_url = str(d.get("dokument_url_html", ""))
                    results.append(
                        {
                            "id": d.get("dok_id", ""),
                            "citation": d.get("beteckning", ""),
                            "title": d.get("titel", ""),
                            "date": d.get("datum", ""),
                            "url": ("https:" + raw_url) if raw_url.startswith("//") else raw_url,
                            "source": "data.riksdagen.se",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "ie_native":
        resp = await _safe_get(
            http,
            "https://api.oireachtas.ie/v1/legislation",
            portal_name="api.oireachtas.ie",
            warnings_list=warnings_list,
            params={"limit": 50},
        )
        if resp is not None:
            data = _safe_json(resp, "api.oireachtas.ie", warnings_list)
            if isinstance(data, dict):
                for item in data.get("results", []):
                    bill = item.get("bill", {})
                    short_title = bill.get("shortTitleEn", "")
                    if query.lower() in short_title.lower():
                        results.append(
                            {
                                "id": f"{bill.get('billNo', '')}/{bill.get('billYear', '')}",
                                "title": short_title,
                                "status": bill.get("status", ""),
                                "url": bill.get("uri", "https://www.irishstatutebook.ie"),
                                "source": "api.oireachtas.ie",
                                "source_tier": SOURCE_TIER_OFFICIAL,
                            }
                        )
                        if len(results) >= limit:
                            break

    elif api_mode == "no_native":
        lovdata_key = os.environ.get("LOVDATA_API_KEY", "").strip()
        if lovdata_key:
            ld_resp = await _safe_get(
                http,
                "https://api.lovdata.no/v1/search",
                portal_name="api.lovdata.no",
                warnings_list=warnings_list,
                params={"q": query},
                headers={"X-API-Key": lovdata_key},
            )
            if ld_resp is not None:
                ld_data = _safe_json(ld_resp, "api.lovdata.no", warnings_list)
                hits = (
                    ld_data
                    if isinstance(ld_data, list)
                    else (ld_data.get("hits", ld_data.get("results", [])) if isinstance(ld_data, dict) else [])
                )
                for hit in hits[:limit]:
                    ref_id = hit.get("refID") or hit.get("id", "")
                    results.append(
                        {
                            "id": ref_id,
                            "title": hit.get("title", ""),
                            "url": hit.get("url") or f"https://lovdata.no/dokument/{ref_id}",
                            "snippet": hit.get("summary") or hit.get("snippet", ""),
                            "source": "api.lovdata.no (/v1/search)",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

        lov_m = re.search(r"(?:LOV[-/])?(\d{4}-\d{2}-\d{2}-\d+)", query, re.I)
        if lov_m and len(results) < limit:
            lov_id = lov_m.group(1)
            lov_url = f"https://lovdata.no/dokument/NL/lov/{lov_id}"
            fetched_lov = await asyncio.to_thread(_sync_fetch_document, lov_url, name)
            for w in fetched_lov.get("warnings", []):
                _add_warning(warnings_list, w)
            if fetched_lov.get("status_code") == 200 and fetched_lov.get("text"):
                lines = fetched_lov["text"].splitlines()
                first_line = lines[0] if lines else f"LOV-{lov_id}"
                results.append(
                    {
                        "id": f"LOV-{lov_id}",
                        "title": first_line[:200],
                        "url": lov_url,
                        "snippet": fetched_lov["text"][:500],
                        "source": "lovdata.no",
                        "source_tier": SOURCE_TIER_OFFICIAL,
                    }
                )

        if len(results) < limit:
            pub_resp = await _safe_get(
                http,
                "https://api.lovdata.no/v1/publicData/list",
                portal_name="api.lovdata.no",
                warnings_list=warnings_list,
            )
            if pub_resp is not None:
                pub_list = _safe_json(pub_resp, "api.lovdata.no", warnings_list)
                q_low = query.lower()
                if isinstance(pub_list, list) and any(
                    k in q_low
                    for k in ("dataset", "publicdata", "lovtidend", "forskrift", "gjeldende", "api")
                ):
                    for pkg in pub_list[:2]:
                        fn = pkg.get("filename", "")
                        results.append(
                            {
                                "id": fn,
                                "title": f"Lovdata NLOD 2.0 Open Dataset: {pkg.get('description', fn)}",
                                "url": f"https://api.lovdata.no/v1/publicData/get/{fn}",
                                "lastModified": pkg.get("lastModified", ""),
                                "source": "api.lovdata.no (/v1/publicData/list)",
                                "source_tier": SOURCE_TIER_OFFICIAL,
                            }
                        )

    elif api_mode == "de_native":
        resp = await _safe_get(
            http,
            "https://testphase.rechtsinformationen.bund.de/v1/document",
            portal_name="rechtsinformationen.bund.de",
            warnings_list=warnings_list,
            params={"searchTerm": query, "size": limit},
        )
        if resp is not None:
            data = _safe_json(resp, "rechtsinformationen.bund.de", warnings_list)
            if isinstance(data, dict):
                for m in data.get("member", [])[:limit]:
                    item = m.get("item", {})
                    doc_id = item.get("@id", "")
                    results.append(
                        {
                            "id": item.get("legislationIdentifier") or doc_id,
                            "title": item.get("name") or item.get("headline", ""),
                            "abbreviation": item.get("abbreviation", ""),
                            "date": item.get("legislationDate") or item.get("decisionDate", ""),
                            "url": (
                                "https://testphase.rechtsinformationen.bund.de" + doc_id
                                if doc_id.startswith("/")
                                else doc_id
                            ),
                            "source": "rechtsinformationen.bund.de",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "ee_native":
        resp = await _safe_get(
            http,
            "https://www.riigiteataja.ee/api/oigusakt_otsing/1/otsi",
            portal_name="riigiteataja.ee",
            warnings_list=warnings_list,
            params={"lehekylg": 1, "limiit": limit, "pealkiri": query},
        )
        if resp is not None:
            data = _safe_json(resp, "riigiteataja.ee", warnings_list)
            if isinstance(data, dict):
                for akt in data.get("aktid", [])[:limit]:
                    gid = akt.get("globaalID", "")
                    results.append(
                        {
                            "id": str(gid),
                            "title": akt.get("pealkiri", ""),
                            "abbreviation": akt.get("lyhend", ""),
                            "url": (
                                f"https://www.riigiteataja.ee/akt/{gid}"
                                if gid
                                else "https://www.riigiteataja.ee"
                            ),
                            "source": "riigiteataja.ee",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    # Live National Legal Archive Web Search Fallback (supplementary or primary for non-REST countries)
    if len(results) < limit:
        leg_sites = archive_profile.get("leg_sites", [])
        leg_kw = archive_profile.get("leg_keywords", "")
        if year:
            leg_kw = f"{leg_kw} {year}".strip()
        archive_out = await _live_archive_search(
            query=query,
            sites=leg_sites,
            jurisdiction_name=name,
            extra_keywords=leg_kw,
            limit=limit - len(results),
        )
        for w in archive_out.get("warnings", []):
            _add_warning(warnings_list, w)
        results.extend(archive_out.get("results", []))

    final_results = _dedupe_items(results, limit)
    return {
        "jurisdiction": name,
        "code": code_upper,
        "official_portal": spec["leg_url"],
        "indexed_domains": archive_profile.get("leg_sites", []),
        "query": query,
        "count": len(final_results),
        "official_api_count": sum(
            1 for r in final_results if r.get("source_tier") == SOURCE_TIER_OFFICIAL
        ),
        "web_fallback_count": sum(
            1 for r in final_results if r.get("source_tier") == SOURCE_TIER_WEB_FALLBACK
        ),
        "warnings": warnings_list,
        "results": final_results,
    }


async def search_case_law_for_jurisdiction(
    jurisdiction: str,
    query: str,
    court: str = "",
    limit: int = 10,
    *,
    enabled_codes: Optional[Collection[str]] = None,
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """Search official court decisions and case law for any enabled jurisdiction."""
    spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
    code = spec["code"]
    code_upper = spec["code_upper"]
    name = spec["name"]
    api_mode = spec["api_mode"]
    archive_profile = spec["archive_profile"]

    court = court if isinstance(court, str) else ""
    limit = limit if isinstance(limit, int) else 10
    warnings_list: List[str] = []

    # Check extensible EXTERNAL_PROVIDERS hook (e.g. Türkiye `tr` / `hukuk-mcp`)
    ext_provider = get_external_provider(code)
    if ext_provider is not None:
        try:
            ext_res = await _invoke_external_provider(
                ext_provider, "search_case_law", query=query, court=court, limit=limit
            )
            if ext_res is not None:
                ext_decisions = _ensure_source_tier(
                    list(ext_res.get("decisions", [])), SOURCE_TIER_OFFICIAL
                )
                ext_warnings = list(ext_res.get("warnings", []))
                return {
                    "jurisdiction": name,
                    "code": code_upper,
                    "official_caselaw_portal": spec["case_url"],
                    "indexed_domains": archive_profile.get("case_sites", []),
                    "query": query,
                    "count": len(ext_decisions),
                    "official_api_count": sum(
                        1 for d in ext_decisions if d.get("source_tier") == SOURCE_TIER_OFFICIAL
                    ),
                    "web_fallback_count": sum(
                        1 for d in ext_decisions if d.get("source_tier") == SOURCE_TIER_WEB_FALLBACK
                    ),
                    "warnings": ext_warnings,
                    "decisions": ext_decisions[:limit],
                }
        except Exception as exc:
            _add_warning(
                warnings_list,
                f"External provider for {name} ({code_upper}) raised an error during case law search ({type(exc).__name__}: {exc}).",
            )

    http = client or get_client()
    decisions: List[Dict[str, Any]] = []

    if api_mode == "uk_native":
        tna_target = max(1, (limit + 1) // 2)
        q_combined = f"{query} {court}".strip()
        # 1. The National Archives Find Case Law Atom API
        url = f"https://caselaw.nationalarchives.gov.uk/atom.xml?query={urllib.parse.quote(q_combined)}"
        resp = await _safe_get(
            http,
            url,
            portal_name="caselaw.nationalarchives.gov.uk",
            warnings_list=warnings_list,
        )
        if resp is not None:
            soup = _parse_soup(resp.text)
            for entry in soup.find_all("entry")[:tna_target]:
                title_el = entry.find("title")
                id_el = entry.find("id")
                upd_el = entry.find("updated")
                decisions.append(
                    {
                        "id": id_el.get_text(strip=True) if id_el else "",
                        "title": title_el.get_text(strip=True) if title_el else "",
                        "url": id_el.get_text(strip=True) if id_el else "",
                        "date": upd_el.get_text(strip=True) if upd_el else "",
                        "source": "caselaw.nationalarchives.gov.uk",
                        "source_tier": SOURCE_TIER_OFFICIAL,
                    }
                )

        # 2. Courts and Tribunals Judiciary REST JSON API
        jud_limit = max(2, limit - len(decisions))
        jud_resp = await _safe_get(
            http,
            "https://www.judiciary.uk/wp-json/wp/v2/judgment",
            portal_name="judiciary.uk",
            warnings_list=warnings_list,
            params={"search": q_combined, "per_page": jud_limit},
        )
        jud_items: List[Dict[str, Any]] = []
        if jud_resp is not None:
            parsed_jud = _safe_json(jud_resp, "judiciary.uk", warnings_list)
            if isinstance(parsed_jud, list):
                jud_items = parsed_jud
        if not jud_items and len(q_combined.split()) > 2:
            short_q = " ".join(q_combined.split()[:2])
            jud_resp2 = await _safe_get(
                http,
                "https://www.judiciary.uk/wp-json/wp/v2/judgment",
                portal_name="judiciary.uk",
                warnings_list=warnings_list,
                params={"search": short_q, "per_page": jud_limit},
            )
            if jud_resp2 is not None:
                parsed_jud2 = _safe_json(jud_resp2, "judiciary.uk", warnings_list)
                if isinstance(parsed_jud2, list):
                    jud_items = parsed_jud2

        for j_item in jud_items[:jud_limit]:
            rendered_html = j_item.get("content", {}).get("rendered", "")
            pdf_m = re.search(
                r"(https://www\.judiciary\.uk/wp-content/uploads/[A-Za-z0-9_./\-]+\.pdf)",
                rendered_html,
                re.I,
            )
            pdf_url = pdf_m.group(1) if pdf_m else ""
            decisions.append(
                {
                    "id": str(j_item.get("id", "")),
                    "title": _clean_html(j_item.get("title", {}).get("rendered", ""), 300),
                    "url": j_item.get("link", ""),
                    "pdf_url": pdf_url,
                    "date": j_item.get("date", ""),
                    "snippet": _clean_html(rendered_html, 500),
                    "source": "judiciary.uk (Courts and Tribunals Judiciary)",
                    "source_tier": SOURCE_TIER_OFFICIAL,
                }
            )

    elif api_mode == "us_native":
        params: Dict[str, Any] = {"q": query, "type": "o"}
        if court:
            params["court"] = court
        resp = await _safe_get(
            http,
            "https://www.courtlistener.com/api/rest/v4/search/",
            portal_name="courtlistener.com",
            warnings_list=warnings_list,
            params=params,
        )
        if resp is not None:
            data = _safe_json(resp, "courtlistener.com", warnings_list)
            if isinstance(data, dict):
                for item in data.get("results", [])[:limit]:
                    decisions.append(
                        {
                            "id": str(item.get("cluster_id") or item.get("id", "")),
                            "caseName": item.get("caseName", ""),
                            "title": item.get("caseName", ""),
                            "court": item.get("court", ""),
                            "dateFiled": item.get("dateFiled", ""),
                            "citation": item.get("citation", []),
                            "url": "https://www.courtlistener.com"
                            + str(item.get("absolute_url", "")),
                            "snippet": _clean_html(item.get("snippet", ""), 400),
                            "source": "courtlistener.com",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "at_ris_native":
        params = {"Applikation": "Justiz", "Suchworte": query, "DokumenteProSeite": "Ten"}
        resp = await _safe_get(
            http,
            "https://data.bka.gv.at/ris/api/v2.6/Judikatur",
            portal_name="data.bka.gv.at (RIS Justiz)",
            warnings_list=warnings_list,
            params=params,
        )
        if resp is not None:
            data = _safe_json(resp, "data.bka.gv.at (RIS Justiz)", warnings_list)
            if isinstance(data, dict):
                refs = (
                    data.get("OgdSearchResult", {})
                    .get("OgdDocumentResults", {})
                    .get("OgdDocumentReference", [])
                )
                if isinstance(refs, dict):
                    refs = [refs]
                for ref in refs[:limit]:
                    meta = ref.get("Data", {}).get("Metadaten", {})
                    jud = meta.get("Judikatur", {})
                    justiz = jud.get("Justiz", {})
                    decisions.append(
                        {
                            "id": meta.get("Technisch", {}).get("ID", ""),
                            "court": justiz.get("Gericht", "OGH / Justiz"),
                            "caseNumber": str(jud.get("Geschaeftszahl", "")),
                            "date": jud.get("Entscheidungsdatum", ""),
                            "ecli": jud.get("EuropeanCaseLawIdentifier", ""),
                            "url": jud.get("DokumentUrl", ""),
                            "source": "data.bka.gv.at (RIS Justiz)",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "nl_native":
        params = {"zoekterm": query, "max": limit, "return": "DOC"}
        resp = await _safe_get(
            http,
            "https://data.rechtspraak.nl/uitspraken/zoeken",
            portal_name="data.rechtspraak.nl",
            warnings_list=warnings_list,
            params=params,
        )
        if resp is not None:
            soup = _parse_soup(resp.text)
            for entry in soup.find_all("entry")[:limit]:
                id_el = entry.find("id")
                title_el = entry.find("title")
                sum_el = entry.find("summary")
                ecli_val = id_el.get_text(strip=True) if id_el else ""
                decisions.append(
                    {
                        "id": ecli_val,
                        "ecli": ecli_val,
                        "title": title_el.get_text(strip=True) if title_el else "",
                        "summary": sum_el.get_text(strip=True) if sum_el else "",
                        "url": f"https://uitspraken.rechtspraak.nl/details?id={ecli_val}",
                        "source": "data.rechtspraak.nl",
                        "source_tier": SOURCE_TIER_OFFICIAL,
                    }
                )

    elif api_mode == "pl_native":
        params = {"all": query, "pageSize": limit}
        resp = await _safe_get(
            http,
            "https://saos.org.pl/api/search/judgments",
            portal_name="saos.org.pl",
            warnings_list=warnings_list,
            params=params,
        )
        if resp is not None:
            data = _safe_json(resp, "saos.org.pl", warnings_list)
            if isinstance(data, dict):
                for item in data.get("items", [])[:limit]:
                    cases = [c.get("caseNumber", "") for c in item.get("courtCases", [])]
                    decisions.append(
                        {
                            "id": str(item.get("id", "")),
                            "caseNumbers": cases,
                            "judgmentDate": item.get("judgmentDate", ""),
                            "courtType": item.get("courtType", ""),
                            "url": f"https://www.saos.org.pl/judgments/{item.get('id', '')}",
                            "snippet": _clean_html(item.get("textContent", ""), 400),
                            "source": "saos.org.pl",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "ch_native":
        canton_map = {
            "zurich": "ZH",
            "zürich": "ZH",
            "zh": "ZH",
            "bern": "BE",
            "be": "BE",
            "geneva": "GE",
            "genf": "GE",
            "geneve": "GE",
            "ge": "GE",
            "vaud": "VD",
            "waadt": "VD",
            "vd": "VD",
            "basel_stadt": "BS",
            "basel-stadt": "BS",
            "bs": "BS",
            "basel_land": "BL",
            "basel-land": "BL",
            "bl": "BL",
            "ticino": "TI",
            "tessin": "TI",
            "ti": "TI",
            "st_gallen": "SG",
            "sg": "SG",
            "aargau": "AG",
            "ag": "AG",
            "luzern": "LU",
            "lu": "LU",
            "zug": "ZG",
            "zg": "ZG",
            "bundesgericht": "CH_BGer",
            "bger": "CH_BGer",
            "bge": "CH_BGE",
            "bvger": "CH_BVGer",
            "bstger": "CH_BStGer",
        }
        args_payload: Dict[str, Any] = {"query": query, "size": limit}
        if court:
            c_low = court.lower()
            for k_canton, h_code in canton_map.items():
                if k_canton in c_low:
                    args_payload["hierarchy"] = [h_code]
                    break
        rpc_resp = await _safe_post(
            http,
            "https://mcp.entscheidsuche.ch/mcp",
            portal_name="mcp.entscheidsuche.ch",
            warnings_list=warnings_list,
            headers={"Accept": "application/json, text/event-stream"},
            json_body={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "search", "arguments": args_payload},
            },
        )
        if rpc_resp is not None:
            rpc_data = _safe_json(rpc_resp, "mcp.entscheidsuche.ch", warnings_list)
            if isinstance(rpc_data, dict):
                content_list = rpc_data.get("result", {}).get("content", [])
                if content_list and content_list[0].get("text"):
                    try:
                        parsed = json.loads(content_list[0]["text"])
                        for h in parsed.get("hits", [])[:limit]:
                            decisions.append(
                                {
                                    "id": h.get("id", ""),
                                    "title": h.get("title", ""),
                                    "court": h.get("court", ""),
                                    "canton": h.get("canton", ""),
                                    "date": h.get("decision_date", ""),
                                    "abstract": _clean_html(h.get("abstract") or "", 300),
                                    "snippet": _clean_html(h.get("text") or "", 400),
                                    "url": h.get("document_url")
                                    or h.get("original_url")
                                    or "https://entscheidsuche.ch",
                                    "is_pdf": bool(h.get("is_pdf")),
                                    "source": "mcp.entscheidsuche.ch",
                                    "source_tier": SOURCE_TIER_OFFICIAL,
                                }
                            )
                    except json.JSONDecodeError as exc:
                        _add_warning(
                            warnings_list,
                            f"Official portal 'mcp.entscheidsuche.ch' returned invalid inner JSON ({exc}).",
                        )

    elif api_mode == "de_native":
        resp = await _safe_get(
            http,
            "https://testphase.rechtsinformationen.bund.de/v1/rechtsprechung",
            portal_name="rechtsinformationen.bund.de",
            warnings_list=warnings_list,
            params={"searchTerm": f"{query} {court}".strip(), "size": limit},
        )
        if resp is not None:
            data = _safe_json(resp, "rechtsinformationen.bund.de", warnings_list)
            if isinstance(data, dict):
                for m in data.get("member", [])[:limit]:
                    item = m.get("item", {})
                    doc_id = item.get("@id", "")
                    decisions.append(
                        {
                            "id": item.get("documentNumber") or doc_id,
                            "ecli": item.get("ecli", ""),
                            "title": item.get("headline") or item.get("titleLine", ""),
                            "court": item.get("courtName", ""),
                            "fileNumbers": item.get("fileNumbers", []),
                            "date": item.get("decisionDate", ""),
                            "url": (
                                "https://testphase.rechtsinformationen.bund.de" + doc_id
                                if doc_id.startswith("/")
                                else doc_id
                            ),
                            "source": "rechtsinformationen.bund.de",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    elif api_mode == "eu_native":
        hudoc_q = f"contentsitename:ECHR AND {query}"
        resp = await _safe_get(
            http,
            "https://hudoc.echr.coe.int/app/query/results",
            portal_name="hudoc.echr.coe.int",
            warnings_list=warnings_list,
            params={
                "query": hudoc_q,
                "select": "itemid,docname,kpdate,ecli,importance",
                "sort": "kpdate Descending",
                "start": 0,
                "length": limit,
            },
        )
        if resp is not None:
            data = _safe_json(resp, "hudoc.echr.coe.int", warnings_list)
            if isinstance(data, dict):
                for r_item in data.get("results", [])[:limit]:
                    cols = r_item.get("columns", {})
                    iid = cols.get("itemid", "")
                    decisions.append(
                        {
                            "id": iid,
                            "ecli": cols.get("ecli", ""),
                            "title": cols.get("docname", ""),
                            "date": cols.get("kpdate", ""),
                            "url": (
                                f"https://hudoc.echr.coe.int/eng?i={iid}"
                                if iid
                                else "https://hudoc.echr.coe.int"
                            ),
                            "source": "hudoc.echr.coe.int",
                            "source_tier": SOURCE_TIER_OFFICIAL,
                        }
                    )

    # Live National Judicial Archive Web Search Fallback
    if len(decisions) < limit:
        case_sites = archive_profile.get("case_sites", [])
        court_str = court.strip()
        extra_kw = court_str if court_str else archive_profile.get("case_keywords", "")
        archive_out = await _live_archive_search(
            query=query,
            sites=case_sites,
            jurisdiction_name=name,
            extra_keywords=extra_kw,
            limit=limit - len(decisions),
        )
        for w in archive_out.get("warnings", []):
            _add_warning(warnings_list, w)
        decisions.extend(archive_out.get("results", []))

    final_decisions = _dedupe_items(decisions, limit)
    return {
        "jurisdiction": name,
        "code": code_upper,
        "official_caselaw_portal": spec["case_url"],
        "indexed_domains": archive_profile.get("case_sites", []),
        "query": query,
        "count": len(final_decisions),
        "official_api_count": sum(
            1 for d in final_decisions if d.get("source_tier") == SOURCE_TIER_OFFICIAL
        ),
        "web_fallback_count": sum(
            1 for d in final_decisions if d.get("source_tier") == SOURCE_TIER_WEB_FALLBACK
        ),
        "warnings": warnings_list,
        "decisions": final_decisions,
    }


async def get_legal_document_markdown_for_jurisdiction(
    jurisdiction: str,
    document_id_or_url: str,
    page: int = 1,
    *,
    enabled_codes: Optional[Collection[str]] = None,
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """Retrieve full Markdown text of a statute or court decision (HTML or PDF)."""
    spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
    code = spec["code"]
    code_upper = spec["code_upper"]
    name = spec["name"]
    api_mode = spec["api_mode"]
    caselaw_portal = spec["case_url"]

    page = page if isinstance(page, int) and page >= 1 else 1
    target_url = document_id_or_url.strip()
    warnings_list: List[str] = []

    ext_provider = get_external_provider(code)
    if ext_provider is not None:
        try:
            ext_res = await _invoke_external_provider(
                ext_provider,
                "get_legal_document_markdown",
                document_id_or_url=target_url,
                page=page,
            )
            if ext_res is not None:
                ext_res.setdefault("jurisdiction", name)
                ext_res.setdefault("code", code_upper)
                ext_res.setdefault("source_tier", SOURCE_TIER_OFFICIAL)
                ext_res.setdefault("warnings", [])
                return ext_res
        except Exception as exc:
            _add_warning(
                warnings_list,
                f"External provider for {name} ({code_upper}) raised an error fetching document ({type(exc).__name__}: {exc}).",
            )

    if api_mode == "ch_native" and not target_url.startswith("http"):
        http = client or get_client()
        rpc_resp = await _safe_post(
            http,
            "https://mcp.entscheidsuche.ch/mcp",
            portal_name="mcp.entscheidsuche.ch",
            warnings_list=warnings_list,
            headers={"Accept": "application/json, text/event-stream"},
            json_body={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "fetch_document", "arguments": {"id": target_url}},
            },
        )
        if rpc_resp is not None:
            rpc_data = _safe_json(rpc_resp, "mcp.entscheidsuche.ch", warnings_list)
            content_list = rpc_data.get("result", {}).get("content", []) if isinstance(rpc_data, dict) else []
            if content_list and content_list[0].get("text"):
                try:
                    doc_obj = json.loads(content_list[0]["text"])
                    full_text = (
                        f"# {doc_obj.get('title', '')}\n\n"
                        f"**Abstract:** {doc_obj.get('abstract', '')}\n\n"
                        f"{doc_obj.get('text', '')}"
                    )
                    chunk_size = 5000
                    total_pages = max(1, (len(full_text) + chunk_size - 1) // chunk_size)
                    clamped_page = min(page, total_pages)
                    start = (clamped_page - 1) * chunk_size
                    return {
                        "jurisdiction": name,
                        "code": code_upper,
                        "source_url": doc_obj.get("document_url")
                        or f"https://entscheidsuche.ch ({target_url})",
                        "document_format": "entscheidsuche-mcp JSON-RPC",
                        "source_tier": SOURCE_TIER_OFFICIAL,
                        "current_page": clamped_page,
                        "total_pages": total_pages,
                        "warnings": warnings_list,
                        "markdown_content": full_text[start : start + chunk_size],
                    }
                except json.JSONDecodeError as exc:
                    _add_warning(
                        warnings_list,
                        f"Official portal 'mcp.entscheidsuche.ch' returned invalid document JSON ({exc}).",
                    )

    if not target_url.startswith("http"):
        if api_mode == "us_native":
            cit_m = re.search(
                r"\b(\d{1,2})\s*(?:U\.?S\.?C\.?|United States Code|Title)\s*(?:§+|sec(?:tion|\.)?)?\s*([0-9A-Za-z\-]+)",
                target_url,
                re.I,
            )
            if cit_m:
                target_url = f"https://uscode.house.gov/us/usc/t{cit_m.group(1)}/s{cit_m.group(2)}/"
        elif api_mode == "no_native":
            lov_m = re.search(r"(?:LOV[-/])?(\d{4}-\d{2}-\d{2}-\d+)", target_url, re.I)
            if lov_m:
                target_url = f"https://lovdata.no/dokument/NL/lov/{lov_m.group(1)}"

        if not target_url.startswith("http"):
            if api_mode == "uk_native":
                target_url = f"https://www.legislation.gov.uk/{target_url.lstrip('/')}/data.htm"
            elif api_mode == "nl_native" and target_url.startswith("ECLI:"):
                target_url = (
                    f"https://data.rechtspraak.nl/uitspraken/content?id={urllib.parse.quote(target_url)}"
                )
            elif api_mode == "pl_native" and target_url.isdigit():
                target_url = f"https://www.saos.org.pl/api/judgments/{target_url}"
            else:
                target_url = f"{caselaw_portal.rstrip('/')}/{target_url.lstrip('/')}"

    try:
        fetched = await asyncio.to_thread(_sync_fetch_document, target_url, name)
        for w in fetched.get("warnings", []):
            _add_warning(warnings_list, w)
        text = fetched.get("text", "")
        chunk_size = 5000
        total_pages = max(1, (len(text) + chunk_size - 1) // chunk_size)
        clamped_page = min(page, total_pages)
        start = (clamped_page - 1) * chunk_size
        return {
            "jurisdiction": name,
            "code": code_upper,
            "source_url": target_url,
            "document_format": fetched.get("format", "HTML"),
            "source_tier": fetched.get("source_tier", SOURCE_TIER_OFFICIAL),
            "current_page": clamped_page,
            "total_pages": total_pages,
            "warnings": warnings_list,
            "markdown_content": text[start : start + chunk_size],
        }
    except Exception as exc:
        _add_warning(warnings_list, f"Document retrieval failed ({type(exc).__name__}: {exc}).")
        return {
            "jurisdiction": name,
            "code": code_upper,
            "source_url": target_url,
            "source_tier": SOURCE_TIER_WEB_FALLBACK,
            "warnings": warnings_list,
            "error": str(exc),
        }


async def list_court_hierarchy_for_jurisdiction(
    jurisdiction: str,
    *,
    enabled_codes: Optional[Collection[str]] = None,
) -> Dict[str, Any]:
    """Return the complete 3-tier judicial hierarchy and official court sub-portals."""
    spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
    ext_provider = get_external_provider(spec["code"])
    if ext_provider is not None:
        ext_res = await _invoke_external_provider(ext_provider, "list_court_hierarchy")
        if ext_res is not None:
            return ext_res

    return {
        "jurisdiction": spec["name"],
        "code": spec["code_upper"],
        "hierarchy": spec["court_hierarchy"],
        "indexed_archive_domains": spec["archive_profile"].get("case_sites", []),
        "supported_sub_courts": spec["archive_profile"].get("sub_court_names", {}),
    }


async def search_tiered_court_decisions_for_jurisdiction(
    jurisdiction: str,
    query: str,
    tier: str = "appellate_regional",
    sub_court: str = "",
    limit: int = 10,
    *,
    enabled_codes: Optional[Collection[str]] = None,
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """Search court decisions filtered by judicial tier or regional/sub-court portal."""
    spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
    code = spec["code"]
    code_upper = spec["code_upper"]
    name = spec["name"]
    api_mode = spec["api_mode"]
    court_hierarchy = spec["court_hierarchy"]
    archive_profile = spec["archive_profile"]

    tier = tier if isinstance(tier, str) else "appellate_regional"
    sub_court = sub_court if isinstance(sub_court, str) else ""
    limit = limit if isinstance(limit, int) else 10
    warnings_list: List[str] = []

    sub_portals = court_hierarchy.get("sub_portals", {})
    sub_court_names = archive_profile.get("sub_court_names", {})
    selected_portal = court_hierarchy.get("tiered_database_url", spec["case_url"])
    matched_sub_court = ""
    native_court_query = ""

    if sub_court:
        clean_key = sub_court.strip().lower().replace(" ", "_").replace("-", "_")
        for k, url in sub_portals.items():
            if clean_key in k.lower() or k.lower() in clean_key:
                selected_portal = url
                matched_sub_court = k
                break
        for k, nat_name in sub_court_names.items():
            if clean_key in k.lower() or k.lower() in clean_key:
                native_court_query = nat_name
                if not matched_sub_court:
                    matched_sub_court = k
                break
        if not native_court_query:
            native_court_query = sub_court.replace("_", " ")

    tier_key_map = {
        "first_instance": court_hierarchy.get("tier_1_first_instance", ""),
        "appellate_regional": court_hierarchy.get("tier_2_appellate_regional", ""),
        "supreme_constitutional": court_hierarchy.get("tier_3_supreme_constitutional", ""),
    }
    tier_description = tier_key_map.get(
        tier, court_hierarchy.get("tier_2_appellate_regional", "All Judicial Tiers")
    )

    tier_kw_map = archive_profile.get("tier_keywords", {})
    target_kw = native_court_query or tier_kw_map.get(
        tier, archive_profile.get("case_keywords", "")
    )

    decisions: List[Dict[str, Any]] = []
    ext_provider = get_external_provider(code)
    if ext_provider is not None:
        ext_tiered = await _invoke_external_provider(
            ext_provider,
            "search_tiered_court_decisions",
            query=query,
            tier=tier,
            sub_court=sub_court,
            limit=limit,
        )
        if ext_tiered is not None:
            ext_items = _ensure_source_tier(
                list(ext_tiered.get("decisions", [])), SOURCE_TIER_OFFICIAL
            )
            ext_tiered["decisions"] = ext_items
            ext_tiered.setdefault("warnings", [])
            ext_tiered.setdefault("jurisdiction", name)
            ext_tiered.setdefault("code", code_upper)
            return ext_tiered

    if ext_provider is not None or api_mode in NATIVE_CASELAW_API_MODES:
        base_search = await search_case_law_for_jurisdiction(
            jurisdiction=code,
            query=query,
            court=native_court_query or sub_court or "",
            limit=limit,
            enabled_codes=enabled_codes,
            client=client,
        )
        for w in base_search.get("warnings", []):
            _add_warning(warnings_list, w)
        decisions.extend(base_search.get("decisions", []))

    if len(decisions) < limit:
        archive_out = await _live_archive_search(
            query=query,
            sites=archive_profile.get("case_sites", []),
            jurisdiction_name=name,
            extra_keywords=target_kw,
            limit=limit - len(decisions),
        )
        for w in archive_out.get("warnings", []):
            _add_warning(warnings_list, w)
        decisions.extend(archive_out.get("results", []))

    final_decisions = _dedupe_items(decisions, limit)
    for d in final_decisions:
        d["judicial_tier"] = tier
        d["tier_courts_covered"] = tier_description
        d["tiered_portal_url"] = selected_portal
        if matched_sub_court:
            d["sub_court_portal_key"] = matched_sub_court
        if native_court_query:
            d["matched_court_filter"] = native_court_query

    return {
        "jurisdiction": name,
        "code": code_upper,
        "requested_tier": tier,
        "tier_courts_covered": tier_description,
        "matched_sub_court": matched_sub_court or "all_in_tier",
        "native_court_filter": native_court_query or target_kw,
        "official_tiered_portal": selected_portal,
        "available_sub_portals": sub_portals,
        "query": query,
        "count": len(final_decisions),
        "official_api_count": sum(
            1 for d in final_decisions if d.get("source_tier") == SOURCE_TIER_OFFICIAL
        ),
        "web_fallback_count": sum(
            1 for d in final_decisions if d.get("source_tier") == SOURCE_TIER_WEB_FALLBACK
        ),
        "warnings": warnings_list,
        "decisions": final_decisions,
    }


async def verify_citation_for_jurisdiction(
    jurisdiction: str,
    citation: str,
    *,
    enabled_codes: Optional[Collection[str]] = None,
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """
    Verify a statutory or case law citation with honest source-tier trust semantics.

    Status rules:
    - VERIFIED_OFFICIAL_RECORD: >= 1 match with `source_tier == "official_registry_api"`.
    - UNCONFIRMED_WEB_MATCH: 0 official API matches, >= 1 match from `"web_search_fallback"`.
    - NOT_FOUND: 0 matches anywhere.
    """
    spec = resolve_jurisdiction(jurisdiction, enabled_codes=enabled_codes)
    code = spec["code"]
    code_upper = spec["code_upper"]
    name = spec["name"]
    clean_cit = citation.strip()
    is_ecli = bool(re.match(r"^ECLI:[A-Z]{2}:[A-Za-z0-9]+:\d{4}:[A-Za-z0-9._-]+$", clean_cit))

    ext_provider = get_external_provider(code)
    if ext_provider is not None:
        ext_verify = await _invoke_external_provider(
            ext_provider, "verify_citation", citation=clean_cit
        )
        if ext_verify is not None:
            # Enforce honest trust semantics even on external provider responses
            ext_matches = _ensure_source_tier(
                list(ext_verify.get("matches", [])), SOURCE_TIER_OFFICIAL
            )
            official_m = [m for m in ext_matches if m.get("source_tier") == SOURCE_TIER_OFFICIAL]
            web_m = [m for m in ext_matches if m.get("source_tier") != SOURCE_TIER_OFFICIAL]
            ext_warnings = list(ext_verify.get("warnings", []))
            if official_m:
                status = STATUS_VERIFIED_OFFICIAL
                verified = True
                note = "Matched directly against an official registry API or government/court portal."
            elif web_m:
                status = STATUS_UNCONFIRMED_WEB
                verified = False
                note = (
                    "CAUTION: No direct match was confirmed in an official government or court API. "
                    "Matches below came ONLY from web search fallback (DDGS/Yahoo) and must be "
                    "independently verified at the official portal before citing."
                )
                _add_warning(
                    ext_warnings,
                    "Matches came only from web search fallback; this citation is NOT officially confirmed.",
                )
            else:
                status = STATUS_NOT_FOUND
                verified = False
                note = (
                    "No matching record was found in official registries or indexed web archives. "
                    "Verify manually at the official portal before relying on this citation."
                )
            return {
                "jurisdiction": name,
                "code": code_upper,
                "citation": clean_cit,
                "is_valid_ecli_syntax": is_ecli,
                "verified_in_official_registry": verified,
                "status": status,
                "verification_note": note,
                "official_match_count": len(official_m),
                "web_fallback_match_count": len(web_m),
                "match_count": len(ext_matches),
                "matches": (official_m + web_m)[:5],
                "official_portals": {
                    "legislation": spec.get("leg_human_url", spec["leg_url"]),
                    "caselaw": spec.get("case_human_url", spec["case_url"]),
                },
                "warnings": ext_warnings,
            }

    case_check, leg_check = await asyncio.gather(
        search_case_law_for_jurisdiction(
            jurisdiction=code,
            query=clean_cit,
            court="",
            limit=3,
            enabled_codes=enabled_codes,
            client=client,
        ),
        search_legislation_for_jurisdiction(
            jurisdiction=code,
            query=clean_cit,
            year=None,
            limit=3,
            enabled_codes=enabled_codes,
            client=client,
        ),
    )

    warnings_list: List[str] = []
    for w in case_check.get("warnings", []) + leg_check.get("warnings", []):
        _add_warning(warnings_list, w)

    combined = _dedupe_items(
        case_check.get("decisions", []) + leg_check.get("results", []),
        limit=6,
    )
    official_matches = [m for m in combined if m.get("source_tier") == SOURCE_TIER_OFFICIAL]
    web_matches = [m for m in combined if m.get("source_tier") != SOURCE_TIER_OFFICIAL]

    if official_matches:
        status = STATUS_VERIFIED_OFFICIAL
        verified = True
        note = "Matched directly against an official registry API or government/court portal."
    elif web_matches:
        status = STATUS_UNCONFIRMED_WEB
        verified = False
        note = (
            "CAUTION: No direct match was confirmed in an official government or court API. "
            "Matches below came ONLY from web search fallback (DDGS/Yahoo) and must be "
            "independently verified at the official portal before citing in any legal document."
        )
        _add_warning(
            warnings_list,
            "Matches came exclusively from web search fallback (DDGS/Yahoo) and are NOT officially confirmed.",
        )
    else:
        status = STATUS_NOT_FOUND
        verified = False
        note = (
            "No matching record was found in official registries or indexed web archives. "
            "Do not cite this reference without manual verification at the official portal."
        )

    return {
        "jurisdiction": name,
        "code": code_upper,
        "citation": clean_cit,
        "is_valid_ecli_syntax": is_ecli,
        "verified_in_official_registry": verified,
        "status": status,
        "verification_note": note,
        "official_match_count": len(official_matches),
        "web_fallback_match_count": len(web_matches),
        "match_count": len(combined),
        "matches": (official_matches + web_matches)[:5],
        "official_portals": {
            "legislation": spec.get("leg_human_url", spec["leg_url"]),
            "caselaw": spec.get("case_human_url", spec["case_url"]),
        },
        "warnings": warnings_list,
    }
