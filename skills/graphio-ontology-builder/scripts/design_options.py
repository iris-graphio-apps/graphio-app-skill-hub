#!/usr/bin/env python3
"""설계 옵션 둘(원천 참고 범위, 경로 홉 수 상한)의 값 표와 값 읽기·검사. 값마다 바뀌는 동작은 이 모듈의 SOURCE_USE 표
한 곳에 두고, 관문·원천 대조 검사·증분·수정 계획 스크립트가 이 표를 읽는다(결정 145).

    python3 design_options.py resolve --mode create [--source-use <1~4>] [--max-hops <1 이상 정수>]
                                      [--inputs <입력 목록 파일>] [--prev-design <설계 리포트>]
                                      [--requests <수정 요청서>] [--json]

    --mode create   처음 생성과 같은 작업 폴더의 승인된 재생성. 옵션을 받는다. --prev-design(앞 차수 설계 리포트)을
                    주고 옵션을 주지 않았으면 앞 차수 2절 값을 쓴다(출처 '앞 차수'). --requests(가장 높은 차수 수정 요청서)에
                    생성부터 다시 하기로 승인한 옵션 변경 요청이 있으면 그 값을 쓴다(출처 '요청 <ID>'). 그 옵션에 명령 인자나
                    입력 목록 파일 값을 주었으면, 그 값이 앞 차수 2절 값이나 요청 값과 같을 때만 요청 값을 쓰고 둘 다와
                    다르면 멈춘다(결정 247)
    --mode answers  --create --answers. 옵션을 받지 않는다. --prev-design 은 이어 가는 설계 리포트다. answers·apply·verify 는
                    준 옵션이 --prev-design 2절 값과 같으면 받고 다르면 OPTION_INPUT 이다(결정 196)
    --mode note     --note. 옵션을 받고, 받은 값은 옵션 변경 요청이 된다(detail 의 requested 와, 수정 요청서에 적을
                    출처·바꿀 내용·상태를 담은 requests). 값은 앞 차수 2절 값이다. 준 옵션이 모두 앞 값과 같으면
                    OPTION_INPUT 이고, 일부만 같으면 그 옵션은 requests 에 넣지 않고 same 에 적는다(결정 183)
    --mode apply    --apply. 옵션을 받지 않는다. 값은 계획서 기준 설계 리포트 2절 값이다
    --mode verify   --verify. 옵션을 받지 않는다. 값은 앞 차수 2절 값이다

종료 코드: 0 값을 정함, 2 OPTION_INPUT(잘못된 값, 모르는 칸, 두 곳에서 준 옵션, 옵션을 받지 않는 명령에 2절 값과 다른 옵션, 읽지 못한 입력),
3 처리하지 못한 예외, 4 표준 출력을 쓰지 못함.

--json 출력의 detail 에는 source_use·max_hops 와 출처(source_use_origin·max_hops_origin), 설계 리포트 2절에 적을 두
행의 글(rows)이 든다. note 모드에서 옵션을 주면 requested 에 바꿀 값이 든다.

모듈로 부르는 쪽
    import design_options as opt
    opt.SOURCE_USE[3].reads_source                 # 값 3은 ②~⑤에서 원천을 읽는다
    opt.read_options(rep)                          # 설계 리포트 2절 두 행. 읽지 못하면 OptionRowError
    opt.cq_hop_limit("3홉 미만")                   # 2. CQ 통과 조건 칸에 홉 수 조건이 없으면 None
"""
import argparse
import json
import os
import re
import sys
from collections import namedtuple

import definition_index as di
import design_report_index as dri

# ── 값 표(17 설계 문서 2.1절) ─────────────────────────────────────────────────
# reads_source: ②~⑤에서 원천 역할 문서를 배경 정보로 읽는다
# match_report: ⑧ 걸음 4 끝에서 원천 대조 보고서를 낸다
# asks_missing: 원천에 없는 요소를 ③~⑤ 끝 멈춤에서 묻는다
# link_key: 관계의 연결 속성. '업무 키'(같은 뜻의 업무 키), '원천 우선'(원천 연결 키가 있으면 그것), '원천 필수'
# redo_on_source_change: 생성 중 ⑥ 답 '나'로 원천 역할 문서가 바뀌면 다시 할 단계('없음' 또는 '②부터')
SourceUse = namedtuple("SourceUse", "value name reads_source match_report asks_missing link_key redo_on_source_change")
SOURCE_USE = {
    1: SourceUse(1, "쓰지 않음", False, False, False, "업무 키", "없음"),
    2: SourceUse(2, "대조만", False, True, False, "업무 키", "없음"),
    3: SourceUse(3, "참고", True, True, False, "원천 우선", "②부터"),
    4: SourceUse(4, "참고+원천 근거 필요", True, True, True, "원천 필수", "②부터"),
}
DEFAULT_SOURCE_USE = 3      # 결정 139(결정 기록 77번)
DEFAULT_MAX_HOPS = 3        # 결정 140
REGEN_VALUES = (3, 4)       # --note 의 원천 참고 범위 변경에서 바뀌기 전이나 뒤가 이 값이면 재생성 승인(결정 158)

SOURCE_ROW, HOPS_ROW = "원천 참고 범위", "경로 홉 수 상한"     # 설계 리포트 2절 행 이름
ORIGINS = ("기본값", "명령 인자", "inputs.json", "앞 차수", "① 정정")  # 2절 출처 닫힌 값. 그 밖에 '요청 <ID>'
REQUEST_ORIGIN = re.compile(r"요청 [1-9]\d*")
# ① 카드에 보일 출처 말(작업목록 47-5-3). 2절 값은 ORIGINS 그대로 두고 카드에서만 바꿔 그린다. 2절 풀이 줄이 이 대응을 적는다
ORIGIN_ON_CARD = {"기본값": "따로 정하지 않아 스킬이 정한 값", "명령 인자": "실행할 때 정한 값", "inputs.json": "입력 목록에 정한 값",
                  "앞 차수": "앞 차수에서 이어받은 값", "① 정정": "이 확인에서 바로잡은 값"}
VALUE_WITH_ORIGIN = re.compile(r"(.*)\(([^()]*)\)")
OPTION_KEYS = {"source_use": SOURCE_ROW, "max_hops": HOPS_ROW}   # inputs.json options 칸
OBJECT_FORM = {"source_use": "원천 참고 범위를", "max_hops": "경로 홉 수 상한을"}
CLI_NAMES = {"source_use": "--source-use", "max_hops": "--max-hops"}
MODES = {"create": True, "answers": False, "note": True, "apply": False, "verify": False}   # 옵션을 받는가
COMMANDS = {"create": "--create", "answers": "--create --answers", "note": "--note", "apply": "--apply",
            "verify": "--verify"}

# --note 의 옵션 변경 요청(출처 '옵션 변경', 결정 158). 바꿀 내용 칸은 '<행 이름> <앞 값> → <뒤 값>'이다
OPTION_SOURCE = "옵션 변경"
OPTION_CHANGE = re.compile(r"^(원천 참고 범위|경로 홉 수 상한) ([1-9]\d*) → ([1-9]\d*)$")
KEY_OF_ROW = {SOURCE_ROW: "source_use", HOPS_ROW: "max_hops"}


def card_text(value):
    """2절 옵션 행 값(`3 참고(기본값)`, `3홉(요청 2)`)을 ① 카드에 보일 글로. 괄호 안 출처만 바꾸고 모르는 글은 그대로 둔다."""
    m = VALUE_WITH_ORIGIN.fullmatch(value)
    if not m:
        return value
    origin = m.group(2)
    asked = "수정 %s로 정한 값" % origin if REQUEST_ORIGIN.fullmatch(origin) else origin
    return "%s(%s)" % (m.group(1), ORIGIN_ON_CARD.get(origin, asked))


def change_text(key, before, after):
    return "%s %d → %d" % (OPTION_KEYS[key], before, after)


def parse_change(text):
    """옵션 변경 요청의 바꿀 내용 → (key, 앞 값, 뒤 값). 형식이 아니거나 값이 범위 밖이면 None."""
    m = OPTION_CHANGE.match(dri.clean(text or ""))
    if not m:
        return None
    key, before, after = KEY_OF_ROW[m.group(1)], int(m.group(2)), int(m.group(3))
    if key == "source_use" and not (before in SOURCE_USE and after in SOURCE_USE):
        return None
    return key, before, after


def needs_regen(key, before, after):
    """원천 참고 범위 변경에서 바뀌기 전이나 뒤가 3·4이면 재생성 승인이 필요하다(결정 158)."""
    return key == "source_use" and (before in REGEN_VALUES or after in REGEN_VALUES)


def approved_option_changes(request_path):
    """수정 요청서에서 생성부터 다시 하기로 승인한 옵션 변경 요청의 {key: (값, 요청 ID)}. 같은 옵션이면 ID가 큰 요청을 쓴다."""
    import fix_plan as fp     # fix_plan 이 이 모듈을 간접으로 불러 쓰므로 여기서 읽는다
    try:
        with open(request_path, encoding="utf-8") as f:
            req = json.load(f)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise OptionInput("수정 요청서를 읽지 못했다: %s" % request_path, str(e))
    out = {}
    for r in sorted((r for r in req.get("requests") or [] if isinstance(r, dict)), key=lambda r: r.get("id") or 0):
        parsed = parse_change(r.get("change")) if r.get("source") == OPTION_SOURCE and fp.approved_regen(r) else None
        if parsed:
            out[parsed[0]] = (parsed[2], r["id"])
    return out


# 5.1절 홉 수 상한 칸의 출처와 CQ 통과 조건 읽기(결정 151)
HOP_FROM_CQ, HOP_FROM_OPTION = "CQ 조건", "옵션"
HOP_PICK_CQ, HOP_PICK_OPTION, HOP_PICK_DIRECT = "CQ 조건 따름", "옵션 따름", "직접 입력"   # ① 홉 수 항목의 고른 값(결정 275)
HOP_CONDITION = re.compile(r"(최대\s*)?([0-9]+)\s*홉\s*(미만|이하|이내|까지|이상|초과)?")
UPPER_BOUND = ("미만", "이하", "이내", "까지")   # 상한을 뜻하는 말이 붙은 글만 상한으로 읽는다(결정 217)
HOP_RANGE = re.compile(r"[0-9]+\s*[%s-]\s*([0-9]+)\s*홉" % dri.WAVES)   # '2~4홉'처럼 범위로 적은 글은 끝 값이 상한이다(결정 270)
# 결정 151·275, 결정 기록 154번 (2). 넷째 묶음은 ①을 거치지 않는 차수에서 「결정할 것」에 답한 수정 요청 ID. 0은 4절 조건이
# 「0홉 이내」·「1홉 미만」인 CQ의 '0홉(CQ 조건)' 칸에서만 받는다(결정 285). 앞머리 부정 미리 보기가 그 밖의 '0홉(…)'을 막는다
HOP_CELL = re.compile(r"^(?!0홉\((?!CQ 조건\)$))(0|[1-9]\d*)홉\((CQ 조건|옵션|(?:옵션 따름|직접 입력)\((?:12절 No\.([1-9]\d*)|"
                      r"요청 ([1-9]\d*))\))\)$")

EXIT_PASS, EXIT_INPUT, EXIT_SKILL, EXIT_ENV = 0, 2, 3, 4
STOP_CODE = {EXIT_INPUT: "OPTION_INPUT", EXIT_SKILL: "SKILL_UNEXPECTED", EXIT_ENV: "OUTPUT_WRITE_FAILED"}


class OptionInput(Exception):
    """옵션 입력 멈춤(OPTION_INPUT). message 는 사람용 한 줄이다."""

    def __init__(self, message, detail=""):
        super().__init__(message)
        self.message, self.detail = message, detail


class OptionRowError(Exception):
    """설계 리포트 2절 옵션 행이 없거나 형식이 맞지 않다. 관문은 이것을 빠짐·어긋남으로 센다."""

    def __init__(self, row, message, missing=False):
        super().__init__(message)
        self.row, self.message, self.missing = row, message, missing


Options = namedtuple("Options", "source_use source_origin max_hops hops_origin")


# ── 2절 행 글 ─────────────────────────────────────────────────────────────────

def source_text(value, origin):
    return "%d %s(%s)" % (value, SOURCE_USE[value].name, origin)


def hops_text(value, origin):
    return "%d홉(%s)" % (value, origin)


def rows_of(options):
    return {SOURCE_ROW: source_text(options.source_use, options.source_origin),
            HOPS_ROW: hops_text(options.max_hops, options.hops_origin)}


def _origin_ok(origin):
    return origin in ORIGINS or REQUEST_ORIGIN.fullmatch(origin) is not None


def _origins_text():
    return ", ".join("'%s'" % o for o in ORIGINS) + ", '요청 <ID>'"


def parse_source_row(text):
    """'3 참고(기본값)' → (3, '기본값'). 형식이 맞지 않으면 OptionRowError."""
    t = dri.clean(text).replace("`", "")
    m = re.fullmatch(r"([0-9]+) (.+)\((.+)\)", t)
    if not m or not m.group(1).isdigit() or int(m.group(1)) not in SOURCE_USE:
        raise OptionRowError(SOURCE_ROW, "값('%s')이 '<1~4> <이름>(<출처>)' 형식이 아니다" % t)
    value, name, origin = int(m.group(1)), m.group(2), m.group(3)
    if name != SOURCE_USE[value].name:
        raise OptionRowError(SOURCE_ROW, "값 %d의 이름은 '%s'인데 '%s'이다" % (value, SOURCE_USE[value].name, name))
    if not _origin_ok(origin):
        raise OptionRowError(SOURCE_ROW, "출처('%s')는 닫힌 값(%s) 가운데 하나가 아니다" % (origin, _origins_text()))
    return value, origin


def parse_hops_row(text):
    """'3홉(기본값)' → (3, '기본값'). 형식이 맞지 않으면 OptionRowError."""
    t = dri.clean(text).replace("`", "")
    m = re.fullmatch(r"([1-9][0-9]*)홉\((.+)\)", t)
    if not m:
        raise OptionRowError(HOPS_ROW, "값('%s')이 '<1 이상 정수>홉(<출처>)' 형식이 아니다" % t)
    if not _origin_ok(m.group(2)):
        raise OptionRowError(HOPS_ROW, "출처('%s')는 닫힌 값(%s) 가운데 하나가 아니다" % (m.group(2), _origins_text()))
    return int(m.group(1)), m.group(2)


def read_options(rep):
    """설계 리포트 2절 두 행을 Options 로. 행이 없으면 missing=True 인 OptionRowError, 형식이 틀리면 OptionRowError."""
    summary = rep.summary()
    cells = {}
    for row in (SOURCE_ROW, HOPS_ROW):
        cell = summary.get(row)
        if cell is None or dri.clean(cell) in ("", "-"):
            raise OptionRowError(row, "2절 설계 결과 요약 표에 '%s' 행이 없거나 비었다" % row, missing=True)
        cells[row] = cell
    value, origin = parse_source_row(cells[SOURCE_ROW])
    hops, hops_origin = parse_hops_row(cells[HOPS_ROW])
    return Options(value, origin, hops, hops_origin)


# ── CQ 홉 수 조건(결정 151) ───────────────────────────────────────────────────

def cq_hop_limit(condition):
    """4절 통과 조건 칸 글에서 홉 수 상한 조건을 읽는다. '<n>홉' 뒤에 '미만'이면 n-1, '이하'·'이내'·'까지'가 붙거나 앞에
    '최대'가 붙으면 n이고, '<m>~<n>홉'처럼 범위로 적었으면 n이다. '이상'·'초과'는 하한이라 읽지 않고(결정 191), 아무것도
    붙지 않은 '<n>홉'('관계(1홉)'처럼 경로 모양을 적은 글)도 상한으로 읽지 않는다(결정 217). 둘 이상이면 가장 작은 값. 상한
    조건이 없으면 None."""
    text = dri.clean(condition or "")
    found = [int(n) - (1 if word == "미만" else 0) for most, n, word in HOP_CONDITION.findall(text)
             if word in UPPER_BOUND or (most and not word)]
    found += [int(n) for n in HOP_RANGE.findall(text)]
    return min(found) if found else None


def applied_limit(condition, max_hops, pick=None):
    """그 CQ에 적용할 (상한, 출처). CQ 조건이 없으면 옵션 상한이다. CQ 조건이 있으면 그것이고, 그 질문의 칸을 정하는 답 pick
    (고른 값, 답 자리, 상한)이 '옵션 따름'이면 2절 값과 출처 '옵션 따름(<답 자리>)', '직접 입력'이면 그 상한과 출처
    '직접 입력(<답 자리>)'이다. 답 자리는 12절 ① 답이면 '12절 No.<n>', 수정 계획서 hop_pick 이면 '요청 <ID>'다(결정 275·285).
    ① '직접 입력' 답은 상한이 None 이다. 사람 글로 정한 5.1절 칸 값이라 부르는 쪽이 칸에서 읽는다."""
    n = cq_hop_limit(condition)
    if n is None:
        return max_hops, HOP_FROM_OPTION
    if pick is not None and pick[0] == HOP_PICK_OPTION:
        return max_hops, "%s(%s)" % (HOP_PICK_OPTION, pick[1])
    if pick is not None and pick[0] == HOP_PICK_DIRECT:
        return pick[2], "%s(%s)" % (HOP_PICK_DIRECT, pick[1])
    return n, HOP_FROM_CQ


def limit_cell(limit, origin):
    return "%d홉(%s)" % (limit, origin)


# ── resolve ───────────────────────────────────────────────────────────────────

def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _check_value(key, value):
    if key == "source_use":
        if not _is_int(value) or value not in SOURCE_USE:
            raise OptionInput("원천 참고 범위는 1~4 가운데 하나다: %s" % json.dumps(value, ensure_ascii=False))
    elif not _is_int(value) or value < 1:
        raise OptionInput("경로 홉 수 상한은 1 이상의 정수다: %s" % json.dumps(value, ensure_ascii=False))
    return value


def _cli_value(key, text):
    """명령 인자 글을 정수로. 숫자만 받는다(앞 0·부호·소수점은 받지 않는다)."""
    if text is None:
        return None
    if not re.fullmatch(r"[1-9][0-9]*|0", text):
        return _check_value(key, text)    # 정수가 아니므로 늘 OptionInput
    return _check_value(key, int(text))


def _inputs_options(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise OptionInput("입력 목록 파일을 읽지 못했다: %s" % path, str(e))
    if not isinstance(data, dict):
        raise OptionInput("입력 목록 파일 최상위가 객체가 아니다: %s" % path)
    if "options" not in data or data["options"] == {}:
        return {}
    opts = data["options"]
    if not isinstance(opts, dict):
        raise OptionInput("입력 목록 파일 'options' 칸은 source_use·max_hops 만 받는다: %s"
                          % json.dumps(opts, ensure_ascii=False))
    unknown = [k for k in opts if k not in OPTION_KEYS]
    if unknown:
        raise OptionInput("입력 목록 파일 'options' 칸은 source_use·max_hops 만 받는다: %s" % ", ".join(unknown))
    return {k: _check_value(k, v) for k, v in opts.items()}


def _prev_options(path):
    try:
        rep = dri.read_report(path)
    except di.ReadError as e:     # dri.ReportError 도 이 갈래다
        raise OptionInput("설계 리포트를 읽지 못했다: %s" % path, str(e))
    try:
        return read_options(rep)
    except OptionRowError as e:
        raise OptionInput("설계 리포트 2절 '%s' 행을 읽지 못했다: %s" % (e.row, e.message), path)


def _approved_given(key, request, given_cli, given_file, prev):
    """승인된 옵션 변경 요청이 있는 옵션 key 에 명령 인자나 입력 목록 파일 값도 주었으면, 그 값이 앞 차수 2절 값(넘어온 값)이나
    요청 값과 같은지 본다. 둘 다와 다르면 어느 값을 쓸지 정할 수 없으므로 멈춘다(결정 247)."""
    where, given = ("명령 인자로", given_cli[key]) if key in given_cli else ("입력 목록 파일 options 칸으로", given_file.get(key))
    before = None if prev is None else prev.source_use if key == "source_use" else prev.max_hops
    if given is None or given in (request[0], before):
        return
    raise OptionInput("%s 준 %s 값(%d)이 앞 차수 설계 리포트 2절 값(%s)과도, 생성부터 다시 하기로 승인한 요청 %d의 값(%d)과도 "
                      "다르다. 승인된 요청 값을 쓰려면 그 옵션을 빼거나 요청 값으로 주고, 다른 값으로 바꾸려면 --note 로 "
                      "요청한다" % (where, OPTION_KEYS[key], given, "없음" if before is None else before, request[1], request[0]))


def resolve(mode, cli, inputs_path=None, prev_path=None, requests_path=None):
    """(Options, requested). cli 는 {'source_use': 글|None, 'max_hops': 글|None}. requested 는 note 모드에서 받은 값."""
    given_cli = {k: _cli_value(k, v) for k, v in cli.items() if v is not None}
    given_file = _inputs_options(inputs_path) if inputs_path else {}
    both = [k for k in given_cli if k in given_file]
    if both:
        raise OptionInput("%s 명령 인자와 입력 목록 파일에 함께 주었다. 한 곳에서만 준다" % OBJECT_FORM[both[0]])
    if mode != "create" and not prev_path:
        raise OptionInput("%s 명령은 설계 리포트 2절 값을 이어받으므로 --prev-design 이 있어야 한다" % COMMANDS[mode])
    prev = _prev_options(prev_path) if prev_path else None
    if (given_cli or given_file) and not MODES[mode]:
        # 이어 가는 명령은 2절 값과 같은 옵션만 받는다. 앱이 첫 생성의 options 칸을 그대로 넘기기 때문이다(결정 196)
        for key, value in sorted({**given_file, **given_cli}.items()):
            before = prev.source_use if key == "source_use" else prev.max_hops
            if value != before:
                raise OptionInput("%s 명령은 설계 옵션을 받지 않는다. 이어받는 설계 리포트 2절 %s 값(%d)과 다른 값(%d)을 "
                                  "주었다. 바꾸려면 --note 로 요청한다" % (COMMANDS[mode], OPTION_KEYS[key], before, value))
    if mode != "create":
        requested = {k: v for d in (given_cli, given_file) for k, v in d.items()} if mode == "note" else {}
        return prev, requested
    picked = {}
    approved = approved_option_changes(requests_path) if requests_path else {}
    for key, default in (("source_use", DEFAULT_SOURCE_USE), ("max_hops", DEFAULT_MAX_HOPS)):
        if key in approved:
            picked[key] = (approved[key][0], "요청 %d" % approved[key][1])
            _approved_given(key, approved[key], given_cli, given_file, prev)
        elif key in given_cli:
            picked[key] = (given_cli[key], "명령 인자")
        elif key in given_file:
            picked[key] = (given_file[key], "inputs.json")
        elif prev is not None:
            picked[key] = ((prev.source_use, "앞 차수") if key == "source_use" else (prev.max_hops, "앞 차수"))
        else:
            picked[key] = (default, "기본값")
    return Options(picked["source_use"][0], picked["source_use"][1], picked["max_hops"][0], picked["max_hops"][1]), {}


def _write_json(body):
    try:
        json.dump(body, sys.stdout, ensure_ascii=False)
        print()
        sys.stdout.flush()
    except OSError as err:
        print("설계 옵션 결과를 내지 못했다: %s" % (err.strerror or err), file=sys.stderr)
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return EXIT_ENV
    return EXIT_PASS


def _out(args, code, message, detail, hint):
    if args.json:
        body = {"code": STOP_CODE.get(code), "passed": code == EXIT_PASS, "message_ko": message, "model_hint": hint,
                "detail": dict({"종료 코드": code, "모드": args.mode}, **detail)}
        if _write_json(body) == EXIT_ENV:
            return EXIT_ENV
    else:
        try:
            print(message, file=sys.stdout if code == EXIT_PASS else sys.stderr)
            for k, v in detail.items():
                print("%s: %s" % (k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)))
            sys.stdout.flush()
        except OSError:
            return EXIT_ENV
    return code


def main(args):
    if args.requests and args.mode != "create":
        raise OptionInput("--requests 는 같은 작업 폴더의 승인된 재생성(--mode create)에서만 받는다")
    opts, requested = resolve(args.mode, {"source_use": args.source_use, "max_hops": args.max_hops},
                              args.inputs, args.prev_design, args.requests)
    rows = rows_of(opts)
    detail = {"source_use": opts.source_use, "source_use_origin": opts.source_origin, "max_hops": opts.max_hops,
              "max_hops_origin": opts.hops_origin, "rows": rows,
              "source_use_rules": SOURCE_USE[opts.source_use]._asdict()}
    if args.mode == "note":
        detail["requested"] = requested
        now = {"source_use": opts.source_use, "max_hops": opts.max_hops}
        same = [k for k, v in requested.items() if v == now[k]]
        if requested and len(same) == len(requested):   # 준 옵션이 모두 앞 값과 같을 때만 멈춘다(결정 183)
            raise OptionInput("%s 값이 앞 차수 값과 같아 바꿀 것이 없다(%s)"
                              % ("·".join(OPTION_KEYS[k] for k in same), ", ".join("%s %d" % (CLI_NAMES[k], requested[k]) for k in same)))
        detail["same"] = [{"옵션": OPTION_KEYS[k], "값": requested[k]} for k in same]
        detail["requests"] = [{"source": OPTION_SOURCE, "change": change_text(k, now[k], v),
                               "status": "보류(재생성 승인 필요)" if needs_regen(k, now[k], v) else "일반"}
                              for k, v in requested.items() if k not in same]
    message = "설계 옵션: %s %s, %s %s" % (SOURCE_ROW, rows[SOURCE_ROW], HOPS_ROW, rows[HOPS_ROW])
    hint = ("설계 리포트 2절 '%s'·'%s' 행에 rows 의 글을 그대로 적는다" % (SOURCE_ROW, HOPS_ROW) if args.mode == "create"
            else "rows의 글을 출처째 2절에 그대로 적는다. '--apply'가 옵션 변경 요청을 반영하면 그 행만 '<뒤 값>(요청 <ID>)'로 "
                 "적는다")
    if requested:
        hint = "requests 의 행을 출처 '옵션 변경' 요청으로 수정 요청서에 적는다(fix_plan.py add). same 의 옵션은 앞 차수 값과 같아 요청을 만들지 않았다"
    return _out(args, EXIT_PASS, message, detail, hint)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="설계 옵션 값 읽기·검사")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve")
    r.add_argument("--mode", required=True, choices=tuple(MODES))
    r.add_argument("--source-use")
    r.add_argument("--max-hops")
    r.add_argument("--inputs")
    r.add_argument("--prev-design")
    r.add_argument("--requests")
    r.add_argument("--json", action="store_true")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    try:
        sys.exit(main(args))
    except OptionInput as e:
        sys.exit(_out(args, EXIT_INPUT, e.message, {"까닭": e.detail} if e.detail else {},
                      "옵션 값을 고쳐 다시 부른다. 산출물을 만들지 않는다"))
    except Exception as e:  # 처리하지 못한 예외
        sys.exit(_out(args, EXIT_SKILL, "설계 옵션을 정하지 못했다", {"까닭": repr(e)}, "스킬 쪽 실패로 알린다"))
