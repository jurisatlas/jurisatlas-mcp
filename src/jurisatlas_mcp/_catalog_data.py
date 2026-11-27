# -*- coding: utf-8 -*-
"""
Embedded JurisAtlas 42-Jurisdiction Catalog Data.

Contains official legislation portals, judicial API endpoints, 3-tier court hierarchies,
and national legal archive search profiles for all 42 built-in jurisdictions.
"""
from typing import Any, Dict

BUILTIN_JURISDICTIONS: Dict[str, Dict[str, Any]] = {'uk': {'code': 'uk',
        'repo': 'uk-legal-mcp',
        'name': 'United Kingdom',
        'group': 'Common Law',
        'citation_example': '[2024] UKSC 12 or UKPGA 2018/12',
        'leg_name': 'UK Legislation API (legislation.gov.uk) & i.AI Lex API (lex.lab.i.ai.gov.uk)',
        'leg_url': 'https://www.legislation.gov.uk',
        'case_name': 'The National Archives Find Case Law (caselaw.nationalarchives.gov.uk) & Courts and '
                     'Tribunals Judiciary (judiciary.uk)',
        'case_url': 'https://caselaw.nationalarchives.gov.uk',
        'courts': ['UKSC (Supreme Court)',
                   'EWCA Civ/Crim (Court of Appeal)',
                   'EWHC (High Court)',
                   'Crown & County Courts (judiciary.uk)',
                   'UKUT / UKFTT (Tribunals)'],
        'api_mode': 'uk_native',
        'code_upper': 'UK',
        'leg_human_url': 'https://www.legislation.gov.uk',
        'case_human_url': 'https://caselaw.nationalarchives.gov.uk',
        'court_hierarchy': {'tier_1_first_instance': 'County Court, Crown Court, High Court of Justice (EWHC '
                                                     "— King's Bench, Chancery, Family, Commercial, "
                                                     'Administrative) & First-tier Tribunals (FTT)',
                            'tier_2_appellate_regional': 'Court of Appeal of England & Wales (EWCA Civil & '
                                                         'Criminal Divisions), Inner House of the Court of '
                                                         'Session (Scotland), Court of Appeal in Northern '
                                                         'Ireland & Upper Tribunals (UKUT / EAT)',
                            'tier_3_supreme_constitutional': 'United Kingdom Supreme Court (UKSC) & Judicial '
                                                             'Committee of the Privy Council (JCPC)',
                            'tiered_database_name': 'The National Archives Find Case Law '
                                                    '(caselaw.nationalarchives.gov.uk) & BAILII',
                            'tiered_database_url': 'https://caselaw.nationalarchives.gov.uk',
                            'sub_portals': {'uksc': 'https://caselaw.nationalarchives.gov.uk/uksc',
                                            'ewca_civ': 'https://caselaw.nationalarchives.gov.uk/ewca/civ',
                                            'ewca_crim': 'https://caselaw.nationalarchives.gov.uk/ewca/crim',
                                            'ewhc': 'https://caselaw.nationalarchives.gov.uk/ewhc',
                                            'ukut': 'https://caselaw.nationalarchives.gov.uk/ukut'}},
        'archive_profile': {'leg_sites': ['legislation.gov.uk'],
                            'leg_keywords': 'Act OR Statutory Instrument UKPGA UKSI',
                            'case_sites': ['caselaw.nationalarchives.gov.uk',
                                           'judiciary.uk',
                                           'bailii.org',
                                           'supremecourt.uk'],
                            'case_keywords': 'UKSC OR EWCA OR EWHC judgment',
                            'tier_keywords': {'first_instance': 'High Court EWHC OR Crown Court OR County '
                                                                'Court OR First-tier Tribunal UKFTT judgment',
                                              'appellate_regional': 'Court of Appeal EWCA Civ EWCA Crim OR '
                                                                    'Upper Tribunal UKUT judgment',
                                              'supreme_constitutional': 'United Kingdom Supreme Court UKSC '
                                                                        'OR Privy Council UKPC judgment'},
                            'sub_court_names': {}}},
 'us': {'code': 'us',
        'repo': 'us-legal-mcp',
        'name': 'United States',
        'group': 'Common Law',
        'citation_example': '42 U.S.C. § 1983, 17 U.S.C. § 107, 410 U.S. 113, or 21 C.F.R. § 314.50',
        'leg_name': 'United States Code (uscode.house.gov/browse.html) & Electronic Code of Federal '
                    'Regulations (eCFR API)',
        'leg_url': 'https://uscode.house.gov/browse.html',
        'case_name': 'CourtListener REST API v4 (Free Law Project - Federal & 50 States)',
        'case_url': 'https://www.courtlistener.com/api/rest/v4/search/',
        'courts': ['scotus (US Supreme Court)',
                   'ca1..ca11, cadc, cafc (Federal Circuit Courts)',
                   'State Supreme Courts (50 States)'],
        'api_mode': 'us_native',
        'code_upper': 'US',
        'leg_human_url': 'https://uscode.house.gov/browse.html',
        'case_human_url': 'https://www.courtlistener.com',
        'court_hierarchy': {'tier_1_first_instance': '94 U.S. Federal District Courts, U.S. Bankruptcy '
                                                     'Courts, U.S. Court of International Trade & State '
                                                     'Trial/Superior Courts',
                            'tier_2_appellate_regional': '13 U.S. Circuit Courts of Appeals (1st–11th, D.C., '
                                                         'Federal Circuit) & 50 State Intermediate Appellate '
                                                         'Courts',
                            'tier_3_supreme_constitutional': 'Supreme Court of the United States (SCOTUS) & '
                                                             '50 State Supreme Courts / Courts of Last '
                                                             'Resort',
                            'tiered_database_name': 'CourtListener / Free Law Project Multi-Tier Federal & '
                                                    'State Database (courtlistener.com)',
                            'tiered_database_url': 'https://www.courtlistener.com/api/rest/v4/search/',
                            'sub_portals': {'scotus': 'https://www.courtlistener.com/?court=scotus',
                                            'federal_circuits': 'https://www.courtlistener.com/?court=ca1+ca2+ca3+ca4+ca5+ca6+ca7+ca8+ca9+ca10+ca11+cadc+cafc',
                                            'federal_districts': 'https://www.courtlistener.com/'}},
        'archive_profile': {'leg_sites': ['uscode.house.gov',
                                          'ecfr.gov',
                                          'congress.gov',
                                          'govinfo.gov',
                                          'law.cornell.edu'],
                            'leg_keywords': 'U.S.C. OR United States Code OR C.F.R. Public Law',
                            'case_sites': ['courtlistener.com',
                                           'supremecourt.gov',
                                           'justia.com',
                                           'law.cornell.edu'],
                            'case_keywords': 'U.S. OR F.3d OR F.4th opinion judgment',
                            'tier_keywords': {'first_instance': 'United States District Court opinion order',
                                              'appellate_regional': 'United States Court of Appeals Circuit '
                                                                    'opinion',
                                              'supreme_constitutional': 'Supreme Court of the United States '
                                                                        'SCOTUS opinion'},
                            'sub_court_names': {}}},
 'au': {'code': 'au',
        'repo': 'au-legal-mcp',
        'name': 'Australia',
        'group': 'Common Law',
        'citation_example': '[2024] HCA 10 or [2023] FCA 105',
        'leg_name': 'Federal Register of Legislation (legislation.gov.au) & AustLII',
        'leg_url': 'https://www.legislation.gov.au',
        'case_name': 'High Court of Australia, Federal Court & NSW Caselaw (caselaw.nsw.gov.au / AustLII)',
        'case_url': 'https://www.caselaw.nsw.gov.au',
        'courts': ['HCA (High Court of Australia)', 'FCA (Federal Court)', 'NSWCA / NSWSC', 'VSC / QSC'],
        'api_mode': 'au_native',
        'code_upper': 'AU',
        'leg_human_url': 'https://www.legislation.gov.au',
        'case_human_url': 'https://www.caselaw.nsw.gov.au',
        'court_hierarchy': {'tier_1_first_instance': 'Federal Circuit and Family Court, State '
                                                     'District/County & Magistrates/Local Courts (NSW, VIC, '
                                                     'QLD, WA, SA, TAS, ACT, NT)',
                            'tier_2_appellate_regional': 'Federal Court of Australia (FCA / FCAFC) & '
                                                         'State/Territory Supreme Courts and Courts of '
                                                         'Appeal (NSWCA, VSCA, QCA, WASCA, SASCA)',
                            'tier_3_supreme_constitutional': 'High Court of Australia (HCA)',
                            'tiered_database_name': 'AustLII & State/Federal Caselaw Portals '
                                                    '(caselaw.nsw.gov.au / fedcourt.gov.au / hcourt.gov.au)',
                            'tiered_database_url': 'https://www.caselaw.nsw.gov.au',
                            'sub_portals': {'high_court_hca': 'https://www.hcourt.gov.au',
                                            'federal_court_fca': 'https://www.fedcourt.gov.au/digital-law-library/judgments',
                                            'nsw_caselaw_all_tiers': 'https://www.caselaw.nsw.gov.au'}},
        'archive_profile': {'leg_sites': ['legislation.gov.au', 'austlii.edu.au'],
                            'leg_keywords': 'Act OR Regulations Cth Australia legislation',
                            'case_sites': ['austlii.edu.au',
                                           'caselaw.nsw.gov.au',
                                           'fedcourt.gov.au',
                                           'hcourt.gov.au'],
                            'case_keywords': 'judgment HCA FCA NSWCA VSC',
                            'tier_keywords': {'first_instance': 'District Court OR County Court OR Federal '
                                                                'Circuit Court Australia judgment',
                                              'appellate_regional': 'Federal Court FCA OR NSWCA OR VSCA OR '
                                                                    'QCA Supreme Court judgment',
                                              'supreme_constitutional': 'High Court of Australia HCA '
                                                                        'judgment'},
                            'sub_court_names': {}}},
 'nz': {'code': 'nz',
        'repo': 'nz-legal-mcp',
        'name': 'New Zealand',
        'group': 'Common Law',
        'citation_example': '[2024] NZSC 5 or [2023] NZCA 120',
        'leg_name': 'New Zealand Legislation (legislation.govt.nz)',
        'leg_url': 'https://www.legislation.govt.nz',
        'case_name': 'Courts of New Zealand (courtsofnz.govt.nz) & NZLII',
        'case_url': 'https://www.courtsofnz.govt.nz',
        'courts': ['NZSC (Supreme Court)', 'NZCA (Court of Appeal)', 'NZHC (High Court)'],
        'api_mode': 'nz_native',
        'code_upper': 'NZ',
        'leg_human_url': 'https://www.legislation.govt.nz',
        'case_human_url': 'https://www.courtsofnz.govt.nz',
        'court_hierarchy': {'tier_1_first_instance': 'District Court of New Zealand (NZDC), Family Court, '
                                                     'Employment Court & Environment Court',
                            'tier_2_appellate_regional': 'High Court of New Zealand (NZHC) & Court of Appeal '
                                                         'of New Zealand (NZCA)',
                            'tier_3_supreme_constitutional': 'Supreme Court of New Zealand / Te Kōti Mana '
                                                             'Nui (NZSC)',
                            'tiered_database_name': 'Judicial Decisions Online (courtsofnz.govt.nz / '
                                                    'districtcourts.govt.nz / nzlii.org)',
                            'tiered_database_url': 'https://www.courtsofnz.govt.nz',
                            'sub_portals': {'senior_courts_jdo': 'https://forms.justice.govt.nz/search/Documents/pdf/',
                                            'district_courts': 'https://www.districtcourts.govt.nz'}},
        'archive_profile': {'leg_sites': ['legislation.govt.nz', 'nzlii.org'],
                            'leg_keywords': 'Act OR Regulations New Zealand Legislation',
                            'case_sites': ['courtsofnz.govt.nz',
                                           'districtcourts.govt.nz',
                                           'nzlii.org',
                                           'justice.govt.nz'],
                            'case_keywords': 'judgment NZSC NZCA NZHC NZDC',
                            'tier_keywords': {'first_instance': 'District Court NZDC OR Employment Court New '
                                                                'Zealand judgment',
                                              'appellate_regional': 'High Court NZHC OR Court of Appeal NZCA '
                                                                    'New Zealand judgment',
                                              'supreme_constitutional': 'Supreme Court of New Zealand NZSC '
                                                                        'judgment'},
                            'sub_court_names': {}}},
 'eu': {'code': 'eu',
        'repo': 'eu-legal-mcp',
        'name': 'European Union & ECHR',
        'group': 'European Union Supranational',
        'citation_example': 'ECLI:EU:C:2023:123 or CELEX:32016R0679 (GDPR)',
        'leg_name': 'EUR-Lex CELLAR REST/SPARQL API (EU Regulations, Directives, Decisions)',
        'leg_url': 'https://publications.europa.eu/webapi/rdf/sparql',
        'case_name': 'CURIA (CJEU / General Court) & ECHR HUDOC API',
        'case_url': 'https://hudoc.echr.coe.int/app/query/results',
        'courts': ['CJEU (Court of Justice)', 'EGC (General Court)', 'ECHR Grand Chamber & Chambers'],
        'api_mode': 'eu_native',
        'code_upper': 'EU',
        'leg_human_url': 'https://eur-lex.europa.eu',
        'case_human_url': 'https://curia.europa.eu',
        'court_hierarchy': {'tier_1_first_instance': 'National First-Instance Referring Courts (Article 267 '
                                                     'TFEU Preliminary References) & EU Specialized Chambers',
                            'tier_2_appellate_regional': 'General Court of the European Union (EGC — '
                                                         'ECLI:EU:T:*)',
                            'tier_3_supreme_constitutional': 'Court of Justice of the European Union (CJEU — '
                                                             'ECLI:EU:C:*) & European Court of Human Rights '
                                                             '(ECHR)',
                            'tiered_database_name': 'EUR-Lex CELLAR SPARQL & InfoCuria / ECHR HUDOC',
                            'tiered_database_url': 'https://curia.europa.eu',
                            'sub_portals': {'cjeu_curia': 'https://curia.europa.eu',
                                            'eurlex_cellar': 'https://publications.europa.eu/webapi/rdf/sparql',
                                            'echr_hudoc': 'https://hudoc.echr.coe.int'}},
        'archive_profile': {'leg_sites': ['eur-lex.europa.eu', 'publications.europa.eu'],
                            'leg_keywords': 'Regulation OR Directive CELEX EUR-Lex',
                            'case_sites': ['curia.europa.eu', 'hudoc.echr.coe.int', 'eur-lex.europa.eu'],
                            'case_keywords': 'ECLI:EU OR ECLI:CE:ECHR judgment',
                            'tier_keywords': {'first_instance': 'General Court of the European Union EGC T- '
                                                                'judgment',
                                              'appellate_regional': 'General Court EGC appeal EU:T',
                                              'supreme_constitutional': 'Court of Justice of the European '
                                                                        'Union CJEU C- OR European Court of '
                                                                        'Human Rights ECHR judgment'},
                            'sub_court_names': {}}},
 'no': {'code': 'no',
        'repo': 'no-legal-mcp',
        'name': 'Norway',
        'group': 'EEA / EFTA',
        'citation_example': 'HR-2024-123-A or LOV-2005-06-17-62',
        'leg_name': 'Lovdata API (api.lovdata.no) & Lovdata Open Legal Data (lovdata.no)',
        'leg_url': 'https://api.lovdata.no/om-api-tjenesten/',
        'case_name': 'Norges Høyesterett & Lagmannsrettene (lovdata.no / domstol.no)',
        'case_url': 'https://lovdata.no',
        'courts': ['Norges Høyesterett (Supreme Court)',
                   'Lagmannsrettene (6 Courts of Appeal)',
                   'Tingrettene (23 District Courts)',
                   'EFTA Court'],
        'api_mode': 'no_native',
        'code_upper': 'NO',
        'leg_human_url': 'https://api.lovdata.no/om-api-tjenesten/',
        'case_human_url': 'https://lovdata.no',
        'court_hierarchy': {'tier_1_first_instance': '23 Tingretter (District Courts), Jordskifteretter '
                                                     '(Land Consolidation Courts) & Forliksråd',
                            'tier_2_appellate_regional': '6 Lagmannsretter (Borgarting, Eidsivating, Agder, '
                                                         'Gulating, Frostating, Hålogaland)',
                            'tier_3_supreme_constitutional': 'Norges Høyesterett (Supreme Court of Norway) & '
                                                             'EFTA Court',
                            'tiered_database_name': 'Lovdata Rettsavgjørelser (Høyesterett, Lagmannsrettene '
                                                    '& Tingrettene — lovdata.no)',
                            'tiered_database_url': 'https://lovdata.no',
                            'sub_portals': {'lovdata_all_courts': 'https://lovdata.no',
                                            'domstol_no': 'https://www.domstol.no'}},
        'archive_profile': {'leg_sites': ['lovdata.no', 'api.lovdata.no', 'stortinget.no', 'regjeringen.no'],
                            'leg_keywords': 'Lov OR Forskrift Lovdata NL/lov',
                            'case_sites': ['lovdata.no', 'domstol.no'],
                            'case_keywords': 'Dom OR Kjennelse Høyesterett Lagmannsrett HR-',
                            'tier_keywords': {'first_instance': 'Tingrett dom kjennelse',
                                              'appellate_regional': 'Lagmannsrett Borgarting Eidsivating '
                                                                    'Gulating Frostating Agder Hålogaland '
                                                                    'dom',
                                              'supreme_constitutional': 'Norges Høyesterett HR dom '
                                                                        'kjennelse'},
                            'sub_court_names': {'borgarting': 'Borgarting lagmannsrett',
                                                'gulating': 'Gulating lagmannsrett',
                                                'eidsivating': 'Eidsivating lagmannsrett',
                                                'frostating': 'Frostating lagmannsrett',
                                                'agder': 'Agder lagmannsrett',
                                                'halogaland': 'Hålogaland lagmannsrett',
                                                'hoyesterett': 'Norges Høyesterett'}}},
 'is': {'code': 'is',
        'repo': 'is-legal-mcp',
        'name': 'Iceland',
        'group': 'EEA / EFTA',
        'citation_example': 'Hrd. 12/2024 or Lög nr. 90/2018',
        'leg_name': 'Alþingi Lagasafn (althingi.is/lagasafn)',
        'leg_url': 'https://www.althingi.is/lagasafn/',
        'case_name': 'Hæstiréttur Íslands (haestirettur.is) & Landsréttur (landsrettur.is)',
        'case_url': 'https://www.haestirettur.is',
        'courts': ['Hæstiréttur (Supreme Court)', 'Landsréttur (Court of Appeal)', 'EFTA Court'],
        'api_mode': 'eea_portal',
        'code_upper': 'IS',
        'leg_human_url': 'https://www.althingi.is/lagasafn/',
        'case_human_url': 'https://www.domstolar.is',
        'court_hierarchy': {'tier_1_first_instance': '8 Héraðsdómstólar (District Courts: Reykjavík, '
                                                     'Reykjanes, Vesturland, Vestfirðir, Norðurland vestra, '
                                                     'Norðurland eystra, Austurland, Suðurland)',
                            'tier_2_appellate_regional': 'Landsréttur (Court of Appeal of Iceland — '
                                                         'landsrettur.is)',
                            'tier_3_supreme_constitutional': 'Hæstiréttur Íslands (Supreme Court of Iceland '
                                                             '— haestirettur.is) & EFTA Court',
                            'tiered_database_name': 'Dómstólar Íslands Unified Portal (domstolar.is — '
                                                    'Héraðsdómstólar, Landsréttur & Hæstiréttur)',
                            'tiered_database_url': 'https://www.domstolar.is',
                            'sub_portals': {'domstolar_all_tiers': 'https://www.domstolar.is',
                                            'haestirettur': 'https://www.haestirettur.is',
                                            'landsrettur': 'https://www.landsrettur.is'}},
        'archive_profile': {'leg_sites': ['althingi.is', 'stjornartidindi.is'],
                            'leg_keywords': 'Lög OR Reglugerð Alþingi Lagasafn',
                            'case_sites': ['domstolar.is',
                                           'haestirettur.is',
                                           'landsrettur.is',
                                           'heradsdomstolar.is'],
                            'case_keywords': 'Dómur OR Úrskurður Hæstiréttur Landsréttur',
                            'tier_keywords': {'first_instance': 'Héraðsdómur Reykjavíkur OR Reykjaness dómur',
                                              'appellate_regional': 'Landsréttur dómur úrskurður',
                                              'supreme_constitutional': 'Hæstiréttur Íslands dómur'},
                            'sub_court_names': {}}},
 'li': {'code': 'li',
        'repo': 'li-legal-mcp',
        'name': 'Liechtenstein',
        'group': 'EEA / EFTA',
        'citation_example': 'LES 2024, 15 or LGBl. 2024 Nr. 10',
        'leg_name': 'Lilex - Liechtensteinische Gesetzessammlung (gesetze.li)',
        'leg_url': 'https://www.gesetze.li',
        'case_name': 'Liechtensteinische Gerichte (gerichte.li) & Staatsgerichtshof',
        'case_url': 'https://www.gerichte.li',
        'courts': ['Oberster Gerichtshof (OGH)', 'Staatsgerichtshof (StGH)', 'Verwaltungsgerichtshof (VGH)'],
        'api_mode': 'eea_portal',
        'code_upper': 'LI',
        'leg_human_url': 'https://www.gesetze.li',
        'case_human_url': 'https://www.gerichtsentscheide.li',
        'court_hierarchy': {'tier_1_first_instance': 'Fürstliches Landgericht (Princely Court of First '
                                                     'Instance in Vaduz)',
                            'tier_2_appellate_regional': 'Fürstliches Obergericht (Court of Appeal) & '
                                                         'Beschwerdekommission für '
                                                         'Verwaltungsangelegenheiten',
                            'tier_3_supreme_constitutional': 'Fürstlicher Oberster Gerichtshof (OGH), '
                                                             'Staatsgerichtshof (StGH) & '
                                                             'Verwaltungsgerichtshof (VGH)',
                            'tiered_database_name': 'Entscheidungen der liechtensteinischen Gerichte '
                                                    '(gerichtsentscheide.li)',
                            'tiered_database_url': 'https://www.gerichtsentscheide.li',
                            'sub_portals': {'gerichtsentscheide_li': 'https://www.gerichtsentscheide.li'}},
        'archive_profile': {'leg_sites': ['gesetze.li', 'llv.li'],
                            'leg_keywords': 'Gesetz OR Verordnung LGBl Lilex',
                            'case_sites': ['gerichtsentscheide.li', 'gerichte.li', 'stgh.li'],
                            'case_keywords': 'Urteil OR Beschluss LES OGH StGH VGH',
                            'tier_keywords': {'first_instance': 'Fürstliches Landgericht Vaduz Urteil '
                                                                'Beschluss',
                                              'appellate_regional': 'Fürstliches Obergericht Urteil '
                                                                    'Beschluss',
                                              'supreme_constitutional': 'Fürstlicher Oberster Gerichtshof '
                                                                        'OGH OR Staatsgerichtshof StGH OR '
                                                                        'VGH Liechtenstein'},
                            'sub_court_names': {}}},
 'ch': {'code': 'ch',
        'repo': 'ch-legal-mcp',
        'name': 'Switzerland',
        'group': 'EFTA',
        'citation_example': 'BGE 149 III 12 or SR 220 (OR/CO)',
        'leg_name': 'Fedlex - Swiss Federal Legislation API (fedlex.admin.ch)',
        'leg_url': 'https://fedlex.data.admin.ch/sparqlendpoint',
        'case_name': 'Entscheidsuche.ch Official MCP & Search Engine (mcp.entscheidsuche.ch / '
                     'entscheidsuche.ch) & Bundesgericht (bger.ch)',
        'case_url': 'https://entscheidsuche.ch',
        'courts': ['BGer / TF (Federal Supreme Court)',
                   'BVGer (Federal Administrative Court)',
                   'BStGer',
                   'Cantonal Courts (26 Cantons)'],
        'api_mode': 'ch_native',
        'code_upper': 'CH',
        'leg_human_url': 'https://www.fedlex.admin.ch',
        'case_human_url': 'https://entscheidsuche.ch',
        'court_hierarchy': {'tier_1_first_instance': 'Bezirksgerichte / Tribunaux de district / Preture & '
                                                     'First-Instance Administrative Authorities across 26 '
                                                     'Cantons',
                            'tier_2_appellate_regional': '26 Cantonal Supreme & Appellate Courts '
                                                         '(Obergerichte / Kantonsgerichte / Tribunaux '
                                                         'cantonaux) & Federal Courts (BVGer, BStGer, '
                                                         'BPatGer)',
                            'tier_3_supreme_constitutional': 'Schweizerisches Bundesgericht / Tribunal '
                                                             'fédéral / Tribunale federale (BGer / TF — '
                                                             'bger.ch)',
                            'tiered_database_name': 'Entscheidsuche.ch Unified Federal & 26-Canton Case Law '
                                                    'Aggregator + BGer Eurospider',
                            'tiered_database_url': 'https://entscheidsuche.ch',
                            'sub_portals': {'entscheidsuche_26_cantons': 'https://entscheidsuche.ch',
                                            'bundesgericht_bger': 'https://www.bger.ch',
                                            'bvger_admin': 'https://www.bvger.ch'}},
        'archive_profile': {'leg_sites': ['fedlex.admin.ch', 'admin.ch'],
                            'leg_keywords': 'Bundesgesetz OR Verordnung OR Loi fédérale OR SR',
                            'case_sites': ['bger.ch', 'entscheidsuche.ch', 'bvger.ch', 'bstger.ch'],
                            'case_keywords': 'Urteil OR Arrêt OR Sentenza BGE ATF',
                            'tier_keywords': {'first_instance': 'Bezirksgericht OR Tribunal de première '
                                                                'instance Urteil Arrêt',
                                              'appellate_regional': 'Obergericht OR Kantonsgericht OR '
                                                                    'Tribunal cantonal OR BVGer Urteil Arrêt',
                                              'supreme_constitutional': 'Bundesgericht OR Tribunal fédéral '
                                                                        'BGE ATF Urteil'},
                            'sub_court_names': {}}},
 'ba': {'code': 'ba',
        'repo': 'ba-legal-mcp',
        'name': 'Bosnia and Herzegovina',
        'group': 'Western Balkans',
        'citation_example': 'AP-123/23, 65 0 P 123456 23 Pž or Službeni glasnik BiH br. 10/24',
        'leg_name': 'Official Gazette of BiH (sluzbenilist.ba), Službene novine FBiH & Službeni glasnik RS',
        'leg_url': 'http://www.sluzbenilist.ba',
        'case_name': 'VSTV BiH Central Case Law Database (sudskapraksa.pravosudje.ba), 10 Cantonal Courts in '
                     'FBiH (katsud-*.pravosudje.ba), 6 District Courts in RS (okruznisud-*.pravosudje.ba), '
                     'Vrhovni sud FBiH/RS, Sud BiH & Ustavni sud BiH',
        'case_url': 'https://sudskapraksa.pravosudje.ba',
        'courts': ['Ustavni sud BiH & Sud Bosne i Hercegovine',
                   'Vrhovni sud FBiH & Vrhovni sud RS',
                   '10 Kantonalnih sudova u FBiH (Sarajevo, Tuzla, Mostar, Zenica, Bihać, Novi Travnik, '
                   'Odžak, Goražde, Široki Brijeg, Livno)',
                   '6 Okružnih sudova u RS (Banja Luka, Bijeljina, Doboj, Istočno Sarajevo, Prijedor, '
                   'Trebinje) & Apelacioni sud Brčko',
                   'Općinski sudovi u FBiH & Osnovni sudovi u RS'],
        'api_mode': 'balkans_native',
        'code_upper': 'BA',
        'leg_human_url': 'http://www.sluzbenilist.ba',
        'case_human_url': 'https://sudskapraksa.pravosudje.ba',
        'court_hierarchy': {'tier_1_first_instance': 'Općinski sudovi u FBiH (28 Municipal Courts), Osnovni '
                                                     'sudovi u RS (19 Basic Courts), Okružni privredni '
                                                     'sudovi u RS & Osnovni sud Brčko distrikta BiH',
                            'tier_2_appellate_regional': '10 Kantonalnih sudova u FBiH (1. Unsko-sanski '
                                                         'kanton — Kantonalni sud u Bihaću, 2. Posavski '
                                                         'kanton — Kantonalni sud u Odžaku, 3. Tuzlanski '
                                                         'kanton — Kantonalni sud u Tuzli, 4. '
                                                         'Zeničko-dobojski kanton — Kantonalni sud u Zenici, '
                                                         '5. Bosansko-podrinjski kanton — Kantonalni sud u '
                                                         'Goraždu, 6. Srednjobosanski kanton — Kantonalni '
                                                         'sud u Novom Travniku, 7. Hercegovačko-neretvanski '
                                                         'kanton — Kantonalni sud u Mostaru, 8. '
                                                         'Zapadnohercegovački kanton — Kantonalni sud u '
                                                         'Širokom Brijegu, 9. Kanton Sarajevo — Kantonalni '
                                                         'sud u Sarajevu, 10. Kanton 10 — Kantonalni sud u '
                                                         'Livnu), 6 Okružnih sudova u RS (Banja Luka, '
                                                         'Bijeljina, Doboj, Istočno Sarajevo, Prijedor, '
                                                         'Trebinje), Viši privredni sud u Banjoj Luci & '
                                                         'Apelacioni sud Brčko distrikta BiH',
                            'tier_3_supreme_constitutional': 'Ustavni sud BiH, Sud Bosne i Hercegovine '
                                                             '(State Court Appellate & Trial Divisions), '
                                                             'Vrhovni sud Federacije BiH & Vrhovni sud '
                                                             'Republike Srpske',
                            'tiered_database_name': 'VSTV BiH Centralna Baza Sudskih Odluka '
                                                    '(sudskapraksa.pravosudje.ba / pravosudje.ba/csd) & '
                                                    'Kantonalni/Okružni Sudski Portali',
                            'tiered_database_url': 'https://sudskapraksa.pravosudje.ba',
                            'sub_portals': {'central_csd': 'https://sudskapraksa.pravosudje.ba',
                                            'kantonalni_sud_sarajevo_ks': 'https://katsud-sarajevo.pravosudje.ba',
                                            'kantonalni_sud_tuzla_tk': 'https://katsud-tuzla.pravosudje.ba',
                                            'kantonalni_sud_mostar_hnk': 'https://katsud-mostar.pravosudje.ba',
                                            'kantonalni_sud_zenica_zdk': 'https://katsud-zenica.pravosudje.ba',
                                            'kantonalni_sud_bihac_usk': 'https://katsud-bihac.pravosudje.ba',
                                            'kantonalni_sud_novi_travnik_sbk': 'https://katsud-novitravnik.pravosudje.ba',
                                            'kantonalni_sud_odzak_posavski_kanton': 'https://katsud-odzak.pravosudje.ba',
                                            'kantonalni_sud_gorazde_bpk': 'https://katsud-gorazde.pravosudje.ba',
                                            'kantonalni_sud_siroki_brijeg_zhk': 'https://katsud-sirokibrijeg.pravosudje.ba',
                                            'kantonalni_sud_livno_kanton_10': 'https://katsud-livno.pravosudje.ba',
                                            'okruzni_sud_banja_luka': 'https://okruznisud-banjaluka.pravosudje.ba',
                                            'okruzni_sud_bijeljina': 'https://okruznisud-bijeljina.pravosudje.ba',
                                            'okruzni_sud_doboj': 'https://okruznisud-doboj.pravosudje.ba',
                                            'okruzni_sud_istocno_sarajevo': 'https://okruznisud-istocnosarajevo.pravosudje.ba',
                                            'okruzni_sud_prijedor': 'https://okruznisud-prijedor.pravosudje.ba',
                                            'okruzni_sud_trebinje': 'https://okruznisud-trebinje.pravosudje.ba',
                                            'apelacioni_sud_brcko': 'https://apsud-brcko.pravosudje.ba',
                                            'vrhovni_sud_fbih': 'https://vsud-fbih.pravosudje.ba',
                                            'vrhovni_sud_rs': 'https://vsud-rs.pravosudje.ba',
                                            'sud_bih': 'https://www.sudbih.gov.ba',
                                            'ustavni_sud_bih': 'https://www.ustavnisud.ba'}},
        'archive_profile': {'leg_sites': ['sluzbenilist.ba',
                                          'paragraf.ba',
                                          'advokat-prnjavorac.com',
                                          'pravosudje.ba'],
                            'leg_keywords': 'Zakon OR Službeni glasnik BiH OR FBiH OR RS',
                            'case_sites': ['pravosudje.ba',
                                           'ustavnisud.ba',
                                           'sudbih.gov.ba',
                                           'advokat-prnjavorac.com',
                                           'paragraf.ba'],
                            'case_keywords': 'presuda OR odluka OR sudska praksa BiH',
                            'tier_keywords': {'first_instance': 'Općinski sud OR Osnovni sud presuda',
                                              'appellate_regional': 'Kantonalni sud OR Okružni sud presuda '
                                                                    'odluka',
                                              'supreme_constitutional': 'Vrhovni sud FBiH OR Vrhovni sud RS '
                                                                        'OR Ustavni sud BiH OR Sud BiH '
                                                                        'presuda'},
                            'sub_court_names': {'kantonalni_sud_sarajevo_ks': 'Kantonalni sud u Sarajevu',
                                                'kantonalni_sud_tuzla_tk': 'Kantonalni sud u Tuzli',
                                                'kantonalni_sud_mostar_hnk': 'Kantonalni sud u Mostaru',
                                                'kantonalni_sud_zenica_zdk': 'Kantonalni sud u Zenici',
                                                'kantonalni_sud_bihac_usk': 'Kantonalni sud u Bihaću',
                                                'kantonalni_sud_novi_travnik_sbk': 'Kantonalni sud u Novom '
                                                                                   'Travniku',
                                                'kantonalni_sud_odzak_posavski_kanton': 'Kantonalni sud u '
                                                                                        'Odžaku',
                                                'kantonalni_sud_gorazde_bpk': 'Kantonalni sud u Goraždu',
                                                'kantonalni_sud_siroki_brijeg_zhk': 'Kantonalni sud u '
                                                                                    'Širokom Brijegu',
                                                'kantonalni_sud_livno_kanton_10': 'Kantonalni sud u Livnu',
                                                'okruzni_sud_banja_luka': 'Okružni sud u Banjoj Luci',
                                                'okruzni_sud_bijeljina': 'Okružni sud u Bijeljini',
                                                'okruzni_sud_doboj': 'Okružni sud u Doboju',
                                                'okruzni_sud_istocno_sarajevo': 'Okružni sud u Istočnom '
                                                                                'Sarajevu',
                                                'okruzni_sud_prijedor': 'Okružni sud u Prijedoru',
                                                'okruzni_sud_trebinje': 'Okružni sud u Trebinju',
                                                'apelacioni_sud_brcko': 'Apelacioni sud Brčko distrikta',
                                                'vrhovni_sud_fbih': 'Vrhovni sud Federacije BiH',
                                                'vrhovni_sud_rs': 'Vrhovni sud Republike Srpske',
                                                'sud_bih': 'Sud Bosne i Hercegovine',
                                                'ustavni_sud_bih': 'Ustavni sud Bosne i Hercegovine'}}},
 'rs': {'code': 'rs',
        'repo': 'rs-legal-mcp',
        'name': 'Serbia',
        'group': 'Western Balkans',
        'citation_example': 'Rev 1234/2023 or Službeni glasnik RS br. 12/2024',
        'leg_name': 'Pravno-informacioni sistem Republike Srbije (pravno-informacioni-sistem.rs)',
        'leg_url': 'https://www.pravno-informacioni-sistem.rs',
        'case_name': 'Vrhovni sud Srbije (vrhovni.sud.rs), Ustavni sud (ustavni.sud.rs), PIS Sudska praksa & '
                     'ECHR',
        'case_url': 'https://www.vrhovni.sud.rs',
        'courts': ['Vrhovni sud Republike Srbije (Supreme Court)',
                   'Ustavni sud Srbije (Constitutional Court)',
                   'Apelacioni sudovi',
                   'Upravni sud'],
        'api_mode': 'balkans_native',
        'code_upper': 'RS',
        'leg_human_url': 'https://www.pravno-informacioni-sistem.rs',
        'case_human_url': 'https://www.pravno-informacioni-sistem.rs/SlGlasnikPortal/sudska-praksa',
        'court_hierarchy': {'tier_1_first_instance': 'Osnovni sudovi (66 Basic Courts), Viši sudovi (25 '
                                                     'Higher Courts in first-instance jurisdiction), '
                                                     'Privredni sudovi (16 Commercial Courts) & Prekršajni '
                                                     'sudovi',
                            'tier_2_appellate_regional': '4 Apelaciona suda (Beograd, Novi Sad, Niš, '
                                                         'Kragujevac), Viši sudovi (appellate jurisdiction), '
                                                         'Privredni apelacioni sud & Upravni sud Republike '
                                                         'Srbije',
                            'tier_3_supreme_constitutional': 'Vrhovni sud Republike Srbije (vrhovni.sud.rs) '
                                                             '& Ustavni sud Republike Srbije '
                                                             '(ustavni.sud.rs)',
                            'tiered_database_name': 'Pravno-informacioni sistem RS - Baza sudske prakse '
                                                    '(pravno-informacioni-sistem.rs) & Portali Apelacionih '
                                                    'Sudova',
                            'tiered_database_url': 'https://www.pravno-informacioni-sistem.rs/SlGlasnikPortal/sudska-praksa',
                            'sub_portals': {'pis_sudska_praksa': 'https://www.pravno-informacioni-sistem.rs/SlGlasnikPortal/sudska-praksa',
                                            'apelacioni_beograd': 'http://www.bg.ap.sud.rs',
                                            'apelacioni_novi_sad': 'https://www.ns.ap.sud.rs',
                                            'apelacioni_nis': 'http://www.ni.ap.sud.rs',
                                            'apelacioni_kragujevac': 'http://www.kg.ap.sud.rs',
                                            'privredni_apelacioni': 'https://www.pa.sud.rs',
                                            'upravni_sud': 'http://www.up.sud.rs',
                                            'vrhovni_sud': 'https://www.vrhovni.sud.rs'}},
        'archive_profile': {'leg_sites': ['pravno-informacioni-sistem.rs', 'parlament.gov.rs', 'paragraf.rs'],
                            'leg_keywords': 'Zakon OR Uredba OR Službeni glasnik RS',
                            'case_sites': ['vrh.sud.rs',
                                           'vrhovni.sud.rs',
                                           'sudskapraksa.sud.rs',
                                           'ustavni.sud.rs',
                                           'pravno-informacioni-sistem.rs',
                                           'paragraf.rs',
                                           'bg.ap.sud.rs',
                                           'ns.ap.sud.rs'],
                            'case_keywords': 'presuda OR rešenje sudska praksa Srbija',
                            'tier_keywords': {'first_instance': 'Osnovni sud OR Viši sud OR Privredni sud '
                                                                'presuda',
                                              'appellate_regional': 'Apelacioni sud OR Upravni sud presuda',
                                              'supreme_constitutional': 'Vrhovni sud OR Vrhovni kasacioni '
                                                                        'sud OR Ustavni sud Srbije presuda'},
                            'sub_court_names': {'apelacioni_beograd': 'Apelacioni sud u Beogradu',
                                                'apelacioni_novi_sad': 'Apelacioni sud u Novom Sadu',
                                                'apelacioni_nis': 'Apelacioni sud u Nišu',
                                                'apelacioni_kragujevac': 'Apelacioni sud u Kragujevcu',
                                                'privredni_apelacioni': 'Privredni apelacioni sud',
                                                'upravni_sud': 'Upravni sud Srbije',
                                                'vrhovni_sud': 'Vrhovni sud Srbije'}}},
 'me': {'code': 'me',
        'repo': 'me-legal-mcp',
        'name': 'Montenegro',
        'group': 'Western Balkans',
        'citation_example': 'Rev.br. 123/24 or Službeni list CG br. 15/2024',
        'leg_name': 'Službeni list Crne Gore (sluzbenilist.me) & Gov.me Legislation',
        'leg_url': 'https://www.sluzbenilist.me',
        'case_name': 'Sudovi Crne Gore - Sudska praksa (sudovi.me), Vrhovni sud CG & Ustavni sud '
                     '(ustavnisud.me)',
        'case_url': 'https://sudovi.me',
        'courts': ['Vrhovni sud Crne Gore (Supreme Court)',
                   'Ustavni sud Crne Gore (Constitutional Court)',
                   'Apelacioni sud CG',
                   'Upravni sud CG'],
        'api_mode': 'balkans_native',
        'code_upper': 'ME',
        'leg_human_url': 'https://www.sluzbenilist.me',
        'case_human_url': 'https://sudovi.me/odluke-sudova',
        'court_hierarchy': {'tier_1_first_instance': 'Osnovni sudovi (15 Basic Courts across Montenegro), '
                                                     'Privredni sud Crne Gore & Sudovi za prekršaje',
                            'tier_2_appellate_regional': 'Viši sud u Podgorici, Viši sud u Bijelom Polju, '
                                                         'Apelacioni sud Crne Gore & Upravni sud Crne Gore',
                            'tier_3_supreme_constitutional': 'Vrhovni sud Crne Gore & Ustavni sud Crne Gore',
                            'tiered_database_name': 'Centralni portal Sudovi Crne Gore - Odluke svih sudova '
                                                    '(sudovi.me)',
                            'tiered_database_url': 'https://sudovi.me/odluke-sudova',
                            'sub_portals': {'central_odluke': 'https://sudovi.me/odluke-sudova',
                                            'vrhovni_sud': 'https://sudovi.me/vrhs',
                                            'apelacioni_sud': 'https://sudovi.me/as',
                                            'visi_podgorica': 'https://sudovi.me/vspg',
                                            'visi_bijelo_polje': 'https://sudovi.me/vsbp',
                                            'privredni_sud': 'https://sudovi.me/pscg',
                                            'upravni_sud': 'https://sudovi.me/uscg'}},
        'archive_profile': {'leg_sites': ['sluzbenilist.me', 'gov.me', 'skupstina.me', 'paragraf.me'],
                            'leg_keywords': 'Zakon OR Službeni list Crne Gore',
                            'case_sites': ['sudovi.me', 'ustavnisud.me', 'gov.me', 'paragraf.me'],
                            'case_keywords': 'presuda OR odluka sudovi Crne Gore',
                            'tier_keywords': {'first_instance': 'Osnovni sud OR Privredni sud Crne Gore '
                                                                'presuda',
                                              'appellate_regional': 'Viši sud u Podgorici OR Viši sud u '
                                                                    'Bijelom Polju OR Apelacioni sud Crne '
                                                                    'Gore presuda',
                                              'supreme_constitutional': 'Vrhovni sud Crne Gore OR Ustavni '
                                                                        'sud Crne Gore presuda'},
                            'sub_court_names': {'visi_sud_podgorica': 'Viši sud u Podgorici',
                                                'visi_sud_bijelo_polje': 'Viši sud u Bijelom Polju',
                                                'apelacioni_sud_cg': 'Apelacioni sud Crne Gore',
                                                'upravni_sud_cg': 'Upravni sud Crne Gore',
                                                'vrhovni_sud_cg': 'Vrhovni sud Crne Gore'}}},
 'mk': {'code': 'mk',
        'repo': 'mk-legal-mcp',
        'name': 'North Macedonia',
        'group': 'Western Balkans',
        'citation_example': 'Рев1.бр.123/2023 or Службен весник на РСМ бр. 20/24',
        'leg_name': 'Služben vesnik na RSM (slvesnik.com.mk) & Akademika / Pravda Legislation',
        'leg_url': 'https://www.slvesnik.com.mk',
        'case_name': 'Sud.mk National Court Decisions Portal (sud.mk), Vrhoven sud (vsrm.mk) & Ustaven sud '
                     '(ustavensud.mk)',
        'case_url': 'http://www.sud.mk',
        'courts': ['Врховен суд на РСМ (Supreme Court)',
                   'Уставен суд на РСМ (Constitutional Court)',
                   'Апелациони судови',
                   'Управен суд'],
        'api_mode': 'balkans_native',
        'code_upper': 'MK',
        'leg_human_url': 'https://www.slvesnik.com.mk',
        'case_human_url': 'http://www.sud.mk',
        'court_hierarchy': {'tier_1_first_instance': 'Osnovni sudovi (27 Basic Courts including Osnoven '
                                                     'građanski sud Skopje & Osnoven krivičen sud Skopje)',
                            'tier_2_appellate_regional': '4 Apelacioni sudovi (Skopje, Bitola, Gostivar, '
                                                         'Štip), Upravni sud & Viš upraven sud',
                            'tier_3_supreme_constitutional': 'Vrhoven sud na Republika Severna Makedonija '
                                                             '(vsrm.mk) & Ustaven sud na RSM (ustavensud.mk)',
                            'tiered_database_name': 'Nacionalen portal na sudski odluki - Sud.mk (All Basic, '
                                                    'Appellate, Administrative & Supreme Courts)',
                            'tiered_database_url': 'http://www.sud.mk',
                            'sub_portals': {'sud_mk_all_tiers': 'http://www.sud.mk',
                                            'vrhoven_sud': 'http://www.vsrm.mk',
                                            'apelacionen_skopje': 'http://www.asskopje.mk',
                                            'apelacionen_bitola': 'http://www.asbitola.mk',
                                            'apelacionen_stip': 'http://www.asstip.mk',
                                            'apelacionen_gostivar': 'http://www.asgostivar.mk'}},
        'archive_profile': {'leg_sites': ['slvesnik.com.mk',
                                          'pravo.org.mk',
                                          'akademika.com.mk',
                                          'pravda.gov.mk'],
                            'leg_keywords': 'Закон OR Службен весник',
                            'case_sites': ['sud.mk', 'vsrm.mk', 'ustavensud.mk', 'akademika.com.mk'],
                            'case_keywords': 'пресуда OR одлука судска пракса',
                            'tier_keywords': {'first_instance': 'Основен суд пресуда',
                                              'appellate_regional': 'Апелационен суд OR Управен суд пресуда',
                                              'supreme_constitutional': 'Врховен суд OR Уставен суд пресуда'},
                            'sub_court_names': {'apelacionen_skopje': 'Апелационен суд Скопје',
                                                'apelacionen_bitola': 'Апелационен суд Битола',
                                                'apelacionen_stip': 'Апелационен суд Штип',
                                                'apelacionen_gostivar': 'Апелационен суд Гостивар',
                                                'upraven_sud_mk': 'Управен суд',
                                                'vis_upraven_sud_mk': 'Виш управен суд',
                                                'vrhoven_sud_mk': 'Врховен суд на Република Северна '
                                                                  'Македонија'}}},
 'xk': {'code': 'xk',
        'repo': 'xk-legal-mcp',
        'name': 'Kosovo',
        'group': 'Western Balkans',
        'citation_example': 'AGJ 123/2024 or Ligji Nr. 08/L-123',
        'leg_name': 'Gazeta Zyrtare e Republikës së Kosovës (gzk.rks-gov.net Official Gazette)',
        'leg_url': 'https://gzk.rks-gov.net',
        'case_name': 'Gjykata Supreme e Kosovës (supreme.gjyqesori-rks.org) & Gjykata Kushtetuese '
                     '(gjk-ks.org)',
        'case_url': 'https://supreme.gjyqesori-rks.org',
        'courts': ['Gjykata Supreme e Kosovës (Supreme Court)',
                   'Gjykata Kushtetuese (Constitutional Court)',
                   'Gjykata e Apelit',
                   'Gjykata Komerciale'],
        'api_mode': 'xk_native',
        'code_upper': 'XK',
        'leg_human_url': 'https://gzk.rks-gov.net',
        'case_human_url': 'https://www.gjyqesori-rks.org/aktgjykimet/',
        'court_hierarchy': {'tier_1_first_instance': '7 Gjykatat Themelore (Basic Courts: Prishtinë, '
                                                     'Prizren, Pejë, Gjilan, Gjakovë, Mitrovicë, Ferizaj) & '
                                                     'Gjykata Komerciale (First Instance Chambers)',
                            'tier_2_appellate_regional': 'Gjykata e Apelit e Kosovës (Court of Appeals in '
                                                         'Prishtinë) & Gjykata Komerciale (Second Instance '
                                                         'Chambers)',
                            'tier_3_supreme_constitutional': 'Gjykata Supreme e Kosovës '
                                                             '(supreme.gjyqesori-rks.org) & Gjykata '
                                                             'Kushtetuese (gjk-ks.org)',
                            'tiered_database_name': 'Këshilli Gjyqësor i Kosovës - Regjistri i Vendimeve '
                                                    'Gjyqësore (gjyqesori-rks.org)',
                            'tiered_database_url': 'https://www.gjyqesori-rks.org/aktgjykimet/',
                            'sub_portals': {'kgjk_all_decisions': 'https://www.gjyqesori-rks.org/aktgjykimet/',
                                            'gjykata_supreme': 'https://supreme.gjyqesori-rks.org',
                                            'gjykata_apelit': 'https://apeli.gjyqesori-rks.org',
                                            'gjykata_komerciale': 'https://komerciale.gjyqesori-rks.org',
                                            'themelore_prishtine': 'https://prishtine.gjyqesori-rks.org'}},
        'archive_profile': {'leg_sites': ['gzk.rks-gov.net', 'kuvendikosoves.org', 'rks-gov.net'],
                            'leg_keywords': 'Ligji OR Gazeta Zyrtare e Republikës së Kosovës',
                            'case_sites': ['gjk-ks.org', 'gjyqesori-rks.org', 'rks-gov.net'],
                            'case_keywords': 'Aktgjykim OR Vendim Gjykata Kosovë',
                            'tier_keywords': {'first_instance': 'Gjykata Themelore OR Gjykata Komerciale '
                                                                'Aktgjykim',
                                              'appellate_regional': 'Gjykata e Apelit Aktgjykim Kosovë',
                                              'supreme_constitutional': 'Gjykata Supreme OR Gjykata '
                                                                        'Kushtetuese Aktgjykim Kosovë'},
                            'sub_court_names': {'gjykata_supreme': 'Gjykata Supreme e Kosovës',
                                                'gjykata_apelit': 'Gjykata e Apelit e Kosovës',
                                                'gjykata_komerciale': 'Gjykata Komerciale e Kosovës',
                                                'themelore_prishtine': 'Gjykata Themelore në Prishtinë'}}},
 'al': {'code': 'al',
        'repo': 'al-legal-mcp',
        'name': 'Albania',
        'group': 'Western Balkans',
        'citation_example': 'Vendimi Nr. 123/2024 or Fletorja Zyrtare Nr. 15/2024',
        'leg_name': 'Qendra e Botimeve Zyrtare - QBZ (qbz.gov.al Official Publications Center)',
        'leg_url': 'https://qbz.gov.al',
        'case_name': 'Gjykata e Lartë e Republikës së Shqipërisë (gjykataelarte.gov.al) & Gjykata '
                     'Kushtetuese (gjk.gov.al)',
        'case_url': 'https://www.gjykataelarte.gov.al',
        'courts': ['Gjykata e Lartë (High / Supreme Court)',
                   'Gjykata Kushtetuese (Constitutional Court)',
                   'Gjykata e Apelit të Juridiksionit të Përgjithshëm'],
        'api_mode': 'balkans_native',
        'code_upper': 'AL',
        'leg_human_url': 'https://qbz.gov.al',
        'case_human_url': 'https://gjykatat.gov.al',
        'court_hierarchy': {'tier_1_first_instance': 'Gjykatat e Shkallës së Parë të Juridiksionit të '
                                                     'Përgjithshëm (13 District First Instance Courts), '
                                                     'Gjykatat Administrative të Shkallës së Parë & GJKKO',
                            'tier_2_appellate_regional': 'Gjykata e Apelit të Juridiksionit të Përgjithshëm '
                                                         '(Tiranë), Gjykata Administrative e Apelit & '
                                                         'Gjykata e Posaçme e Apelit',
                            'tier_3_supreme_constitutional': 'Gjykata e Lartë e Republikës së Shqipërisë '
                                                             '(gjykataelarte.gov.al) & Gjykata Kushtetuese '
                                                             '(gjk.gov.al)',
                            'tiered_database_name': 'Portali Gjyqësor Kombëtar Gjykatat.gov.al & Gjykata e '
                                                    'Lartë Unifying Decisions',
                            'tiered_database_url': 'https://gjykatat.gov.al',
                            'sub_portals': {'gjykatat_portal': 'https://gjykatat.gov.al',
                                            'gjykata_e_larte': 'https://www.gjykataelarte.gov.al',
                                            'gjykata_kushtetuese': 'https://www.gjk.gov.al'}},
        'archive_profile': {'leg_sites': ['qbz.gov.al', 'parlament.al', 'drejtesia.gov.al'],
                            'leg_keywords': 'Ligj OR Vendim Fletorja Zyrtare',
                            'case_sites': ['gjykataelarte.gov.al', 'gjk.gov.al', 'gjykatat.gov.al'],
                            'case_keywords': 'Vendim Gjykata e Lartë OR Gjykata e Apelit',
                            'tier_keywords': {'first_instance': 'Gjykata e Shkallës së Parë vendim',
                                              'appellate_regional': 'Gjykata e Apelit vendim',
                                              'supreme_constitutional': 'Gjykata e Lartë OR Gjykata '
                                                                        'Kushtetuese vendim'},
                            'sub_court_names': {'gjykata_apelit_tirane': 'Gjykata e Apelit të Juridiksionit '
                                                                         'të Përgjithshëm Tiranë',
                                                'gjykata_apelit_administrativ': 'Gjykata Administrative e '
                                                                                'Apelit',
                                                'gjykata_larte': 'Gjykata e Lartë e Republikës së Shqipërisë',
                                                'gjykata_kushtetuese_al': 'Gjykata Kushtetuese e Republikës '
                                                                          'së Shqipërisë'}}},
 'at': {'code': 'at',
        'repo': 'at-legal-mcp',
        'name': 'Austria',
        'group': 'EU Member State',
        'citation_example': 'ECLI:AT:OGH0002:2024:0010OB00012.24A or BGBl. I Nr. 100/2023',
        'leg_name': 'RIS Open Government Data API (data.bka.gv.at - Bundesrecht & Landesrecht)',
        'leg_url': 'https://data.bka.gv.at/ris/api/v2.6/Bundesrecht',
        'case_name': 'RIS Justiz / VfGH / VwGH / BVwG API (data.bka.gv.at/ris/api/v2.6/Justiz)',
        'case_url': 'https://data.bka.gv.at/ris/api/v2.6/Justiz',
        'courts': ['OGH (Oberster Gerichtshof)',
                   'VfGH (Verfassungsgerichtshof)',
                   'VwGH (Verwaltungsgerichtshof)',
                   'BVwG'],
        'api_mode': 'at_ris_native',
        'code_upper': 'AT',
        'leg_human_url': 'https://www.ris.bka.gv.at',
        'case_human_url': 'https://www.ris.bka.gv.at/Judikatur',
        'court_hierarchy': {'tier_1_first_instance': 'Bezirksgerichte (BG), Landesgerichte (LG), '
                                                     'Handelsgericht Wien & Arbeits- und Sozialgericht Wien',
                            'tier_2_appellate_regional': '4 Oberlandesgerichte (OLG Wien, Graz, Linz, '
                                                         'Innsbruck), 9 Landesverwaltungsgerichte (LVwG), '
                                                         'Bundesverwaltungsgericht (BVwG) & '
                                                         'Bundesfinanzgericht (BFG)',
                            'tier_3_supreme_constitutional': 'Oberster Gerichtshof (OGH), '
                                                             'Verfassungsgerichtshof (VfGH) & '
                                                             'Verwaltungsgerichtshof (VwGH)',
                            'tiered_database_name': 'RIS BKA Judikatur API v2.6 (Justiz, VfGH, VwGH, BVwG, '
                                                    'LVwG, BFG — data.bka.gv.at)',
                            'tiered_database_url': 'https://data.bka.gv.at/ris/api/v2.6/Judikatur',
                            'sub_portals': {'ris_justiz_ogh_olg_lg': 'https://data.bka.gv.at/ris/api/v2.6/Judikatur?Applikation=Justiz',
                                            'ris_vfgh': 'https://data.bka.gv.at/ris/api/v2.6/Judikatur?Applikation=Vfgh',
                                            'ris_vwgh': 'https://data.bka.gv.at/ris/api/v2.6/Judikatur?Applikation=Vwgh',
                                            'ris_bvwg': 'https://data.bka.gv.at/ris/api/v2.6/Judikatur?Applikation=Bvwg',
                                            'ris_lvwg': 'https://data.bka.gv.at/ris/api/v2.6/Judikatur?Applikation=Lvwg'}},
        'archive_profile': {'leg_sites': ['ris.bka.gv.at', 'parlament.gv.at'],
                            'leg_keywords': 'Bundesgesetz OR Verordnung BGBl RIS',
                            'case_sites': ['ris.bka.gv.at', 'ogh.gv.at', 'vfgh.gv.at', 'vwgh.gv.at'],
                            'case_keywords': 'OGH OR VfGH OR VwGH Entscheidung RIS',
                            'tier_keywords': {'first_instance': 'Bezirksgericht OR Landesgericht OR LVwG OR '
                                                                'BVwG Entscheidung',
                                              'appellate_regional': 'Oberlandesgericht OLG Wien Graz Linz '
                                                                    'Innsbruck Urteil Beschluss',
                                              'supreme_constitutional': 'Oberster Gerichtshof OGH OR '
                                                                        'Verfassungsgerichtshof VfGH OR '
                                                                        'Verwaltungsgerichtshof VwGH'},
                            'sub_court_names': {}}},
 'de': {'code': 'de',
        'repo': 'de-legal-mcp',
        'name': 'Germany',
        'group': 'EU Member State',
        'citation_example': 'ECLI:DE:BGH:2024:100124UVIII_ZR_12.23.0 or BGB § 433',
        'leg_name': 'Gesetze im Internet (gesetze-im-internet.de) & Rechtsinformationen des Bundes',
        'leg_url': 'https://www.gesetze-im-internet.de',
        'case_name': 'Rechtsprechung im Internet & OpenLegalData API (de.openlegaldata.io)',
        'case_url': 'https://de.openlegaldata.io/api/cases/',
        'courts': ['BVerfG', 'BGH (Federal Court of Justice)', 'BVerwG', 'BFH', 'BAG', 'BSG', 'OLG / LG'],
        'api_mode': 'de_native',
        'code_upper': 'DE',
        'leg_human_url': 'https://www.gesetze-im-internet.de',
        'case_human_url': 'https://de.openlegaldata.io',
        'court_hierarchy': {'tier_1_first_instance': 'Amtsgerichte (AG), Landgerichte (LG), '
                                                     'Verwaltungsgerichte (VG), Arbeitsgerichte (ArbG), '
                                                     'Sozialgerichte (SG) & Finanzgerichte (FG)',
                            'tier_2_appellate_regional': '24 Oberlandesgerichte (OLG / KG Berlin), '
                                                         'Oberverwaltungsgerichte (OVG / VGH), '
                                                         'Landesarbeitsgerichte (LAG) & Landessozialgerichte '
                                                         '(LSG) across 16 Bundesländer',
                            'tier_3_supreme_constitutional': 'Bundesverfassungsgericht (BVerfG), '
                                                             'Bundesgerichtshof (BGH), '
                                                             'Bundesverwaltungsgericht (BVerwG), '
                                                             'Bundesfinanzhof (BFH), Bundesarbeitsgericht '
                                                             '(BAG) & Bundessozialgericht (BSG)',
                            'tiered_database_name': 'OpenLegalData.io (AG/LG/OLG/Federal) & Rechtsprechung '
                                                    'im Internet + 16 Landesrechtsprechungsdatenbanken',
                            'tiered_database_url': 'https://de.openlegaldata.io/api/cases/',
                            'sub_portals': {'openlegaldata_all_tiers': 'https://de.openlegaldata.io/api/cases/',
                                            'rechtsprechung_bund': 'https://www.rechtsprechung-im-internet.de'}},
        'archive_profile': {'leg_sites': ['gesetze-im-internet.de', 'recht.bund.de', 'buzer.de'],
                            'leg_keywords': 'Gesetz OR Verordnung Paragraf',
                            'case_sites': ['rechtsprechung-im-internet.de',
                                           'bundesgerichtshof.de',
                                           'bundesverfassungsgericht.de',
                                           'openjur.de',
                                           'de.openlegaldata.io'],
                            'case_keywords': 'Urteil OR Beschluss Az ECLI',
                            'tier_keywords': {'first_instance': 'Amtsgericht OR Landgericht OR '
                                                                'Verwaltungsgericht Urteil Beschluss',
                                              'appellate_regional': 'Oberlandesgericht OLG OR '
                                                                    'Oberverwaltungsgericht OVG OR '
                                                                    'Landesarbeitsgericht LAG Urteil',
                                              'supreme_constitutional': 'Bundesgerichtshof BGH OR '
                                                                        'Bundesverfassungsgericht BVerfG OR '
                                                                        'Bundesverwaltungsgericht BVerwG '
                                                                        'Urteil'},
                            'sub_court_names': {}}},
 'fr': {'code': 'fr',
        'repo': 'fr-legal-mcp',
        'name': 'France',
        'group': 'EU Member State',
        'citation_example': 'ECLI:FR:CCASS:2024:C100123 or Code civil art. 1240',
        'leg_name': 'Légifrance (legifrance.gouv.fr) & Data.gouv.fr LEGI',
        'leg_url': 'https://www.legifrance.gouv.fr',
        'case_name': "Judilibre (Cour de cassation) & ArianeWeb (Conseil d'État)",
        'case_url': 'https://www.courdecassation.fr',
        'courts': ['Cour de cassation', "Conseil d'État", 'Conseil constitutionnel', "Cours d'appel"],
        'api_mode': 'eu_member_native',
        'code_upper': 'FR',
        'leg_human_url': 'https://www.legifrance.gouv.fr',
        'case_human_url': 'https://www.courdecassation.fr/recherche-judilibre',
        'court_hierarchy': {'tier_1_first_instance': 'Tribunaux judiciaires (TJ), Tribunaux de commerce, '
                                                     "Conseils de prud'hommes & Tribunaux administratifs "
                                                     '(TA)',
                            'tier_2_appellate_regional': "36 Cours d'appel (CA — Open Data Judilibre CA) & 9 "
                                                         "Cours administratives d'appel (CAA)",
                            'tier_3_supreme_constitutional': "Cour de cassation, Conseil d'État & Conseil "
                                                             'constitutionnel',
                            'tiered_database_name': "Judilibre API (Cour de cassation, 36 Cours d'appel & "
                                                    'Tribunaux judiciaires) + ArianeWeb (TA/CAA/CE)',
                            'tiered_database_url': 'https://www.courdecassation.fr/recherche-judilibre',
                            'sub_portals': {'judilibre_cassation_et_ca': 'https://www.courdecassation.fr/recherche-judilibre',
                                            'arianeweb_ce_caa_ta': 'https://www.conseil-etat.fr/arianeweb/',
                                            'conseil_constitutionnel': 'https://www.conseil-constitutionnel.fr'}},
        'archive_profile': {'leg_sites': ['legifrance.gouv.fr', 'assemblee-nationale.fr', 'senat.fr'],
                            'leg_keywords': 'Loi OR Code OR Décret Légifrance',
                            'case_sites': ['courdecassation.fr',
                                           'conseil-etat.fr',
                                           'conseil-constitutionnel.fr',
                                           'legifrance.gouv.fr'],
                            'case_keywords': 'Arrêt OR Décision jurisprudence',
                            'tier_keywords': {'first_instance': 'Tribunal judiciaire OR Tribunal '
                                                                'administratif jugement',
                                              'appellate_regional': "Cour d'appel OR Cour administrative "
                                                                    "d'appel arrêt",
                                              'supreme_constitutional': "Cour de cassation OR Conseil d'État "
                                                                        'OR Conseil constitutionnel arrêt '
                                                                        'décision'},
                            'sub_court_names': {}}},
 'nl': {'code': 'nl',
        'repo': 'nl-legal-mcp',
        'name': 'Netherlands',
        'group': 'EU Member State',
        'citation_example': 'ECLI:NL:HR:2024:100 or BW Boek 6 Art. 162',
        'leg_name': 'Wetten.overheid.nl (KOOP Open Data SRU API)',
        'leg_url': 'https://zoekservice.overheid.nl/sru/Search',
        'case_name': 'Rechtspraak.nl Open Data API (data.rechtspraak.nl)',
        'case_url': 'https://data.rechtspraak.nl/uitspraken/zoeken',
        'courts': ['Hoge Raad (Supreme Court)', 'Raad van State', 'Gerechtshoven', 'Rechtbanken'],
        'api_mode': 'nl_native',
        'code_upper': 'NL',
        'leg_human_url': 'https://wetten.overheid.nl',
        'case_human_url': 'https://uitspraken.rechtspraak.nl',
        'court_hierarchy': {'tier_1_first_instance': '11 Rechtbanken (Amsterdam, Rotterdam, Den Haag, '
                                                     'Midden-Nederland, Oost-Brabant, Gelderland, '
                                                     'Noord-Holland, Noord-Nederland, Overijssel, Limburg, '
                                                     'Zeeland-West-Brabant)',
                            'tier_2_appellate_regional': '4 Gerechtshoven (Amsterdam, Arnhem-Leeuwarden, Den '
                                                         "Haag, 's-Hertogenbosch), Centrale Raad van Beroep "
                                                         '(CRvB) & College van Beroep voor het bedrijfsleven '
                                                         '(CBb)',
                            'tier_3_supreme_constitutional': 'Hoge Raad der Nederlanden (HR) & Afdeling '
                                                             'bestuursrechtspraak van de Raad van State '
                                                             '(RVS)',
                            'tiered_database_name': 'Rechtspraak.nl Open Data API (All 11 Rechtbanken, 4 '
                                                    'Gerechtshoven & Hoge Raad)',
                            'tiered_database_url': 'https://data.rechtspraak.nl/uitspraken/zoeken',
                            'sub_portals': {'rechtspraak_all_tiers': 'https://data.rechtspraak.nl/uitspraken/zoeken'}},
        'archive_profile': {'leg_sites': ['wetten.overheid.nl', 'officielebekendmakingen.nl'],
                            'leg_keywords': 'Wet OR Besluit Staatsblad BWBR',
                            'case_sites': ['uitspraken.rechtspraak.nl',
                                           'rechtspraak.nl',
                                           'hogeraad.nl',
                                           'raadvanstate.nl'],
                            'case_keywords': 'Uitspraak Arrest Vonnis ECLI:NL',
                            'tier_keywords': {'first_instance': 'Rechtbank ECLI:NL:RB uitspraak vonnis',
                                              'appellate_regional': 'Gerechtshof ECLI:NL:GH OR CRvB OR CBb '
                                                                    'arrest uitspraak',
                                              'supreme_constitutional': 'Hoge Raad ECLI:NL:HR OR Raad van '
                                                                        'State ECLI:NL:RVS arrest uitspraak'},
                            'sub_court_names': {}}},
 'pl': {'code': 'pl',
        'repo': 'pl-legal-mcp',
        'name': 'Poland',
        'group': 'EU Member State',
        'citation_example': 'I CSK 123/23 or Dz.U. 2024 poz. 100',
        'leg_name': 'Sejm ELI Official REST API (api.sejm.gov.pl/eli)',
        'leg_url': 'https://api.sejm.gov.pl/eli/acts/search',
        'case_name': 'SAOS Open Case Law REST API (saos.org.pl/api/search/judgments)',
        'case_url': 'https://www.saos.org.pl/api/search/judgments',
        'courts': ['Sąd Najwyższy (Supreme Court)',
                   'Trybunał Konstytucyjny',
                   'NSA (Supreme Administrative Court)',
                   'Common Courts'],
        'api_mode': 'pl_native',
        'code_upper': 'PL',
        'leg_human_url': 'https://isap.sejm.gov.pl',
        'case_human_url': 'https://www.saos.org.pl',
        'court_hierarchy': {'tier_1_first_instance': 'Sądy Rejonowe (318 District Courts), Sądy Okręgowe (47 '
                                                     'Regional Courts in 1st instance) & Wojewódzkie Sądy '
                                                     'Administracyjne (16 WSA)',
                            'tier_2_appellate_regional': '11 Sądów Apelacyjnych (Warszawa, Kraków, Wrocław, '
                                                         'Poznań, Gdańsk, Katowice, Łódź, Lublin, Białystok, '
                                                         'Rzeszów, Szczecin) & Sądy Okręgowe (Appellate '
                                                         'divisions)',
                            'tier_3_supreme_constitutional': 'Sąd Najwyższy (SN), Naczelny Sąd '
                                                             'Administracyjny (NSA) & Trybunał Konstytucyjny '
                                                             '(TK)',
                            'tiered_database_name': 'SAOS Open API & Portal Orzeczeń Sądów Powszechnych '
                                                    '(orzeczenia.ms.gov.pl — Rejonowe, Okręgowe & '
                                                    'Apelacyjne)',
                            'tiered_database_url': 'https://www.saos.org.pl/api/search/judgments',
                            'sub_portals': {'saos_all_tiers': 'https://www.saos.org.pl/api/search/judgments',
                                            'portal_orzeczen_common_courts': 'https://orzeczenia.ms.gov.pl',
                                            'nsa_cbosa_admin_courts': 'https://orzeczenia.nsa.gov.pl'}},
        'archive_profile': {'leg_sites': ['isap.sejm.gov.pl', 'dziennikustaw.gov.pl', 'sejm.gov.pl'],
                            'leg_keywords': 'Ustawa OR Rozporządzenie Dziennik Ustaw',
                            'case_sites': ['saos.org.pl',
                                           'orzeczenia.ms.gov.pl',
                                           'sn.pl',
                                           'nsa.gov.pl',
                                           'trybunal.gov.pl'],
                            'case_keywords': 'Wyrok OR Postanowienie orzecznictwo',
                            'tier_keywords': {'first_instance': 'Sąd Rejonowy OR Sąd Okręgowy OR WSA wyrok',
                                              'appellate_regional': 'Sąd Apelacyjny wyrok postanowienie',
                                              'supreme_constitutional': 'Sąd Najwyższy SN OR Naczelny Sąd '
                                                                        'Administracyjny NSA OR Trybunał '
                                                                        'Konstytucyjny TK wyrok'},
                            'sub_court_names': {}}},
 'es': {'code': 'es',
        'repo': 'es-legal-mcp',
        'name': 'Spain',
        'group': 'EU Member State',
        'citation_example': 'ECLI:ES:TS:2024:150 or BOE-A-2024-1234',
        'leg_name': 'BOE Datos Abiertos REST API (boe.es/datosabiertos)',
        'leg_url': 'https://www.boe.es/datosabiertos/api/legislacion-consolidada',
        'case_name': 'CENDOJ (Poder Judicial) & Tribunal Constitucional / ECLI Spain',
        'case_url': 'https://www.poderjudicial.es/search/indexAN.jsp',
        'courts': ['Tribunal Supremo', 'Tribunal Constitucional', 'Audiencia Nacional', 'TSJ'],
        'api_mode': 'es_native',
        'code_upper': 'ES',
        'leg_human_url': 'https://www.boe.es',
        'case_human_url': 'https://www.poderjudicial.es/search/indexAN.jsp',
        'court_hierarchy': {'tier_1_first_instance': 'Juzgados de Primera Instancia e Instrucción, Juzgados '
                                                     'de lo Mercantil, de lo Penal, de lo Social & de lo '
                                                     'Contencioso-Administrativo',
                            'tier_2_appellate_regional': '50 Audiencias Provinciales, 17 Tribunales '
                                                         'Superiores de Justicia (TSJ of Autonomous '
                                                         'Communities) & Audiencia Nacional (AN)',
                            'tier_3_supreme_constitutional': 'Tribunal Supremo (TS) & Tribunal '
                                                             'Constitucional de España (TC)',
                            'tiered_database_name': 'CENDOJ (Centro de Documentación Judicial — TS, AN, 17 '
                                                    'TSJ, 50 Audiencias Provinciales & Juzgados)',
                            'tiered_database_url': 'https://www.poderjudicial.es/search/indexAN.jsp',
                            'sub_portals': {'cendoj_all_tiers': 'https://www.poderjudicial.es/search/indexAN.jsp',
                                            'tribunal_constitucional': 'https://hj.tribunalconstitucional.es'}},
        'archive_profile': {'leg_sites': ['boe.es', 'congreso.es'],
                            'leg_keywords': 'Ley OR Real Decreto BOE',
                            'case_sites': ['poderjudicial.es', 'tribunalconstitucional.es', 'boe.es'],
                            'case_keywords': 'Sentencia OR Auto jurisprudencia ECLI:ES',
                            'tier_keywords': {'first_instance': 'Juzgado de Primera Instancia OR Juzgado de '
                                                                'lo Mercantil Sentencia',
                                              'appellate_regional': 'Audiencia Provincial OR Tribunal '
                                                                    'Superior de Justicia TSJ OR Audiencia '
                                                                    'Nacional Sentencia',
                                              'supreme_constitutional': 'Tribunal Supremo STS OR Tribunal '
                                                                        'Constitucional STC Sentencia'},
                            'sub_court_names': {}}},
 'se': {'code': 'se',
        'repo': 'se-legal-mcp',
        'name': 'Sweden',
        'group': 'EU Member State',
        'citation_example': 'NJA 2024 s. 10 or SFS 2024:12',
        'leg_name': 'Riksdagen Open Data JSON API (data.riksdagen.se - Svensk författningssamling SFS)',
        'leg_url': 'https://data.riksdagen.se/dokumentlista/',
        'case_name': 'Domstolsverket (domstol.se / Lagrummet Rättsfallsdatabas)',
        'case_url': 'https://rattsinfosok.domstol.se',
        'courts': ['Högsta domstolen (HD)', 'Högsta förvaltningsdomstolen (HFD)', 'Hovrätterna'],
        'api_mode': 'se_native',
        'code_upper': 'SE',
        'leg_human_url': 'https://www.riksdagen.se',
        'case_human_url': 'https://rattspraxis.etjanst.domstol.se',
        'court_hierarchy': {'tier_1_first_instance': '48 Tingsrätter (District Courts), 12 '
                                                     'Förvaltningsrätter (Administrative Courts) & Mark- och '
                                                     'miljödomstolar',
                            'tier_2_appellate_regional': '6 Hovrätter (Svea, Göta, Skåne och Blekinge, '
                                                         'Västra Sverige, Nedre Norrland, Övre Norrland) & 4 '
                                                         'Kammarrätter (Stockholm, Göteborg, Sundsvall, '
                                                         'Jönköping)',
                            'tier_3_supreme_constitutional': 'Högsta domstolen (HD), Högsta '
                                                             'förvaltningsdomstolen (HFD), Arbetsdomstolen & '
                                                             'Mark- och miljööverdomstolen',
                            'tiered_database_name': 'Domstolsverket Vägledande avgöranden '
                                                    '(rattspraxis.etjanst.domstol.se — HD, HFD, Hovrätter & '
                                                    'Kammarrätter)',
                            'tiered_database_url': 'https://rattspraxis.etjanst.domstol.se',
                            'sub_portals': {'rattspraxis_domstol': 'https://rattspraxis.etjanst.domstol.se'}},
        'archive_profile': {'leg_sites': ['riksdagen.se', 'lagrummet.se', 'regeringen.se'],
                            'leg_keywords': 'Lag OR Förordning Svensk författningssamling SFS',
                            'case_sites': ['domstol.se', 'hogstadomstolen.se', 'lagrummet.se'],
                            'case_keywords': 'Dom OR Beslut NJA HFD Hovrätt',
                            'tier_keywords': {'first_instance': 'Tingsrätt OR Förvaltningsrätt dom',
                                              'appellate_regional': 'Hovrätt Svea Göta Skåne OR Kammarrätt '
                                                                    'dom',
                                              'supreme_constitutional': 'Högsta domstolen HD NJA OR Högsta '
                                                                        'förvaltningsdomstolen HFD dom'},
                            'sub_court_names': {}}},
 'fi': {'code': 'fi',
        'repo': 'fi-legal-mcp',
        'name': 'Finland',
        'group': 'EU Member State',
        'citation_example': 'KKO:2024:15 or 731/1999',
        'leg_name': 'Finlex Open Data API (finlex.fi / data.finlex.fi)',
        'leg_url': 'https://www.finlex.fi',
        'case_name': 'Finlex Oikeuskäytäntö (KKO Supreme Court & KHO Supreme Administrative Court)',
        'case_url': 'https://www.finlex.fi/fi/oikeus/',
        'courts': ['Korkein oikeus (KKO)', 'Korkein hallinto-oikeus (KHO)', 'Hovioikeudet'],
        'api_mode': 'eu_member_native',
        'code_upper': 'FI',
        'leg_human_url': 'https://www.finlex.fi',
        'case_human_url': 'https://www.finlex.fi/fi/oikeus/',
        'court_hierarchy': {'tier_1_first_instance': '20 Käräjäoikeudet (District Courts), 6 '
                                                     'Hallinto-oikeudet (Regional Administrative Courts) & '
                                                     'Markkinaoikeus (Market Court)',
                            'tier_2_appellate_regional': '5 Hovioikeudet (Courts of Appeal: Helsinki, Turku, '
                                                         'Vaasa, Itä-Suomi, Rovaniemi) & Vakuutusoikeus',
                            'tier_3_supreme_constitutional': 'Korkein oikeus (KKO — Supreme Court) & Korkein '
                                                             'hallinto-oikeus (KHO — Supreme Administrative '
                                                             'Court)',
                            'tiered_database_name': 'Finlex Oikeuskäytäntö (finlex.fi/fi/oikeus — KKO, KHO, '
                                                    'Hovioikeudet & Hallinto-oikeudet)',
                            'tiered_database_url': 'https://www.finlex.fi/fi/oikeus/',
                            'sub_portals': {'finlex_oikeus': 'https://www.finlex.fi/fi/oikeus/'}},
        'archive_profile': {'leg_sites': ['finlex.fi', 'eduskunta.fi'],
                            'leg_keywords': 'Laki OR Asetus Finlex',
                            'case_sites': ['finlex.fi', 'korkeinoikeus.fi', 'kho.fi', 'oikeus.fi'],
                            'case_keywords': 'KKO OR KHO OR Hovioikeus ratkaisu päätös',
                            'tier_keywords': {'first_instance': 'Käräjäoikeus OR Hallinto-oikeus OR '
                                                                'Markkinaoikeus tuomio päätös',
                                              'appellate_regional': 'Hovioikeus OR Vakuutusoikeus tuomio '
                                                                    'ratkaisu',
                                              'supreme_constitutional': 'Korkein oikeus KKO OR Korkein '
                                                                        'hallinto-oikeus KHO ennakkopäätös'},
                            'sub_court_names': {}}},
 'dk': {'code': 'dk',
        'repo': 'dk-legal-mcp',
        'name': 'Denmark',
        'group': 'EU Member State',
        'citation_example': 'UfR 2024.123 H or LBK nr 100',
        'leg_name': 'Retsinformation Open Data API (retsinformation.dk)',
        'leg_url': 'https://www.retsinformation.dk',
        'case_name': 'Domsdatabasen (domsdatabasen.dk) & Højesteret (domstol.dk)',
        'case_url': 'https://domsdatabasen.dk',
        'courts': ['Højesteret (Supreme Court)', 'Landsretterne (Østre & Vestre)', 'Sø- og Handelsretten'],
        'api_mode': 'eu_member_native',
        'code_upper': 'DK',
        'leg_human_url': 'https://www.retsinformation.dk',
        'case_human_url': 'https://domsdatabasen.dk',
        'court_hierarchy': {'tier_1_first_instance': '24 Byretter (District Courts) & Sø- og Handelsretten '
                                                     '(Maritime and Commercial High Court)',
                            'tier_2_appellate_regional': 'Østre Landsret (High Court of Eastern Denmark) & '
                                                         'Vestre Landsret (High Court of Western Denmark)',
                            'tier_3_supreme_constitutional': 'Højesteret (Supreme Court of Denmark)',
                            'tiered_database_name': 'Domsdatabasen (domsdatabasen.dk — Byretter, '
                                                    'Østre/Vestre Landsret, Sø- og Handelsretten & '
                                                    'Højesteret)',
                            'tiered_database_url': 'https://domsdatabasen.dk',
                            'sub_portals': {'domsdatabasen_all_tiers': 'https://domsdatabasen.dk'}},
        'archive_profile': {'leg_sites': ['retsinformation.dk', 'ft.dk'],
                            'leg_keywords': 'Lov OR Bekendtgørelse LBK Retsinformation',
                            'case_sites': ['domsdatabasen.dk', 'domstol.dk', 'hoejesteret.dk'],
                            'case_keywords': 'Dom OR Kendelse retspraksis',
                            'tier_keywords': {'first_instance': 'Byretten OR Sø- og Handelsretten dom',
                                              'appellate_regional': 'Østre Landsret OR Vestre Landsret dom',
                                              'supreme_constitutional': 'Højesteret dom UfR'},
                            'sub_court_names': {}}},
 'ie': {'code': 'ie',
        'repo': 'ie-legal-mcp',
        'name': 'Ireland',
        'group': 'EU Member State',
        'citation_example': '[2024] IESC 10 or [2024] IECA 45',
        'leg_name': 'electronic Irish Statute Book (irishstatutebook.ie) & Oireachtas Open Data API',
        'leg_url': 'https://api.oireachtas.ie/v1/legislation',
        'case_name': 'Courts Service of Ireland Judgments (courts.ie)',
        'case_url': 'https://www.courts.ie/judgments',
        'courts': ['IESC (Supreme Court)', 'IECA (Court of Appeal)', 'IEHC (High Court)'],
        'api_mode': 'ie_native',
        'code_upper': 'IE',
        'leg_human_url': 'https://www.irishstatutebook.ie',
        'case_human_url': 'https://www.courts.ie/judgments',
        'court_hierarchy': {'tier_1_first_instance': 'District Court of Ireland, Circuit Court of Ireland & '
                                                     'High Court of Ireland (IEHC)',
                            'tier_2_appellate_regional': 'Court of Appeal of Ireland (IECA — Civil & '
                                                         'Criminal)',
                            'tier_3_supreme_constitutional': 'Supreme Court of Ireland / Cúirt Uachtarach na '
                                                             'hÉireann (IESC)',
                            'tiered_database_name': 'Courts Service of Ireland Judgments Registry '
                                                    '(courts.ie/judgments — IEHC, IECA, IESC)',
                            'tiered_database_url': 'https://www.courts.ie/judgments',
                            'sub_portals': {'courts_ie_judgments': 'https://www.courts.ie/judgments'}},
        'archive_profile': {'leg_sites': ['irishstatutebook.ie', 'oireachtas.ie'],
                            'leg_keywords': 'Act OR Statutory Instrument S.I. Ireland',
                            'case_sites': ['courts.ie', 'bailii.org'],
                            'case_keywords': 'IESC OR IECA OR IEHC judgment',
                            'tier_keywords': {'first_instance': 'High Court of Ireland IEHC OR Circuit Court '
                                                                'OR District Court judgment',
                                              'appellate_regional': 'Court of Appeal of Ireland IECA '
                                                                    'judgment',
                                              'supreme_constitutional': 'Supreme Court of Ireland IESC '
                                                                        'judgment'},
                            'sub_court_names': {}}},
 'be': {'code': 'be',
        'repo': 'be-legal-mcp',
        'name': 'Belgium',
        'group': 'EU Member State',
        'citation_example': 'ECLI:BE:CASS:2024:ARR.20240115 or Moniteur Belge',
        'leg_name': 'Justel / Belgian Official Gazette (ejustice.just.fgov.be)',
        'leg_url': 'https://www.ejustice.just.fgov.be',
        'case_name': 'Juportal (juportal.be - Cour de cassation / Hof van Cassatie & Constitutional Court)',
        'case_url': 'https://juportal.be',
        'courts': ['Cour de cassation / Hof van Cassatie',
                   'Cour constitutionnelle / Grondwettelijk Hof',
                   "Conseil d'État / Raad van State"],
        'api_mode': 'eu_member_native',
        'code_upper': 'BE',
        'leg_human_url': 'https://www.ejustice.just.fgov.be',
        'case_human_url': 'https://juportal.be',
        'court_hierarchy': {'tier_1_first_instance': 'Tribunaux de première instance / Rechtbanken van '
                                                     "eerste aanleg, Tribunaux de l'entreprise / "
                                                     'Ondernemingsrechtbanken & Tribunaux du travail / '
                                                     'Arbeidsrechtbanken',
                            'tier_2_appellate_regional': "5 Cours d'appel / Hoven van beroep "
                                                         '(Bruxelles/Brussel, Liège, Mons, Gent, Antwerpen) '
                                                         '& 5 Cours du travail / Arbeidshoven',
                            'tier_3_supreme_constitutional': 'Cour de cassation / Hof van Cassatie, Cour '
                                                             'constitutionnelle / Grondwettelijk Hof & '
                                                             "Conseil d'État / Raad van State",
                            'tiered_database_name': 'Juportal (juportal.be — First Instance, 5 Courts of '
                                                    'Appeal & Court of Cassation)',
                            'tiered_database_url': 'https://juportal.be',
                            'sub_portals': {'juportal_all_tiers': 'https://juportal.be',
                                            'raadvst_consetat': 'http://www.raadvst-consetat.be'}},
        'archive_profile': {'leg_sites': ['ejustice.just.fgov.be', 'etaamb.openjustice.be', 'dekamer.be'],
                            'leg_keywords': 'Wet OR Loi OR Koninklijk Besluit OR Arrêté royal Moniteur belge',
                            'case_sites': ['juportal.be', 'const-court.be', 'raadvst-consetat.be'],
                            'case_keywords': 'Arrest OR Arrêt OR Vonnis OR Jugement ECLI:BE',
                            'tier_keywords': {'first_instance': 'Rechtbank van eerste aanleg OR Tribunal de '
                                                                'première instance OR Ondernemingsrechtbank '
                                                                'vonnis jugement',
                                              'appellate_regional': "Hof van beroep OR Cour d'appel OR "
                                                                    'Arbeidshof arrest arrêt',
                                              'supreme_constitutional': 'Hof van Cassatie OR Cour de '
                                                                        'cassation OR Grondwettelijk Hof OR '
                                                                        'Raad van State arrest arrêt'},
                            'sub_court_names': {}}},
 'lu': {'code': 'lu',
        'repo': 'lu-legal-mcp',
        'name': 'Luxembourg',
        'group': 'EU Member State',
        'citation_example': 'ECLI:LU:CASS:2024:10 or Legilux Mémorial A',
        'leg_name': 'Legilux Official Legislation Portal (legilux.public.lu - ELI)',
        'leg_url': 'https://legilux.public.lu',
        'case_name': 'Justice.public.lu Jurisprudence (Cour supérieure de justice & Cour administrative)',
        'case_url': 'https://justice.public.lu/fr/jurisprudence.html',
        'courts': ['Cour de cassation', 'Cour constitutionnelle', 'Cour administrative', "Cour d'appel"],
        'api_mode': 'eu_member_native',
        'code_upper': 'LU',
        'leg_human_url': 'https://legilux.public.lu',
        'case_human_url': 'https://justice.public.lu/fr/jurisprudence.html',
        'court_hierarchy': {'tier_1_first_instance': '3 Justices de paix (Luxembourg, Esch-sur-Alzette, '
                                                     "Diekirch), 2 Tribunaux d'arrondissement & Tribunal "
                                                     'administratif',
                            'tier_2_appellate_regional': "Cour d'appel (Chambres civiles, commerciales, "
                                                         'criminelles et sociales) & Cour administrative',
                            'tier_3_supreme_constitutional': 'Cour de cassation (Cour supérieure de justice) '
                                                             '& Cour constitutionnelle du Grand-Duché de '
                                                             'Luxembourg',
                            'tiered_database_name': 'JuCha / Justice.public.lu Base de Jurisprudence '
                                                    '(Judiciaire, Administratif & Constitutionnel)',
                            'tiered_database_url': 'https://justice.public.lu/fr/jurisprudence.html',
                            'sub_portals': {'justice_lu_all_tiers': 'https://justice.public.lu/fr/jurisprudence.html'}},
        'archive_profile': {'leg_sites': ['legilux.public.lu', 'chd.lu'],
                            'leg_keywords': 'Loi OR Règlement grand-ducal Mémorial Legilux',
                            'case_sites': ['justice.public.lu', 'legilux.public.lu'],
                            'case_keywords': 'Arrêt OR Jugement jurisprudence Luxembourg',
                            'tier_keywords': {'first_instance': "Tribunal d'arrondissement OR Justice de "
                                                                'paix OR Tribunal administratif Luxembourg '
                                                                'jugement',
                                              'appellate_regional': "Cour d'appel OR Cour administrative "
                                                                    'Luxembourg arrêt',
                                              'supreme_constitutional': 'Cour de cassation OR Cour '
                                                                        'constitutionnelle Luxembourg arrêt'},
                            'sub_court_names': {}}},
 'it': {'code': 'it',
        'repo': 'it-legal-mcp',
        'name': 'Italy',
        'group': 'EU Member State',
        'citation_example': 'ECLI:IT:CASS:2024:1234CIV or Legge 241/1990',
        'leg_name': 'Normattiva - Portale della Legge Vigente (normattiva.it)',
        'leg_url': 'https://www.normattiva.it',
        'case_name': 'Corte di Cassazione (Italgiure), Corte Costituzionale & Giustizia Amministrativa',
        'case_url': 'https://www.cortecostituzionale.it',
        'courts': ['Corte Suprema di Cassazione', 'Corte Costituzionale', 'Consiglio di Stato'],
        'api_mode': 'eu_member_native',
        'code_upper': 'IT',
        'leg_human_url': 'https://www.normattiva.it',
        'case_human_url': 'https://www.giustizia-amministrativa.it',
        'court_hierarchy': {'tier_1_first_instance': 'Tribunali Ordinari, Giudici di Pace & Tribunali '
                                                     'Amministrativi Regionali (TAR across 20 Regions)',
                            'tier_2_appellate_regional': "26 Corti d'Appello, Corti di Giustizia Tributaria "
                                                         'di secondo grado & Consiglio di Giustizia '
                                                         'Amministrativa',
                            'tier_3_supreme_constitutional': 'Corte Suprema di Cassazione, Consiglio di '
                                                             'Stato & Corte Costituzionale',
                            'tiered_database_name': 'ItalgiureWeb / Banca Dati di Merito (Tribunali & Corti '
                                                    "d'Appello), Giustizia Amministrativa (TAR/CdS) & Corte "
                                                    'Costituzionale',
                            'tiered_database_url': 'https://www.giustizia-amministrativa.it',
                            'sub_portals': {'corte_cassazione_italgiure': 'https://www.italgiure.giustizia.it',
                                            'tar_consiglio_stato': 'https://www.giustizia-amministrativa.it',
                                            'corte_costituzionale': 'https://www.cortecostituzionale.it'}},
        'archive_profile': {'leg_sites': ['normattiva.it', 'gazzettaufficiale.it', 'brocardi.it'],
                            'leg_keywords': 'Legge OR Decreto Legislativo OR Codice',
                            'case_sites': ['cortecostituzionale.it',
                                           'cortedicassazione.it',
                                           'giustizia-amministrativa.it',
                                           'brocardi.it'],
                            'case_keywords': 'Sentenza OR Ordinanza giurisprudenza',
                            'tier_keywords': {'first_instance': 'Tribunale OR TAR Sentenza',
                                              'appellate_regional': "Corte d'Appello Sentenza",
                                              'supreme_constitutional': 'Corte di Cassazione OR Consiglio di '
                                                                        'Stato OR Corte Costituzionale '
                                                                        'Sentenza'},
                            'sub_court_names': {}}},
 'pt': {'code': 'pt',
        'repo': 'pt-legal-mcp',
        'name': 'Portugal',
        'group': 'EU Member State',
        'citation_example': 'ECLI:PT:STJ:2024:123.22.0T8LSB.L1.S1 or Diário da República',
        'leg_name': 'Diário da República Eletrónico (diariodarepublica.pt)',
        'leg_url': 'https://diariodarepublica.pt',
        'case_name': 'DGSI Bases Jurídico-Documentais (dgsi.pt) & Jurisprudência CSTJ/TC',
        'case_url': 'http://www.dgsi.pt',
        'courts': ['Supremo Tribunal de Justiça (STJ)',
                   'Tribunal Constitucional',
                   'Supremo Tribunal Administrativo (STA)',
                   'Tribunais da Relação'],
        'api_mode': 'eu_member_native',
        'code_upper': 'PT',
        'leg_human_url': 'https://diariodarepublica.pt',
        'case_human_url': 'http://www.dgsi.pt',
        'court_hierarchy': {'tier_1_first_instance': '23 Tribunais Judiciais de Comarca & Tribunais '
                                                     'Administrativos e Fiscais de Círculo (TAF)',
                            'tier_2_appellate_regional': '5 Tribunais da Relação (Lisboa, Porto, Coimbra, '
                                                         'Évora, Guimarães) & 2 Tribunais Centrais '
                                                         'Administrativos (TCA Sul & TCA Norte)',
                            'tier_3_supreme_constitutional': 'Supremo Tribunal de Justiça (STJ), Supremo '
                                                             'Tribunal Administrativo (STA) & Tribunal '
                                                             'Constitucional (TC)',
                            'tiered_database_name': 'DGSI Bases Jurídico-Documentais (dgsi.pt — STJ, STA, 5 '
                                                    'Tribunais da Relação & 2 TCA)',
                            'tiered_database_url': 'http://www.dgsi.pt',
                            'sub_portals': {'dgsi_all_tiers': 'http://www.dgsi.pt',
                                            'tribunal_constitucional': 'https://www.tribunalconstitucional.pt'}},
        'archive_profile': {'leg_sites': ['diariodarepublica.pt', 'pgdlisboa.pt', 'parlamento.pt'],
                            'leg_keywords': 'Lei OR Decreto-Lei Diário da República',
                            'case_sites': ['dgsi.pt',
                                           'stj.pt',
                                           'tribunalconstitucional.pt',
                                           'stadministrativo.pt'],
                            'case_keywords': 'Acórdão jurisprudência DGSI',
                            'tier_keywords': {'first_instance': 'Tribunal Judicial da Comarca OR TAF '
                                                                'sentença',
                                              'appellate_regional': 'Tribunal da Relação de Lisboa OR Porto '
                                                                    'OR Coimbra OR Évora OR Guimarães OR TCA '
                                                                    'Acórdão',
                                              'supreme_constitutional': 'Supremo Tribunal de Justiça STJ OR '
                                                                        'Supremo Tribunal Administrativo STA '
                                                                        'OR Tribunal Constitucional Acórdão'},
                            'sub_court_names': {}}},
 'ee': {'code': 'ee',
        'repo': 'ee-legal-mcp',
        'name': 'Estonia',
        'group': 'EU Member State',
        'citation_example': 'ECLI:EE:RK:2024:1.23.4567 or RT I, 01.01.2024, 1',
        'leg_name': 'Riigi Teataja Open API (riigiteataja.ee)',
        'leg_url': 'https://www.riigiteataja.ee/api',
        'case_name': 'Riigikohus (Supreme Court of Estonia - riigikohus.ee) & Riigi Teataja Kohtulahendid',
        'case_url': 'https://www.riigikohus.ee',
        'courts': ['Riigikohus (Supreme Court)', 'Ringkonnakohtud (Circuit Courts)', 'Halduskohtud'],
        'api_mode': 'ee_native',
        'code_upper': 'EE',
        'leg_human_url': 'https://www.riigiteataja.ee',
        'case_human_url': 'https://www.riigiteataja.ee/kohtulahendid/',
        'court_hierarchy': {'tier_1_first_instance': '4 Maakohtud (Harju, Tartu, Viru, Pärnu County Courts) '
                                                     '& 2 Halduskohtud (Tallinn & Tartu Administrative '
                                                     'Courts)',
                            'tier_2_appellate_regional': '2 Ringkonnakohtud (Tallinna Ringkonnakohus & Tartu '
                                                         'Ringkonnakohus — Circuit Courts of Appeal)',
                            'tier_3_supreme_constitutional': 'Riigikohus (Supreme Court of Estonia — Civil, '
                                                             'Criminal, Administrative & Constitutional '
                                                             'Review Chambers)',
                            'tiered_database_name': 'Riigi Teataja Kohtulahendid (riigiteataja.ee — All '
                                                    'County, Administrative, Circuit & Supreme Court '
                                                    'Judgments)',
                            'tiered_database_url': 'https://www.riigiteataja.ee/kohtulahendid/',
                            'sub_portals': {'riigiteataja_kohtulahendid': 'https://www.riigiteataja.ee/kohtulahendid/',
                                            'riigikohus': 'https://www.riigikohus.ee'}},
        'archive_profile': {'leg_sites': ['riigiteataja.ee', 'riigikogu.ee'],
                            'leg_keywords': 'seadus OR määrus Riigi Teataja',
                            'case_sites': ['riigikohus.ee', 'riigiteataja.ee', 'kohus.ee'],
                            'case_keywords': 'kohtuotsus OR kohtumäärus ECLI:EE',
                            'tier_keywords': {'first_instance': 'Maakohus OR Halduskohus kohtuotsus',
                                              'appellate_regional': 'Tallinna Ringkonnakohus OR Tartu '
                                                                    'Ringkonnakohus kohtuotsus',
                                              'supreme_constitutional': 'Riigikohus kohtuotsus lahend'},
                            'sub_court_names': {}}},
 'lv': {'code': 'lv',
        'repo': 'lv-legal-mcp',
        'name': 'Latvia',
        'group': 'EU Member State',
        'citation_example': 'ECLI:LV:AT:2024:0101.SKC000124 or Likumi.lv',
        'leg_name': 'Likumi.lv Official Legislation Portal (Latvijas Vēstnesis)',
        'leg_url': 'https://likumi.lv',
        'case_name': 'Latvijas Tiesu Portāls (eli.tiesas.lv / at.gov.lv) & Satversmes tiesa',
        'case_url': 'https://www.at.gov.lv',
        'courts': ['Augstākā tiesa (Senāts)', 'Satversmes tiesa (Constitutional Court)', 'Apgabaltiesas'],
        'api_mode': 'eu_member_native',
        'code_upper': 'LV',
        'leg_human_url': 'https://likumi.lv',
        'case_human_url': 'https://eli.tiesas.lv',
        'court_hierarchy': {'tier_1_first_instance': '9 Rajona (pilsētas) tiesas (District/City Courts) & '
                                                     'Administratīvā rajona tiesa',
                            'tier_2_appellate_regional': '5 Apgabaltiesas (Rīgas, Kurzemes, Latgales, '
                                                         'Vidzemes, Zemgales Regional Courts) & '
                                                         'Administratīvā apgabaltiesa',
                            'tier_3_supreme_constitutional': 'Augstākā tiesa / Senāts (Supreme Court of '
                                                             'Latvia) & Satversmes tiesa (Constitutional '
                                                             'Court)',
                            'tiered_database_name': 'Latvijas Tiesu Portāls (eli.tiesas.lv — Anonymized '
                                                    'Judgments of District, Regional & Supreme Courts)',
                            'tiered_database_url': 'https://eli.tiesas.lv',
                            'sub_portals': {'eli_tiesas_all_tiers': 'https://eli.tiesas.lv',
                                            'augstaka_tiesa': 'https://www.at.gov.lv'}},
        'archive_profile': {'leg_sites': ['likumi.lv', 'vestnesis.lv', 'saeima.lv'],
                            'leg_keywords': 'Likums OR Ministru kabineta noteikumi Likumi.lv',
                            'case_sites': ['tiesas.lv', 'eli.tiesas.lv', 'at.gov.lv', 'satv.tiesa.gov.lv'],
                            'case_keywords': 'spriedums OR lēmums tiesu prakse',
                            'tier_keywords': {'first_instance': 'Rajona tiesa OR Administratīvā rajona tiesa '
                                                                'spriedums',
                                              'appellate_regional': 'Apgabaltiesa OR Administratīvā '
                                                                    'apgabaltiesa spriedums',
                                              'supreme_constitutional': 'Augstākā tiesa Senāts OR Satversmes '
                                                                        'tiesa spriedums'},
                            'sub_court_names': {}}},
 'lt': {'code': 'lt',
        'repo': 'lt-legal-mcp',
        'name': 'Lithuania',
        'group': 'EU Member State',
        'citation_example': 'ECLI:LT:LAT:2024:e3K300124 or TAR',
        'leg_name': 'Teisės aktų registras (e-tar.lt Open API)',
        'leg_url': 'https://www.e-tar.lt',
        'case_name': 'LITEko Court Judgments Search (liteko.teismai.lt) & LAT / LVAT',
        'case_url': 'https://liteko.teismai.lt/viesasprendimupaieska/',
        'courts': ['Lietuvos Aukščiausiasis Teismas (LAT)',
                   'Konstitucinis Teismas',
                   'Lietuvos vyriausiasis administracinis teismas (LVAT)'],
        'api_mode': 'eu_member_native',
        'code_upper': 'LT',
        'leg_human_url': 'https://www.e-tar.lt',
        'case_human_url': 'https://liteko.teismai.lt/viesasprendimupaieska/',
        'court_hierarchy': {'tier_1_first_instance': '12 Apylinkės teismai (District Courts) & 2 Regionų '
                                                     'administraciniai teismai',
                            'tier_2_appellate_regional': '5 Apygardos teismai (Regional Courts: Vilnius, '
                                                         'Kaunas, Klaipėda, Šiauliai, Panevėžys) & Lietuvos '
                                                         'apeliacinis teismas (Court of Appeal of Lithuania)',
                            'tier_3_supreme_constitutional': 'Lietuvos Aukščiausiasis Teismas (LAT), '
                                                             'Lietuvos vyriausiasis administracinis teismas '
                                                             '(LVAT) & Konstitucinis Teismas',
                            'tiered_database_name': 'LITEKO Vieša teismų sprendimų paieška '
                                                    '(liteko.teismai.lt — All District, Regional, Appellate '
                                                    '& Supreme Courts)',
                            'tiered_database_url': 'https://liteko.teismai.lt/viesasprendimupaieska/',
                            'sub_portals': {'liteko_all_tiers': 'https://liteko.teismai.lt/viesasprendimupaieska/'}},
        'archive_profile': {'leg_sites': ['e-tar.lt', 'lrs.lt', 'infolex.lt'],
                            'leg_keywords': 'Įstatymas OR Nutarimas TAR',
                            'case_sites': ['teismai.lt',
                                           'liteko.teismai.lt',
                                           'lat.lt',
                                           'lvat.lt',
                                           'lrkt.lt',
                                           'infolex.lt'],
                            'case_keywords': 'nutartis OR sprendimas teismų praktika',
                            'tier_keywords': {'first_instance': 'Apylinkės teismas OR Regionų '
                                                                'administracinis teismas sprendimas',
                                              'appellate_regional': 'Apygardos teismas OR Lietuvos '
                                                                    'apeliacinis teismas nutartis',
                                              'supreme_constitutional': 'Lietuvos Aukščiausiasis Teismas LAT '
                                                                        'OR LVAT OR Konstitucinis Teismas '
                                                                        'nutartis'},
                            'sub_court_names': {}}},
 'cz': {'code': 'cz',
        'repo': 'cz-legal-mcp',
        'name': 'Czechia',
        'group': 'EU Member State',
        'citation_example': 'ECLI:CZ:NS:2024:21.CDO.123.2023.1 or 89/2012 Sb.',
        'leg_name': 'e-Sbírka Official Electronic Collection of Laws (e-sbirka.cz)',
        'leg_url': 'https://www.e-sbirka.cz',
        'case_name': 'Nejvyšší soud (nsoud.cz), Ústavní soud (nalus.usoud.cz) & NSS (nssoud.cz)',
        'case_url': 'https://www.nsoud.cz',
        'courts': ['Nejvyšší soud (Supreme Court)',
                   'Ústavní soud (Constitutional Court)',
                   'Nejvyšší správní soud (NSS)'],
        'api_mode': 'eu_member_native',
        'code_upper': 'CZ',
        'leg_human_url': 'https://www.e-sbirka.cz',
        'case_human_url': 'https://rozhodnuti.justice.cz',
        'court_hierarchy': {'tier_1_first_instance': '86 Okresní soudy (District Courts, plus Obvodní soudy '
                                                     'in Prague & Městský soud in Brno)',
                            'tier_2_appellate_regional': '8 Krajských soudů (Regional Courts) & 2 Vrchní '
                                                         'soudy (High Courts in Prague and Olomouc)',
                            'tier_3_supreme_constitutional': 'Nejvyšší soud (NS), Nejvyšší správní soud '
                                                             '(NSS) & Ústavní soud ČR (NALUS)',
                            'tiered_database_name': 'Databáze rozhodnutí okresních, krajských a vrchních '
                                                    'soudů (rozhodnuti.justice.cz) + NS / NSS / NALUS',
                            'tiered_database_url': 'https://rozhodnuti.justice.cz',
                            'sub_portals': {'rozhodnuti_lower_and_regional_courts': 'https://rozhodnuti.justice.cz',
                                            'nejvyssi_soud': 'https://www.nsoud.cz',
                                            'nss_admin': 'https://www.nssoud.cz',
                                            'nalus_ustavni': 'https://nalus.usoud.cz'}},
        'archive_profile': {'leg_sites': ['e-sbirka.cz', 'zakonyprolidi.cz', 'psp.cz'],
                            'leg_keywords': 'Zákon OR Vyhláška Sbírka zákonů',
                            'case_sites': ['nsoud.cz', 'nssoud.cz', 'usoud.cz', 'rozhodnuti.justice.cz'],
                            'case_keywords': 'Rozsudek OR Usnesení OR Nález judikatura',
                            'tier_keywords': {'first_instance': 'Okresní soud OR Obvodní soud OR Městský '
                                                                'soud rozsudek',
                                              'appellate_regional': 'Krajský soud OR Vrchní soud rozsudek '
                                                                    'usnesení',
                                              'supreme_constitutional': 'Nejvyšší soud OR Nejvyšší správní '
                                                                        'soud OR Ústavní soud nález '
                                                                        'rozsudek'},
                            'sub_court_names': {}}},
 'sk': {'code': 'sk',
        'repo': 'sk-legal-mcp',
        'name': 'Slovakia',
        'group': 'EU Member State',
        'citation_example': 'ECLI:SK:NSSR:2024:1023200123.1 or 40/1964 Z. z.',
        'leg_name': 'Slov-Lex Legal and Information Portal (slov-lex.sk)',
        'leg_url': 'https://www.slov-lex.sk',
        'case_name': 'Ministerstvo spravodlivosti SR - Rozhodnutia súdov (obcan.justice.sk) & Ústavný súd',
        'case_url': 'https://obcan.justice.sk/infosud/-/infosud/zoznam/rozhodnutie',
        'courts': ['Najvyšší súd SR', 'Ústavný súd SR', 'Najvyšší správny súd SR'],
        'api_mode': 'eu_member_native',
        'code_upper': 'SK',
        'leg_human_url': 'https://www.slov-lex.sk',
        'case_human_url': 'https://obcan.justice.sk/infosud/-/infosud/zoznam/rozhodnutie',
        'court_hierarchy': {'tier_1_first_instance': 'Okresné súdy (District Courts), Mestské súdy '
                                                     '(Bratislava & Košice) & Správne súdy (Bratislava, '
                                                     'Banská Bystrica, Košice)',
                            'tier_2_appellate_regional': '8 Krajských súdov (Regional Courts: Bratislava, '
                                                         'Trnava, Trenčín, Nitra, Žilina, Banská Bystrica, '
                                                         'Prešov, Košice) & Špecializovaný trestný súd',
                            'tier_3_supreme_constitutional': 'Najvyšší súd SR (NSSR), Najvyšší správny súd '
                                                             'SR (NSS SR) & Ústavný súd SR',
                            'tiered_database_name': 'Otvorené súdy / Ministerstvo spravodlivosti SR - '
                                                    'Rozhodnutia všetkých súdov (obcan.justice.sk)',
                            'tiered_database_url': 'https://obcan.justice.sk/infosud/-/infosud/zoznam/rozhodnutie',
                            'sub_portals': {'justice_sk_all_tiers': 'https://obcan.justice.sk/infosud/-/infosud/zoznam/rozhodnutie'}},
        'archive_profile': {'leg_sites': ['slov-lex.sk', 'zakonypreludi.sk', 'nrsr.sk'],
                            'leg_keywords': 'Zákon OR Vyhláška Zbierka zákonov Slov-Lex',
                            'case_sites': ['justice.gov.sk',
                                           'obcan.justice.sk',
                                           'nsud.sk',
                                           'ustavnysud.sk',
                                           'nssud.sk'],
                            'case_keywords': 'Rozsudok OR Uznesenie OR Nález súdna prax',
                            'tier_keywords': {'first_instance': 'Okresný súd OR Mestský súd OR Správny súd '
                                                                'rozsudok',
                                              'appellate_regional': 'Krajský súd OR Špecializovaný trestný '
                                                                    'súd rozsudok uznesenie',
                                              'supreme_constitutional': 'Najvyšší súd SR OR Najvyšší správny '
                                                                        'súd SR OR Ústavný súd SR rozsudok '
                                                                        'nález'},
                            'sub_court_names': {}}},
 'hu': {'code': 'hu',
        'repo': 'hu-legal-mcp',
        'name': 'Hungary',
        'group': 'EU Member State',
        'citation_example': 'ECLI:HU:KURI:2024:100 or 2013. évi V. törvény',
        'leg_name': 'Nemzeti Jogszabálytár (njt.hu)',
        'leg_url': 'https://njt.hu',
        'case_name': 'Bírósági Határozatok Gyűjteménye (birosag.hu / eakta.birosag.hu) & Kúria',
        'case_url': 'https://eakta.birosag.hu/anonimizalt-hatarozatok',
        'courts': ['Kúria (Supreme Court of Hungary)',
                   'Alkotmánybíróság (Constitutional Court)',
                   'Ítélőtáblák'],
        'api_mode': 'eu_member_native',
        'code_upper': 'HU',
        'leg_human_url': 'https://njt.hu',
        'case_human_url': 'https://eakta.birosag.hu/anonimizalt-hatarozatok',
        'court_hierarchy': {'tier_1_first_instance': '113 Járásbíróságok (District Courts across Hungary)',
                            'tier_2_appellate_regional': '20 Törvényszékek (Regional Courts) & 5 Ítélőtáblák '
                                                         '(Regional Courts of Appeal: Budapest, Debrecen, '
                                                         'Győr, Pécs, Szeged)',
                            'tier_3_supreme_constitutional': 'Kúria (Supreme Court of Hungary) & '
                                                             'Alkotmánybíróság (Constitutional Court)',
                            'tiered_database_name': 'Bírósági Határozatok Gyűjteménye BHGY (eakta.birosag.hu '
                                                    '— Járásbíróságok, Törvényszékek, Ítélőtáblák & Kúria)',
                            'tiered_database_url': 'https://eakta.birosag.hu/anonimizalt-hatarozatok',
                            'sub_portals': {'bhgy_all_tiers': 'https://eakta.birosag.hu/anonimizalt-hatarozatok'}},
        'archive_profile': {'leg_sites': ['njt.hu', 'net.jogtar.hu', 'magyarkozlony.hu'],
                            'leg_keywords': 'törvény OR kormányrendelet Nemzeti Jogszabálytár',
                            'case_sites': ['birosag.hu',
                                           'eakta.birosag.hu',
                                           'kuria-birosag.hu',
                                           'alkotmanybirosag.hu'],
                            'case_keywords': 'Ítélet OR Végzés OR Határozat bírósági',
                            'tier_keywords': {'first_instance': 'Járásbíróság ítélet végzés',
                                              'appellate_regional': 'Törvényszék OR Ítélőtábla ítélet végzés',
                                              'supreme_constitutional': 'Kúria OR Alkotmánybíróság határozat '
                                                                        'ítélet'},
                            'sub_court_names': {}}},
 'si': {'code': 'si',
        'repo': 'si-legal-mcp',
        'name': 'Slovenia',
        'group': 'EU Member State',
        'citation_example': 'ECLI:SI:VSRS:2024:II.IPS.10.2024 or PISRS',
        'leg_name': 'PISRS - Pravno-informacijski sistem Republike Slovenije (pisrs.si)',
        'leg_url': 'https://pisrs.si',
        'case_name': 'Sodna praksa - Vrhovno sodišče RS (sodnapraksa.si) & Ustavno sodišče',
        'case_url': 'https://www.sodnapraksa.si',
        'courts': ['Vrhovno sodišče RS (Supreme Court)',
                   'Ustavno sodišče RS (Constitutional Court)',
                   'Višja sodišča'],
        'api_mode': 'eu_member_native',
        'code_upper': 'SI',
        'leg_human_url': 'https://pisrs.si',
        'case_human_url': 'https://www.sodnapraksa.si',
        'court_hierarchy': {'tier_1_first_instance': 'Okrajna sodišča (44 Local Courts), Okrožna sodišča (11 '
                                                     'District Courts), Delovna sodišča & Upravno sodišče RS',
                            'tier_2_appellate_regional': '4 Višja sodišča (Ljubljana, Maribor, Celje, Koper) '
                                                         '& Višje delovno in socialno sodišče',
                            'tier_3_supreme_constitutional': 'Vrhovno sodišče Republike Slovenije (VSRS) & '
                                                             'Ustavno sodišče Republike Slovenije (USRS)',
                            'tiered_database_name': 'Sodna praksa RS (sodnapraksa.si — Višja sodišča, '
                                                    'Upravno sodišče & Vrhovno sodišče)',
                            'tiered_database_url': 'https://www.sodnapraksa.si',
                            'sub_portals': {'sodnapraksa_all_tiers': 'https://www.sodnapraksa.si',
                                            'us_rs': 'https://www.us-rs.si'}},
        'archive_profile': {'leg_sites': ['pisrs.si', 'uradni-list.si', 'dz-rs.si'],
                            'leg_keywords': 'Zakon OR Pravilnik Uradni list RS',
                            'case_sites': ['sodnapraksa.si', 'sodisce.si', 'us-rs.si'],
                            'case_keywords': 'sodba OR sklep sodna praksa ECLI:SI',
                            'tier_keywords': {'first_instance': 'Okrajno sodišče OR Okrožno sodišče OR '
                                                                'Upravno sodišče sodba',
                                              'appellate_regional': 'Višje sodišče v Ljubljani OR Mariboru '
                                                                    'OR Celju OR Kopru sodba',
                                              'supreme_constitutional': 'Vrhovno sodišče RS VSRS OR Ustavno '
                                                                        'sodišče RS odločba sodba'},
                            'sub_court_names': {}}},
 'hr': {'code': 'hr',
        'repo': 'hr-legal-mcp',
        'name': 'Croatia',
        'group': 'EU Member State',
        'citation_example': 'ECLI:HR:VSRH:2024:100 or NN 35/05',
        'leg_name': 'Narodne novine ELI Official Gazette Portal (narodne-novine.nn.hr)',
        'leg_url': 'https://narodne-novine.nn.hr',
        'case_name': 'SupraNova - Vrhovni sud Republike Hrvatske (sudskapraksa.csp.vsrh.hr) & Ustavni sud',
        'case_url': 'https://sudskapraksa.csp.vsrh.hr',
        'courts': ['Vrhovni sud RH (Supreme Court)',
                   'Ustavni sud RH (Constitutional Court)',
                   'Visoki trgovački / upravni sud'],
        'api_mode': 'eu_member_native',
        'code_upper': 'HR',
        'leg_human_url': 'https://narodne-novine.nn.hr',
        'case_human_url': 'https://odluke.sudovi.hr',
        'court_hierarchy': {'tier_1_first_instance': 'Općinski sudovi (Municipal Courts), Trgovački sudovi '
                                                     '(Commercial Courts) & Upravni sudovi (Zagreb, Split, '
                                                     'Rijeka, Osijek)',
                            'tier_2_appellate_regional': '15 Županijskih sudova (County Courts: Zagreb, '
                                                         'Split, Rijeka, Osijek, Varaždin, Velika Gorica, '
                                                         'Zadar, Pula, Karlovac, Sisak, Slavonski Brod, '
                                                         'Bjelovar, Dubrovnik, Šibenik, Vukovar), Visoki '
                                                         'trgovački sud, Visoki upravni sud & Visoki kazneni '
                                                         'sud RH',
                            'tier_3_supreme_constitutional': 'Vrhovni sud Republike Hrvatske (VSRH) & '
                                                             'Ustavni sud Republike Hrvatske (USRH)',
                            'tiered_database_name': 'SupraNova Centralna Baza Sudske Prakse '
                                                    '(odluke.sudovi.hr — Općinski, Županijski, Visoki & '
                                                    'Vrhovni sud)',
                            'tiered_database_url': 'https://odluke.sudovi.hr',
                            'sub_portals': {'odluke_sudovi_hr_all_tiers': 'https://odluke.sudovi.hr',
                                            'usud_hr': 'https://www.usud.hr'}},
        'archive_profile': {'leg_sites': ['narodne-novine.nn.hr', 'zakon.hr', 'sabor.hr'],
                            'leg_keywords': 'Zakon OR Pravilnik Narodne novine',
                            'case_sites': ['odluke.sudovi.hr', 'vsrh.hr', 'usud.hr', 'sudacka-mreza.hr'],
                            'case_keywords': 'presuda OR rješenje sudska praksa',
                            'tier_keywords': {'first_instance': 'Općinski sud OR Trgovački sud OR Upravni '
                                                                'sud presuda',
                                              'appellate_regional': 'Županijski sud OR Visoki trgovački sud '
                                                                    'OR Visoki upravni sud presuda',
                                              'supreme_constitutional': 'Vrhovni sud Republike Hrvatske VSRH '
                                                                        'OR Ustavni sud RH presuda odluka'},
                            'sub_court_names': {}}},
 'ro': {'code': 'ro',
        'repo': 'ro-legal-mcp',
        'name': 'Romania',
        'group': 'EU Member State',
        'citation_example': 'ECLI:RO:ICCJ:2024:001 or Legea nr. 287/2009',
        'leg_name': 'Portalul Legislativ (legislatie.just.ro)',
        'leg_url': 'https://legislatie.just.ro',
        'case_name': 'Înalta Curte de Casație și Justiție (scj.ro), CCR (ccr.ro) & ReJust (rejust.ro)',
        'case_url': 'https://www.scj.ro',
        'courts': ['ÎCCJ (High Court of Cassation and Justice)',
                   'Curtea Constituțională (CCR)',
                   'Curțile de Apel'],
        'api_mode': 'eu_member_native',
        'code_upper': 'RO',
        'leg_human_url': 'https://legislatie.just.ro',
        'case_human_url': 'https://www.rejust.ro',
        'court_hierarchy': {'tier_1_first_instance': '176 Judecătorii (Local District Courts) & 42 Tribunale '
                                                     '(County Courts in first instance)',
                            'tier_2_appellate_regional': '15 Curți de Apel (București, Cluj, Iași, '
                                                         'Timișoara, Constanța, Brașov, Craiova, Galați, '
                                                         'Ploiești, Pitești, Suceava, Bacău, Oradea, Alba '
                                                         'Iulia, Târgu Mureș) & Curtea Militară de Apel',
                            'tier_3_supreme_constitutional': 'Înalta Curte de Casație și Justiție (ÎCCJ — '
                                                             'scj.ro) & Curtea Constituțională a României '
                                                             '(CCR)',
                            'tiered_database_name': 'ReJustCSM (rejust.ro — Over 35 Million Judgments from '
                                                    'all Judecătorii, Tribunale & Curți de Apel) + ÎCCJ',
                            'tiered_database_url': 'https://www.rejust.ro',
                            'sub_portals': {'rejust_all_lower_and_appellate_courts': 'https://www.rejust.ro',
                                            'iccj_scj': 'https://www.scj.ro'}},
        'archive_profile': {'leg_sites': ['legislatie.just.ro', 'cdep.ro'],
                            'leg_keywords': 'Lege OR Ordonanță Monitorul Oficial',
                            'case_sites': ['rejust.ro', 'scj.ro', 'ccr.ro', 'portal.just.ro'],
                            'case_keywords': 'Hotărâre OR Decizie jurisprudență',
                            'tier_keywords': {'first_instance': 'Judecătoria OR Tribunalul sentință civilă '
                                                                'penală',
                                              'appellate_regional': 'Curtea de Apel decizie',
                                              'supreme_constitutional': 'Înalta Curte de Casație și Justiție '
                                                                        'ÎCCJ OR Curtea Constituțională CCR '
                                                                        'decizie'},
                            'sub_court_names': {}}},
 'bg': {'code': 'bg',
        'repo': 'bg-legal-mcp',
        'name': 'Bulgaria',
        'group': 'EU Member State',
        'citation_example': 'ECLI:BG:SC001:2024:001 or ДВ бр. 10',
        'leg_name': 'State Gazette of Bulgaria (dv.parliament.bg) & Lex.bg',
        'leg_url': 'https://dv.parliament.bg',
        'case_name': 'Central Web Interface for Court Cases (dela.bg), VKS (vks.bg) & VAS '
                     '(sac.government.bg)',
        'case_url': 'https://legalacts.justice.bg',
        'courts': ['ВКС (Supreme Court of Cassation)',
                   'ВАС (Supreme Administrative Court)',
                   'Конституционен съд'],
        'api_mode': 'eu_member_native',
        'code_upper': 'BG',
        'leg_human_url': 'https://dv.parliament.bg',
        'case_human_url': 'https://legalacts.justice.bg',
        'court_hierarchy': {'tier_1_first_instance': '113 Районни съдилища (District Courts), 28 Окръжни '
                                                     'съдилища (Regional Courts in 1st instance) & 28 '
                                                     'Административни съдилища',
                            'tier_2_appellate_regional': '5 Апелативни съдилища (Sofia, Plovdiv, Varna, '
                                                         'Burgas, Veliko Tarnovo)',
                            'tier_3_supreme_constitutional': 'Върховен касационен съд (ВКС), Върховен '
                                                             'административен съд (ВАС) & Конституционен съд',
                            'tiered_database_name': 'Централен уеб интерфейс за публикуване на съдебните '
                                                    'актове (legalacts.justice.bg — All District, Regional, '
                                                    'Appellate & Supreme Courts)',
                            'tiered_database_url': 'https://legalacts.justice.bg',
                            'sub_portals': {'legalacts_all_tiers': 'https://legalacts.justice.bg',
                                            'vks_bg': 'https://www.vks.bg'}},
        'archive_profile': {'leg_sites': ['pravko.bg', 'dv.parliament.bg', 'parliament.bg', 'lex.bg'],
                            'leg_keywords': 'Закон OR Наредба Държавен вестник',
                            'case_sites': ['vks.bg',
                                           'constcourt.bg',
                                           'portalpravo.bg',
                                           'legalacts.justice.bg',
                                           'sac.government.bg'],
                            'case_keywords': 'Решение OR Определение съдебна практика',
                            'tier_keywords': {'first_instance': 'Районен съд OR Окръжен съд OR '
                                                                'Административен съд решение',
                                              'appellate_regional': 'Апелативен съд решение',
                                              'supreme_constitutional': 'Върховен касационен съд ВКС OR '
                                                                        'Върховен административен съд ВАС OR '
                                                                        'Конституционен съд решение'},
                            'sub_court_names': {'apelativen_sofia': 'Апелативен съд София',
                                                'apelativen_plovdiv': 'Апелативен съд Пловдив',
                                                'apelativen_varna': 'Апелативен съд Варна',
                                                'apelativen_burgas': 'Апелативен съд Бургас',
                                                'apelativen_veliko_tarnovo': 'Апелативен съд Велико Търново',
                                                'vks_bg': 'Върховен касационен съд',
                                                'vas_bg': 'Върховен административен съд',
                                                'constcourt_bg': 'Конституционен съд на Република '
                                                                 'България'}}},
 'gr': {'code': 'gr',
        'repo': 'gr-legal-mcp',
        'name': 'Greece',
        'group': 'EU Member State',
        'citation_example': 'ECLI:EL:AREIOSPAGOS:2024:100 or ΦΕΚ A 10/2024',
        'leg_name': 'National Printing House (et.gr) & Kodiko / Gov.gr Legislation',
        'leg_url': 'https://www.et.gr',
        'case_name': 'Areios Pagos Supreme Civil & Criminal Court (areiospagos.gr) & Council of State '
                     '(adjustice.gr)',
        'case_url': 'https://www.areiospagos.gr',
        'courts': ['Άρειος Πάγος (Areios Pagos)',
                   'Συμβούλιο της Επικρατείας (Council of State)',
                   'Ελεγκτικό Συνέδριο'],
        'api_mode': 'eu_member_native',
        'code_upper': 'GR',
        'leg_human_url': 'https://www.et.gr',
        'case_human_url': 'https://www.areiospagos.gr',
        'court_hierarchy': {'tier_1_first_instance': 'Ειρηνοδικεία, Πρωτοδικεία (Courts of First Instance) & '
                                                     'Διοικητικά Πρωτοδικεία',
                            'tier_2_appellate_regional': '19 Εφετεία (Courts of Appeal: Athens, '
                                                         'Thessaloniki, Piraeus, Patras, Larissa, Crete, '
                                                         'Aegean, etc.) & Διοικητικά Εφετεία',
                            'tier_3_supreme_constitutional': 'Άρειος Πάγος (Supreme Civil & Criminal Court), '
                                                             'Συμβούλιο της Επικρατείας (Council of State) & '
                                                             'Ελεγκτικό Συνέδριο',
                            'tiered_database_name': 'OSDDY-PP / Adjustice.gr & AreiosPagos.gr National '
                                                    'Judicial Portals',
                            'tiered_database_url': 'https://www.areiospagos.gr',
                            'sub_portals': {'areios_pagos': 'https://www.areiospagos.gr',
                                            'adjustice_admin_courts': 'http://www.adjustice.gr',
                                            'solon_courts': 'https://www.solon.gov.gr'}},
        'archive_profile': {'leg_sites': ['et.gr', 'kodiko.gr', 'hellenicparliament.gr'],
                            'leg_keywords': 'Νόμος OR Προεδρικό Διάταγμα ΦΕΚ',
                            'case_sites': ['areiospagos.gr', 'adjustice.gr', 'ste.gr', 'dsanet.gr'],
                            'case_keywords': 'Απόφαση νομολογία',
                            'tier_keywords': {'first_instance': 'Πρωτοδικείο OR Ειρηνοδικείο απόφαση',
                                              'appellate_regional': 'Εφετείο απόφαση',
                                              'supreme_constitutional': 'Άρειος Πάγος OR Συμβούλιο της '
                                                                        'Επικρατείας ΣτΕ απόφαση'},
                            'sub_court_names': {'efeteio_athinon': 'Εφετείο Αθηνών',
                                                'efeteio_thessalonikis': 'Εφετείο Θεσσαλονίκης',
                                                'efeteio_peiraios': 'Εφετείο Πειραιώς',
                                                'efeteio_patron': 'Εφετείο Πατρών',
                                                'efeteio_larisas': 'Εφετείο Λάρισας',
                                                'areios_pagos': 'Άρειος Πάγος',
                                                'ste_gr': 'Συμβούλιο της Επικρατείας'}}},
 'cy': {'code': 'cy',
        'repo': 'cy-legal-mcp',
        'name': 'Cyprus',
        'group': 'EU Member State',
        'citation_example': 'ECLI:CY:AD:2024:10 or Cap. 149',
        'leg_name': 'CyLaw - Cyprus Bar Association Official Legal Portal (cylaw.org)',
        'leg_url': 'https://www.cylaw.org',
        'case_name': 'CyLaw Judgments Database (Supreme Constitutional Court & Supreme Court of Cyprus)',
        'case_url': 'https://www.cylaw.org',
        'courts': ['Ανώτατο Συνταγματικό Δικαστήριο',
                   'Ανώτατο Δικαστήριο Κύπρου',
                   'Εφετείο (Court of Appeal)'],
        'api_mode': 'eu_member_native',
        'code_upper': 'CY',
        'leg_human_url': 'https://www.cylaw.org',
        'case_human_url': 'https://www.cylaw.org',
        'court_hierarchy': {'tier_1_first_instance': 'Επαρχιακά Δικαστήρια (6 District Courts: Nicosia, '
                                                     'Limassol, Larnaca, Paphos, Famagusta, Kyrenia), '
                                                     'Διοικητικό Δικαστήριο, Εμπορικό Δικαστήριο & '
                                                     'Δικαστήριο Εργατικών Διαφορών',
                            'tier_2_appellate_regional': 'Εφετείο Κύπρου (Court of Appeal of Cyprus — Civil, '
                                                         'Criminal & Administrative Appeals)',
                            'tier_3_supreme_constitutional': 'Ανώτατο Συνταγματικό Δικαστήριο (Supreme '
                                                             'Constitutional Court) & Ανώτατο Δικαστήριο '
                                                             'Κύπρου (Supreme Court of Cyprus)',
                            'tiered_database_name': 'CyLaw Open Legal Database (cylaw.org — District Courts, '
                                                    'Administrative Court, Court of Appeal & Supreme Courts)',
                            'tiered_database_url': 'https://www.cylaw.org',
                            'sub_portals': {'cylaw_all_tiers': 'https://www.cylaw.org'}},
        'archive_profile': {'leg_sites': ['cylaw.org', 'mof.gov.cy'],
                            'leg_keywords': 'Νόμος OR Cap. CyLaw',
                            'case_sites': ['cylaw.org', 'supremecourt.gov.cy'],
                            'case_keywords': 'Απόφαση Εφετείο OR Ανώτατο Δικαστήριο OR Επαρχιακό Δικαστήριο',
                            'tier_keywords': {'first_instance': 'Επαρχιακό Δικαστήριο OR Διοικητικό '
                                                                'Δικαστήριο απόφαση site:cylaw.org',
                                              'appellate_regional': 'Εφετείο Κύπρου απόφαση site:cylaw.org',
                                              'supreme_constitutional': 'Ανώτατο Συνταγματικό Δικαστήριο OR '
                                                                        'Ανώτατο Δικαστήριο απόφαση '
                                                                        'site:cylaw.org'},
                            'sub_court_names': {}}},
 'mt': {'code': 'mt',
        'repo': 'mt-legal-mcp',
        'name': 'Malta',
        'group': 'EU Member State',
        'citation_example': 'ECLI:MT:CA:2024:100 or Cap. 16',
        'leg_name': 'Legislation Malta Official Portal (legislation.mt)',
        'leg_url': 'https://legislation.mt',
        'case_name': 'eCourts Malta Judgments Online (ecourts.gov.mt/onlineservices/Judgements)',
        'case_url': 'https://ecourts.gov.mt/onlineservices/Judgements',
        'courts': ['Constitutional Court of Malta',
                   'Court of Appeal (Qorti tal-Appell)',
                   'Civil Court / Commercial Section'],
        'api_mode': 'eu_member_native',
        'code_upper': 'MT',
        'leg_human_url': 'https://legislation.mt',
        'case_human_url': 'https://ecourts.gov.mt/onlineservices/Judgements',
        'court_hierarchy': {'tier_1_first_instance': 'Court of Magistrates (Malta & Gozo), Civil Court '
                                                     '(First Hall, Commercial Section, Family Section) & '
                                                     'Administrative Review Tribunal',
                            'tier_2_appellate_regional': 'Court of Appeal (Qorti tal-Appell — Superior & '
                                                         'Inferior Jurisdiction) & Court of Criminal Appeal',
                            'tier_3_supreme_constitutional': 'Constitutional Court of Malta (Qorti '
                                                             'Kostituzzjonali)',
                            'tiered_database_name': 'eCourts Malta Judgments Online (ecourts.gov.mt — '
                                                    'Magistrates, Civil, Commercial, Appellate & '
                                                    'Constitutional Courts)',
                            'tiered_database_url': 'https://ecourts.gov.mt/onlineservices/Judgements',
                            'sub_portals': {'ecourts_mt_all_tiers': 'https://ecourts.gov.mt/onlineservices/Judgements'}},
        'archive_profile': {'leg_sites': ['legislation.mt', 'justiceservices.gov.mt'],
                            'leg_keywords': 'Act OR Subsidiary Legislation Cap. Malta',
                            'case_sites': ['ecourts.gov.mt', 'justiceservices.gov.mt', 'legislation.mt'],
                            'case_keywords': 'Sentenza OR Judgment Qorti Malta',
                            'tier_keywords': {'first_instance': 'Civil Court First Hall OR Court of '
                                                                'Magistrates Malta judgment sentenza',
                                              'appellate_regional': 'Court of Appeal Qorti tal-Appell Malta '
                                                                    'judgment sentenza',
                                              'supreme_constitutional': 'Constitutional Court Qorti '
                                                                        'Kostituzzjonali Malta judgment '
                                                                        'sentenza'},
                            'sub_court_names': {}}}}
