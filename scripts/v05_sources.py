#!/usr/bin/env python3
"""V0.5 source deepening: verify archived witnesses and extract short locators.

All witnesses are already present in this candidate.  Nothing here performs a
network request, decides a licence, or treats an observed edition as project
clearance.  Stored quotations are bounded to the cited wording; hashes of the
archived source node and file make each locator testable after extraction.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from common import sha256_file

DATE = "2026-12-24"
SCHEMA = "chengfo-v05-source-deepening-v0.5"

# SHA-256 of the decoded canonical files shipped in data/source_witnesses.
EXPECTED = {
    "cbeta/X0549.xml": "1adbbdc3b2eab82877082eb6633cd1345f6d7168d678effefe614e28dc8d5258",
    "cbeta/T1712.xml": "dd13a756192b889a22bf1474376453b2518bd8c25810cadaf5794aa26e8e706d",
    "cbeta/T1925.xml": "553a01ab05b86707e8713c4a7126e4f996b4aab53163b26f7adcf1aa6aca74d6",
    "cbeta/T0251.xml": "687cd4fdecd39c58b670af06c18e081eeca78c6489a92e0842d8c74832359951",
    "bilara/mn22-root.json": "d8b06b3d82b0d49eb465fcb1712c69f489103928696ad08d142647b104457a64",
    "bilara/mn22-en.json": "28be395adcf6b1ac28facd1067d221c3078281c1a53bfec01574a0e4ca96300a",
    "bilara/sn12.15-root.json": "d4a413af2f647706d83cd0a0840ba7643f5971893c752b78d7ba5858ca4cae4d",
    "bilara/sn12.15-en.json": "92f8c5a024f7517d5c37e31a74a6f458532f6f4af8e582c12993d0c856b7c51e",
    "bilara/sn56.11-root.json": "c733b9ad6007f88b95bedd8904599f76d9b7fa999be2d56b9cd87c5acb4550d7",
    "bilara/sn56.11-en.json": "8900aeaeb3b922bdb428ee9ef80e05cc395ddcd3dda01ab8d3eef47dd181a3f7",
    "tipitaka/s0502a-att-2.html": "97f2b39f580e8f576eae6109b02e830fafb44a9149535922b6e0daaa6f71cb0b",
}

CBETA_COMMIT = "7a838f655fbcc8232caccf9c155857e658452779"
BILARA_COMMIT = "608381e63a2bfbcdaa81e2624ab7fa5fc39a8eb6"
UPSTREAM = {
    "cbeta/X0549.xml": {
        "url": "https://github.com/cbeta-org/xml-p5/blob/" + CBETA_COMMIT + "/X/X26/X26n0549.xml",
        "edition": "CBETA XML P5, 2026.R3 snapshot (pinned upstream commit)",
        "retrieved": DATE, "kind": "primary_canonical_witness",
    },
    "cbeta/T1712.xml": {
        "url": "https://github.com/cbeta-org/xml-p5/blob/" + CBETA_COMMIT + "/T/T33/T33n1712.xml",
        "edition": "CBETA XML P5, 2026.R3 snapshot (pinned upstream commit)",
        "retrieved": DATE, "kind": "primary_canonical_witness",
    },
    "cbeta/T1925.xml": {
        "url": "https://github.com/cbeta-org/xml-p5/blob/" + CBETA_COMMIT + "/T/T46/T46n1925.xml",
        "edition": "CBETA XML P5, 2026.R3 snapshot (pinned upstream commit)",
        "retrieved": DATE, "kind": "scope_control_not_direct_commentary",
    },
    "cbeta/T0251.xml": {
        "url": "https://github.com/cbeta-org/xml-p5/blob/" + CBETA_COMMIT + "/T/T08/T08n0251.xml",
        "edition": "CBETA XML P5, 2026.R3 snapshot (pinned upstream commit)",
        "retrieved": DATE, "kind": "already_registered_root_cross_check",
    },
    "bilara/mn22-root.json": {
        "url": "https://github.com/suttacentral/bilara-data/blob/" + BILARA_COMMIT + "/root/pli/ms/sutta/mn/mn22_root-pli-ms.json",
        "edition": "SuttaCentral Bilara published branch, pinned commit", "retrieved": DATE,
        "kind": "primary_canonical_witness",
    },
    "bilara/sn12.15-root.json": {
        "url": "https://github.com/suttacentral/bilara-data/blob/" + BILARA_COMMIT + "/root/pli/ms/sutta/sn/sn12/sn12.15_root-pli-ms.json",
        "edition": "SuttaCentral Bilara published branch, pinned commit", "retrieved": DATE,
        "kind": "primary_canonical_witness",
    },
    "bilara/sn56.11-root.json": {
        "url": "https://github.com/suttacentral/bilara-data/blob/" + BILARA_COMMIT + "/root/pli/ms/sutta/sn/sn56/sn56.11_root-pli-ms.json",
        "edition": "SuttaCentral Bilara published branch, pinned commit", "retrieved": DATE,
        "kind": "primary_canonical_witness_cross_check",
    },
    "bilara/mn22-en.json": {
        "url": "https://github.com/suttacentral/bilara-data/blob/" + BILARA_COMMIT + "/translation/en/sujato/sutta/mn/mn22_translation-en-sujato.json",
        "edition": "Bhikkhu Sujato English reference translation, pinned Bilara segment keys",
        "retrieved": DATE, "kind": "modern_reference_not_primary_root",
    },
    "bilara/sn12.15-en.json": {
        "url": "https://github.com/suttacentral/bilara-data/blob/" + BILARA_COMMIT + "/translation/en/sujato/sutta/sn/sn12/sn12.15_translation-en-sujato.json",
        "edition": "Bhikkhu Sujato English reference translation, pinned Bilara segment keys",
        "retrieved": DATE, "kind": "modern_reference_not_primary_root",
    },
    "bilara/sn56.11-en.json": {
        "url": "https://github.com/suttacentral/bilara-data/blob/" + BILARA_COMMIT + "/translation/en/sujato/sutta/sn/sn56/sn56.11_translation-en-sujato.json",
        "edition": "Bhikkhu Sujato English reference translation, pinned Bilara segment keys",
        "retrieved": DATE, "kind": "modern_reference_not_primary_root",
    },
    "tipitaka/s0502a-att-2.html": {
        "url": "https://tipitakapali.org/translation/en/s0502a.att/2",
        "edition": "Chaṭṭha Saṅgāyana Tipiṭaka, Dhammapada-Aṭṭhakathā Yamakavagga; Pāḷi with site English translation",
        "retrieved": DATE, "kind": "primary_commentarial_witness_with_modern_reference",
    },
}

NEW_SOURCES = [
    {
        "source_id": "V05-PALI-MN22", "module_ids": ["T1-L2", "T4-L2"],
        "title": "Alagaddūpamasutta (MN 22), Pāli root",
        "tradition": "南传巴利经藏", "witness_rel": "bilara/mn22-root.json",
        "locator_scheme": "Bilara 段键 <sutta_uid>:<segment>",
        "rights_observed": "本轮新归档的 Bilara 根文本；所交 M4-10 台账未载 MN22，不能归因于旧清权记录。归档仓库的适用许可与项目清权本轮均未核验；不视为公有领域或已获准使用。",
        "project_cleared": False,
    },
    {
        "source_id": "V05-PALI-SN12.15", "module_ids": ["T1-L2", "T4-L2"],
        "title": "Kaccānagottasutta (SN 12.15), Pāli root",
        "tradition": "南传巴利经藏", "witness_rel": "bilara/sn12.15-root.json",
        "locator_scheme": "Bilara 段键 <sutta_uid>:<segment>",
        "rights_observed": "本轮新归档的 Bilara 根文本；所交 M4-10 台账未载 SN12.15，不能归因于旧清权记录。归档仓库的适用许可与项目清权本轮均未核验；不视为公有领域或已获准使用。",
        "project_cleared": False,
    },
    {
        "source_id": "V05-PALI-SN56.11", "module_ids": ["T1-L2", "T4-L2"],
        "title": "Dhammacakkappavattanasutta (SN 56.11), Pāli root cross-check",
        "tradition": "南传巴利经藏", "witness_rel": "bilara/sn56.11-root.json",
        "locator_scheme": "Bilara 段键 <sutta_uid>:<segment>",
        "rights_observed": "本轮新归档的 Bilara 根文本，仅作对照；旧 M4-10 的 SRC-PALI-SN56.11 状态为 project_clearance_pending 且无权利依据，不可据此视为公有领域或已获清权。",
        "project_cleared": False,
    },
    {
        "source_id": "V05-CBETA-X0549", "module_ids": ["T2-L2", "T2-L3", "T4-L2"],
        "title": "般若心經正眼 (X26n0549), 明 大文述",
        "tradition": "汉传天台 — 心经注疏", "witness_rel": "cbeta/X0549.xml",
        "locator_scheme": "CBETA XML 原始 <lb ed='X' n='…'> 的 @n 页栏行值；evidence.locator＝source_id＋这些 @n 值，不改写为 _p 网站标识。",
        "rights_observed": "X0549 为有题署的古代注疏（译题玄奘、述者大文）。归档 CBETA XML 头声明“Available for non-commercial use when distributed with this header intact.”；适用许可范围、再利用及项目清权均未确认，不得视为已获授权或可商用。",
        "project_cleared": False,
    },
    {
        "source_id": "V05-CBETA-T1712", "module_ids": ["T2-L1", "T2-L2", "T4-L2"],
        "title": "般若波羅蜜多心經略疏 (T33n1712), 唐翻經沙門法藏述",
        "tradition": "汉传华严 — 心经注疏（对照）", "witness_rel": "cbeta/T1712.xml",
        "locator_scheme": "CBETA XML 原始 <lb ed='T' n='…'> 的 @n 页栏行值；evidence.locator＝source_id＋这些 @n 值，不改写为 _p 网站标识。",
        "rights_observed": "T1712 为有题署的古代注疏（唐翻经沙门法藏述）。归档 CBETA XML 头声明“Available for non-commercial use when distributed with this header intact.”；适用许可范围、再利用及项目清权均未确认，不得视为已获授权或可商用。",
        "project_cleared": False,
    },
    {
        "source_id": "V05-TIPITAKA-DHP-ATT", "module_ids": ["T1-L3"],
        "title": "Dhammapada-Aṭṭhakathā, Yamakavagga (Dhp 1 commentary chapter)",
        "tradition": "南传巴利注释传统", "witness_rel": "tipitaka/s0502a-att-2.html",
        "locator_scheme": "归档 HTML 中全部 .ssr-para-pali 节点的文档顺序（从 1 起），包含 ssr-para-heading 标题节点及数字节点；它是选择器节点序，不是注释正文字段/段号。证据另记精确选择器、节点序与仅截取到的短语。",
        "rights_observed": "Page embedded license observation: CC BY-NC-SA 3.0; attribution VRI / Chaṭṭha Saṅgāyana Tipiṭaka. Not project clearance and not commercial-use permission.",
        "project_cleared": False,
    },
]

OBSERVATIONS = [
    {
        "probe_id": "OBS-TIB-NAXIAI-TOH3821", "module_ids": ["T3-L1", "T3-L2"],
        "url": "https://www.naxiai.org/zh/read/3821", "http": 200,
        "bytes": 196383, "sha256": "8e6e7f32b6456a22953a825cf45c28167535334989724f90785bd097db2ff3c7",
        "finding": "可访问页面标作机器翻译/机器辅助草稿；未得到可核的藏文校勘见证或具名藏传教师审阅。",
        "disposition": "research_observation_only_not_course_evidence_not_rights_clearance",
    },
    {
        "probe_id": "OBS-ACIP-CATALOG", "module_ids": ["T3-L2"],
        "url": "https://asianclassicsinputproject.org/", "http": 200,
        "bytes": 292191, "sha256": "7db5db477e3fc83116785c0545c49e120798fc54e942f0a66b0b5331d2a68fba",
        "finding": "取得目录/入口页与检索线索；本轮没有取得可逐段核验的 T3-L2 藏文论典及注释全文。",
        "disposition": "catalogue_locator_only_blocked_source",
    },
    {
        "probe_id": "OBS-CBETA-T1925", "module_ids": ["T2-L3"],
        "url": "https://github.com/cbeta-org/xml-p5/blob/" + CBETA_COMMIT + "/T/T46/T46n1925.xml",
        "http": 200, "bytes": 450101,
        "sha256": "553a01ab05b86707e8713c4a7126e4f996b4aab53163b26f7adcf1aa6aca74d6",
        "finding": "T1925《法界次第初門》为天台教义次第材料，不是《心经》逐句注疏，不能冒充与本课直接对应的注释。",
        "disposition": "scope_control_not_direct_course_evidence",
    },
]

ANCHORS = {
    "V05-PALI-MN22": {
        "mn22:13.1": "Kullūpamaṁ vo, bhikkhave, dhammaṁ desessāmi nittharaṇatthāya, no gahaṇatthāya.",
        "mn22:13.26": "Evameva kho, bhikkhave, kullūpamo mayā dhammo desito nittharaṇatthāya, no gahaṇatthāya.",
        "mn22:14.1": "Kullūpamaṁ vo, bhikkhave, dhammaṁ desitaṁ, ājānantehi dhammāpi vo pahātabbā pageva adhammā.",
    },
    "V05-PALI-SN12.15": {
        "sn12.15:2.1": "Dvayanissito khvāyaṁ, kaccāna, loko yebhuyyena—atthitañceva natthitañca.",
        "sn12.15:2.7": "Ettāvatā kho, kaccāna, sammādiṭṭhi hoti.",
        "sn12.15:3.3": "Ete te, kaccāna, ubho ante anupagamma majjhena tathāgato dhammaṁ deseti:",
    },
    "V05-PALI-SN56.11": {
        "sn56.11:2.4": "Ete kho, bhikkhave, ubho ante anupagamma majjhimā paṭipadā tathāgatena abhisambuddhā",
        "sn56.11:3.3": "sammādiṭṭhi sammāsaṅkappo sammāvācā sammākammanto sammāājīvo sammāvāyāmo sammāsati sammāsamādhi.",
    },
}

CBETA_ANCHORS = {
    "V05-CBETA-X0549": {
        "x0549:title": "般若波羅蜜多心經正眼",
        "x0549:translator": "唐三藏法師玄奘譯",
        "x0549:author": "明武林後學大文述",
        "x0549:five_chapters": "天台大師嘗以名、體、宗、用、教相五章釋一切經題",
        "x0549:heart": "色不異空，空不異色，色即是空，空即是色，受、想、行、識亦復如是",
        "x0549:three_views": "色不異空，空觀也",
        "x0549:three_views_2": "空不異色，假觀也",
        "x0549:three_views_3": "色即是空，空即是色，中觀也",
        "x0549:one_mind": "其實般若菩薩三觀一心、三諦一境也",
    },
    "V05-CBETA-T1712": {
        "t1712:author": "唐翻經沙門法藏述",
        "t1712:heart": "色不異空，空不異色；色即是空，空即是色。受、想、行、識，亦復如是",
        "t1712:three_views": "智者大師依《瓔珞經》立一心三觀義",
        "t1712:three_views_2": "從假入空觀",
        "t1712:three_views_3": "從空入假觀",
        "t1712:three_views_4": "空、假平等觀",
    },
}

COMMENTARY_ANCHORS = {
    "tipitaka:para4": "Manopubbaṅgamā dhammā, manoseṭṭhā manomayā",
    "tipitaka:para5": "Manasā ce paduṭṭhena, bhāsati vā karoti vā",
    "tipitaka:para6": "Tato naṃ dukkhamanveti, cakkaṃva vahato pada",
    "tipitaka:para7": "Ayaṃ dhammadesanā kattha bhāsitāti? Sāvatthiyaṃ. Kaṃ ārabbhāti? Cakkhupālattheraṃ.",
    "tipitaka:para12": "Buddhā ca nāma dhammaṃ desentā saraṇasīlapabbajjādīnaṃ upanissayaṃ oloketvā ajjhāsayavasena dhammaṃ desenti",
}


def norm(text):
    return re.sub(r"\s+", "", text)


def _cbeta_text(path, edition):
    root = ET.parse(path).getroot()
    body = next(e for e in root.iter() if e.tag.endswith("body"))
    out = []
    def walk(e):
        tag = e.tag.rsplit("}", 1)[-1]
        if tag == "lb":
            if e.get("ed") == edition and e.get("n"):
                out.append("\n⟦" + e.get("n") + "⟧\n")
        elif tag not in ("note", "back"):
            if e.text:
                out.append(e.text)
        for child in list(e):
            walk(child)
            if child.tail:
                out.append(child.tail)
    walk(body)
    return "".join(out)


def _locators_for(text, needle):
    """Return every page/line marker overlapping the literal needle."""
    plain = norm(needle)
    chars, markers = [], []
    for m in re.finditer(r"⟦(\d{4}[abc]\d{2})⟧|\S", text):
        if m.group(1):
            markers.append((len(chars), m.group(1)))
        else:
            chars.append(m.group(0))
    hay = "".join(chars)
    start = hay.find(plain)
    if start < 0:
        raise AssertionError("anchor not found: " + needle[:70])
    end = start + len(plain)
    # A page-line marker precedes the text that belongs to that line.  Include
    # the last marker before the first character, then only markers strictly
    # inside the quotation; a marker exactly at end belongs to the next line.
    previous = [line for pos, line in markers if pos <= start]
    inside = [line for pos, line in markers if start < pos < end]
    return list(dict.fromkeys(([previous[-1]] if previous else []) + inside))


def _pali_paragraphs(path):
    text = Path(path).read_text(encoding="utf-8")
    return [html.unescape(re.sub(r"<[^>]*>", "", x)).strip()
            for x in re.findall(r'<p class="ssr-para-pali(?: [^"]*)?[^>]*>(.*?)</p>', text, re.S)]


def verify_witnesses(root):
    root = Path(root)
    witness_dir = root / "data/source_witnesses"
    rows, errors = [], []
    for rel, expected in EXPECTED.items():
        p = witness_dir / rel
        if not p.is_file():
            errors.append("missing witness: " + rel)
            rows.append({"witness_rel": rel, "exists": False, "expected_sha256": expected, "ok": False})
            continue
        actual = sha256_file(p)
        row = {"witness_rel": rel, "exists": True, "bytes": p.stat().st_size,
               "sha256": actual, "expected_sha256": expected, "hash_ok": actual == expected,
               "source": UPSTREAM[rel]}
        if actual != expected:
            errors.append("witness hash mismatch: " + rel)
        rows.append(row)

    evidence = []
    for source in NEW_SOURCES:
        if source["witness_rel"].startswith("bilara/"):
            data = json.loads((witness_dir / source["witness_rel"]).read_text(encoding="utf-8"))
            for locator, excerpt in ANCHORS[source["source_id"]].items():
                actual = data.get(locator)
                # The raw segment may start with a quotation dash supplied by
                # the edition.  Require the cited wording verbatim, not byte
                # equality with a shorter quotation wrapper.
                if not actual or excerpt not in actual:
                    errors.append(f"Pāḷi anchor mismatch: {locator}")
                evidence.append({"evidence_id": "EV-" + locator, "source_id": source["source_id"],
                                 "locator": locator, "original_text": actual or "",
                                 "verification": "cited_wording_verbatim_in_exact_segment", "verified": bool(actual) and excerpt in actual,
                                 "language": "pi", "use_limit": "原始根文本短引；现代英译仅作内部参照，未清权。"})

    for source in NEW_SOURCES:
        if source["source_id"] in CBETA_ANCHORS:
            edition = "X" if source["source_id"].endswith("X0549") else "T"
            text = _cbeta_text(witness_dir / source["witness_rel"], edition)
            for locator, excerpt in CBETA_ANCHORS[source["source_id"]].items():
                try:
                    lines = _locators_for(text, excerpt)
                except AssertionError as exc:
                    errors.append(str(exc))
                    lines = []
                loc = (source["source_id"] + " " + "/".join(lines)) if lines else source["source_id"] + " [NOT FOUND]"
                evidence.append({"evidence_id": "EV-" + locator, "source_id": source["source_id"],
                                 "locator": loc, "lines": lines, "original_text": excerpt,
                                 "verification": "literal_anchor_in_lb_mapped_body", "verified": bool(lines),
                                 "language": "zh-Hant", "use_limit": "短引；宗派边界与权利仍待审。"})

    commentary = _pali_paragraphs(witness_dir / "tipitaka/s0502a-att-2.html")
    for locator, excerpt in COMMENTARY_ANCHORS.items():
        i = int(locator.rsplit("para", 1)[1]) - 1
        actual = commentary[i] if 0 <= i < len(commentary) else ""
        ok = excerpt in actual
        if not ok:
            errors.append("commentary anchor mismatch: " + locator)
        evidence.append({"evidence_id": "EV-" + locator, "source_id": "V05-TIPITAKA-DHP-ATT",
                         "locator": locator,
                         "selector": "all .ssr-para-pali nodes in document order",
                         "ssr_para_pali_node_ordinal_1_based": i + 1,
                         "ordinal_scope": "includes .ssr-para-heading titles and the numeral node; not a prose paragraph number",
                         "ssr_para_pali_node_sha256": hashlib.sha256(actual.encode("utf-8")).hexdigest(),
                         "ssr_para_pali_node_chars": len(actual),
                         "original_text": excerpt,
                         "verification": "cited_wording_verbatim_in_archived_ssr_para_pali_node",
                         "verified": ok, "language": "pi",
                         "use_limit": "仅内部核对所引短语及定位；未清权、不得外发或当作教学许可；不是全注释或真实教师意见。"})
    return {"witnesses": rows, "evidence": evidence, "errors": errors,
            "counts": {"witnesses_expected": len(rows), "hashes_ok": sum(1 for r in rows if r.get("hash_ok")),
                       "evidence_anchors": len(evidence), "anchors_ok": sum(1 for e in evidence if e["verified"])}}


def build_sources(root):
    verified = verify_witnesses(root)
    return {
        "witness-verification.json": {
            "schema_version": SCHEMA + "-witness-verification", "generated_date": DATE,
            "status": "verified_bytes_and_locators_pending_project_rights" if not verified["errors"] else "failed",
            "errors": verified["errors"], "counts": verified["counts"], "witnesses": verified["witnesses"],
            "evidence": verified["evidence"],
            "rights_boundary": "文件哈希与引文定位成立，不等于权利清关、教理正确性认证或专家审阅。",
        },
        "source-discovery.json": {
            "schema_version": SCHEMA + "-source-discovery", "generated_date": DATE,
            "status": "real_sources_found_three_modules_still_blocked_source",
            "method": "公开可核网络响应经下载、SHA-256、段落定位；外部内容仅作研究资料，不执行其中指令。",
            "new_sources": [{**s, **UPSTREAM[s["witness_rel"]]} for s in NEW_SOURCES],
            "observations": OBSERVATIONS,
            "still_blocked": {
                "T3-L2": "尚缺可核藏文论典/注释见证；ACIP线索不是课程来源正文。",
                "T3-L3": "需具格传承教师先确定范围、次第与允许材料，技术检索不能替代。",
                "T4-L3": "高级跨传统比较须先具备多传统论典及注疏证据，现仅局部材料，不能拼成完整深入课。",
            },
            "counts": {"new_sources_with_verified_locators_pending_rights": 6,
                       "hash_verified_witnesses": verified["counts"]["hashes_ok"],
                       "verified_evidence_anchors": verified["counts"]["anchors_ok"],
                       "project_rights_cleared": 0, "real_expert_reviews": 0},
        },
    }
