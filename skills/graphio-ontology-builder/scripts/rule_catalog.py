#!/usr/bin/env python3
"""검사 규칙 목록 문서(references/rule-catalog.md)를 읽고 확인한다.

수집 스크립트와 검증 분석 스크립트가 함께 쓴다. 2절 규칙 목록 표와 3절 규칙 설명 표만 읽는다.
두 절에는 표가 하나씩 있고, 머리글은 LIST_HEAD·DESC_HEAD 와 같아야 하며 칸 안에 세로줄이 없다.
문서 첫머리가 정한 확인 일곱 가지 가운데 하나라도 어긋나면 RuleError 를 낸다.

    import rule_catalog as rc      # 스크립트 폴더가 sys.path[0] 이라 그대로 읽힌다
    rules = rc.load()              # 스크립트 폴더 기준 ../references/rule-catalog.md
    rules.get("DOC-04")["등급"]    # 두 표의 칸을 합친 dict
    rules.solutions("DOC-04")      # 해결 방안 [(번호, 글, 조치 주체)]
    rules.order("SPC-01")          # 2절 표 차례(0부터). '규칙 번호 차례'는 이 차례다
    rules.skill_rules()            # 스킬이 검증 리포트 4.2절에 적는 규칙
    rc.COLLECTED, rc.JUDGED        # 수집 스크립트가 내는 규칙, 검증 분석 스크립트가 5절과 2절에서 정하는 규칙
    rc.SKILL_VERSION               # 스킬 판본. 검증 분석 결과 문서 정보 표와 앞 검증 분석 결과 대조가 쓴다
    rc.version_key("0.3.0")        # 판본을 대조해 볼 수 있는 (0, 3, 0)
    rc.before_regenerate("0.5.2")  # 재생성 경계(REGENERATE_BEFORE)보다 앞 판본인가. 앞이면 산출물을 읽지 않는다

스크립트 규칙을 가르는 기준은 이 파일의 COLLECTED·JUDGED 하나다. 두 스크립트는 접두어로 가르지 않는다.
"""
import os
import re

from definition_index import split_row

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATH = os.path.normpath(os.path.join(HERE, "..", "references", "rule-catalog.md"))

# 스킬 판본. 설치된 스킬은 저장소의 registry.json 을 읽지 못하므로 스킬 폴더 안 이 한 곳에 둔다.
# registry.json 의 version 과 같아야 한다(저장소 graphio-ontology-builder-workspace/precommit_check.py 가 대조해 본다).
SKILL_VERSION = "0.5.5"
VERSION_RE = re.compile(r"\d+\.\d+\.\d+")
# 이 판본보다 앞에 만든 설계 리포트·검증 분석 결과는 읽지 않고 재생성 멈춤(OLD_OUTPUT_REGENERATE)으로 끝낸다.
# 0.5.5에서 설계 리포트 7절 「관계 종류」 칸이 「관계유형」 칸(관계 설정 가이드 관계유형 16종)으로 바뀌고 방향 칸 값이 둘로 줄어
# 두 쪽 관계는 짝 관계 둘로 나뉘며 관계 이름이 이름 틀을 따르게 되어, 옛 리포트는 걸음 경계의 출구 관문(L-관계·L-방향·L-이름)을
# 지나지 못한다. 0.5.4에서는 5.1절 사용 항목 칸이 5.4절 항목 분해표로 옮겨 가고 9.3절이 생겼고, 0.5.3에서는 7절·검증 리포트
# 6절의 칸 이름과 검사 메시지 글자가 바뀌었다. 옛 형식을 읽는 분기는 두지 않는다
REGENERATE_BEFORE = "0.5.5"

LIST_HEAD = ("규칙", "이름", "등급", "탐지 방식", "외부 코드", "상태", "바뀐 판본")
DESC_HEAD = ("규칙", "설명", "발생 경로 표기", "해결 방안", "기본 참고 자료")
GRADES = ("Error", "Warning", "Info")
STATES = ("사용", "사용하지 않음")
# 조치 주체 닫힌 값. 원본은 references/report-conventions.md 4장이고 두 자리가 같은지는 로컬 시험이 대조한다.
ACTORS = ("CQ 문서 작성자", "설계 담당", "받는 쪽", "지정 필요")
# 규칙만으로 조치 주체를 정할 수 없는 방안의 표지. 닫힌 값이 아니라 스킬이 지적마다 주체를 적는다는 뜻이다.
PER_ROW = "행마다 정함"
SOLUTION_RE = re.compile(r"\[(\d+)\] (.+?) \(조치 주체: ([^)]*)\)\s*")
# 스크립트가 스스로 내는 규칙(규칙 목록 문서 첫머리의 목록). 목록에 없거나 쓰지 않게 되면 멈춘다.
# 나머지 '사용' 규칙은 스킬이 검증 리포트 4.2절에 적는다(skill_rules).
# COLLECTED 는 수집 스크립트가 4.2절 스크립트 행으로 내는 규칙, JUDGED 는 검증 분석 스크립트가 5절과
# 2절에서 정하는 규칙이다. 4.2절에 JUDGED 규칙이 있으면 검증 분석 스크립트가 멈춘다.
COLLECTED = (tuple("DOC-%02d" % n for n in (1, 2, 3, 4, 5, 6, 7, 10, 11, 18, 19, 20, 21, 22, 23))
             + ("CNV-01", "SPC-01", "SPC-02", "SPC-03"))
JUDGED = ("CQS-01", "CQS-02", "CQS-03", "CQS-04", "CQS-06", "CQS-07", "CQS-08")
SCRIPT_RULES = COLLECTED + JUDGED
RULE_RE = re.compile(r"[A-Z]{3}-\d{2}")


def version_key(text):
    """판본 '0.3.0' 을 대조해 볼 수 있는 (0, 3, 0) 으로. 형식이 아니면 ValueError."""
    if not VERSION_RE.fullmatch(text or ""):
        raise ValueError("판본 형식이 아니다: %r" % (text,))
    return tuple(int(n) for n in text.split("."))


def before_regenerate(version):
    """판본 글자가 REGENERATE_BEFORE 보다 앞인가. 판본 형식이 아니면 거짓이고, 형식 문제는 부르는 쪽이 가른다."""
    return bool(VERSION_RE.fullmatch(version or "")) and version_key(version) < version_key(REGENERATE_BEFORE)


def solutions(cell):
    """3절 해결 방안 칸을 [(번호, 글, 조치 주체)] 로. '해당 없음'으로 시작하면 빈 목록. 형식이 아니면 ValueError.

    칸은 '[<번호>] <글> (조치 주체: <값>)' 을 이어 적은 것이다. 값은 작은따옴표로 감싼 ACTORS 가운데 하나이거나 PER_ROW 이다.
    """
    if cell.startswith("해당 없음"):
        return []
    out, pos = [], 0
    while pos < len(cell):
        m = SOLUTION_RE.match(cell, pos)
        if not m:
            raise ValueError("'[<번호>] <글> (조치 주체: <값>)' 형식이 아닌 자리부터 칸 끝까지: '%s'" % cell[pos:])
        number, text, actor = int(m.group(1)), m.group(2), m.group(3)
        # 앞 방안이 조치 주체 없이 끝나면 다음 방안 번호가 글 안에 남는다
        if re.search(r"\[\d+\] ", text):
            raise ValueError("[%d] 방안에 조치 주체가 없다" % number)
        if actor != PER_ROW:
            if actor in ACTORS:
                raise ValueError("[%d] 방안의 조치 주체 값을 작은따옴표로 감싸지 않았다: 「(조치 주체: %s)」. "
                                 "닫힌 값은 '%s'처럼 작은따옴표로 감싸 적는다" % (number, actor, actor))
            if not (actor.startswith("'") and actor.endswith("'") and actor[1:-1] in ACTORS):
                raise ValueError("[%d] 방안의 조치 주체 값이 닫힌 값(%s)도 표지 '%s'도 아니다: '%s'"
                                 % (number, "·".join("'%s'" % a for a in ACTORS), PER_ROW, actor))
            actor = actor[1:-1]
        out.append((number, text, actor))
        pos = m.end()
    if not out:
        raise ValueError("방안이 없다. 방안이 없는 칸은 '해당 없음'으로 시작한다")
    numbers = [n for n, _, _ in out]
    if numbers != list(range(1, len(out) + 1)):
        raise ValueError("방안 번호가 1부터 차례가 아니다: %s" % ", ".join(str(n) for n in numbers))
    return out


class RuleError(Exception):
    """규칙 목록 문서를 읽지 못했거나 확인에 걸렸다."""


class Catalog:
    """규칙 목록. rules 는 2절 표 차례의 규칙 번호다."""

    def __init__(self, path, rows):
        self.path = path
        self.rules = [r["규칙"] for r in rows]
        self._rows = {r["규칙"]: r for r in rows}

    def __contains__(self, rule):
        return rule in self._rows

    def get(self, rule):
        """두 표의 칸을 합친 dict. 목록에 없으면 KeyError."""
        return self._rows[rule]

    def order(self, rule):
        """2절 표 차례. 목록에 없으면 KeyError."""
        return self._rows[rule]["차례"]

    def solutions(self, rule):
        """해결 방안 [(번호, 글, 조치 주체)]. 목록에 없으면 KeyError.

        load() 가 '사용' 규칙의 칸을 확인했으므로 '사용' 규칙은 늘 읽힌다. '사용하지 않음' 규칙은 칸이 이 형식이 아닐 수 있다.
        """
        return solutions(self._rows[rule]["해결 방안"])

    def skill_rules(self):
        """스킬이 검증 리포트 4.2절에 적는 규칙. '사용' 규칙에서 스크립트가 스스로 내는 규칙을 뺀 것이다.

        탐지 방식 칸의 글자로 가리지 않는다. 그 칸은 검증 분석 결과와 검증 리포트에 옮겨지는 말이라 바뀔 수 있기 때문이다.
        """
        return [r for r in self.rules if self._rows[r]["상태"] == "사용" and r not in SCRIPT_RULES]


def _table(lines, word, head):
    """제목에 word 가 든 ## 절의 표 하나를 읽는다. [(줄, {머리글: 칸})]"""
    marks = [i for i, ln in enumerate(lines) if re.match(r"^##\s+(?!#)", ln)]
    found = [i for i in marks if word in lines[i]]
    if len(found) != 1:
        raise RuleError("제목에 '%s'가 든 절이 %d개다. 하나여야 한다" % (word, len(found)))
    start = found[0] + 1
    end = next((i for i in marks if i > found[0]), len(lines))
    tables, cur = [], None
    for i in range(start, end):
        if lines[i].strip().startswith("|"):
            if cur is None:
                cur = []
                tables.append(cur)
            cur.append(i)
        else:
            cur = None
    if len(tables) != 1:
        raise RuleError("'%s' 절에 표가 %d개다. 하나여야 한다" % (word, len(tables)))
    rows = tables[0]
    if tuple(split_row(lines[rows[0]])) != head:
        raise RuleError("'%s' 표 머리글이 정해진 형식과 다르다(%d줄). 머리글: %s"
                        % (word, rows[0] + 1, " | ".join(head)))
    if len(rows) < 2 or not all(re.fullmatch(r":?-+:?", c) for c in split_row(lines[rows[1]])):
        raise RuleError("'%s' 표 머리글 아래 구분 줄이 없다(%d줄)" % (word, rows[0] + 2))
    out = []
    for i in rows[2:]:
        cells = split_row(lines[i])
        if len(cells) != len(head):
            raise RuleError("'%s' 표 %d줄의 칸 수가 머리글과 다르다(칸 %d개, 머리글 %d개)"
                            % (word, i + 1, len(cells), len(head)))
        out.append((i + 1, dict(zip(head, cells))))
    return out


def load(path=DEFAULT_PATH):
    """규칙 목록 문서를 읽고 확인한다. 어긋나면 RuleError."""
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        raise RuleError("규칙 목록 문서가 없다: %s" % path)
    except (OSError, UnicodeDecodeError) as e:
        raise RuleError("규칙 목록 문서를 읽지 못했다: %s (%s)" % (path, e))

    listed = _table(lines, "규칙 목록", LIST_HEAD)
    described = _table(lines, "규칙 설명", DESC_HEAD)

    seen = set()
    for ln, row in listed:
        rule = row["규칙"]
        if not RULE_RE.fullmatch(rule):
            raise RuleError("규칙 번호가 'ABC-01' 형식이 아니다: '%s'(%d줄)" % (rule, ln))
        if rule in seen:
            raise RuleError("규칙 번호가 겹친다: %s(%d줄)" % (rule, ln))
        seen.add(rule)
        if row["등급"] not in GRADES:
            raise RuleError("%s 등급 값이 %s 가운데 하나가 아니다: '%s'(%d줄)"
                            % (rule, "·".join(GRADES), row["등급"], ln))
        if row["상태"] not in STATES:
            raise RuleError("%s 상태 값이 %s 가운데 하나가 아니다: '%s'(%d줄)"
                            % (rule, "·".join(STATES), row["상태"], ln))
        # 바뀐 판본은 앞 검증 분석 결과 대조가 '기준 변경' 을 가를 때 쓴다. 스킬 판본보다 뒤이면 가를 수 없다
        if not VERSION_RE.fullmatch(row["바뀐 판본"]):
            raise RuleError("%s 바뀐 판본 값이 판본 형식(%s)이 아니다: '%s'(%d줄)"
                            % (rule, SKILL_VERSION, row["바뀐 판본"], ln))
        if version_key(row["바뀐 판본"]) > version_key(SKILL_VERSION):
            raise RuleError("%s 바뀐 판본이 스킬 판본(%s)보다 뒤다: '%s'(%d줄)"
                            % (rule, SKILL_VERSION, row["바뀐 판본"], ln))
    state = {row["규칙"]: row["상태"] for _, row in listed}
    missing = [r for r in SCRIPT_RULES if state.get(r) != "사용"]
    if missing:
        raise RuleError("스크립트가 내는 규칙이 없거나 상태가 '사용'이 아니다: %s" % ", ".join(missing))
    if [row["규칙"] for _, row in listed] != [row["규칙"] for _, row in described]:
        raise RuleError("2절과 3절의 규칙 번호가 같은 차례로 같지 않다")
    for ln, row in described:
        if state[row["규칙"]] != "사용":
            continue
        try:
            solutions(row["해결 방안"])
        except ValueError as e:
            raise RuleError("%s 해결 방안 칸이 정해진 형식이 아니다(%d줄): %s" % (row["규칙"], ln, e))

    rows = []
    for k, ((_, a), (_, b)) in enumerate(zip(listed, described)):
        row = dict(a)
        row.update(b)
        row["차례"] = k
        rows.append(row)
    return Catalog(path, rows)
