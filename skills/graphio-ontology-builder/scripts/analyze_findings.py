#!/usr/bin/env python3
"""온톨로지 검증 리포트의 검사 결과에 등급을 매겨 검증 분석 결과를 만든다.

검증 리포트는 무엇을 검사했는지 적는다. 이 스크립트는 그 결과에 규칙의 등급을 붙여 등급별로 보고하고,
지적마다 해결 방안을 펼친다. 넘겨도 되는지는 판단하지 않는다.

    python3 analyze_findings.py <온톨로지-정의.md> <온톨로지-검증-리포트.md> \\
        --converter <converter 스킬 폴더> --required-grade 필수 --manual-checked -o <검증-분석-결과.md>

등급은 references/rule-catalog.md 에 규칙마다 정해져 있다. 검증 리포트 4.2절 지적 목록의 행, 5절 CQ별 판정,
2절 필수 CQ 기준에서 지적을 모아 규칙의 등급을 붙인다. 5절에는 규칙 번호를 적지 않는다. 판정값과 필수 여부로
이 스크립트가 CQS-01~04를 정하고, 2절 필수 CQ 기준을 스킬이 정했거나 5절 등급 칸이 「확인 필요」인 CQ가 있으면 CQS-06 을 올린다. 6절 인계 조건
충족 표에서는 규칙 행을 만들지 않고 충족이 아닌 행을 4.2절 규칙 행과 대조해 본다.

스크립트 검사 결과는 적힌 대로 믿지 않는다. 수집 스크립트(collect_findings.py)를 수집 때와 같은 옵션으로
다시 수행해 4.2 표 아래 수집 조건 줄, 4.1 No.1·No.2 행, 4.2 스크립트 행(DOC·CNV·SPC)이 같은지 본다.
수집 뒤 정의 문서·스킬·converter 가 바뀌었거나 옵션이 다르면 원인을 알리고 멈춘다. 그래서 수집 때 준
옵션을 같이 준다. 별칭 표지는 옵션으로 받지 않고 수집 조건 줄에 적힌 값으로 다시 수집한다. 칸이 없으면 기본값이다.

    --converter <폴더>    converter 스킬 폴더. converter 스킬이 없었으면 대신 --spec-skipped
    --cq <파일> ...       CQ 문서. 수집할 때 줬으면 같은 파일을 준다
    --warn-mark <기호>    가이드가 정한 경고 기호가 ⚠ 가 아닐 때
    --design-report <파일>  설계 리포트. 문서 정보 표 스킬 판본이 재생성 경계보다 앞이면 재생성 멈춤으로 멈춘다(종료 2).
                          주면 리포트 판과 파일 이름을 확인하고, 4절 CQ 명세를 다시 셈해 표 아래 CQ 확인 값 묶음과 대조한 뒤(관문 5) 검증 분석 결과 문서 정보 표 아래 입력 확인 값 묶음에 열쇠 '설계 리포트'로 해시를 적는다(결정 254).
                          4절 필수 CQ 기준 줄을 읽어 --required-grade 와 대조한다. 그 줄을 읽지 못하면 앞 차수 설계 리포트의 그 줄로 가려,
                          앞 차수 줄이 있으면 줄을 고친 뒤 ⑧ 걸음 4부터 다시 수행하라고 멈추고(종료 1) 없으면 재생성 멈춤으로 멈춘다(종료 2)
    --json               표준 출력에 JSON 하나를 낸다. 칸은 code·message_ko·model_hint·detail

스킬이 적은 위치(4.2 스킬 행, 5절 부분 응답·응답 불가 행)는 정의 문서에서 다시 찾는다. 줄 번호가
빠졌으면 채우고, 찾지 못하거나 줄 번호가 다르면 멈춘다. 6절 인계 조건 충족 표의 충족이 아닌 행은 같은
요소의 4.2절 규칙 행과 대조해 본다.
5·6절에는 판정 표를 하나만 둔다. 표가 둘이거나 빈 줄로 갈린 조각이 있으면 멈춘다. 2절의 필수 CQ 응답·
필수 CQ 미응답·검사 수행 결과·지적 목록·인계 조건 충족과 4.1 No.3·No.6·No.7 결과는 다시 세어 대조해 본다.

CQ 문서가 CQ에 등급을 매겼으면 어느 말을 필수로 볼지 --required-grade 로 알려 준다. 알려 주지 않으면
모든 CQ를 필수로 본다. 설계 리포트 11절(입력 문서 간 불일치)을 확인해 INP-01 행을 4.2절에 모두 적었으면
--manual-checked 를 준다. 주지 않으면 미수행 검사로 남는다.

--previous 로 앞 차수 검증 분석 결과를 주면 6절(앞 검증 분석 결과 대조)에서 앞 검증 분석 결과의 Error·Warning·Info 지적과 이번 지적을 대조해
해소·유지·신규·기준 변경·확인 불가로 가른다. 앞 검증 분석 결과의 스킬 판본이 재생성 경계(rule_catalog.REGENERATE_BEFORE)보다
앞이거나 옛 이름의 문서이면 재생성을 알리며 멈춘다. 앞 검증 분석 결과를 주지 않았거나 읽지 못하면 6절에 사유 한 줄만 두고 판정은 이어 간다.

--design-report 와 -o 를 주면 검증 분석 결과를 쓴 뒤 같은 폴더에 누적 이름 대응표 <이름>-이름-대응표-N차.json 을 쓴다.
1차는 빈 목록이고, N차는 N-1차 대응표 줄 뒤에 설계 리포트 12절 이번 차수 행에서 compare_definitions.rename_pairs 로
읽은 짝을 잇는다. 이름과 차수는 -o 파일 이름(references/verification-procedure.md 5.8)에서 읽는다. N-1차 대응표나
N-1차 정의 문서를 찾지 못하면 대응표만 쓰지 않고 까닭을 표준 오류와 --json detail 에 남긴다.

입력을 읽지 못하거나 맞지 않으면 검증 분석 결과를 쓰지 않고 멈춘다. 읽지 못한 채 쓰면 Error가 빠진 문서가
나가기 때문이다.
종료 코드: 0 검증 분석 결과를 씀, 1 관문 어긋남, 2 입력 쪽 멈춤, 3 스킬 쪽 실패, 4 출력 쓰기 실패(파일·표준 출력).

문서의 형식과 문체는 references/report-conventions.md 를 따른다.
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys

import collect_findings as cf
import definition_index as di
import rule_catalog as rc
import design_report_index as dri
import compare_definitions as cd

NONE = "해당 없음"

# 판정값. report-conventions.md 4장이 정한 닫힌 목록이라 여기서 늘리지 않는다.
CQ_VERDICTS = ("응답 가능", "부분 응답", "응답 불가")
# 원천 근거 없음은 원천 참고 범위 4에서 사람이 뺀 요소(결정 156), 설계 방침은 스킬 방침으로 만들지 않은 집계·판정 값(결정 181),
# 사람 수정은 사람이 남긴 관계 수정을 승인해 경로를 잃은 CQ(결정 369)
CQ_REASONS = ("해당 없음", "설계 누락", "규격 제약", "원천 근거 없음", "설계 방침", "사람 수정")
# 검증 리포트 6절(인계 조건 충족) 충족 여부 칸의 값. report-conventions.md 4장의 닫힌 목록이다.
CONTRACT_STATES = ("충족", "미충족")
# 5절 판정값으로 정하는 규칙. (필수 여부, 판정값) 이 열쇠다.
CQ_RULE = {(True, "응답 불가"): "CQS-01", (True, "부분 응답"): "CQS-02",
           (False, "응답 불가"): "CQS-03", (False, "부분 응답"): "CQS-04"}
OUTSIDE_RULE = {True: "CQS-07", False: "CQS-08"}
# 스크립트 규칙을 가르는 기준은 rule_catalog 의 COLLECTED(수집 스크립트가 4.2절에 내는 규칙)와
# JUDGED(이 스크립트가 5절과 2절에서 정하는 규칙, 4.2절에 있으면 멈춤) 하나다. 접두어로 가르지 않는다.
assert set(CQ_RULE.values()) | {"CQS-06"} | set(OUTSIDE_RULE.values()) == set(rc.JUDGED)

# 4.1 No.3~7 의 검사 이름과 결괏값. No.1·No.2 는 수집 스크립트가 낸 값과 대조해 본다.
CHECKS = {"3": "가이드 준수 검사", "4": "CQ-구조 정합성 검사", "5": "CQ 통과 조건 검사", "6": "인계 조건 검사",
          "7": "설계 원칙 검사"}
CHECK_ROWS = ("1", "2") + tuple(CHECKS)
RESULT_RE = re.compile(r"통과|지적 [1-9]\d*건|미수행")
# 4.1 No.5 결과 칸은 앞머리 값 뒤에 상한 예외·직접 입력 표기를 붙일 수 있다(결정 207). 통과 판정과 집계는 앞머리 값으로 센다
HOP_RESULT_RE = re.compile(r"(통과|지적 [1-9]\d*건|미수행)((?:, (?:상한 예외 [1-9]\d*건|직접 입력)\(12절 No\.[^()]+\))*)")
HOP_RESULT_ROW = "5"


def result_head(n, value):
    """4.1 No.n 결과 칸의 앞머리 값('통과'·'지적 <n>건'·'미수행'). 정해진 형식이 아니면 None."""
    m = (HOP_RESULT_RE if n == HOP_RESULT_ROW else RESULT_RE).fullmatch(value)
    return m.group(1) if m and n == HOP_RESULT_ROW else (value if m else None)
# 4.1 No.7 결과를 이 규칙의 4.2절 스킬 행 수로 다시 센다
PRINCIPLE_RULES = tuple("DSN-%02d" % n for n in range(1, 9))

# 5절(미수행 검사)의 검사 항목과 사유. 앞 검증 분석 결과 대조가 이 이름으로 규칙과 검사를 대조한다
SPEC_CHECK = "서식 변환 검사"
SPEC_SKIPPED = "converter 스킬 없음"
MAP_CHECK = CHECKS["6"]
INP_CHECK = "입력 문서 간 불일치 확인"

# 필수 CQ 기준을 스킬이 정했다는 표시. 이 말이 있으면 CQS-06(CQ 등급 미확정)을 올린다.
SKILL_DECIDED = ("스킬 판단", "전체 CQ")
ALL_CQ = "전체 CQ(필수 등급 판별 불가)"

# 검증 리포트 문서 정보 표에서 검증 분석 결과로 옮기는 행
CARRY_OVER = ("설계 리포트", "CQ 문서", "원천 역할 문서", "스타일 가이드", "서식 가이드")
DESIGN_REPORT_KEY = "설계 리포트"   # 검증 분석 결과 입력 확인 값 묶음의 설계 리포트 줄 열쇠(결정 254)

# 지적이 적힌 검증 리포트의 자리. 출처 차례가 묶음 차례를 정한다.
SOURCE = {"4.2": (0, "검증 리포트 4.2절"), "5": (1, "검증 리포트 5절"), "6": (2, "검증 리포트 6절"),
          "2": (3, "검증 리포트 2절(검증 결과 요약) 필수 CQ 기준"), "3": (4, "검증 리포트 3절(산출 규모)")}
# 4절(조치 대상 외 항목) 표 칸. 지적 한 건이 한 행이다. report() 가 이 칸으로 쓰고 previous_infos() 가 이 칸으로 읽는다
INFO_HEAD = ("규칙", "외부 코드", "위치", "문제 설명", "발생 경로", "참조 위치")


# 멈춤 JSON 의 code. 종료 코드마다 stop-catalog.md 1장 표의 코드 이름이고, 같은 종료 코드의 다른 자리는 예외의 code 로 가른다
STOP_CODE = {2: "ANALYSIS_INPUT", 3: "SKILL_UNEXPECTED", 4: "OUTPUT_WRITE_FAILED"}


class InputError(Exception):
    """판정할 수 없는 입력. 검증 분석 결과를 쓰지 않고 멈춘다. fix 는 고칠 곳이다."""

    code = None     # 멈춤 JSON 의 code. 없으면 종료 코드로 고른다

    def __init__(self, message, fix, code=None):
        super().__init__(message)
        self.fix = fix
        if code is not None:
            self.code = code


class GateError(InputError):
    """관문 어긋남. 검증 분석 결과를 쓰지 않고 종료 코드 1 로 멈춘다."""


class OutputError(InputError):
    """검증 분석 결과(-o)를 쓰지 못함. 종료 코드 4 로 멈춘다."""


# 재생성 멈춤 글에 넣는 말. 경계 판본은 rule_catalog.REGENERATE_BEFORE 한 곳에 둔다
OLD_OUTPUT = "%s보다 앞 판본의 산출물" % rc.REGENERATE_BEFORE


class RegenerateError(InputError):
    """재생성 경계보다 앞 판본의 산출물(OLD_OUTPUT). 재생성을 알리고 멈춘다(종료 코드 2)."""

    code = "OLD_OUTPUT_REGENERATE"      # stop-catalog.md 1장 표의 재생성 멈춤 코드

    def __init__(self, message, fix=None):
        super().__init__(message, fix or "%s이라 새 폴더에서 생성부터 다시 한다" % OLD_OUTPUT)


# ── 검증 리포트 읽기 ─────────────────────────────────────────────────────────

def norm(s):
    """표 칸의 값을 대조하기 좋게 다듬는다. 백틱과 공백은 뜻을 바꾸지 않는다."""
    return re.sub(r"\s+", "", (s or "").replace("`", "").replace("*", "")).lower()


# 표 칸을 막고 푸는 규칙은 수집 스크립트와 하나다. 수집 출력을 그대로 붙인 행이 대조에서 어긋나지 않게 한다.
esc, split_row, numbered = cf.esc, cf.split_row, cf.numbered


def headings(lines):
    """## 절과 ### 소절. [(제목, 시작 자리, 끝 자리)]. 끝은 같거나 높은 단계의 다음 제목 앞이다."""
    marks = [(len(m.group(1)), m.group(2).strip(), i) for i, ln in enumerate(lines)
             if (m := re.match(r"^(#{2,3})\s+(?!#)(.+?)\s*$", ln))]
    out = []
    for k, (level, title, i) in enumerate(marks):
        end = next((j for lv, _, j in marks[k + 1:] if lv <= level), len(lines))
        out.append((title, i + 1, end))
    return out


def find_section(heads, *choices):
    """제목에 낱말이 든 절을 찾는다. 절 번호가 바뀌어도 찾아낸다. choices 는 앞의 묶음부터 맞춰 본다."""
    for words in choices:
        for title, start, end in heads:
            if all(w in title for w in words):
                return start, end
    return None


def tables(lines, span):
    """절 안의 본문 표를 모두 [(머리글, 행들)] 로 읽는다. 인용문(>) 안의 표는 건너뛴다."""
    out, head, rows = [], None, []
    for ln in lines[span[0]:span[1]] + [""]:
        s = ln.strip()
        if s.startswith("|"):
            cells = split_row(s)
            if all(re.fullmatch(r":?-+:?", c or "-") for c in cells):
                continue
            if head is None:
                head = [norm(c) for c in cells]
            elif any(cells):
                rows.append(cells)
        elif head is not None:
            out.append((head, rows))
            head, rows = None, []
    return out


def column(head, *names):
    """표 머리글에서 칸 자리를 찾는다. 같은 이름을 먼저, 없으면 이름이 든 칸을 찾는다."""
    if not head:
        return None
    for want in names:
        if norm(want) in head:
            return head.index(norm(want))
    for want in names:
        w = norm(want)
        for i, h in enumerate(head):
            if w and w in h:
                return i
    return None


def cell(row, idx):
    return row[idx].strip() if idx is not None and idx < len(row) else ""


def pick_table(lines, span, *want):
    """want 칸이 있는 첫 표. 표가 없으면 (None, None), 표는 있는데 칸이 없으면 (머리글, None)."""
    found = tables(lines, span)
    for head, rows in found:
        if column(head, *want) is not None:
            return head, rows
    return (found[0][0] if found else None), None


def only_table(lines, span, where):
    """판정 표를 두는 절(5·6절)의 표. [(머리글, 행들)] 로 많아야 하나를 돌려준다.

    표가 둘 이상이거나 빈 줄로 갈린 표 조각이 있으면 멈춘다. 첫 표만 읽으면 뒤 표나 조각에 적힌
    Error 지적이 빠진 검증 분석 결과가 나오기 때문이다. 조각에는 머리글 아래 구분 줄이 없다.
    """
    starts = [i for i in range(span[0], span[1]) if lines[i].strip().startswith("|")
              and (i == span[0] or not lines[i - 1].strip().startswith("|"))]
    if len(starts) > 1:
        raise InputError("%s에 표가 %d개다(빈 줄로 갈린 표 조각 포함). 판정 표는 하나만 두고 행을 한 표에 이어 적는다"
                         % (where, len(starts)), where)
    if starts:
        i = starts[0] + 1
        if i >= span[1] or not all(re.fullmatch(r":?-+:?", c) for c in split_row(lines[i])) \
                or not lines[i].strip().startswith("|"):
            raise InputError("%s 표 머리글 아래 구분 줄이 없다(검증 리포트 %d줄)" % (where, starts[0] + 1), where)
    return tables(lines, span)


def row_number(row, ni, where):
    """5·6절 행의 No.. 양의 정수가 아니면 멈춘다. 검증 분석 결과 참고 자료가 이 번호로 행을 가리킨다."""
    text = cell(row, ni)
    if not re.fullmatch(r"[1-9]\d*", text):
        raise InputError("%s No. 칸이 양의 정수가 아니다: '%s'" % (where, text), where)
    return int(text)


def info_table(lines):
    """제목 아래 첫 절 앞의 문서 정보 표를 {항목: 내용} 으로 읽는다."""
    out = {}
    for ln in lines:
        if re.match(r"^##\s", ln):
            break
        if ln.strip().startswith("|"):
            cells = split_row(ln)
            if len(cells) >= 2 and not re.fullmatch(r":?-+:?", cells[0] or "-"):
                out[cells[0]] = cells[1]
    return out


def need(head, where, *names):
    """표에 반드시 있어야 하는 열 자리들. 없으면 멈춘다."""
    idx = [column(head, n) for n in names]
    missing = [n for n, i in zip(names, idx) if i is None]
    if missing:
        raise InputError("%s 표에 %s 칸이 없다" % (where, ", ".join("'%s'" % m for m in missing)), where)
    return idx


# ── 위치 확인 ────────────────────────────────────────────────────────────────

# 개념·속성·관계 이름은 정의 문서 등록 이름(공백 없음)이고 위치는 설계 리포트의 사람용 이름으로 적힐 수 있어, 공백을 뺀
# 글자로 찾는다(dri.same_name, 결정 187). 데이터 구조·컬럼·매핑은 스킬 범위 밖 절이라 글자 그대로 찾는다.
def find_concepts(idx, name):
    return [c for c in idx.concepts if dri.same_name(c.name, name)]


def find_properties(idx, concept, name):
    return [p for c in find_concepts(idx, concept) for p in c.children if dri.same_name(p.name, name)]


def find_relations(idx, name=None, source=None, target=None):
    return [r for r in idx.relations if all(want is None or dri.same_name(have, want)
                                            for have, want in ((r.name, name), (r.source, source), (r.target, target)))]


# 요소가 있어야 하는 머리말과 그 요소를 찾는 법
FINDERS = {
    "개념": lambda idx, v: find_concepts(idx, v["name"]),
    "개념 › 속성": lambda idx, v: find_properties(idx, v["concept"], v["name"]),
    "관계": lambda idx, v: find_relations(idx, v["name"], v["source"], v["target"]),
    "데이터 구조": lambda idx, v: idx.find_structures(v["name"]),
    "데이터 구조 › 컬럼": lambda idx, v: idx.find_columns(v["structure"], v["name"]),
    "매핑": lambda idx, v: idx.find_mappings(v["concept"], v["structure"]),
    "매핑 › 속성": lambda idx, v: idx.find_mapping_rows(v["concept"], v["structure"], v["name"]),
}


NAMED_HEADS = ("개념", "개념 › 속성", "관계")     # 찾은 요소의 정의 문서 이름으로 위치를 다시 적는 머리말


def check_part(idx, head, values, where, part):
    """위치 한 조각을 정의 문서에서 확인하고 줄 번호를 채운 문자열을 돌려준다. 개념·속성·관계는 정의 문서 이름으로 적는다."""
    fix = "%s 위치 칸" % where
    if head in FINDERS:
        found = FINDERS[head](idx, values)
        lines = sorted({e.line for e in found})
        if not lines:
            raise InputError("%s 위치의 요소를 정의 문서에서 찾지 못했다: %s" % (where, part), fix)
        if values["line"] is None:
            if len(lines) > 1:
                raise InputError("%s 위치의 요소가 정의 문서 %s줄에 여럿이라 줄 번호를 적어야 한다: %s"
                                 % (where, "·".join(map(str, lines)), part), fix)
            values = dict(values, line=lines[0])
        elif values["line"] not in lines:
            raise InputError("%s 위치의 줄 번호가 정의 문서와 다르다: %s(정의 문서 %s줄)"
                             % (where, part, "·".join(map(str, lines))), fix)
        if head in NAMED_HEADS:
            return next(e for e in found if e.line == values["line"]).location(values["line"])
        return di.location(head, **values)
    # '(없음)' 형식은 상위 요소가 있는지와 그 요소가 없는지를 본다
    if head == "개념(없음)":
        present = find_concepts(idx, values["name"])
    elif head == "개념 › 속성(없음)":
        if not find_concepts(idx, values["concept"]):
            raise InputError("%s 위치의 개념을 정의 문서에서 찾지 못했다: %s" % (where, part), fix)
        present = find_properties(idx, values["concept"], values["name"])
    elif head == "관계(없음)":
        for name in (values["source"], values["target"]):
            if not find_concepts(idx, name):
                raise InputError("%s 위치의 개념을 정의 문서에서 찾지 못했다: %s" % (where, part), fix)
        present = find_relations(idx, source=values["source"], target=values["target"])
        if values.get("join"):
            present = [r for r in present if any(dri.same_name(values["join"], p) for p in (r.source_prop, r.target_prop))]
    elif head == "데이터 구조(없음)":
        present = idx.find_structures(values["name"])
    elif head == "매핑(없음)":
        present = idx.find_mappings(values["concept"], values["structure"])
    elif head == "정의 문서":
        if not 1 <= values["line"] <= len(idx.lines):
            raise InputError("%s 위치의 줄이 정의 문서에 없다: %s(전체 %d줄)" % (where, part, len(idx.lines)), fix)
        present = []
    else:                               # CQ·입력 문서는 정의 문서 밖이라 형식만 본다
        present = []
    if present:
        raise InputError("%s 위치는 없다고 적었으나 정의 문서 %s줄에 있다: %s"
                         % (where, "·".join(str(e.line) for e in present), part), fix)
    return di.location(head, **values)


def place(idx, text, where, cq=False):
    """스킬이 적은 위치를 정의 문서에서 확인한다. 빠진 줄 번호를 채운 위치를 돌려준다.

    '; ' 로 이은 위치는 조각마다 본다. cq 면 첫 조각이 'CQ 번호' 여야 한다.
    """
    out = []
    for k, part in enumerate(di.split_locations(text)):
        try:
            head, values = di.parse_location(part)
        except di.LocationError as e:
            if "공백뿐" in str(e):
                raise InputError("%s 위치의 이름이 공백뿐이다: %s" % (where, part), "%s 위치 칸" % where)
            raise InputError("%s 위치가 위치 머리말 목록 밖이다: %s" % (where, part), "%s 위치 칸" % where)
        if cq and k == 0 and head != "CQ":
            raise InputError("%s 위치가 'CQ <번호>'로 시작하지 않는다: %s" % (where, text), "%s 위치 칸" % where)
        try:
            out.append(check_part(idx, head, values, where, part))
        except ValueError as e:     # di.location() 이 형식을 받지 않음. 예상 밖 예외로 끝나지 않게 멈춤으로 바꾼다
            raise InputError("%s 위치를 다시 적지 못했다: %s (%s)" % (where, part, e), "%s 위치 칸" % where)
    return "; ".join(out)


# ── 지적 모으기 ──────────────────────────────────────────────────────────────

def finding(rule, code, where, problem, route, fix, refs, source, no):
    return {"규칙": rule, "외부 코드": code, "위치": where, "문제 설명": problem, "발생 경로": route,
            "해결 방안": fix, "참고 자료": refs, "출처": source, "No.": no}


def expand_solutions(cell, rule, rules, where, fix):
    """해결 방안 칸의 방안 번호를 규칙 목록 3절 해결 방안 목록으로 펼친다. ((번호, 글, 조치 주체), ...) 번호 차례.

    칸은 방안 번호를 쉼표로 이은 것이고, 조치 주체가 '행마다 정함'인 방안은 '<번호>:<주체>' 로 적는다. 주체를 적은 방안은
    그 주체를 쓴다. 번호가 그 규칙의 목록에 없거나, '행마다 정함' 방안에 주체가 없거나, 주체가 닫힌 값이 아니면 멈춘다.
    규칙의 해결 방안이 '해당 없음'(Info 규칙)이면 칸을 읽지 않고 빈 묶음이다. fix 는 멈출 때의 고칠 곳이다.
    글과 조치 주체는 규칙 목록 칸 원문이 아니라 rules.solutions() 가 돌려준 값이라 조치 주체 표지의 낫표가 없다.
    """
    listed = {n: (text, actor) for n, text, actor in rules.solutions(rule)}
    if not listed:
        return ()
    out = []
    for part in cell.split(","):
        m = re.fullmatch(r"([1-9]\d*)(?::(.+))?", part.strip())
        if not m:
            raise InputError("%s 해결 방안 칸이 방안 번호 형식(쉼표로 이음, '행마다 정함' 방안은 '<번호>:<주체>')이 아니다: '%s'"
                             % (where, cell), fix)
        number, actor = int(m.group(1)), (m.group(2) or "").strip()
        if number not in listed:
            raise InputError("%s 해결 방안 칸에 %s 해결 방안 목록에 없는 번호가 있다: %d(있는 번호: %s)"
                             % (where, rule, number, ", ".join(str(n) for n in listed)), fix)
        text, default = listed[number]
        if not actor and default == rc.PER_ROW:
            raise InputError("%s 해결 방안 칸에 조치 주체 없이 적은 '%s' 방안이 있다: %d. '<번호>:<주체>'로 적는다"
                             % (where, rc.PER_ROW, number), fix)
        if actor and actor not in rc.ACTORS:
            raise InputError("%s 해결 방안 칸의 조치 주체가 닫힌 값(%s)이 아니다: '%s'"
                             % (where, "·".join(rc.ACTORS), actor), fix)
        out.append((number, text, actor or default))
    return tuple(sorted(out))


def load_rules():
    try:
        return rc.load()
    except rc.RuleError as e:
        raise InputError("규칙 목록 문서를 읽지 못했거나 확인에 걸렸다: %s" % e, cf.MISMATCH_HINT)


def recollect(args, lines, heads):
    """수집 스크립트를 다시 수행해 수집 조건, 4.1 No.1·No.2, 4.2 스크립트 행을 대조해 본다.

    맞으면 (다시 수행한 결과, 4.1 행들, 4.2 행들) 을 돌려준다.
    """
    span = find_section(heads, ("검사 항목별 결과",))
    if span is None:
        raise InputError("검증 리포트 4.1절(검사 항목별 결과)을 찾지 못했다", "검증 리포트 4.1절")
    head, rows = pick_table(lines, span, "검사 항목")
    if rows is None:
        raise InputError("검증 리포트 4.1절에 검사 항목 표가 없다", "검증 리포트 4.1절")
    ni, ri, ti = need(head, "검증 리포트 4.1절", "No.", "결과", "지적 내용")
    results = {cell(r, ni): {"결과": cell(r, ri), "지적 내용": cell(r, ti)} for r in rows}
    # 수집 스크립트가 낸 주석만 대조해 본다. 스킬이 쓰는 ※ No.1·※ No.2 Warning 확인 주석은 보지 않는다
    filled = [ln.strip() for ln in lines[span[0]:span[1]] if ln.strip().startswith("※ No.2 자동 채움:")]
    missing = [n for n in CHECK_ROWS if n not in results]
    if missing:
        raise InputError("검증 리포트 4.1절 표에 No.%s 행이 없다" % "·".join(missing), "검증 리포트 4.1절")
    bad = ["No.%s '%s'" % (n, results[n]["결과"]) for n in CHECKS if result_head(n, results[n]["결과"]) is None]
    if result_head(HOP_RESULT_ROW, results[HOP_RESULT_ROW]["결과"]) is None:    # 결정 313. No.5 는 붙임 표기 까닭을 따로 적는다
        raise InputError("검증 리포트 4.1 No.5 결과 칸은 '통과'·'지적 <n>건'·'미수행' 뒤에 5.1절 상한 처리 칸의 표기(`, 상한 예외 <n>건"
                         "(12절 No.<번호>[, No.<번호>…])`, `, 직접 입력(12절 No.<번호>)`)만 붙인다. 적용 상한 칸의 출처 표기(`직접 입력"
                         "(요청 <ID>)`, `옵션 따름(…)`)는 붙이지 않는다(적힌 값 '%s')" % results[HOP_RESULT_ROW]["결과"], "검증 리포트 4.1절")
    if bad:
        raise InputError("검증 리포트 4.1절 결괏값이 정해진 값(통과·지적 <n>건·미수행)이 아니다: %s" % ", ".join(bad),
                         "검증 리포트 4.1절")

    span = find_section(heads, ("지적 목록",))
    if span is None:
        raise InputError("검증 리포트 4.2절(지적 목록)을 찾지 못했다", "검증 리포트 4.2절")
    found = tables(lines, span)
    body = [ln.strip() for ln in lines[span[0]:span[1]]]
    if len(found) > 1:
        raise InputError("검증 리포트 4.2절에 표가 %d개다. 표는 하나만 둔다" % len(found), "검증 리포트 4.2절")
    listed = []
    if found:
        head, table = found[0]
        if head != [norm(c) for c in cf.COLUMNS]:
            raise InputError("검증 리포트 4.2절 표 머리글이 정해진 칸과 다르다. 머리글: %s" % " | ".join(cf.COLUMNS),
                             "검증 리포트 4.2절")
        for row in table:
            if len(row) != len(cf.COLUMNS) or not re.fullmatch(r"[1-9]\d*", row[0]):
                raise InputError("검증 리포트 4.2절 행의 칸 수나 No.가 머리글과 맞지 않는다: No.%s" % row[0],
                                 "검증 리포트 4.2절")
            listed.append(dict(zip(cf.COLUMNS, row)))
    elif NONE not in body:
        raise InputError("검증 리포트 4.2절에 지적 목록 표도 '해당 없음'도 없다", "검증 리포트 4.2절")
    notes = [ln for ln in body if ln.startswith(("※", cf.CONDITION_MARK))]
    if not notes or not notes[0].startswith(cf.CONDITION_MARK):
        raise InputError("검증 리포트 4.2절 표 아래 첫 주석에 수집 조건 줄이 없다",
                         "수집 스크립트 출력을 4.2절에 다시 붙인다")
    written = cf.parse_condition(notes[0])
    if written is None:
        raise InputError("검증 리포트 4.2절 수집 조건 줄의 형식이 수집 스크립트가 낸 형식과 다르다",
                         "수집 스크립트 출력을 4.2절에 다시 붙인다")
    extra = [ln for ln in notes[1:] if ln.startswith(cf.CONDITION_MARK)]
    if extra:      # 결정 358. 뼈대(<!-- 수집 조건: <수집 스크립트가 낸 값> -->) 주석이 실제 주석 뒤에 남은 리포트
        raise InputError("검증 리포트 4.2절 표 아래에 수집 조건 주석이 %d줄 더 있다: %s" % (len(extra), "; ".join(extra)),
                         "수집 조건 주석은 수집 스크립트가 낸 한 줄만 두고 뼈대 주석 줄은 지운다")

    # 다시 수집하기 전에 수집 조건부터 대조해 본다. 수집 뒤 정의 문서가 바뀌어 다시 수집이 실패해도
    # 원인(정의 문서가 바뀜)으로 알리기 위해서다.
    try:
        now = cf.condition(args.definition, converter=args.converter, spec_skipped=args.spec_skipped,
                           warn_mark=args.warn_mark, cq=args.cq, alias_mark=written["별칭 표지"])
    except cf.CollectError as e:
        raise InputError("수집 조건을 다시 만들지 못했다: %s" % e, "정의 문서 또는 옵션")
    causes = []
    if written["정의 문서"] != now["정의 문서"]:
        causes.append("수집 뒤 정의 문서가 바뀌었다(정의 문서 해시 %s → %s). 수집 스크립트를 다시 수행해 4.1·4.2절을 "
                      "바꿔 붙인다. 고친 내용에 맞춰 5·6절과 스킬 행도 다시 본다" % (written["정의 문서"], now["정의 문서"]))
    if written["경고 기호"] != now["경고 기호"]:
        causes.append("경고 기호가 수집 때와 다르다(수집 %s, 검증 분석 %s). '--warn-mark'를 수집 때와 같게 준다"
                      % (written["경고 기호"], now["경고 기호"]))
    if written["규격 검사"] != now["규격 검사"]:
        causes.append("규격 검사 수행 여부가 수집 때와 다르다(수집 %s, 검증 분석 %s). '--converter'·'--spec-skipped'를 "
                      "수집 때와 같게 준다" % (written["규격 검사"], now["규격 검사"]))
    elif written["converter"] != now["converter"]:
        causes.append("converter 판본이 수집 때와 다르다(converter 해시 %s → %s). 수집 때의 converter 스킬로 "
                      "검증 분석하거나 다시 수집한다" % (written["converter"], now["converter"]))
    if written["CQ 문서"] != now["CQ 문서"]:
        causes.append("CQ 문서가 수집 때와 다르다(CQ 문서 해시 %s → %s). '--cq'를 수집 때와 같은 파일로 주거나, "
                      "CQ 문서를 고쳤으면 다시 수집한다" % (written["CQ 문서"] or cf.NO_CQ, now["CQ 문서"] or cf.NO_CQ))
    if written["빌더"] != now["빌더"]:
        causes.append("수집 뒤 스킬이 바뀌었다(빌더 판본 해시 %s → %s). 수집 스크립트를 다시 수행해 4.1·4.2절을 바꿔 붙인다"
                      % (written["빌더"], now["빌더"]))
    if causes:
        raise InputError("수집 조건이 검증 분석할 때의 조건과 다르다. %s" % " / ".join(causes),
                         "다시 수집하거나 옵션을 수집 때와 맞춘다")
    try:
        res = cf.collect(args.definition, converter=args.converter, spec_skipped=args.spec_skipped,
                         warn_mark=args.warn_mark, cq=args.cq, alias_mark=written["별칭 표지"])
    except cf.MismatchError as e:
        stop = InputError("수집 스크립트를 다시 수행하지 못했다: %s" % e, cf.MISMATCH_HINT)
        stop.stderr = e.stderr      # 하위 스크립트 표준 오류 전문. --json detail 에 줄이지 않고 담는다
        raise stop
    except cf.CollectError as e:
        raise InputError("수집 스크립트를 다시 수행하지 못했다: %s" % e, "정의 문서 또는 옵션")

    for exp in res["검사 결과"]:
        got = results[str(exp["No."])]
        for key in ("결과", "지적 내용"):
            if got[key] != exp[key]:
                raise InputError("검증 리포트 4.1 No.%d의 %s 칸이 다시 수행한 결과와 다르다(적힌 값 '%s', 다시 수행 '%s')"
                                 % (exp["No."], key, got[key], exp[key]),
                                 "수집 스크립트 출력을 4.1절에 다시 붙인다")
    keys = cf.COLUMNS[1:]
    mine = [tuple(r[k] for k in keys) for r in listed if r["규칙"] in rc.COLLECTED]
    theirs = [tuple(str(r[k]) for k in keys) for r in res["지적 목록"]]
    if sorted(mine) != sorted(theirs):
        # 같은 행이 두 번 적힌 것도 차이로 세려고 행 수까지 견준다
        extra = list((collections.Counter(mine) - collections.Counter(theirs)).elements())
        lack = list((collections.Counter(theirs) - collections.Counter(mine)).elements())
        diff = ["남는 행 %s %s" % (r[0], r[2]) for r in extra] + ["빠진 행 %s %s" % (r[0], r[2]) for r in lack]
        raise InputError("검증 리포트 4.2절 스크립트 행이 다시 수행한 결과와 다르다(남는 행 %d건, 빠진 행 %d건. "
                         "차이: %s). 손으로 적거나 고친 스크립트 행도 여기에 걸린다"
                         % (len(extra), len(lack), ", ".join(diff)), "수집 스크립트 출력을 4.2절에 다시 붙인다")
    # 4.1 No.1·No.2 지적 내용과 검증 분석 결과 참고 자료가 '4.2절 No.n' 으로 행을 가리키므로 차례와 번호도 본다.
    for k, r in enumerate(listed, 1):
        if int(r["No."]) != k:
            raise InputError("검증 리포트 4.2절 No.가 1부터 이어지지 않는다(%d번째 행이 No.%s)" % (k, r["No."]),
                             "검증 리포트 4.2절")
    # 스크립트 행은 표 앞에 수집 차례대로 두고, No.는 1부터 이어 매김
    head_rows = [tuple(r[k] for k in keys) for r in listed[:len(theirs)]]
    if head_rows != theirs:
        raise InputError("검증 리포트 4.2절 스크립트 행이 표 앞에 수집 스크립트 출력 차례대로 있지 않다. "
                         "스킬 행은 스크립트 행 뒤에 둔다", "수집 스크립트 출력을 4.2절에 다시 붙이고 스킬 행을 뒤에 이어 적는다")
    if filled != res["자동 채움 주석"]:
        written, redone = collections.Counter(filled), collections.Counter(res["자동 채움 주석"])
        # 주석 줄에 쉼표가 들므로 줄마다 「」로 감싼다
        diff = (["적힌 주석에만 있음 「%s」" % ln for ln in (written - redone).elements()]
                + ["다시 수행에만 있음 「%s」" % ln for ln in (redone - written).elements()])
        raise InputError("검증 리포트 4.1절 표 아래 '※ No.2 자동 채움:' 주석이 다시 수행한 결과와 다르다"
                         "(적힌 주석 %d줄, 다시 수행 %d줄. 차이: %s)"
                         % (len(filled), len(res["자동 채움 주석"]), ", ".join(diff) or "차례만 다름"),
                         "수집 스크립트 출력을 4.1절에 다시 붙인다")
    return res, results, listed


def model_findings(listed, idx, rules):
    """4.2절 행. 스크립트 행은 이미 대조해 보았고, 스킬 행은 스킬이 적는 규칙(rules.skill_rules())이고
    칸이 다 차 있어야 하며 위치를 정의 문서에서 확인한다."""
    out, skill = [], rules.skill_rules()
    for r in listed:
        rule, no = r["규칙"], int(r["No."])
        where = "검증 리포트 4.2절 No.%d" % no
        if rule not in rules:
            raise InputError("%s 규칙 번호가 규칙 목록에 없다: %s" % (where, rule), "검증 리포트 4.2절")
        if rules.get(rule)["상태"] != "사용":
            raise InputError("%s 규칙이 '사용하지 않음' 규칙이다: %s" % (where, rule), "검증 리포트 4.2절")
        if rule in rc.JUDGED:
            raise InputError("%s 규칙은 5절이나 2절에서 검증 분석 스크립트가 정한다: %s. 4.2절에서 지운다" % (where, rule),
                             "검증 리포트 4.2절")
        if rule in rc.COLLECTED:
            location = r["위치"]
        elif rule not in skill:
            raise InputError("%s 규칙은 스킬이 4.2절에 적는 규칙이 아니다: %s. 적을 수 있는 규칙: %s"
                             % (where, rule, "·".join(skill)), "검증 리포트 4.2절")
        else:
            empty = [k for k in cf.COLUMNS if not r[k].strip()]
            if empty:
                raise InputError("%s 스킬 행에 빈 칸이 있다: %s" % (where, ", ".join(empty)), "검증 리포트 4.2절")
            location = place(idx, r["위치"], where)
        # 스크립트 행의 방안 번호는 수집 스크립트 변환표 값이라 어긋나면 스킬 쪽 문제다
        fix = expand_solutions(r["해결 방안"], rule, rules, where,
                               cf.MISMATCH_HINT if rule in rc.COLLECTED else "검증 리포트 4.2절")
        out.append(finding(rule, r["외부 코드"], location, r["문제 설명"], r["발생 경로"], fix,
                           r["참고 자료"], "4.2", no))
    return out


def required_basis(lines, heads, grades, present):
    """필수 CQ 기준을 정하고 검증 리포트 2절과 대조해 본다. 어긋나면 멈춘다."""
    if grades:
        missing = [g for g in grades if norm(g) not in present]
        if missing:
            raise InputError("검증 리포트 5절 등급 칸에 없는 '--required-grade' 값: %s. 5절 등급 칸의 값: %s"
                             % ("·".join(missing), "·".join(sorted(v for v in present if v)) or "없음"),
                             "옵션 또는 검증 리포트 5절 등급 칸")
    span = find_section(heads, ("검증 결과 요약",))
    written = ""
    if span:
        for _, rows in tables(lines, span):
            for row in rows:
                if norm(cell(row, 0)) == norm("필수 CQ 기준"):
                    written = cell(row, 1)
    expected = "CQ 문서 등급 %s" % ", ".join("'%s'" % g for g in grades) if grades else ALL_CQ
    if not written:
        return expected
    quoted = {norm(q) for q in re.findall(r"'([^']+)'", written)}
    if {norm(g) for g in grades} != quoted:
        raise InputError("검증 리포트 2절 '필수 CQ 기준'(%s)과 '--required-grade'(%s)가 다르다. 이 옵션이면 받는 형식: %s"
                         "(스킬이 정한 기준이면 뒤에 「(스킬 판단)」, 사람이 ①에서 정했으면 「사람이 정한 등급 '<등급 말>'(① 정정)」)"
                         % (written, ", ".join(grades) or "지정 없음", expected), "옵션 또는 검증 리포트 2절")
    return written


# 검증 리포트 5절 첫머리 제외 CQ 건수 줄(결정 246·264). 줄 전체가 이 모양이어야 건수 줄이다(결정 310)
EXCLUDED_COUNT = re.compile(r"^-\s*CQ 문서가 답할 수 없다고 밝혀 이번 범위에서 제외한 CQ\s*(\d+)\s*건은 설계 리포트 9\.1절에 있다\.?\s*$")
EXCLUDED_LINE = "- CQ 문서가 답할 수 없다고 밝혀 이번 범위에서 제외한 CQ <n>건은 설계 리포트 9.1절에 있다."
EXCLUDED_MARKUP = re.compile(r"`|\*\*|__")   # 그 줄을 찾기 전에 떼는 백틱·굵게 표시(결정 289 (가))


def check_excluded_count(lines, design):
    """검증 리포트 5절 표 앞 글머리 줄의 제외 CQ 건수를 설계 리포트 9.1절 '이번 범위에서 제외된 CQ' 행의 서로 다른 물음 수와
    견준다(결정 264·333). 줄이 없거나 수가 다르면 InputError(ANALYSIS_INPUT)다. 9.1절과 12절의 짝은 관문 1·2가 이미 보았으므로
    서로 다른 물음 수만 센다. 줄을
    찾기 전에 백틱(`)과 굵게 표시(**, __)만 뗀다(결정 289 (가)). 나머지 글자는 그대로 견준다. 줄 전체가 건수 줄 모양인 '-' 줄만
    세고, 그런 줄이 둘 이상이면 InputError 다(결정 310)."""
    where = "검증 리포트 5절 첫 줄"
    span = find_section(headings(lines), ("CQ별", "판정표"), ("CQ별", "판정"))
    head = []
    for ln in lines[span[0]:span[1]] if span else []:
        if ln.strip().startswith("|"):
            break
        head.append(ln)
    found = [m for m in (EXCLUDED_COUNT.match(EXCLUDED_MARKUP.sub("", ln).strip()) for ln in head if ln.strip().startswith("-")) if m]
    if not found:
        raise InputError("검증 리포트 5절 첫머리에 제외 CQ 건수 줄('%s')이 없다" % EXCLUDED_LINE, where)
    if len(found) > 1:      # 결정 310. 같은 모양의 줄이 둘 이상이면 어느 줄로 견줄지 정하지 않는다
        raise InputError("검증 리포트 5절 첫머리에 제외 CQ 건수 줄이 %d줄이다. 한 줄만 둔다" % len(found), where)
    found = found[0]
    want = dri.excluded_cq_count(design)
    if int(found.group(1)) != want:
        raise InputError("검증 리포트 5절 첫 줄의 제외 CQ %s건이 설계 리포트 9.1절 '%s' 행의 서로 다른 물음 %d건과 다르다"
                         % (found.group(1), dri.EXCLUDED_CQ, want), where)


def cq_findings(args, lines, heads, idx, rules):
    """5절 CQ별 판정에서 CQS-01~04 지적을 만든다. (지적, {전체, 집계, 기준, 등급 확인 필요}). 기준은 필수 CQ 기준이다.

    등급 칸이 「확인 필요」인 CQ는 필수로 세고 [(CQ 번호, 5절 No.)] 를 등급 확인 필요에 모은다. basis_finding() 이 CQS-06 을 올린다.
    """
    span = find_section(heads, ("CQ별", "판정표"), ("CQ별", "판정"))
    if span is None:
        raise InputError("검증 리포트 5절(CQ별 판정)을 찾지 못했다", "검증 리포트 5절")
    found = only_table(lines, span, "검증 리포트 5절")
    if not found:
        raise InputError("검증 리포트 5절(CQ별 판정)에 표가 없다", "검증 리포트 5절")
    head, rows = found[0]
    if column(head, "판정") is None:
        raise InputError("검증 리포트 5절 표에 '판정' 칸이 없다", "검증 리포트 5절")
    if not rows:
        raise InputError("검증 리포트 5절 표에 행이 없다", "검증 리포트 5절")
    ni, qi, vi, mi, wi, bi, fi = need(head, "검증 리포트 5절", "No.", "CQ", "판정", "누락 항목", "위치", "근거", "해결 방안")
    ri = need(head, "검증 리포트 5절", "미응답 사유")[0]
    gi = column(head, "등급")
    if args.required_grade and gi is None:
        raise InputError("'--required-grade'를 받았으나 검증 리포트 5절 표에 '등급' 칸이 없다", "옵션 또는 검증 리포트 5절")
    bad = ["%s: '%s'" % (cell(r, qi) or "(CQ 이름 없음)", cell(r, vi)) for r in rows if cell(r, vi) not in CQ_VERDICTS]
    if bad:
        raise InputError("검증 리포트 5절 판정값이 정해진 값(%s)이 아니다: %s" % ("·".join(CQ_VERDICTS), ", ".join(bad)),
                         "검증 리포트 5절. 정해진 값은 'report-conventions.md' 4장에 있다")
    bad = []
    for r in rows:
        words = re.split(r"\s*·\s*", cell(r, ri))
        if cell(r, vi) == "응답 가능":     # 응답 가능 행은 '해당 없음' 하나뿐
            wrong = words != [NONE]
        else:                               # 아닌 행은 닫힌 값만 쓰고 '해당 없음'이 없음
            wrong = NONE in words or any(w not in CQ_REASONS for w in words)
        if wrong:
            bad.append("%s: '%s'" % (cell(r, qi) or "(CQ 이름 없음)", cell(r, ri)))
    if bad:
        raise InputError("검증 리포트 5절 미응답 사유가 정해진 값(%s)이 아니다: %s" % ("·".join(CQ_REASONS), ", ".join(bad)),
                         "검증 리포트 5절. 정해진 값은 'report-conventions.md' 4장에 있다")
    present = {norm(cell(r, gi)) for r in rows} if gi is not None else set()
    basis = required_basis(lines, heads, args.required_grade, present)

    required = {norm(g) for g in args.required_grade}
    out, tally, pending = [], {}, []
    for r in rows:
        name, verdict = cell(r, qi) or "(CQ 이름 없음)", cell(r, vi)
        is_req = (not required) or (norm(cell(r, gi)) in required) or norm(cell(r, gi)) == norm("확인 필요")
        if norm(cell(r, gi)) == norm("확인 필요"):
            number = cell(r, qi).split()[0].rstrip(".:：") if cell(r, qi) else name
            pending.append((number, row_number(r, ni, "검증 리포트 5절")))
        key = ("필수" if is_req else "그 밖", verdict)
        tally[key] = tally.get(key, 0) + 1
        where = "검증 리포트 5절 No.%d" % row_number(r, ni, "검증 리포트 5절")
        location, fix = cell(r, wi), cell(r, fi)
        if verdict == "응답 가능":
            if norm(location) != norm(NONE) or norm(fix) != norm(NONE):
                raise InputError("%s 판정이 응답 가능인데 위치나 해결 방안에 '해당 없음' 밖의 값이 있다" % where,
                                 "검증 리포트 5절")
            continue
        reasons = set(re.split(r"\s*·\s*", cell(r, ri)))
        rule = CQ_RULE[(is_req, verdict)] if "설계 누락" in reasons else OUTSIDE_RULE[is_req]
        # 해결 방안이 '해당 없음'인 규칙(CQS-08)으로 가는 행은 해결 방안 칸에 '해당 없음'을 받는다(결정 174)
        needs_fix = bool(rules.solutions(rule))
        if norm(location) in ("", norm(NONE)) or (needs_fix and norm(fix) in ("", norm(NONE))) or norm(fix) == "":
            raise InputError("%s 판정이 %s인데 위치나 해결 방안이 비어 있다" % (where, verdict), "검증 리포트 5절")
        gap = cell(r, mi)
        located = place(idx, location, where, cq=True)
        # 위치가 이미 'CQ 번호' 로 시작하므로 CQ 칸 앞의 같은 번호는 되풀이하지 않는다.
        # CQ 문장은 인용이라 「」로 가려 판정값과 이어 읽히지 않게 한다(report-conventions.md 5장 부호 약속, N33-1)
        cq_no = di.parse_location(di.split_locations(located)[0])[1]["number"]
        text = re.sub(r"^%s(?![\w-])[\s.:：)\]-]*" % re.escape(cq_no), "", name).strip() or name
        parts = []
        if norm(gap) not in ("", norm(NONE)):
            parts.append("누락 항목: %s" % gap)
        if rule in OUTSIDE_RULE.values() and cell(r, ri):
            parts.append("미응답 사유: %s" % cell(r, ri))
        paren = "(%s)" % "; ".join(parts) if parts else ""
        answer = {"응답 불가": "에 답할 수 없다", "부분 응답": "에 일부만 답할 수 있다"}[verdict]
        problem = "「%s」%s%s. %s" % (text, answer, paren,
                                    "정의 문서를 고쳐서는 풀리지 않는 설계 밖 사유라 확정을 막지 않는다."
                                    if rule in OUTSIDE_RULE.values()
                                    else ("필수 CQ라 확정을 막는다." if is_req else "필수 CQ가 아니므로 확정을 막지 않는다."))
        out.append(finding(rule, NONE, located, problem, cell(r, bi),
                           expand_solutions(fix, rule, rules, where, "검증 리포트 5절"),
                           rules.get(rule)["기본 참고 자료"], "5", row_number(r, ni, where)))
    counted = {"전체": len(rows), "집계": tally, "기준": basis, "등급 확인 필요": pending}
    return out, counted


def contract_findings(lines, heads, listed):
    """6절 인계 조건 충족 표를 읽는다. 규칙 행은 만들지 않는다.

    충족이 아닌 행마다 같은 요소의 규칙 행(DOC-04)이 4.2절에 있는지 대조해 보고 없으면 멈춘다. 결함은 4.2절 규칙 행
    한 건으로만 센다. ({충족 여부별: {값: 건수}}, None) 을 돌려준다. 충족 여부별은 2절 '인계 조건 충족' 칸과
    4.1 No.6 결과를 다시 셀 때 쓴다. 표가 없으면 (None, 미수행 사유).
    """
    span = find_section(heads, ("인계 조건",))
    if span is None:
        raise InputError("검증 리포트 6절(인계 조건 충족)을 찾지 못했다", "검증 리포트 6절")
    found = only_table(lines, span, "검증 리포트 6절")
    head, rows = found[0] if found else (None, None)
    if head is not None and column(head, "충족 여부") is None:
        raise InputError("검증 리포트 6절 표에 '충족 여부' 칸이 없다", "검증 리포트 6절")
    if not rows:
        why = next((re.sub(r"^[-*]\s*", "", ln.strip()) for ln in lines[span[0]:span[1]] if "미수행" in ln), "")
        return None, why or "검증 리포트 6절 표에 행 없음"
    ni, ei, _, _, _, _, si, _ = need(head, "검증 리포트 6절", "No.", "요소", "식별 속성", "대표 표시 속성", "연결 속성 쌍",
                                     "연결 근거", "충족 여부", "해결 방안")
    bad = ["%s: '%s'" % (cell(r, ei) or "(요소 이름 없음)", cell(r, si)) for r in rows if cell(r, si) not in CONTRACT_STATES]
    if bad:
        raise InputError("검증 리포트 6절 충족 여부가 정해진 값(%s)이 아니다: %s" % ("·".join(CONTRACT_STATES), ", ".join(bad)),
                         "검증 리포트 6절. 정해진 값은 'report-conventions.md' 4장에 있다")
    # 미충족 행과 대조할 4.2절 규칙 행의 요소. 줄 번호를 뺀 요소 열쇠로 대조한다
    hosts = set()
    for r in listed:
        if r["규칙"] != "DOC-04":
            continue
        for part in di.split_locations(r["위치"]):
            try:
                hosts.add(di.element_key(part))
            except di.LocationError:
                continue
    counts = {"충족 여부별": {}}
    for r in rows:
        state = cell(r, si)
        counts["충족 여부별"][state] = counts["충족 여부별"].get(state, 0) + 1
        where = "검증 리포트 6절 No.%d" % row_number(r, ni, "검증 리포트 6절")
        if state == "충족":
            continue
        target = cell(r, ei).replace("`", "")
        try:
            key = di.element_key(target)
        except di.LocationError:
            raise InputError("%s 요소가 위치 표기 형식(줄 번호를 뺀 것)이 아니다: %s" % (where, target), "검증 리포트 6절 요소 칸")
        if key not in hosts:
            raise InputError("%s 충족 여부가 %s인데 같은 요소의 규칙 행이 4.2절에 없다: %s" % (where, state, target),
                             "검증 리포트 4.2절 또는 6절")
    return counts, None


# 2절에서 다시 세어 대조해 보는 항목. 필수 CQ 기준은 required_basis() 가 본다
RECOUNTED = ("필수 CQ 응답", "필수 CQ 미응답", "검사 수행 결과", "지적 목록", "인계 조건 충족")


def summary_table(lines, heads):
    """검증 리포트 2절 표를 {항목: 결과} 로 읽는다."""
    span = find_section(heads, ("검증 결과 요약",))
    if span is None:
        raise InputError("검증 리포트 2절(검증 결과 요약)을 찾지 못했다", "검증 리포트 2절")
    return {cell(row, 0): cell(row, 1) for _, rows in tables(lines, span) for row in rows}


def recount(lines, heads, results, res, listed, counted, map_counts):
    """스크립트가 셀 수 있는 손 집계를 다시 세어 대조해 본다. 다르면 멈춘다.

    2절의 필수 CQ 응답·필수 CQ 미응답(5절), 검사 수행 결과(4.1), 지적 목록(4.2), 인계 조건 충족(6절)과
    4.1 No.3(4.2 GDE 행 수)·No.6(6절에서 충족이 아닌 행 수)·No.7(4.2 DSN 행 수)이다.
    No.4·No.5는 스킬이 가르는 수라 보지 않는다.
    """
    tally = counted["집계"]
    req = {v: tally.get(("필수", v), 0) for v in CQ_VERDICTS}
    no = res["건수"]
    passed = failed = skipped = 0
    for n in CHECK_ROWS:
        if n == "1":
            ok = no["정의 문서 검사"]["Error"] == 0
            state = "통과" if ok else "지적"
        elif n == "2":
            spec = no["서식 변환 검사"]
            state = ("미수행" if spec["결과"] == "미수행"
                     else "통과" if spec["결과"] == "성공" and spec["규격 Error"] == 0 else "지적")
        else:
            value = result_head(n, results[n]["결과"])
            state = "통과" if value == "통과" else "미수행" if value == "미수행" else "지적"
        passed, failed, skipped = (passed + (state == "통과"), failed + (state == "지적"),
                                   skipped + (state == "미수행"))
    script = sum(1 for r in listed if r["규칙"] in rc.COLLECTED)
    states = (map_counts or {}).get("충족 여부별")
    if states is None:
        contract = "미수행"
    else:
        contract = "%d건 중 %d건" % (sum(states.values()), states.get("충족", 0))
    expected = {
        "필수 CQ 응답": "%d건 중 %d건 응답 가능(전체 CQ %d건)" % (sum(req.values()), req["응답 가능"], counted["전체"]),
        "필수 CQ 미응답": (NONE if not req["부분 응답"] and not req["응답 불가"]
                        else "부분 응답 %d건, 응답 불가 %d건" % (req["부분 응답"], req["응답 불가"])),
        "검사 수행 결과": "%d건 중 통과 %d건, Error·지적 %d건, 미수행 %d건" % (len(CHECK_ROWS), passed, failed, skipped),
        "지적 목록": (NONE if not listed
                  else "%d건 중 스크립트 %d건, 스킬 %d건" % (len(listed), script, len(listed) - script)),
        "인계 조건 충족": contract,
    }
    gde = sum(1 for r in listed if r["규칙"] in ("GDE-01", "GDE-02"))
    dsn = sum(1 for r in listed if r["규칙"] in PRINCIPLE_RULES)
    non_match = None if states is None else sum(v for k, v in states.items() if k != "충족")
    for n, count, basis, idle in (("3", gde, "4.2절 GDE-01·02 행 수", ("통과", "미수행")),
                                  ("6", non_match, "6절에서 충족이 아닌 행 수. 6절에 표가 없으면 미수행이다",
                                   ("통과",)),
                                  ("7", dsn, "4.2절 DSN-01~08 행 수", ("통과", "미수행"))):
        value = results[n]["결과"]
        if count is None:
            want = ("미수행",)
        elif count == 0:
            want = idle
        else:
            want = ("지적 %d건" % count,)
        if value not in want:
            raise InputError("검증 리포트 4.1 No.%s 결과가 다시 센 값과 다르다(적힌 값 '%s', 다시 센 값 '%s'). %s"
                             % (n, value, "' 또는 '".join(want), basis), "검증 리포트 4.1절")
    written = summary_table(lines, heads)
    for key in RECOUNTED:
        if key not in expected:
            continue
        if key not in written:
            raise InputError("검증 리포트 2절에 '%s' 행이 없다" % key, "검증 리포트 2절")
        if norm(written[key]) != norm(expected[key]):
            raise InputError("검증 리포트 2절 '%s' 칸이 다시 센 값과 다르다(적힌 값 '%s', 다시 센 값 '%s')"
                             % (key, written[key], expected[key]), "검증 리포트 2절")


def basis_finding(basis, pending, rules):
    """CQS-06. 2절 필수 CQ 기준을 스킬이 정했으면 한 건, 5절 등급 칸이 「확인 필요」인 CQ마다 한 건.

    pending 은 cq_findings() 가 필수로 센 그 CQ의 [(CQ 번호, 5절 No.)] 다.
    """
    cases = []
    if any(w in basis for w in SKILL_DECIDED):
        cases.append(("입력 문서 'CQ 문서' 등급 표기",
                      "필수 등급 표기가 없어 필수 CQ 기준을 스킬이 정했다. 필수 CQ 범위가 바뀌면 CQ 지적의 등급이 달라질 수 있다.",
                      "CQ 문서 등급 → 필수 등급 표기 없음 → 스킬이 정한 기준: %s" % basis, "2", 0))
    for number, no in pending:
        cases.append((di.location("CQ", number=number),
                      "CQ 문서에 이 CQ의 등급 표기가 없어 필수 CQ로 셌다. 등급이 정해지면 필수 여부가 바뀔 수 있다.",
                      "CQ 문서 등급 → %s 등급 표기 없음(검증 리포트 5절 등급 칸 '확인 필요') → 필수 CQ로 셈" % number,
                      "5", no))
    # 이 스크립트가 정한 방안 번호라 규칙 목록과 어긋나면 스킬 쪽 문제다
    fix = expand_solutions("1", "CQS-06", rules, "규칙 목록 CQS-06", cf.MISMATCH_HINT)
    return [finding("CQS-06", NONE, where, problem, route, fix, rules.get("CQS-06")["기본 참고 자료"], source, no)
            for where, problem, route, source, no in cases]


def judge(args, lines, rules):
    """지적을 모아 등급별로 가른다."""
    if args.converter and args.spec_skipped:
        raise InputError("'--converter'와 '--spec-skipped'를 함께 줬다. 둘 가운데 하나만 준다", "옵션")
    if not args.converter and not args.spec_skipped:
        raise InputError("'--converter'와 '--spec-skipped' 가운데 하나를 주지 않았다", "옵션")
    heads = headings(lines)
    info = info_table(lines)
    try:
        idx = di.load(args.definition)
    except di.ReadError as e:
        raise InputError("정의 문서를 읽지 못했다: %s (%s)" % (e.path, e.problem), "정의 문서")

    res, results, listed = recollect(args, lines, heads)
    found = model_findings(listed, idx, rules)
    cq, counted = cq_findings(args, lines, heads, idx, rules)
    map_counts, map_skip = contract_findings(lines, heads, listed)
    if (results["6"]["결과"] == "미수행") != (map_counts is None):
        raise InputError("검증 리포트 4.1 No.6 결과(%s)와 6절 표 유무가 맞지 않는다" % results["6"]["결과"],
                         "검증 리포트 4.1절·6절")
    found += cq + basis_finding(counted["기준"], counted["등급 확인 필요"], rules)
    recount(lines, heads, results, res, listed, counted, map_counts)

    unchecked = []
    if args.spec_skipped:
        unchecked.append((SPEC_CHECK, SPEC_SKIPPED))
    elif res["건수"]["서식 변환 검사"]["결과"] == "실패":
        unchecked.append((SPEC_CHECK, "변환 실패로 규격 검사 미수행"))
    if map_counts is None:
        unchecked.append((MAP_CHECK, map_skip))
    for n in ("3", "4", "5", "7"):
        if results[n]["결과"] == "미수행":
            unchecked.append((CHECKS[n], results[n]["지적 내용"] or "검증 리포트 4.1절 지적 내용 없음"))
    if not args.manual_checked:
        unchecked.append((INP_CHECK, "설계 리포트 11절 확인 결과 미반영"))

    grade = {f["규칙"]: rules.get(f["규칙"])["등급"] for f in found}
    critical = [f for f in found if grade[f["규칙"]] == "Error"]
    major = [f for f in found if grade[f["규칙"]] == "Warning"]

    leave = info_findings(found, res, rules)
    return critical, major, leave, unchecked, counted, info


def info_findings(found, res, rules):
    """4절(조치 대상 외 항목) 지적. Info 규칙의 4.2절 행(SPC-03·DOC-19·DOC-22·DOC-23)과 5절 행(CQS-08), 수집 스크립트를 다시 수행해 얻은
    DOC-10 '확인 필요' 자리를 지적마다 하나씩, 규칙 번호 차례·출처 차례·No. 차례로 둔다. 건수로 접지 않는다."""
    items = [f for f in found if rules.get(f["규칙"])["등급"] == "Info"]
    items += [finding(r["규칙"], r["외부 코드"], r["위치"], r["문제 설명"], r["발생 경로"], (), r["참고 자료"], "3", k)
              for k, r in enumerate(res.get("확인 필요 자리", []), 1)]
    return sorted(items, key=lambda f: (rules.order(f["규칙"]), SOURCE[f["출처"]][0], f["No."]))


def info_refs(f, rules):
    """4절 참조 위치. 검증 리포트 기록 위치 뒤에 규칙 목록 3절의 기본 참고 자료를 붙인다. DOC-10 은 3절 산출 규모다."""
    where = SOURCE["3"][1] if f["출처"] == "3" else record([f])
    base = rules.get(f["규칙"])["기본 참고 자료"]
    return where if norm(base) == norm(NONE) else "%s, %s" % (where, base)


# ── 앞 검증 분석 결과 대조 ────────────────────────────────────────────────────

PREV_NONE = "앞 검증 분석 결과 없음"
# 스킬 판본 행이 없는 앞 검증 분석 결과는 옛 판으로 보고 재생성을 알린다
OLDEST = "0.2.0"
# 0.4.0 이하 검증 분석 결과의 첫 줄(옛 이름). 옛 제목 문서를 형식이 다름(PreviousError)으로 빼지 않고 판 가름(old_output)으로
# 보내 재생성 멈춤으로 끝내는 데만 쓴다
OLD_TITLE = re.compile(r"# .+ 온톨로지 구조 판정\s*")
CLASSES = ("해소", "유지", "신규", "기준 변경", "확인 불가")
# CQS-01~04·07·08 의 (필수 여부, 판정값 또는 설계 밖 사유). 대조에서 필수 여부가 같은지 가른다
CQ_OF = {rule: key for key, rule in CQ_RULE.items()}
CQ_OF.update({"CQS-07": (True, "설계 밖 사유"), "CQS-08": (False, "설계 밖 사유")})
# 줄 단위 규칙. 줄 번호 대신 발생 경로의 원문 발췌로 가른다
LINE_RULES = ("DOC-01", "DOC-02", "DOC-03", "DOC-11", "DOC-18")
# 3.1·3.2 요약표 칸. graded() 가 이 칸으로 쓰고 previous_findings() 가 이 칸으로 읽는다
SUMMARY_HEAD = ("No.", "지적 식별자", "규칙", "위치", "문제 설명", "해결 방안")
INP_UNMATCHED = "INP-01 위치를 설계 리포트 11절 No.로 맞추지 못함"
INP_UNMATCHED_WHY = "INP-01 위치를 설계 리포트 11절 No.로 맞추지 못해"     # 표 아래 ※ 줄에서 까닭으로 쓰는 형태
# 상세표 발생 경로 칸이 표 아래 ※ 주석을 가리키는 두 안내 문구(graded()). 이 글과 같을 때만 주석에서 경로를 찾는다
NOTE_SAME = "표 아래 ※ 주석에 적음"
NOTE_EACH = "건별로 표 아래 ※ 주석에 적음"


class PreviousError(Exception):
    """앞 검증 분석 결과를 대조에 쓸 수 없다. 멈추지 않고 6절에 사유 한 줄을 적는다. unreadable 이면 파일을 읽지 못했다."""

    def __init__(self, detail, unreadable=False):
        super().__init__(detail)
        self.unreadable = unreadable


def unesc(text):
    """esc() 로 막은 역슬래시·세로줄을 푼다. 표 밖 ※ 주석 줄에 쓴다(표 칸은 split_row 가 푼다)."""
    return re.sub(r"\\([\\|])", r"\1", text)


def previous_findings(lines, span, grade):
    """앞 검증 분석 결과 3.1·3.2 소절의 지적. 요약표에서 지적 식별자('식별자' 키)·규칙·위치·문제 설명, 상세표에서
    외부 코드·발생 경로·해결 방안·참고 자료를 가져온다. 해결 방안은 상세표에 펼쳐 적힌 글자다."""
    found = tables(lines, span)
    body = [ln.strip() for ln in lines[span[0]:span[1]]]
    if not found:
        if NONE in body:
            return []
        raise PreviousError("%s 소절에 요약표도 '해당 없음'도 없다" % grade)
    head, rows = found[0]
    if head != [norm(c) for c in SUMMARY_HEAD]:
        raise PreviousError("%s 요약표 머리글이 정해진 칸(%s)과 다르다" % (grade, " | ".join(SUMMARY_HEAD)))
    summary = {}
    for k, row in enumerate(rows, 1):
        r = dict(zip(SUMMARY_HEAD, row))
        if len(row) != len(SUMMARY_HEAD) or r["No."] != str(k) or not rc.RULE_RE.fullmatch(r["규칙"]):
            raise PreviousError("%s 요약표 %d번째 행의 형식이 다르다" % (grade, k))
        summary[k] = {"식별자": r["지적 식별자"], "규칙": r["규칙"], "위치": r["위치"], "문제 설명": r["문제 설명"],
                      "등급": grade, "번호": "%s-%d" % (grade, k)}
        check_alias(summary[k], "%s 요약표 %d번째 행" % (grade, k))
    notes = {}
    for ln in body:
        m = re.fullmatch(r"※ No\.(\d+)(?:~(\d+))? 발생 경로: (.*)", unesc(ln))
        if m:
            a = int(m.group(1))
            notes[(a, int(m.group(2) or a))] = m.group(3)
    covered = set()
    for head, rows in found[1:]:
        if head != [norm("항목"), norm("내용")]:
            continue
        detail = {cell(r, 0): cell(r, 1) for r in rows}
        m = re.fullmatch(r"%s-(\d+)(?:~(\d+))?" % grade, detail.get("지적 번호", ""))
        if not m:
            raise PreviousError("%s 상세표 지적 번호 '%s'의 형식이 다르다" % (grade, detail.get("지적 번호", "")))
        a = int(m.group(1))
        b = int(m.group(2) or a)
        group = list(range(a, b + 1))
        if any(n not in summary or n in covered for n in group):
            raise PreviousError("%s 상세표 %s가 요약표 No.와 맞지 않는다" % (grade, detail["지적 번호"]))
        if not all(detail.get("규칙", "").startswith(summary[n]["규칙"]) for n in group):
            raise PreviousError("%s 상세표 %s의 규칙이 요약표와 다르다" % (grade, detail["지적 번호"]))
        refs = detail.get("참고 자료", "")
        # 묶인 INP-01 은 참고 자료의 설계 리포트 11절 No.가 행 수만큼 있어야 행마다 나눠 준다
        numbers = re.findall(r"설계 리포트 11절 No\.[1-9]\d*", refs)
        for k, n in enumerate(group):
            route = detail.get("발생 경로", "")
            if route in (NOTE_SAME, NOTE_EACH):     # 원문 발췌에 '※ 주석' 글자가 든 경로는 주석을 찾지 않는다
                route = notes.get((a, b), notes.get((n, n)))
                if route is None:
                    raise PreviousError("%s 요약표 No.%d의 발생 경로 주석이 없다" % (grade, n))
            summary[n].update({"외부 코드": detail.get("외부 코드", NONE), "발생 경로": route,
                               "해결 방안": detail.get("해결 방안", ""),
                               "참고 자료": refs if len(group) == 1 or len(numbers) != len(group) else numbers[k]})
            covered.add(n)
    missing = sorted(set(summary) - covered)
    if missing:
        raise PreviousError("%s 요약표 %s의 상세표가 없다" % (grade, ", ".join("No.%d" % n for n in missing)))
    return [summary[n] for n in sorted(summary)]


def previous_infos(lines, span):
    """앞 검증 분석 결과 4절(조치 대상 외 항목)의 Info 지적. 지적 번호는 'Info-n'(n은 4절 No.)이다."""
    found = tables(lines, span)
    if not found:
        if NONE in [ln.strip() for ln in lines[span[0]:span[1]]]:
            return []
        raise PreviousError("조치 대상 외 항목 절에 표도 '해당 없음'도 없다")
    names = ("No.",) + INFO_HEAD
    head, rows = found[0]
    if head != [norm(c) for c in names]:
        raise PreviousError("조치 대상 외 항목 표 머리글이 정해진 칸(%s)과 다르다" % " | ".join(names))
    out = []
    for k, row in enumerate(rows, 1):
        r = dict(zip(names, row))
        if len(row) != len(names) or r["No."] != str(k) or not rc.RULE_RE.fullmatch(r["규칙"]):
            raise PreviousError("조치 대상 외 항목 표 %d번째 행의 형식이 다르다" % k)
        out.append({"규칙": r["규칙"], "외부 코드": r["외부 코드"], "위치": r["위치"], "문제 설명": r["문제 설명"],
                    "발생 경로": r["발생 경로"], "등급": "Info", "번호": "Info-%d" % k})
        check_alias(out[-1], "조치 대상 외 항목 표 %d번째 행" % k)
    return out


def check_alias(f, where):
    """앞 검증 분석 결과에서 읽은 DOC-21·22·23 지적의 문제 설명에서 대조 열쇠의 상대 개념과 낱말을 읽을 수 있는지 본다.
    읽지 못하면 손으로 고친 행이라 PreviousError."""
    if f["규칙"] in ALIAS_RULES:
        try:
            alias_pair(f)
        except ValueError as e:
            raise PreviousError("%s의 %s" % (where, e))


def old_output(lines):
    """앞 검증 분석 결과가 재생성 경계보다 앞 판본의 산출물인가. 첫 줄이 옛 제목이거나 문서 정보 표 스킬 판본이
    rc.REGENERATE_BEFORE 보다 앞이면 참.

    스킬 판본 행이 없으면 OLDEST 로 본다. 판본 형식이 아닌 값은 거짓으로 돌려 read_previous() 가 형식 문제로 가른다.
    """
    if lines and OLD_TITLE.fullmatch(lines[0]):
        return True
    version = info_table(lines).get("스킬 판본", OLDEST)
    return rc.before_regenerate(version)


def read_previous(path, infos=True):
    """앞 검증 분석 결과를 읽는다. {판본, 기준, 지적, 미수행}. 지적은 3.1·3.2절의 Error·Warning 과 4절의 Info 다.
    infos 가 거짓이면 4절을 읽지 않고 Error·Warning 만 낸다(3절 지적만 쓰는 관문 스크립트 --findings·--envelope).
    읽지 못하거나 형식이 다르면 PreviousError.

    재생성 경계보다 앞 판본의 산출물(old_output())이면 옛 형식을 읽지 않고 RegenerateError 로 멈춘다.
    """
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        raise PreviousError("파일 없음", unreadable=True)
    except UnicodeDecodeError:
        raise PreviousError(di.NOT_UTF8, unreadable=True)
    except OSError as e:
        raise PreviousError("읽기 실패: %s" % (e.strerror or e), unreadable=True)
    if not lines or not (re.fullmatch(r"# .+ 온톨로지 검증 분석 결과\s*", lines[0]) or OLD_TITLE.fullmatch(lines[0])):
        raise PreviousError("첫 줄이 '# <이름> 온톨로지 검증 분석 결과'가 아니다")
    version = info_table(lines).get("스킬 판본", OLDEST)
    if old_output(lines):
        raise RegenerateError("앞 검증 분석 결과가 %s이라 읽지 않았다: %s" % (OLD_OUTPUT, cf.shown_path(path)))
    if not rc.VERSION_RE.fullmatch(version):
        raise PreviousError("문서 정보 표의 스킬 판본 '%s'이 판본 형식이 아니다" % version)
    heads = headings(lines)

    def section_of(words, label):
        span = find_section(heads, words)
        if span is None:
            raise PreviousError("'%s' 절이 없다" % label)
        return span

    basis = next((cell(r, 1) for _, rows in tables(lines, section_of(("결과 요약",), "결과 요약")) for r in rows
                  if cell(r, 0) == "필수 CQ 기준"), None)
    if basis is None:
        raise PreviousError("결과 요약 절에 '필수 CQ 기준' 행이 없다")
    found = []
    for grade in ("Error", "Warning"):
        found += previous_findings(lines, section_of((grade,), grade), grade)
    if infos:
        found += previous_infos(lines, section_of(("조치 대상 외",), "조치 대상 외 항목"))
    skipped = {}
    for head, rows in tables(lines, section_of(("미수행 검사",), "미수행 검사")):
        ci, wi = column(head, "검사 항목"), column(head, "미수행 사유")
        skipped.update({cell(r, ci): cell(r, wi) for r in rows})
    return {"판본": version, "기준": basis, "지적": found, "미수행": skipped}


def check_of(rule, skipped):
    """그 규칙의 검사가 skipped({검사 항목: 사유}, 판정 5절)에서 미수행이면 검사 항목, 수행했으면 None."""
    if rule == "CNV-01":        # 변환 실패로 규격 검사만 못 했으면 CNV-01 은 수행한 것이다
        return SPEC_CHECK if skipped.get(SPEC_CHECK) == SPEC_SKIPPED else None
    if rule in ("CQS-02", "CQS-04"):    # CQ-구조 정합성 검사와 CQ 통과 조건 검사가 둘 다 미수행일 때만
        both = (CHECKS["4"], CHECKS["5"])
        return "·".join(both) if all(c in skipped for c in both) else None
    names = {"GDE-01": CHECKS["3"], "GDE-02": CHECKS["3"], "CQS-01": CHECKS["4"],
             "CQS-03": CHECKS["4"], "CQS-05": CHECKS["4"], "CQS-07": CHECKS["4"], "CQS-08": CHECKS["4"], "INP-01": INP_CHECK,
             **{rule: CHECKS["7"] for rule in PRINCIPLE_RULES}}
    name = names.get(rule) or (SPEC_CHECK if rule.startswith("SPC-") else None)
    return name if name in skipped else None


def inp_number(f):
    """INP-01 의 설계 리포트 11절 No.. 위치가 새 형식이면 위치에서, 옛 형식이면 참고 자료에서 하나로 정해질 때만. 아니면 None."""
    try:
        head, values = di.parse_location(f["위치"])
    except di.LocationError:
        head, values = None, {}
    if head == "입력 문서" and values["name"] == "설계 리포트":
        m = re.fullmatch(r"11절 No\.([1-9]\d*)", values["part"])
        return int(m.group(1)) if m else None
    numbers = set(re.findall(r"설계 리포트 11절 No\.([1-9]\d*)", f.get("참고 자료", "")))
    return int(numbers.pop()) if len(numbers) == 1 else None


def element(location):
    """위치가 가리키는 요소들의 열쇠. '; ' 로 이은 위치는 조각마다. 풀 수 없으면 줄 번호를 지운 원문."""
    try:
        return tuple(di.element_key(p) for p in di.split_locations(location))
    except di.LocationError:
        return (("원문", re.sub(r"\d+줄", "줄", location)),)


def excerpt(route):
    """발생 경로 '정의 문서 n줄: 발췌' 의 발췌. 형식이 다르면 경로 그대로."""
    m = re.fullmatch(r"정의 문서 \d+줄: (.*)", route or "", re.S)
    return m.group(1) if m else route


# 위치가 두 개념 가운데 한쪽만 가리키는 규칙. 상대 개념과 낱말은 수집 스크립트가 문제 설명 틀(cf.DOC_TEXT)에 채운 괄호에서 읽는다.
# DOC-21·22 의 낱말은 겹친 별칭이고 DOC-23 의 낱말은 같은 식별 속성 이름이다
ALIAS_RULES = ("DOC-21", "DOC-22", "DOC-23")
ALIAS_TEXT = {rule: re.compile(re.escape(cf.DOC_TEXT[(rule, "")][0]).replace(re.escape("{낱말}"), "(?P<word>.+)")
                               .replace(re.escape("{상대 개념}"), "(?P<other>.+)"), re.S)
              for rule in ALIAS_RULES}


def alias_pair(f):
    """DOC-21·22·23 지적의 (상대 개념, 낱말). 문제 설명이 수집 스크립트의 문제 설명 틀과 다르면 ValueError."""
    m = ALIAS_TEXT[f["규칙"]].fullmatch(f["문제 설명"])
    if not m:
        raise ValueError("%s 문제 설명에서 낱말과 상대 개념을 읽지 못했다" % f["규칙"])
    return m.group("other"), m.group("word")


def match_key(f):
    """앞 검증 분석 결과와 이번 검증 분석 결과의 지적을 대조하는 열쇠(findings-analysis-format.md '앞 검증 분석 결과 대조'). 줄 번호는 넣지 않는다."""
    rule, route = f["규칙"], f.get("발생 경로", "")
    if rule in CQ_OF:
        first = di.split_locations(f["위치"])[0]
        try:
            number = di.parse_location(first)[1].get("number", first)
        except di.LocationError:
            number = first
        return ("CQ 응답", number)
    if rule == "CQS-06":
        return (rule, f["위치"])
    if rule == "INP-01":
        return (rule, inp_number(f))
    el = element(f["위치"])
    if rule in LINE_RULES:
        return (rule, el, excerpt(route))
    if rule == "DOC-05":        # 문제 설명으로 경우를 가른다. 읽히지 않는 설명은 발췌도 본다
        if "읽히지 않" in f["문제 설명"]:
            return (rule, el, "읽히지 않는 설명", excerpt(route))
        return (rule, el, "설명 없음")
    if rule == "CNV-01":
        m = re.search(r"변환 실패\((.*)\)\Z", route, re.S)
        return (rule, el, m.group(1) if m else route)
    if rule.startswith(("SPC-", "GDE-")):
        return (rule, code_key(f.get("외부 코드")), el)
    if rule in ALIAS_RULES:  # 두 개념의 짝이라, 블록 차례가 바뀌어 위치와 상대 개념이 서로 바뀌어도 같은 열쇠가 되게 묶음으로 센다
        other, word = alias_pair(f)
        own = [dict(values).get("name") for head, values in el if head == "개념"] if all(len(x) == 2 for x in el) else []
        return (rule, tuple(sorted((own[0], other))), word) if len(own) == 1 and len(el) == 1 else (rule, el, other, word)
    return (rule, el)


def code_key(text):
    """외부 코드 칸을 열쇠로 쓸 묶음. 쉼표와 가운뎃점으로 나눠 공백을 떼고 정렬한다.
    스킬이 다시 적는 GDE 행은 'C-01, R-01'·'C-01,R-01'·'C-01·R-01'처럼 잇는 방식만 다를 수 있기 때문이다."""
    return tuple(sorted(c.strip() for c in re.split(r"[,·]", text or NONE) if c.strip()))


def element_text(location):
    """위치에서 줄 번호만 뺀 글자(report-conventions.md 7장 '요소'). '; ' 로 이은 위치는 조각마다 뺀다.
    '정의 문서 n줄' 은 머리말만 남고, 풀 수 없는 조각은 element() 처럼 줄 번호를 지운 원문이다."""
    out = []
    for part in di.split_locations(location):
        try:
            head, values = di.parse_location(part)
        except di.LocationError:
            out.append(re.sub(r"\d+줄", "줄", part))
            continue
        if head == "정의 문서":
            out.append(head)
            continue
        # 줄 번호 자리를 지우는 법은 di._patterns() 가 줄 번호 없이 적은 위치를 받는 법과 같다
        form = dict(di.FORMS)[head].replace("(정의 문서 {line}줄)", "").replace(", 정의 문서 {line}줄)", ")")
        if head == "관계(없음)" and values.get("join"):
            form += di.JOIN_SUFFIX
        out.append(form.format(**{k: v for k, v in values.items() if k != "line"}))
    return "; ".join(out)


def finding_id(f):
    """3절 요약표 지적 식별자 칸 글자. match_key() 의 열쇠 조각을 report-conventions.md 7장 지적 식별자 표 차례대로
    ' · ' 로 잇는다. 요소는 줄 번호를 뺀 위치, 외부 코드는 정렬해 ', ' 로 이은 묶음이다. 다른 파일로 내지 않는다."""
    rule, route = f["규칙"], f.get("발생 경로", "")
    if rule in CQ_OF:
        pieces = match_key(f)
    elif rule in ("CQS-06", "INP-01"):
        pieces = (rule, f["위치"])
    else:
        el = element_text(f["위치"])
        if rule in LINE_RULES:
            pieces = (rule, el, excerpt(route))
        elif rule == "DOC-05":
            pieces = (rule, el) + (("읽히지 않는 설명", excerpt(route)) if "읽히지 않" in f["문제 설명"] else ("설명 없음",))
        elif rule == "CNV-01":
            pieces = (rule, el, match_key(f)[2])
        elif rule.startswith(("SPC-", "GDE-")):
            pieces = (rule, ", ".join(code_key(f.get("외부 코드"))), el)
        elif rule in ALIAS_RULES:
            other, word = alias_pair(f)
            pieces = (rule, el, "상대 개념 '%s'" % other, "낱말 '%s'" % word)
        else:
            pieces = (rule, el)
    return " · ".join(pieces)


def summary_ids(critical, major, rules):
    """3.1·3.2 요약표 지적 식별자 칸 {지적 번호: 글자}. 같은 식별자가 한 검증 분석 결과 안에서 또 나오면 요약표 차례대로
    둘째부터 ' · 2'·' · 3' 을 붙인다. 답 데이터가 이 칸으로 지적을 고르기 때문이다. 6절 대조 열쇠(match_key)에는 붙이지 않는다."""
    seen, out = {}, {}
    for no, f in numbered_findings(critical, "Error", rules) + numbered_findings(major, "Warning", rules):
        base = finding_id(f)
        seen[base] = seen.get(base, 0) + 1
        out[no] = base if seen[base] == 1 else "%s · %d" % (base, seen[base])
    return out


def unanswered(f):
    """앞 검증 분석 결과 대조 비고에 적는 미응답 사유. CQS-01~04 는 설계 누락, CQS-07·08 은 문제 설명 괄호의 '미응답 사유: …' 값이다."""
    if f["규칙"] not in OUTSIDE_RULE.values():
        return "설계 누락"
    m = re.search(r"미응답 사유: ([^;)]+)", f["문제 설명"])
    return m.group(1).strip() if m else CQ_OF[f["규칙"]][1]


def compare(prev, current, rules, skipped, basis, leave):
    """앞 검증 분석 결과 prev 와 이번 지적 current([(지적 번호, 지적)])·leave(4절 Info 지적)를 대조한다.

    leave 는 4절 차례대로 'Info-n' 번호를 붙여 Error·Warning 지적과 같은 걸음으로 가른다. Info 를 건수로 접지 않는다.

    분류는 네 걸음이다. ① 이번에 검사가 미수행인 규칙의 지적을 앞·이번 모두 빼고 앞 지적을 확인 불가로
    ② 남은 지적을 열쇠로 짝지어 유지(CQS 는 필수 여부가 바뀐 짝을 기준 변경으로) ③ 짝이 없는 지적에
    판본 때문의 기준 변경과, 이번 지적에만 필수 CQ 기준 때문의 기준 변경 ④ 나머지를 해소·신규로. 앞 CQS-06 은 사람이 CQ 문서에
    등급을 밝혀야만 없어지므로 필수 CQ 기준이 바뀐 차수에도 해소다(작업목록 47-5-10, 결정 385). 같은 열쇠가 앞 m건·이번 n건이면 min(m, n)건을 짝짓는다.
    {행: [(분류, 규칙, 위치, 앞 결과, 이번 결과, 비고)], 건수: {분류: n}, 주석: [줄]} 을 돌려준다.
    """
    current = list(current) + [("Info-%d" % k, f) for k, f in enumerate(leave, 1)]
    pv, cv = rc.version_key(prev["판본"]), rc.version_key(rc.SKILL_VERSION)
    basis_changed = norm(prev["기준"]) != norm(basis)
    prev_items = [(f["번호"], f) for f in prev["지적"]]
    inp_bad = any(f["규칙"] == "INP-01" and inp_number(f) is None for _, f in prev_items + current)

    def unconfirmed(rule):
        if rule == "INP-01" and inp_bad and not check_of(rule, skipped):
            return INP_UNMATCHED
        return check_of(rule, skipped)

    rows, notes = [], []
    held = {}       # 확인 불가 규칙 → 이번 지적 수
    for _, f in current:
        if unconfirmed(f["규칙"]):
            held[f["규칙"]] = held.get(f["규칙"], 0) + 1
    left_prev = []
    for no, f in prev_items:
        check = unconfirmed(f["규칙"])
        if not check:
            left_prev.append((no, f))
            continue
        why = check if check == INP_UNMATCHED else "이번 5절 미수행(%s)" % check
        if held.get(f["규칙"]):
            why += ". 이번 지적 %d건은 대조하지 않음" % held[f["규칙"]]
        rows.append(("확인 불가", f["규칙"], f["위치"], no, NONE, why))
    for rule in sorted(r for r in held if r not in {f["규칙"] for _, f in prev_items}):
        check = unconfirmed(rule)
        notes.append("※ %s 이번 지적 %d건은 %s 대조하지 않음"
                     % (rule, held[rule], INP_UNMATCHED_WHY if check == INP_UNMATCHED
                        else "이번 5절 미수행(%s)이라" % check))
    left_cur = [(no, f) for no, f in current if not unconfirmed(f["규칙"])]

    groups = {}
    for side, items in ((0, left_prev), (1, left_cur)):
        for no, f in items:
            groups.setdefault(match_key(f), ([], []))[side].append((no, f))
    unpaired_prev, unpaired_cur = [], []
    for key, (ps, cs) in groups.items():
        for (pno, p), (cno, c) in zip(ps, cs):
            pr, cr = p["규칙"], c["규칙"]
            rule = pr if pr == cr else "%s → %s" % (pr, cr)
            if pr == cr:
                kind, why = "유지", NONE
            elif (pr in OUTSIDE_RULE.values()) != (cr in OUTSIDE_RULE.values()) and pv < rc.version_key("0.4.0"):
                kind, why = "기준 변경", "기준 변경(미응답 사유 갈래 신설)"
            elif (pr in OUTSIDE_RULE.values()) != (cr in OUTSIDE_RULE.values()) and CQ_OF[pr][0] == CQ_OF[cr][0]:
                kind, why = "유지", "미응답 사유 바뀜(%s → %s)" % (unanswered(p), unanswered(c))
            elif CQ_OF[pr][0] == CQ_OF[cr][0]:
                kind, why = "유지", "%s → %s" % (CQ_OF[pr][1], CQ_OF[cr][1])
            else:
                kind = "기준 변경"
                why = "필수 여부 바뀜(%s → %s)" % tuple("필수 CQ" if CQ_OF[r][0] else "필수가 아닌 CQ" for r in (pr, cr))
            rows.append((kind, rule, c["위치"], pno, cno, why))
        n = min(len(ps), len(cs))
        unpaired_prev += ps[n:]
        unpaired_cur += cs[n:]

    for no, f in unpaired_cur:
        rule = f["규칙"]
        changed = rules.get(rule)["바뀐 판본"]
        if pv < rc.version_key(changed) <= cv:
            kind, why = "기준 변경", "규칙 기준이 바뀜(바뀐 판본 %s)" % changed
        elif rule == "CQS-06" and basis_changed:
            kind, why = "기준 변경", "필수 CQ 기준이 바뀜"
        else:
            kind, why = "신규", "앞 차수 미수행" if check_of(rule, prev["미수행"]) else NONE
        rows.append((kind, rule, f["위치"], NONE, no, why))
    for no, f in unpaired_prev:
        rule = f["규칙"]
        now = rules.get(rule) if rule in rules else None
        if now is None:
            kind, why = "기준 변경", "규칙 목록에 없는 규칙"
        elif now["상태"] != "사용":
            kind, why = "기준 변경", "규칙을 쓰지 않게 됨"
        elif now["등급"] != f["등급"]:
            kind, why = "기준 변경", "등급이 바뀜(%s → %s)" % (f["등급"], now["등급"])
        else:
            kind, why = "해소", NONE
        rows.append((kind, rule, f["위치"], no, NONE, why))

    def order(row):
        rule = row[1].split(" → ")[0]
        ids = [re.fullmatch(r"(Error|Warning|Info)-(\d+)", x) for x in (row[3], row[4])]
        return (CLASSES.index(row[0]), rules.order(rule) if rule in rules else len(rules.rules),
                [(rc.GRADES.index(m.group(1)), int(m.group(2))) if m else (1, 0) for m in ids])
    rows.sort(key=order)
    return {"행": rows, "건수": {k: sum(1 for r in rows if r[0] == k) for k in CLASSES}, "주석": notes}


def previous_comparison(args, rules, critical, major, leave, unchecked, basis):
    """6절 재료. 앞 검증 분석 결과를 주지 않았거나 대조에 쓸 수 없으면 {사유}, 아니면 compare() 결과에 앞 검증 분석 결과 머리 값을 더한 것."""
    if not args.previous:
        return {"사유": PREV_NONE}
    shown = cf.shown_path(args.previous)
    # 이번 검증 분석 결과 자리이거나 이번 차수 이상인 판정은 앞 검증 분석 결과가 아니다. 같은 파일이면 덮어쓰기 전 옛 내용과 대조하게 된다
    if args.out and os.path.realpath(args.previous) == os.path.realpath(args.out):
        return {"사유": "앞 검증 분석 결과가 이번 검증 분석 결과와 같은 파일이라 대조하지 않음: `%s`" % shown}
    if round_in(args.previous) >= round_of(args):
        return {"사유": "앞 검증 분석 결과의 차수(%d차)가 이번 차수(%d차) 이상이라 대조하지 않음: `%s`"
                      % (round_in(args.previous), round_of(args), shown)}
    # 재생성 경계보다 앞 판본의 산출물(RegenerateError)은 잡지 않고 위로 넘겨 재생성 멈춤으로 끝낸다. PreviousError 만 6절 사유 한 줄이다
    try:
        prev = read_previous(args.previous)
    except PreviousError as e:
        if e.unreadable:
            return {"사유": "앞 검증 분석 결과를 읽지 못해 대조하지 않음: `%s`(%s)" % (shown, e)}
        return {"사유": "앞 검증 분석 결과의 형식이 검증 분석 결과 서식과 달라 대조하지 않음: `%s`(%s)" % (shown, e)}
    current = numbered_findings(critical, "Error", rules) + numbered_findings(major, "Warning", rules)
    out = compare(prev, current, rules, dict(unchecked), basis, leave)
    out.update({"경로": shown, "판본": prev["판본"], "기준": prev["기준"], "이번 기준": basis})
    return out


def versus(cmp):
    """2절 '앞 검증 분석 결과 대비' 칸."""
    if "사유" in cmp:
        return NONE
    return " · ".join("%s %d건" % (k, cmp["건수"][k]) for k in CLASSES)


def comparison_lines(cmp):
    """6절 본문. 표 아래 ※ 줄은 확인 불가로 대조하지 않은 이번 지적이 있을 때만 둔다."""
    if "사유" in cmp:
        return [cmp["사유"]]
    out = ["- 앞 검증 분석 결과: `%s`" % cmp["경로"],
           "- 스킬 판본: 앞 결과 %s, 이번 결과 %s" % (cmp["판본"], rc.SKILL_VERSION),
           "- 필수 CQ 기준: 앞 결과 %s, 이번 결과 %s" % (cmp["기준"], cmp["이번 기준"]), ""]
    out += table(["분류", "규칙", "위치", "앞 결과", "이번 결과", "비고"], [list(r) for r in cmp["행"]])
    return out + ([""] + [esc(n) for n in cmp["주석"]] if cmp["주석"] else [])


def round_of(args):
    """차수. 검증 분석 결과(-o), 없으면 검증 리포트 파일 이름의 '-N차'. 없으면 1차."""
    return round_in(args.out or args.report)


def round_in(path):
    """파일 이름 끝 '-N차.md' 의 N. 없으면 1차."""
    m = re.search(r"-([1-9]\d*)차\.md$", os.path.basename(path))
    return int(m.group(1)) if m else 1


# ── 누적 이름 대응표 ──────────────────────────────────────────────────────────

# 대응표 한 줄의 칸 차례. 앞 여섯 칸은 compare_definitions.rename_pairs 가 돌려준 값 그대로다
MAP_FIELDS = ("옛 이름", "새 이름", "요소 종류", "속한 개념", "출발", "도착", "바뀐 차수")
OUT_NAME = re.compile(r"(.+)-온톨로지-검증-분석-결과(?:-[1-9]\d*차)?\.md")


class NameMapSkipped(Exception):
    """누적 이름 대응표를 쓰지 않는 까닭. 검증 분석 결과는 그대로 쓰고 멈추지 않는다."""


def name_map(args):
    """이번 차수 누적 이름 대응표 (경로, 줄). -o 나 --design-report 가 없으면 None. 쓰지 못하면 NameMapSkipped.

    1차는 빈 목록이다. N차는 같은 폴더 N-1차 대응표 줄 뒤에 이번 차수 짝을 잇고, 짝은 설계 리포트 12절 이번 차수 행을
    N-1차 정의 문서와 이번 정의 문서로 rename_pairs 가 읽은 것에 '바뀐 차수' 만 붙인다. 파일 이름은
    verification-procedure.md 5.8 의 차수 규칙(1차 정의 문서는 꼬리 없음)을 따른다.
    """
    if not args.out or args.design is None:
        return None
    m = OUT_NAME.fullmatch(dri.nfc(os.path.basename(args.out)))
    if not m:
        raise NameMapSkipped("검증 분석 결과 파일 이름이 '<이름>-온톨로지-검증-분석-결과[-<N>차].md' 형식이 아니라 대응표 이름을 "
                             "정하지 못했다: %s" % args.out)
    folder, name, n = os.path.dirname(args.out), m.group(1), round_of(args)
    path = os.path.join(folder, "%s-이름-대응표-%d차.json" % (name, n))
    if n == 1:
        return path, []
    kept_path = os.path.join(folder, "%s-이름-대응표-%d차.json" % (name, n - 1))
    before_path = os.path.join(folder, "%s-온톨로지-정의%s.md" % (name, "" if n == 2 else "-%d차" % (n - 1)))
    try:
        with open(kept_path, encoding="utf-8") as f:
            kept = json.load(f)
    except FileNotFoundError:
        raise NameMapSkipped("앞 차수 누적 이름 대응표가 없다: %s" % kept_path)
    except (OSError, ValueError) as e:      # UnicodeDecodeError 와 JSON 문법 오류는 ValueError 다
        raise NameMapSkipped("앞 차수 누적 이름 대응표를 읽지 못했다: %s (%s)" % (kept_path, e))
    if not (isinstance(kept, list) and all(isinstance(r, dict) and set(r) == set(MAP_FIELDS) for r in kept)):
        raise NameMapSkipped("앞 차수 누적 이름 대응표의 칸이 정해진 칸(%s)과 다르다: %s" % ("·".join(MAP_FIELDS), kept_path))
    if not os.path.isfile(before_path):
        raise NameMapSkipped("앞 차수 정의 문서가 없다: %s" % before_path)
    try:
        rows = cd.this_round_rows(args.design)
        pairs = cd.rename_pairs(rows, cd.read_definition(before_path, "앞 차수 정의 문서"),
                                cd.read_definition(args.definition, "이번 정의 문서"))
    except cd.InputStop as e:
        raise NameMapSkipped("%s: %s" % (e.message, e.detail))
    added = [{k: n if k == "바뀐 차수" else p[k] for k in MAP_FIELDS} for p in pairs]
    return path, [{k: r[k] for k in MAP_FIELDS} for r in kept] + added


# ── 검증 분석 결과 ────────────────────────────────────────────────────────────────

def sentences(text):
    return len([s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s])


def arrange(items, rules):
    """묶음 목록. 규칙 번호 차례 → 묶음 차례(묶음 첫 행이 출처 표에 나오는 차례) → 출처 No. 차례.

    규칙·외부 코드·문제 설명·해결 방안 번호가 같은 지적을 한 묶음으로 둔다.
    """
    groups = {}
    for f in sorted(items, key=lambda f: (rules.order(f["규칙"]), SOURCE[f["출처"]][0], f["No."])):
        key = (f["규칙"], f["외부 코드"], f["문제 설명"], f["해결 방안"])
        groups.setdefault(key, []).append(f)
    return list(groups.values())


def numbered_findings(items, label, rules):
    """요약표 차례의 [(지적 번호, 지적)]. 지적 번호는 'Error-3' 형식이다. 앞 검증 분석 결과 대조가 쓴다."""
    flat = [f for g in arrange(items, rules) for f in g]
    return [("%s-%d" % (label, n), f) for n, f in enumerate(flat, 1)]


def record(group):
    """묶음이 적힌 검증 리포트 자리."""
    source = group[0]["출처"]
    if source == "2":
        return SOURCE["2"][1]
    return numbered(SOURCE[source][1] + " ", [f["No."] for f in group])


def graded(label, items, rules, ids):
    """3.1·3.2 소절. 요약표 뒤에 묶음마다 상세표를 둔다. ids 는 summary_ids() 의 지적 식별자 칸이다."""
    if not items:
        return [NONE]
    groups = arrange(items, rules)
    out = ["- 지적 한 건마다 요약표에 한 행을 둔다.",
           "- 규칙·외부 코드·문제 설명·해결 방안 번호가 같은 지적은 상세표 하나로 묶는다.", "",
           "| %s |" % " | ".join(SUMMARY_HEAD), "|%s|" % "|".join(["---"] * len(SUMMARY_HEAD))]
    n = 0
    spans = []
    for g in groups:
        spans.append((n + 1, n + len(g)))
        for f in g:
            n += 1
            numbers = ", ".join(str(no) for no, _, _ in f["해결 방안"]) or NONE
            out.append("| %d | %s |" % (n, " | ".join(esc(c) for c in (ids["%s-%d" % (label, n)], f["규칙"], f["위치"],
                                                                          f["문제 설명"], numbers))))
    for g, (a, b) in zip(groups, spans):
        f, base = g[0], rules.get(g[0]["규칙"])
        nos = "No.%d" % a if a == b else "No.%d~%d" % (a, b)
        paths = [x["발생 경로"] for x in g]
        notes = []
        if len(set(paths)) == 1 and sentences(paths[0]) <= 2:
            route = paths[0]
        elif len(set(paths)) == 1:
            route = NOTE_SAME
            notes.append("※ %s 발생 경로: %s" % (nos, paths[0]))
        else:
            route = NOTE_EACH
            notes += ["※ No.%d 발생 경로: %s" % (k, p) for k, p in enumerate(paths, a)]
        refs = []
        for x in g:
            if x["참고 자료"] not in refs and norm(x["참고 자료"]) not in ("", norm(NONE)):
                refs.append(x["참고 자료"])
        refs.append(record(g))
        fix = " / ".join("방안 %d: %s(%s)" % s for s in f["해결 방안"]) or NONE
        rows = (("지적 번호", "%s-%d" % (label, a) if a == b else "%s-%d~%d" % (label, a, b)),
                ("규칙", "%s %s" % (f["규칙"], base["이름"])),
                ("외부 코드", f["외부 코드"] or NONE),
                ("위치", f["위치"] if a == b else "요약표 %s" % nos),
                ("문제 설명", f["문제 설명"]), ("발생 경로", route), ("해결 방안", fix),
                ("참고 자료", ", ".join(refs)), ("탐지 방식", base["탐지 방식"]))
        out += ["", "| 항목 | 내용 |", "|---|---|"] + ["| %s | %s |" % (k, esc(v)) for k, v in rows]
        if notes:
            out += [""] + [esc(x) for x in notes]
    return out


def table(head, rows):
    """번호를 붙인 표. 줄이 없으면 '해당 없음' 한 줄."""
    if not rows:
        return [NONE]
    out = ["| No. | %s |" % " | ".join(head), "|%s|" % "|".join(["---"] * (len(head) + 1))]
    out += ["| %d | %s |" % (i, " | ".join(esc(c) for c in r)) for i, r in enumerate(rows, 1)]
    return out


def report(args, rules, critical, major, leave, unchecked, counted, info, cmp):
    name = args.name or os.path.basename(args.definition).split("-온톨로지")[0]
    tally = counted["집계"]
    req_total = sum(v for (kind, _), v in tally.items() if kind == "필수")
    req_yes = tally.get(("필수", "응답 가능"), 0)
    n07 = sum(1 for f in major if f["규칙"] == "CQS-07")

    p = ["# %s 온톨로지 검증 분석 결과" % name, "",
         "| 항목 | 내용 |", "|---|---|",
         "| 작성일 | %s |" % datetime.date.today().isoformat(),
         "| 차수 | %d차 |" % round_of(args),
         "| 스킬 판본 | %s |" % rc.SKILL_VERSION,
         "| 대상 문서 | `%s` |" % esc(cf.shown_path(args.definition)),
         "| 검증 리포트 | `%s` |" % esc(cf.shown_path(args.report))]
    for key in CARRY_OVER:
        value = info.get(key, "")
        if not value:
            print("경고: 검증 리포트 문서 정보 표에 '%s' 행이 없다" % key, file=sys.stderr)
            value = "확인 필요(검증 리포트 문서 정보 표에 없음)"
        if key in dri.DEFAULT_GUIDES and value.endswith(dri.SKILL_DEFAULT):     # 옛 리포트의 「`<경로>`, 스킬 기본」
            value = dri.SKILL_DEFAULT
        p.append("| %s | %s |" % (key, esc(value)))
    if args.design_report:      # --design-report 를 주지 않으면 표에 옮긴 경로뿐이다
        p += [""] + dri.INPUT_BLOCK.render([(DESIGN_REPORT_KEY, cf.file_hash(args.design_report))])

    applied = {f["규칙"] for f in critical + major + leave}
    p += ["", "## 1. 개요", "",
          "### 1.1 목적", "",
          "- 검증 리포트의 검사 결과에 규칙의 등급을 붙여 등급별로 보고한다.",
          "- 조치가 필요한 항목과 조치 대상 외 항목을 구분한다.", "",
          "### 1.2 등급 기준", "",
          "- 등급은 규칙마다 정해져 있다(1.3 참조).", "",
          "| 등급 | 정의 |", "|---|---|",
          "| Error | 필수 CQ에 응답하지 못하거나 반입을 막는 항목 |",
          "| Warning | 받는 쪽이 알아야 할 항목 |",
          "| Info | 참고 항목. 규칙에 따라 만들지 않았거나 대상 환경에서 이어서 할 항목 |", "",
          "- Info 항목은 3절에 올리지 않고 4절에 지적마다 한 행으로 적는다.",
          "- 5절에 미수행 검사가 있으면 이 결과는 수행한 검사 범위 안에서만 유효하다.", "",
          "### 1.3 적용 규칙", ""]
    if applied:
        p += ["- 이 검증 분석 결과의 3·4절에 나온 규칙이다.", "- 설명은 규칙이 무엇을 찾고 왜 그 등급인지를 적는다.",
              "- 「스킬」은 이 설계를 수행한 도구를 가리킨다. 탐지 방식의 「스킬 검사」는 스킬이 문서를 읽고 판단한 검사다.", "",
              "| 규칙 | 이름 | 등급 | 탐지 방식 | 설명 |", "|---|---|---|---|---|"]
        for rule in rules.rules:
            if rule in applied:
                r = rules.get(rule)
                p.append("| %s |" % " | ".join(esc(r[k]) for k in ("규칙", "이름", "등급", "탐지 방식", "설명")))
    else:
        p.append(NONE)

    p += ["", "## 2. 결과 요약", "",
          "| 항목 | 결과 |", "|---|---|",
          "| Error | %d건 |" % len(critical),
          "| Warning | %d건 |" % len(major),
          "| 미수행 검사 | %s |" % ("%d건" % len(unchecked) if unchecked else NONE),
          "| 필수 CQ 응답 | %d건 중 %d건 응답 가능(전체 CQ %d건) |" % (req_total, req_yes, counted["전체"]),
          "| 설계 밖 사유 필수 CQ 미응답 | %s |" % ("%d건(3.2절 CQS-07)" % n07 if n07 else NONE),
          "| 필수 CQ 기준 | %s |" % esc(counted["기준"]),
          "| 앞 검증 분석 결과 대비 | %s |" % versus(cmp)]
    if unchecked:
        p += ["", "- 미수행 검사가 %d건 있어 이 결과는 수행한 검사 범위 안에서만 유효하다(5절 참조)." % len(unchecked)]

    ids = summary_ids(critical, major, rules)
    p += ["", "## 3. 지적 사항", "", "### 3.1 Error", ""]
    p += graded("Error", critical, rules, ids)
    p += ["", "### 3.2 Warning", ""]
    p += graded("Warning", major, rules, ids)

    p += ["", "## 4. 조치 대상 외 항목", ""]
    if leave:
        p += ["- 규칙에 따라 비워 두었거나 다음 단계로 넘긴 항목이다.",
              "- 지적 한 건마다 한 행을 둔다.",
              "- 건수를 줄이기 위해 값을 임의로 채우지 않는다.",
              "- 할 일은 참조 위치의 규칙 목록 3절 해결 방안 목록에 있다.", ""]
    p += table(list(INFO_HEAD), [[f["규칙"], f["외부 코드"] or NONE, f["위치"], f["문제 설명"], f["발생 경로"],
                                   info_refs(f, rules)] for f in leave])

    p += ["", "## 5. 미수행 검사", ""]
    if unchecked:
        p += ["- 미수행 검사 항목은 검증 분석에 반영되지 않았으므로 해당 범위의 지적 사항이 있을 수 있다.", ""]
    p += table(["검사 항목", "미수행 사유"], [list(u) for u in unchecked])

    p += ["", "## 6. 앞 검증 분석 결과 대조", ""]
    p += comparison_lines(cmp)
    return "\n".join(p)


def write_json(body):
    """--json 결과를 표준 출력에 하나 쓴다. 읽는 쪽이 먼저 닫힌 파이프 같은 쓰기 실패면 표준 오류 한 줄을 내고 False.
    표준 출력을 os.devnull 로 돌려 해석기가 끝날 때 버퍼를 다시 비우다 실패하지 않게 한다."""
    try:
        json.dump(body, sys.stdout, ensure_ascii=False)
        print()
        sys.stdout.flush()
    except OSError as err:      # 읽는 쪽이 먼저 닫힌 파이프 → 종료 코드 4
        print("검증 분석 결과를 내지 못했다: %s" % (err.strerror or err), file=sys.stderr)
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return False
    return True


def main():
    ap = argparse.ArgumentParser(
        description="검증 리포트의 검사 결과에 규칙의 등급을 붙여 검증 분석 결과를 만든다.")
    ap.add_argument("definition", help="온톨로지 정의 문서")
    ap.add_argument("report", help="온톨로지 검증 리포트")
    ap.add_argument("--design-report", default=None, metavar="파일",
                    help="설계 리포트. 주면 '리포트 판' 행과 파일 이름을 확인하고, 4절 CQ 명세를 다시 셈해 표 아래 CQ 확인 값 묶음과 대조한 뒤(검증 분석 때 설계 리포트 대조) 검증 분석 결과 문서 정보 표 아래 입력 확인 값 묶음에 열쇠 '설계 리포트'로 해시를 적는다. 4절 「필수 CQ 기준」 줄을 읽어 '--required-grade'와 대조한다. 그 줄을 읽지 못하면 앞 차수 설계 리포트의 그 줄로 가려, 앞 차수 줄이 있으면 줄을 고친 뒤 ⑧ 걸음 4부터 다시 수행하라고 멈추고(종료 1) 없으면 재생성 멈춤으로 멈춘다(종료 2)")
    ap.add_argument("--json", action="store_true", help="표준 출력에 JSON 하나를 낸다. 칸은 'code'·'message_ko'·'model_hint'·'detail'이다")
    ap.add_argument("--required-grade", action="append", default=[], metavar="말",
                    help="등급 칸에서 필수로 볼 등급 말. 여러 번 줄 수 있다. 주지 않으면 모든 CQ를 필수로 본다")
    ap.add_argument("--converter", metavar="폴더",
                    help="converter 스킬 폴더. 수집 스크립트를 다시 수행해 검증 리포트와 대조해 본다")
    ap.add_argument("--spec-skipped", action="store_true",
                    help="converter 스킬이 없어 서식 변환 검사를 수행하지 못했다. '--converter'와 함께 주지 않는다")
    ap.add_argument("--manual-checked", action="store_true",
                    help="설계 리포트 11절을 확인해 입력 문서 간 불일치(INP-01) 행을 4.2절에 모두 적었다")
    ap.add_argument("--warn-mark", default=None, metavar="기호",
                    help="가이드가 정한 경고 기호. 수집 때 준 것과 같게 준다")
    ap.add_argument("--cq", nargs="+", default=[], metavar="파일",
                    help="CQ 문서. 수집 때 '--cq'로 준 것과 같은 파일을 준다")
    ap.add_argument("--previous", default=None, metavar="파일",
                    help="앞 차수 검증 분석 결과. 주면 6절에서 앞 검증 분석 결과의 지적과 대조한다. 읽지 못해도 멈추지 않는다")
    ap.add_argument("--name", default=None, help="문서 제목에 쓸 이름")
    ap.add_argument("-o", "--out", default=None, metavar="파일",
                    help="검증 분석 결과를 쓸 곳. 주지 않으면 화면에 낸다")
    args = ap.parse_args()

    try:
        if args.out and not os.path.isdir(os.path.dirname(os.path.abspath(args.out))):
            raise InputError("검증 분석 결과를 쓸 폴더가 없다: %s" % os.path.dirname(os.path.abspath(args.out)), "-o 경로")
        rules = load_rules()
        if not os.path.isfile(args.definition):
            raise InputError("정의 문서가 없다: %s" % args.definition, "정의 문서 경로")
        try:
            with open(args.report, encoding="utf-8") as f:
                lines = f.read().splitlines()
        except (OSError, UnicodeDecodeError) as e:
            raise InputError("검증 리포트를 읽지 못했다: %s (%s)" % (args.report, e), "검증 리포트 경로")
        args.design = None
        if args.design_report:
            try:
                design = args.design = dri.read_report(args.design_report)        # 파일 읽기·UTF-8 확인은 모듈 한 곳
            except dri.ReportError as e:
                raise InputError("설계 리포트를 읽지 못했다: %s" % e, "--design-report 경로")        # e 에 경로가 있다
            if dri.old_report(design):        # 옛 칸 이름을 읽는 분기는 두지 않는다
                raise RegenerateError("설계 리포트가 %s이라 읽지 않았다: %s" % (OLD_OUTPUT, cf.shown_path(args.design_report)))
            stage = design.info.get("리포트 판", "")
            if not stage:
                raise InputError("설계 리포트 문서 정보 표에 '리포트 판' 행이 없다", "설계 리포트 문서 정보 표")
            if norm(stage) != norm("검증 뒤"):
                raise InputError("설계 리포트 리포트 판이 '검증 뒤'가 아니다: %s" % stage,
                                 "설계 리포트 문서 정보 표. 검증 뒤 판을 준다")
            listed = os.path.basename(info_table(lines).get("설계 리포트", "").replace(chr(96), "").strip())
            if listed != os.path.basename(args.design_report):
                raise InputError("검증 리포트의 설계 리포트(%s)와 받은 설계 리포트(%s)가 다르다"
                                 % (listed or "행 없음", args.design_report), "--design-report 경로")
            if not dri.has_cq_hash(design):        # 관문 1을 거치지 않은 설계 리포트
                raise InputError("설계 리포트 4절 CQ 명세 표 아래 CQ 확인 값 묶음이 없다",
                                 "⑥ 설계안 확인 앞 단계 끝 검사('check_design_report.py --stage 설계')를 거친 설계 리포트를 준다")
            try:
                bad = [no for no, *_ in dri.cq_hash_diff(design)]        # 관문 5
            except dri.ReportError as e:
                raise InputError("설계 리포트 CQ 명세를 읽지 못했다: %s" % e, "--design-report 경로")        # e 에 설계 리포트 경로와 빠진 절·칸이 있다
            if bad:
                raise GateError("설계 리포트 4절 CQ 명세 표 아래 CQ 확인 값 묶음이 명세와 다르다: %s" % ", ".join(bad),
                                "CQ 문서를 바꿨으면 '--note'로 계획에 올린 뒤 '--apply'로 반영한다", code="ANALYSIS_CQ_HASH")
            basis = dri.required_cq_basis(design)        # 4절 필수 CQ 기준 줄. 읽지 못하면 None
            if basis is None:        # 앞 차수 줄을 읽으면 새 판 폴더의 표기 실수(GATE_FAILED), 못 읽으면 이번 판 전 폴더(재생성)
                prev_path, prev_basis = dri.prev_report_path(design), None
                if prev_path:
                    try:
                        prev_basis = dri.required_cq_basis(dri.read_report(prev_path))
                    except dri.ReportError as e:
                        raise InputError("설계 리포트 문서 정보 표 '앞 차수 설계 리포트' 행이 가리키는 파일을 읽지 못했다: %s" % e,
                                         "설계 리포트 문서 정보 표 '앞 차수 설계 리포트' 행")
                if prev_basis is not None:
                    raise GateError("설계 리포트 4절 필수 CQ 기준 줄을 읽지 못했다(앞 차수 설계 리포트에는 있다)",
                                    "설계 리포트 4절 필수 CQ 기준 줄을 정한 표기로 고친 뒤 ⑧ 걸음 4부터 다시 수행한다", code="GATE_FAILED")
                raise RegenerateError("설계 리포트 4절에 필수 CQ 기준 줄이 없다",
                                      "이번 판본 전에 만든 폴더이면 새 폴더에서 처음부터 다시 생성한다")
            label, words = basis
            if {norm(w) for w in words} != {norm(g) for g in args.required_grade}:        # 「전체 CQ」 면 옵션이 없어야 같음
                raise InputError("설계 리포트 4절 「필수 CQ 기준」 줄(%s)과 '--required-grade'(%s)가 다르다"
                                 % (label, ", ".join(args.required_grade) or "지정 없음"), "옵션 또는 설계 리포트 4절 필수 CQ 기준 줄")
            check_excluded_count(lines, design)
        critical, major, leave, unchecked, counted, info = judge(args, lines, rules)
        cmp = previous_comparison(args, rules, critical, major, leave, unchecked, counted["기준"])
        text = report(args, rules, critical, major, leave, unchecked, counted, info, cmp)
        # 대응표 줄은 검증 분석 결과를 쓰기 전에 다 셈한다. 셈하다 예상하지 못한 오류가 나면 아무 파일도 쓰지 않은 채 멈춘다
        try:
            name_map_plan, name_map_why = name_map(args), None
        except NameMapSkipped as e:
            name_map_plan, name_map_why = None, str(e)
        if args.out:
            try:
                with open(args.out, "w", encoding="utf-8") as f:
                    f.write(text + "\n")
            except OSError as e:
                raise OutputError("검증 분석 결과를 쓰지 못했다: %s (%s)" % (args.out, e.strerror or e), "-o 경로")
            if name_map_plan:
                try:
                    with open(name_map_plan[0], "w", encoding="utf-8") as f:
                        f.write(json.dumps(name_map_plan[1], ensure_ascii=False, indent=2) + "\n")
                except OSError as e:
                    name_map_why = "누적 이름 대응표를 쓰지 못했다: %s (%s)" % (name_map_plan[0], e.strerror or e)
                    name_map_plan = None
    except Exception as e:      # 관문 어긋남 1, 입력 쪽 멈춤 2, 스킬 쪽 실패 3, 출력 쓰기 실패 4 로 끝낸다.
        stderr = getattr(e, "stderr", "")
        if isinstance(e, InputError):
            print("검증 분석을 하지 않았다: %s" % e, file=sys.stderr)
            print("고칠 곳: %s" % e.fix, file=sys.stderr)
            if stderr:
                print("하위 스크립트 표준 오류:\n%s" % stderr.rstrip("\n"), file=sys.stderr)
            if e.fix == cf.MISMATCH_HINT or isinstance(e, RegenerateError):      # 재생성 멈춤은 검증 리포트·옵션으로 풀리지 않는다
                print("검증 분석 결과는 쓰지 않았다.", file=sys.stderr)
            elif getattr(e, "code", None) == "GATE_FAILED":      # 설계 리포트 4절 줄 갈래. 검증 리포트·옵션이 아니라 설계 리포트를 고침
                print("설계 리포트 4절 줄을 고친 뒤 ⑧ 걸음 4부터 다시 수행한다. 검증 분석 결과는 쓰지 않았다.", file=sys.stderr)
            else:
                print("검증 리포트나 옵션을 고친 뒤 다시 수행한다. 검증 분석 결과는 쓰지 않았다.", file=sys.stderr)
        else:
            print("검증 분석을 하지 않았다: 검증 분석 스크립트가 예상하지 못한 오류로 멈췄다(%s: %s)" % (type(e).__name__, e),
                  file=sys.stderr)
            print("고칠 곳: 스크립트를 고치지 말고 사용자에게 알린다. 검증 분석 결과는 쓰지 않았다.", file=sys.stderr)
        if args.out and os.path.exists(args.out):
            print("경고: '-o' 파일이 이미 있다: %s. 이전 실행의 검증 분석 결과이며 이번 검증 분석 결과가 아니다" % args.out,
                  file=sys.stderr)
        code = (4 if isinstance(e, OutputError) else 1 if isinstance(e, GateError)
                else 2 if isinstance(e, InputError) and e.fix != cf.MISMATCH_HINT else 3)
        stop_code = (getattr(e, "code", None)
                     or ("SKILL_VERSION_MISMATCH" if isinstance(e, InputError) and e.fix == cf.MISMATCH_HINT
                         else STOP_CODE[code]))
        detail = {"종료 코드": code, "검증 분석 결과": args.out}
        if stderr:
            detail["하위 스크립트 표준 오류"] = stderr
        if args.json and not write_json({"code": stop_code, "message_ko": str(e),
                                         "model_hint": e.fix if isinstance(e, InputError)
                                         else "스크립트를 고치지 말고 사용자에게 알린다",
                                         "detail": detail}):
            return 4
        return code

    code = 0
    name_map_path = name_map_plan[0] if name_map_plan else None
    if name_map_why:
        print("경고: 누적 이름 대응표를 쓰지 않았다: %s. 검증 분석 결과는 썼다" % name_map_why, file=sys.stderr)
    summary = "검증 분석: Error %d건 · Warning %d건 · 미수행 검사 %d건" % (len(critical), len(major), len(unchecked))
    if args.json:       # 요약 줄과 검증 분석 결과 본문 대신 멈춤 JSON 과 같은 네 칸 JSON 하나를 낸다
        detail = {"Error": len(critical), "Warning": len(major), "미수행 검사": len(unchecked),
                  "검증 분석 결과": args.out,
                  # 스킬이 고르기 데이터 analysis_sha12 에 옮기는 값. -o 가 없으면 파일로 썼을 때와 같은 글자로 센다
                  "검증 분석 결과 해시": dri.sha12_file(args.out) if args.out else dri.sha12_text(text + "\n"),
                  "누적 이름 대응표": name_map_path}
        if name_map_why:
            detail["누적 이름 대응표를 쓰지 않은 까닭"] = name_map_why
        if not args.out:
            detail["검증 분석 결과 본문"] = text
        if not write_json({"code": STOP_CODE.get(code), "message_ko": summary,
                           "model_hint": "검증 분석 결과 3절 해결 방안을 받는 쪽에 보인다", "detail": detail}):
            return 4
    elif args.out:
        print(summary)
        if args.previous:
            print("앞 검증 분석 결과 대비: %s" % ("사유" in cmp and cmp["사유"].replace("`", "'") or versus(cmp)))
        print("썼다: %s" % args.out)
        if name_map_path:
            print("썼다: %s" % name_map_path)
    else:
        print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
