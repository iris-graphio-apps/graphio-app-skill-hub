#!/usr/bin/env python3
"""설계 원칙 관문 검사 공용 모듈. 도구가 아니다. check_design_report.py 가 불러 쓴다.

설계 리포트의 설계 원칙 칸(6.1절 정의 근거, 7절 뜻 근거·관계 종류, 6.4절 「속성과 제약」 표)과 7절 방향 칸(방향·방향
근거를 5.1절 응답 경로와 대조)을 보고, 관문 4에서는 정의 문서 속성 설명의 [제약] 구간을 그 표와 대조한다. 규칙 번호를
내지 않고 관문 결과의 빠짐·어긋남만 더한다.
DSN-01·DSN-08 후보는 관문을 멈추지 않고 목록으로만 돌려준다. check_design_report.py 를 가져다 쓰지 않는다(그 파일이
이 모듈을 부르므로 가져다 쓰면 순환 참조가 된다).

    import principle_gate as gate                     # 스크립트 폴더가 sys.path[0] 이라 그대로 읽힌다
    gate.check_design_stage(rep, res)                 # 관문 1(--stage 설계)
    gate.check_after_verify(rep, res, "정의.md")      # 관문 4(--stage 검증뒤). 관문 1 검사를 함께 한다
    gate.principle_candidates(rep, "정의.md")         # [{"규칙", "위치", "까닭"}]. 정의 문서 없이 부르면 DSN-08 후보만
    gate.relation_kind_pairs()                        # 구조 패턴 문서 짝 표 (Pair(관계 종류, 구조 패턴 No., 구조 패턴), ...)
    gate.pattern_names()                              # 구조 패턴 문서 3.1 패턴 목록의 패턴 이름 목록
    gate.check_concept_basis(rep, res)                # 관문 1·4 검사를 나눈 하위 검사. 출구 관문(stage_gate.py)이 하나씩 부른다.
    gate.check_relation_kinds(rep, res)               # check_concept_basis, check_relation_kinds, check_directions,
    gate.check_property_rows(rep, res) ...            # check_property_rows, check_link_property_rows, check_definition_rows

부르는 쪽이 할 일
- 관문 1은 check_design_stage(rep, res)를, 관문 4는 check_after_verify(rep, res, <정의 문서 경로>)를 부른다. 관문 4에서
  check_design_stage 를 따로 부르지 않는다. 같은 빠짐이 두 번 나온다.
- rep 는 design_report_index.read_report 가 읽은 설계 리포트다. res 는 missing(문자열 목록)과 mismatches(사전 목록)를
  가진 관문 결과이고 두 함수는 거기에 더하기만 한다. 어긋남 사전은 {"자리", "까닭"} 두 칸이다.
- 관문 4는 principle_candidates(rep, <정의 문서 경로>)도 불러 --json 의 principle_candidates[] 칸에 그대로 낸다. 이 목록은
  관문 판정과 종료 코드에 넣지 않는다. 스킬이 이 목록과 입력 문서를 견주어 검증 리포트 4.2절에 DSN 행을 적는다.
- 구조 패턴 문서의 짝 표를 읽지 못하면 PairTableError(스킬 쪽 실패)를, 정의 문서를 읽지 못하면
  definition_index.ReadError(입력 쪽 멈춤)를 올린다. 설계 리포트의 절·칸이 없는 것은 예외가 아니라 빠짐으로 센다.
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

PAIR_HEAD = ("관계 종류", "구조 패턴 No.", "구조 패턴")
PATTERN_HEAD = ("No.", "패턴 이름(원래 이름)")   # 3.1 패턴 목록 표 머리글의 앞 두 칸
# 7절 구조 패턴 칸에서 여러 패턴을 잇는 글자. 패턴 이름 안의 가운뎃점(소속·위치)은 앞뒤에 빈칸이 없다
PATTERN_JOIN = " · "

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
HUMAN = og.MARK_BY_NAME["사람 수정"]     # 방향 근거·뜻 근거 칸의 사람 수정 표기(결정 130·161)
HUMAN_MARKS = (HUMAN, og.DIRECT)        # 단계 끝 멈춤의 「직접 입력」 답으로 남긴 관계도 같은 방식으로 받는다(결정 163·164)

Pair = namedtuple("Pair", "kind no pattern")


class PairTableError(Exception):
    """구조 패턴 문서의 짝 표를 읽지 못했거나 확인에 걸렸다. 스킬 문서가 어긋난 것이라 스킬 쪽 실패다."""


# ── 구조 패턴 짝 표 ───────────────────────────────────────────────────────────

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


def _one_table(path, tables, matches, what):
    found = [t for t in tables if matches(tuple(t[0][1]))]
    if len(found) != 1:
        raise PairTableError("구조 패턴 문서 %s에 %s 표가 %d개다. 하나여야 한다" % (path, what, len(found)))
    rows = found[0]
    if len(rows) < 2 or not all(dri.SEPARATOR.fullmatch(c or "-") for c in rows[1][1]):
        raise PairTableError("구조 패턴 문서 %s의 %s 표 머리글 아래 구분 줄이 없다(%d줄)" % (path, what, rows[0][0] + 1))
    return rows[2:]


def _pattern_names(path, tables):
    """3.1 패턴 목록의 {No.: 패턴 이름}. 이름은 괄호 안 원래 이름을 뗀 한국어 이름이다."""
    out = {}
    for _, cells in _one_table(path, tables, lambda head: head[:2] == PATTERN_HEAD, "패턴 목록(3.1)"):
        no = dri.clean(cells[0])
        if no.isdigit() and len(cells) > 1:
            out[int(no)] = re.split(r"[(（]", dri.clean(cells[1]), 1)[0].strip()
    return out


def pattern_names(path=None):
    """구조 패턴 문서 3.1 패턴 목록의 패턴 이름 목록(표 차례). 표가 어긋나면 PairTableError."""
    path = path or PATTERNS_PATH
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError as e:
        raise PairTableError("구조 패턴 문서 %s를 읽지 못했다(%s)" % (path, e))
    return list(_pattern_names(path, _doc_tables(lines)).values())


def relation_kind_pairs(path=None):
    """구조 패턴 문서(기본은 스킬의 references/structure-patterns.md)의 짝 표를 표 차례의 (Pair, ...)로 읽는다.
    표는 머리글 PAIR_HEAD 로 찾는다. 표가 없거나 둘 이상이거나, 칸이 비었거나, 구조 패턴 No.·이름이 3.1 패턴 목록과
    다르거나, 관계 종류가 겹치거나, 3.1 패턴 가운데 짝 표에 없는 것이 있으면 PairTableError."""
    path = path or PATTERNS_PATH
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except (OSError, UnicodeDecodeError) as e:
        raise PairTableError("구조 패턴 문서를 읽지 못했다: %s (%s)" % (path, e))
    tables = _doc_tables(lines)
    names = _pattern_names(path, tables)
    pairs = []
    for i, cells in _one_table(path, tables, lambda head: head == PAIR_HEAD, "머리글이 '%s'인 짝" % " | ".join(PAIR_HEAD)):
        values = [dri.clean(c) for c in cells]
        if len(values) != len(PAIR_HEAD) or not all(values):
            raise PairTableError("구조 패턴 문서 %s 짝 표 %d줄의 칸 수가 머리글과 다르거나 빈 칸이 있다" % (path, i + 1))
        kind, no, pattern = values
        if not no.isdigit() or names.get(int(no)) != pattern:
            raise PairTableError("구조 패턴 문서 %s 짝 표 %d줄의 구조 패턴 No.%s(이름 '%s')가 3.1 패턴 목록의 No.와 이름에 맞지 않다"
                                 % (path, i + 1, no, pattern))
        if any(p.kind == kind for p in pairs):
            raise PairTableError("구조 패턴 문서 %s 짝 표 %d줄의 관계 종류(값 '%s')가 앞 행과 겹친다" % (path, i + 1, kind))
        pairs.append(Pair(kind, int(no), pattern))
    lost = sorted(set(names) - {p.no for p in pairs})
    if lost:
        raise PairTableError("구조 패턴 문서 %s 짝 표에 3.1 패턴 목록의 No.%s 패턴이 없다"
                             % (path, ", ".join(str(n) for n in lost)))
    return tuple(pairs)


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


def _check_relations(rep, res, sources, pairs):
    rows, have = _rows_with(rep, res, "7", "관계 설계", ("관계 종류", "뜻 근거"))
    kinds = [p.kind for p in pairs]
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
        if "관계 종류" not in have:
            continue
        kind = dri.clean(dri.pick(r, "관계 종류"))
        if _blank(kind):
            res.missing.append(where + " 관계 종류")
        elif kind not in kinds:
            res.mismatches.append({"자리": where + " 관계 종류",
                                   "까닭": "적힌 값('%s')은 관계 종류 닫힌 값(%s) 가운데 하나가 아니다" % (kind, _quoted(kinds))})
        else:
            _check_pair(res, where, kind, dri.clean(dri.pick(r, "구조 패턴")), pairs)


def _check_meaning(rep, res, row_where, cell, sources, name):
    """7절 뜻 근거. 사람이 남긴 관계는 `사람 수정(12절 No.<번호>)`이나 `직접 입력(12절 No.<번호>)`으로 시작할 수 있고, 그
    표기는 12절 행과 대조한다(결정 161·164). 표기로 시작하지 않으면 정의 근거와 같은 규칙(CQ 번호나 입력 문서 이름으로
    시작)이다."""
    text = dri.nfc(dri.clean(cell))
    if any(text.startswith(m.name + "(") for m in HUMAN_MARKS):
        human = _human_mark(rep, text, name)
        if human is not None and not human[0]:
            _mark_mismatch(res, row_where, "뜻 근거", "적힌 값 '%s'의 %s 기록이 12절과 맞지 않는다. %s"
                           % (text, human[2].name, human[1]), human[1])
        if human is not None:
            return
    _check_basis(res, row_where + " 뜻 근거", cell, sources)


def _check_pair(res, where, kind, cell, pairs):
    """구조 패턴 칸의 패턴 가운데 짝 표에 있는 것이 있으면 관계 종류가 그 패턴들의 짝 가운데 하나여야 한다.
    짝 표에 있는 패턴이 하나도 없으면('맞는 패턴 없음' 등) 닫힌 값만 본 것으로 끝낸다."""
    listed = [p.strip() for p in cell.split(PATTERN_JOIN) if p.strip() in {x.pattern for x in pairs}]
    allowed = [x.kind for x in pairs if x.pattern in listed]
    if listed and kind not in allowed:
        res.mismatches.append({"자리": where + " 관계 종류",
                               "까닭": "관계 종류 값('%s')은 구조 패턴 칸의 패턴(%s)과 짝이 아니다. 짝인 관계 종류는 %s이다"
                                       % (kind, _quoted(listed), _quoted(allowed))})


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


def _human_mark(rep, cell, name):
    """칸의 `사람 수정(12절 No.<번호>)`이나 `직접 입력(12절 No.<번호>)`. 표기가 없으면 None, 있으면 (12절에 맞는 행이
    있는지, 없으면 그 까닭, 표기). 맞는 행은 No.가 그 번호이고 대상이나 연쇄 대상에 관계 이름이 들며 적용 상태가 '적용'이고,
    '사람 수정'이면 정한 쪽이 '사람 수정'으로, '직접 입력'이면 멈춤이 단계 끝 멈춤이고 고른 값이 '직접 입력'이며 정한 쪽이
    '사람'으로 시작하고 원문이 있는 행이다(option_gate.mark_fault). ⑥ 답 '다'와 `--note` 요청, 단계 끝 멈춤의 「직접 입력」
    답으로 사람이 남긴 관계와 방향은 5.1절 경로와 대조하지 않는다(결정 130·164)."""
    found = [(mark, no) for mark, no in og.find_marks(cell) if mark in HUMAN_MARKS]
    if not found:
        return None
    mark, no = found[0]
    why = og.mark_fault(rep, mark, no, og.element_key("관계", name), "이 관계의 이름이", name if mark is HUMAN else None)
    return (why is None, why, mark)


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


def _check_directions(rep, res):
    """7절 '방향'·'방향 근거' 칸을 5.1절 응답 경로와 대조한다. 칸이 없거나 비었으면 빠짐이다. 방향이 규격 이름 셋 밖이거나,
    경로가 거친 쪽으로 정한 방향(DIRECT_BY_WAYS)과 다르거나, 방향 근거가 거친 쪽마다의 CQ 와 다르거나, 경로가 거치지
    않는 관계이면 어긋남이다. 방향 근거가 12절 행과 맞는 `사람 수정(12절 No.<번호>)`이면 경로와 대조하지 않고 방향 값만
    본다. 그 표기가 12절 행과 맞지 않으면 어긋남이다(결정 130)."""
    rows, have = _rows_with(rep, res, "7", "관계 설계", ("방향", "방향 근거"))
    rels = {}
    for no, r in rows:
        name = dri.clean(r.get("관계", ""))
        if not dri.is_none(name):
            rels[(name, dri.clean(r.get("출발", "")), dri.clean(r.get("도착", "")))] = (no, r)
    walked = _walk_paths(rep, res, rels)
    for key, (no, r) in rels.items():
        where = "7절 No.%s '%s'" % (no, key[0])
        cell = dri.clean(r.get("방향근거", "")) if "방향 근거" in have else ""
        human = _human_mark(rep, cell, key[0])
        if human is not None and human[0]:
            _check_direct_value(res, where, r, have)
            continue
        ways = walked.get(key, {})
        if not ways:
            res.mismatches.append({"자리": where, "까닭": "5.1절 응답 경로가 거치지 않는 관계다. CQ가 요구하지 않는 관계는 "
                                                       "만들지 않는다. 사람이 ⑥ 답 '다'나 '--note' 요청으로 남긴 관계면 방향 근거 "
                                                       "칸에 '사람 수정(12절 No.<번호>)'을, 단계 끝 멈춤의 「직접 입력」 답으로 "
                                                       "남긴 관계면 '직접 입력(12절 No.<번호>)'을 적는다"})
        direct = _check_direct_value(res, where, r, have)
        if direct and ways and direct != DIRECT_BY_WAYS[frozenset(ways)]:
            res.mismatches.append({"자리": where + " 방향",
                                   "까닭": "5.1절 응답 경로가 거친 쪽(%s)으로 정한 방향은 '%s'인데 '%s'이다"
                                           % (_ways_text(ways), DIRECT_BY_WAYS[frozenset(ways)], direct)})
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
    """7절 '방향' 칸이 비었으면 빠짐, 규격 이름 셋 밖이면 어긋남. 쓸 수 있는 값이면 그 값, 아니면 None."""
    if "방향" not in have:
        return None
    direct = dri.clean(r.get("방향", ""))
    if _blank(direct):
        res.missing.append(where + " 방향")
    elif direct not in di.DIRECTS:
        res.mismatches.append({"자리": where + " 방향", "까닭": "적힌 값('%s')은 방향 닫힌 값(%s) 가운데 하나가 아니다"
                                                            % (direct, _quoted(di.DIRECTS))})
    else:
        return direct
    return None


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


# ── 관문 ──────────────────────────────────────────────────────────────────────

def _check(rep, res, idx):
    pairs = relation_kind_pairs()    # 짝 표가 어긋나면 res 를 고치기 전에 스킬 쪽 실패로 멈춘다
    hop_limits = og.check(rep, res)
    if hasattr(res, "hop_limits"):
        res.hop_limits = hop_limits
    sources = _basis_sources(rep)
    _check_concepts(rep, res, sources)
    _check_relations(rep, res, sources, pairs)
    _check_directions(rep, res)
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


def check_relation_kinds(rep, res):
    """7절 관계 종류·뜻 근거·구조 패턴 짝. 짝 표가 어긋나면 PairTableError."""
    _check_relations(rep, res, _basis_sources(rep), relation_kind_pairs())


def check_directions(rep, res):
    """7절 방향·방향 근거와 5.1절 응답 경로."""
    _check_directions(rep, res)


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
    어긋남이다. 7절 관계 종류가 비었으면 빠짐, 짝 표의 관계 종류 밖이거나 구조 패턴 칸의 패턴과 짝이 아니면 어긋남이다.
    7절 방향·방향 근거가 비었으면 빠짐, 5.1절 응답 경로와 맞지 않으면 어긋남이다(_check_directions).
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
