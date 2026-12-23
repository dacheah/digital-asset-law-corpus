"""Domain configuration for the digital-asset-law-corpus derived concept layer.

Everything domain-specific used by scripts/build_derived.py lives here. The concept
vocabulary describes what a provision is *about* without taking a position on policy,
validity or comparative quality. Derived output is unofficial.

Keyword matching
----------------
Terms are matched case-insensitively at word boundaries. An unstarred term must match a
whole word (``(?<!\\w)term(?!\\w)``). A term ending in ``*`` is a stem and must begin at a
word boundary but may take trailing word characters (for example ``segregat*`` matches
"segregated" and "segregation", not "desegregation"). Terms in CJK scripts have no word
boundaries and are matched as literal substrings.

F1 coverage policy (Option A, decided 2026-12-23)
------------------------------------------------
Concept tagging and the canonical concept index are scoped to records whose language has
keyword support. The 14 canonical records in Arabic, Simplified Chinese, Japanese, Korean,
Thai and Vietnamese are intentionally outside concept-index coverage: they are recorded
without tags and excluded from the index. Their empty tags mean "out of scope", not
missing data. Expanding coverage requires a new documented policy decision and review;
``UNTAGGED_LANGUAGES`` keeps a rebuild from silently broadening the index.

F4 canonical-language policy (Option A, decided 2026-12-23)
------------------------------------------------------------
Tags are language-specific: they describe keyword matches in one recorded language version
and are not comparable across languages. The canonical concept index uses one canonical
language per instrument through ``CANONICAL_VERSION`` — German for the Swiss multilingual
instruments, English for the Hong Kong and Maltese instruments, and the sole recorded
language for single-language instruments. Parallel language versions remain in their record
files and may carry their own keyword tags, but stay outside the canonical index; tags are
not propagated between versions. Changing the canonical map or propagating tags requires a
new documented policy decision, alignment evidence and review.
"""

VOCAB = {
    "scope_and_definitions": "Provisions stating what the instrument covers, its purpose or application, and the meaning of defined terms.",
    "token_classification": "Provisions classifying, defining or bringing within scope crypto-assets, stablecoins, virtual assets, tokens and related digital representations.",
    "issuance_and_authorisation": "Provisions on issuing, offering, registering, licensing or authorising tokens, services or market participants.",
    "reserves_and_redemption": "Provisions on backing or reserve assets and on redemption or repayment obligations.",
    "custody_and_safeguarding": "Provisions on holding, safeguarding, segregating or administering client assets and related property.",
    "market_conduct_and_platforms": "Provisions on trading platforms, market conduct, disclosure to clients, advertising and orderly markets.",
    "prudential_and_risk": "Provisions on capital, liquidity, risk management, governance and other prudential requirements.",
    "supervision_and_perimeter": "Provisions establishing supervisory authorities, their powers and the perimeter of regulated activity.",
    "disclosure_and_reporting": "Provisions requiring reporting, notification, publication or disclosure to authorities or the public.",
    "enforcement_and_penalties": "Provisions establishing offences, sanctions, fines, imprisonment and enforcement measures.",
    "aml_vasp_interface": "Provisions on money laundering, terrorist financing, customer due diligence, sanctions screening or the VASP interface.",
}

# Keyword fallback: concept -> literal terms, with a trailing "*" marking a stem.
KW = {
    "scope_and_definitions": [
        "definition*", "interpretation*", "meaning*", "scope*", "applies", "defined",
        "begriff*", "définition*", "definizion*", "釋義", "定義", "涵義", "含义", "适用",
    ],
    "token_classification": [
        "stablecoin*", "virtual asset*", "crypto*", "digital representation*",
        "distributed ledger*", "dlt*", "registerwert*", "token*", "jeton*", "getton*",
        "虛擬資產", "穩定幣", "代幣", "数字", "數字", "令牌",
    ],
    "issuance_and_authorisation": [
        "licence*", "license*", "authorisation*", "authorization*", "permit*",
        "registration*", "authorised*", "authorized*", "issue*", "issuance*",
        "bewilligung*", "autorisation*", "autorizzazione*", "牌照", "許可", "發牌",
        "授權", "授权", "许可",
    ],
    "reserves_and_redemption": [
        "reserve*", "redemption*", "redeem*", "backing", "réserve*", "rimborso",
        "儲備", "储备", "贖回", "赎回", "deckung*",
    ],
    "custody_and_safeguarding": [
        "custody", "safekeep*", "segregat*", "client asset*", "trust*", "verwahrung*",
        "garde*", "custodia", "託管", "保管", "客戶資產", "客户资产",
    ],
    "market_conduct_and_platforms": [
        "trading", "platform*", "exchange*", "market*", "advertis*", "conduct*",
        "handelsplatz*", "plateforme*", "piattaforma*", "交易平台", "市場", "市场",
        "廣告", "广告",
    ],
    "prudential_and_risk": [
        "capital*", "risk*", "prudential", "liquidity*", "own fund*", "eigenmittel*",
        "fonds propres", "capitale*", "資本", "资本", "風險", "风险", "審慎", "审慎",
        "流動性", "流动性",
    ],
    "supervision_and_perimeter": [
        "monetary authority*", "commission*", "supervis*", "investigation*", "power*",
        "aufsicht*", "autorité*", "vigilanza", "證監會", "证监会", "金融管理專員",
        "金融管理专员", "監管", "监管", "調查", "调查",
    ],
    "disclosure_and_reporting": [
        "report*", "disclos*", "notif*", "publish*", "bericht*", "rapport*", "relazione*",
        "報告", "报告", "披露", "通知", "公布",
    ],
    "enforcement_and_penalties": [
        "offence*", "offense*", "penalty", "fine*", "imprison*", "sanction*",
        "enforcement*", "strafe*", "infraction*", "sanzione*", "罪行", "罰款", "罚款",
        "監禁", "制裁", "執法", "执法",
    ],
    "aml_vasp_interface": [
        "money laundering*", "terrorist financing*", "anti-money*", "cdd", "vasp*",
        "blanchiment*", "riciclaggio", "洗錢", "洗钱", "恐怖分子", "資金籌集", "资金筹集",
    ],
}

# F1 coverage policy (Option A, decided 2026-12-23): records in these languages are
# intentionally outside concept-index coverage; empty tags mean "out of scope", not missing.
UNTAGGED_LANGUAGES = {"ar", "zh-Hans", "ja", "ko", "th", "vi"}

# F4 canonical-language policy (Option A, decided 2026-12-23): tags are language-specific
# and not comparable across versions; this map selects the single canonical-language index.
# German for the Swiss multilingual instruments; English for Hong Kong and Malta.
CANONICAL_VERSION = {
    "ae/decision/cabinet-va-2022": "2022-12-12",
    "ae/decision/cma-virtual-assets-2026": "2026-03-08",
    "ae/law/virtual-assets-dubai-2022": "2022-02-28",
    "ae/regulation/cbuae-payment-token-services-2024": "2024-08-31",
    "au/act/digital-assets-framework-2026": "2026-04-08",
    "br/lei/virtual-assets-framework-2022": "2022-12-21",
    "br/resolucao/bcb-519-2025": "2025-11-10",
    "br/resolucao/bcb-520-2025": "2025-11-10",
    "br/resolucao/bcb-521-2025": "2025-11-10",
    "ch/act/co-ledger-securities": "2026-10-01_de",
    "ch/act/dlt-2020": "2020-09-25_de",
    "ch/act/finfrag-dlt-facility": "2024-02-01_de",
    "cn/notice/virtual-currency-risks-2026": "2026-02-06",
    "cn/notice/virtual-currency-trading-2021": "2021-09-15",
    "difc/law/digital-assets-2024": "2024-03-08",
    "eu/corrigendum/mica-r03-2024": "2024-05-02",
    "eu/regulation/mica-2023": "2023-06-09",
    "eu/regulation/mica-its-whitepaper-2024": "2024-11-29",
    "eu/regulation/mica-rts-complaints-2025": "2024-10-01",
    "eu/regulation/mica-rts-conflicts-2025": "2025-02-27",
    "eu/regulation/mica-rts-liquidity-2025": "2025-06-27",
    "eu/regulation/mica-rts-market-abuse-2025": "2025-04-29",
    "eu/regulation/mica-rts-ownfunds-2025": "2024-12-13",
    "hk/ordinance/amlo-va-services-2022": "2026-09-24_en",
    "hk/ordinance/stablecoins-2025": "2026-09-10_en",
    "id/regulation/ojk-27-2024": "2024-12-12",
    "jp/act/payment-services-2009": "2026-07-09",
    "jp/order/crypto-asset-exchange-2017": "2026-06-01",
    "jp/order/epi-exchange-2023": "2026-06-01",
    "kr/act/virtual-asset-user-protection-2023": "2024-07-19",
    "kr/decree/vaupa-enforcement-2024": "2025-04-23",
    "kr/regulation/vaupa-fsc-supervision-2024": "2024-07-19",
    "li/act/tvtg-2019": "2025-02-01",
    "mt/act/vfaa-2018": "2025-05-16_en",
    "mx/ley/fintech-2018": "2025-11-14",
    "ph/circular/bsp-vasp-1108-2021": "2021-01-21",
    "sg/act/fsma-2022-dtsp": "2025-06-30",
    "sg/act/payment-services-2019": "2026-07-09",
    "th/decree/digital-asset-businesses-2561": "2018-05-13",
    "tr/law/capital-markets-crypto-7518-2024": "2024-07-02",
    "uk/regulations/fsma-cryptoassets-2026": "2026-02-04",
    "us/forms/occ-genius-ps01-instructions-2026": "2026-06-11",
    "us/forms/occ-genius-ps02-instructions-2026": "2026-06-11",
    "us/forms/occ-genius-reporting-2026": "2026-06-11",
    "us/rule/occ-payment-stablecoins-2026": "2026-03-02",
    "us/statute/genius-act-2025": "2025-07-18",
    "vn/law/digital-technology-industry-2025": "2025-06-14",
    "za/notice/crypto-asset-financial-product-2022": "2022-10-19",
}

GENERATOR = "build_derived.py (word-boundary keyword fallback)"
CONFIDENCE_NOTE = "Rule-based keyword match at word boundaries; unreviewed, expect false positives and misses."
