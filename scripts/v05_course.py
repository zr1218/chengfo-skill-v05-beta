#!/usr/bin/env python3
"""Four evidence-linked, limited internal course drafts added in V0.5.

The drafts are author-side study material.  They are not reviewed by a
qualified Buddhist scholar, not licensed for release, and not validated on
real learners.  No quotation from a modern translation is used as scripture.
"""
from __future__ import annotations

SCHEMA = "chengfo-v05-deepening-course-pack"
DATE = "2026-12-24"


def _mcq(item_id, prompt, options, answer, rationale, evidence):
    return {"item_id": item_id, "type": "single_choice", "prompt": prompt, "options": options,
            "answer_index": answer, "rationale": rationale, "evidence_ids": evidence,
            "grading": "作者侧客观答案；不代表人工语义评分或学习成效。"}


MODULES = [
    {
        "module_id": "T1-L2", "course_id": "V05-T1-L2", "title": "从筏喻到中道：初识缘起与正见",
        "tradition": "南传上座部 — 巴利经藏", "target_level": "中级（有限内部试点）",
        "estimated_minutes": 50, "review_status": "pending",
        "status": "limited_internal_draft_unreviewed",
        "prerequisites": ["已完成四圣谛的初学阅读，能区分苦、集、灭、道四个名称。", "愿意先读原文段落再作概括。"],
        "scope_boundary": "仅以 MN 22、SN 12.15、SN 56.11 三段巴利经文选读为限；不构成南传全部中级课程，也不替代禅师或学者指导。",
        "source_ids": ["V05-PALI-MN22", "V05-PALI-SN12.15", "V05-PALI-SN56.11"],
        "lessons": [{
            "lesson_id": "V05-T1-L2-L1", "title": "法如渡筏，正见离二边", "estimated_minutes": 50,
            "objectives": [
                {"objective_id": "V05-T1-L2-O1", "statement": "能用自己的话说明 MN 22 筏喻的要点：法是度过险处的手段，不应执取为可以随身背走的拥有物。", "evidence_ids": ["EV-mn22:13.1", "EV-mn22:13.26", "EV-mn22:14.1"]},
                {"objective_id": "V05-T1-L2-O2", "statement": "能依据 SN 12.15 说明佛说中道不是“一切存在”或“一切不存在”的折中口号，而是在见待缘起与止息。", "evidence_ids": ["EV-sn12.15:2.1", "EV-sn12.15:2.7", "EV-sn12.15:3.3"]},
                {"objective_id": "V05-T1-L2-O3", "statement": "能把 SN 56.11 的四圣谛与八正道连起来，说明八正道位于灭苦之道谛中。", "evidence_ids": ["EV-sn56.11:2.4", "EV-sn56.11:3.3", "EV-mn22:14.1"]},
            ],
            "content_sections": [
                {"section_id": "S1", "heading": "先读筏喻：手段不是战利品", "evidence_ids": ["EV-mn22:13.1", "EV-mn22:13.26"],
                 "text": "MN 22 把所教之法比作渡水的筏：人收集草木作筏以渡险岸，过河后不应把筏顶在头上带走。经文随即说，正法尚应放下，何况非法。课文先把“放下”理解为不再执取教法为自我所有或炫耀资本，并不等于可以忽视戒行、否认因果或拒绝学习。筏喻的语境是在纠偏对教法的执取。参见根文本 mn22:12–14。"},
                {"section_id": "S2", "heading": "再看中道：不是折中，而是离二边", "evidence_ids": ["EV-sn12.15:2.1", "EV-sn12.15:2.7", "EV-sn12.15:3.3"],
                 "text": "SN 12.15 中，佛陀指出世人多依止“有”与“无”二边；正见不是在这两个极端各取一半。经文以缘起说明中道：无明缘行等，导致苦蕴集起；无明灭则行灭等，导致苦蕴灭。初学者先守住文本标识：这里谈的是依条件而生的现象与止息，不应把句子改写成“什么都不存在”或“怎样都无所谓”。"},
                {"section_id": "S3", "heading": "把正见放回四圣谛与八正道", "evidence_ids": ["EV-sn56.11:2.4", "EV-sn56.11:3.3", "EV-mn22:14.1"],
                 "text": "SN 56.11 先说远离欲乐与自我折磨两边，以八正道为中道；其后展开四圣谛，灭苦之道的圣谛正是八正道。八正道第一支是正见，因此正见不是附带口号，而是与其余七支一所表达的道路的入口与实践整体。MN 22 又提醒，即使正确使用教法也不是把法当成我所有；学习与不执取要同时练习。"},
            ],
            "terms": [
                {"term": "Kullūpamaṁ", "meaning": "筏喻；以木筏为譬喻。", "evidence_ids": ["EV-mn22:13.1"]},
                {"term": "majjhena", "meaning": "以中道、居中地；此处指离有、无二边而说缘起。", "evidence_ids": ["EV-sn12.15:3.3"]},
                {"term": "ariyo aṭṭhaṅgiko maggo", "meaning": "八支圣道。", "evidence_ids": ["EV-sn56.11:3.3"]},
            ],
            "common_misconceptions": [
                {"misconception": "“法尚应舍”就是可以不再学习、甚至不必持戒。", "clarification": "MN 22 紧接筏喻说的是不要把法当作可背走的负担或我所有；它没有授权放纵。应结合四谛和八正道理解整段。", "evidence_ids": ["EV-mn22:14.1", "EV-sn56.11:2.4"]},
                {"misconception": "“离二边”就是不作判断、说什么都行。", "clarification": "SN 12.15 在离二边后实际宣说缘起与止息，中道有明确内容，不是取消真假分别。", "evidence_ids": ["EV-sn12.15:3.3", "EV-sn56.11:3.3"]},
            ],
            "practice": {"prompt": "不看答案，分别用一个“是／不是”的纠偏句说明筏喻和中道，再各附一个段键作为依据。", "evidence_ids": ["EV-mn22:13.26", "EV-sn12.15:3.3"]},
            "assessment": {
                "items": [
                    _mcq("V05-T1-L2-Q1", "筏喻中，渡河之后应如何对待筏？", ["继续顶在头上带走", "知道曾助渡河后，不必执取带走", "毁掉并否认此前用过", "应该再造船"], 1, "mn22:13.21–26 以过河后取下安置为合宜；重点是使用而不执取。", ["EV-mn22:13.26"]),
                    _mcq("V05-T1-L2-Q2", "SN 12.15 用来超越“一切有／一切无”二边的核心表述是什么？", ["一切都是偶然", "缘起与灭", "只有物质存在", "不必判别真伪"], 1, "该经以无明缘行等说明苦起，以无明灭等说明苦灭。", ["EV-sn12.15:3.3"]),
                    _mcq("V05-T1-L2-Q3", "八支圣道在四圣谛的哪一谛中被明确列为道？", ["苦谛", "集谛", "灭谛", "道谛"], 3, "sn56.11:4.8–4.10 将灭苦之道谛指向八正道。", ["EV-sn56.11:3.3"]),
                    {"item_id": "V05-T1-L2-Q4", "type": "short_response", "prompt": "有人宣称：“既然法尚应舍，我就不用再学教法。”请用筏喻的语境和八正道，写三至五句回应。", "evidence_ids": ["EV-mn22:14.1", "EV-mn22:13.1", "EV-sn56.11:3.3"], "rubric": {"must_include": ["说出执取／不执取的区别，而非弃学", "指出法是渡河工具或实践手段", "引用至少两个证据段键"], "not_required": "不需要使用学者术语或作出修行成就判断。"}, "sample_answer": "筏喻说的是法像帮助渡河的工具，不应把工具当成我所有并背着不放。所以经文说完正法尚应放下，并非说不要再使用教法。SN 56.11 还以八正道说明灭苦的道路，若弃学弃道就背离了经文语境。学习时可把教法用于检讨执着，而不是把学了多少当作自我装饰。", "grading": "作者侧参考答案，未由真人评分或专家审阅，不计学习效果。"},
                ],
                "rubric": {"passing_boundary": "仅供作者侧自测；三题客观题可机械核对，开放题只提供量规，不自动判定已理解或达成。", "real_scoring_count": 0},
            },
        }],
    },
    {
        "module_id": "T1-L3", "course_id": "V05-T1-L3", "title": "注释怎么读：以《法句经注·双品》第一颂为限",
        "tradition": "南传上座部 — 巴利注释文学", "target_level": "深入（单一注释章的有限试点）",
        "estimated_minutes": 55, "review_status": "pending",
        "status": "limited_internal_draft_unreviewed",
        "prerequisites": ["能辨认经藏原文与后世注释的体裁差别。", "知道“本生故事式背景叙述”不自动等于历史目击报道。"],
        "scope_boundary": "仅一个注释章的两组短段：Dhammapada-Aṭṭhakathā 的 Yamakavagga 第一故事开头及说法方式。它不是南传全部论典与注释；未获南传专家、教师或版权方核准。",
        "source_ids": ["V05-TIPITAKA-DHP-ATT"],
        "lessons": [{
            "lesson_id": "V05-T1-L3-L1", "title": "先读颂，再问注文如何铺陈", "estimated_minutes": 55,
            "objectives": [
                {"objective_id": "V05-T1-L3-O1", "statement": "能在归档页面中定位并朗读第一颂的巴利文本，识别它把心置于言行的先前与主导位置。", "evidence_ids": ["EV-tipitaka:para4", "EV-tipitaka:para5", "EV-tipitaka:para6"]},
                {"objective_id": "V05-T1-L3-O2", "statement": "能说明本章注文先问说法地点与对象，再展开故事，不把这种叙事方式直接当作历史实录。", "evidence_ids": ["EV-tipitaka:para7", "EV-tipitaka:para4"]},
                {"objective_id": "V05-T1-L3-O3", "statement": "能指出注释以听者倾向与次第说明佛陀说法的方式，并把结论限定在所选段落。", "evidence_ids": ["EV-tipitaka:para12"]},
            ],
            "content_sections": [
                {"section_id": "S1", "heading": "把“根本颂”和“注文”分开", "evidence_ids": ["EV-tipitaka:para4", "EV-tipitaka:para5", "EV-tipitaka:para6"],
                 "text": "本次材料来自 tipitakapali.org 的 Dhammapada-Aṭṭhakathā（法句经注）Yamakavagga 页，页面同时显示注释与所嵌的巴利颂文本。前三个短段构成“manopubbaṅgamā dhammā…”的颂。这里先训练一个基本动作：读注前先标出哪部分是颂、哪部分是注释叙述，不把两者作者与权威混为一体。"},
                {"section_id": "S2", "heading": "注释的第一个动作：设问地点与对象", "evidence_ids": ["EV-tipitaka:para7"],
                 "text": "注释随后以“这教法在何处说？对谁而说？”设问，并答在舍卫城、对 Cakkhupāla 长老。注释不是现代历史档案；这种设问—回答是教学叙事装置，用来铺陈因缘故事。学习者应能报告文本怎样形成叙事，而不是仅凭该页就断言事件发生在何时、何人所见。"},
                {"section_id": "S3", "heading": "注释如何说明说法次第", "evidence_ids": ["EV-tipitaka:para12"],
                 "text": "所选段把佛陀说法描述为先观察听者的倾向与根机，再以布施、戒、天界、欲乐过患、出离利益等次第开示。这里只取一个注释章的叙事说明作为阅读例证：它并不证明全部巴利注释都同构，更不能代替具格禅师对实修次第的判断。我们读出的是文本如何组织“契机说法”的主题。"},
            ],
            "terms": [
                {"term": "Aṭṭhakathā", "meaning": "注释、义释；本课仅指所选《法句经注》页材料。", "evidence_ids": ["EV-tipitaka:para7"]},
                {"term": "Manopubbaṅgamā dhammā", "meaning": "诸法以心为先导；依颂下文把动机与言行及苦的随行相连。", "evidence_ids": ["EV-tipitaka:para4"]},
            ],
            "common_misconceptions": [
                {"misconception": "注释里有的故事就是历史上逐字发生的现场记录。", "clarification": "本课只要求描述注文的叙事结构，不把叙事体裁等同于现代史料认证。", "evidence_ids": ["EV-tipitaka:para7"]},
                {"misconception": "只要读懂这一章，就能通晓整个巴利注释传统或完成深入课程。", "clarification": "本课只有一章的有限材料；T1-L3 的完整范围仍需教师和专家审定。", "evidence_ids": ["EV-tipitaka:para12"]},
            ],
            "practice": {"prompt": "用两栏表分别写下“颂本身说了什么”和“注文补入了什么叙事框架”。每一栏至少列一个段号。", "evidence_ids": ["EV-tipitaka:para4", "EV-tipitaka:para7"]},
            "assessment": {
                "items": [
                    _mcq("V05-T1-L3-Q1", "本课所选第一颂以什么作为言行的先导？", ["身体", "心", "天气", "社会地位"], 1, "para4 开头 manopubbaṅgamā dhammā, manoseṭṭhā manomayā。", ["EV-tipitaka:para4"]),
                    _mcq("V05-T1-L3-Q2", "注文在展开故事前先问什么？", ["作者的生卒年", "说法地点与对象", "寺院建筑尺寸", "译者的稿费"], 1, "para7 明问在何处说、对谁而说。", ["EV-tipitaka:para7"]),
                    _mcq("V05-T1-L3-Q3", "本课把所选注文中的说法次第故事当成什么？", ["对一切修行根机的最终判定", "该注释章用于组织叙事的文本证据", "真实教师评分", "所有南传宗派共同纲领"], 1, "结论必须受单章材料限制，不代替现世教师或全传统。", ["EV-tipitaka:para12"]),
                    {"item_id": "V05-T1-L3-Q4", "type": "short_response", "prompt": "为什么读注时应先区分颂与注释，并避免把故事叙述直接称作现代历史实录？请引用一个段号。", "evidence_ids": ["EV-tipitaka:para4", "EV-tipitaka:para7"], "rubric": {"must_include": ["区分第一颂和后续注释作者／功能", "把叙事历史性结论限定为文本表述", "引用至少一个具体段号"], "not_required": "不需要判定该传统真假，也无需背诵整个故事。"}, "sample_answer": "所选页面把第一颂嵌入在 Dhammapada-Aṭṭhakathā 中；颂是所解释的文本，后面“在何处、对谁”的问答与故事是注释的铺陈。前者可作为颂文证据，后者可用于研究注释如何叙事，但叙事体裁本身不够证明现代意义上的历史实录，因此结论要限定在文本。", "grading": "作者侧参考答案；无真人评分、无专家签署。"},
                ],
                "rubric": {"passing_boundary": "作者侧自测；三题客观题核对定位，开放题只列量规。真实专家意见与学习成效均 0。", "real_scoring_count": 0},
            },
        }],
    },
    {
        "module_id": "T2-L2", "course_id": "V05-T2-L2", "title": "天台三观读《心经》一句：色与空的三种表述",
        "tradition": "汉传佛教 — 天台心经注疏", "target_level": "中级（有限内部试点）",
        "estimated_minutes": 50, "review_status": "pending",
        "status": "limited_internal_draft_unreviewed",
        "prerequisites": ["能区分《心经》译本、经本文句与后世注疏。", "知道“空、假、中”在此要回到具体注文的界定。"],
        "scope_boundary": "以明代大文述《般若心經正眼》对“色不异空…”一段及三观的解释为主，唐代法藏《略疏》仅作另一注家对照。不是全汉传心经学，也未经天台或华严专家审定。",
        "source_ids": ["V05-CBETA-X0549", "V05-CBETA-T1712"],
        "lessons": [{
            "lesson_id": "V05-T2-L2-L1", "title": "先认注家，再对读三个短句", "estimated_minutes": 50,
            "objectives": [
                {"objective_id": "V05-T2-L2-O1", "statement": "能区分《心经》题署译者、X0549 的注者与注文所引天台大师，不把三者混为一人。", "evidence_ids": ["EV-x0549:title", "EV-x0549:translator", "EV-x0549:author", "EV-x0549:five_chapters", "EV-t1712:author"]},
                {"objective_id": "V05-T2-L2-O2", "statement": "能按 X0549 原文把三段短句分别对应到空观、假观、中观，并保留“三观一心”的限定。", "evidence_ids": ["EV-x0549:heart", "EV-x0549:three_views", "EV-x0549:three_views_2", "EV-x0549:three_views_3", "EV-x0549:one_mind"]},
                {"objective_id": "V05-T2-L2-O3", "statement": "能把 T1712 的一处三观说明只当作法藏疏中的对照材料，并指出它与 X0549 的注家不同。", "evidence_ids": ["EV-t1712:author", "EV-t1712:three_views", "EV-t1712:three_views_2", "EV-t1712:three_views_3", "EV-t1712:three_views_4"]},
            ],
            "content_sections": [
                {"section_id": "S1", "heading": "三组身份，不合并", "evidence_ids": ["EV-x0549:title", "EV-x0549:translator", "EV-x0549:author", "EV-x0549:five_chapters", "EV-t1712:author"],
                 "text": "X0549 题为《般若心經正眼》，题署明代大文述；其中出现“天台大师”以五章释经题，是注文所引的教法权威，不等于说大文本人就是智顗。T1712《般若波羅蜜多心經略疏》题署唐翻经沙门法藏述。两者都解释《心经》，但注家、时代与宗派语境不同；本课不把文本统称作“天台原典”或“华严原典”。"},
                {"section_id": "S2", "heading": "X0549 的逐句配置", "evidence_ids": ["EV-x0549:heart", "EV-x0549:three_views", "EV-x0549:three_views_2", "EV-x0549:three_views_3", "EV-x0549:one_mind"],
                 "text": "X0549 先引“色不异空，空不异色，色即是空，空即是色，受想行识亦复如是”，随后明确说：“色不异空，空观也”“空不异色，假观也”“色即是空，空即是色，中观也”。本课的对应表只复述这三个文本标签，不把“空观、假观、中观”误讲成互不相干的三门先后课程。同注又明文说“三观一心、三谛一境”，所以任何把三句拆成三个独立阶段的说法都与该段不合。"},
                {"section_id": "S3", "heading": "法藏疏作为对照，而非同一作者", "evidence_ids": ["EV-t1712:author", "EV-t1712:three_views", "EV-t1712:three_views_2", "EV-t1712:three_views_3", "EV-t1712:three_views_4"],
                 "text": "T1712 是法藏疏。其在解释相关境界时举“智者大师依《瓔珞经》立一心三观义”，列出从假入空观、从空入假观、空假平等观。这既证明汉传注疏之间有互引，也提醒我们不能把法藏的措辞直接替换成 X0549 的措辞。本课只做并排定位：同见三观结构，不据此宣称两疏全部义理完全相同。"},
            ],
            "terms": [
                {"term": "空观", "meaning": "在 X0549 所选段中对应“色不异空”。", "evidence_ids": ["EV-x0549:three_views"]},
                {"term": "假观", "meaning": "在 X0549 所选段中对应“空不异色”。", "evidence_ids": ["EV-x0549:three_views_2"]},
                {"term": "中观", "meaning": "在 X0549 所选段中对应“色即是空，空即是色”。", "evidence_ids": ["EV-x0549:three_views_3"]},
            ],
            "common_misconceptions": [
                {"misconception": "X0549 的作者是玄奘或智顗。", "clarification": "玄奘是译本题署；X0549 注者署明代大文；智顗／天台大师是注文所引。", "evidence_ids": ["EV-x0549:translator", "EV-x0549:author", "EV-x0549:five_chapters"]},
                {"misconception": "“空、假、中”既然分说，就一定是三个先后完成的阶段。", "clarification": "所选 X0549 原文以三个标签配三句，同时又明说三观一心，不能忽略后半限定。", "evidence_ids": ["EV-x0549:one_mind", "EV-x0549:three_views_3"]},
            ],
            "practice": {"prompt": "制作三列表：短句、X0549 给出的标签、对应页栏行；再写一句“三观一心”的原文。", "evidence_ids": ["EV-x0549:three_views", "EV-x0549:three_views_2", "EV-x0549:three_views_3", "EV-x0549:one_mind"]},
            "assessment": {
                "items": [
                    _mcq("V05-T2-L2-Q1", "按 X0549 所选段，“色不异空”对应哪个标签？", ["空观", "假观", "中观", "世间禅定"], 0, "原文 0853a03：“色不异空，空观也。”", ["EV-x0549:three_views"]),
                    _mcq("V05-T2-L2-Q2", "“空不异色，假观也”之后，X0549 又把哪一句判为中观？", ["色不异空", "空不异色", "色即是空，空即是色", "受想行识皆实有"], 2, "原文 0853a08 明配中观。", ["EV-x0549:three_views_3"]),
                    _mcq("V05-T2-L2-Q3", "对所选 X0549 而言，哪句话最能限制“三观是三个先后阶段”的读法？", ["色即是空", "三观一心、三谛一境", "五蕴皆空", "空不异色"], 1, "0853a12–a13 明说一心、一境。", ["EV-x0549:one_mind"]),
                    {"item_id": "V05-T2-L2-Q4", "type": "short_response", "prompt": "某课件写“天台智者亲自给《心经》作此注，并把三观说成三步走”。依据所选 X0549，指出至少两处需要修正并给行号。", "evidence_ids": ["EV-x0549:author", "EV-x0549:five_chapters", "EV-x0549:three_views", "EV-x0549:one_mind"], "rubric": {"must_include": ["指出 X0549 注者题署为明代大文，不是智顗亲笔", "用三观一心反驳三步走的排他读法", "至少引用一个精确页栏行"], "not_required": "不要求判定注文佛学义理是否成立。"}, "sample_answer": "第一，X0549 注者署明代大文（0852b06），智顗是注文引用的天台大师（0852b12），不能把注者改成智顗。第二，0853a03、a05、a08 的确分列空、假、中，但 0853a12–a13 明说三观一心、三谛一境，所以不宜断言必定是三阶段先后完成。", "grading": "作者侧参考答案；没有真实人工评分。"},
                ],
                "rubric": {"passing_boundary": "仅供内部自测；注疏教理正确性仍待汉传专家审阅。", "real_scoring_count": 0},
            },
        }],
    },
    {
        "module_id": "T2-L3", "course_id": "V05-T2-L3", "title": "天台与华严如何读同一句：以《心经》两疏限定范围",
        "tradition": "汉传佛教 — 天台／华严注疏对读", "target_level": "深入（双疏局部对读的有限试点）",
        "estimated_minutes": 60, "review_status": "pending",
        "status": "limited_internal_draft_unreviewed",
        "prerequisites": ["已完成 V05-T2-L2 的作者、注疏与三观标签区分。", "知道比较两段注疏不等于判定两宗全部教义。"],
        "scope_boundary": "只对读 X0549 与 T1712 对《心经》“色即是空…”附近的两处段落，以及 T1712 对智者大师的转引。它不是完整汉传深入课程，更不把某一注疏代表全汉传；T1925 虽是真实天台材料，但不是《心经》直接注疏，被排除出直接证据。",
        "source_ids": ["V05-CBETA-X0549", "V05-CBETA-T1712"],
        "lessons": [{
            "lesson_id": "V05-T2-L3-L1", "title": "先划边界，再比较措辞与论证功能", "estimated_minutes": 60,
            "objectives": [
                {"objective_id": "V05-T2-L3-O1", "statement": "能为比较主题写出可证伪的范围句：仅读两疏的指定段落，不把任一本代表全汉传或全部宗义。", "evidence_ids": ["EV-x0549:title", "EV-x0549:author", "EV-t1712:author"]},
                {"objective_id": "V05-T2-L3-O2", "statement": "能指出 X0549 以三句配空、假、中并说三观一心，且不把注者身份误作智顗。", "evidence_ids": ["EV-x0549:three_views", "EV-x0549:three_views_2", "EV-x0549:three_views_3", "EV-x0549:one_mind", "EV-x0549:author"]},
                {"objective_id": "V05-T2-L3-O3", "statement": "能比较法藏疏所引三观的名称与层次，区分转引内容与法藏自己的疏解，并说明仅凭本段不能推出两宗全部同异。", "evidence_ids": ["EV-t1712:author", "EV-t1712:three_views", "EV-t1712:three_views_2", "EV-t1712:three_views_3", "EV-t1712:three_views_4", "EV-t1712:heart"]},
            ],
            "content_sections": [
                {"section_id": "S1", "heading": "把深入缩小为可检验的对读", "evidence_ids": ["EV-x0549:title", "EV-x0549:translator", "EV-x0549:author", "EV-t1712:author"],
                 "text": "“汉传深入”不能靠单一《心经》注疏撑满。本试点只研究一个局部问题：两位注家如何处理“色”与“空”的三句关系？一个是有明代大文题署的《般若心經正眼》，一个是唐代法藏《略疏》。我们报告两段文字的相接、相异与语境限制，不作跨全部宗义的终判。"},
                {"section_id": "S2", "heading": "X0549 的论证手段：直接配句", "evidence_ids": ["EV-x0549:three_views", "EV-x0549:three_views_2", "EV-x0549:three_views_3", "EV-x0549:one_mind"],
                 "text": "X0549 的文本结构很直接：先列经句，再逐段说“空观也”“假观也”“中观也”。其中第二与第三句的对应应保留原文措辞，不能只因常用“非有非空”等后世术语就替换掉。注文末尾以“三观一心、三谛一境”统摄，所以比较时应把三标签与圆融限定一并记录，避免断章取义。"},
                {"section_id": "S3", "heading": "T1712 的转引：法藏明说法藏述", "evidence_ids": ["EV-t1712:author", "EV-t1712:heart", "EV-t1712:three_views", "EV-t1712:three_views_2", "EV-t1712:three_views_3", "EV-t1712:three_views_4"],
                 "text": "T1712 同样疏《心经》的“色不异空…”句，但在某段说明有无、二谛等义之后，转引“智者大师依《瓔珞經》立一心三觀義”，列从假入空观、从空入假观、空假平等观。此处首先证明法藏引用了一位天台大师的解释，不能据此把整部 T1712 改称天台著作；也不能把三观名称的直接对读升级为两宗教义无差别。结论只限这两个段落。"},
            ],
            "terms": [
                {"term": "对读", "meaning": "把两段注明作者、位置、语境的文字并排比较；不是把二者合并成一个无差异体系。", "evidence_ids": ["EV-x0549:author", "EV-t1712:author"]},
                {"term": "转引", "meaning": "本课指 T1712 文中明确将一心三观归于智者大师依《瓔珞經》所立，而非把转引直接当成法藏自创。", "evidence_ids": ["EV-t1712:three_views"]},
            ],
            "common_misconceptions": [
                {"misconception": "两疏都提三观，就说明天台与华严全部相同。", "clarification": "本题只比较两段具体文字，不能推出完整宗派教义相同；本课没有足够材料下总判。", "evidence_ids": ["EV-t1712:three_views"]},
                {"misconception": "只要都谈“三观”，就能把不同注家的文字混为同一作者的原话。", "clarification": "X0549 的注者题署与 T1712 的作者题署不同；本课先分辨注家与转引，再比较局部内容，不外推为全部宗义相同。", "evidence_ids": ["EV-x0549:author", "EV-t1712:author"]},
            ],
            "practice": {"prompt": "写一段“论点—证据—限制”的对读笔记：列出两疏共同出现的主题、至少一处措辞差异和一个不能由本材料推出的结论。", "evidence_ids": ["EV-x0549:three_views", "EV-x0549:one_mind", "EV-t1712:three_views", "EV-t1712:three_views_4"]},
            "assessment": {
                "items": [
                    _mcq("V05-T2-L3-Q1", "T1712 中“智者大师依《瓔珞經》立一心三觀義”这句话，最稳妥的归属是什么？", ["法藏在该疏中的转引", "玄奘对心经原句的翻译", "X0549 明代大文的原话", "T1925 逐句疏解"], 0, "该句见 T1712 法藏略疏；作者题署唐翻经沙门法藏述。", ["EV-t1712:author", "EV-t1712:three_views"]),
                    _mcq("V05-T2-L3-Q2", "X0549 的“三观一心、三谛一境”在比较中起什么作用？", ["证明注者就是智顗", "约束读者不要将三观机械割成三个先后阶段", "证明两宗一切教义相同", "说明经题的作者是法藏"], 1, "原文明示一心／一境，限制三观关系读法。", ["EV-x0549:one_mind"]),
                    _mcq("V05-T2-L3-Q3", "下列哪项最能限制本课的结论范围？", ["两段注文覆盖全汉传", "只比较指定两疏局部段落，不能外推全部宗义", "有现代译本就能代表专家同意", "只要都是佛经就可任意合并"], 1, "本课仅有局部文本，且没有专家审阅。", ["EV-x0549:three_views", "EV-t1712:three_views"]),
                    {"item_id": "V05-T2-L3-Q4", "type": "short_response", "prompt": "请比较 X0549 与 T1712 对三观的呈现，写五句以内；须区分作者／转引，至少给两段行号，并说明不能推出什么。", "evidence_ids": ["EV-x0549:three_views", "EV-x0549:three_views_2", "EV-x0549:three_views_3", "EV-x0549:one_mind", "EV-t1712:three_views", "EV-t1712:three_views_2", "EV-t1712:three_views_3", "EV-t1712:three_views_4"], "rubric": {"must_include": ["X0549 明列空观、假观、中观且有三观一心", "T1712 是法藏疏中引智者大师的表述，不当作法藏自创或全宗定论", "结论限定两段，不宣称两宗全同或全异", "至少两个精确行号"], "not_required": "不要求评定哪一宗更高或作最终判教。"}, "sample_answer": "X0549 把“色不异空”配空观、“空不异色”配假观、“色即是空，空即是色”配中观（0853a03、a05、a08），并以三观一心、三谛一境统摄（0853a12–a13）。T1712 则说智者大师依《瓔珞經》立一心三观，列从假入空、从空入假、空假平等（0553b21–b24）；这是法藏略疏的转引。两段可并设为阅读线索，但仅凭此不能推出天台与华严全部教义相同或不同。", "grading": "作者侧参考答案；无佛学专家复核，无真实评分。"},
                ],
                "rubric": {"passing_boundary": "局部对读的作者自测；不构成汉传深入课程的验收完成。", "real_scoring_count": 0},
            },
        }],
    },
]


def build_course_pack(verification):
    """Attach availability checks and an honest, fail-closed summary."""
    known = {e["evidence_id"]: e for e in verification["evidence"] if e.get("verified")}
    modules = json_copy(MODULES)
    issues = []
    def check(ids):
        for eid in ids:
            if eid not in known:
                issues.append("unknown_or_unverified_evidence:" + eid)
    total_objectives = total_items = total_units = 0
    for module in modules:
        for lesson in module["lessons"]:
            total_units += 1
            total_objectives += len(lesson["objectives"])
            total_items += len(lesson["assessment"]["items"])
            for obj in lesson["objectives"]: check(obj["evidence_ids"])
            for sec in lesson["content_sections"]: check(sec["evidence_ids"])
            for term in lesson["terms"]: check(term["evidence_ids"])
            for item in lesson["common_misconceptions"]: check(item["evidence_ids"])
            check(lesson["practice"]["evidence_ids"])
            for item in lesson["assessment"]["items"]: check(item["evidence_ids"])
        module["source_evidence_verified"] = bool(not issues)
        module["project_rights_cleared"] = False
        module["expert_review_received"] = False
        module["real_learning_evaluation"] = False
    return {
        "schema_version": SCHEMA, "generated_date": DATE,
        "status": "limited_internal_drafts_not_accepted" if not issues else "failed_evidence_join",
        "issues": sorted(set(issues)), "modules": modules,
        "new_module_ids": [m["module_id"] for m in modules],
        "counts": {"new_limited_draft_modules": len(modules), "new_draft_course_units": total_units,
                   "new_author_objectives": total_objectives, "new_assessment_items": total_items,
                   "new_real_human_semantic_scores": 0, "new_expert_reviews": 0,
                   "new_project_rights_cleared": 0},
        "boundary": "这是作者依据真实原典与注释编写的有限内部草稿；不是佛学专家核准教材、真实用户课程、语义达标率或发布许可。",
    }


def json_copy(value):
    import json
    return json.loads(json.dumps(value, ensure_ascii=False))
