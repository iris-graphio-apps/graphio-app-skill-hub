#!/usr/bin/env python3
"""단계 계약 표(references/stage-contract.md)를 읽고, 다른 문서의 자동 생성 구역을 그 표에서 다시 그린다.

    python3 scripts/stage_contract.py render [--check]

load(path=None) 는 단계 계약 표를 읽어 Contract 를 돌려준다. path 를 주지 않으면 스크립트 폴더 기준
../references/stage-contract.md 를 읽는다. Contract 의 칸은 넷이다.
  steps       1.1절 걸음 표의 행(Step). 표 차례가 걸음 차례다. 칸 글자는 백틱을 걷어 담는다. gate 는 출구 관문 이름
              (「stage_gate <걸음 식별자>」)이고 없으면 None, pausable 은 「경계 멈춤」 칸이 「받음」인지다.
  boundaries  출구 관문이 있는 걸음(생성 걸음) 가운데 이웃한 두 걸음 사이의 경계(Boundary). after 는 앞 걸음 식별자,
              next 는 뒤 걸음 식별자, gate 는 앞 걸음의 출구 관문 이름이다.
  stop_marks  1.3절 멈춤 표지 표의 표지. 표 차례다.
  reads       1.4절 걸음마다 읽을 참고 문서 표의 행(Read: key, doc, section, when). key 는 1.1절 걸음 식별자나 1.3절 멈춤 표지,
              doc 은 SKILL.md 나 references/<이름>.md 다. read_ranges(key) 가 절 머리글을 찾아 줄 범위와 글자 수로 바꾼다(작업목록 33-21).
  cells       2.1절 칸 소유 표의 행(Cell). owner 는 「소유 걸음」 칸이 걸음 식별자이면 그 식별자이고 아니면 None 이다.
              owners 는 (걸음 식별자, 갈래) 짝의 튜플이다. 칸이 걸음 식별자 하나이면 ((그 식별자, None),)이고, 행의 갈래마다
              소유 걸음이 다른 칸(「`concepts`(대상 항목, 뺀 항목), `properties`(값 항목)」처럼 걸음 식별자 뒤 괄호에 쉼표로 이은
              갈래)이면 갈래마다 한 짝이며, 그 밖의 글이면 빈 튜플이다.
2.2절 절마다 채우는 단계 표는 자동 생성 구역의 원본이라 Contract 에 담지 않고 확인만 한다.

load 는 다음 가운데 하나라도 맞으면 TableMismatch 를 올린다. 문서를 읽지 못한다. 표 다섯(1.1·1.3·1.4·2.1·2.2절)의 절 제목이 하나씩 있지 않다. 1.4절 「걸음·멈춤」이 걸음 식별자나 멈춤 표지가 아니거나 문서·절·읽는 때 칸이 맞지 않다.
표 머리 칸(백틱을 걷은 글자)이 정한 것과 다르다. 머리 아래 구분 줄이 없다. 행의 칸 수가 머리와 다르다. 원문자가 ①~⑧ 밖이다.
걸음 식별자가 비었거나 겹친다. 「done[] 비움」이 「늘」·「아님」·「--new-round를 받을 때」 밖이다. 「출구 관문」이 「없음」이나
「stage_gate <그 행의 걸음 식별자>」가 아니다. 「경계 멈춤」이 「받음」·「받지 않음」 밖이다. 생성 걸음의 원문자가 ①~⑧
차례로 하나씩이 아니다. 「경계 멈춤」이 「받음」인 걸음이 첫 생성 걸음을 뺀 생성 걸음과 다르다. 멈춤 표지가 비었거나 겹친다.
「소유 걸음」 칸이 걸음 식별자 모양(영문 소문자와 밑줄)이거나 갈래마다 나눈 모양인데 1.1절 표에 없는 걸음을 적었다. 2.1절과
2.2절이 적은 절이 같은 차례로 같지 않다.

stop_if_broken(argv) 는 check_design_report.py·stage_gate.py·fix_plan.py·source_match.py 가 스크립트로 돌 때
check_design_report 를 불러오기 앞에서 부른다. 그 모듈은 불러올 때 멈춤 표지를 이 표에서 읽으므로, 표가 깨졌으면 그 앞에서
종료 3 SKILL_VERSION_MISMATCH 로 끝낸다(argv 에 --json 이 있으면 표준 출력에 멈춤 JSON 하나, 없으면 표준 오류 한 줄).

render 는 REGIONS 에 적은 자동 생성 구역마다 시작 표지 줄부터 끝 표지 줄까지를 단계 계약 표에서 다시 그려 쓴다. 구역은 정본
표의 앞 columns 칸을 옮긴 표다. 다만 이 문서 3절의 출구 관문 검사 목록 구역은 표가 아니라 scripts/stage_gate.py 의 검사
목록에서 그린다(stage_gate.py list --md 와 같은 글). --check 는 쓰지 않고 견주기만 하고, 다른 구역이 있으면 그 구역의 차이를
모두 낸다.
종료 코드: 0 모든 구역이 표와 같음(render 는 다른 구역을 다시 그린 뒤 0), 1 다른 구역이 있음(--check)이나 구역 표지를
찾지 못함, 2 인자 잘못, 3 단계 계약 표가 정한 것과 다름(SKILL_VERSION_MISMATCH)이나 처리하지 못한 예외, 4 쓰기 실패.
"""
import argparse
import collections
import difflib
import json
import os
import re
import sys

import definition_index as di

SKILL = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
DOC = os.path.join("references", "stage-contract.md")

MARKS = "①②③④⑤⑥⑦⑧"
ALWAYS, NEVER, ON_NEW_ROUND = "늘", "아님", "--new-round를 받을 때"  # 「done[] 비움」 칸 값
PAUSABLE, NOT_PAUSABLE = "받음", "받지 않음"  # 「경계 멈춤」 칸 값
NO_GATE, GATE = "없음", "stage_gate %s"  # 「출구 관문」 칸 값
STEP_KEY = re.compile(r"[a-z_]+")
SEPARATOR = re.compile(r":?-+:?")

Step = collections.namedtuple("Step", "mark key modes clear phrase reads writes gate pausable reread")
Boundary = collections.namedtuple("Boundary", "after next gate")
Cell = collections.namedtuple("Cell", "section column owner note owners")
SPLIT_OWNER = re.compile(r"([a-z_]+)\(([^()]*)\)")   # 갈래마다 나눈 소유 걸음 한 토막: 식별자(갈래, 갈래)
Read = collections.namedtuple("Read", "key doc section when")
Contract = collections.namedtuple("Contract", "steps boundaries stop_marks cells reads")

Table = collections.namedtuple("Table", "heading head")
STEPS = Table("### 1.1 걸음", ("원문자", "걸음 식별자", "쓰는 차수·모드", "done[] 비움", "문구", "읽는 것", "쓰는 것",
                              "단계 끝 검사", "단계 사이 멈춤", "이어 갈 때 다시 읽는 것"))
STOPS = Table("### 1.3 멈춤 표지", ("표지", "뜻"))
READS = Table("### 1.4 걸음마다 읽을 참고 문서", ("걸음·멈춤", "문서", "절", "읽는 때"))
WHOLE, HEAD_ONLY = "전체", "(하위 절 앞까지)"   # 1.4절 「절」 칸의 문서 전체와, 머리글 아래 첫 하위 머리글 앞까지
READ_DOC = re.compile(r"SKILL\.md|references/[a-z0-9-]+\.md")
HEADING = re.compile(r"^(#{1,6}) (.+?)\s*$")
CELLS = Table("### 2.1 칸마다 소유 걸음", ("절", "칸", "소유 걸음", "비고"))
SECTIONS = Table("### 2.2 절마다 채우는 단계", ("절", "설계 단계 판(⑥에서 보임)", "채우는 단계", "검증 뒤 판에서 하는 일"))

Region = collections.namedtuple("Region", "name doc table columns")
CHECKS = Region("단계 끝 검사 목록", DOC, None, None)   # 표가 아니라 stage_gate.py 의 검사 목록에서 그린다
REGIONS = (Region("진행 표지 표", os.path.join("references", "dialog-output.md"), STEPS, 5),
           Region("절별 채우는 단계 표", os.path.join("references", "design-report-format.md"), SECTIONS, 4),
           CHECKS)


class TableMismatch(Exception):
    """단계 계약 표가 이 스크립트가 정한 것과 다르다(스킬 문서와 스크립트의 판본이 맞지 않음)."""


class RegionMissing(Exception):
    """자동 생성 구역의 시작 표지나 끝 표지를 찾지 못했다."""


class WriteFail(Exception):
    """자동 생성 구역을 쓰지 못했다."""


def plain(cell):
    return cell.replace("`", "").strip()


def read_tables(path):
    """{Table: 행 목록}. 행은 칸 글자 튜플(백틱 그대로)이고 첫 행은 머리, 둘째 행은 구분 줄이다."""
    try:
        lines = di.read_text(path).splitlines()
    except di.ReadError as e:
        raise TableMismatch("단계 계약 표 문서를 읽지 못했다: %s" % e)
    tables = {}
    for table in (STEPS, STOPS, READS, CELLS, SECTIONS):
        title = table.heading.lstrip("# ")
        at = [i for i, ln in enumerate(lines) if ln.strip() == table.heading]
        if len(at) != 1:
            raise TableMismatch("단계 계약 표 문서에 「%s」 절이 %d개다. 하나여야 한다: %s" % (title, len(at), path))
        rows = []
        for ln in lines[at[0] + 1:]:
            if ln.startswith("#") or (rows and not ln.lstrip().startswith("|")):
                break
            if ln.lstrip().startswith("|"):
                rows.append(tuple(di.split_row(ln)))
        head = tuple(plain(c) for c in rows[0]) if rows else ("표 없음",)
        if head != table.head:
            raise TableMismatch("「%s」 표 머리 칸이 정한 것과 다르다: %s" % (title, " / ".join(head)))
        if len(rows) < 2 or not all(SEPARATOR.fullmatch(c) for c in rows[1]):
            raise TableMismatch("「%s」 표 머리 아래 구분 줄이 없다" % title)
        for cells in rows[1:]:
            if len(cells) != len(table.head):
                raise TableMismatch("「%s」 표 행의 칸 수가 머리와 다르다: %s" % (title, " / ".join(cells)))
        tables[table] = rows
    return tables


def read_steps(rows):
    steps, seen = [], set()
    for cells in rows[2:]:
        mark, key, modes, clear, phrase, reads, writes, gate, pause, reread = (plain(c) for c in cells)
        if len(mark) != 1 or mark not in MARKS:
            raise TableMismatch("걸음 표 원문자가 ①~⑧ 밖이다: %s" % mark)
        if not key or key in seen:
            raise TableMismatch("걸음 표 걸음 식별자가 비었거나 겹친다: %s" % (key or "빈칸"))
        if clear not in (ALWAYS, NEVER, ON_NEW_ROUND):
            raise TableMismatch("걸음 표 'done[] 비움' 칸 값이 정한 셋 밖이다: %s" % clear)
        if gate not in (NO_GATE, GATE % key):
            raise TableMismatch("걸음 표 '단계 끝 검사' 칸이 '%s'이나 '%s'가 아니다: %s" % (NO_GATE, GATE % key, gate))
        if pause not in (PAUSABLE, NOT_PAUSABLE):
            raise TableMismatch("걸음 표 '단계 사이 멈춤' 칸 값이 '%s'·'%s' 밖이다: %s" % (PAUSABLE, NOT_PAUSABLE, pause))
        seen.add(key)
        steps.append(Step(mark, key, modes, clear, phrase, reads, writes, None if gate == NO_GATE else gate,
                          pause == PAUSABLE, reread))
    return tuple(steps)


def read_boundaries(steps):
    """생성 걸음(출구 관문이 있는 걸음) 가운데 이웃한 두 걸음 사이의 경계."""
    made = [s for s in steps if s.gate]
    if "".join(s.mark for s in made) != MARKS:
        raise TableMismatch("단계 끝 검사가 있는 걸음(생성 걸음)의 원문자가 ①~⑧ 차례로 하나씩이 아니다: %s"
                            % " ".join("%s %s" % (s.mark, s.key) for s in made))
    after_first = {s.key for s in made[1:]}
    wrong = [s.key for s in steps if s.pausable != (s.key in after_first)]
    if wrong:
        raise TableMismatch("걸음 표 '단계 사이 멈춤' 칸이 경계와 맞지 않다. '%s'은 첫 생성 걸음을 뺀 생성 걸음에만 적는다: %s"
                            % (PAUSABLE, ", ".join(wrong)))
    return tuple(Boundary(a.key, b.key, a.gate) for a, b in zip(made, made[1:]))


def read_stop_marks(rows):
    marks = [plain(cells[0]) for cells in rows[2:]]
    if not all(marks) or len(set(marks)) != len(marks):
        raise TableMismatch("멈춤 표지 표의 표지가 비었거나 겹친다: %s" % " / ".join(marks))
    return tuple(marks)


def read_reads(rows, keys):
    """1.4절 행(Read). 「걸음·멈춤」은 1.1절 걸음 식별자나 1.3절 멈춤 표지, 「문서」는 SKILL.md 나 references/<이름>.md 다."""
    out = []
    for key, doc, section, when in ((plain(c) for c in row) for row in rows[2:]):
        if key not in keys:
            raise TableMismatch("읽을 참고 문서 표 '걸음·멈춤' 칸이 걸음 표의 걸음 식별자나 멈춤 표지가 아니다: %s" % key)
        if not READ_DOC.fullmatch(doc) or not section or not when:
            raise TableMismatch("읽을 참고 문서 표 행의 문서·절·읽는 때 칸이 맞지 않다: %s / %s / %s / %s" % (key, doc, section, when))
        out.append(Read(key, doc, section, when))
    return tuple(out)


def section_span(lines, section):
    """문서 줄 목록에서 1.4절 「절」 칸이 가리키는 (시작 줄, 끝 줄) 1부터 센 번호. 머리글 글자가 하나뿐이어야 한다.
    끝은 같거나 높은 단계의 다음 머리글 앞 줄이고, 「(하위 절 앞까지)」를 붙였으면 다음 머리글 앞 줄이다. 아니면 None."""
    if section == WHOLE:
        return 1, len(lines)
    head_only = section.endswith(HEAD_ONLY)
    title = plain(section[:-len(HEAD_ONLY)] if head_only else section)
    heads, fence = [], False
    for i, line in enumerate(lines):
        if line.startswith("```"):
            fence = not fence
        m = None if fence else HEADING.match(line)
        if m:
            heads.append((i, len(m.group(1)), plain(m.group(2))))
    hit = [k for k, (_, _, t) in enumerate(heads) if t == title]
    if len(hit) != 1:
        return None
    start, level, _ = heads[hit[0]]
    end = next((i for i, lv, _ in heads[hit[0] + 1:] if head_only or lv <= level), len(lines))
    return start + 1, end


def read_ranges(key, skill=SKILL, table=None):
    """걸음이나 멈춤 key 에서 읽을 범위. 행마다 {문서, 절, 읽는 때, 시작 줄, 끝 줄, 글자 수}이고 표 차례다. 문서가 없거나 절
    머리글을 하나로 찾지 못하면 TableMismatch(문서와 표의 판본이 맞지 않음)."""
    table = table or parse(os.path.join(skill, DOC))[0]
    out = []
    for r in table.reads:
        if r.key != key:
            continue
        path = os.path.join(skill, r.doc)
        try:
            lines = di.read_text(path).split("\n")
        except di.ReadError as e:
            raise TableMismatch("읽을 참고 문서 표의 문서를 읽지 못했다: %s" % e)
        got = section_span(lines, r.section)
        if got is None:
            raise TableMismatch("읽을 참고 문서 표의 절 머리글을 %s 에서 하나로 찾지 못했다: %s" % (r.doc, r.section))
        out.append({"문서": r.doc, "절": r.section, "읽는 때": r.when, "시작 줄": got[0], "끝 줄": got[1],
                    "글자 수": len("\n".join(lines[got[0] - 1:got[1]]))})
    return out


def read_owners(owner):
    """「소유 걸음」 칸 글의 (걸음 식별자, 갈래) 짝 튜플. 칸이 식별자 하나면 갈래는 None 이다."""
    if STEP_KEY.fullmatch(owner):
        return ((owner, None),)
    parts = owner.split("), ")
    found = [SPLIT_OWNER.fullmatch(p + ")" if i < len(parts) - 1 else p) for i, p in enumerate(parts)]
    if not found or not all(found):
        return ()
    return tuple((m.group(1), label.strip()) for m in found for label in m.group(2).split(","))


def read_cells(rows, keys):
    cells = []
    for section, column, owner, note in ((plain(c) for c in row) for row in rows[2:]):
        owners = read_owners(owner)
        if any(k not in keys for k, _ in owners):
            raise TableMismatch("칸 소유 표 '소유 걸음' 칸이 걸음 표에 없는 걸음이다: %s %s %s" % (section, column, owner))
        cells.append(Cell(section, column, owner if owner in keys else None, note, owners))
    return tuple(cells)


def section_of(cell):
    """절 칸의 절 이름. 번호로 시작하면 번호(「5.1 CQ-구조 연결표」 → 「5.1」, 「1. 개요」 → 「1」)이고 아니면 칸 글자다."""
    text = plain(cell)
    head = text.split(" ", 1)[0].rstrip(".")
    return head if head[:1].isdigit() else text


def check_sections(cells_rows, section_rows):
    owned = list(dict.fromkeys(section_of(c[0]) for c in cells_rows[2:]))
    filled = list(dict.fromkeys(section_of(c[0]) for c in section_rows[2:]))
    if owned != filled:
        raise TableMismatch("칸 소유 표와 절마다 채우는 단계 표의 절이 같은 차례로 같지 않다: %s ≠ %s"
                            % (" ".join(owned), " ".join(filled)))


def parse(path):
    """(Contract, 표 행 목록)."""
    tables = read_tables(path)
    steps = read_steps(tables[STEPS])
    marks = read_stop_marks(tables[STOPS])
    contract = Contract(steps, read_boundaries(steps), marks, read_cells(tables[CELLS], {s.key for s in steps}),
                        read_reads(tables[READS], {s.key for s in steps} | set(marks)))
    check_sections(tables[CELLS], tables[SECTIONS])
    return contract, tables


def load(path=None):
    return parse(path or os.path.join(SKILL, DOC))[0]


def stop_if_broken(argv):
    try:
        load()
    except TableMismatch as e:
        if "--json" in argv:
            print(json.dumps({"code": "SKILL_VERSION_MISMATCH", "message_ko": "단계 계약 표가 스크립트와 맞지 않아 멈췄다: %s" % e,
                              "model_hint": "스크립트를 고치지 말고 사용자에게 알린다", "detail": {"종료 코드": 3, "까닭": str(e)}},
                             ensure_ascii=False))
        else:
            print("SKILL_VERSION_MISMATCH %s" % e, file=sys.stderr)
        sys.exit(3)


def start_line(region):
    if region.table is None:
        return ("<!-- 자동 생성 구역 시작(%s). scripts/stage_gate.py 의 검사 목록에서 scripts/stage_contract.py render 가 "
                "그린다. 손으로 고치지 않는다 -->" % region.name)
    return ("<!-- 자동 생성 구역 시작(%s). references/stage-contract.md 의 「%s」 표에서 scripts/stage_contract.py render 가 "
            "그린다. 손으로 고치지 않는다 -->" % (region.name, region.table.heading.lstrip("# ")))


def end_line(region):
    return "<!-- 자동 생성 구역 끝(%s) -->" % region.name


def draw(region, rows):
    """구역의 줄 목록. 시작 표지 줄, 정본 표의 앞 columns 칸(검사 목록 구역은 stage_gate.py 의 목록 표), 끝 표지 줄이다."""
    if region.table is None:
        import stage_gate   # stage_gate 가 이 모듈을 부르므로 여기서 늦게 부른다
        return [start_line(region)] + stage_gate.list_lines() + [end_line(region)]
    body = []
    for i, cells in enumerate(rows):
        kept = cells[:region.columns]
        body.append("|%s|" % "|".join(kept) if i == 1 else "| %s |" % " | ".join(kept))
    return [start_line(region)] + body + [end_line(region)]


def span(lines, region):
    """구역의 (시작 줄, 끝 줄) 0부터 센 번호. 표지가 하나씩 차례대로 있지 않으면 RegionMissing."""
    head = start_line(region).split(".", 1)[0]
    starts = [i for i, ln in enumerate(lines) if ln.startswith(head)]
    ends = [i for i, ln in enumerate(lines) if ln == end_line(region)]
    if len(starts) != 1 or len(ends) != 1 or ends[0] < starts[0]:
        raise RegionMissing("%s 에서 「%s」 구역 표지를 찾지 못했다. 시작 표지 %d개, 끝 표지 %d개다. 표지 줄은 '%s'와 '%s'다"
                            % (region.doc, region.name, len(starts), len(ends), start_line(region), end_line(region)))
    return starts[0], ends[0]


def render(skill=SKILL, check=False, out=sys.stdout):
    """구역마다 단계 계약 표에서 다시 그려 견준다. check 가 거짓이면 다른 구역을 쓴다. 다른 구역 수를 돌려준다."""
    _, tables = parse(os.path.join(skill, DOC))
    differ = 0
    for region in REGIONS:
        path = os.path.join(skill, region.doc)
        lines = di.read_text(path).split("\n")
        start, end = span(lines, region)
        want, have = draw(region, tables.get(region.table)), lines[start:end + 1]
        if want == have:
            print("같음: %s 「%s」" % (region.doc, region.name), file=out)
            continue
        differ += 1
        if check:
            print("다름: %s 「%s」 구역이 단계 계약 표와 다르다. 'stage_contract.py render'로 다시 그린다" % (region.doc, region.name),
                  file=out)
            out.writelines(ln + "\n" for ln in difflib.unified_diff(have, want, "%s(지금)" % region.doc,
                                                                      "%s(단계 계약 표에서 그림)" % region.doc, lineterm=""))
            continue
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines[:start] + want + lines[end + 1:]))
        except OSError as e:
            raise WriteFail("%s 를 쓰지 못했다(%s)" % (path, e.strerror or e))
        print("다시 그림: %s 「%s」" % (region.doc, region.name), file=out)
    return differ


def main(argv):
    ap = argparse.ArgumentParser(prog="stage_contract.py", description="단계 계약 표에서 자동 생성 구역을 다시 그린다")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render", help="자동 생성 구역을 단계 계약 표에서 다시 그린다")
    r.add_argument("--check", action="store_true", help="쓰지 않고 견주기만 한다. 다르면 종료 코드 1")
    args = ap.parse_args(argv)
    try:
        differ = render(check=args.check)
    except TableMismatch as e:
        print("SKILL_VERSION_MISMATCH %s" % e, file=sys.stderr)
        return 3
    except RegionMissing as e:
        print(str(e), file=sys.stderr)
        return 1
    except di.ReadError as e:
        print("자동 생성 구역이 있는 문서를 읽지 못했다: %s" % e, file=sys.stderr)
        return 1
    except WriteFail as e:
        print(str(e), file=sys.stderr)
        return 4
    except Exception as e:  # 처리하지 못한 예외
        print("단계 계약 스크립트가 예상하지 못한 오류로 멈췄다(%s: %s)" % (type(e).__name__, e), file=sys.stderr)
        return 3
    return 1 if args.check and differ else 0


if __name__ == "__main__":
    sys.modules.setdefault("stage_contract", sys.modules[__name__])  # stage_gate 가 이 스크립트를 다시 불러 예외 클래스가 둘이 되지 않게 한다
    sys.exit(main(sys.argv[1:]))
