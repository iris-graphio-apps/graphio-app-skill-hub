#!/usr/bin/env python3
"""설계 원칙 관문 검사 공용 모듈. 도구가 아니다. check_design_report.py 가 불러 쓴다.

설계 리포트의 설계 원칙 칸(6.1절 정의 근거, 7절 뜻 근거·관계유형, 6.4절 「속성과 제약」 표)과 7절 방향 칸(방향·방향
근거를 5.1절 응답 경로와 대조)을 보고, 관문 4에서는 정의 문서 속성 설명의 [제약] 구간을 그 표와 대조한다. 규칙 번호를
내지 않고 관문 결과의 빠짐·어긋남만 더한다.
DSN-01·DSN-08 후보는 관문을 멈추지 않고 목록으로만 돌려준다. check_design_report.py 를 가져다 쓰지 않는다(그 파일이
이 모듈을 부르므로 가져다 쓰면 순환 참조가 된다).

    import principle_gate as gate                     # 스크립트 폴더가 sys.path[0] 이라 그대로 읽힌다
    gate.check_design_stage(rep, res)                 # 관문 1의 설계 원칙 검사를 한 번에 부른다(시험이 쓴다)
    gate.check_after_verify(rep, res, "정의.md")      # 관문 4(--stage 검증뒤). 관문 1 검사를 함께 한다
    gate.principle_candidates(rep, "정의.md")         # [{"규칙", "위치", "까닭"}]. 정의 문서 없이 부르면 DSN-08 후보만
    gate.relation_types()                             # 관계 설정 가이드 3.2 관계유형 표 (RelationType, ...)
    gate.pattern_names()                              # 구조 패턴 문서 3.1 패턴 목록의 패턴 이름 목록
    gate.check_concept_basis(rep, res)                # 관문 1·4 검사를 나눈 하위 검사. 출구 관문(stage_gate.py)이 하나씩 부른다.
    gate.check_relation_types(rep, res)               # check_concept_basis, check_relation_types, check_directions,
    gate.check_property_rows(rep, res) ...            # check_pairs, check_property_rows, check_link_property_rows,
                                                      # check_definition_rows
    gate.sentence_faults(rep, idx)                    # 출구 관문 D-관계문장에 걸리는 정의 문서 관계 [SentenceFault]
    gate.human_checks(rep)                            # 확인할 문제가 있는 사람 관계 [HumanCheck](작업목록 29-2)
    gate.check_human_approvals(rep, res)              # 관문 2·4와 W-출구. 승인 행이 없는 사람 관계를 막는다
    gate.check_apply_approvals(rep, res)              # --apply 차수의 관문 1. 승인 답이 없는 사람 관계를 막는다

부르는 쪽이 할 일
- 명령 관문 1(check_design_report.py --stage 설계)은 check_design_stage 를 부르지 않는다. 출구 관문 검사 목록의 하위 검사를
  하나씩 부르고 check_apply_approvals 를 더 부른다. 관문 4는 check_after_verify(rep, res, <정의 문서 경로>)를 부른다. 관문
  4에서 check_design_stage 를 따로 부르지 않는다. 같은 빠짐이 두 번 나온다.
- rep 는 design_report_index.read_report 가 읽은 설계 리포트다. res 는 missing(문자열 목록)과 mismatches(사전 목록)를
  가진 관문 결과이고 두 함수는 거기에 더하기만 한다. 어긋남 사전은 {"자리", "까닭"} 두 칸이다.
- 관문 4는 principle_candidates(rep, <정의 문서 경로>)도 불러 --json 의 principle_candidates[] 칸에 그대로 낸다. 이 목록은
  관문 판정과 종료 코드에 넣지 않는다. 스킬이 이 목록과 입력 문서를 견주어 검증 리포트 4.2절에 DSN 행을 적는다.
- 구조 패턴 문서의 패턴 목록 표나 관계 설정 가이드의 관계유형 표를 읽지 못하면 GuideTableError(스킬 쪽 실패)를, 정의
  문서를 읽지 못하면 definition_index.ReadError(입력 쪽 멈춤)를 올린다. 설계 리포트의 절·칸이 없는 것은 예외가 아니라 빠짐으로 센다.
"""
import os
import re
from collections import namedtuple

import analyze_findings as af
import definition_index as di
import design_report_index as dri
import option_gate as og

HERE = os.path.dirname(os.path.abspath(__file__))
PATTERNS_PATH = os.path.normpath(os.path.join(HERE, "..", "references", "structure-patterns.md"))
GUIDE_PATH = os.path.normpath(os.path.join(HERE, "..", "references", "relation-setting-guide.md"))

PATTERN_HEAD = ("No.", "패턴 이름(원래 이름)")   # 3.1 패턴 목록 표 머리글의 앞 두 칸
# 관계 설정 가이드 3.2 관계유형 표 머리글(가이드 10장 R-01). 표지 칸은 MARK_JOIN 으로 나눈 말이고, 「역방향」 칸은 REVERSE_CELL
# 의 두 값 가운데 하나이며 그 뒤에 NOT_IN_USE 를 붙이면 지금 쓰지 않는 유형이다(R-03)
TYPE_HEAD = ("관계유형", "뜻", "정방향 틀", "역방향 틀", "정방향 틀 표지", "역방향 틀 표지", "역방향")
MARK_JOIN = " / "
NO_MARK = "없음"
REVERSE_CELL = {"둠": True, "두지 않음": False}
NOT_IN_USE = "사용하지 않음"
TYPE_UNSURE = "관계유형 확인 필요"      # 7절 뜻 근거 끝 표기. ⑥ 개별 확인 항목 '관계유형:<관계 이름>'으로 묻는다(가이드 3.4절)
TYPE_CHECK_HEAD = "관계유형"           # 그 ⑥ 개별 확인 항목 열쇠의 머리말

# 정의 근거·뜻 근거가 시작해도 되는 입력 문서. check_design_report.INPUT_ROWS 와 같은 문서 정보 표 행이다
INPUT_ROWS = ("CQ 문서", "참고 문서", "스타일 가이드", "서식 가이드")

NOT_GIVEN = "입력 문서에 없음"
NAME_KIND = "명칭형"
# 「속성과 제약」 표의 닫힌 값. 속성 유형은 기본 스타일 가이드 6.2의 유형 이름이고, --style 로 다른 가이드를 받아도 이 값을 쓴다
CLOSED = {
    "속성 유형": ("코드·상태형", "수치형", "시점형", "여부형", "식별자형", NAME_KIND, "본문형", "주소형"),
    "필수 여부": ("필수", "선택", NOT_GIVEN),
    "다중성": ("단일", "복수", NOT_GIVEN),
}
REF_WORDS = (dri.NONE, NOT_GIVEN)        # 참조 칸에서 개념 이름 말고 쓸 수 있는 값
# 단위·허용값은 입력 문서의 말을 그대로 적는 칸이지만 '입력 문서에 없음'은 받지 않는다. 받으면 빠진 단위·허용값이
# '확인 필요'로 드러나지 않고 DSN-08 후보에서도 빠진다
FREE_NOT = {"단위": NOT_GIVEN, "허용값": NOT_GIVEN}
CONSTRAINT_MARK = "[제약]"
CONSTRAINT_KEYS = ("단위", "허용값", "필수 여부", "다중성", "참조")   # [제약] 구간 항목과 그 차례
NOT_WRITTEN = (dri.NONE, NOT_GIVEN)     # 이 값인 표 칸은 [제약] 구간에 적지 않는다
# DSN-08 후보. 속성 유형마다 늘 적어야 하는 칸이고, 그 칸이 비었거나 '해당 없음'이면 후보다('확인 필요'는 후보가 아니다)
REQUIRED_BY_KIND = {"수치형": "단위", "코드·상태형": "허용값"}

DIRECT_BY_WAYS = dri.DIRECT_BY_WAYS    # 거친 화살표('→' 출발에서 도착, '←' 도착에서 출발) 묶음 → 7절 방향
WAYS = ("→", "←")               # 방향 근거 칸에 적는 차례
WAYS_JOIN = " / "
HUMAN, HUMAN_MARKS = og.HUMAN, og.HUMAN_MARKS     # 방향 근거·뜻 근거 칸의 사람 표기(결정 130·161·163·164)

RelationType = namedtuple("RelationType", "name forward_marks reverse_marks has_reverse in_use")
SentenceFault = namedtuple("SentenceFault", "relation kind direct marks sentence hidden")   # D-관계문장 한 건(hidden 은 _mark_hits)


class GuideTableError(Exception):
    """구조 패턴 문서와 관계 설정 가이드의 표를 읽지 못했거나 확인에 걸렸다. 스킬 문서가 어긋난 것이라 스킬 쪽 실패다."""


# ── 스킬 문서 표 ──────────────────────────────────────────────────────────────

def _doc_tables(lines):
    """문서의 표 [[(줄 자리, 칸 목록)]]. 이어진 표 줄 묶음 하나가 표 하나다."""
    out, cur = [], None
    for i, ln in enumerate(lines):
        if ln.strip().startswith("|"):
            if cur is None:
                cur = []
                out.append(cur)
            cur.append((i, di.split_row(ln)))
        else:
            cur = None
    return out


def _read_lines(doc, path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().splitlines()
    except (OSError, UnicodeDecodeError) as e:
        raise GuideTableError("%s %s를 읽지 못했다(%s)" % (doc, path, e))


def _one_table(doc, path, tables, matches, what):
    found = [t for t in tables if matches(tuple(t[0][1]))]
    if len(found) != 1:
        raise GuideTableError("%s %s에 %s 표가 %d개다. 하나여야 한다" % (doc, path, what, len(found)))
    rows = found[0]
    if len(rows) < 2 or not all(dri.SEPARATOR.fullmatch(c or "-") for c in rows[1][1]):
        raise GuideTableError("%s %s의 %s 표 머리글 아래 구분 줄이 없다(%d줄)" % (doc, path, what, rows[0][0] + 1))
    return rows[2:]


def _pattern_names(path, tables):
    """3.1 패턴 목록의 {No.: 패턴 이름}. 이름은 괄호 안 원래 이름을 뗀 한국어 이름이다."""
    out = {}
    for _, cells in _one_table("구조 패턴 문서", path, tables, lambda head: head[:2] == PATTERN_HEAD, "패턴 목록(3.1)"):
        no = dri.clean(cells[0])
        if no.isdigit() and len(cells) > 1:
            out[int(no)] = re.split(r"[(（]", dri.clean(cells[1]), 1)[0].strip()
    return out


def pattern_names(path=None):
    """구조 패턴 문서 3.1 패턴 목록의 패턴 이름 목록(표 차례). 표가 어긋나면 GuideTableError."""
    path = path or PATTERNS_PATH
    return list(_pattern_names(path, _doc_tables(_read_lines("구조 패턴 문서", path))).values())


def relation_types(path=None):
    """관계 설정 가이드(기본은 스킬의 references/relation-setting-guide.md) 3.2 관계유형 표를 표 차례의 (RelationType, ...)로
    읽는다. 표는 머리글 TYPE_HEAD 로 찾는다. 표지 칸은 MARK_JOIN 으로 나눈 튜플이고 '없음'이면 빈 튜플이다. has_reverse 는
    「역방향」 칸이 '둠'이면 참, '두지 않음'이면 거짓이고, in_use 는 그 칸에 NOT_IN_USE 가 없으면 참이다(가이드 10장 R-03).
    표가 없거나 둘 이상이거나, 칸이 비었거나, 「역방향」 칸이 두 값 밖이거나, 역방향을 두는데 역방향 틀 표지가 없거나 두지
    않는데 있거나, 관계유형 이름이 겹치면 GuideTableError."""
    doc, path = "관계 설정 가이드", path or GUIDE_PATH
    out = []
    for i, cells in _one_table(doc, path, _doc_tables(_read_lines(doc, path)), lambda head: head == TYPE_HEAD,
                               "머리글이 '%s'인 관계유형" % " | ".join(TYPE_HEAD)):
        values = [dri.clean(c) for c in cells]
        if len(values) != len(TYPE_HEAD) or not all(values):
            raise GuideTableError("%s %s 관계유형 표 %d줄의 칸 수가 머리글과 다르거나 빈 칸이 있다" % (doc, path, i + 1))
        name, _, _, _, forward, reverse, back = values
        in_use = NOT_IN_USE not in back
        has_reverse = REVERSE_CELL.get(back.replace(NOT_IN_USE, "").strip(" ,()（）"))
        marks = [() if m == NO_MARK else tuple(p.strip() for p in m.split(MARK_JOIN)) for m in (forward, reverse)]
        if has_reverse is None:
            raise GuideTableError("%s %s 관계유형 표 %d줄의 역방향 칸(값 '%s')이 %s 가운데 하나가 아니다. 그 뒤에 '%s'을 붙일 "
                                  "수만 있다" % (doc, path, i + 1, back, _quoted(REVERSE_CELL), NOT_IN_USE))
        if not marks[0] or has_reverse != bool(marks[1]):
            raise GuideTableError("%s %s 관계유형 표 %d줄의 틀 표지가 역방향 칸과 맞지 않다. 정방향 틀 표지는 늘 적고, 역방향 틀 "
                                  "표지는 역방향을 둘 때만 적고 두지 않으면 '%s'로 적는다" % (doc, path, i + 1, NO_MARK))
        if any(r.name == name for r in out):
            raise GuideTableError("%s %s 관계유형 표 %d줄의 관계유형(값 '%s')이 앞 행과 겹친다" % (doc, path, i + 1, name))
        out.append(RelationType(name, marks[0], marks[1], has_reverse, in_use))
    return tuple(out)


def _type_names(types):
    return [r.name for r in types if r.in_use]


# ── 칸 글자 ───────────────────────────────────────────────────────────────────

def _blank(text):
    return (text or "").strip() in ("", "-")


def _squash(text):
    """대조용 글자. 줄바꿈 표지·백틱·굵게 표지를 걷고 이어진 공백을 하나로 맞춘다."""
    s = re.sub(r"<br\s*/?>", " ", text or "").replace("`", "").replace("**", "")
    return re.sub(r"\s+", " ", s).strip()


def _quoted(values):
    return ", ".join("'%s'" % v for v in values)


def _row_where(row):
    concept, prop = row.key
    return "6.4절 No.%s '%s › %s'" % (row.no, concept, prop) if concept and prop else "6.4절 No.%s" % row.no


def _prop_where(key):
    """줄 번호를 뺀 속성 위치. 위치 표기 규칙이 스킬이 적는 위치에서 줄 번호를 빼도 되게 한 형식이다."""
    return "개념 '%s' › 속성 '%s'" % key


# ── 정의 근거·뜻 근거 ─────────────────────────────────────────────────────────

def _basis_sources(rep):
    """정의 근거·뜻 근거 칸이 시작해도 되는 (4절 CQ 번호 목록, 입력 문서 파일 이름 목록)."""
    try:
        cqs = list(dict.fromkeys(r.no for r in dri.read_cq_spec(rep) if r.no))
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        cqs = []    # 4절 CQ 명세 표가 없으면 관문의 CQ 명세 검사가 빠짐으로 센다
    files = [dri.nfc(os.path.basename(p)) for label in INPUT_ROWS for p in rep.info_paths(label)]
    return cqs, list(dict.fromkeys(f for f in files if f))


def _cited(text, sources):
    cqs, files = sources
    first = dri.cq_list(text)[:1]
    if first and first[0] in cqs and text.startswith(first[0]):
        return True
    return any(text.startswith(n) for f in files for n in (f, os.path.splitext(f)[0]) if n)


def _check_basis(res, where, cell, sources):
    text = dri.nfc(dri.clean(cell))
    if _blank(text):
        res.missing.append(where)
    elif not _cited(text, sources):
        cqs, files = sources
        res.mismatches.append({"자리": where, "까닭": "4절 CQ 명세의 CQ 번호(%s)나 문서 정보 표 입력 행의 파일 이름(%s. 확장자는 "
                                                    "떼어도 된다)으로 시작하지 않는다" % (", ".join(cqs), ", ".join(files))})


def _rows_with(rep, res, no, title, columns):
    """no 절 첫 표의 [(No., 행)] 과 그 표에 있는 columns 칸. 없는 칸마다 빠짐 한 건을 센다."""
    rows = rep.rows(no)
    if not rows:
        return rows, ()
    have = tuple(c for c in columns if af.norm(c) in rows[0][1])
    res.missing += ["%s절 %s 표의 '%s' 칸" % (no, title, c) for c in columns if c not in have]
    return rows, have


def _check_concepts(rep, res, sources):
    rows, have = _rows_with(rep, res, "6.1", "개념 목록", ("정의 근거",))
    if not have:
        return
    for no, r in rows:
        name = dri.clean(dri.pick(r, "개념"))
        if not dri.is_none(name):
            _check_basis(res, "6.1절 No.%s '%s' 정의 근거" % (no, name), dri.pick(r, "정의 근거"), sources)


def _mark_mismatch(res, row_where, cell, text, why):
    """7절 한 행의 칸(cell)에 적은 12절 표기가 12절과 맞지 않는 어긋남을 더한다. 같은 행의 다른 칸이 같은 까닭(why)으로 이미
    어긋났으면 새로 더하지 않고 그 어긋남의 자리에 칸 이름을 잇는다(결정 191). 한 12절 행의 잘못을 칸마다 따로 적지 않는다."""
    for m in res.mismatches:
        if m["자리"].startswith(row_where + " ") and m["까닭"].endswith(why):
            m["자리"] += "·" + cell
            return
    res.mismatches.append({"자리": "%s %s" % (row_where, cell), "까닭": text})


def _check_relations(rep, res, sources, types):
    rows, have = _rows_with(rep, res, "7", "관계 설계", ("관계유형", "뜻 근거"))
    names = _type_names(types)
    for no, r in rows:
        name = dri.clean(r.get("관계", ""))
        if dri.is_none(name):
            continue
        where = "7절 No.%s '%s'" % (no, name)
        if "뜻 근거" in have:
            _check_meaning(rep, res, where, dri.pick(r, "뜻 근거"), sources, name)
        for mark, n in og.find_marks(dri.pick(r, "연결 근거")):
            why = og.mark_fault(rep, mark, n, og.element_key("관계", name), "이 관계의 이름이",
                                name if mark is HUMAN else None)
            if why:
                _mark_mismatch(res, where, "연결 근거", "'%s' 표기가 12절과 맞지 않는다. %s" % (mark.name, why), why)
        if "관계유형" not in have:
            continue
        kind = dri.clean(dri.pick(r, "관계유형"))
        if _blank(kind):
            res.missing.append(where + " 관계유형")
        elif kind not in names:
            res.mismatches.append({"자리": where + " 관계유형",
                                   "까닭": "적힌 값('%s')은 관계 설정 가이드 3.2 표의 관계유형(%s) 가운데 하나가 아니다. 맞는 "
                                           "유형이 없으면 가장 가까운 유형을 적고 뜻 근거 칸 끝에 '%s'를 적는다"
                                           % (kind, _quoted(names), TYPE_UNSURE)})


def _check_meaning(rep, res, row_where, cell, sources, name):
    """7절 뜻 근거. 사람이 남긴 관계는 `사람 수정(12절 No.<번호>)`이나 `직접 입력(12절 No.<번호>)`으로 시작할 수 있고, 그
    표기는 12절 행과 대조한다(결정 161·164). 표기로 시작하지 않으면 정의 근거와 같은 규칙(CQ 번호나 입력 문서 이름으로
    시작)이다. 끝에 붙인 TYPE_UNSURE 는 시작을 보는 이 규칙에 걸리지 않는다."""
    text = dri.nfc(dri.clean(cell))
    if any(text.startswith(m.name + "(") for m in HUMAN_MARKS):
        human = og.human_mark(rep, text, name)
        if human is not None and not human[0]:
            _mark_mismatch(res, row_where, "뜻 근거", "적힌 값 '%s'의 %s 기록이 12절과 맞지 않는다. %s"
                           % (text, human[2].name, human[1]), human[1])
        if human is not None:
            return
    _check_basis(res, row_where + " 뜻 근거", cell, sources)


# ── 관계 방향 ─────────────────────────────────────────────────────────────────

def _ways_text(ways):
    """{화살표: [CQ 번호]} 를 방향 근거 칸 형식 '→ CQ-01, CQ-03 / ← CQ-02' 로."""
    return WAYS_JOIN.join("%s %s" % (w, ", ".join(ways[w])) for w in WAYS if ways.get(w))


def _read_ways(cell):
    """방향 근거 칸을 {화살표: CQ 번호 집합} 으로. 화살표가 없으면 None."""
    found = re.findall(r"([→←])\s*([^→←]*)", dri.clean(cell))
    if not found:
        return None
    out = {}
    for arrow, rest in found:
        out.setdefault(arrow, set()).update(dri.cq_list(rest))
    return out


def _walk_paths(rep, res, rels):
    """5.1절 응답 경로의 관계 홉을 7절 관계에 맞춰 {(관계, 출발, 도착): {화살표: [CQ 번호]}} 로 모은다. 거친 쪽은 경로가
    지나는 차례(조건에서 답)와 7절 출발·도착 자리로 정하고, 경로에 적힌 화살표가 그 쪽과 다르면 어긋남이다. 7절에 이름과
    양끝이 같은 관계가 없는 홉도 어긋남이다."""
    walked = {}
    for no, r in rep.rows("5.1"):
        cq = dri.cq_number(dri.pick(r, "CQ"))
        for rel, first, then, arrow in dri.route(dri.pick(r, "응답 경로")).steps:
            where = "5.1절 No.%s %s 응답 경로의 '%s' 홉" % (no, cq or "(CQ 번호 없음)", rel)
            if (rel, first, then) in rels:
                key, way = (rel, first, then), "→"
            elif (rel, then, first) in rels:
                key, way = (rel, then, first), "←"
            else:
                res.mismatches.append({"자리": where, "까닭": "7절에 이름이 '%s'이고 양끝이 '%s'·'%s'인 관계가 없다"
                                                           % (rel, first, then)})
                continue
            if arrow != way:
                res.mismatches.append({"자리": where, "까닭": "경로가 '%s'에서 '%s'로 가는데 7절 출발 → 도착이 %s → %s라 "
                                                           "화살표는 '%s'여야 한다. '→'는 출발에서 도착 쪽, '←'는 도착에서 출발 "
                                                           "쪽으로 거친다는 뜻이다" % (first, then, key[1], key[2], way)})
            cqs = walked.setdefault(key, {}).setdefault(way, [])
            if cq and cq not in cqs:
                cqs.append(cq)
    return walked


def _check_directions(rep, res, types):
    """7절 '방향'·'방향 근거' 칸을 5.1절 응답 경로와 대조한다. 칸이 없거나 비었으면 빠짐이다. 방향이 닫힌 값
    (dri.REPORT_DIRECTS) 밖이거나, 경로가 거친 쪽으로 정한 방향(DIRECT_BY_WAYS)과 다르거나, 방향 근거가 거친 쪽마다의 CQ 와
    다르거나, 경로가 거치지 않는 관계이면 어긋남이다. 경로가 한 관계를 두 쪽으로 거치면 방향과 방향 근거를 견주지 않고
    어긋남 한 건이다(역방향 관계를 따로 둔다, 관계 설정 가이드 4.3절). 관계유형이 역방향을 두지 않는 값 성격 유형인데 방향이
    REVERSE_DIRECTIONAL 이면 어긋남이다(가이드 4.4절). 방향 근거가 12절 행과 맞는 `사람 수정(12절 No.<번호>)`이면 경로와
    대조하지 않고, 경로가 실제로 거치는 홉만 방향과 대조한다(결정 130·369). 값 성격 유형의 역방향과 경로가 거치지 않는 것은
    막지 않고 human_checks 가 ⑥에서 묻게 한다(작업목록 29-2). 그 표기가 12절 행과 맞지 않으면 어긋남이다."""
    rows, have = _rows_with(rep, res, "7", "관계 설계", ("방향", "방향 근거"))
    kinds = {r.name: r for r in types}
    rels = {}
    for no, r in rows:
        name = dri.clean(r.get("관계", ""))
        if not dri.is_none(name):
            rels[(name, dri.clean(r.get("출발", "")), dri.clean(r.get("도착", "")))] = (no, r)
    walked = _walk_paths(rep, res, rels)
    for key, (no, r) in rels.items():
        where = "7절 No.%s '%s'" % (no, key[0])
        cell = dri.clean(r.get("방향근거", "")) if "방향 근거" in have else ""
        human = og.human_mark(rep, cell, key[0])
        if human is not None and human[0]:
            direct, ways = _check_direct_value(res, where, r, have), walked.get(key, {})
            if direct and ways and DIRECT_BY_WAYS.get(frozenset(ways)) != direct:
                res.mismatches.append({"자리": where + " 방향",
                                       "까닭": "사람이 남긴 방향('%s')과 5.1절 응답 경로가 거친 쪽(%s)이 다르다. Graphio 탐색은 방향을 "
                                               "따르므로 그 경로로는 답할 수 없다. 그 CQ의 5.1절 행을 다른 경로로 고치거나 '%s(사유: "
                                               "사람 수정)'으로 고친다(결정 369)" % (direct, _ways_text(ways), dri.NO_PATH)})
            continue
        ways = walked.get(key, {})
        if not ways:
            res.mismatches.append({"자리": where, "까닭": "5.1절 응답 경로가 거치지 않는 관계다. CQ가 요구하지 않는 관계는 "
                                                       "만들지 않는다. 사람이 ⑥ 답 '다'나 '--note' 요청으로 남긴 관계면 방향 근거 "
                                                       "칸에 '사람 수정(12절 No.<번호>)'을, 단계 끝 멈춤의 「직접 입력」 답으로 "
                                                       "남긴 관계면 '직접 입력(12절 No.<번호>)'을 적는다"})
        direct = _check_direct_value(res, where, r, have)
        _check_reverse_kind(res, where, r, direct, kinds)
        want = DIRECT_BY_WAYS.get(frozenset(ways))
        if ways and want is None:
            res.mismatches.append({"자리": where + " 방향",
                                   "까닭": "5.1절 응답 경로가 이 관계를 두 쪽(%s)으로 거친다. 한 관계는 한쪽 화살표만 받는다. 도착에서 "
                                           "출발 쪽으로 거치는 CQ에는 출발·도착·연결 속성이 같은 역방향 관계(REVERSE_DIRECTIONAL)를 "
                                           "따로 두고 그 CQ 응답 경로의 '←' 뒤 괄호에 역방향 관계 이름을 적는다(관계 설정 가이드 "
                                           "4.3절)" % _ways_text(ways)})
            continue
        if direct and ways and direct != want:
            res.mismatches.append({"자리": where + " 방향",
                                   "까닭": "5.1절 응답 경로가 거친 쪽(%s)으로 정한 방향은 '%s'인데 '%s'이다"
                                           % (_ways_text(ways), want, direct)})
        if "방향 근거" not in have:
            continue
        if _blank(cell):
            res.missing.append(where + " 방향 근거")
        elif human is not None:
            _mark_mismatch(res, where, "방향 근거", "적힌 값 '%s'의 %s 기록이 12절과 맞지 않는다. %s"
                           % (cell, human[2].name, human[1]), human[1])
        elif ways and _read_ways(cell) != {w: set(c) for w, c in ways.items()}:
            res.mismatches.append({"자리": where + " 방향 근거",
                                   "까닭": "적힌 값('%s')이 5.1절 응답 경로가 거친 쪽과 CQ('%s')와 다르다"
                                           % (cell, _ways_text(ways))})


def _check_direct_value(res, where, r, have):
    """7절 '방향' 칸이 비었으면 빠짐, 닫힌 값(dri.REPORT_DIRECTS) 밖이면 어긋남. 쓸 수 있는 값이면 그 값, 아니면 None."""
    if "방향" not in have:
        return None
    direct = dri.clean(r.get("방향", ""))
    if _blank(direct):
        res.missing.append(where + " 방향")
    elif direct not in dri.REPORT_DIRECTS:
        res.mismatches.append({"자리": where + " 방향", "까닭": "적힌 값('%s')은 방향 닫힌 값(%s) 가운데 하나가 아니다. 두 쪽으로 "
                                                            "거치는 연결은 짝 관계 둘로 둔다(관계 설정 가이드 4.3절)"
                                                            % (direct, _quoted(dri.REPORT_DIRECTS))})
    else:
        return direct
    return None


def _check_reverse_kind(res, where, r, direct, kinds):
    """관계유형이 역방향을 두지 않는 값 성격 유형(관계 설정 가이드 3.2 표 「역방향」 칸 '두지 않음')인데 방향이
    REVERSE_DIRECTIONAL 이면 어긋남(가이드 4.4절). 관계유형 칸을 읽지 못하면 L-관계가 세므로 보지 않는다."""
    kind = kinds.get(dri.clean(dri.pick(r, "관계유형")))
    if direct == DIRECT_BY_WAYS[frozenset("←")] and kind is not None and not kind.has_reverse:
        res.mismatches.append({"자리": where + " 방향",
                               "까닭": "관계유형이 역방향을 두지 않는 값 성격 유형('%s')인데 '%s'이다. 이 연결을 도착 쪽에서 시작해 "
                                       "거치는 CQ는 응답 경로를 관계 대신 출발 개념의 연결 속성 값 조건으로 적는다(관계 설정 "
                                       "가이드 4.4절)" % (kind.name, direct)})


# ── 사람이 남긴 관계의 확인(작업목록 29-2, 관계 설정 가이드 4.5절) ─────────────────

HUMAN_HEAD = "사람 관계"          # ⑥ 개별 확인 항목 열쇠 머리말 '사람 관계:<관계 이름>'. 12절 승인 행의 대상도 이 열쇠다
APPROVE = "승인한다"               # 그 항목의 「가」. 12절 승인 행의 고른 값이 이 글자로 시작한다
REVERSE_VALUE, UNUSED, LOST = "값 성격 관계유형의 역방향", "CQ 응답 경로에 쓰이지 않음", "답할 수 없게 되는 CQ"
HumanCheck = namedtuple("HumanCheck", "name no log_no problems used lost approved")
COPY_ROUND = re.compile(r"-r(\d+)\.md$")


class _Sink:
    """_walk_paths 가 내는 어긋남을 버리는 관문 결과. 경로 어긋남은 관문 1이 센다."""

    def __init__(self):
        self.missing, self.mismatches = [], []


def human_key(name):
    return "%s:%s" % (HUMAN_HEAD, name)


def _human_no(rep, r, name, log):
    """7절 행의 방향 근거와 뜻 근거 칸 가운데 12절 행과 맞는 사람 표기(og.HUMAN_MARKS)가 가리키는 12절 No. 가운데 12절(log)에서
    가장 뒤에 있는 것, 맞는 표기가 없으면 None. 승인 뒤 같은 관계를 다시 고친 사람 수정 행을 한 칸만 가리켜도 그 행부터 승인
    행을 찾게 한다(관계 설정 가이드 4.5절, 33번 관문 결함 4)."""
    nos = []
    for col in ("방향 근거", "뜻 근거"):
        cell = dri.pick(r, col)
        got = og.human_mark(rep, cell, name)
        if got is not None and got[0]:
            nos.append(next(no for mark, no in og.find_marks(cell) if mark in og.HUMAN_MARKS))
    order = {no: i for i, (no, _) in enumerate(log)}
    return max(nos, key=lambda no: order.get(no, -1), default=None)


def base_report(rep):
    """사람이 관계를 고치기 전 설계로 견줄 리포트. 이번 차수 첫 회차 사본, 없으면 앞 차수 설계 리포트, 둘 다 없거나 읽지
    못하면 None 이다. 첫 회차 사본은 ⑥에서 처음 보인 설계라 뒤 회차와 관문 2에서도 같은 기준이 된다."""
    copies = [p for p in rep.round_copies() if COPY_ROUND.search(dri.nfc(p))]
    path = (min(copies, key=lambda p: int(COPY_ROUND.search(dri.nfc(p)).group(1))) if copies
            else dri.prev_report_path(rep))
    if not path or os.path.abspath(path) == os.path.abspath(rep.path):
        return None
    try:
        return dri.read_report(path)
    except di.ReadError:
        return None


def _lost_cqs(rep, base, name):
    """기준 리포트에서 응답 경로가 관계 name 을 거쳤는데 지금 5.1절이 '경로 없음'인 CQ 번호 목록."""
    if base is None:
        return []
    now = {dri.cq_number(dri.pick(r, "CQ")): dri.clean(dri.pick(r, "응답 경로")) for _, r in rep.rows("5.1")}
    out = []
    for _, r in base.rows("5.1"):
        cq, path = dri.cq_number(dri.pick(r, "CQ")), dri.clean(dri.pick(r, "응답 경로"))
        if cq and cq not in out and not path.startswith(dri.NO_PATH) and now.get(cq, "").startswith(dri.NO_PATH) \
                and any(dri.same_name(step[0], name) for step in dri.route(path).steps):
            out.append(cq)
    return out


def _approved(log, mark_no, name):
    """12절에서 사람 표기 행(mark_no)과 같거나 뒤에 그려진 승인 행이 있는가. 승인 행은 대상이나 연쇄 대상에
    '사람 관계:<name>'이 들고, 고른 값이 '승인한다'로, 정한 쪽이 '사람'으로 시작하며, 적용 상태가 '적용'인 행이다."""
    start = next((i for i, (no, _) in enumerate(log) if no == mark_no), None)
    if start is None:
        return False
    return any(og.names_target(row, human_key(name)) and dri.clean(dri.pick(row, "고른 값")).startswith(APPROVE)
               and dri.clean(dri.pick(row, "정한 쪽")).startswith("사람")
               and dri.clean(dri.pick(row, "적용 상태")) == og.APPLIED_STATE for _, row in log[start:])


def human_checks(rep):
    """확인할 문제가 있는 사람 관계 [HumanCheck](설계 문서 19 15.2절). 사람 관계는 7절 방향 근거나 뜻 근거가 12절과 맞는 사람
    표기인 관계이고, 문제는 값 성격 관계유형의 역방향, CQ 응답 경로에 쓰이지 않음, 답할 수 없게 되는 CQ(base_report 와
    견줌) 가운데 걸린 것이다. 사람이 뺀 관계는 기준 리포트 7절에 있고 지금 7절에 없으며 12절 '사람 수정' 행이 가리키는
    관계이고, 답할 수 없게 되는 CQ만 본다. no 는 7절 No.(뺀 관계는 None), log_no 는 사람 표기(두 칸 가운데 12절에서 가장 뒤
    행)나 '사람 수정' 행의 12절 No., used 는 5.1절 경로가 거치는 '<CQ 번호> <화살표>' 목록, approved 는 그 행과 같거나 뒤에 승인
    행이 있는지다."""
    kinds = {t.name: t for t in relation_types()}
    log = [(str(no), row) for no, row in rep.rows(og.LOG_SECTION)]
    rels = {}
    for no, r in rep.rows("7"):
        name = dri.clean(r.get("관계", "")).replace("`", "")
        if not dri.is_none(name):
            rels[(name, dri.clean(r.get("출발", "")), dri.clean(r.get("도착", "")))] = (no, r)
    walked = _walk_paths(rep, _Sink(), rels)
    base = base_report(rep)
    out = []
    for key, (no, r) in rels.items():
        mark = _human_no(rep, r, key[0], log)
        if mark is None:
            continue
        kind, problems = kinds.get(dri.clean(dri.pick(r, "관계유형"))), []
        if kind is not None and not kind.has_reverse and dri.clean(r.get("방향", "")) == DIRECT_BY_WAYS[frozenset("←")]:
            problems.append(REVERSE_VALUE)
        ways = walked.get(key, {})
        if not ways:
            problems.append(UNUSED)
        lost = _lost_cqs(rep, base, key[0])
        if lost:
            problems.append(LOST)
        if problems:
            used = ["%s %s" % (cq, w) for w in WAYS for cq in ways.get(w, [])]
            out.append(HumanCheck(key[0], no, mark, problems, used, lost, _approved(log, mark, key[0])))
    now = {dri.squeeze_name_key(k[0]) for k in rels}
    for _, r in base.rows("7") if base is not None else ():
        name = dri.clean(r.get("관계", "")).replace("`", "")
        if dri.is_none(name) or dri.squeeze_name_key(name) in now:
            continue
        marks = [no for no, row in log if dri.clean(dri.pick(row, "정한 쪽")).startswith(og.HUMAN.name)
                 and og.names_target(row, og.element_key("관계", name), name)]
        lost = _lost_cqs(rep, base, name) if marks else []
        if lost:
            out.append(HumanCheck(name, None, marks[-1], [LOST], [], lost, _approved(log, marks[-1], name)))
    return out


def problem_text(check):
    return ", ".join(p + ("(%s)" % ", ".join(check.lost) if p == LOST else "") for p in check.problems)


def _check_where(check):
    return ("7절 No.%s '%s'" % (check.no, check.name) if check.no is not None
            else "12절 No.%s '%s'(사람이 뺀 관계)" % (check.log_no, check.name))


def _unapproved(rep, res):
    """확인할 문제가 있는데 12절 승인 행이 없는 사람 관계마다 어긋남 하나. --apply 차수는 ⑥을 열지 않으므로 ⑥에서 묻지 않고
    PLAN_NOT_APPLICABLE 로 멈추라고 적는다(설계 문서 19 15.4.2절)."""
    apply = og.round_mode(rep) == og.ROUND_APPLY
    for check in human_checks(rep):
        if check.approved:
            continue
        key = human_key(check.name)
        why = ("수정 계획대로 고친 사람 관계 '%s'에 확인할 문제(%s)가 있는데 수정 계획서 「결정할 것」의 승인 답을 반영한 계획 행('%s' "
               "대상, '%s'로 시작하는 고친 뒤)이 없다. 설계를 고쳐 맞추지 않고 PLAN_NOT_APPLICABLE 로 멈춘다. 다음 할 일은 사람이 "
               "--note 로 그 관계의 「결정할 것」 답을 주는 것이다" % (key, problem_text(check), key, APPROVE) if apply else
               "사람이 남긴 관계에 확인할 문제(%s)가 있는데 12절 No.%s 행보다 뒤에 '%s' 승인 행이 없다. ⑥ 개별 확인 항목 '%s'으로 "
               "사람에게 묻는다(관계 설정 가이드 4.5절)" % (problem_text(check), check.log_no, APPROVE, key))
        res.mismatches.append({"자리": _check_where(check), "까닭": why})


def check_human_approvals(rep, res):
    """관문 2·4와 W-출구. 확인할 문제가 있는 사람 관계마다 12절 승인 행이 없으면 어긋남이다. 대상이 '사람 관계:' 열쇠인 12절
    행의 정한 쪽이 '추천(사람 확인 없음)'으로 시작해도 어긋남이다. 이 항목은 「남은 항목 추천대로」와 사전 지시로 정하지
    않는다(설계 문서 19 15.4.1절)."""
    _unapproved(rep, res)
    for no, row in rep.rows(og.LOG_SECTION):
        heads = [p for p in og.cell_pieces(dri.pick(row, "대상")) if (dri.read_key(p) or ("",))[0] == HUMAN_HEAD]
        if heads and dri.clean(dri.pick(row, "정한 쪽")).startswith(og.FROM_STOP[1]):
            res.mismatches.append({"자리": "12절 No.%s 정한 쪽" % no,
                                   "까닭": "'%s' 항목은 「남은 항목 추천대로」와 사전 지시로 추천대로 정하지 않고 한 건씩 사람에게 "
                                           "묻는다(대상 %s)" % (HUMAN_HEAD, ", ".join(heads))})


def check_apply_approvals(rep, res):
    """--apply 차수의 관문 1. 승인 답이 없는 사람 관계를 막는다. 생성·검증만 차수에서는 아무것도 하지 않는다(생성 차수는 ⑥에서
    묻는다). 모델은 이 까닭으로 막히면 계획을 바꿔 고치지 않고 PLAN_NOT_APPLICABLE 로 멈춘다(fix-procedure.md 7.2절)."""
    if og.round_mode(rep) == og.ROUND_APPLY:
        _unapproved(rep, res)


def _ends(r):
    """7절 행의 (출발, 도착) 개념 이름. 공백을 뺀 글자다."""
    return dri.squeeze_name(dri.clean(r.get("출발", ""))), dri.squeeze_name(dri.clean(r.get("도착", "")))


def _pair_key(r):
    """짝 관계를 가르는 연결. 연결은 두 개념과 두 연결 속성의 묶음이라(관계 설정 가이드 0.4절) (개념, 연결 속성) 두 짝을 차례
    없이 잡아, 출발과 도착을 맞바꾼 관계도 같은 연결로 센다(check_design_doc.py 의 DOC-19 와 같은 묶음, 작업목록 33-7).
    이름은 공백을 뺀 글자로 견주고, 연결 속성은 한 짝(dri.link_join)으로 읽는다. 칸이 '없음' 류면 두 쪽을 비우고, 한 짝
    형식이 아니면 칸 글자를 두 쪽에 둔다(그 칸은 L-연결속성이 막는다)."""
    try:
        join = dri.link_join(dri.pick(r, "연결 속성")) or ("", "")
    except dri.JoinCellError:
        join = (dri.clean(dri.pick(r, "연결 속성")),) * 2
    return frozenset(zip(_ends(r), (dri.squeeze_name(j) for j in join)))


_SEAT_FIX = ("출발·도착 자리를 가이드 2장대로 하나로 정해 두 관계에 같게 적고, 그 자리의 출발에서 도착 쪽으로 거치는 관계는 '%s', "
             "도착에서 출발 쪽으로 거치는 관계는 '%s'로 적는다(가이드 4.2절 표). 방향 근거 칸, 관계 이름(가이드 5.1절 이름 틀), "
             "5.1절 응답 경로의 화살표, 정의 문서의 관계 행과 설명 첫 문장도 그 자리와 방향에 맞춘다" % dri.REPORT_DIRECTS)


def _check_pairs(rep, res):
    """L-짝(관계 설정 가이드 4.3절). 같은 연결(_pair_key)의 7절 행 묶음에 방향이 같은 관계가 둘 이상이면 뒤 행마다 어긋남이고,
    정방향 관계와 역방향 관계의 출발·도착 자리가 다르면(맞바꿈) 역방향 관계 어긋남, 자리가 같고 관계유형이 다르면 역방향
    관계의 관계유형 칸 어긋남이다. 출발과 도착을 맞바꾼 같은 방향 관계는 연결을 서로 반대쪽으로, 맞바꾼 정방향 관계와 역방향
    관계는 같은 쪽으로 거치므로 까닭이 같은 자리의 짝 관계로 고치는 길(가이드 4.2절 표)을 가리킨다(작업목록 33-7·33-7-1).
    방향이 닫힌 값 밖인 행과 빈 관계유형은 L-방향과 L-관계가 센다."""
    groups = {}
    for no, r in rep.rows("7"):
        name, direct = dri.clean(r.get("관계", "")), dri.clean(r.get("방향", ""))
        if not dri.is_none(name) and direct in dri.REPORT_DIRECTS:
            groups.setdefault(_pair_key(r), []).append((no, name, direct, dri.clean(dri.pick(r, "관계유형")), _ends(r)))
    for rows in groups.values():
        firsts = {}
        for no, name, direct, kind, ends in rows:
            if direct not in firsts:
                firsts[direct] = (no, name, kind, ends)
                continue
            first = firsts[direct]
            if ends == first[3]:
                why = ("7절 No.%s '%s'와 출발·도착·연결 속성이 같고 방향도 '%s'인 관계다. 한 연결에 정방향 관계와 역방향 관계는 "
                       "하나씩까지만 둔다. 같은 연결이면 관계 하나로 합친다(관계 설정 가이드 4.3절)" % (first[0], first[1], direct))
            else:
                why = ("7절 No.%s '%s'와 같은 연결(두 개념과 두 연결 속성)을 출발과 도착을 맞바꿔 잇고 방향도 '%s'인 관계다. 두 "
                       "관계는 이 연결을 서로 반대쪽으로 거치므로 짝 관계로 고친다. 짝 관계는 출발·도착 자리와 연결 속성이 같고, 한 "
                       "연결에 정방향 관계와 역방향 관계는 하나씩까지만 둔다(관계 설정 가이드 4.3절). "
                       % (first[0], first[1], direct)) + _SEAT_FIX
            res.mismatches.append({"자리": "7절 No.%s '%s'" % (no, name), "까닭": why})
        if len(firsts) == 2:
            (uno, uname, ukind, uends), (rno, rname, rkind, rends) = (firsts[d] for d in dri.REPORT_DIRECTS)
            if uends != rends:
                res.mismatches.append({"자리": "7절 No.%s '%s'" % (rno, rname),
                                       "까닭": "7절 No.%s '%s'('%s')와 같은 연결(두 개념과 두 연결 속성)을 출발과 도착을 맞바꿔 "
                                               "적은 '%s' 관계다. 두 관계는 이 연결을 같은 쪽으로 거치므로 짝 관계가 아니다. 짝 "
                                               "관계는 출발·도착 자리와 연결 속성이 같고 방향만 다르며, 경로가 그 연결을 두 쪽으로 "
                                               "거칠 때 둔다(관계 설정 가이드 4.2·4.3절). %s. 두 관계를 같은 쪽으로만 거치면 그쪽에는 "
                                               "관계 하나만 두므로 하나로 합친다(가이드 4.2절 표)"
                                               % ((uno, uname) + dri.REPORT_DIRECTS + (_SEAT_FIX,))})
            elif ukind and rkind and ukind != rkind:
                res.mismatches.append({"자리": "7절 No.%s '%s' 관계유형" % (rno, rname),
                                       "까닭": "짝 관계 7절 No.%s '%s'의 관계유형('%s')과 다르다('%s'). 짝 관계는 출발·도착·연결 "
                                               "속성과 관계유형이 같다(관계 설정 가이드 4.3절)" % (uno, uname, ukind, rkind)})


# ── 「속성과 제약」 표 ────────────────────────────────────────────────────────

def _constraint_rows(rep, res):
    """6.4절 「속성과 제약」 표의 행. 표나 읽는 칸이 없으면 빠짐 한 건을 세고 None."""
    try:
        return rep.constraint_rows()
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        res.missing.append(e.detail)
        return None


def _check_constraint_cells(rep, res, rows):
    concepts = set(rep.col("6.1", "개념"))
    first = {}
    for row in rows:
        where = _row_where(row)
        res.missing += ["%s %s 칸" % (where, c) for c in dri.CONSTRAINT_COLUMNS if _blank(row.cells[c])]
        for col, values in CLOSED.items():
            value = row.cells[col]
            if not _blank(value) and value not in values:
                res.mismatches.append({"자리": "%s %s" % (where, col),
                                       "까닭": "적힌 값('%s')은 닫힌 값(%s) 가운데 하나가 아니다" % (value, _quoted(values))})
        for col, word in FREE_NOT.items():
            if row.cells[col] == word:
                res.mismatches.append({"자리": "%s %s" % (where, col),
                                       "까닭": "이 값('%s')은 이 칸에 쓰지 않는다. 입력 문서가 적지 않았으면 '%s', 그 제약이 없는 속성이면 "
                                               "'%s'로 적는다" % (word, dri.UNSURE, dri.NONE)})
        for col in CONSTRAINT_KEYS:
            value = row.cells[col]
            read = None if _blank(value) or value in NOT_WRITTEN else _unreadable(col, value)
            if read is not None:
                res.mismatches.append({"자리": "%s %s" % (where, col),
                                       "까닭": "이 값('%s')을 정의 문서 [제약] 구간에 같은 글자로 옮기면 같은 값으로 읽히지 않는다(읽힌 "
                                               "항목 %s). 쌍반점(;) 뒤 토막에 쌍점(:)이 들거나 쌍반점으로 끝나는 값은 다르게 "
                                               "읽힌다" % (value, read)})
        ref = row.cells["참조"]
        if not _blank(ref) and ref not in REF_WORDS and ref not in concepts:
            res.mismatches.append({"자리": "%s 참조" % where,
                                   "까닭": "적힌 값('%s')은 6.1절 개념 이름도 %s도 아니다" % (ref, _quoted(REF_WORDS))})
        concept = row.cells["개념"]
        if not _blank(concept) and concept not in concepts:
            res.mismatches.append({"자리": "%s 개념" % where, "까닭": "6.1절 개념 목록에 없는 개념이다"})
        if row.key in first:
            res.mismatches.append({"자리": where, "까닭": "6.4절 No.%s와 같은 속성의 행이다. 속성마다 한 행만 둔다" % first[row.key].no})
        first.setdefault(row.key, row)


def _written(desc):
    """속성 설명 끝 [제약] 구간의 ([(항목, 값)], 형식 문제 목록). 구간이 없으면 (None, []).
    쌍반점으로 나눈 토막 가운데 쌍점이 든 토막만 새 항목을 연다. 쌍점이 없는 토막은 쌍반점째 앞 항목 값에 붙여, 쌍반점이 든
    6.4절 값을 같은 글자로 옮긴 구간이 그 값으로 읽힌다. 빈 토막(끝에 붙은 쌍반점 등)은 건너뛴다. 관문 1은 6.4절 값을 이
    함수로 다시 읽어(_unreadable) 같은 값으로 읽히지 않는 칸을 막는다."""
    text = _squash(desc)
    count = text.count(CONSTRAINT_MARK)
    if not count:
        return None, []
    problems = ["[제약] 구간이 %d개다. 속성 설명 끝에 하나만 둔다" % count] if count > 1 else []
    pieces = []
    for piece in text.split(CONSTRAINT_MARK, 1)[1].split(";"):
        if not piece.strip():
            continue
        if ":" in piece or not pieces:
            pieces.append(piece)
        else:
            pieces[-1] += ";" + piece
    items = []
    for piece in pieces:
        key, sep, value = piece.partition(":")
        if not sep or not key.strip():
            problems.append("'<항목>: <값>' 형식이 아닌 토막이 있다('%s')" % piece.strip())
        else:
            items.append((key.strip(), value.strip()))
    if not items and not problems:
        problems.append("항목이 없는 [제약] 구간이 있다")
    return items, problems


def _unreadable(key, value):
    """6.4절 칸 값을 [제약] 구간에 같은 글자로 옮겼을 때 관문 4가 다르게 읽으면 읽힌 항목과 형식 문제를 적은 글, 같게 읽으면 None."""
    items, problems = _written("%s %s: %s" % (CONSTRAINT_MARK, key, value))
    if not problems and items == [(key, _squash(value))]:
        return None
    return ", ".join(["'%s: %s'" % kv for kv in items] + problems)


def constraint_problems(row, desc):
    """「속성과 제약」 표 한 행(row)과 정의 문서 속성 설명(desc, 설명 칸이 없으면 None)의 [제약] 구간이 어긋난 까닭 목록.
    표 값이 '해당 없음'·'입력 문서에 없음'인 항목은 구간에 없어야 하고, 그 밖의 값은 같은 글자로 있어야 한다. 표 칸이
    빈 항목은 관문이 빠짐으로 세므로 대조하지 않는다."""
    want = {k: row.cells[k] for k in CONSTRAINT_KEYS if row.cells[k] not in NOT_WRITTEN and not _blank(row.cells[k])}
    if desc is None:
        return ["정의 문서 속성 표에 설명 칸이 없어 [제약] 구간을 대조할 수 없다"] if want else []
    items, out = _written(desc)
    if items is None:
        return (["[제약] 구간이 없다. 6.4절 No.%s의 %s 항목을 옮긴다" % (row.no, _quoted(want))] if want else [])
    got = {}
    for key, value in items:
        if key not in CONSTRAINT_KEYS:
            out.append("'%s' 항목은 [제약] 구간에 적는 항목(%s)이 아니다" % (key, ", ".join(CONSTRAINT_KEYS)))
        elif key in got:
            out.append("'%s' 항목이 둘 이상이다" % key)
        else:
            got[key] = value
    for key in CONSTRAINT_KEYS:
        if _blank(row.cells[key]):
            continue
        if key in want and key not in got:
            out.append("'%s' 항목이 없다. 6.4절 No.%s 값은 '%s'이다" % (key, row.no, want[key]))
        elif key in got and key not in want:
            out.append("'%s' 항목이 남는다. 6.4절 No.%s 값('%s')은 [제약] 구간에 적지 않는 값이다" % (key, row.no, row.cells[key]))
        elif key in got and _squash(got[key]) != _squash(want[key]):
            out.append("'%s' 항목의 값('%s')이 6.4절 No.%s 값('%s')과 다르다" % (key, got[key], row.no, want[key]))
    order = [k for k, _ in items if k in CONSTRAINT_KEYS]
    if order != sorted(order, key=CONSTRAINT_KEYS.index):
        out.append("항목 차례가 정해진 차례(%s)와 다르다" % ", ".join(CONSTRAINT_KEYS))
    return out


def _check_definition(res, rows, idx):
    """관문 4. 정의 문서 속성마다 표 행이 있는지는 부르는 쪽이 빠짐으로 세고, 여기서는 정의 문서에 없는 표 행과
    [제약] 구간을 본다. 같은 속성의 행이 여럿이면 앞 행으로 대조한다(뒤 행은 표 검사가 어긋남으로 셌다)."""
    defined = {(c.name, p.name) for c in idx.concepts for p in c.children if c.name and p.name}
    named = {dri.squeeze_name_key(k): k for k in defined}     # 설계 리포트 이름은 띄어 쓸 수 있어 공백을 빼고 견준다(결정 171)
    first = {}
    for row in rows:
        if all(row.key) and dri.squeeze_name_key(row.key) not in named:
            res.mismatches.append({"자리": _row_where(row), "까닭": "정의 문서에 없는 속성의 행이다"})
        first.setdefault(dri.squeeze_name_key(row.key), row)
    for skey, row in first.items():
        for prop in _find_property(idx, named[skey]) if skey in named else ():
            for why in constraint_problems(row, idx.prop_desc(prop.parent, prop)):
                res.mismatches.append({"자리": "%s 설명의 [제약] 구간" % prop.location(), "까닭": why})
    return defined


# ── 관계 설명 첫 문장(D-관계문장) ─────────────────────────────────────────────

SENTENCE_END = re.compile(r"[.?!。](?=\s|$)")


def first_sentence(text):
    """설명의 첫 문장. 첫 마침 부호(뒤가 빈칸이거나 글 끝인 . ? ! 。)까지이고, 마침 부호가 없으면 글 전체다."""
    m = SENTENCE_END.search(text or "")
    return (text or "")[:m.end()] if m else (text or "")


def _mark_spans(text, mark):
    """빈칸 차이를 보지 않고 찾은 표지 mark 의 자리 [(시작, 끝)]."""
    return [m.span() for m in re.finditer(r"\s*".join(map(re.escape, dri.squeeze_name(mark))), text)]


def _mark_hits(sentence, marks, others):
    """sentence 에서 센 표지가 있으면 None, 없으면 다른 방향 표지 안에 들어 세지 않은 표지 [(표지, 감싼 다른 방향 표지)].
    빈칸 차이는 보지 않는다. 같은 관계유형의 다른 방향 표지(others)가 낱말 끝까지 나온 자리 안에 든 표지는 세지 않는다.
    소속의 역방향 표지 「묶음에 든」과 실현의 「구현한」은 정방향 표지 「묶음에 든다」·「구현한다」의 앞부분이라, 그 자리를 세면
    정방향 문장이 역방향 표지를 가진 것이 된다(33번 관문 결함 2). 낱말 끝을 보는 까닭은 「구현한 다른 물품」처럼 역방향 표지 뒤
    낱말이 「다」로 시작하는 문장을 정방향 표지로 읽지 않으려는 것이다."""
    covers = [(s, e, o) for o in others for s, e in _mark_spans(sentence, o) if not re.match(r"\w", sentence[e:e + 1])]
    hidden = []
    for m in marks:
        for s, e in _mark_spans(sentence, m):
            around = [o for cs, ce, o in covers if cs <= s and e <= ce]
            if not around:
                return None
            hidden.append((m, around[0]))
    return hidden


def sentence_faults(rep, idx, types=None):
    """D-관계문장(관계 설정 가이드 6장·8.1절)에 걸리는 정의 문서 관계 [SentenceFault]. 정의 문서 관계마다 7절에서 공백을 뺀
    이름이 같은 행을 찾아, 방향이 UNIDIRECTIONAL 이면 그 관계유형의 정방향 틀 표지, REVERSE_DIRECTIONAL 이면 역방향 틀 표지
    가운데 하나가 설명 첫 문장에 있어야 한다(_mark_hits. 빈칸 차이는 무시하고, 다른 방향 표지 안에 든 자리는 세지 않는다).
    7절에 없는 관계(D-대조가 센다), 관계유형이 쓰는 유형 밖이거나
    방향이 두 값 밖이거나 그 방향의 표지가 없는 관계(L-관계·L-방향이 센다), 12절에 '관계유형:<관계 이름>' 열쇠의 「직접 입력」
    답 행이 있는 관계(가이드 3.4절)는 보지 않는다. 표지는 형식만 보므로 뜻이 맞는지는 가리지 못한다."""
    kinds = {t.name: t for t in (types or relation_types()) if t.in_use}
    rows = {}
    for _, r in rep.rows("7"):
        name = dri.clean(r.get("관계", ""))
        if not dri.is_none(name):
            rows.setdefault(dri.squeeze_name(name), r)
    log = [r for _, r in rep.rows(og.LOG_SECTION)]
    out = []
    for rel in idx.relations:
        r = rows.get(dri.squeeze_name(rel.name))
        kind = kinds.get(dri.clean(dri.pick(r, "관계유형"))) if r is not None else None
        direct = dri.clean(r.get("방향", "")) if r is not None else None
        if kind is None or direct not in dri.REPORT_DIRECTS:
            continue
        forward = direct == DIRECT_BY_WAYS[frozenset("→")]
        marks, others = (kind.forward_marks, kind.reverse_marks) if forward else (kind.reverse_marks, kind.forward_marks)
        key = "%s:%s" % (TYPE_CHECK_HEAD, dri.clean(r.get("관계", "")))
        if not marks or any(dri.clean(dri.pick(row, "고른 값")) == og.DIRECT.chosen and og.names_target(row, key)
                            for row in log):
            continue
        sentence = first_sentence(idx.relation_desc(rel))
        hidden = _mark_hits(sentence, marks, others)
        if hidden is not None:
            out.append(SentenceFault(rel, kind.name, direct, marks, sentence, hidden))
    return out


# ── 관문 ──────────────────────────────────────────────────────────────────────

def _check(rep, res, idx):
    types = relation_types()    # 관계유형 표가 어긋나면 res 를 고치기 전에 스킬 쪽 실패로 멈춘다
    hop_limits = og.check(rep, res)
    if hasattr(res, "hop_limits"):
        res.hop_limits = hop_limits
    sources = _basis_sources(rep)
    _check_concepts(rep, res, sources)
    _check_relations(rep, res, sources, types)
    _check_directions(rep, res, types)
    _check_pairs(rep, res)
    if idx is None:
        check_apply_approvals(rep, res)
    else:
        check_human_approvals(rep, res)
    _check_property_rows(rep, res, idx, rep.props(include_title=False))


def _check_property_rows(rep, res, idx, wanted):
    rows = _constraint_rows(rep, res)
    if rows is None:
        return
    _check_constraint_cells(rep, res, rows)
    for row in og.unexplained_rows(rep, rows):
        res.mismatches.append({"자리": _row_where(row), "까닭": "5.1절 사용 속성, 6.1절 식별 속성, 6.3절, 7절 연결 속성 어디에도 "
                                                               "밝히지 않은 속성의 행이다. CQ가 요구하거나 규격이 요구하는 "
                                                               "속성만 둔다(결정 154)"})
    wanted = set(wanted)
    if idx is not None:
        wanted |= _check_definition(res, rows, idx)
    _missing_rows(res, rows, wanted)


def _missing_rows(res, rows, wanted):
    have = {dri.squeeze_name_key(row.key) for row in rows}
    res.missing += ["6.4절 「속성과 제약」 표의 '%s › %s' 행" % key for key in sorted(wanted)
                    if dri.squeeze_name_key(key) not in have]


def check_definition_rows(rep, res, idx):
    """출구 관문 D-대조. 정의 문서에 없는 6.4절 행, [제약] 구간과 다른 제약, 설계 리포트가 밝히지 않았는데 정의 문서에만 있는
    속성의 빠진 6.4절 행을 센다. 설계 리포트가 밝힌 속성의 빠진 행은 P-속성제약이 센다. 6.4절을 읽지 못하면 세지 않는다."""
    try:
        rows = rep.constraint_rows()
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return
    told = {dri.squeeze_name_key(k) for k in rep.props(include_title=False)}
    _missing_rows(res, rows, {k for k in _check_definition(res, rows, idx) if dri.squeeze_name_key(k) not in told})


# 출구 관문(stage_gate.py)이 검사 하나씩 부르는 하위 검사. 관문 1·4의 _check 는 이것들을 위 차례로 함께 부른다.

def check_concept_basis(rep, res):
    """6.1절 정의 근거."""
    _check_concepts(rep, res, _basis_sources(rep))


def check_relation_types(rep, res):
    """7절 관계유형·뜻 근거. 관계유형 표가 어긋나면 GuideTableError."""
    _check_relations(rep, res, _basis_sources(rep), relation_types())


def check_directions(rep, res):
    """7절 방향·방향 근거와 5.1절 응답 경로, 값 성격 관계유형의 역방향. 관계유형 표가 어긋나면 GuideTableError."""
    _check_directions(rep, res, relation_types())


def check_pairs(rep, res):
    """7절 짝 관계(같은 연결의 관계. 출발과 도착을 맞바꾼 관계도 같은 연결이고, 짝은 출발·도착 자리가 같다)."""
    _check_pairs(rep, res)


def _own_and_link_props(rep):
    own = rep.props(include_title=False, include_links=False)
    squeezed = {dri.squeeze_name_key(k) for k in own}
    return own, {k for k in rep.props(include_title=False) if dri.squeeze_name_key(k) not in squeezed}


def check_property_rows(rep, res):
    """6.4절 「속성과 제약」 표의 칸과 닫힌 값, 밝히지 않은 속성의 행, 그리고 5.1절 사용 속성·6.1절 식별 속성·6.3절이 밝힌
    속성마다 표 행이 있는지. 7절 연결 속성에만 나오는 속성의 행은 check_link_property_rows 가 센다."""
    _check_property_rows(rep, res, None, _own_and_link_props(rep)[0])


def check_link_property_rows(rep, res):
    """7절 연결 속성에만 나오는 속성마다 6.4절 표 행이 있는지. 표를 읽지 못하면 check_property_rows 가 세므로 세지 않는다."""
    try:
        rows = rep.constraint_rows()
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return
    _missing_rows(res, rows, _own_and_link_props(rep)[1])


def check_design_stage(rep, res):
    """관문 1(--stage 설계). 6.1절 정의 근거와 7절 뜻 근거가 비었으면 빠짐, CQ 번호나 입력 문서 이름으로 시작하지 않으면
    어긋남이다. 7절 관계유형이 비었으면 빠짐, 관계 설정 가이드 3.2 표의 쓰는 관계유형 밖이면 어긋남이다.
    7절 방향·방향 근거가 비었으면 빠짐, 5.1절 응답 경로와 맞지 않으면 어긋남이다(_check_directions). 같은 연결(두
    개념과 두 연결 속성, 출발과 도착을 맞바꾼 관계 포함)의 관계는 정방향 관계와 역방향 관계 하나씩까지이고 출발·도착 자리와
    관계유형이 같아야 한다(_check_pairs).
    6.4절 「속성과 제약」 표는 빈칸을 빠짐으로, 닫힌 값 밖의 값과 6.1절에 없는 개념·참조, [제약] 구간에 같은 글자로 옮기면
    관문 4가 같은 값으로 읽지 못하는 제약 값(쌍반점 뒤 토막에 쌍점이 든 값 등)을 어긋남으로 센다. 설계 리포트가
    밝힌 속성(5.1절 사용 속성, 6.3절, 6.1절 식별 속성, 7절 연결 속성)마다 표 행이 없으면 빠짐이다."""
    _check(rep, res, None)


def check_after_verify(rep, res, definition_path):
    """관문 4(--stage 검증뒤). check_design_stage 의 검사에 더해, 정의 문서 속성마다 표 행이 없으면 빠짐, 정의 문서에 없는
    속성의 행과 표의 제약이 속성 설명 [제약] 구간과 맞지 않는 곳(빠진 항목, 남는 항목, 다른 값, 차례)은 어긋남이다.
    명칭형 식별 속성과 유형별 필수 제약은 여기서 세지 않는다(principle_candidates). 정의 문서를 읽지 못하면 di.ReadError."""
    _check(rep, res, di.load(definition_path))


# ── DSN 후보 ──────────────────────────────────────────────────────────────────

def _readable_rows(rep):
    try:
        return rep.constraint_rows()
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return []


def _name_key_candidates(idx, kinds):
    """DSN-01 후보. 식별 속성인 명칭형 속성과, 대표 표시 속성이 아닌 명칭형 속성으로 이은 관계."""
    out = []
    for concept in idx.concepts:
        for prop in idx.pk_rows(concept) or ():
            if kinds.get(dri.squeeze_name_key((concept.name, prop.name))) == NAME_KIND:
                out.append({"규칙": "DSN-01", "위치": prop.location(),
                            "까닭": "「속성과 제약」 표의 속성 유형이 명칭형인 속성을 식별 속성으로 두었다"})
    for rel in idx.relations:
        sides = []
        for side, concept, prop in (("출발", rel.source, rel.source_prop), ("도착", rel.target, rel.target_prop)):
            titles = {t.name for c in idx.find_concepts(concept) for t in idx.title_rows(c) or ()}
            if kinds.get(dri.squeeze_name_key((concept, prop))) == NAME_KIND and prop not in titles:
                sides.append("%s 쪽 '%s'" % (side, prop))
        if sides:
            out.append({"규칙": "DSN-01", "위치": rel.location(),
                        "까닭": "%s 연결 속성이 「속성과 제약」 표에서 명칭형이고 대표 표시 속성이 아니다" % ", ".join(sides)})
    return out


def _find_property(idx, key):
    """설계 리포트 (개념, 속성) 이름으로 정의 문서 속성을 찾는다. 공백을 뺀 글자로 견준다(결정 171)."""
    want = dri.squeeze_name_key(key)
    return [p for c in idx.concepts for p in c.children if dri.squeeze_name_key((c.name, p.name)) == want]


def _constraint_candidates(rows, idx):
    """DSN-08 후보. 속성 유형이 늘 적게 한 칸(REQUIRED_BY_KIND)이 비었거나 '해당 없음'인 속성."""
    out, seen = [], set()
    for row in rows:
        if row.key in seen:
            continue
        seen.add(row.key)
        kind = row.cells["속성 유형"]
        col = REQUIRED_BY_KIND.get(kind)
        if col is None or not (_blank(row.cells[col]) or row.cells[col] == dri.NONE):
            continue
        state = "비었다" if _blank(row.cells[col]) else "'%s'이다" % dri.NONE
        found = _find_property(idx, row.key) if idx is not None and all(row.key) else []
        for where in [p.location() for p in found] or [_prop_where(row.key)]:
            out.append({"규칙": "DSN-08", "위치": where,
                        "까닭": "속성 유형이 %s인데 「속성과 제약」 표 6.4절 No.%s %s 칸이 %s" % (kind, row.no, col, state)})
    return out


def principle_candidates(rep, definition_path=None):
    """DSN-01·DSN-08 후보 [{"규칙", "위치", "까닭"}]. 관문을 멈추지 않는다. 위치는 검증 리포트 위치 표기다(정의 문서에서
    찾으면 줄 번호까지, 찾지 못하거나 정의 문서 없이 부르면 줄 번호를 뺀 형식). 정의 문서 없이 부르면 「속성과 제약」 표만으로
    셀 수 있는 DSN-08 후보만 낸다. '확인 필요'로 적은 칸은 후보가 아니다. 6.4절 표가 없으면 빈 목록이다."""
    rows = _readable_rows(rep)
    idx = di.load(definition_path) if definition_path else None
    kinds = {}      # 6.4절은 사람용(띄어 쓴) 이름이라 공백을 뺀 열쇠로 정의 문서 이름과 맞춘다(결정 171)
    for row in rows:
        kinds.setdefault(dri.squeeze_name_key(row.key), row.cells["속성 유형"])
    return (_name_key_candidates(idx, kinds) if idx is not None else []) + _constraint_candidates(rows, idx)
