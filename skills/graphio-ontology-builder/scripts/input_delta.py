#!/usr/bin/env python3
"""⑥ 답 나(입력 문서 수정)에서 CQ 문서만 바뀐 경우 부합 조건의 스크립트 몫 11건 가운데 조건 15를 뺀 10건을 센다.
조건 15(설계 리포트 전체 정합)는 check_design_report.py --stage 설계가 센다.
규칙 번호를 내지 않는다. 걸리면 결과 보고 첫 줄 형식으로 걸린 조건과 까닭을 낸다.

    python3 input_delta.py snapshot <설계 리포트>
    python3 input_delta.py compare <설계 리포트> --map <바꿀 입력 대응표>
    python3 input_delta.py labels <설계 리포트>
    python3 input_delta.py pair <설계 리포트> --before <설계-리포트-증분앞.md>
    python3 input_delta.py check <설계 리포트> --before <설계-리포트-증분앞.md>

종료 코드: 0 통과, 1 조건에 걸림(①부터 다시), 2 입력 쪽 멈춤, 3 처리하지 못한 예외.
입력-사본/ 아래 출력 파일이나 설계 리포트, 증분 앞 사본, 표준 출력(--json)을 쓰지 못하면 4(멈춤 목록의 출력 쓰기 실패와
같은 뜻)다.

하위 명령과 부합 조건(조건 번호 뒤 괄호가 그 조건의 뜻이다)

    snapshot  ① 답 뒤 한 번. 설계 리포트 3절 입력마다 '경로 해시앞12자' 줄을 문서 정보 표 아래 입력 확인 값 묶음(HTML
              주석)에 직접 쓴다. CQ 문서만 입력-사본/<해시>-<파일 이름> 으로 복사하고 필수 CQ 기준을
              입력-사본/필수-CQ-기준.json 에 남긴다. 증분 반영 때는 조건 1~14를 지난 뒤 관문 1 앞에 다시 돌린다
    compare   조건 1(바뀐 입력이 CQ 문서뿐)·2(CQ 문서 짝이 정해짐). 입력을 같음·내용 바뀜·새 파일·뺌·경로만 바뀜으로
              가른다. 지나면 CQ 사본과 새 CQ 문서의 차이를 덩어리마다 입력-사본/CQ-차이.md 에 쓰고, 번호 형식 낱말과
              CQ 명세에 없는 옛 줄을 [표시] 줄로 미리 표시한다. 설계 리포트를 출력 폴더의 설계-리포트-증분앞.md(pair·
              check 의 --before)로 바이트 그대로 복사하고 detail 「증분 앞 사본」에 그 경로를 담는다(사람용 출력이면
              표준 오류에 한 줄). 바뀐 입력이 없으면 증분 반영을 하지 않으므로 복사하지 않는다
    labels    조건 3(꼬리표가 덩어리마다 하나). 입력-사본/CQ-차이-꼬리표.md 를 센다. 처음 걸리면 한 번 다시 붙이게 한다
    pair      조건 6(CQ 번호 안정). 증분 앞 사본의 CQ 명세와 지금 설계 리포트의 CQ 명세를 대조해(명세 비교)
              입력-사본/CQ-짝.json 에 쓴다
    check     조건 5(필수 CQ 기준 그대로)·8(새 답 요소 0건)·9(새 구조 0건)·10(필수 CQ 경로 있음)·11(필수 아닌 CQ
              경로 없음 사유). 모두 지나면 조건 14(근거 CQ 다시 셈)로 근거 CQ를 잃은 요소를 lost_basis 로 낸다

바꿀 입력 대응표(--map)는 JSON 객체다. 열쇠는 설계 리포트 3절 입력 No. 이고, 적지 않은 입력은 그대로 둔다.
답 데이터로 받은 답 나는 check_design_report.py --stage 멈춤 --answers 가 대조를 지난 뒤
이 형식(<이름>-입력대응-<stop>-<seq>.json)으로 써 준다.

    {"2": "<새 경로>"}                             그 입력의 새 경로(내용 바뀜·경로만 바뀜·교체)
    {"5": {"경로": "<새 경로>", "역할": "CQ"}}     3절에 없는 새 파일. 역할을 CQ 로 지정해야 CQ 문서로 본다
    {"1": {"뺌": "<옛 경로>"}}                     입력을 뺌. 옛 경로를 밝힌다

꼬리표 파일에는 덩어리마다 '덩어리 <번호>: 질문 행(<CQ 번호>)' 또는 '덩어리 <번호>: 질문 밖(<종류>)' 한 줄을 적고,
CQ-차이.md 의 [표시] 줄을 그대로 옮겨 둔다. 표시 줄을 지우면 조건 3에 걸린다.

--json 이면 표준 출력에 JSON 하나를 낸다. 칸은 code·passed·message_ko·model_hint·detail 과 하위 명령마다
inputs(snapshot)·kinds(compare)·lost_basis(check) 이다. code 는 멈춤 목록 1장 표의 코드 이름이고 통과하면 null 이다.
"""
import argparse
import difflib
import json
import os
import re
import shutil
import sys

import definition_index as di
import design_report_index as dri
import analyze_findings as af  # 미응답 사유 닫힌 값은 검증 분석 스크립트 한 곳

COPIES = "입력-사본"
BEFORE_FILE = "설계-리포트-증분앞.md"  # compare 가 남기는 증분 앞 사본. pair·check 의 --before 로 준다
DIFF_FILE, LABEL_FILE = "CQ-차이.md", "CQ-차이-꼬리표.md"
PAIR_FILE, BASIS_FILE = "CQ-짝.json", "필수-CQ-기준.json"
MATCH_FILE = "CQ-대응.json"       # compare 가 정한 CQ 문서 짝(옛 사본 → 새 경로). pair 가 읽는다
ATTEMPT_FILE = "꼬리표-시도.json"  # labels 시도 횟수. compare 가 새 차이를 쓸 때와 snapshot 때 지운다
CQ_ROLE = "CQ"
KINDS = ("같음", "내용 바뀜", "새 파일", "뺌", "경로만 바뀜")

EXIT_PASS, EXIT_BLOCKED, EXIT_INPUT, EXIT_SKILL, EXIT_ENV = 0, 1, 2, 3, 4
STOP_CODE = {EXIT_BLOCKED: "DELTA_CONDITION", EXIT_INPUT: "DELTA_INPUT", EXIT_SKILL: "SKILL_UNEXPECTED",
             EXIT_ENV: "OUTPUT_WRITE_FAILED"}
HINT = {EXIT_BLOCKED: "증분 반영을 하지 않는다. 입력 목록을 고쳐 ①부터 다시 한다",
        EXIT_INPUT: "증분 반영을 하지 않는다. 입력 목록을 고쳐 ①부터 다시 한다",
        EXIT_SKILL: "스크립트를 고치지 말고 사용자에게 알린다",
        EXIT_ENV: "출력 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 하위 명령을 다시 수행한다"}
NEXT = {"snapshot": "설계 리포트에 쓴 입력 확인 값 묶음은 고치거나 지우지 않고 다음 단계로 간다",
        "compare": "'CQ-차이.md'의 덩어리마다 꼬리표를 붙여 'CQ-차이-꼬리표.md'에 쓰고 'labels'를 수행한다",
        "labels": "증분 앞 사본('compare'가 남긴 '설계-리포트-증분앞.md')은 고치지 않고, 바뀐 CQ 문서대로 4절 CQ 명세 행을 "
                  "다시 적은 뒤 'pair'를 수행한다",
        "pair": "바뀐 CQ의 나머지 행을 다시 적은 뒤 'check'를 수행한다",
        "check": "'lost_basis' 요소를 ⑥ 개별 확인 항목으로 한 건씩 올리고(기본값 '지움') 설계 리포트를 고친 뒤 'snapshot'을 다시 "
                 "돌리고 관문 1을 수행한다"}

ARROW = re.compile(r"\s*(→|←)\(([^)]*)\)\s*")
SOURCE_LINE = re.compile(r"(?<![\d.])(\d+)\s*줄|:(\d+)(?!\d)")   # CQ 명세 출처 칸 위치의 줄 번호('12줄'·'파일:12')
NO_PATH = "경로 없음"
REASONS = tuple(r for r in af.CQ_REASONS if r != dri.NONE)   # 미응답 사유 닫힌 값('해당 없음' 뺌)


class InputStop(Exception):
    """입력 쪽 멈춤(종료 코드 2). message 는 사람용 문장이고 해시·경로는 detail 에만 둔다."""

    def __init__(self, message, detail=""):
        super().__init__(message)
        self.message, self.detail = message, detail


class OutputFail(Exception):
    """입력-사본/ 아래 출력 파일이나 설계 리포트 쓰기 실패(종료 코드 4)."""

    def __init__(self, message, detail=""):
        super().__init__(message)
        self.message, self.detail = message, detail


INPUT_ERRORS = (InputStop, di.ReadError, json.JSONDecodeError)


class Blocked:
    """부합 조건에 걸림(종료 코드 1). 결과 보고 첫 줄 형식으로 걸린 조건과 까닭을 낸다."""

    def __init__(self, no, meaning, why, retry=False):
        self.no, self.meaning, self.why, self.retry = no, meaning, why, retry

    def line(self):
        tail = "꼬리표를 덩어리마다 한 번 다시 붙인다" if self.retry else "①부터 다시 한다"
        return "부합 조건 %d(%s)에 걸렸다. %s. %s" % (self.no, self.meaning, self.why, tail)


def fail(no, meaning, why, retry=False):
    return Blocked(no, meaning, why, retry)


class Outcome:
    """하위 명령 한 번의 결과. lines 는 표준 출력 줄이고 첫 줄이 결과 보고 첫 줄이다."""

    def __init__(self, code, lines, data=None, message=None, hint=None, detail=None):
        self.code, self.lines, self.data = code, lines, data or {}
        self.message = message if message is not None else (lines[0] if lines else "")
        self.hint = hint
        self.detail = detail or {}  # --json 이면 detail 칸에 더하고, 사람용 출력이면 칸마다 표준 오류에 한 줄로 낸다


# ── 파일 ─────────────────────────────────────────────────────────────────────

def sha12(path):
    return dri.sha12_file(path)


def write_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
            f.write("\n")
    except OSError as e:
        raise OutputFail("입력 사본 폴더에 기록 파일을 쓰지 못했다", detail="%s: %s" % (path, e))


def write_text(path, text):
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError as e:
        raise OutputFail("입력 사본 폴더에 차이 파일을 쓰지 못했다", detail="%s: %s" % (path, e))


def read_json(path, what):
    """입력-사본/ 의 기록 파일을 읽는다. 없거나 JSON 이 아니면 입력 쪽 멈춤. what 은 '…을/를' 까지 적은 이름이다."""
    try:
        return json.loads(di.read_text(path))
    except di.ReadError as e:  # 읽기 오류 문장에는 경로가 이미 있음(경로 한 번)
        raise InputStop("%s 읽지 못했다" % what, detail=str(e))
    except ValueError as e:
        raise InputStop("%s 읽지 못했다" % what, detail="%s: %s" % (path, e))


def copies_of(rep):
    return os.path.join(rep.folder, COPIES)


def copy_path(rep, entry):
    """① 의 CQ 사본 경로. entry 는 (경로, 해시)."""
    path, h = entry
    return os.path.join(copies_of(rep), "%s-%s" % (h, os.path.basename(path)))


def reset_attempts(copies):  # 꼬리표 시도 횟수 파일을 지움
    try:
        os.remove(os.path.join(copies, ATTEMPT_FILE))
    except FileNotFoundError:
        pass
    except OSError as e:
        raise OutputFail("꼬리표 시도 기록을 지우지 못했다", detail=str(e))


def bump_attempt(rep):
    """꼬리표 시도 횟수를 하나 올려 돌려준다."""
    path = os.path.join(copies_of(rep), ATTEMPT_FILE)
    n = 0
    if os.path.exists(path):
        n = int(read_json(path, "꼬리표 시도 기록을").get("시도", 0))
    write_json(path, {"시도": n + 1})
    return n + 1


# ── 설계 리포트 읽기(증분 반영 몫) ────────────────────────────────────────────

class Item:
    """설계 리포트 3절 입력 하나. role 은 역할 칸(CQ 문서면 'CQ'), path 는 연 경로다."""

    def __init__(self, role, path):
        self.role, self.path = role, path


class Route:
    """5.1절 응답 경로. props 는 (개념, 속성), hops 는 (관계, 출발, 도착), concepts 는 거치는 개념이다."""

    def __init__(self):
        self.props, self.hops, self.concepts, self.hop_counts = set(), [], set(), []

    def elements(self):  # 개념 이름, (관계, 출발, 도착)
        return set(self.concepts) | set(self.hops)


def route(cell):
    """5.1절 응답 경로 칸을 읽는다. 경로가 여럿이면 백틱으로 가른 조각마다 읽어 합친다."""
    out = Route()
    text = cell or ""
    pieces = re.findall(r"`([^`]+)`", text) or [text]
    for piece in pieces:
        piece = dri.clean(piece)
        if not piece or piece.startswith(NO_PATH):
            continue
        parts = ARROW.split(piece)
        nodes, links = parts[0::3], list(zip(parts[1::3], parts[2::3]))
        names = []
        for node in nodes:
            concept, _, props = node.partition(" · ")
            concept = concept.strip()
            names.append(concept)
            out.concepts.add(concept)
            out.props |= {(concept, p) for p in dri.split_items(props) if not dri.is_none(p)}
        for k, (arrow, rel) in enumerate(links):
            a, b = names[k], names[k + 1]
            out.hops.append((rel.strip(), a, b) if arrow == "→" else (rel.strip(), b, a))
        out.hop_counts.append(len(links))
    return out


class DeltaReport(dri.Report):
    """증분 반영이 읽는 설계 리포트. 3절 입력, 5.1절 경로, 절별 열쇠 행을 더 읽는다."""
    rule, grades = None, {}

    def inputs(self):
        """3절 입력 [(입력 No., Item)]."""
        out = []
        for no, r in self.rows("3", "문서"):
            cell = dri.pick(r, "문서")
            quoted = re.findall(r"`([^`]+)`", cell)
            raw = quoted[0] if quoted else re.split(r",\s|\s\(", dri.clean(cell))[0]
            role = dri.clean(dri.pick(r, "역할"))
            if raw and not dri.is_none(raw):
                out.append((no, Item(CQ_ROLE if role.upper().startswith(CQ_ROLE) else role, self.resolve(raw))))
        return out

    def roles(self):
        return {no: item.role for no, item in self.inputs()}

    def required_cq_rule(self):
        """설계 리포트 4절 「필수 CQ 기준」 줄의 기준 표기(design_report_index.required_cq_basis). 읽지 못하면 None.
        snapshot 이 필수-CQ-기준.json 의 「기준」에 이 글자를 적는다."""
        basis = dri.required_cq_basis(self)
        return basis[0] if basis else None

    def cq_row(self, cq):
        return next((r for _, r in self.rows("5.1") if dri.cq_number(dri.pick(r, "CQ")) == cq), None)

    def paths(self, cqs):
        return [(c, route(dri.pick(self.cq_row(c), "응답 경로")) if self.cq_row(c) is not None else None)
                for c in cqs]

    def paths_all(self):
        return [(dri.cq_number(dri.pick(r, "CQ")), route(dri.pick(r, "응답 경로"))) for _, r in self.rows("5.1")
                if dri.cq_number(dri.pick(r, "CQ"))]

    def keyed_rows(self, sec):
        """절별 열쇠 행. 5.1 CQ 번호, 6.1 개념 이름, 7 (관계, 출발, 도착)."""
        out = []
        for _, r in self.rows(sec):
            if sec == "5.1":
                key = dri.cq_number(dri.pick(r, "CQ"))
            elif sec == "6.1":
                key = dri.clean(dri.pick(r, "개념"))
            elif sec == "7":
                key = (dri.clean(r.get("관계", "")), dri.clean(r.get("출발", "")), dri.clean(r.get("도착", "")))
            else:
                raise ValueError(sec)
            if key:
                out.append((key, r))
        return out

    def keyed_row(self, sec, key):
        return next((r for k, r in self.keyed_rows(sec) if k == key), None)

    def path_of(self, c):
        cell = dri.clean(dri.pick(self.cq_row(c) or {}, "응답 경로"))
        return NO_PATH if cell.startswith(NO_PATH) else cell

    def unanswered_reason(self, c):  # 5.1 행 '경로 없음(사유: …)' 의 사유
        cell = dri.clean(dri.pick(self.cq_row(c) or {}, "응답 경로"))
        return next((w for w in REASONS if w in cell), cell[len(NO_PATH):].strip("()（） :사유"))

    def is_required(self, c):
        """필수 CQ인가. 기준 등급 말을 모르면(기록 없음·전체 CQ·지난 판 기록) 모든 CQ를 필수로 본다(걸리면 ①부터 다시 하는
        쪽). 등급이 기준 등급 말 가운데 하나이거나 「확인 필요」인 CQ가 필수다(서식 「확인 필요」 단락)."""
        return self.rule is None or self.grades.get(c) in self.rule + (dri.spec_grade(dri.UNSURE),)


def read_report(path, what="설계 리포트를"):
    try:
        return dri.read_report(path, cls=DeltaReport)
    except dri.ReportError as e:
        raise InputStop("%s 읽지 못했다(%s)" % (what, e.problem), detail=str(e))


def old_inputs(rep):
    """{입력 No.: (경로, 해시)}. 경로는 3절, 해시는 입력 확인 값 묶음에서 문서 정보 표에 적힌 같은 파일을 찾아 읽는다."""
    rows = ("CQ 문서", "참고 문서", "스타일 가이드", "서식 가이드")
    written = {os.path.realpath(rep.resolve(p)): h for _, p, h in rep.input_hashes(rows) if h}
    out = {}
    for no, item in rep.inputs():
        h = written.get(os.path.realpath(item.path))
        if h is None:
            raise InputStop("입력 확인 값 묶음에 입력 해시가 없다", detail="입력 No.%s %s" % (no, item.path))
        out[no] = (item.path, h)
    return out


# ── snapshot ─────────────────────────────────────────────────────────────────

def snapshot(rep):
    if not rep.has_info_table():
        raise InputStop("설계 리포트에 문서 정보 표가 없다", detail=rep.path)
    copies = os.path.join(rep.folder, COPIES)
    try:
        os.makedirs(copies, exist_ok=True)
    except OSError as e:
        raise OutputFail("입력 사본 폴더를 만들지 못했다", detail=str(e))
    reset_attempts(copies)  # 꼬리표 시도 횟수 파일을 지움(재스냅숏)
    values = []
    for no, item in rep.inputs():  # 3절: 입력 No.·역할·경로
        if not os.path.exists(item.path):
            raise InputStop("입력 파일이 없다", detail="입력 No.%s %s" % (no, item.path))
        h = sha12(item.path)
        values.append((os.path.abspath(item.path), h))
        if item.role == CQ_ROLE:
            try:
                shutil.copyfile(item.path, os.path.join(copies, "%s-%s" % (h, os.path.basename(item.path))))
            except OSError as e:
                raise OutputFail("CQ 문서 사본을 쓰지 못했다", detail=str(e))
    write_json(os.path.join(copies, BASIS_FILE), {"기준": rep.required_cq_rule()})
    text = rep.with_input_values(values)  # open 이 파일을 비우므로 글자를 먼저 만든다
    try:
        with open(rep.path, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError as e:
        raise OutputFail("설계 리포트에 입력 확인 값을 쓰지 못했다", detail=str(e))
    message = "입력 %d건을 기록했다" % len(values)
    return Outcome(EXIT_PASS, [message], {"inputs": ["%s (%s)" % v for v in values]}, message=message)


# ── compare: 조건 1·2 ────────────────────────────────────────────────────────

class Mapping:
    """바꿀 입력 대응표. 열쇠는 3절 입력 No.(정수로 맞춤)다."""

    def __init__(self, data, rep):
        self.data = {int(k) if str(k).isdigit() else k: v for k, v in data.items()}
        self.rep = rep

    @classmethod
    def load(cls, path, rep):
        data = read_json(path, "바꿀 입력 대응표를")
        if not isinstance(data, dict):
            raise InputStop("바꿀 입력 대응표를 읽지 못했다", detail="%s: JSON 객체가 아니다" % path)
        return cls(data, rep)

    def path_of(self, no):
        e = self.data.get(no)
        p = e if isinstance(e, str) else (e.get("경로") if isinstance(e, dict) else None)
        return self.rep.resolve(p) if p else None

    def removed(self, no):
        e = self.data.get(no, "")
        return e is None or (isinstance(e, dict) and "뺌" in e)

    def designated_cq(self, no):
        e = self.data.get(no)
        return isinstance(e, dict) and (dri.clean(str(e.get("역할", ""))).upper() == CQ_ROLE or e.get("CQ") is True)

    def names_old(self, no):
        e = self.data.get(no)
        return isinstance(e, dict) and isinstance(e.get("뺌"), str) and bool(e["뺌"].strip())

    def new_numbers(self, old=()):
        return [no for no in self.data if no not in old and self.path_of(no)]

    def apply(self, old):
        """대응표를 적용한 {입력 No.: 경로}. 뺀 입력은 넣지 않는다."""
        new = {}
        for no, (path, _) in old.items():
            if self.removed(no):
                continue
            new[no] = self.path_of(no) or path
        new.update({no: self.path_of(no) for no in self.new_numbers(old)})
        return new


def classify(old, new):  # old: {입력 No.: (경로, 해시)}, new: 대응표를 적용한 {입력 No.: 경로}
    out = {}
    for no, (path, h) in old.items():
        if no not in new:
            out[no] = "뺌"
            continue
        if not os.path.exists(new[no]):
            raise InputStop("바꾼 입력 파일이 없다", detail="입력 No.%s %s" % (no, new[no]))
        h2 = sha12(new[no])
        same_path = os.path.realpath(new[no]) == os.path.realpath(path)
        out[no] = "같음" if (h2 == h and same_path) else ("경로만 바뀜" if h2 == h else "내용 바뀜")
    for no in new:
        if no not in old:
            if not os.path.exists(new[no]):
                raise InputStop("새 입력 파일이 없다", detail="입력 No.%s %s" % (no, new[no]))
            out[no] = "새 파일"
    return out


def merged_roles(rep, mapping):  # compare 안, cond1 앞
    roles = dict(rep.roles())  # 3절 입력 No. → 역할
    roles.update({no: CQ_ROLE for no in mapping.new_numbers(roles) if mapping.designated_cq(no)})
    return roles


def cond1(kinds, roles):
    bad = [no for no, k in sorted(kinds.items(), key=lambda x: str(x[0]))
           if k not in ("같음", "경로만 바뀜") and roles.get(no) != CQ_ROLE]
    if bad:
        return fail(1, "바뀐 입력이 CQ 문서뿐", "CQ 문서가 아닌 입력이 바뀌었다: 입력 No.%s" % ", ".join(map(str, bad)))
    return None


def cond2(kinds, roles, old, mapping, rep):
    for no, k in sorted(kinds.items(), key=lambda x: str(x[0])):
        if roles.get(no) != CQ_ROLE or k == "같음":
            continue
        if k == "새 파일" and not mapping.designated_cq(no):
            return fail(2, "CQ 문서 짝이 정해짐", "새 파일 입력 No.%s를 CQ 문서로 지정하지 않았다" % no)
        if k == "뺌" and not mapping.names_old(no):
            return fail(2, "CQ 문서 짝이 정해짐", "뺀 CQ 문서의 옛 경로를 밝히지 않았다: 입력 No.%s" % no)
        if k == "내용 바뀜":
            copy = copy_path(rep, old[no])
            if not os.path.exists(copy):
                raise InputStop("①의 CQ 사본이 없다", detail=copy)  # 종료 코드 2
            di.read_text(copy)  # UTF-8 이 아니면 ReadError, 종료 코드 2
    return None


def read_lines(path):
    return di.read_text(path).splitlines() if path else []


def cq_lines(rep, path):
    """옛 CQ 사본 path 의 {질문 줄 번호(1부터): CQ 번호}. rep(증분 앞 설계 리포트) 4절 CQ 명세 행 가운데 출처 칸이
    이 문서를 가리키는 행의 위치에서 읽는다. 사본 이름 앞의 '<해시>-' 는 떼고 문서 이름을 맞춘다. 그 행 가운데 출처
    위치가 줄 번호 형식이 아닌 행이 있으면 질문 줄을 알 수 없어 None 이다. path 가 없어도 None 이다."""
    if not path:
        return None
    name = re.sub(r"^[0-9a-f]{12}-", "", dri.nfc(os.path.basename(path)))
    out = {}
    for r in dri.read_cq_spec(rep):
        if dri.source_name(r.source, [name]) is None:
            continue
        m = SOURCE_LINE.search(r.source)
        if not m:
            return None
        out[int(m.group(1) or m.group(2))] = r.no
    return out


def number_words(body, own=None):
    """차이 줄의 번호 형식 낱말(Q3·CQ-01 같은 낱말). 표 행·글머리 줄 어디에 있든 줄 전체에서 찾는다.
    질문 행이면 문서가 그 행에 적은 CQ 번호(own)를 앞에 둔다. 숫자만 적은 번호는 own 으로만 표시된다."""
    return ([own] if own else []) + dri.CQ_ID.findall(dri.clean(body))


def diff_hunks(rep, no, old_path, new_path, start):
    """옛 사본과 새 CQ 문서의 차이 덩어리. [(덩어리 번호, 머리, 차이 줄, [표시])]. 새 CQ 문서는 질문 줄을 모르므로
    질문 표 밖 줄 표시는 옛 사본 쪽에만 둔다."""
    a, b = read_lines(old_path), read_lines(new_path)
    inside = cq_lines(rep, old_path)
    out, n, cur = [], start, None
    la = lb = 0
    for ln in difflib.unified_diff(a, b, lineterm="", n=1):
        if ln.startswith(("---", "+++")):
            continue
        m = re.match(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", ln)
        if m:
            n += 1
            la, lb = int(m.group(1)), int(m.group(2))
            cur = (n, "입력 No.%s 옛 %d줄 · 새 %d줄부터" % (no, la, lb), [], [])
            out.append(cur)
            continue
        cur[2].append(ln)
        sign, body = ln[:1], ln[1:]
        if sign == " ":
            la, lb = la + 1, lb + 1
            continue
        side, at = ("옛", la) if sign == "-" else ("새", lb)
        known = inside if side == "옛" else None
        cur[3].extend("[표시] 덩어리 %d 번호 형식 낱말 %s" % (n, w) for w in number_words(body, (known or {}).get(at)))
        if known is not None and at not in known and body.strip():
            cur[3].append("[표시] 덩어리 %d 질문 표 밖 줄 %s %d줄" % (n, side, at))
        if sign == "-":
            la += 1
        else:
            lb += 1
    return [(k, head, lines, list(dict.fromkeys(marks))) for k, head, lines, marks in out]


def write_diff(rep, kinds, roles, old, new):
    """CQ 문서 차이를 덩어리마다 CQ-차이.md 에 쓰고, CQ 문서 짝을 CQ-대응.json 에 남긴다. 덩어리 수를 돌려준다."""
    copies = copies_of(rep)
    pairs, hunks = [], []
    for no in sorted(kinds, key=str):
        if roles.get(no) != CQ_ROLE:
            continue
        k = kinds[no]
        old_copy = copy_path(rep, old[no]) if no in old else None
        new_path = new.get(no)
        pairs.append({"입력 No.": no, "옛 사본": old_copy, "새 경로": new_path, "갈래": k})
        if k in ("내용 바뀜", "새 파일", "뺌"):
            hunks += diff_hunks(rep, no, old_copy if k != "새 파일" else None, new_path if k != "뺌" else None,
                                len(hunks))
    text = ["# CQ 차이", "",
            "- 덩어리마다 꼬리표 한 줄을 `%s`에 적는다. '덩어리 <번호>: 질문 행(<CQ 번호>)' 또는 '덩어리 <번호>: 질문 밖(<종류>)'"
            % LABEL_FILE,
            "- [표시] 줄은 스크립트가 미리 표시한 번호 형식 낱말과 질문 표 밖 줄이다. 꼬리표 파일에 그대로 옮기고 지우지 않는다", ""]
    for n, head, lines, marks in hunks:
        text += ["## 덩어리 %d" % n, "", "- %s" % head, ""] + marks + ([""] if marks else []) + \
                ["```diff"] + lines + ["```", ""]
    try:
        os.makedirs(copies, exist_ok=True)
    except OSError as e:
        raise OutputFail("입력 사본 폴더를 만들지 못했다", detail=str(e))
    write_text(os.path.join(copies, DIFF_FILE), "\n".join(text))
    write_json(os.path.join(copies, MATCH_FILE), {"짝": pairs})
    reset_attempts(copies)
    return len(hunks)


def compare(rep, args):
    mapping = Mapping.load(args.map, rep)
    old = old_inputs(rep)
    kinds = classify(old, mapping.apply(old))
    if all(k == "같음" for k in kinds.values()):
        return Outcome(EXIT_PASS, ["바뀐 입력이 없다"], {"kinds": {}}, hint="⑥ 답을 다시 받는다")
    roles = merged_roles(rep, mapping)
    blocked = cond1(kinds, roles) or cond2(kinds, roles, old, mapping, rep)
    if blocked:
        return blocked
    new = mapping.apply(old)
    n = write_diff(rep, kinds, roles, old, new)
    changed = ["입력 No.%s(%s)" % (no, k) for no, k in sorted(kinds.items(), key=lambda x: str(x[0])) if k != "같음"]
    moved = [os.path.abspath(new[no]) for no, k in sorted(kinds.items(), key=lambda x: str(x[0])) if k == "경로만 바뀜"]
    first = "부합 조건 1·2를 지났다: %s. 차이 덩어리는 %d건이다" % (", ".join(changed), n)
    before = os.path.join(rep.folder, BEFORE_FILE)
    try:
        shutil.copyfile(rep.path, before)
    except OSError as e:
        raise OutputFail("증분 앞 사본을 쓰지 못했다", detail=str(e))
    return Outcome(EXIT_PASS, [first] + moved, {"kinds": {str(k): v for k, v in kinds.items()}, "paths": moved},
                   detail={"증분 앞 사본": before})


# ── labels: 조건 3 ───────────────────────────────────────────────────────────

LABEL = re.compile(r"^덩어리 (\d+): (질문 [행밖]\(.+\))\s*$")  # 질문 행(CQ 번호)·질문 밖(종류)


class Hunks:
    def __init__(self, numbers, marks):
        self.numbers, self.marks = numbers, marks


def read_hunks(rep):  # CQ-차이.md 의 덩어리 번호와 미리 표시
    text = di.read_text(os.path.join(copies_of(rep), DIFF_FILE))  # 없으면 ReadError, 종료 코드 2
    lines = text.splitlines()
    numbers = [int(m.group(1)) for ln in lines if (m := re.match(r"^## 덩어리 (\d+)\s*$", ln))]
    marks = [ln.strip() for ln in lines if ln.strip().startswith("[표시] ")]
    return Hunks(numbers, marks)


def label_path(rep):
    return os.path.join(copies_of(rep), LABEL_FILE)


def detail(missing, dup, lost):
    parts = []
    if missing:
        parts.append("꼬리표 없는 덩어리 %s" % ", ".join(map(str, missing)))
    if dup:
        parts.append("꼬리표가 둘 이상인 덩어리 %s" % ", ".join(map(str, sorted(dup))))
    if lost:
        parts.append("지운 [표시] 줄 %d건(%s)" % (len(lost), ", ".join("「%s」" % mark for mark in lost)))
    return " · ".join(parts)


def labels(rep):
    hunks = read_hunks(rep)                      # CQ-차이.md 의 덩어리 번호와 미리 표시
    text = di.read_text(label_path(rep))         # 꼬리표 파일이 없거나 UTF-8 이 아니면 ReadError, 종료 코드 2
    seen = {}
    for m in filter(None, (LABEL.match(ln.strip()) for ln in text.splitlines())):
        seen.setdefault(int(m.group(1)), []).append(m.group(2))
    missing = [n for n in hunks.numbers if n not in seen]
    dup = [n for n, v in seen.items() if len(v) > 1]
    lost = [mark for mark in hunks.marks if mark not in text]
    if missing or dup or lost:
        return fail(3, "꼬리표가 덩어리마다 하나", detail(missing, dup, lost), retry=bump_attempt(rep) == 1)
    return Outcome(EXIT_PASS, ["부합 조건 3을 지났다. 덩어리 %d건에 꼬리표가 하나씩 있다" % len(hunks.numbers)])


# ── pair: 조건 6 ─────────────────────────────────────────────────────────────

class CQ:
    """짝지을 CQ 명세 행: (출처, 번호, 질문 원문, 값 뜻·단위, 등급). 출처는 명세 출처 칸이 가리키는 CQ 문서의 3절
    입력 No. 다(찾지 못하면 None). 질문 원문은 clean 뒤 글자, 등급은 CQ 확인 값 셋째 토막과 같은 값이다."""

    def __init__(self, src, row):
        self.src, self.no, self.text = src, row.no, dri.clean(row.text)
        self.value, self.grade = row.value, dri.spec_grade(row.grade)

    def key(self):
        return self.no

    def as_dict(self):
        return {"출처": self.src, "번호": self.no, "질문": self.text, "값": self.value, "등급": self.grade}


def spec_cqs(report, matched=None):
    """report 4절 CQ 명세 행을 짝지을 CQ 행으로. 출처 칸의 문서 이름을 그 리포트 3절 CQ 입력의 파일 이름과 맞춰
    입력 No. 로 바꾼다. matched({파일 이름: 입력 No.})를 주면 그 이름도 맞추고, 같은 이름이 3절에도 있으면 3절을 쓴다."""
    nos = dict(matched or {})
    nos.update({dri.nfc(os.path.basename(item.path)): no for no, item in report.inputs() if item.role == CQ_ROLE})
    return [CQ(nos.get(dri.source_name(r.source, list(nos))), r) for r in dri.read_cq_spec(report)]


def matched_names(rep):
    """compare 가 CQ-대응.json 에 남긴 짝의 {새 경로 파일 이름: 입력 No.}. 앱이 바꾼 CQ 문서를 새 경로로 보내면
    3절 경로를 아직 고치지 않았어도 그 문서를 가리키는 명세 행의 출처를 입력 No. 로 바꾸게 한다. 파일이 없으면 빈 묶음."""
    path = os.path.join(copies_of(rep), MATCH_FILE)
    if not os.path.exists(path):
        return {}
    pairs = read_json(path, "CQ 문서 짝 기록을").get("짝", [])
    return {dri.nfc(os.path.basename(p["새 경로"])): p["입력 No."] for p in pairs if p.get("새 경로")}


def is_changed(old, new):  # 질문 원문·값 뜻·단위·등급 가운데 하나라도 다름
    return (old.text, old.value, old.grade) != (new.text, new.value, new.grade)


def pair_cqs(old_rows, new_rows, rep_folder):  # 행: (출처, 번호, 질문 원문, 값 뜻·단위, 등급)
    by_key = {(r.src, r.no): r for r in old_rows}
    pairs, added = [], []
    for r in new_rows:
        hit = by_key.get((r.src, r.no))
        (pairs.append((hit, r)) if hit else added.append(r))
    used = {id(p[0]) for p in pairs}
    removed = [r for r in old_rows if id(r) not in used]
    clash = {(r.src, r.no) for r in added} & {(r.src, r.no) for r in old_rows}
    if clash:
        return fail(6, "CQ 번호 안정", "더한 번호가 기존 번호와 겹친다: %s" % ", ".join("%s" % no for _, no in sorted(clash, key=str)))
    changed = [{"cq": n.key(), "갈래": "문장 바뀜" if o.text != n.text else "값 칸 바뀜" if o.value != n.value
                else "등급 바뀜"} for o, n in pairs if is_changed(o, n)]
    write_json(os.path.join(rep_folder, COPIES, PAIR_FILE),  # check 가 읽음
               {"pairs": [[o.as_dict(), n.as_dict()] for o, n in pairs], "added": [r.as_dict() for r in added],
                "removed": [r.as_dict() for r in removed], "changed": changed})
    return pairs, added, removed


def pair(rep, before):
    result = pair_cqs(spec_cqs(before), spec_cqs(rep, matched_names(rep)), rep.folder)
    if isinstance(result, Blocked):
        return result
    pairs, added, removed = result
    changed = sum(1 for o, n in pairs if is_changed(o, n))
    return Outcome(EXIT_PASS, ["부합 조건 6을 지났다: 짝 %d건(바뀜 %d건), 더함 %d건, 뺌 %d건"
                               % (len(pairs), changed, len(added), len(removed))])


# ── check: 조건 5·8·9·10·11, 그리고 14 ───────────────────────────────────────

class CQs:
    """pair 가 쓴 CQ-짝.json."""

    def __init__(self, data):
        self.data = data

    def new_rows(self):
        return [p[1] for p in self.data.get("pairs", [])] + self.data.get("added", [])

    def changed(self):  # 더함·문장 바뀜·값 칸 바뀜·등급 바뀜 CQ
        return list(dict.fromkeys([r["번호"] for r in self.data.get("added", [])] +
                                  [c["cq"] for c in self.data.get("changed", [])]))

    def grades(self):
        return {r["번호"]: r["등급"] for r in self.new_rows()}

    def grade_words(self):  # 새 CQ 문서가 매긴 등급 말
        return sorted({r["등급"] for r in self.new_rows() if r["등급"] != "-"})


def grade_name(rule):
    """기준 표기 글자에서 작은따옴표 안 등급 말 튜플(design_report_index.basis_grades). 등급 말이 없으면(전체 CQ·기록 없음·
    지난 판 기록) None."""
    return dri.basis_grades(rule) or None


def cond5(rep, before, cqs):
    """필수 CQ 기준이 그대로인가. snapshot 이 남긴 기준 표기의 등급 말(작은따옴표 안 말)이 모두 새 CQ 문서가
    매긴 등급 말에 있으면 지난다. 건수는 대조하지 않는다(CQ를 더하면 건수는 바뀜). 옛 CQ 사본과 새 CQ 문서의
    등급 말 묶음도 대조하지 않는다(낮은 등급 CQ를 더하거나 다른 CQ의 등급만 바뀌어도 기준 등급이 그대로면 지남).
    더 높은 등급 말이 새로 생긴 경우는 조건 4(질문 밖 변경)에 먼저 걸려 ①부터 다시 한다.
    기준이 기록되지 않았거나 등급 말이 없으면(전체 CQ) 대조하지 않는다."""
    rule = grade_name(read_json(os.path.join(rep.folder, COPIES, BASIS_FILE), "필수 CQ 기준 기록을").get("기준"))
    words = cqs.grade_words()  # 새 CQ 문서가 매긴 등급 말
    lost = [g for g in rule or () if g not in words]
    if lost:
        return "새 CQ 문서에 기준 등급(%s)이 없다" % ", ".join(lost)
    return None


VALUE_COLUMN = "사용 항목"   # 연결표(5.1절)에서 조건 8이 세는 칸


def value_names(row):
    """연결표(5.1절) 행 사용 항목 칸의 이름 집합. 빈 값·'해당 없음'은 뺀다."""
    return {x for x in dri.split_items(dri.pick(row or {}, VALUE_COLUMN)) if not dri.is_none(x)}


def require_value_column(rep, what):
    """연결표(5.1절)에 행이 있는데 사용 항목 칸이 없으면 입력 쪽 멈춤(종료 코드 2). 글은 read_report 가 ReportError(절·칸 없음)를
    바꾸는 것과 같고, detail 에 그 파일 경로가 든다. 칸이 없는 표를 빈 이름 집합으로 세면 조건 8이 늘 지나기 때문이다."""
    if rep.rows("5.1") and not rep.rows("5.1", VALUE_COLUMN):
        e = dri.ReportError(rep.path, dri.NO_PART, "5.1절 CQ-구조 연결표의 '%s' 칸" % VALUE_COLUMN)
        raise InputStop("%s 읽지 못했다(%s)" % (what, e.problem), detail=str(e))


def cond8(rep, before, cqs):
    """연결표(5.1절) 사용 항목 칸으로 센다. 바뀌지 않은 CQ 행의 사용 항목 이름 집합이 증분 앞 사본과 같고, 바뀐 CQ의
    사용 항목 이름이 증분 앞 사본 연결표의 사용 항목·사용 속성 이름 안에 있으면 지난다."""
    require_value_column(before, "증분 앞 사본을")
    require_value_column(rep, "설계 리포트를")
    changed, old = cqs.changed(), dict(before.keyed_rows("5.1"))
    known = {n for r in old.values() for n in value_names(r)}
    known |= {n for pair in before.names("5.1", "사용 속성") for n in pair}
    for cq, row in rep.keyed_rows("5.1"):
        names = value_names(row)
        if cq in changed:
            bad = bool(names - known)
        else:
            bad = names != value_names(old.get(cq))
        if bad:
            return "%s 사용 항목에 기존에 없는 답 요소" % cq
    return None


def cond9(rep, before, cqs):
    props = before.names("5.1", "사용 속성").union(before.names("6.3", "속성"))
    rels = set(before.rel_keys("7"))  # (관계, 출발, 도착)
    for cq, path in rep.paths(cqs.changed()):  # 5.1 경로: 사용 속성과 홉 (관계, 출발, 도착)
        if path is None:
            return "%s의 5.1절 행이 없다" % cq
        if [p for p in path.props if p not in props]:
            return "%s 경로에 기존에 없는 속성" % cq
        if [h for h in path.hops if h not in rels]:
            return "%s 경로의 홉이 7절 관계와 다르다" % cq
        written = dri.first_int(dri.pick(rep.cq_row(cq), "홉 수"))
        if written is not None and path.hop_counts and written != max(path.hop_counts):
            return "%s 홉 수 칸이 응답 경로의 홉 수와 다르다" % cq
    for sec in ("6.1", "6.3", "7", "9.1", "9.2"):
        if rep.section_text(sec) != before.section_text(sec):
            return "%s절이 증분 앞 사본과 다르다" % sec
    if [k for k, r in rep.keyed_rows("5.1") if k not in cqs.changed() and r != before.keyed_row("5.1", k)]:
        return "바뀌지 않은 CQ의 5.1 행이 바뀌었다"
    return None


def cond10(rep, before, cqs):
    bad = [c for c in cqs.changed() if rep.is_required(c) and rep.path_of(c) == NO_PATH]
    return ("필수 CQ %s가 '경로 없음'이다" % ", ".join(bad)) if bad else None


def cond11(rep, before, cqs):
    for c in cqs.changed():
        if rep.is_required(c) or rep.path_of(c) != NO_PATH:
            continue
        reason = rep.unanswered_reason(c)  # 5.1 행 사유
        if reason not in ("규격 제약",):
            return "%s 경로 없음 사유(%s)가 '규격 제약'이 아니다" % (c, reason)
    return None


def cond14(rep):
    basis = {}
    for cq, path in rep.paths_all():
        for key in path.elements():  # 개념 이름, (관계, 출발, 도착)
            basis.setdefault(key, set()).add(cq)
    lost = []
    for sec in ("6.1", "7"):
        for key, row in rep.keyed_rows(sec):
            again = basis.get(key, set())
            written = dri.cq_set(dri.pick(row, "근거 CQ"))
            if written != again:
                lost.append({"절": sec, "대상 키": dri.key_text(("관계",) + key) if sec == "7" else key,
                             "적힌 값": sorted(written), "다시 셈": sorted(again)})
    return lost


CONDITIONS = ((5, "필수 CQ 기준 그대로", cond5), (8, "새 답 요소 0건", cond8), (9, "새 구조 0건", cond9),
              (10, "필수 CQ 경로 있음", cond10), (11, "필수 아닌 CQ 경로 없음 사유", cond11))


def check(rep, before, cqs):
    rep.grades = cqs.grades()
    rep.rule = grade_name(read_json(os.path.join(rep.folder, COPIES, BASIS_FILE), "필수 CQ 기준 기록을").get("기준"))
    for no, meaning, fn in CONDITIONS:
        why = fn(rep, before, cqs)
        if why:
            return fail(no, meaning, why)
    lost = cond14(rep)
    return Outcome(EXIT_PASS, [json.dumps({"passed": True, "lost_basis": lost}, ensure_ascii=False)],
                   {"lost_basis": lost}, message="부합 조건 5·8·9·10·11을 지났다. 근거 CQ를 잃은 요소는 %d건이다" % len(lost))


# ── 실행 ─────────────────────────────────────────────────────────────────────

def parse_args():
    ap = argparse.ArgumentParser(
        description="⑥에서 CQ 문서만 바뀐 경우 증분 반영 부합 조건의 스크립트 몫을 센다. 규칙 번호를 내지 않는다.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    helps = {"snapshot": "① 답 뒤 입력 확인 값 묶음을 설계 리포트에 쓰고 CQ 문서 사본을 남긴다",
             "compare": "부합 조건 1·2: 바뀐 입력 가르기와 CQ 문서 짝",
             "labels": "부합 조건 3: 차이 덩어리마다 꼬리표 하나",
             "pair": "부합 조건 6: CQ 명세 짝짓기와 번호 안정",
             "check": "부합 조건 5·8·9·10·11과 14"}
    for name in ("snapshot", "compare", "labels", "pair", "check"):
        sp = sub.add_parser(name, help=helps[name]); sp.add_argument("report", help="설계 리포트")
        sp.add_argument("--json", action="store_true", help="표준 출력에 JSON 하나를 낸다")
        if name == "compare":
            sp.add_argument("--map", required=True, metavar="파일", help="바꿀 입력 대응표(JSON). 3절 입력 No. → 새 경로")
        if name in ("pair", "check"):
            sp.add_argument("--before", required=True, metavar="파일", help="증분 앞 사본(설계-리포트-증분앞.md)")
    return ap.parse_args()


def main(args):
    rep = read_report(args.report)
    if args.cmd == "snapshot":
        return snapshot(rep)
    if args.cmd == "compare":
        return compare(rep, args)
    if args.cmd == "labels":
        return labels(rep)
    before = read_report(args.before, "증분 앞 사본을")
    if args.cmd == "pair":
        return pair(rep, before)
    cqs = CQs(read_json(os.path.join(copies_of(rep), PAIR_FILE), "CQ 짝 기록을"))  # 없으면 종료 코드 2
    return check(rep, before, cqs)


def emit(args, out):
    if isinstance(out, Blocked):
        code, lines, data = EXIT_BLOCKED, [out.line()], {}
        message, hint = lines[0], ("꼬리표를 덩어리마다 하나씩 다시 붙이고 'labels'를 한 번 더 수행한다" if out.retry
                                   else HINT[EXIT_BLOCKED])
    else:
        code, lines, data, message = out.code, out.lines, out.data, out.message
        hint = out.hint or NEXT[args.cmd]
    extra = out.detail if isinstance(out, Outcome) else {}
    if args.json:
        body = {"code": STOP_CODE.get(code), "passed": code == EXIT_PASS, "message_ko": message, "model_hint": hint,
                "detail": {"종료 코드": code, "하위 명령": args.cmd, **extra}}
        body.update(data)
        if not write_stdout_json(body):
            return EXIT_ENV
    else:
        print("\n".join(lines))
        sys.stdout.flush()
        for name, value in extra.items():  # 표준 출력 첫 줄은 결과 보고 첫 줄이라 덧붙이는 줄은 표준 오류로 낸다
            print("%s: %s" % (name, value), file=sys.stderr)
    return code


def write_stdout_json(body):
    """표준 출력에 JSON 하나를 쓴다. 읽는 쪽이 먼저 닫힌 파이프 같은 쓰기 실패면 표준 오류 한 줄을 내고 False.
    표준 출력을 os.devnull 로 돌려 해석기가 끝날 때 버퍼를 다시 비우다 실패하지 않게 한다."""
    try:
        json.dump(body, sys.stdout, ensure_ascii=False)
        print()
        sys.stdout.flush()
    except OSError as err:  # 읽는 쪽이 먼저 닫힌 파이프 → 종료 코드 4
        print("증분 반영 결과를 내지 못했다: %s" % (err.strerror or err), file=sys.stderr)
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return False
    return True


def fail_out(args, code, message, detail):
    if getattr(args, "json", False):
        body = {"code": STOP_CODE[code], "passed": False, "message_ko": message, "model_hint": HINT[code],
                "detail": {"종료 코드": code, "하위 명령": getattr(args, "cmd", None), "까닭": detail}}
        if not write_stdout_json(body):
            return EXIT_ENV
    else:
        print(message, file=sys.stderr)
    return code


if __name__ == "__main__":
    args = parse_args()
    try:
        sys.exit(emit(args, main(args)))
    except INPUT_ERRORS as e:  # 입력 쪽 멈춤. 해시·경로는 detail 에만
        if isinstance(e, InputStop):
            msg = e.message
        elif isinstance(e, di.ReadError):
            msg = "입력 사본이나 기록 파일을 읽지 못했다(%s)" % e.problem
        else:
            msg = "입력 사본이나 기록 파일을 읽지 못했다"
        sys.exit(fail_out(args, EXIT_INPUT, msg, getattr(e, "detail", "") or str(e)))
    except OutputFail as e:  # 출력 파일 쓰기 실패
        sys.exit(fail_out(args, EXIT_ENV, e.message, e.detail))
    except Exception as e:  # 처리하지 못한 예외
        sys.exit(fail_out(args, EXIT_SKILL, "증분 반영 셈이 끝나지 못했다", repr(e)))
