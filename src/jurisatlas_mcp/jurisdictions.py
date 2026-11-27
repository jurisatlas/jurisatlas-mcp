# -*- coding: utf-8 -*-
"""
JurisAtlas Jurisdiction Registry & Extensible External Provider Framework.

Manages all 42 built-in jurisdictions (Common Law, EU/ECHR, EFTA/EEA, Western Balkans,
and EU-27 Member States) and provides clean runtime extension hooks
(`register_jurisdiction`, `register_external_provider`, `EXTERNAL_PROVIDERS`) so external
jurisdiction engines (such as Türkiye / `tr` via `hukuk-mcp`) plug in seamlessly.
"""
from __future__ import annotations

import copy
import re
from typing import Any, Collection, Dict, List, Optional, Protocol, runtime_checkable
from urllib.parse import urlparse

from ._catalog_data import BUILTIN_JURISDICTIONS

NATIVE_LEGISLATION_API_MODES = frozenset(
    {
        "uk_native",
        "us_native",
        "at_ris_native",
        "pl_native",
        "se_native",
        "ie_native",
        "no_native",
        "de_native",
        "ee_native",
    }
)

NATIVE_CASELAW_API_MODES = frozenset(
    {
        "uk_native",
        "us_native",
        "at_ris_native",
        "nl_native",
        "pl_native",
        "ch_native",
        "de_native",
        "eu_native",
    }
)


class JurisdictionNotFoundError(ValueError):
    """Raised when a requested jurisdiction is unknown or disabled."""


@runtime_checkable
class ExternalJurisdictionProvider(Protocol):
    """Optional protocol for plugged-in jurisdiction engines (e.g., Türkiye `tr`)."""

    async def search_legislation(
        self, query: str, year: Optional[int] = None, limit: int = 10
    ) -> Dict[str, Any]: ...

    async def search_case_law(
        self, query: str, court: str = "", limit: int = 10
    ) -> Dict[str, Any]: ...

    async def get_legal_document_markdown(
        self, document_id_or_url: str, page: int = 1
    ) -> Dict[str, Any]: ...


# Mutable live registry initialized from the 42 built-in jurisdictions
JURISDICTIONS: Dict[str, Dict[str, Any]] = copy.deepcopy(BUILTIN_JURISDICTIONS)

# External provider registry keyed by lowercase jurisdiction code (e.g. "tr")
EXTERNAL_PROVIDERS: Dict[str, Any] = {}

# Common human aliases -> canonical lowercase jurisdiction code
_BASE_ALIASES: Dict[str, str] = {
    "gb": "uk",
    "gbr": "uk",
    "great britain": "uk",
    "britain": "uk",
    "england": "uk",
    "england and wales": "uk",
    "scotland": "uk",
    "northern ireland": "uk",
    "united kingdom": "uk",
    "usa": "us",
    "u.s.": "us",
    "u.s.a.": "us",
    "united states": "us",
    "united states of america": "us",
    "america": "us",
    "australia": "au",
    "aus": "au",
    "new zealand": "nz",
    "aotearoa": "nz",
    "european union": "eu",
    "echr": "eu",
    "cjeu": "eu",
    "eur-lex": "eu",
    "eurlex": "eu",
    "norway": "no",
    "norge": "no",
    "iceland": "is",
    "island": "is",
    "ísland": "is",
    "liechtenstein": "li",
    "switzerland": "ch",
    "schweiz": "ch",
    "suisse": "ch",
    "svizzera": "ch",
    "swiss": "ch",
    "bosnia": "ba",
    "bih": "ba",
    "bosnia and herzegovina": "ba",
    "bosna i hercegovina": "ba",
    "serbia": "rs",
    "srbija": "rs",
    "montenegro": "me",
    "crna gora": "me",
    "north macedonia": "mk",
    "macedonia": "mk",
    "kosovo": "xk",
    "kosova": "xk",
    "albania": "al",
    "shqipëria": "al",
    "shqiperia": "al",
    "austria": "at",
    "österreich": "at",
    "osterreich": "at",
    "germany": "de",
    "deutschland": "de",
    "france": "fr",
    "netherlands": "nl",
    "the netherlands": "nl",
    "holland": "nl",
    "nederland": "nl",
    "poland": "pl",
    "polska": "pl",
    "spain": "es",
    "españa": "es",
    "espana": "es",
    "sweden": "se",
    "sverige": "se",
    "finland": "fi",
    "suomi": "fi",
    "denmark": "dk",
    "danmark": "dk",
    "ireland": "ie",
    "eire": "ie",
    "éire": "ie",
    "belgium": "be",
    "belgië": "be",
    "belgique": "be",
    "luxembourg": "lu",
    "luxemburg": "lu",
    "italy": "it",
    "italia": "it",
    "portugal": "pt",
    "estonia": "ee",
    "eesti": "ee",
    "latvia": "lv",
    "latvija": "lv",
    "lithuania": "lt",
    "lietuva": "lt",
    "czechia": "cz",
    "czech republic": "cz",
    "česko": "cz",
    "slovakia": "sk",
    "slovensko": "sk",
    "hungary": "hu",
    "magyarország": "hu",
    "magyarorszag": "hu",
    "slovenia": "si",
    "slovenija": "si",
    "croatia": "hr",
    "hrvatska": "hr",
    "romania": "ro",
    "românia": "ro",
    "bulgaria": "bg",
    "greece": "gr",
    "hellas": "gr",
    "el": "gr",
    "cyprus": "cy",
    "malta": "mt",
}

JURISDICTION_ALIASES: Dict[str, str] = dict(_BASE_ALIASES)

REGIONAL_PRESETS: Dict[str, List[str]] = {
    "eu+uk+ch": ["eu", "uk", "ch"],
    "tr+eu": ["tr", "eu"],
    "europe+tr": ["tr", "eu", "uk", "ch", "de", "fr"],
    "dach": ["de", "at", "ch"],
    "common-law": ["uk", "us", "au", "nz", "ie"],
    "nordics": ["no", "is", "se", "fi", "dk"],
    "efta": ["no", "is", "li", "ch"],
    "western-balkans": ["ba", "rs", "me", "mk", "xk", "al"],
    "balkans": ["ba", "rs", "me", "mk", "xk", "al"],
    "eu-27": [
        "at", "be", "bg", "hr", "cy", "cz", "dk", "ee", "fi",
        "fr", "de", "gr", "hu", "ie", "it", "lv", "lt", "lu",
        "mt", "nl", "pl", "pt", "ro", "sk", "si", "es", "se",
    ],
}

# 43rd JurisAtlas Jurisdiction: Türkiye (`tr` / `tr-legal-mcp`) registered via register_jurisdiction
TURKIYE_JURISDICTION_SPEC: Dict[str, Any] = {
    "code": "tr",
    "repo": "tr-legal-mcp",
    "name": "Türkiye",
    "group": "Türkiye & Associated",
    "citation_example": "Yargıtay HGK, E. 2023/123, K. 2024/456; 6098 sayılı TBK m. 344; AYM B. No: 2020/12345",
    "leg_name": "UYAP Mevzuat Bilgi Sistemi (mevzuat.gov.tr / bedesten.adalet.gov.tr/mevzuat) & Resmî Gazete (resmigazete.gov.tr)",
    "leg_url": "https://www.mevzuat.gov.tr",
    "leg_human_url": "https://www.mevzuat.gov.tr",
    "case_name": "UYAP Bedesten Birleşik İçtihat, Yargıtay, Danıştay, Anayasa Mahkemesi & UYAP Emsal",
    "case_url": "https://karararama.yargitay.gov.tr",
    "case_human_url": "https://emsal.uyap.gov.tr",
    "courts": [
        "Anayasa Mahkemesi (AYM — Norm Denetimi & Bireysel Başvuru)",
        "Yargıtay (Hukuk/Ceza Daireleri & HGK/CGK)",
        "Danıştay (Daireler & İDDK/VDDK)",
        "Uyuşmazlık Mahkemesi & Sayıştay",
        "Bölge Adliye Mahkemeleri (BAM) & Bölge İdare Mahkemeleri (BİM)",
        "İlk Derece Adli & İdari Mahkemeleri (UYAP Emsal)",
    ],
    "api_mode": "tr_portal",
    "court_hierarchy": {
        "tier_1_first_instance": (
            "Asliye Hukuk, Sulh Hukuk, Asliye Ticaret, İş, Aile, Tüketici, İcra, "
            "Asliye Ceza, Ağır Ceza, İdare ve Vergi Mahkemeleri (UYAP Emsal & Bedesten)"
        ),
        "tier_2_appellate_regional": (
            "Bölge Adliye Mahkemeleri (BAM — Hukuk & Ceza Daireleri) ve Bölge İdare Mahkemeleri (BİM)"
        ),
        "tier_3_supreme_constitutional": (
            "Anayasa Mahkemesi (AYM — Norm Denetimi & Bireysel Başvuru), "
            "Yargıtay (Hukuk/Ceza Daireleri & HGK/CGK), Danıştay (Daireler & İDDK/VDDK), "
            "Uyuşmazlık Mahkemesi, Sayıştay & AİHM (HUDOC)"
        ),
        "tiered_database_name": "UYAP Bedesten Birleşik İçtihat & Emsal Karar Sistemi",
        "tiered_database_url": "https://emsal.uyap.gov.tr",
        "sub_portals": {
            "uyap_mevzuat": "https://www.mevzuat.gov.tr",
            "resmi_gazete": "https://www.resmigazete.gov.tr",
            "uyap_bedesten": "https://bedesten.adalet.gov.tr",
            "yargitay": "https://karararama.yargitay.gov.tr",
            "danistay": "https://karararama.danistay.gov.tr",
            "uyap_emsal": "https://emsal.uyap.gov.tr",
            "anayasa_mahkemesi": "https://kararlarbilgibankasi.anayasa.gov.tr",
            "uyusmazlik_mahkemesi": "https://kararlar.uyusmazlik.gov.tr",
            "sayistay": "https://www.sayistay.gov.tr",
            "aihm_hudoc": "https://hudoc.echr.coe.int",
        },
    },
    "archive_profile": {
        "leg_sites": ["mevzuat.gov.tr", "resmigazete.gov.tr", "bedesten.adalet.gov.tr"],
        "leg_keywords": "Kanun OR Yönetmelik OR Resmî Gazete OR TBK OR TMK OR TCK Mevzuat",
        "case_sites": [
            "karararama.yargitay.gov.tr",
            "karararama.danistay.gov.tr",
            "emsal.uyap.gov.tr",
            "kararlarbilgibankasi.anayasa.gov.tr",
            "bedesten.adalet.gov.tr",
            "kararlar.uyusmazlik.gov.tr",
            "www.sayistay.gov.tr",
        ],
        "case_keywords": "Yargıtay OR Danıştay OR Anayasa Mahkemesi E. K. karar içtihat",
        "tier_keywords": {
            "first_instance": "Asliye Hukuk OR Sulh Hukuk OR İş Mahkemesi OR İdare Mahkemesi Emsal karar",
            "appellate_regional": "Bölge Adliye Mahkemesi BAM OR Bölge İdare Mahkemesi BİM istinaf karar",
            "supreme_constitutional": "Yargıtay HGK OR Danıştay İDDK OR Anayasa Mahkemesi AYM karar",
        },
        "sub_court_names": {
            "yargitay": "Yargıtay",
            "danistay": "Danıştay",
            "anayasa_mahkemesi": "Anayasa Mahkemesi",
            "uyap_emsal": "UYAP Emsal",
            "uyusmazlik_mahkemesi": "Uyuşmazlık Mahkemesi",
            "sayistay": "Sayıştay",
            "bam": "Bölge Adliye Mahkemesi",
            "bim": "Bölge İdare Mahkemesi",
        },
    },
}

TURKIYE_ALIASES: List[str] = [
    "tr",
    "tur",
    "turkey",
    "türkiye",
    "turkiye",
    "türk",
    "turk",
    "yargi",
    "yargı",
    "uyap",
]


def _default_archive_profile(name: str, leg_url: str, case_url: str) -> Dict[str, Any]:
    leg_dom = urlparse(leg_url).netloc.replace("www.", "") if leg_url else ""
    case_dom = urlparse(case_url).netloc.replace("www.", "") if case_url else ""
    leg_sites = [d for d in [leg_dom] if d]
    case_sites = [d for d in dict.fromkeys([case_dom, leg_dom]) if d]
    return {
        "leg_sites": leg_sites,
        "leg_keywords": f"{name} legislation statute law regulation",
        "case_sites": case_sites,
        "case_keywords": f"{name} court judgment decision case law",
        "tier_keywords": {
            "first_instance": f"{name} First Instance OR District Court judgment",
            "appellate_regional": f"{name} Court of Appeal judgment decision",
            "supreme_constitutional": f"{name} Supreme Court OR Constitutional Court judgment",
        },
        "sub_court_names": {},
    }


def _default_court_hierarchy(
    name: str, case_name: str, case_url: str, courts: List[str]
) -> Dict[str, Any]:
    return {
        "tier_1_first_instance": f"{name} First Instance / Trial Courts",
        "tier_2_appellate_regional": f"{name} Regional / Appellate Courts",
        "tier_3_supreme_constitutional": ", ".join(courts) if courts else f"{name} Supreme & Constitutional Courts",
        "tiered_database_name": case_name or f"{name} Judicial Archive",
        "tiered_database_url": case_url or "",
        "sub_portals": {"primary_portal": case_url} if case_url else {},
    }


def register_external_provider(code: str, provider: Any) -> None:
    """Attach an external provider engine (object or method dict) to a jurisdiction code."""
    clean_code = code.strip().lower()
    if not clean_code:
        raise ValueError("Jurisdiction code must be non-empty.")
    EXTERNAL_PROVIDERS[clean_code] = provider


def get_external_provider(code: str) -> Optional[Any]:
    """Return the registered external provider for a jurisdiction code, if any."""
    return EXTERNAL_PROVIDERS.get(code.strip().lower())


def register_jurisdiction(
    spec: Dict[str, Any],
    *,
    provider: Optional[Any] = None,
    aliases: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Register a new jurisdiction (or override an existing one) dynamically.

    Designed so external jurisdiction engines such as Türkiye (`tr` / `hukuk-mcp`)
    can register full metadata, court hierarchies, archive domains, and live provider
    callables with a single call.
    """
    raw_code = str(spec.get("code", "")).strip().lower()
    name = str(spec.get("name", "")).strip()
    if not raw_code or not re.match(r"^[a-z0-9_-]{2,12}$", raw_code):
        raise ValueError(f"Invalid jurisdiction code: {raw_code!r}")
    if not name:
        raise ValueError("Jurisdiction 'name' is required.")

    leg_url = str(spec.get("leg_url", "")).strip()
    case_url = str(spec.get("case_url", "")).strip()
    case_name = str(spec.get("case_name", f"{name} Official Courts")).strip()
    courts = list(spec.get("courts", []))

    normalized: Dict[str, Any] = {
        "code": raw_code,
        "code_upper": raw_code.upper(),
        "repo": str(spec.get("repo", f"{raw_code}-legal-mcp")).strip(),
        "name": name,
        "group": str(spec.get("group", "Registered Jurisdiction")).strip(),
        "citation_example": str(spec.get("citation_example", "")).strip(),
        "leg_name": str(spec.get("leg_name", f"{name} Official Legislation Portal")).strip(),
        "leg_url": leg_url,
        "leg_human_url": str(spec.get("leg_human_url", leg_url)).strip(),
        "case_name": case_name,
        "case_url": case_url,
        "case_human_url": str(spec.get("case_human_url", case_url)).strip(),
        "courts": courts,
        "api_mode": str(
            spec.get("api_mode", "external_provider" if provider is not None else "archive_portal")
        ).strip(),
        "court_hierarchy": copy.deepcopy(
            spec.get("court_hierarchy")
            or _default_court_hierarchy(name, case_name, case_url, courts)
        ),
        "archive_profile": copy.deepcopy(
            spec.get("archive_profile")
            or _default_archive_profile(name, leg_url, case_url)
        ),
    }

    JURISDICTIONS[raw_code] = normalized
    JURISDICTION_ALIASES[name.lower()] = raw_code
    JURISDICTION_ALIASES[normalized["repo"].lower()] = raw_code

    for alias in aliases or []:
        clean_alias = str(alias).strip().lower()
        if clean_alias:
            JURISDICTION_ALIASES[clean_alias] = raw_code

    if provider is not None:
        register_external_provider(raw_code, provider)

    return normalized


def unregister_jurisdiction(code: str) -> None:
    """Remove a registered jurisdiction (or restore built-in state if needed)."""
    clean_code = code.strip().lower()
    JURISDICTIONS.pop(clean_code, None)
    EXTERNAL_PROVIDERS.pop(clean_code, None)
    stale_aliases = [k for k, v in JURISDICTION_ALIASES.items() if v == clean_code and k not in _BASE_ALIASES]
    for alias in stale_aliases:
        JURISDICTION_ALIASES.pop(alias, None)


def get_jurisdiction(code: str) -> Optional[Dict[str, Any]]:
    """Direct lookup by canonical lowercase code."""
    return JURISDICTIONS.get(code.strip().lower())


def has_native_api(spec: Dict[str, Any]) -> Dict[str, bool]:
    """Return whether a jurisdiction has direct official legislation/case-law APIs."""
    code = spec["code"]
    mode = spec.get("api_mode", "")
    ext = code in EXTERNAL_PROVIDERS
    return {
        "legislation": ext or mode in NATIVE_LEGISLATION_API_MODES,
        "case_law": ext or mode in NATIVE_CASELAW_API_MODES,
    }


def resolve_jurisdiction(
    query: str,
    enabled_codes: Optional[Collection[str]] = None,
) -> Dict[str, Any]:
    """
    Resolve a jurisdiction by ISO code, repo name, alias, or country name (case-insensitive).

    Safeguards:
    - Short 2-letter tokens only match exact ISO codes or exact aliases (never substring-matching
      e.g. 'tr' to 'Austria' or 'Australia').
    - Prefix / whole-word matching requires at least 3 characters and must be unambiguous.
    """
    if not isinstance(query, str) or not query.strip():
        raise JurisdictionNotFoundError(
            "Jurisdiction parameter is required (e.g. 'uk', 'ch', 'eu', 'de', 'us'). "
            "Call list_jurisdictions to view all enabled jurisdictions."
        )

    cleaned = re.sub(r"\s+", " ", query.strip().lower())
    matched_code: Optional[str] = None

    # 1. Exact canonical code match
    if cleaned in JURISDICTIONS:
        matched_code = cleaned

    # 2. Exact alias match
    if matched_code is None and cleaned in JURISDICTION_ALIASES:
        candidate = JURISDICTION_ALIASES[cleaned]
        if candidate in JURISDICTIONS:
            matched_code = candidate

    # 3. Exact country name or repo name match
    if matched_code is None:
        for code, spec in JURISDICTIONS.items():
            if cleaned == spec["name"].lower() or cleaned == spec.get("repo", "").lower():
                matched_code = code
                break

    # 4. Safe >=3-char prefix or whole-word match against country names
    if matched_code is None and len(cleaned) >= 3:
        prefix_hits: List[str] = []
        word_hits: List[str] = []
        word_pat = re.compile(rf"\b{re.escape(cleaned)}\b", re.IGNORECASE)
        for code, spec in JURISDICTIONS.items():
            name_low = spec["name"].lower()
            if name_low.startswith(cleaned):
                prefix_hits.append(code)
            elif word_pat.search(name_low):
                word_hits.append(code)
        if len(prefix_hits) == 1:
            matched_code = prefix_hits[0]
        elif len(prefix_hits) == 0 and len(word_hits) == 1:
            matched_code = word_hits[0]

    if matched_code is None:
        available = sorted(enabled_codes) if enabled_codes is not None else sorted(JURISDICTIONS.keys())
        preview = ", ".join(available[:15])
        suffix = f" ... (+{len(available) - 15} more)" if len(available) > 15 else ""
        raise JurisdictionNotFoundError(
            f"Unknown jurisdiction '{query}'. Enabled codes: {preview}{suffix}. "
            "Call list_jurisdictions for the full list."
        )

    if enabled_codes is not None:
        enabled_set = {c.lower() for c in enabled_codes}
        if matched_code not in enabled_set:
            spec = JURISDICTIONS[matched_code]
            raise JurisdictionNotFoundError(
                f"Jurisdiction '{spec['name']}' ({matched_code}) is recognized but disabled in "
                f"this server configuration. Enabled jurisdictions: {', '.join(sorted(enabled_set))}."
            )

    return JURISDICTIONS[matched_code]


def parse_country_filter(raw: Optional[str]) -> Optional[List[str]]:
    """
    Parse `--countries` or `JURISATLAS_COUNTRIES` into a deduplicated list of lowercase codes.

    Returns `None` to indicate ALL registered jurisdictions are enabled when input is
    None, empty, 'all', '*', or an uninterpolated MCPB placeholder like '${user_config.countries}'.
    """
    if raw is None:
        return None
    stripped = raw.strip()
    if not stripped or stripped.lower() in ("all", "*") or (
        stripped.startswith("${") and stripped.endswith("}")
    ):
        return None

    # Split on commas/semicolons first so multi-word country names work
    raw_tokens = [t.strip() for t in re.split(r"[,;]+", stripped) if t.strip()]

    # Also support whitespace-separated codes/presets like "uk ch eu"
    tokens: List[str] = []
    for tok in raw_tokens:
        tok_low = tok.lower()
        if (
            " " in tok
            and tok_low not in JURISDICTION_ALIASES
            and tok_low not in REGIONAL_PRESETS
            and all(spec["name"].lower() != tok_low for spec in JURISDICTIONS.values())
        ):
            tokens.extend(part for part in tok.split() if part.strip())
        else:
            tokens.append(tok)

    selected: List[str] = []
    seen = set()
    for tok in tokens:
        tok_norm = tok.strip().lower().replace("_", "-")
        if tok_norm in ("all", "*"):
            return None
        if tok_norm in REGIONAL_PRESETS:
            for code in REGIONAL_PRESETS[tok_norm]:
                if code in JURISDICTIONS and code not in seen:
                    seen.add(code)
                    selected.append(code)
            continue
        spec = resolve_jurisdiction(tok)
        code = spec["code"]
        if code not in seen:
            seen.add(code)
            selected.append(code)

    return selected


def list_jurisdictions_data(
    enabled_codes: Optional[Collection[str]] = None,
    group: str = "",
    search: str = "",
) -> List[Dict[str, Any]]:
    """Build structured metadata list for enabled jurisdictions."""
    group_q = group.strip().lower()
    search_q = search.strip().lower()

    if enabled_codes is not None:
        ordered_codes = [c.lower() for c in enabled_codes if c.lower() in JURISDICTIONS]
    else:
        ordered_codes = list(JURISDICTIONS.keys())

    items: List[Dict[str, Any]] = []
    for code in ordered_codes:
        spec = JURISDICTIONS[code]
        if group_q and group_q not in spec["group"].lower():
            continue
        if search_q:
            haystack = " ".join(
                [
                    code,
                    spec["name"],
                    spec["group"],
                    spec["leg_name"],
                    spec["case_name"],
                ]
            ).lower()
            if search_q not in haystack:
                continue
        native = has_native_api(spec)
        items.append(
            {
                "code": code,
                "code_upper": spec["code_upper"],
                "name": spec["name"],
                "group": spec["group"],
                "citation_example": spec["citation_example"],
                "legislation_portal": spec.get("leg_human_url", spec["leg_url"]),
                "caselaw_portal": spec.get("case_human_url", spec["case_url"]),
                "courts": spec["courts"],
                "native_api_support": native,
                "external_provider": code in EXTERNAL_PROVIDERS,
            }
        )
    return items


# Register Türkiye (`tr` / `tr-legal-mcp`) as the 43rd JurisAtlas jurisdiction via the public registry hook.
# Live 24-institution Turkish API handlers (`tr-legal-mcp`) can attach via `register_external_provider("tr", provider)`.
register_jurisdiction(TURKIYE_JURISDICTION_SPEC, aliases=TURKIYE_ALIASES)

