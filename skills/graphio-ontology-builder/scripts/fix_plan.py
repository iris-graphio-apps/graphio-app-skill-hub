#!/usr/bin/env python3
"""수정 요청서·수정 계획서 JSON 을 쓰고 검사하고 옮기는 스크립트. 두 문서의 보기와 설계 리포트 12절 표도 이 스크립트가 그린다.

두 문서의 원본은 작업 폴더의 JSON(<이름>-온톨로지-수정-요청-<N>차.json, <이름>-온톨로지-수정-계획-<N>차.json)이고, 보기는 같은
이름의 .md 다. 보기 첫 줄은 '# <문서 이름>', 둘째 줄은 '<!-- 보기: <JSON 파일 이름> <JSON 파일 해시 앞 12자> -->' 이며 같은 JSON
에서 늘 같은 바이트로 그린다. 모델은 보기를 손으로 쓰지 않는다.

    python3 fix_plan.py add <요청서 JSON> --rows <행 JSON 파일> [--analysis <검증 분석 결과>] [--json]
    python3 fix_plan.py log <설계 리포트> [--json]
    python3 fix_plan.py record <계획서> [--json]
    python3 fix_plan.py check <계획서> [--json]
    python3 fix_plan.py carry <계획서> --to <요청서 N+1차> --analysis <검증 분석 결과 N+1차> [--no-apply] [--json]
    python3 fix_plan.py resolve <요청서 JSON> --id <ID> --design-report <설계 리포트> [--accept | --reject [--reason-file <파일>]]
                                [--extra <경로> ...] [--json]
    python3 fix_plan.py drop <요청서 JSON> --id <ID> [--json]
    python3 fix_plan.py regen <작업 폴더> [--start] [--json]
    python3 fix_plan.py view <JSON> [--json]

명령
    add      행 JSON 파일(요청 행 객체의 목록, id 칸 없음)의 행마다 요청 ID 를 작업 폴더 안에서 차수를 넘어 이어 매겨 요청서에
             더한다. 요청서가 없으면 assets/fix-request-skeleton.json 으로 새로 만든다. 행의 글 칸에서 개인정보 패턴에 걸린 부분은
             '[개인정보 가림: <패턴 이름>]'으로 바꾸어 적는다. 수정 단계 요청(stop 이 null)의 기준 차수마다 그 차수 설계 리포트
             해시를 basis_sha12 에 채우고(이미 적힌 값은 그대로 둔다) 요청서 보기를 그린다. detail 「매긴 ID」·「기준이 다른 행」·
             「가린 개인정보」를 낸다
    log      설계 리포트 12절 표 몸통만 요청서와 계획서에서 다시 그린다. 표 머리글, 12절의 다른 글, 다른 절은 바이트 그대로 둔다.
             설계 리포트 차수가 E 이면 생성 시작 차수 G 는 생성 중 요청(stop 이 있는 요청)의 basis 가운데 E 이하에서 가장 큰 값이고
             없으면 1 이다. 첫째 몫은 basis 가 G 인 s3·s4·s5·s6 요청 가운데 출처가 '멈춤 질문'이 아닌 것을 요청 ID 차례로, 둘째 몫은 G 이상
             E 미만의 차수 k 마다 계획서 k차의 '가능' 행 가운데 설계 리포트 자리가 '해당 없음'이 아닌 것을 계획 No. 차례로 그린다.
             k 가 E-1 보다 작으면 요청서 k+1차 applied[] 에 plan_edition k 로 적힌 계획 No. 의 행만 그리고, 요청서 k+1차가 없으면
             그 차수는 그리지 않는다(검증만 모드가 차수를 올리면 반영하지 않은 계획서가 남는다). ① 답과 「질문」은 그리지 않는다
    record   요청서와 계획서를 검사하고(계획서 칸, 13.6절 조건 1~11, 계획서 base 와 기준 산출물·설계 리포트 입력의 대조, 보류
             요청의 보류 이유, '보류(문서 보강 필요)'의 입력 묶음, '삭제' 요청의 삭제 기록) 계획 기준 확인 값을 쓰고 두 보기를
             그린다. 요청서의 plan 이 비었으면 이 계획서로, '보류(문서 보강 필요)'의 hold_input_paths·hold_input_sha12 가
             비었으면 보류 때 입력 묶음의 경로와 해시로 채운다. 막는 행('결정 필요'·'수정 불가' 행과 승인된 재생성 요청)이
             있어도 기록하고 detail 「막는 행」에 낸다. 다시 돌려도 파일 바이트가 같다
    check    --apply 시작 검사. 파일을 쓰지 않는다
    carry    --apply 차례 6. 계획서 N차를 받아 보류 요청과 '다음 차수로 미룸' 행의 요청을 상태째 ID 그대로 요청서 N+1차로
             옮기고, '가능' 행이 맡은 요청을 요청서 N+1차 applied[] 에, '가능' 행을 계획서 N+1차 past_plans[] 에 '반영'으로
             적는다. --no-apply 면(검증만 모드나 재생성이 올린 차수) 계획서가 아니라 요청서 N차를 받아 옮기기만 하고 반영 기록과
             계획서 N+1차는 쓰지 않는다. 계획서 N차가 없으면 앞 차수의 미룸 요청 가운데 요청서 N차에 '일반'으로 남은 요청을
             미룸 요청으로 본다. N차 파일은 고치지 않는다. 옮길 것도 반영한 것도 없으면 파일을 만들지 않는다. 다시 돌려도 요청과
             기록이 늘지 않는다
    resolve  해결 표기. '보류(문서 보강 필요)'는 hold_input_paths 와 --extra 의 입력 묶음 해시가 보류 때와 다를 때만 '일반'으로
             바꾸고 '입력 바뀜'을 남긴다. 보류 때 입력 묶음이 없으면(record 전) RESOLVE_REFUSED, --extra 파일이 없으면 PLAN_INPUT 이다. '보류(어긋남 승인 필요)'는 --accept 면 '승인', --reject 면 '거절'과 이유를 남기고
             '일반'으로 바꾼다. '보류(재생성 승인 필요)'는 --accept 면 상태를 그대로 두고 '승인'을 남기며, --reject 면 '거절'을
             남기고 '일반'으로 바꾼다. 해결 기록에는 그때의 보류 이유·해결 제안과 두 글에 나온 계획 No.를 함께 남긴다. 그 밖은
             RESOLVE_REFUSED 다. --reason-file 글은 개인정보 패턴을 가린 뒤 그대로 남긴다
    drop     삭제 표기. 보류 세 상태의 요청만 '삭제'로 바꾸고 삭제 기록(보류 이유·해결 제안 포함)을 남긴다. 그 밖은 DROP_REFUSED 다
    regen    승인된 재생성 요청(상태 '보류(재생성 승인 필요)'이고 resolutions 마지막 행이 '승인')이 작업 폴더에서 가장 높은 차수 N
             의 요청서에 있는지 알린다. --start 면 요청서 N+1차를 쓴다. 재생성 요청은 applied[] 에 계획 No. '재생성'으로 남기고,
             반영되지 않은 '일반' 요청과 보류 요청은 상태째 ID 그대로 옮긴다. '삭제' 요청과 생성 중 요청은 옮기지 않는다.
             승인된 재생성 요청이 없으면 detail 「보관할 파일」에 작업 폴더 바로 아래의 <이름>-온톨로지-·-이름-대응표-·
             -실행결과-·-멈춤- 파일(덮어쓰기 확인 멈춤의 -멈춤-overwrite- 파일은 뺀다)을 내고, 그 목록이 있으면 「덮어쓰기 확인」이
             참이다(결정 232). 이름은 설계 리포트에서, 없으면 남은 산출물 이름 머리에서 읽는다
    view     JSON 하나의 보기만 다시 그린다

보류 때 입력 묶음은 record 가 기준 설계 리포트 입력 확인 값 묶음의 경로와 계획서 base.cq·base.inputs 를 모아 요청의
hold_input_paths 에 남긴 경로 목록이다. 입력 묶음 해시는 경로를 모아(resolve 는 hold_input_paths 와 --extra) 같은 파일은 한 번만
두고 경로 글자 차례로 '<경로>\\t<파일 해시 앞 12자 또는 없음>' 줄을 이은 글의 해시 앞 12자다.

모든 명령은 작업 폴더에 옛 형식(Markdown 원본) 수정 요청서(<이름>-온톨로지-수정-요청-<N>차.md 가운데 같은 이름의 .json 이 없는
파일)가 있으면 PLAN_INPUT 으로 멈춘다. 같은 이름의 .json 이 있는 .md 는 보기이고, 사람이 고쳤으면 check 가 PLAN_STALE 로 막는다.
add·record·check·resolve·drop 은 가장 높은 검증 분석 결과 차수보다 낮은 차수 요청서의 보류 요청이나 '다음 차수로 미룸' 요청이
다음 차수 요청서로 옮겨지지 않았으면 PLAN_CARRY 로 멈추고 마저 돌릴 carry 명령(경로는 셸 따옴표로 막음)을 detail 「옮길 명령」에
낸다.

종료 코드: 0 기록·통과·옮김(옮길 것이 없어도 0), 1 검사는 끝났고 다음으로 가지 않음, 2 입력 쪽 멈춤, 3 예상 밖 예외, 4 출력 쓰기 실패.

멈춤 코드(--json 의 code, 통과하면 null)
    PLAN_FORM              1  요청서·계획서 JSON 이나 더할 행의 칸·조건이 맞지 않는다(add·record·check·carry·log·regen·view)
    PLAN_CARRY             1  앞 차수 요청서의 보류 요청이 다음 차수 요청서로 옮겨지지 않았다(add·record·check·resolve·drop)
    PLAN_UNRESOLVED        1  답이 없는 '결정 필요' 행이나 '수정 불가' 행이 남았다(check)
    PLAN_EMPTY             1  '가능' 행이 없다(check)
    PLAN_REGENERATE        1  생성부터 다시 하기로 승인한 요청이 있다(check)
    PLAN_STALE             2  기록 뒤 계획서·요청서·두 보기·앞 차수 산출물·CQ 문서·입력 문서가 바뀌었거나 더 높은 차수 검증 분석
                              결과가 있다(check. 가장 높은 차수 검사는 record 도)
    APPLY_OUTPUT_EXISTS    2  다음 차수 설계 리포트나 정의 문서가 이미 있다(check)
    PLAN_INPUT             2  파일을 읽지 못했거나 이름이 형식 밖이거나 옛 형식 수정 요청서가 있다(모든 명령)
    OLD_OUTPUT_REGENERATE  2  읽는 설계 리포트·검증 분석 결과의 스킬 판본이 재생성 경계보다 앞이다(record·check·resolve·log)
    RESOLVE_REFUSED        2  해결 표기를 받을 수 없는 요청이다(resolve)
    DROP_REFUSED           2  삭제 표기는 보류 요청만 받는다(drop)
    SKILL_UNEXPECTED       3  예상 밖 예외
    OUTPUT_WRITE_FAILED    4  파일이나 표준 출력에 쓰지 못했다
COMMAND_GUIDE·PLAN_NOT_APPLICABLE 은 실행 결과 파일의 stop_reason.code 이고 이 스크립트는 내지 않는다.

--json 이면 표준 출력에 JSON 하나를 낸다. 칸은 code·passed·message_ko·model_hint·detail 이고, detail 의 목록을 건수로 접지 않는다.
message_ko 는 사람용 문장이라 해시와 옵션 이름을 넣지 않는다.
"""
import argparse
import copy
import datetime
import json
import os
import re
import shlex
import sys
import tempfile
import unicodedata

import check_design_report as cdr  # 개인정보 패턴(personal_data·PII_PATTERNS·PII_MASK)과 파일 해시(sha12)는 이 모듈 것을 쓴다
import collect_findings as cf      # 표 칸 막기(esc)와 읽기(split_row)
import design_options as opt         # 옵션 변경 요청의 바꿀 내용과 재생성 승인(결정 158)
import design_report_index as dri  # 설계 리포트 문서 정보 표·입력 확인 값 묶음·12절 자리
import analyze_findings as af      # 검증 분석 결과 문서 정보 표
import rule_catalog as rc          # 스킬 판본과 재생성 경계

EXIT_PASS, EXIT_BLOCKED, EXIT_INPUT, EXIT_SKILL, EXIT_ENV = 0, 1, 2, 3, 4
PLAN_FORM, PLAN_UNRESOLVED, PLAN_EMPTY, PLAN_STALE = "PLAN_FORM", "PLAN_UNRESOLVED", "PLAN_EMPTY", "PLAN_STALE"
PLAN_CARRY = "PLAN_CARRY"
APPLY_OUTPUT_EXISTS, PLAN_INPUT, PLAN_REGENERATE = "APPLY_OUTPUT_EXISTS", "PLAN_INPUT", "PLAN_REGENERATE"
RESOLVE_REFUSED, DROP_REFUSED = "RESOLVE_REFUSED", "DROP_REFUSED"
OLD_OUTPUT_REGENERATE = "OLD_OUTPUT_REGENERATE"
EXIT_OF = {PLAN_FORM: EXIT_BLOCKED, PLAN_UNRESOLVED: EXIT_BLOCKED, PLAN_EMPTY: EXIT_BLOCKED, PLAN_REGENERATE: EXIT_BLOCKED,
           PLAN_CARRY: EXIT_BLOCKED,
           PLAN_STALE: EXIT_INPUT, APPLY_OUTPUT_EXISTS: EXIT_INPUT, PLAN_INPUT: EXIT_INPUT, OLD_OUTPUT_REGENERATE: EXIT_INPUT,
           RESOLVE_REFUSED: EXIT_INPUT, DROP_REFUSED: EXIT_INPUT,
           "SKILL_UNEXPECTED": EXIT_SKILL, "OUTPUT_WRITE_FAILED": EXIT_ENV}

HERE = os.path.dirname(os.path.abspath(__file__))
SKELETON = {"수정 요청서": os.path.join(HERE, "..", "assets", "fix-request-skeleton.json"),
            "수정 계획서": os.path.join(HERE, "..", "assets", "fix-plan-skeleton.json")}
OLD_SECTION = "사람 요청과 CQ 변경"  # 옛 형식 요청서의 절 이름. 알림 글에만 쓴다
NONE = dri.NONE
NO_FILE = "없음"  # 입력 묶음 해시에서 파일이 없는 경로의 값

SOURCES = ("사람 요청", "CQ 변경(CQ 번호)", "CQ 변경(CQ 문서)", "입력 변경", "옵션 변경", "멈춤 답", "멈춤 질문", "사전 지시")
FINDING_SOURCE = re.compile(r"검증 분석 결과 [1-9]\d*차 (Error|Warning)-[1-9]\d*\([A-Z]{3}-\d{2}\)")
HUMAN, QUESTION = "사람 요청", "멈춤 질문"
GEN_SOURCES = ("멈춤 답", "멈춤 질문", "사전 지시")
NORMAL, DROPPED = "일반", "삭제"
NEED_DOC, NEED_OK, NEED_REGEN = "보류(문서 보강 필요)", "보류(어긋남 승인 필요)", "보류(재생성 승인 필요)"
HOLDS = (NEED_DOC, NEED_OK, NEED_REGEN)
STATUSES = (NORMAL,) + HOLDS + (DROPPED,)
ACCEPTED, REJECTED, INPUT_CHANGED = "승인", "거절", "입력 바뀜"
GEN_ONLY = ("shown", "chosen", "before", "after", "chained", "decided_by", "applied_state")
APPLIED_STATES = ("적용", "적용 안 됨(대상이 사라짐)", "적용 안 됨(입력 변경 필요)")
DECIDED_BY = re.compile(r"(사람 수정|사람|기본값\(사람 확인 없음\)) · (답 파일|사전 지시|일괄)")
FEASIBLE, DECIDE, CANNOT, NOTHING, DEFER = "가능", "결정 필요", "수정 불가", "할 일 없음", "다음 차수로 미룸"
FEASIBILITY = (FEASIBLE, DECIDE, CANNOT, NOTHING, DEFER)
NATURES = ("설계 변경", "정비", "입력 변경", "답에 따라", "해당 없음")
# 수정 가능 여부마다 받는 수정 성격. '다음 차수로 미룸'은 07 13.6절 칸 표가 정하지 않아 답 전 값 '답에 따라'만 뺀다
NATURE_OF = {FEASIBLE: ("설계 변경", "정비", "입력 변경"), DECIDE: ("답에 따라",), CANNOT: ("해당 없음",),
             NOTHING: ("해당 없음",), DEFER: ("설계 변경", "정비", "입력 변경", "해당 없음")}
BLOCKING = (DECIDE, CANNOT)
REFLECTED = "반영"
ENDED = ("대체", "취소", "다시 계획", REFLECTED)
REGEN_PLAN_NO = "재생성"
PLAN_NO = re.compile(r"P-([1-9]\d*)")
RELATION = re.compile(r"새로|(이어 고침|대체|취소) (P-[1-9]\d*)")
CONFLICT = re.compile(r"없음|(P-[1-9]\d*): [\s\S]*\S[\s\S]*")
ANSWER = re.compile(r"해당 없음|「[\s\S]*」")
OPTION = re.compile(r"[1-9]\d*\) [\s\S]*\S[\s\S]*")
APPLY_MARK = re.compile(r"--apply ([1-9]\d*)차")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
HEX12 = re.compile(r"[0-9a-f]{12}")
HASH_KEYS = ("basis_sha12", "hold_input_sha12", "input_sha12")  # 개인정보 패턴을 보지 않는 해시 칸(16진 글자가 전화번호처럼 읽힌다)

OWN_NAME = re.compile(r"(.+)-온톨로지-수정-(요청|계획)-([1-9]\d*)차\.json")
REPORT_NAME = re.compile(r"(.+)-온톨로지-설계-리포트(?:-[1-9]\d*차)?\.md")
# 덮어쓰기 확인을 승인하면 <작업 폴더>/보관/<날짜>/ 로 옮길 산출물의 이름 머리(<이름> 뒤). 덮어쓰기 확인 멈춤 질문 파일과 그 답
# 파일은 옮기지 않는다. 진행 상태 파일(<이름>-진행.json)과 출력 기록 파일(<이름>-출력-기록.json)은 이 머리로 시작하지 않는다(결정 232)
ARCHIVE_HEADS = ("-온톨로지-", "-이름-대응표-", "-실행결과-", "-멈춤-")
OVERWRITE_HEAD = "-멈춤-overwrite-"
LEFT_NAME = re.compile(r"(.+?)(?:-온톨로지-|-이름-대응표-|-실행결과-|-멈춤-)")    # 설계 리포트가 없을 때 이름을 읽는 머리
OLD_NAME = re.compile(r".+-온톨로지-수정-요청-[1-9]\d*차\.md")
PARTS = {"설계 리포트": ("설계-리포트", ".md"), "정의 문서": ("정의", ".md"), "검증 분석 결과": ("검증-분석-결과", ".md"),
         "수정 요청서": ("수정-요청", ".json"), "수정 계획서": ("수정-계획", ".json")}
NO_ROUND = ("설계 리포트", "정의 문서", "검증 분석 결과")  # 1차 파일 이름에 차수를 붙이지 않는 산출물

LOG_SECTION = "12"
LOG_COLUMNS = ("No.", "멈춤", "대상", "선택지", "기본값", "근거", "고른 값", "앞 값", "뒤 값", "연쇄 대상", "원문", "정한 쪽", "적용 상태")
VIEW_ONLY = "보기는 JSON에서 그린 읽기 전용 문서다. 바꿀 것은 '--note'로 요청한다"


class Stop(Exception):
    """멈춤 하나. code 는 멈춤 코드이고 종료 코드는 EXIT_OF 가 정한다."""

    def __init__(self, code, message, hint=None, detail=None):
        super().__init__(message)
        self.code, self.message, self.hint, self.detail = code, message, hint, detail or {}


class OutputFail(Exception):
    def __init__(self, message, detail):
        super().__init__(message)
        self.message, self.detail = message, detail


# ── 글자와 파일 ───────────────────────────────────────────────────────────────

def nfc(text):
    return unicodedata.normalize("NFC", text)


def today():
    return datetime.date.today().isoformat()


def sha12(path):
    return cdr.sha12(path)


def canonical_sha12(doc, skip="basis_sha12"):
    """키를 정렬한 JSON 글의 해시 앞 12자. 해시 칸 자신은 빼고 센다."""
    body = {k: v for k, v in doc.items() if k != skip}
    return dri.sha12_text(json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


PII_ORDER = sorted(cdr.PII_PATTERNS, key=lambda name: name != "이메일")  # 이메일 앞부분 숫자를 전화번호로 먼저 가리지 않게


def mask(text):
    """개인정보 패턴에 걸린 부분만 '[개인정보 가림: <패턴 이름>]'으로 바꾼 글과 걸린 패턴 이름 목록."""
    hit = []
    for name in PII_ORDER:
        text, n = re.subn(cdr.PII_PATTERNS[name], cdr.PII_MASK % name, text)
        if n:
            hit.append(name)
    return text, hit


def masked(text):
    return mask(text)[0]


def quoted(text):
    """글에서 바깥 「」 안의 글을 ' / '로 이은 것. 안에 든 「」는 그대로 둔다. 없으면 빈 글자."""
    out, depth, cur = [], 0, []
    for ch in text or "":
        if ch == "「":
            if depth:
                cur.append(ch)
            depth += 1
        elif ch == "」" and depth:
            depth -= 1
            if depth:
                cur.append(ch)
            else:
                out.append("".join(cur))
                cur = []
        elif depth:
            cur.append(ch)
    return " / ".join(out)


def dump(doc):
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"


def read_raw(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def file_mode(path):
    try:
        return os.stat(path).st_mode & 0o7777
    except OSError:
        umask = os.umask(0)
        os.umask(umask)
        return 0o666 & ~umask


def write_text(path, text):
    """글자가 다를 때만 같은 폴더의 임시 파일에 쓴 뒤 바꿔 넣는다. 쓰면 참."""
    try:
        if read_raw(path) == text:
            return False
    except (OSError, UnicodeDecodeError):
        pass
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".fix_plan-", suffix=".tmp", dir=os.path.dirname(os.path.abspath(path)))
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.chmod(tmp, file_mode(path))
        os.replace(tmp, path)
    except OSError as e:
        if tmp and os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
        raise OutputFail("파일을 쓰지 못했다", {"파일": path, "까닭": e.strerror or str(e)})
    return True


def load_json(path, what):
    """JSON 객체 하나를 읽는다. what 은 '…을/를'까지 적은 이름이다."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise Stop(PLAN_INPUT, "%s 찾지 못했다" % what, detail={"파일": path})
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise Stop(PLAN_INPUT, "%s 읽지 못했다" % what, detail={"파일": path, "까닭": str(e)})
    if not isinstance(data, dict):
        raise Stop(PLAN_INPUT, "%s 읽지 못했다(JSON 객체가 아니다)" % what, detail={"파일": path})
    return data


def resolve_path(folder, path):
    """문서에 적힌 경로. 절대 경로는 그대로, 상대 경로는 작업 폴더 기준을 먼저 보고 거기 없고 명령을 돌리는 폴더 기준으로 있으면 그것이다."""
    p = os.path.expanduser(path)
    if os.path.isabs(p):
        return p
    here = os.path.join(folder, p)
    if os.path.exists(here) or not os.path.exists(p):
        return here
    return os.path.abspath(p)


def same_file(a, b):
    return nfc(os.path.realpath(a)) == nfc(os.path.realpath(b))


def stored_path(folder, path):
    """문서에 적을 경로. 작업 폴더 안이면 파일 이름만, 밖이면 절대 경로다."""
    full = os.path.abspath(path)
    return nfc(os.path.basename(full)) if os.path.dirname(full) == os.path.abspath(folder) else nfc(full)


def plan_key(plan_no):
    m = PLAN_NO.fullmatch(plan_no or "")
    return (0, int(m.group(1)), "") if m else (1, 0, str(plan_no))


# ── 작업 폴더 ─────────────────────────────────────────────────────────────────

def own_name(path, word):
    """요청서·계획서 JSON 이름의 (<이름>, 차수). word 는 '요청' 또는 '계획'이다."""
    m = OWN_NAME.fullmatch(nfc(os.path.basename(path)))
    if not m or m.group(2) != word:
        raise Stop(PLAN_INPUT, "수정 %s서 파일 이름이 정해진 형식이 아니다" % word,
                   detail={"파일": path, "맞아야 할 이름": "<이름>-온톨로지-수정-%s-<N>차.json" % word})
    return m.group(1), int(m.group(3))


def listing(folder):
    try:
        return sorted(os.listdir(folder))
    except OSError as e:
        raise Stop(PLAN_INPUT, "작업 폴더를 읽지 못했다", detail={"폴더": folder, "까닭": e.strerror or str(e)})


class Folder:
    """작업 폴더 하나에서 <이름>-온톨로지-... 이름 규칙을 따르는 산출물을 차수별로 찾는다. 1차 산출물은 차수 없는 이름도 받는다."""

    def __init__(self, path, name):
        self.path, self.name = os.path.abspath(path), nfc(name)
        self.found = {kind: {} for kind in PARTS}
        for raw in listing(self.path):
            text = nfc(raw)
            for kind, (part, ext) in PARTS.items():
                m = re.fullmatch(r"%s-온톨로지-%s(?:-([1-9]\d*)차)?%s" % (re.escape(self.name), part, re.escape(ext)), text)
                if m and (m.group(1) or kind in NO_ROUND):
                    self.found[kind].setdefault(int(m.group(1) or 1), os.path.join(self.path, raw))

    def get(self, kind, n):
        return self.found[kind].get(n)

    def editions(self, kind):
        return sorted(self.found[kind])

    def highest(self, kind):
        return max(self.found[kind], default=None)

    def target(self, kind, n):
        """kind 문서 n차를 쓸 경로. 있으면 그 파일, 없으면 차수를 붙인 새 이름이다."""
        part, ext = PARTS[kind]
        return self.get(kind, n) or os.path.join(self.path, "%s-온톨로지-%s-%d차%s" % (self.name, part, n, ext))


APPLIED_ROUND = re.compile(r"\d{4}-\d{2}-\d{2}, 수정 계획대로\(수정 계획서 ([1-9]\d*)차\)")


def deferred_ids(folder, k):
    """요청서 k차의 '다음 차수로 미룸' 요청 ID 후보. 계획서 k차가 있으면 그 계획서의 미룸 행이 맡은 요청이다. 없으면(검증만 모드나
    재생성이 올린 차수) 앞 차수의 미룸 요청을 그대로 잇는다. 계획서가 없는 차수에서는 그 요청을 다시 계획하지 않았기 때문이다
    (결정 134). 부르는 쪽이 요청서 k차에서 '일반'인 요청만 고른다."""
    for j in range(k, 0, -1):
        path = folder.get("수정 계획서", j)
        if path is not None:
            plan = load_json(path, "수정 계획서를")
            return {i for p in plan.get("plans") or [] if isinstance(p, dict) and p.get("feasibility") == DEFER
                    for i in p.get("request_ids") or []}
    return set()


def carried_rows(rows, deferred):
    """옮길 요청. 생성 중 요청이 아닌 보류 요청과, '일반'이면서 미룸 요청인 요청이다."""
    return [r for r in rows if not is_generation(r)
            and (r.get("status") in HOLDS or (r.get("status") == NORMAL and r.get("id") in deferred))]


def uncarried(folder):
    """옮기지 못한 요청 [(차수 k, [요청 ID])]. 가장 높은 검증 분석 결과 차수보다 낮은 차수 k 요청서의 보류 요청과 미룸
    요청(deferred_ids) 가운데, 요청서 k+1차의 요청이나 반영 기록에 같은 ID 가 없는 것이다."""
    high = folder.highest("검증 분석 결과")
    out = []
    for k in folder.editions("수정 요청서"):
        if high is None or k >= high:
            continue
        rows = [r for r in load_json(folder.get("수정 요청서", k), "수정 요청서를").get("requests") or [] if isinstance(r, dict)]
        want = [r.get("id") for r in carried_rows(rows, deferred_ids(folder, k))]
        have = set()
        if folder.get("수정 요청서", k + 1):
            nxt = load_json(folder.get("수정 요청서", k + 1), "수정 요청서를")
            have = {r.get("id") for key in ("requests", "applied") for r in nxt.get(key) or [] if isinstance(r, dict)}
        missing = [i for i in want if i not in have]
        if missing:
            out.append((k, missing))
    return out


def carry_command(folder, k):
    """요청서 k차의 요청을 k+1차로 옮기는 carry 명령 글. k+1차 설계 리포트 2절이 「수정 계획대로(수정 계획서 k차)」면 계획서 k차를,
    아니면(검증만 모드나 재생성이 올린 차수) 요청서 k차를 첫 인자로 쓰고 --no-apply 를 붙인다(결정 134). 경로는 셸 따옴표로
    막는다(결정 136). 다음 차수 검증 분석 결과나 첫 인자 파일이 없으면 None 이다."""
    analysis = folder.get("검증 분석 결과", k + 1)
    if analysis is None:
        return None
    applied = True
    report = folder.get("설계 리포트", k + 1)
    if report is not None:
        try:
            value = dri.clean(dri.read_report(report).summary_value("설계안 확인") or "")
        except dri.ReportError:
            value = ""
        m = APPLIED_ROUND.fullmatch(value)
        applied = bool(m) and int(m.group(1)) == k
    source = folder.get("수정 계획서" if applied else "수정 요청서", k)
    if source is None:
        return None
    words = [source, "--to", folder.target("수정 요청서", k + 1), "--analysis", analysis] + ([] if applied else ["--no-apply"])
    return "python3 scripts/fix_plan.py carry %s --json" % " ".join(shlex.quote(w) for w in words)


def ensure_carried(folder):
    """앞 차수 보류 요청이 다음 차수 요청서로 옮겨지지 않은 채 차수가 올랐으면(--apply 가 옮기기 전에 끊김, 검증만 모드 뒤 옮김
    빠뜨림) PLAN_CARRY 로 멈춘다. 그 요청은 가장 높은 차수 요청서에 없어 풀 수도 지울 수도 없기 때문이다."""
    gaps = uncarried(folder)
    if not gaps:
        return
    command = carry_command(folder, gaps[0][0])
    raise Stop(PLAN_CARRY, "앞 차수 요청서의 보류 요청이 다음 차수 요청서로 옮겨지지 않아 진행하지 않았다",
               hint=("detail '옮길 명령'을 돌린 뒤 같은 명령을 다시 수행한다" if command else
                     "그 차수 수정 계획서나 다음 차수 검증 분석 결과가 없어 옮길 수 없다. 멈추고 사용자에게 알린다"),
               detail={"옮기지 않은 요청": [{"요청서 차수": k, "요청 ID": ids} for k, ids in gaps], "옮길 명령": command})


def ensure_no_old(folder):
    """같은 이름의 .json 이 없는 요청서 .md 가 있으면 멈춘다. .json 이 있는 .md 는 그 JSON 의 보기다. 사람이 보기를 고쳤으면
    check 가 다시 그린 글과 견주어 PLAN_STALE 로 막고 view 가 다시 그린다."""
    old = [os.path.join(folder, raw) for raw in listing(folder) if OLD_NAME.fullmatch(nfc(raw))
           and not os.path.isfile(os.path.join(folder, raw[:-len(".md")] + ".json"))]
    if old:
        raise Stop(PLAN_INPUT, "옛 형식(Markdown 원본, 「%s」 절) 수정 요청서가 있어 진행하지 않았다" % OLD_SECTION,
                   hint="옛 형식 요청서를 '<작업 폴더>/보관/<날짜>/'로 옮긴 뒤 남은 요청을 '--note'로 다시 적게 안내한다",
                   detail={"옛 형식 수정 요청서": old})


def read_design_report(path):
    try:
        rep = dri.read_report(path)
    except dri.ReportError as e:
        raise Stop(PLAN_INPUT, "설계 리포트를 읽지 못했다", detail={"파일": path, "까닭": str(e)})
    if dri.old_report(rep):
        raise Stop(OLD_OUTPUT_REGENERATE, "설계 리포트가 %s이라 읽지 않았다. 새 폴더에서 생성부터 다시 한다" % af.OLD_OUTPUT,
                   hint="새 폴더에서 '--create'로 생성부터 다시 하게 안내한다", detail={"파일": path})
    return rep


def read_analysis(path):
    """검증 분석 결과의 차수. 읽지 못하면 PLAN_INPUT, 재생성 경계보다 앞 판이면 OLD_OUTPUT_REGENERATE."""
    try:
        lines = read_raw(path).splitlines()
    except (OSError, UnicodeDecodeError) as e:
        raise Stop(PLAN_INPUT, "검증 분석 결과를 읽지 못했다", detail={"파일": path, "까닭": str(e)})
    if af.old_output(lines):
        raise Stop(OLD_OUTPUT_REGENERATE, "검증 분석 결과가 %s이라 읽지 않았다. 새 폴더에서 생성부터 다시 한다" % af.OLD_OUTPUT,
                   hint="새 폴더에서 '--create'로 생성부터 다시 하게 안내한다", detail={"파일": path})
    m = re.search(r"([1-9]\d*)\s*차", af.info_table(lines).get("차수", ""))
    return int(m.group(1)) if m else None


# ── JSON 칸 검사 ──────────────────────────────────────────────────────────────

class Field:
    """칸 하나의 형. form 은 어긋남 행에 적는 형 이름이고, echo 가 참이면 어긋남 행에 적힌 값을 함께 낸다."""

    def __init__(self, form, test, echo=False, null=False):
        self.form, self.test, self.echo, self.null = form, test, echo, null

    def accepts(self, value):
        return (self.null and value is None) or bool(self.test(value))

    def or_null(self):
        return Field(self.form + " 또는 null", self.test, self.echo, True)


def is_text(value):
    return isinstance(value, str) and value.strip() != ""


def is_int(value, low):
    return type(value) is int and value >= low


def is_date(value):
    if not (isinstance(value, str) and DATE.fullmatch(value)):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def one_of(values):
    return Field(" · ".join("'%s'" % v for v in values) + " 가운데 하나", lambda v: v in values, echo=True)


def pattern(form, regex, echo=True):
    return Field(form, lambda v: isinstance(v, str) and regex.fullmatch(v) is not None, echo=echo)


def id_list(value):
    return (isinstance(value, list) and value and all(is_int(v, 1) for v in value) and len(set(value)) == len(value))


TEXT = Field("빈칸이 아닌 글", is_text)
STRING = Field("글", lambda v: isinstance(v, str))
POSITIVE = Field("1 이상 정수", lambda v: is_int(v, 1), echo=True)
NATURAL = Field("0 이상 정수", lambda v: is_int(v, 0), echo=True)
DATE_FIELD = Field("YYYY-MM-DD 날짜", is_date, echo=True)
VERSION = Field("재생성 경계 뒤 스킬 판본", lambda v: isinstance(v, str) and rc.VERSION_RE.fullmatch(v) is not None
                and not rc.before_regenerate(v), echo=True)
HEX = pattern("해시 앞 12자", HEX12)
OBJECT = Field("객체", lambda v: isinstance(v, dict))
LIST = Field("목록", lambda v: isinstance(v, list))
IDS = Field("겹치지 않는 1 이상 정수의 목록(빈 목록 아님)", id_list, echo=True)
TEXTS = Field("빈칸이 아닌 글의 목록", lambda v: isinstance(v, list) and all(is_text(x) for x in v))
SOME_TEXTS = Field("빈칸이 아닌 글이 하나 이상인 목록", lambda v: isinstance(v, list) and v and all(is_text(x) for x in v))
SOURCE = Field(" · ".join("'%s'" % s for s in SOURCES) + " 가운데 하나이거나 '검증 분석 결과 <N>차 Error-<번호>(<규칙>)'"
               "·'검증 분석 결과 <N>차 Warning-<번호>(<규칙>)'",
               lambda v: v in SOURCES or (isinstance(v, str) and FINDING_SOURCE.fullmatch(v) is not None), echo=True)
DECIDED = pattern("'<사람|사람 수정|기본값(사람 확인 없음)> · <답 파일|사전 지시|일괄>'", DECIDED_BY)
PLAN_NUMBER = pattern("P-<n>", PLAN_NO)
PLAN_NUMBERS = Field("P-<n> 글의 목록", lambda v: isinstance(v, list) and all(isinstance(x, str) and PLAN_NO.fullmatch(x) for x in v),
                     echo=True)
PATHS = Field("빈칸이 아닌 경로 글의 목록(빈 목록 아님)", lambda v: isinstance(v, list) and v and all(is_text(x) for x in v))
OPTIONS = Field("'<번호>) <글>' 글이 하나 이상인 목록", lambda v: isinstance(v, list) and v
                and all(isinstance(x, str) and OPTION.fullmatch(x) for x in v))

REQUEST_DOC = {"kind": one_of(("수정 요청서",)), "created": DATE_FIELD, "edition": POSITIVE, "skill_version": VERSION,
               "analysis": TEXT.or_null(), "plan": TEXT.or_null(), "basis_sha12": OBJECT, "requests": LIST, "applied": LIST}
REQUEST_ROW = {"id": POSITIVE, "source": SOURCE, "basis": POSITIVE, "target_key": TEXT, "change": TEXT, "reason": TEXT,
               "status": one_of(STATUSES), "hold_reason": TEXT.or_null(), "hold_input_paths": PATHS.or_null(),
               "hold_input_sha12": HEX.or_null(),
               "proposal": TEXT.or_null(), "dropped": OBJECT.or_null(), "resolutions": LIST, "stop": OBJECT.or_null(),
               "shown": OBJECT.or_null(), "chosen": TEXT.or_null(), "before": TEXT.or_null(), "after": TEXT.or_null(),
               "chained": TEXT.or_null(), "decided_by": DECIDED.or_null(), "applied_state": one_of(APPLIED_STATES).or_null(),
               "reply": TEXT.or_null()}
RESOLUTION = {"decision": one_of((ACCEPTED, REJECTED, INPUT_CHANGED)), "at": DATE_FIELD, "plan_round": NATURAL.or_null(),
              "reason": TEXT.or_null(), "input_sha12": HEX.or_null(), "hold_reason": TEXT.or_null(), "proposal": TEXT.or_null(),
              "plan_nos": PLAN_NUMBERS}
DROP_RECORD = {"at": DATE_FIELD, "plan_round": NATURAL.or_null(), "hold_reason": TEXT.or_null(), "proposal": TEXT.or_null()}
STOP_RECORD = {"stop": one_of(("s1", "s3", "s4", "s5", "s6")), "seq": POSITIVE, "label": TEXT}
# ①·③~⑤ 멈춤 요청의 stop.label 닫힌 값(결정 150·201). ③~⑤ 는 s6 과 함께 12절 첫째 몫에 그린다
STAGE_LABELS = {"s1": ("참고 문서 역할 가리기(①)",), "s3": ("원천 확인(③)",), "s4": ("원천 확인(④)",),
                "s5": ("원천 확인(⑤)", "홉 수 상한(⑤)")}
DRAWN_STOPS = ("s3", "s4", "s5", "s6")
SIX_LABEL, SIX_ROUND, BATCH_TAIL = "설계안 확인", re.compile(r"⑥\([1-9]\d*차\)"), "일괄"   # s6 멈춤 이름과 일괄 승인(결정 205)
UNLISTED_HEAD = "물음:"   # ① 명세에 없는 물음 항목의 열쇠 앞머리. 이 ① 요청만 12절에 그린다(결정 192)
SHOWN = {"options": TEXT, "default": TEXT, "grounds": TEXT}
APPLIED = {"id": POSITIVE, "applied_edition": POSITIVE, "plan_edition": POSITIVE,
           "plan_no": Field("P-<n> 또는 '재생성'", lambda v: v == REGEN_PLAN_NO or (isinstance(v, str) and PLAN_NO.fullmatch(v)),
                            echo=True)}
PLAN_DOC = {"kind": one_of(("수정 계획서",)), "created": DATE_FIELD, "edition": POSITIVE, "skill_version": VERSION,
            "request_file": TEXT, "base": OBJECT, "plan_round": NATURAL, "basis_sha12": OBJECT, "plans": LIST,
            "no_change": LIST, "decisions": LIST, "past_plans": LIST}
BASE = {"design_report": TEXT, "definition": TEXT, "analysis": TEXT, "cq": SOME_TEXTS, "inputs": TEXTS}
PLAN_ROW = {"plan_no": PLAN_NUMBER, "request_ids": IDS, "feasibility": one_of(FEASIBILITY), "nature": one_of(NATURES),
            "report_places": TEXT, "definition_places": TEXT, "after": TEXT,
            "conflict": pattern("'없음' 또는 'P-<n>: <어긋나는 점>'", CONFLICT, echo=False),
            "relation": pattern("'새로' · '이어 고침 P-<n>' · '대체 P-<n>' · '취소 P-<n>' 가운데 하나", RELATION),
            "answer": pattern("'해당 없음' 또는 「<사람 답 그대로>」", ANSWER, echo=False), "grounds": STRING,
            "rename": OBJECT.or_null(), "chained": TEXT.or_null()}
PLAN_ROW_OPTIONAL = ("rename", "chained")
RENAME = {"before": TEXT, "after": TEXT}
NO_CHANGE = {"request_id": POSITIVE, "note": TEXT}
DECISION = {"plan_no": PLAN_NUMBER, "question": TEXT, "options": OPTIONS, "effects": TEXT}
PAST = {"plan_no": PLAN_NUMBER, "request_ids": IDS, "feasibility": one_of(FEASIBILITY), "after": TEXT,
        "ended": one_of(ENDED), "ended_by": TEXT}


FAULT_LABELS = {"계획_No": "계획 No."}  # 어긋남 행 덧붙임 칸 이름. 그 밖은 밑줄을 빈칸으로 바꾼 이름이다


def drawn_request(row):
    """12절 첫째 몫에 그리는 생성 중 요청인가. ③~⑥ 요청과, 대상이 '물음:' 열쇠인 ① 요청이다(결정 192)."""
    stop = row.get("stop") if isinstance(row.get("stop"), dict) else {}
    return stop.get("stop") in DRAWN_STOPS or (stop.get("stop") == "s1" and str(row.get("target_key") or "").startswith(UNLISTED_HEAD))


def fault(where, why, **more):
    row = {"자리": where, "까닭": why}
    row.update({FAULT_LABELS.get(k, k.replace("_", " ")): v for k, v in more.items()})
    return row


def join(where, key):
    return "%s.%s" % (where, key) if where else key


def check_object(value, table, where, faults, optional=()):
    """value 가 table 의 칸을 모두(optional 은 빠져도 됨) 형대로 가진 객체인가. 객체가 아니면 거짓이고 그 밖의 어긋남은 faults 에 더한다."""
    if not isinstance(value, dict):
        faults.append(fault(where or "문서", "객체가 아니다"))
        return False
    for key in value:
        if key not in table:
            faults.append(fault(join(where, key), "계약에 없는 칸이다"))
    for key, spec in table.items():
        if key not in value:
            if key not in optional:
                faults.append(fault(join(where, key), "칸이 없다"))
        elif not spec.accepts(value[key]):
            more = {"맞아야_할_형": spec.form}
            if spec.echo:
                more["적힌_값"] = masked(json.dumps(value[key], ensure_ascii=False))
            faults.append(fault(join(where, key), "형이 맞지 않는다", **more))
    return True


def pii_faults(doc, what):
    """글 칸마다 개인정보 패턴을 찾는다. 자리와 패턴 이름만 내고 값은 싣지 않는다."""
    out = []

    def walk(value, path):
        if isinstance(value, str):
            out.extend(cdr.personal_data(value.splitlines() or [value], "%s %s" % (what, path)))
        elif isinstance(value, dict):
            for key, item in value.items():
                if key not in HASH_KEYS:
                    walk(item, join(path, key))
        elif isinstance(value, list):
            for i, item in enumerate(value):
                walk(item, "%s[%d]" % (path, i))
    walk(doc, "")
    return out


def is_generation(row):
    return row.get("stop") is not None


def approved_regen(row):
    marks = row.get("resolutions") or []
    return row.get("status") == NEED_REGEN and bool(marks) and marks[-1].get("decision") == ACCEPTED


def request_row_faults(row, where, edition, faults, hold_hash=False):
    if not check_object(row, REQUEST_ROW, where, faults):
        return
    status, source, stop = row.get("status"), row.get("source"), row.get("stop")
    if is_int(row.get("basis"), 1) and row["basis"] > edition:
        faults.append(fault(join(where, "basis"), "기준 차수가 요청서 차수보다 크다"))
    rules = (("hold_reason", status in HOLDS, "보류 요청에는 보류 이유를 적는다"),
             ("proposal", status == NEED_OK, "'보류(어긋남 승인 필요)' 요청에는 해결 제안을 적는다"),
             ("dropped", status == DROPPED, "'삭제' 요청에는 삭제 기록을 적는다"),
             ("hold_input_sha12", status == NEED_DOC and hold_hash, "'보류(문서 보강 필요)' 요청에는 보류 때 입력 묶음 해시가 있어야 한다"),
             ("hold_input_paths", status == NEED_DOC and hold_hash, "'보류(문서 보강 필요)' 요청에는 보류 때 입력 묶음 경로가 있어야 한다"))
    for key, needed, why in rules:
        if needed and row.get(key) is None:
            faults.append(fault(join(where, key), why))
    if (row.get("hold_input_paths") is None) != (row.get("hold_input_sha12") is None):
        faults.append(fault(join(where, "hold_input_paths"), "보류 때 입력 묶음 경로와 해시는 함께 적는다"))
    for key, allowed in (("hold_reason", HOLDS), ("proposal", (NEED_OK,)), ("dropped", (DROPPED,)),
                         ("hold_input_sha12", (NEED_DOC,)), ("hold_input_paths", (NEED_DOC,))):
        if status not in allowed and row.get(key) is not None:
            faults.append(fault(join(where, key), "이 상태의 요청에는 적지 않는다(null)", 상태=status))
    if isinstance(row.get("dropped"), dict):
        check_object(row["dropped"], DROP_RECORD, join(where, "dropped"), faults)
    if isinstance(row.get("resolutions"), list):
        for i, mark in enumerate(row["resolutions"]):
            check_object(mark, RESOLUTION, "%s.resolutions[%d]" % (where, i), faults)
    if stop is not None:
        check_object(stop, STOP_RECORD, join(where, "stop"), faults)
        if status != NORMAL:
            faults.append(fault(join(where, "status"), "생성 중 요청은 늘 '일반'이다"))
        if source not in GEN_SOURCES:
            faults.append(fault(join(where, "source"), "생성 중 요청의 출처는 '멈춤 답' · '멈춤 질문' · '사전 지시' 가운데 하나다"))
        if isinstance(row.get("shown"), dict):
            check_object(row["shown"], SHOWN, join(where, "shown"), faults)
        if isinstance(stop, dict) and drawn_request(row) and source != QUESTION:
            for key in ("shown", "chosen", "decided_by", "applied_state"):
                if row.get(key) is None:
                    faults.append(fault(join(where, key), "12절에 그리는 %s 요청에는 이 칸을 적는다" % stop.get("stop")))
        if isinstance(stop, dict) and stop.get("stop") in STAGE_LABELS and stop.get("label") not in STAGE_LABELS[stop["stop"]]:
            faults.append(fault(join(where, "stop.label"), "%s 요청의 멈춤 이름은 %s 가운데 하나다"
                                % (stop["stop"], ", ".join("'%s'" % v for v in STAGE_LABELS[stop["stop"]]))))
        batch = str(row.get("decided_by") or "").endswith(" · " + BATCH_TAIL)
        if isinstance(stop, dict) and stop.get("stop") == "s6" and stop.get("label") != SIX_LABEL \
                and (batch or not SIX_ROUND.fullmatch(str(stop.get("label")))):
            # '⑥(<n>차)'는 '사람 수정' 행의 이름이라 일괄 승인 요청은 '설계안 확인'만 받는다(결정 243)
            faults.append(fault(join(where, "stop.label"), "정한 쪽이 '%s'로 끝나는 s6 요청(⑥ 일괄 승인)의 멈춤 이름은 '%s'다"
                                % (BATCH_TAIL, SIX_LABEL) if batch else
                                "s6 요청의 멈춤 이름은 '%s'이거나 '⑥(<n>차)'다" % SIX_LABEL))
        if batch and row.get("chosen") != "가":
            faults.append(fault(join(where, "chosen"), "정한 쪽이 '%s'로 끝나는 요청(⑥ 일괄 승인)의 고른 값은 '가'다"
                                % BATCH_TAIL))
    else:
        if source in GEN_SOURCES:
            faults.append(fault(join(where, "stop"), "출처가 생성 중 멈춤인 요청에는 stop 칸을 적는다"))
        for key in GEN_ONLY:
            if row.get(key) is not None:
                faults.append(fault(join(where, key), "수정 단계 요청에는 적지 않는다(null)"))
    if source == opt.OPTION_SOURCE:
        option_row_faults(row, where, faults)
    if (source == QUESTION) != (row.get("reply") is not None):
        faults.append(fault(join(where, "reply"), "출처가 '멈춤 질문'인 요청에만 스킬의 대답을 적는다"))


def option_row_faults(row, where, faults):
    """출처 '옵션 변경' 요청(결정 158·168). 바꿀 내용은 '<원천 참고 범위|경로 홉 수 상한> <앞 값> → <뒤 값>'이다. 원천 참고
    범위의 바뀌기 전이나 뒤가 3·4이면 '보류(재생성 승인 필요)', 거절로 풀린 '일반', '삭제'만 받는다. 다른 보류로 두고 승인해
    재생성 승인을 비켜 가지 못하게 한다. 그 밖의 옵션 변경은 재생성 승인을 묻지 않으므로 '일반'과 '삭제'만 받는다. 앞 값과
    뒤 값이 같은 요청은 바꿀 것이 없어 받지 않는다(결정 191). 앞 값과 기준 차수 설계 리포트 2절 값의 대조는
    option_basis_faults 가 한다."""
    parsed = opt.parse_change(row.get("change"))
    if parsed is None:
        faults.append(fault(join(where, "change"), "옵션 변경 요청의 바꿀 내용은 '<원천 참고 범위|경로 홉 수 상한> <앞 값> → <뒤 "
                                                   "값>'이다(원천 참고 범위는 1~4)"))
        return
    regen, status = opt.needs_regen(*parsed), row.get("status")
    if parsed[1] == parsed[2] and status != DROPPED:
        faults.append(fault(join(where, "change"), "옵션 변경 요청의 앞 값과 뒤 값이 같아 바꿀 것이 없다", 적힌_값=row.get("change")))
    marks = row.get("resolutions") or []
    rejected = status == NORMAL and bool(marks) and isinstance(marks[-1], dict) and marks[-1].get("decision") == REJECTED
    if regen and not (status in (NEED_REGEN, DROPPED) or rejected):
        faults.append(fault(join(where, "status"), "원천 참고 범위의 바뀌기 전이나 뒤가 3·4인 옵션 변경은 '%s'로 둔다(거절로 풀린 "
                                                   "'일반'과 '삭제'는 받는다)" % NEED_REGEN, 상태=status))
    if not regen and status not in (NORMAL, DROPPED):
        faults.append(fault(join(where, "status"), "이 옵션 변경은 재생성 승인을 묻지 않으므로 '일반'으로 둔다", 상태=status))


def option_basis_faults(req, folder):
    """옵션 변경 요청(삭제 제외)의 앞 값이 그 요청 기준 차수 설계 리포트 2절 값과 같은가(결정 168). 그 설계 리포트가 없거나
    2절을 읽지 못하면 이 대조는 건너뛴다(기준 차수 설계 리포트는 fill_basis, 2절은 관문이 센다)."""
    out = []
    for i, row in enumerate(req.get("requests") or []):
        if not isinstance(row, dict) or row.get("source") != opt.OPTION_SOURCE or row.get("status") == DROPPED:
            continue
        parsed, path = opt.parse_change(row.get("change")), folder.get("설계 리포트", row.get("basis"))
        if parsed is None or path is None:
            continue
        try:
            now = opt.read_options(dri.read_report(path))
        except (opt.OptionRowError, dri.di.ReadError):
            continue
        value = now.source_use if parsed[0] == "source_use" else now.max_hops
        if parsed[1] != value:
            out.append(fault("requests[%d].change" % i, "옵션 변경의 앞 값이 기준 차수 설계 리포트 2절 값과 다르다",
                             요청_ID=row.get("id"), 적힌_값=parsed[1], 맞아야_할_값=value))
    return out


def request_faults(req, edition, hold_hash=False, coverage=True):
    """요청서 JSON 의 칸과 요청 행 규칙, 기준 확인 값, 개인정보 패턴. coverage 가 거짓이면 기준 확인 값이 빠진 요청은 세지 않는다."""
    faults = []
    if not check_object(req, REQUEST_DOC, "", faults):
        return faults
    if req.get("edition") != edition:
        faults.append(fault("edition", "파일 이름의 차수와 다르다", 적힌_값=req.get("edition"), 맞아야_할_값=edition))
    basis = req.get("basis_sha12") if isinstance(req.get("basis_sha12"), dict) else {}
    for key, value in basis.items():
        if not (re.fullmatch(r"[1-9]\d*", key) and isinstance(value, str) and HEX12.fullmatch(value)):
            faults.append(fault(join("basis_sha12", key), "열쇠는 차수 글자, 값은 해시 앞 12자다"))
    rows = req.get("requests") if isinstance(req.get("requests"), list) else []
    for i, row in enumerate(rows):
        request_row_faults(row, "requests[%d]" % i, edition, faults, hold_hash)
    ids = [r.get("id") for r in rows if isinstance(r, dict)]
    for rid in sorted({i for i in ids if ids.count(i) > 1 and is_int(i, 1)}):
        faults.append(fault("requests", "요청 ID가 겹친다", 요청_ID=rid))
    for row in rows if coverage else ():
        if isinstance(row, dict) and not is_generation(row) and is_int(row.get("basis"), 1) and str(row["basis"]) not in basis:
            faults.append(fault("basis_sha12", "기준 확인 값이 없다", 요청_ID=row.get("id"), 기준=row["basis"]))
    applied = req.get("applied") if isinstance(req.get("applied"), list) else []
    for i, mark in enumerate(applied):
        check_object(mark, APPLIED, "applied[%d]" % i, faults)
    return faults + pii_faults(req, "수정 요청서")


def plan_shape_faults(plan, edition):
    """계획서 JSON 의 칸과 닫힌 값, 개인정보 패턴(조건 1·11)."""
    faults = []
    if not check_object(plan, PLAN_DOC, "", faults):
        return faults
    if plan.get("edition") != edition:
        faults.append(fault("edition", "파일 이름의 차수와 다르다", 적힌_값=plan.get("edition"), 맞아야_할_값=edition))
    if isinstance(plan.get("base"), dict):
        check_object(plan["base"], BASE, "base", faults)
    basis = plan.get("basis_sha12") if isinstance(plan.get("basis_sha12"), dict) else {}
    for key, value in basis.items():
        if not (isinstance(value, str) and HEX12.fullmatch(value)):
            faults.append(fault(join("basis_sha12", key), "값은 해시 앞 12자다"))
    for name, table, optional in (("plans", PLAN_ROW, PLAN_ROW_OPTIONAL), ("no_change", NO_CHANGE, ()),
                                  ("decisions", DECISION, ()), ("past_plans", PAST, ())):
        items = plan.get(name) if isinstance(plan.get(name), list) else []
        for i, item in enumerate(items):
            where = "%s[%d]" % (name, i)
            if check_object(item, table, where, faults, optional) and name == "plans" and isinstance(item.get("rename"), dict):
                check_object(item["rename"], RENAME, join(where, "rename"), faults)
            if name == "past_plans" and isinstance(item, dict) and isinstance(item.get("ended_by"), str):
                by = item["ended_by"]
                if item.get("ended") == REFLECTED:
                    if by != "--apply %d차" % edition:
                        faults.append(fault(join(where, "ended_by"), "'반영' 행은 '--apply <이 계획서 차수>차'다", 적힌_값=by))
                elif not (by == NONE or PLAN_NO.fullmatch(by)):
                    faults.append(fault(join(where, "ended_by"), "끝낸 계획 No.는 'P-<n>' 또는 '해당 없음'이다", 적힌_값=by))
    return faults + pii_faults(plan, "수정 계획서")


def plan_condition_faults(plan, req):
    """13.6절 조건 2~10. (어긋남 목록, 계획 없는 요청 ID). 조건 10(2절 건수)은 2절을 JSON 에서 그리므로 늘 맞다."""
    faults = []
    rows, past = plan["plans"], plan["past_plans"]
    own_past = [p for p in past if p["ended"] != REFLECTED]  # '반영' 행은 앞 차수 계획서의 번호다
    numbers = [r["plan_no"] for r in rows] + [p["plan_no"] for p in own_past]
    for no in sorted({n for n in numbers if numbers.count(n) > 1}, key=plan_key):
        faults.append(fault("plans", "계획 No.가 겹친다(조건 2)", 계획_No=no))
    by_id = {r["id"]: r for r in req["requests"]}

    def usable(rid, where):
        row = by_id.get(rid)
        if row is None:
            faults.append(fault(where, "요청서에 없는 요청 ID다(조건 3)", 요청_ID=rid))
        elif is_generation(row):
            faults.append(fault(where, "생성 중 요청은 계획하지 않는다(조건 3)", 요청_ID=rid))
        elif row["status"] != NORMAL:
            faults.append(fault(where, "상태가 '일반'이 아닌 요청이다(조건 3)", 요청_ID=rid, 상태=row["status"]))
    for i, row in enumerate(rows):
        for rid in row["request_ids"]:
            usable(rid, "plans[%d].request_ids" % i)
    for i, item in enumerate(plan["no_change"]):
        usable(item["request_id"], "no_change[%d].request_id" % i)
    planned = {rid for r in rows + own_past for rid in r["request_ids"]} | {n["request_id"] for n in plan["no_change"]}
    unplanned = [r["id"] for r in req["requests"] if r["status"] == NORMAL and not is_generation(r) and r["id"] not in planned]
    for rid in unplanned:
        faults.append(fault("requests", "계획 행이 없는 '일반' 요청이다(조건 4)", 요청_ID=rid))
    current = {r["plan_no"] for r in rows}
    decided = {d["plan_no"] for d in plan["decisions"]}
    for i, row in enumerate(rows):
        where = "plans[%d]" % i
        m = RELATION.fullmatch(row["relation"])
        if m.group(1) == "이어 고침" and m.group(2) not in current:
            faults.append(fault(join(where, "relation"), "가리키는 계획 No.가 없다(조건 5)", 적힌_값=row["relation"]))
        elif m.group(1) in ("대체", "취소"):
            ended = [p for p in own_past if p["plan_no"] == m.group(2)]
            if m.group(2) in current:
                faults.append(fault(join(where, "relation"), "끝낸 계획 행이 3절에 남아 있다. 6절로 옮긴다(조건 5)", 적힌_값=row["relation"]))
            elif not any(p["ended"] == m.group(1) and p["ended_by"] == row["plan_no"] for p in ended):
                faults.append(fault(join(where, "relation"), "6절에 이 행이 '%s'로 끝낸 계획 행이 없다(조건 5)" % m.group(1),
                                    적힌_값=row["relation"]))
        m = CONFLICT.fullmatch(row["conflict"])
        if m.group(1) and m.group(1) not in current:
            faults.append(fault(join(where, "conflict"), "가리키는 계획 No.가 없다(조건 5)", 계획_No=m.group(1)))
        if row["feasibility"] == DECIDE and row["plan_no"] not in decided:
            faults.append(fault(where, "'결정 필요' 행의 결정할 것(decisions) 행이 없다(조건 6)", 계획_No=row["plan_no"]))
        if row["conflict"] != "없음" and row["feasibility"] != DECIDE:
            faults.append(fault(join(where, "conflict"), "충돌이 '없음'이 아닌 행은 '결정 필요'다(조건 7)"))
        if row["nature"] not in NATURE_OF[row["feasibility"]]:
            faults.append(fault(join(where, "nature"), "수정 가능 여부와 수정 성격의 짝이 맞지 않는다(조건 8)",
                                적힌_값="%s / %s" % (row["feasibility"], row["nature"]),
                                맞아야_할_값=" · ".join(NATURE_OF[row["feasibility"]])))
        if row["feasibility"] != FEASIBLE and not is_text(row["grounds"]):
            faults.append(fault(join(where, "grounds"), "'가능'이 아닌 행의 판단 근거가 비었다(조건 9)"))
    open_decide = {r["plan_no"] for r in rows if r["feasibility"] == DECIDE}
    for i, item in enumerate(plan["decisions"]):
        if item["plan_no"] not in open_decide:
            faults.append(fault("decisions[%d].plan_no" % i, "3절 '결정 필요' 행이 아닌 계획 No.를 가리킨다(조건 6)",
                                계획_No=item["plan_no"]))
    return faults, unplanned


def prefixed(faults, what):
    return [dict(f, 자리="%s %s" % (what, f["자리"])) for f in faults]


def form_stop(message, faults, unplanned=(), hint=None):
    detail = {"형식 어긋남": faults}
    if unplanned:
        detail["계획 없는 요청"] = list(unplanned)
    return Stop(PLAN_FORM, message, hint or "'detail.형식 어긋남'의 자리를 JSON에서 고친 뒤 같은 명령을 한 번 다시 수행한다. "
                "또 걸리면 멈추고 사용자에게 알린다", detail)


def new_document(kind):
    """뼈대 JSON 을 읽는다. 뼈대의 칸이 계약 표와 다르면 스킬 쪽 실패다."""
    with open(SKELETON[kind], encoding="utf-8") as f:
        doc = json.load(f)
    table = REQUEST_DOC if kind == "수정 요청서" else PLAN_DOC
    if list(doc) != list(table):
        raise RuntimeError("뼈대 %s의 칸이 계약과 다르다: %s" % (SKELETON[kind], list(doc)))
    return doc


# ── 기준 확인 값과 입력 묶음 해시 ───────────────────────────────────────────────

def fill_basis(req, folder, rows=None):
    """수정 단계 요청의 기준 차수마다 basis_sha12 값을 채운다. 이미 적힌 값은 그대로다. 채우지 못한 (요청 ID, 차수) 목록을 돌려준다.
    생성 중 요청은 세지 않는다. 생성 중에는 설계 리포트가 답마다 바뀌어, 그때 센 값이 뒤에 더한 수정 단계 요청의 기준을 가리기 때문이다."""
    missing = []
    for row in req["requests"] if rows is None else rows:
        key = str(row["basis"])
        if is_generation(row) or key in req["basis_sha12"]:
            continue
        path = folder.get("설계 리포트", row["basis"])
        if path is None:
            missing.append((row["id"], row["basis"]))
            continue
        req["basis_sha12"][key] = sha12(path)
    req["basis_sha12"] = dict(sorted(req["basis_sha12"].items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0))
    return missing


def basis_differs(req, folder):
    """기준이 다른 행. 수정 단계 요청(삭제 제외) 가운데 기준 차수가 요청서 차수와 다르거나, 기준 확인 값이 지금 그 차수 설계 리포트와 다른 요청."""
    path = folder.get("설계 리포트", req["edition"])
    if path is None:
        return []
    now, key = sha12(path), str(req["edition"])
    return [r["id"] for r in req["requests"] if not is_generation(r) and r["status"] != DROPPED
            and (str(r["basis"]) != key or req["basis_sha12"].get(key) != now)]


def bundle_paths(folder_path, paths):
    """입력 묶음 경로. 같은 파일을 가리키는 경로는 처음 적힌 표기 하나만 남기고 글자 차례로 정렬한다."""
    seen, out = set(), []
    for spelled in paths:
        key = nfc(os.path.realpath(resolve_path(folder_path, dri.clean(spelled))))
        if key not in seen:
            seen.add(key)
            out.append(nfc(os.path.normpath(dri.clean(spelled))))
    return sorted(out)


def bundle_sha12(folder_path, paths):
    """입력 묶음 해시. 경로마다 '<경로>\\t<파일 해시 앞 12자 또는 없음>' 줄을 이은 글의 해시 앞 12자다."""
    lines = []
    for spelled in bundle_paths(folder_path, paths):
        full = resolve_path(folder_path, spelled)
        lines.append("%s\t%s" % (spelled, sha12(full) if os.path.isfile(full) else NO_FILE))
    return dri.sha12_text("\n".join(lines))


# ── 보기 ──────────────────────────────────────────────────────────────────────

def md(value):
    """표 칸 글. 세로줄과 역슬래시를 막고 줄바꿈은 <br> 로 둔다. 빈 값은 '해당 없음'이다."""
    if value is None or value == "" or value == []:
        return NONE
    text = value if isinstance(value, str) else str(value)
    return cf.esc(text).replace("\r\n", "<br>").replace("\n", "<br>").replace("\r", "<br>")


def code(path):
    return "`%s`" % path


def table(head, rows):
    """머리글과 행의 Markdown 표. 행이 없으면 '해당 없음' 한 줄이다."""
    if not rows:
        return [NONE]
    out = ["| %s |" % " | ".join(head), "|%s" % ("---|" * len(head))]
    return out + ["| %s |" % " | ".join(md(v) for v in row) for row in rows]


def count(n):
    return "%d건" % n if n else NONE


def ids_text(ids):
    return ", ".join(str(i) for i in ids)


def view_path(json_path):
    return json_path[:-len(".json")] + ".md"


def head_lines(title, json_path):
    return ["# %s" % title, "<!-- 보기: %s %s -->" % (nfc(os.path.basename(json_path)), sha12(json_path)), ""]


def held_text(mark):
    """해결·삭제 기록에 남긴 관련 계획 No.·보류 이유·해결 제안."""
    out = ["관련 계획 %s" % ", ".join(mark["plan_nos"])] if mark.get("plan_nos") else []
    out += ["%s 「%s」" % (label, mark[key]) for label, key in (("보류 이유", "hold_reason"), ("해결 제안", "proposal")) if mark.get(key)]
    return out


def mark_text(mark, label=None):
    extra = ["계획 회차 %d회" % mark["plan_round"]] if mark.get("plan_round") is not None else []
    if mark.get("decision") == REJECTED:
        extra.append("이유 「%s」" % mark["reason"] if mark.get("reason") else "이유 없음")
    extra += held_text(mark)
    return "%s %s%s" % (mark["at"], label or mark["decision"], "(%s)" % ", ".join(extra) if extra else "")


def records_text(row):
    marks = [mark_text(m) for m in row["resolutions"]]
    if row.get("dropped"):
        marks.append(mark_text(row["dropped"], "삭제"))
    return "\n".join(marks)


def source_group(source):
    m = FINDING_SOURCE.fullmatch(source)
    return "검증 분석 결과 %s" % m.group(1) if m else source


def render_request(req, json_path):
    name = OWN_NAME.fullmatch(nfc(os.path.basename(json_path))).group(1)
    rows = req["requests"]
    fixing = [r for r in rows if not is_generation(r)]
    making = [r for r in rows if is_generation(r)]
    lines = head_lines("%s 온톨로지 수정 요청서" % name, json_path)
    lines += table(("항목", "내용"), [("작성일", req["created"]), ("차수", "%d차" % req["edition"]),
                                     ("스킬 판본", req["skill_version"]),
                                     ("대상 검증 분석 결과", code(req["analysis"]) if req["analysis"] else NONE),
                                     ("수정 계획서", code(req["plan"]) if req["plan"] else NONE)])
    lines += ["", "## 1. 개요", "", "### 1.1 목적", "",
              "이 문서는 수정 요청서 JSON 원본에서 그린 읽기 전용 보기다. 생성 중 멈춤에서 받은 답과 질문, 검증 분석 뒤 받은 요청과 "
              "그 상태, 해결·삭제 기록을 요청 ID와 함께 담는다. 요청을 어떻게 고칠지는 같은 차수의 수정 계획서가 보인다.", "",
              "### 1.2 요청하는 법", "",
              "요청은 `--note`로만 더하거나 바꾼다. 이 보기를 고쳐도 요청서에 반영되지 않고, 고친 보기는 `--apply` 시작 검사에서 "
              "막힌다.", "",
              "- 요청을 더하려면 `--note <요청 문장>`이나 `--note --answers <고르기 데이터>`로 부른다.",
              "- '보류(문서 보강 필요)' 요청은 보류 이유대로 입력 문서를 바꾼 뒤 `--note --resolve <ID>`로 푼다.",
              "- '보류(어긋남 승인 필요)'와 '보류(재생성 승인 필요)' 요청은 `--note --resolve <ID> --accept`로 승인하거나 "
              "`--note --resolve <ID> --reject`로 거절한다. 거절 이유는 `--reason-file <파일>`로 줄 수 있다.",
              "- 보류 요청은 `--note --drop <ID>`로 지울 수 있다. 반영 전 '일반' 요청은 지우지 않고, 그 계획 No.를 가리키는 새 "
              "요청을 `--note`로 넣어 거둔다.", "", "## 2. 요청 요약", ""]
    groups = [("출처", s) for s in ("사람 요청", "검증 분석 결과 Error", "검증 분석 결과 Warning") + SOURCES[1:]]
    summary = [("전체", "요청", count(len(rows)))]
    summary += [(kind, value, count(sum(1 for r in rows if source_group(r["source"]) == value))) for kind, value in groups]
    summary += [("상태", s, count(sum(1 for r in rows if r["status"] == s))) for s in STATUSES]
    summary += [("반영 기록", "반영한 요청", count(len(req["applied"])))]
    lines += table(("구분", "값", "건수"), summary)
    lines += ["", "## 3. 요청 목록", "", "### 3.1 수정 단계 요청", ""]
    if fixing:
        lines += ["검증 분석 뒤 받은 요청을 요청 ID 차례로 모두 보인다. 기준은 요청을 받을 때 읽은 설계 리포트의 차수다.", ""]
    lines += table(("No.", "출처", "기준", "대상 키", "바꿀 내용", "근거", "상태", "보류 이유", "해결 제안", "해결·삭제 기록"),
                   [(r["id"], r["source"], "%d차" % r["basis"], r["target_key"], r["change"], r["reason"], r["status"],
                     r["hold_reason"], r["proposal"], records_text(r)) for r in sorted(fixing, key=lambda r: r["id"])])
    lines += ["", "### 3.2 생성 중 멈춤 요청", ""]
    if making:
        lines += ["생성 중 참고 문서 역할 가리기(①), 단계 끝 원천 확인·홉 수 상한(③~⑤), 설계안 확인(⑥) 멈춤에서 받은 답과 질문을 요청 ID 차례로 모두 보인다. 이 "
                  "요청은 계획을 거치지 않고 생성이 바로 반영했다. 「질문」 요청의 대답 칸은 스킬이 한 대답이다.", ""]
    lines += table(("No.", "출처", "기준", "멈춤", "대상 키", "바꿀 내용", "보인 선택지", "보인 기본값", "고른 값", "정한 쪽", "적용 상태",
                    "대답"),
                   [(r["id"], r["source"], "%d차" % r["basis"], "%s(%s-%d)" % (r["stop"]["label"], r["stop"]["stop"], r["stop"]["seq"]),
                     r["target_key"], r["change"], (r["shown"] or {}).get("options"), (r["shown"] or {}).get("default"),
                     r["chosen"], r["decided_by"], r["applied_state"], r["reply"]) for r in sorted(making, key=lambda r: r["id"])])
    lines += ["", "### 3.3 반영 기록", ""]
    if req["applied"]:
        lines += ["앞 차수 수정 계획서나 생성부터 다시 하기로 반영한 요청이다. 반영한 요청은 3.1절에 다시 두지 않는다.", ""]
    lines += table(("요청 ID", "반영 차수", "계획서 차수", "계획 No."),
                   [(a["id"], "%d차" % a["applied_edition"], "%d차" % a["plan_edition"], a["plan_no"]) for a in req["applied"]])
    lines += ["", "## 4. 후속 조치", ""] + request_actions(req)
    return "\n".join(lines) + "\n"


def request_actions(req):
    rows = req["requests"]
    regen = [r["id"] for r in rows if approved_regen(r)]
    holds = [r["id"] for r in rows if r["status"] in HOLDS and not approved_regen(r)]
    fixing = [r for r in rows if not is_generation(r) and r["status"] == NORMAL]
    out = []
    if regen:
        out.append("- 생성부터 다시 하기로 승인한 요청(%s)이 있다. `--create`로 같은 작업 폴더에서 생성부터 다시 한다." % ids_text(regen))
    for row in (r for r in rows if r["id"] in holds):
        out.append("- 요청 %d의 상태는 '%s'이다. %s 풀지 않고 지우는 명령은 `--note --drop %d`이다."
                   % (row["id"], row["status"], unlock_text(row), row["id"]))
    if fixing and not req["plan"]:
        out.append("- 아직 수정 계획서가 없다. `--note`가 이 요청서로 계획을 세운다.")
    elif (fixing or holds) and req["plan"]:
        out.append("- 계획과 다음 할 일은 수정 계획서 보기 `%s`에 있다." % view_path(req["plan"]))
    return out or ["- 해당 없음"]


FEASIBILITY_ROWS = ((FEASIBLE, "지금 입력과 앞 계획으로 바뀔 모습이 하나로 정해진다.", "반영한다."),
                    (DECIDE, "고칠 방향이 둘 이상이거나 대상이나 새 값을 정하지 못했다. 4절에 정할 것을 적는다.",
                     "반영하지 않고 고치기 시작을 막는다."),
                    (CANNOT, "이 스킬의 범위나 규칙으로는 할 수 없다.", "반영하지 않고 고치기 시작을 막는다."),
                    (NOTHING, "고칠 것이 없다.", "반영하지 않는다."),
                    (DEFER, "사람이 다음 차수로 미루라고 답했다.", "반영하지 않고 요청을 다음 차수 요청서로 옮긴다."))
RELATION_ROWS = (("새로", "지금 계획의 다른 행과 이어지지 않는다."),
                 ("이어 고침 P-<n>", "P-<n>이 낸 모습 위에서 고친다. P-<n>을 먼저 반영한다."),
                 ("대체 P-<n>", "P-<n>의 계획을 이 행으로 바꾼다. P-<n>은 6절로 옮긴다."),
                 ("취소 P-<n>", "새 요청이 앞 요청을 거둔다. 이 행은 '할 일 없음'이고 P-<n>은 6절로 옮긴다."))


def unlock_text(row):
    if row["status"] == NEED_DOC:
        return "보류 이유대로 입력 문서를 바꾼 뒤 푼다. 푸는 명령은 `--note --resolve %d`이다." % row["id"]
    if approved_regen(row):
        return "승인했다. `--create`로 같은 작업 폴더에서 생성부터 다시 한다."
    return "승인하는 명령은 `--note --resolve %d --accept`이고 거절하는 명령은 `--note --resolve %d --reject`이다." % (row["id"], row["id"])


def render_plan(plan, req, json_path):
    name = OWN_NAME.fullmatch(nfc(os.path.basename(json_path))).group(1)
    base, rows, past = plan["base"], sorted(plan["plans"], key=lambda r: plan_key(r["plan_no"])), plan["past_plans"]
    holds = sorted((r for r in req["requests"] if r["status"] in HOLDS), key=lambda r: r["id"])
    lines = head_lines("%s 온톨로지 수정 계획서" % name, json_path)
    lines += table(("항목", "내용"), [("작성일", plan["created"]), ("차수", "%d차" % plan["edition"]),
                                     ("스킬 판본", plan["skill_version"]), ("대상 수정 요청서", code(plan["request_file"])),
                                     ("기준 설계 리포트", code(base["design_report"])), ("기준 정의 문서", code(base["definition"])),
                                     ("기준 검증 분석 결과", code(base["analysis"])),
                                     ("CQ 문서", ", ".join(code(p) for p in base["cq"])),
                                     ("입력 문서", ", ".join(code(p) for p in base["inputs"])),
                                     ("계획 회차", "%d회" % plan["plan_round"])])
    lines += ["", "## 1. 개요", "", "### 1.1 목적", "",
              "이 문서는 수정 계획서 JSON 원본에서 그린 읽기 전용 보기다. 같은 차수 수정 요청서의 수정 단계 요청을 어떻게 고칠지, "
              "고칠 수 있는지, 영향 범위와 바뀔 모습, 앞 계획과의 관계를 보인다. `--apply`는 이 계획서대로 고친다.", "",
              "### 1.2 판단 기준", "", "수정 가능 여부는 아래 다섯 값 가운데 하나다.", ""]
    lines += table(("값", "뜻", "고치기 처리"), FEASIBILITY_ROWS)
    lines += ["", "앞 계획과의 관계는 아래 네 값 가운데 하나다.", ""] + table(("값", "뜻"), RELATION_ROWS)
    lines += ["", "### 1.3 계획을 고치는 법", "",
              "계획은 `--note`로만 고친다. 정할 것의 답, 바꿀 것, 거둘 것은 `--note`로 요청하고, 보류 요청은 `--note --resolve <ID>`로 "
              "풀거나 `--note --drop <ID>`로 지운다. 이 보기나 JSON을 손으로 고치면 계획 기준 확인 값과 맞지 않아 `--apply` 시작 "
              "검사가 막는다.", "", "## 2. 계획 요약", ""]
    lines += table(("수정 가능 여부", "3절 수정 계획", "6절 지난 계획"),
                   [(v, count(sum(1 for r in rows if r["feasibility"] == v)), count(sum(1 for p in past if p["feasibility"] == v)))
                    for v in FEASIBILITY])
    lines += [""] + table(("보류 상태", "건수"), [(s, count(sum(1 for r in holds if r["status"] == s))) for s in HOLDS])
    lines += ["", "계획 행 없이 끝낸 요청은 %s." % ("%d건이다" % len(plan["no_change"]) if plan["no_change"] else "없다"),
              "", "## 3. 수정 계획", ""]
    if rows:
        lines += ["지금 계획을 계획 No. 차례로 모두 보인다. 요청 No.는 수정 요청서의 요청 ID다.", ""]
    lines += table(("계획 No.", "요청 No.", "수정 가능 여부", "수정 성격", "설계 리포트 자리", "정의 문서 자리", "바뀔 모습", "충돌",
                    "앞 계획과의 관계", "답", "판단 근거"),
                   [(r["plan_no"], " · ".join(str(i) for i in r["request_ids"]), r["feasibility"], r["nature"], r["report_places"],
                     r["definition_places"], r["after"], r["conflict"], r["relation"], r["answer"], r["grounds"]) for r in rows])
    extra = [r for r in rows if r.get("rename") or r.get("chained")]
    if extra:
        lines += ["", "아래 계획 행은 이름 바꿈이나 연쇄 대상을 함께 반영한다. 이 값은 설계 리포트 12절 앞 값·뒤 값·연쇄 대상 칸에 그대로 "
                  "그려진다.", ""]
        lines += table(("계획 No.", "앞 이름", "뒤 이름", "연쇄 대상"),
                       [(r["plan_no"], (r.get("rename") or {}).get("before"), (r.get("rename") or {}).get("after"), r.get("chained"))
                        for r in extra])
    if plan["no_change"]:
        lines += ["", "아래 요청은 계획 행 없이 끝냈다.", ""]
        lines += ["- 요청 %d. %s" % (n["request_id"], n["note"]) for n in sorted(plan["no_change"], key=lambda n: n["request_id"])]
    lines += ["", "## 4. 결정할 것", ""]
    decisions = sorted(plan["decisions"], key=lambda d: plan_key(d["plan_no"]))
    if decisions:
        lines += ["3절 '결정 필요' 행마다 정할 것과 선택지, 선택지별 영향을 보인다. 답은 `--note`로 준다.", ""]
    lines += table(("계획 No.", "정할 것", "선택지", "선택지별 영향"),
                   [(d["plan_no"], d["question"], "\n".join(d["options"]), d["effects"]) for d in decisions])
    lines += ["", "## 5. 보류 요청", ""]
    if holds:
        lines += ["수정 요청서의 보류 요청을 요청 ID 차례로 모두 보인다. 보류 요청은 계획 행이 없다. '보류(재생성 승인 필요)' "
                  "요청의 보류 이유에는 다시 가린 역할과 근거, ①부터 다시 해야 하는 이유가 있다.", ""]
    lines += table(("요청 ID", "상태", "대상 키", "보류 이유", "풀리는 길", "해결 제안"),
                   [(r["id"], r["status"], r["target_key"], r["hold_reason"], unlock_text(r), r["proposal"]) for r in holds])
    lines += ["", "## 6. 지난 계획", ""]
    if past:
        lines += ["3절에서 대체·취소·다시 계획으로 끝난 행과, 앞 차수 계획서에서 반영한 행을 보인다. 반영한 행의 계획 No.는 앞 차수 "
                  "계획서의 번호다.", ""]
    lines += table(("계획 No.", "요청 No.", "수정 가능 여부", "바뀔 모습", "끝난 까닭", "끝낸 계획 No."),
                   [(past_number(p), " · ".join(str(i) for i in p["request_ids"]), p["feasibility"], p["after"], p["ended"],
                     p["ended_by"]) for p in past])
    lines += ["", "## 7. 후속 조치", ""] + plan_actions(plan, req)
    return "\n".join(lines) + "\n"


def past_number(row):
    m = APPLY_MARK.fullmatch(row["ended_by"]) if row["ended"] == REFLECTED else None
    return "%d차 %s" % (int(m.group(1)) - 1, row["plan_no"]) if m else row["plan_no"]


def plan_actions(plan, req):
    rows, requests = plan["plans"], req["requests"]
    regen = [r["id"] for r in requests if approved_regen(r)]
    holds = [r["id"] for r in requests if r["status"] in HOLDS and not approved_regen(r)]
    planned = {i for r in rows + [p for p in plan["past_plans"] if p["ended"] != REFLECTED] for i in r["request_ids"]}
    planned |= {n["request_id"] for n in plan["no_change"]}
    unplanned = [r["id"] for r in requests if r["status"] == NORMAL and not is_generation(r) and r["id"] not in planned]
    kinds = {r["feasibility"] for r in rows}
    out = []
    if regen:
        out.append("- 생성부터 다시 하기로 승인한 요청(%s)이 있다. `--create`로 같은 작업 폴더에서 생성부터 다시 한다. 그동안 "
                   "`--apply`는 시작하지 않는다." % ids_text(regen))
    if unplanned:
        out.append("- 계획이 없는 요청(%s)이 있다. `--note`가 계획을 세운다." % ids_text(unplanned))
    if DECIDE in kinds:
        out.append("- 4절의 정할 것을 `--note`로 답해야 한다.")
    if CANNOT in kinds:
        out.append("- '수정 불가' 행의 요청을 `--note`로 거두거나 바꿔야 한다.")
    if holds:
        out.append("- 보류 요청(%s)이 있다. 보류 이유대로 입력을 바꾸거나 승인·거절을 정한 뒤 `--note --resolve <ID>`로 풀거나 "
                   "`--note --drop <ID>`로 지울 수 있다." % ids_text(holds))
    if FEASIBLE in kinds and not regen and not unplanned and not kinds & set(BLOCKING):
        out.append("- `--apply`로 계획대로 고칠 수 있다.")
    return out or ["- 반영할 계획 행이 없다. 고칠 것이 있으면 `--note`로 요청한다."]


def write_views(req, req_path, plan=None, plan_path=None):
    """두 보기를 그려 쓰고 쓴 경로 목록을 돌려준다."""
    written = []
    if write_text(view_path(req_path), render_request(req, req_path)):
        written.append(view_path(req_path))
    if plan is not None and write_text(view_path(plan_path), render_plan(plan, req, plan_path)):
        written.append(view_path(plan_path))
    return written


def write_json(doc, path):
    return write_text(path, dump(doc))


# ── 12절 보기 ─────────────────────────────────────────────────────────────────

def log_cell(value):
    return md(masked(value) if isinstance(value, str) else value)


def generation_row(r):
    shown = r["shown"]
    return {"No.": r["id"], "멈춤": r["stop"]["label"], "대상": r["target_key"], "선택지": shown["options"],
            "기본값": shown["default"], "근거": shown["grounds"], "고른 값": r["chosen"], "앞 값": r["before"] or NONE,
            "뒤 값": r["after"] or NONE, "연쇄 대상": r["chained"] or NONE, "원문": quoted(r["change"]) or NONE,
            "정한 쪽": r["decided_by"], "적용 상태": r["applied_state"]}


def plan_row(k, p, requests):
    asked = [requests[i] for i in p["request_ids"] if i in requests]
    said = [quoted(r["change"]) for r in asked if r["source"] == HUMAN]
    rename = p.get("rename") or {}
    human = any(r["source"] == HUMAN for r in asked) or p["answer"] != NONE
    return {"No.": "%d차 %s" % (k, p["plan_no"]), "멈춤": "수정 계획(%d차)" % (k + 1), "대상": p["report_places"], "선택지": NONE,
            "기본값": NONE, "근거": "수정 계획 %d차 %s" % (k, p["plan_no"]), "고른 값": p["after"],
            "앞 값": rename.get("before") or NONE, "뒤 값": rename.get("after") or NONE, "연쇄 대상": p.get("chained") or NONE,
            "원문": " / ".join(s for s in said if s) or NONE,
            "정한 쪽": "사람 수정 · 수정 계획" if human else "사람 · 수정 계획", "적용 상태": "적용"}


def is_separator(line):
    cells = cf.split_row(line.strip())
    return bool(cells) and all(re.fullmatch(r":?-+:?", c or "") for c in cells)


def replace_log_body(text, rep, rows):
    """12절 첫 표의 몸통 줄만 rows 로 바꾼 글. 머리글과 그 밖의 줄은 바이트 그대로다."""
    span = dri.section_span(rep, LOG_SECTION)
    if span is None:
        raise Stop(PLAN_INPUT, "설계 리포트에 12절(결정 기록)이 없다", detail={"파일": rep.path})
    lines = text.splitlines(keepends=True)
    start, end = span
    head = next((i for i in range(start, min(end, len(lines))) if lines[i].strip().startswith("|")), None)
    if head is None or head + 1 >= len(lines) or not is_separator(lines[head + 1]):
        raise Stop(PLAN_INPUT, "설계 리포트 12절에 결정 기록 표 머리글이 없다", detail={"파일": rep.path})
    names = cf.split_row(lines[head].strip())
    unknown, missing = [c for c in names if c not in LOG_COLUMNS], [c for c in LOG_COLUMNS if c not in names]
    if unknown or missing:
        raise Stop(PLAN_INPUT, "설계 리포트 12절 표 머리글이 정해진 칸과 다르다",
                   detail={"파일": rep.path, "모르는 칸": unknown, "빠진 칸": missing})
    nl = "\r\n" if lines[head].endswith("\r\n") else "\n"
    first = head + 2
    last = first
    while last < len(lines) and lines[last].strip().startswith("|"):
        last += 1
    new = ["| %s |%s" % (" | ".join(log_cell(row[c]) for c in names), nl) for row in rows]
    if new and not lines[head + 1].endswith(("\n", "\r")):
        lines[head + 1] += nl
    if new and last == len(lines) and last > first and not lines[last - 1].endswith(("\n", "\r")):
        new[-1] = new[-1][:-len(nl)]
    return "".join(lines[:first] + new + lines[last:])


# ── 명령 ──────────────────────────────────────────────────────────────────────

def load_request(path, edition, what="수정 요청서를", hold_hash=False):
    req = load_json(path, what)
    faults = request_faults(req, edition, hold_hash)
    if faults:
        raise form_stop("수정 요청서의 형식이 맞지 않아 진행하지 않았다", prefixed(faults, "수정 요청서"))
    return req


def request_files(folder, upto=None):
    """작업 폴더 요청서 [(차수, 경로, JSON)]. upto 를 주면 그 차수까지다."""
    out = []
    for n in folder.editions("수정 요청서"):
        if upto is None or n <= upto:
            path = folder.get("수정 요청서", n)
            out.append((n, path, load_request(path, n)))
    return out


def next_id(folder):
    used = [0]
    for n in folder.editions("수정 요청서"):
        req = load_json(folder.get("수정 요청서", n), "수정 요청서를")
        for key in ("requests", "applied"):
            used += [r.get("id") for r in req.get(key) or [] if isinstance(r, dict) and is_int(r.get("id"), 1)]
    return max(used) + 1


def cmd_add(args):
    req_path = os.path.abspath(args.request_json)
    name, n = own_name(req_path, "요청")
    folder_path = os.path.dirname(req_path)
    ensure_no_old(folder_path)
    folder = Folder(folder_path, name)
    ensure_carried(folder)
    rows = load_rows(args.rows)
    analysis = None
    if args.analysis:
        if not os.path.isfile(args.analysis):
            raise Stop(PLAN_INPUT, "검증 분석 결과를 찾지 못했다", detail={"파일": args.analysis})
        analysis = stored_path(folder_path, args.analysis)
    if os.path.exists(req_path):
        req = load_request(req_path, n)
    else:
        req = new_document("수정 요청서")
        req.update(created=today(), edition=n, skill_version=rc.SKILL_VERSION, analysis=analysis,
                   plan=stored_path(folder_path, folder.get("수정 계획서", n)) if folder.get("수정 계획서", n) else None)
    notes = {}
    if analysis and req["analysis"] is None:
        req["analysis"] = analysis
    elif analysis and req["analysis"] != analysis:
        notes["대상 검증 분석 결과"] = "요청서에 이미 적힌 값을 그대로 두었다"
    first = next_id(folder)
    faults, hidden, fresh = [], [], []
    for i, raw in enumerate(rows):
        where = "rows[%d]" % i
        if not isinstance(raw, dict):
            faults.append(fault(where, "객체가 아니다"))
            continue
        if "id" in raw:
            faults.append(fault(join(where, "id"), "요청 ID는 스크립트가 매긴다. 행에 적지 않는다"))
        for key in raw:
            if key not in REQUEST_ROW:
                faults.append(fault(join(where, key), "계약에 없는 칸이다"))
        row = {key: raw.get(key, [] if key == "resolutions" else None) for key in REQUEST_ROW}
        row["id"] = first + len(fresh)
        if raw.get("status") == DROPPED:
            faults.append(fault(join(where, "status"), "새 요청은 '삭제'로 더하지 않는다. 보류 요청은 '--note --drop <ID>'로 지운다"))
        if row["resolutions"]:
            faults.append(fault(join(where, "resolutions"), "새 요청에는 해결 기록을 적지 않는다"))
        for key, value in list(row.items()):
            cleaned = value if key in HASH_KEYS else mask_value(value)
            if cleaned != value:
                hidden.append({"요청 ID": row["id"], "칸": key, "패턴": found_patterns(value)})
                row[key] = cleaned
        request_row_faults(row, where, n, faults)
        fresh.append(row)
    if faults:
        raise form_stop("수정 요청서에 더할 행의 형식이 맞지 않아 더하지 않았다", faults)
    req["requests"].extend(fresh)
    for rid, basis in fill_basis(req, folder, fresh):
        faults.append(fault("rows", "기준 차수의 설계 리포트가 작업 폴더에 없다", 요청_ID=rid, 기준=basis))
    faults += prefixed(option_basis_faults({"requests": fresh}, folder), "수정 요청서")
    faults += prefixed(request_faults(req, n, coverage=not faults), "수정 요청서")
    if faults:
        raise form_stop("수정 요청서에 더할 행의 형식이 맞지 않아 더하지 않았다", faults)
    written = [req_path] if write_json(req, req_path) else []
    written += write_views(req, req_path)
    ids = [r["id"] for r in fresh]
    detail = {"매긴 ID": ids, "기준이 다른 행": basis_differs(req, folder), "가린 개인정보": hidden, "요청서": req_path,
              "쓴 파일": written}
    detail.update(notes)
    return (None, "수정 요청서에 요청 %d건을 더했다(요청 ID %s)" % (len(ids), ids_text(ids)) if ids else "더할 요청이 없었다",
            "매긴 요청 ID로 계획을 세운다. '기준이 다른 행'은 대상을 지금 설계 리포트와 다시 대조한다", detail, EXIT_PASS)


def mask_value(value):
    if isinstance(value, str):
        return masked(value)
    if isinstance(value, dict):
        return {k: v if k in HASH_KEYS else mask_value(v) for k, v in value.items()}
    if isinstance(value, list):
        return [mask_value(v) for v in value]
    return value


def found_patterns(value):
    names = set()
    if isinstance(value, str):
        names.update(mask(value)[1])
    elif isinstance(value, dict):
        for v in value.values():
            names.update(found_patterns(v))
    elif isinstance(value, list):
        for v in value:
            names.update(found_patterns(v))
    return [p for p in PII_ORDER if p in names]


def load_rows(path):
    try:
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)
    except FileNotFoundError:
        raise Stop(PLAN_INPUT, "더할 행 파일을 찾지 못했다", detail={"파일": path})
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise Stop(PLAN_INPUT, "더할 행 파일을 읽지 못했다", detail={"파일": path, "까닭": str(e)})
    if not isinstance(rows, list):
        raise Stop(PLAN_INPUT, "더할 행 파일이 요청 행 객체의 JSON 목록이 아니다", detail={"파일": path})
    return rows


def cmd_log(args):
    rep_path = os.path.abspath(args.report)
    m = REPORT_NAME.fullmatch(nfc(os.path.basename(rep_path)))
    if not m:
        raise Stop(PLAN_INPUT, "설계 리포트 파일 이름이 정해진 형식이 아니다",
                   detail={"파일": rep_path, "맞아야 할 이름": "<이름>-온톨로지-설계-리포트-<N>차.md"})
    folder_path = os.path.dirname(rep_path)
    ensure_no_old(folder_path)
    folder = Folder(folder_path, m.group(1))
    rep = read_design_report(rep_path)
    e = rep.round_no()
    files = request_files(folder, upto=e)
    latest, by_edition, applied = {}, {}, {}
    for k, _, req in files:
        by_edition[k] = {r["id"]: r for r in req["requests"]}
        latest.update(by_edition[k])
        applied[k] = {(a["plan_edition"], a["plan_no"]) for a in req["applied"]}
    starts = [r["basis"] for r in latest.values() if is_generation(r) and r["basis"] <= e]
    g = max(starts, default=1)
    asked = sorted((r for r in latest.values() if is_generation(r) and r["basis"] == g and drawn_request(r)
                    and r["source"] != QUESTION), key=lambda r: r["id"])
    rows = [generation_row(r) for r in asked]
    drawn = []
    for k in range(g, e):
        path = folder.get("수정 계획서", k)
        if path is None:
            continue
        plan = load_json(path, "수정 계획서를")
        faults = plan_shape_faults(plan, k)
        if faults:
            raise form_stop("수정 계획서의 형식이 맞지 않아 12절을 그리지 않았다", prefixed(faults, nfc(os.path.basename(path))))
        chosen = [p for p in plan["plans"] if p["feasibility"] == FEASIBLE and p["report_places"] != NONE]
        if k < e - 1:  # 검증만 모드가 올린 차수에는 반영하지 않은 계획서가 남으므로, 반영 기록이 있는 행만 그린다
            chosen = [p for p in chosen if (k, p["plan_no"]) in applied.get(k + 1, set())]
        requests = dict(latest)
        requests.update(by_edition.get(k, {}))
        for p in sorted(chosen, key=lambda p: plan_key(p["plan_no"])):
            rows.append(plan_row(k, p, requests))
            drawn.append("%d차 %s" % (k, p["plan_no"]))
    text = read_raw(rep_path)
    written = [rep_path] if write_text(rep_path, replace_log_body(text, rep, rows)) else []
    detail = {"생성 시작 차수": g, "그린 행": len(rows), "요청 행": [r["id"] for r in asked], "계획 행": drawn,
              "설계 리포트": rep_path, "쓴 파일": written}
    return (None, "설계 리포트 12절에 %d행을 그렸다" % len(rows), "12절은 손으로 고치지 않는다. 바꿀 값은 요청서에서 고친 뒤 다시 그린다",
            detail, EXIT_PASS)


class PlanCase:
    """계획서 하나와 그 짝(요청서, 기준 산출물, CQ 문서, 입력 문서). 읽지 못하면 PLAN_INPUT, 앞 판이면 OLD_OUTPUT_REGENERATE."""

    def __init__(self, plan_path):
        self.plan_path = os.path.abspath(plan_path)
        self.name, self.n = own_name(self.plan_path, "계획")
        self.folder_path = os.path.dirname(self.plan_path)
        ensure_no_old(self.folder_path)
        self.folder = Folder(self.folder_path, self.name)
        ensure_carried(self.folder)
        self.plan = load_json(self.plan_path, "수정 계획서를")
        located = []
        check_object({k: self.plan.get(k) for k in ("request_file", "base")}, {"request_file": TEXT, "base": OBJECT}, "", located)
        if not located:
            check_object(self.plan["base"], BASE, "base", located)
        if located:
            raise form_stop("수정 계획서의 짝 파일 칸이 맞지 않아 진행하지 않았다", prefixed(located, "수정 계획서"))
        faults = []
        self.req_path = resolve_path(self.folder_path, self.plan["request_file"])
        try:
            word_name = own_name(self.req_path, "요청")
        except Stop:
            word_name = None
        if word_name != (self.name, self.n) or os.path.dirname(os.path.abspath(self.req_path)) != self.folder_path:
            faults.append(fault("수정 계획서 request_file", "같은 작업 폴더의 같은 차수 수정 요청서가 아니다", 적힌_값=self.plan["request_file"]))
        self.req = load_json(self.req_path, "수정 요청서를")
        base = self.plan["base"]
        self.base = {"설계 리포트": resolve_path(self.folder_path, base["design_report"]),
                     "정의 문서": resolve_path(self.folder_path, base["definition"]),
                     "검증 분석 결과": resolve_path(self.folder_path, base["analysis"])}
        self.cq = [(p, resolve_path(self.folder_path, p)) for p in base["cq"]]
        self.inputs = [(p, resolve_path(self.folder_path, p)) for p in base["inputs"]]
        self.rep = read_design_report(self.base["설계 리포트"])
        if not os.path.isfile(self.base["정의 문서"]):
            raise Stop(PLAN_INPUT, "기준 정의 문서를 찾지 못했다", detail={"파일": self.base["정의 문서"]})
        analysis_round = read_analysis(self.base["검증 분석 결과"])
        if self.rep.round_no() != self.n:
            faults.append(fault("수정 계획서 base.design_report", "계획서 차수의 설계 리포트가 아니다", 적힌_값=base["design_report"]))
        own_definition = self.folder.get("정의 문서", self.n)
        if own_definition is None or not same_file(own_definition, self.base["정의 문서"]):
            faults.append(fault("수정 계획서 base.definition", "계획서 차수의 정의 문서가 아니다", 적힌_값=base["definition"]))
        if analysis_round != self.n:
            faults.append(fault("수정 계획서 base.analysis", "계획서 차수의 검증 분석 결과가 아니다", 적힌_값=base["analysis"]))
        self.pair_faults = faults + self.base_input_faults()
        highest = self.folder.highest("검증 분석 결과")
        if highest is not None and highest != self.n:
            raise Stop(PLAN_STALE, "계획서 차수보다 높은 차수 검증 분석 결과가 있어 이 계획을 쓰지 않는다",
                       hint="가장 높은 차수 검증 분석 결과로 '--note'를 다시 불러 계획을 세운다",
                       detail={"가장 높은 검증 분석 결과": self.folder.get("검증 분석 결과", highest), "계획서 차수": self.n})

    def base_input_faults(self):
        """계획서 base.cq·base.inputs 를 기준 설계 리포트와 대조한다. 문서 정보 표 'CQ 문서' 행 경로는 모두 base.cq 에, 입력 확인 값
        묶음의 그 밖의 경로는 모두 base.inputs 에 있어야 한다. 계획 기준 확인 값이 base 에 적힌 파일만 세기 때문이다."""
        def key(path):
            return nfc(os.path.realpath(resolve_path(self.folder_path, dri.clean(path))))
        values = self.rep.input_values()
        if values is None:
            return [fault("수정 계획서 base.design_report", "기준 설계 리포트에 입력 확인 값 묶음이 없다", 적힌_값=self.plan["base"]["design_report"])]
        cq_docs = {key(p): p for p in self.rep.info_paths("CQ 문서")}
        others = {key(p): p for p in values if key(p) not in cq_docs}
        base_cq = {key(p): p for p in self.plan["base"]["cq"]}
        base_inputs = {key(p): p for p in self.plan["base"]["inputs"]}
        faults = [fault("수정 계획서 base.cq", "기준 설계 리포트의 CQ 문서가 없다", 경로=p) for k, p in cq_docs.items() if k not in base_cq]
        faults += [fault("수정 계획서 base.inputs", "기준 설계 리포트 입력 확인 값 묶음의 입력 문서가 없다", 경로=p)
                   for k, p in others.items() if k not in base_inputs]
        faults += [fault("수정 계획서 base.cq", "기준 설계 리포트의 CQ 밖 입력이다. base.inputs 에 적는다", 경로=p)
                   for k, p in base_cq.items() if k in others]
        faults += [fault("수정 계획서 base.inputs", "기준 설계 리포트의 CQ 문서다. base.cq 에 적는다", 경로=p)
                   for k, p in base_inputs.items() if k in cq_docs]
        return faults

    def hold_paths(self):
        """보류 때 입력 묶음 경로. 기준 설계 리포트 입력 확인 값 묶음의 경로와 계획서 base.cq·base.inputs 다."""
        return bundle_paths(self.folder_path, list(self.rep.input_values() or {}) + [p for p, _ in self.cq + self.inputs])

    def form_faults(self, hold_hash, coverage=True):
        faults = list(self.pair_faults)
        faults += prefixed(request_faults(self.req, self.n, hold_hash, coverage), "수정 요청서")
        shape = plan_shape_faults(self.plan, self.n)
        faults += prefixed(shape, "수정 계획서")
        unplanned = []
        if not shape and not request_faults(self.req, self.n, coverage=False):
            more, unplanned = plan_condition_faults(self.plan, self.req)
            faults += prefixed(more, "수정 계획서")
        if isinstance(self.req.get("plan"), str) and resolve_path(self.folder_path, self.req["plan"]) != self.plan_path:
            faults.append(fault("수정 요청서 plan", "같은 차수 수정 계획서를 가리키지 않는다", 적힌_값=self.req["plan"]))
        faults += prefixed(option_basis_faults(self.req, self.folder), "수정 요청서")
        return faults, unplanned

    def basis_values(self):
        """계획 기준 확인 값. CQ 문서나 입력 문서가 없어졌으면 그 값은 '없음'이다(검증 분석 뒤 뺀 입력)."""
        values = {"계획서": canonical_sha12(self.plan), "수정 요청서": sha12(self.req_path)}
        for label in ("설계 리포트", "정의 문서", "검증 분석 결과"):
            values[label] = sha12(self.base[label])
        for what, pairs in (("CQ 문서", self.cq), ("입력 문서", self.inputs)):
            for spelled, full in pairs:
                values["%s %s" % (what, spelled)] = sha12(full) if os.path.isfile(full) else NO_FILE
        return values

    def blocking(self):
        rows = [{"계획 No.": r["plan_no"], "수정 가능 여부": r["feasibility"]}
                for r in sorted(self.plan["plans"], key=lambda r: plan_key(r["plan_no"])) if r["feasibility"] in BLOCKING]
        regen = [{"요청 ID": r["id"], "까닭": "생성부터 다시 하기로 승인한 재생성 요청이다", "코드": PLAN_REGENERATE}
                 for r in self.req["requests"] if approved_regen(r)]
        return regen + rows


def cmd_record(args):
    case = PlanCase(args.plan)
    req, plan = case.req, case.plan
    gaps = []
    if not request_faults(req, case.n, coverage=False):
        if req["plan"] is None:
            req["plan"] = stored_path(case.folder_path, case.plan_path)
        gaps = fill_basis(req, case.folder)
        holds = [r for r in req["requests"] if r["status"] == NEED_DOC and r["hold_input_sha12"] is None]
        if holds:
            paths = case.hold_paths()
            for row in holds:
                row["hold_input_paths"], row["hold_input_sha12"] = paths, bundle_sha12(case.folder_path, paths)
    faults, unplanned = case.form_faults(hold_hash=True, coverage=not gaps)
    for rid, basis in gaps:
        faults.append(fault("수정 요청서 basis_sha12", "기준 확인 값이 없고 그 차수 설계 리포트도 작업 폴더에 없다", 요청_ID=rid, 기준=basis))
    if faults:
        raise form_stop("수정 계획서의 형식이 맞지 않아 기록하지 않았다", faults, unplanned)
    written = [case.req_path] if write_json(req, case.req_path) else []
    plan["basis_sha12"] = case.basis_values()
    if write_json(plan, case.plan_path):
        written.append(case.plan_path)
    written += write_views(req, case.req_path, plan, case.plan_path)
    blocking = case.blocking()
    feasible = [r["plan_no"] for r in sorted(plan["plans"], key=lambda r: plan_key(r["plan_no"])) if r["feasibility"] == FEASIBLE]
    detail = {"막는 행": blocking, "가능 행": feasible, "기준이 다른 행": basis_differs(req, case.folder),
              "보류 요청": [{"요청 ID": r["id"], "상태": r["status"]} for r in req["requests"] if r["status"] in HOLDS],
              "계획 없는 요청": [], "요청서": case.req_path, "계획서": case.plan_path, "쓴 파일": written}
    message = "수정 계획을 기록했다(막는 행 %d건)" % len(blocking) if blocking else "수정 계획을 기록했다"
    hint = ("'막는 행'을 사람에게 보이고 '--note'로 답하거나 승인·거절하게 안내한다" if blocking else
            "'가능' 행이 있으면 '--apply'로 고칠 수 있다고 알린다")
    return None, message, hint, detail, EXIT_PASS


def cmd_check(args):
    case = PlanCase(args.plan)
    plan, req = case.plan, case.req
    recorded = plan.get("basis_sha12")
    if not isinstance(recorded, dict) or not recorded:
        raise Stop(PLAN_STALE, "계획을 기록하지 않아 고치기를 시작하지 않았다",
                   hint="'--note'로 계획을 세우고 'record'로 기록한 뒤 다시 부른다", detail={"바뀐 파일": ["계획 기준 확인 값 없음"]})
    now = case.basis_values()
    changed = [k for k in list(now) + [k for k in recorded if k not in now] if now.get(k) != recorded.get(k)]
    views = []
    if not request_faults(req, case.n, True) and not plan_shape_faults(plan, case.n):
        for label, path, text in (("수정 요청서 보기", view_path(case.req_path), render_request(req, case.req_path)),
                                  ("수정 계획서 보기", view_path(case.plan_path), render_plan(plan, req, case.plan_path))):
            try:
                same = read_raw(path) == text
            except (OSError, UnicodeDecodeError):
                same = False
            if not same:
                views.append(label)
    if changed or views:
        detail = {"바뀐 파일": changed + views}
        if views:
            detail["보기"] = VIEW_ONLY
        raise Stop(PLAN_STALE, "계획을 기록한 뒤 계획서·요청서·보기·앞 차수 산출물·CQ 문서·입력 문서가 바뀌었다",
                   hint="'--note'로 계획을 다시 세운다. 보기를 지운 것뿐이면 'view'로 다시 그린 뒤 다시 부른다", detail=detail)
    exists = [p for p in (case.folder.get("설계 리포트", case.n + 1), case.folder.get("정의 문서", case.n + 1)) if p]
    if exists:
        raise Stop(APPLY_OUTPUT_EXISTS, "다음 차수 설계 리포트나 정의 문서가 이미 있어 고치기를 시작하지 않았다",
                   hint="그 파일을 '<작업 폴더>/보관/<날짜>/'로 옮긴 뒤 '--apply'를 다시 부르게 안내한다", detail={"있는 파일": exists})
    faults, unplanned = case.form_faults(hold_hash=True)
    if faults:
        raise form_stop("수정 계획서의 형식이 맞지 않아 고치기를 시작하지 않았다", faults, unplanned,
                        hint="'--note'로 계획서를 고치고 'record'로 기록한 뒤 다시 부른다")
    blocking = case.blocking()
    detail = {"막는 행": blocking}
    if any(b.get("코드") == PLAN_REGENERATE for b in blocking):
        raise Stop(PLAN_REGENERATE, "생성부터 다시 하기로 승인한 요청이 있어 계획대로 고치기를 시작하지 않았다",
                   hint="'--create'로 같은 작업 폴더에서 생성부터 다시 하게 안내한다", detail=detail)
    if blocking:
        raise Stop(PLAN_UNRESOLVED, "답이 없는 결정 필요 행이나 수정 불가 행이 남아 고치기를 시작하지 않았다",
                   hint="'막는 행'을 사람에게 보이고 '--note'로 답하거나 거두게 안내한다", detail=detail)
    feasible = [r["plan_no"] for r in sorted(plan["plans"], key=lambda r: plan_key(r["plan_no"])) if r["feasibility"] == FEASIBLE]
    if not feasible:
        raise Stop(PLAN_EMPTY, "반영할 계획 행이 없어 고치기를 시작하지 않았다",
                   hint="고칠 것이 있으면 '--note'로 요청하게 안내한다", detail=detail)
    holds = [{"요청 ID": r["id"], "상태": r["status"]} for r in req["requests"] if r["status"] in HOLDS]
    return (None, "계획대로 고치기를 시작해도 된다", "'--apply' 차례 2로 간다",
            {"가능 행": feasible, "막는 행": [], "보류 요청": holds}, EXIT_PASS)


def carry_source(args):
    """carry 의 첫 인자. --no-apply 면 요청서 N차, 아니면 계획서 N차다(결정 134). (이름, N, 폴더 경로, 계획서 또는 None, 요청서)."""
    path = os.path.abspath(args.source)
    m = OWN_NAME.fullmatch(nfc(os.path.basename(path)))
    word = "요청" if args.no_apply else "계획"
    if m is None or m.group(2) != word:
        why = ("'--no-apply'는 옮길 요청이 든 요청서를 받는다" if args.no_apply else
               "반영 기록은 계획서의 계획 행에서 나오므로 '--no-apply'가 없으면 계획서를 받는다")
        raise Stop(PLAN_INPUT, "옮길 원본 파일이 이 옮기기가 받는 문서가 아니다. %s" % why,
                   detail={"파일": path, "맞아야 할 이름": "<이름>-온톨로지-수정-%s-<N>차.json" % word})
    name, n = own_name(path, word)
    folder_path = os.path.dirname(path)
    ensure_no_old(folder_path)
    if args.no_apply:
        return name, n, folder_path, None, load_request(path, n)
    plan = load_json(path, "수정 계획서를")
    faults = plan_shape_faults(plan, n)
    if faults:
        raise form_stop("수정 계획서의 형식이 맞지 않아 옮기지 않았다", prefixed(faults, "수정 계획서"))
    req = load_request(resolve_path(folder_path, plan["request_file"]), n)
    faults = plan_condition_faults(plan, req)[0]  # 반영 기록은 계획 행에서 나오므로 조건이 어긋난 계획서로는 쓰지 않는다
    if faults:
        raise form_stop("수정 계획서의 조건이 맞지 않아 옮기지 않았다", prefixed(faults, "수정 계획서"))
    return name, n, folder_path, plan, req


def cmd_carry(args):
    name, n, folder_path, plan, req = carry_source(args)
    folder = Folder(folder_path, name)
    to_path = os.path.abspath(args.to)
    if own_name(to_path, "요청") != (name, n + 1) or os.path.dirname(to_path) != folder_path:
        raise Stop(PLAN_INPUT, "옮길 요청서가 같은 작업 폴더의 다음 차수 요청서가 아니다",
                   detail={"파일": to_path, "맞아야 할 이름": nfc(os.path.basename(folder.target("수정 요청서", n + 1)))})
    if not os.path.isfile(args.analysis):
        raise Stop(PLAN_INPUT, "다음 차수 검증 분석 결과를 찾지 못했다", detail={"파일": args.analysis})
    moving = carried_rows(req["requests"], deferred_ids(folder, n))
    reflected = [] if args.no_apply else sorted((r for r in plan["plans"] if r["feasibility"] == FEASIBLE), key=lambda r: plan_key(r["plan_no"]))
    applied = [{"id": i, "applied_edition": n + 1, "plan_edition": n, "plan_no": r["plan_no"]} for r in reflected for i in r["request_ids"]]
    detail = {"옮긴 요청": [r["id"] for r in moving], "반영한 요청": [{"요청 ID": a["id"], "계획 No.": a["plan_no"]} for a in applied]}
    if not moving and not applied:
        detail["쓴 파일"] = []
        return None, "옮길 요청도 반영한 요청도 없어 파일을 만들지 않았다", "결과 보고로 간다", detail, EXIT_PASS
    next_plan_path = folder.target("수정 계획서", n + 1)
    if os.path.exists(to_path):
        nxt = load_request(to_path, n + 1)
    else:
        nxt = new_document("수정 요청서")
        nxt.update(created=today(), edition=n + 1, skill_version=rc.SKILL_VERSION, analysis=stored_path(folder_path, args.analysis),
                   plan=None if args.no_apply else stored_path(folder_path, next_plan_path))
    merge_requests(nxt, req, moving, applied)
    if args.no_apply:
        faults = prefixed(request_faults(nxt, n + 1), "다음 차수 수정 요청서")
        if faults:
            raise form_stop("옮긴 결과의 형식이 맞지 않아 쓰지 않았다", faults)
        written = [to_path] if write_json(nxt, to_path) else []
        written += write_views(nxt, to_path)
        detail["쓴 파일"] = written
        return (None, "보류 요청과 미룸 요청 %d건을 다음 차수 요청서로 옮겼다. 반영 기록은 적지 않았다" % len(moving),
                "결과 보고에 옮긴 요청 ID를 적는다", detail, EXIT_PASS)
    if os.path.exists(next_plan_path):
        next_plan = load_json(next_plan_path, "다음 차수 수정 계획서를")
        faults = plan_shape_faults(next_plan, n + 1)
        if faults:
            raise form_stop("다음 차수 수정 계획서의 형식이 맞지 않아 옮기지 않았다", prefixed(faults, "수정 계획서"))
    else:
        next_plan = new_document("수정 계획서")
        next_plan.update(created=today(), edition=n + 1, skill_version=rc.SKILL_VERSION, request_file=stored_path(folder_path, to_path),
                         plan_round=0)
        next_plan["base"] = {"design_report": nfc(os.path.basename(folder.target("설계 리포트", n + 1))),
                             "definition": nfc(os.path.basename(folder.target("정의 문서", n + 1))),
                             "analysis": stored_path(folder_path, args.analysis),
                             "cq": list(plan["base"]["cq"]), "inputs": list(plan["base"]["inputs"])}
    ended_by = "--apply %d차" % (n + 1)
    have = {(p["plan_no"], p["ended_by"]) for p in next_plan["past_plans"]}
    next_plan["past_plans"] += [{"plan_no": r["plan_no"], "request_ids": list(r["request_ids"]), "feasibility": r["feasibility"],
                                 "after": r["after"], "ended": REFLECTED, "ended_by": ended_by}
                                for r in reflected if (r["plan_no"], ended_by) not in have]
    faults = prefixed(request_faults(nxt, n + 1), "다음 차수 수정 요청서") + prefixed(plan_shape_faults(next_plan, n + 1), "다음 차수 수정 계획서")
    if faults:
        raise form_stop("옮긴 결과의 형식이 맞지 않아 쓰지 않았다", faults)
    written = [p for p, doc in ((to_path, nxt), (next_plan_path, next_plan)) if write_json(doc, p)]
    written += write_views(nxt, to_path, next_plan, next_plan_path)
    detail["쓴 파일"] = written
    return (None, "보류 요청과 미룸 요청 %d건을 옮기고 반영한 요청 %d건을 다음 차수 요청서에 적었다" % (len(moving), len(applied)),
            "결과 보고에 옮긴 요청 ID를 적는다", detail, EXIT_PASS)


def merge_requests(nxt, req, moving, applied):
    """옮길 요청과 반영 기록을 다음 차수 요청서에 더한다. 이미 있는 ID 와 기록은 다시 더하지 않는다."""
    have = {r["id"] for r in nxt["requests"]}
    nxt["requests"] += [copy.deepcopy(r) for r in moving if r["id"] not in have]
    nxt["requests"].sort(key=lambda r: r["id"])
    marks = {(a["id"], a["plan_edition"], a["plan_no"]) for a in nxt["applied"]}
    nxt["applied"] += [a for a in applied if (a["id"], a["plan_edition"], a["plan_no"]) not in marks]
    for r in moving:
        key = str(r["basis"])
        if key in req["basis_sha12"]:
            nxt["basis_sha12"].setdefault(key, req["basis_sha12"][key])
    nxt["basis_sha12"] = dict(sorted(nxt["basis_sha12"].items(), key=lambda kv: int(kv[0])))


def open_request(path):
    req_path = os.path.abspath(path)
    name, n = own_name(req_path, "요청")
    folder_path = os.path.dirname(req_path)
    ensure_no_old(folder_path)
    ensure_carried(Folder(folder_path, name))
    return req_path, n, folder_path, load_request(req_path, n)


def plan_round_of(req, folder_path):
    if not req.get("plan"):
        return None
    path = resolve_path(folder_path, req["plan"])
    if not os.path.isfile(path):
        return None
    plan = load_json(path, "수정 계획서를")
    return plan.get("plan_round") if is_int(plan.get("plan_round"), 0) else None


def plan_numbers(*texts):
    """글들에 나온 계획 No.(P-<n>)를 나온 차례로 겹치지 않게 모은 목록."""
    found = [m.group(0) for text in texts if text for m in PLAN_NO.finditer(text)]
    return list(dict.fromkeys(found))


def object_particle(word):
    """목적격 조사. 마지막 글자가 받침 있는 한글이면 '을', 아니면 '를'."""
    code = ord(word[-1]) - 0xAC00 if word else -1
    return "을" if 0 <= code <= 0xD7A3 - 0xAC00 and code % 28 else "를"


def find_request(req, rid, code_name, what):
    row = next((r for r in req["requests"] if r["id"] == rid), None)
    if row is None:
        raise Stop(code_name, "요청서에 그 ID의 요청이 없어 %s 받지 않았다" % what, hint="요청서 보기의 요청 ID를 확인하게 안내한다",
                   detail={"요청 ID": rid})
    return row


def cmd_resolve(args):
    if args.reason_file and not args.reject:
        raise Stop(RESOLVE_REFUSED, "거절 이유 파일은 거절 표기와 함께만 받는다", hint="'--reason-file'은 '--reject'와 함께 준다",
                   detail={"요청 ID": args.id})
    req_path, n, folder_path, req = open_request(args.request_json)
    rep = read_design_report(os.path.abspath(args.design_report))
    row = find_request(req, args.id, RESOLVE_REFUSED, "해결 표기를")
    mark = "accept" if args.accept else "reject" if args.reject else None
    status = row["status"]
    refuse = None
    if status in (NORMAL, DROPPED):
        refuse = "'%s' 요청은 해결 표기를 받지 않는다" % status
    elif status == NEED_DOC and mark:
        refuse = "'보류(문서 보강 필요)' 요청은 승인·거절 표기를 받지 않는다. 입력 문서를 바꾼 뒤 해결 표기만 준다"
    elif status in (NEED_OK, NEED_REGEN) and not mark:
        refuse = "승인이 필요한 보류 요청은 승인이나 거절 표기를 함께 받는다"
    if refuse:
        raise Stop(RESOLVE_REFUSED, "해결 표기를 받을 수 없는 요청이다. %s" % refuse,
                   hint="요청 상태를 보이고 그 상태가 받는 표기('--resolve <ID>', '--accept', '--reject')를 안내한다",
                   detail={"요청 ID": row["id"], "상태": status})
    reason = None
    if args.reason_file:
        try:
            reason = masked(read_raw(args.reason_file)).rstrip() or None
        except (OSError, UnicodeDecodeError) as e:
            raise Stop(PLAN_INPUT, "거절 이유 파일을 읽지 못했다", detail={"파일": args.reason_file, "까닭": str(e)})
    plan_round = plan_round_of(req, folder_path)
    before = status
    replan = row["id"]
    held = {"hold_reason": row["hold_reason"], "proposal": row["proposal"],
            "plan_nos": plan_numbers(row["hold_reason"], row["proposal"])}
    if status == NEED_DOC:
        if row["hold_input_paths"] is None or row["hold_input_sha12"] is None:
            raise Stop(RESOLVE_REFUSED, "해결 표기를 받을 수 없는 요청이다. 보류 때 입력 묶음이 기록되지 않아 입력이 바뀌었는지 알 수 없다",
                       hint="계획서 'record'를 통과시켜 보류 때 입력 묶음을 남긴 뒤, 입력 문서를 바꾸고 다시 부르게 안내한다",
                       detail={"요청 ID": row["id"], "상태": status})
        missing = [p for p in args.extra or [] if not os.path.isfile(resolve_path(folder_path, dri.clean(p)))]
        if missing:
            raise Stop(PLAN_INPUT, "더한 입력 파일이 없어 해결 표기를 받지 않았다", hint="'--extra'로 준 경로에 파일이 있는지 확인한 뒤 다시 부른다",
                       detail={"요청 ID": row["id"], "없는 파일": missing})
        now = bundle_sha12(folder_path, row["hold_input_paths"] + list(args.extra or []))
        if now == row["hold_input_sha12"]:
            raise Stop(RESOLVE_REFUSED, "해결 표기를 받을 수 없는 요청이다. 보류 때와 입력 문서가 같아 풀지 않았다",
                       hint="보류 이유대로 입력 문서를 바꾼 뒤 다시 부르게 안내한다", detail={"요청 ID": row["id"], "상태": status})
        record = dict({"decision": INPUT_CHANGED, "at": today(), "plan_round": plan_round, "reason": None, "input_sha12": now}, **held)
        becomes = NORMAL
    elif status == NEED_REGEN and mark == "accept":
        record = dict({"decision": ACCEPTED, "at": today(), "plan_round": plan_round, "reason": None, "input_sha12": None}, **held)
        becomes, replan = NEED_REGEN, None
    else:
        record = dict({"decision": ACCEPTED if mark == "accept" else REJECTED, "at": today(), "plan_round": plan_round,
                       "reason": reason if mark == "reject" else None, "input_sha12": None}, **held)
        becomes = NORMAL
    again = becomes == NEED_REGEN and approved_regen(row)
    if not again:
        row["resolutions"].append(record)
    row["status"] = becomes
    if becomes == NORMAL:
        row["hold_reason"] = row["hold_input_paths"] = row["hold_input_sha12"] = row["proposal"] = None
    written = [req_path] if write_json(req, req_path) else []
    written += write_views(req, req_path)
    detail = {"요청 ID": row["id"], "앞 상태": before, "새 상태": becomes, "기록": row["resolutions"][-1], "다시 계획할 자리": replan,
              "이미 승인함": again, "쓴 파일": written}
    if replan is None:
        return (None, "생성부터 다시 하기로 한 요청을 승인했다", "계획서를 고치지 않고 'record'만 다시 수행한 뒤 '--create'로 같은 출력 "
                "폴더에서 생성부터 다시 하라고 알린다", detail, EXIT_PASS)
    return (None, "요청의 보류를 풀고 '%s'%s 남겼다. 그 요청 자리부터 다시 계획한다" % (record["decision"], object_particle(record["decision"])),
            "요청 ID %d 자리부터 끝까지 요청 순서대로 계획을 다시 세우고 'record'를 수행한다. 풀린 요청은 detail '기록'의 보류 "
            "이유·해결 제안·관련 계획 No.를 읽고 계획한다" % row["id"], detail, EXIT_PASS)


def cmd_drop(args):
    req_path, n, folder_path, req = open_request(args.request_json)
    row = find_request(req, args.id, DROP_REFUSED, "삭제 표기를")
    if row["status"] not in HOLDS:
        raise Stop(DROP_REFUSED, "삭제 표기는 보류 요청만 받는다",
                   hint="반영 전 '일반' 요청은 그 계획 No.를 가리키는 새 요청을 '--note'로 넣어 거두게 안내한다",
                   detail={"요청 ID": row["id"], "상태": row["status"]})
    before = row["status"]
    row["status"] = DROPPED
    row["dropped"] = {"at": today(), "plan_round": plan_round_of(req, folder_path), "hold_reason": row["hold_reason"],
                      "proposal": row["proposal"]}
    row["hold_reason"] = row["hold_input_paths"] = row["hold_input_sha12"] = row["proposal"] = None
    written = [req_path] if write_json(req, req_path) else []
    written += write_views(req, req_path)
    detail = {"요청 ID": row["id"], "앞 상태": before, "새 상태": DROPPED, "기록": row["dropped"], "다시 계획할 자리": row["id"],
              "쓴 파일": written}
    return (None, "보류 요청을 지우고 삭제 기록을 남겼다. 그 요청 자리부터 다시 계획한다",
            "요청 ID %d 자리부터 끝까지 요청 순서대로 계획을 다시 세우고 'record'를 수행한다" % row["id"], detail, EXIT_PASS)


def archive_files(folder_path, name):
    """덮어쓰기 확인을 승인하면 보관 폴더로 옮길 작업 폴더 바로 아래 파일 경로(NFC 이름) 목록(결정 232)."""
    out = []
    for raw in listing(folder_path):
        text = nfc(raw)
        if os.path.isfile(os.path.join(folder_path, raw)) and any(text.startswith(name + h) for h in ARCHIVE_HEADS) \
                and not text.startswith(name + OVERWRITE_HEAD):
            out.append(os.path.join(folder_path, text))
    return out


def no_regen(folder_path, names, detail):
    """승인된 재생성 요청이 없을 때의 회신. 보관할 파일이 있으면 덮어쓰기 확인을 묻는다(결정 232)."""
    files = archive_files(folder_path, names[0]) if names else []
    detail.update({"보관할 파일": files, "덮어쓰기 확인": bool(files)})
    if files:
        return (None, "승인된 재생성 요청이 없고 앞 산출물 %d건이 있다" % len(files),
                "덮어쓰기 확인(overwrite)을 묻고, 승인하면 detail 「보관할 파일」을 <작업 폴더>/보관/<날짜>/로 옮긴 뒤 ①부터 "
                "생성한다", detail, EXIT_PASS)
    return None, "승인된 재생성 요청이 없고 앞 산출물도 없다", "덮어쓰기 확인 없이 ①부터 생성한다", detail, EXIT_PASS


def cmd_regen(args):
    folder_path = os.path.abspath(args.folder)
    if not os.path.isdir(folder_path):
        raise Stop(PLAN_INPUT, "작업 폴더를 찾지 못했다", detail={"폴더": folder_path})
    ensure_no_old(folder_path)
    names = sorted({REPORT_NAME.fullmatch(nfc(raw)).group(1) for raw in listing(folder_path) if REPORT_NAME.fullmatch(nfc(raw))})
    if len(names) > 1:
        raise Stop(PLAN_INPUT, "작업 폴더에 설계 리포트 이름 앞부분이 둘 이상이다", detail={"폴더": folder_path, "이름": names})
    detail = {"승인된 재생성 요청": [], "옮긴 요청": [], "요청서": None, "쓴 파일": [], "옵션 변경": [], "보관할 파일": [],
              "덮어쓰기 확인": False}
    if not names:   # 설계 리포트가 없으면 남은 산출물 이름 머리에서 이름을 읽는다
        left = sorted({LEFT_NAME.match(nfc(raw)).group(1) for raw in listing(folder_path)
                       if LEFT_NAME.match(nfc(raw)) and os.path.isfile(os.path.join(folder_path, raw))})
        if len(left) > 1:
            raise Stop(PLAN_INPUT, "작업 폴더에 산출물 이름 앞부분이 둘 이상이다", detail={"폴더": folder_path, "이름": left})
        return no_regen(folder_path, left, detail)
    folder = Folder(folder_path, names[0])
    n = folder.highest("설계 리포트")
    req_path = folder.get("수정 요청서", n)
    if req_path is None:
        return no_regen(folder_path, names, detail)
    req = load_request(req_path, n)
    approved = [r for r in req["requests"] if approved_regen(r)]
    detail.update({"승인된 재생성 요청": [r["id"] for r in approved], "요청서": req_path,
                   "옵션 변경": [{"요청 ID": r["id"], "바꿀 내용": r["change"]} for r in approved
                                 if r.get("source") == opt.OPTION_SOURCE]})
    if not approved:
        return no_regen(folder_path, names, detail)
    if not args.start:
        return (None, "승인된 재생성 요청이 있다", "덮어쓰기 확인을 묻지 않고 'regen --start'로 다음 차수 요청서를 쓴 뒤 ①부터 생성한다",
                detail, EXIT_PASS)
    moving = [r for r in req["requests"] if not is_generation(r) and r["status"] != DROPPED and not approved_regen(r)]
    applied = [{"id": r["id"], "applied_edition": n + 1, "plan_edition": n, "plan_no": REGEN_PLAN_NO} for r in approved]
    to_path = folder.target("수정 요청서", n + 1)
    if os.path.exists(to_path):
        nxt = load_request(to_path, n + 1)
    else:
        nxt = new_document("수정 요청서")
        nxt.update(created=today(), edition=n + 1, skill_version=rc.SKILL_VERSION, analysis=None, plan=None)
    merge_requests(nxt, req, moving, applied)
    faults = request_faults(nxt, n + 1)
    if faults:
        raise form_stop("옮긴 결과의 형식이 맞지 않아 쓰지 않았다", prefixed(faults, "다음 차수 수정 요청서"))
    written = [to_path] if write_json(nxt, to_path) else []
    written += write_views(nxt, to_path)
    detail.update({"옮긴 요청": [r["id"] for r in moving], "요청서": to_path, "쓴 파일": written})
    return (None, "재생성을 시작하는 다음 차수 요청서를 썼다(옮긴 요청 %d건)" % len(moving),
            "①부터 생성하고 멈춤 답은 이 요청서에 다음 차수 기준으로 적는다. 설계 옵션은 'design_options.py resolve --mode create "
            "--prev-design <앞 차수 설계 리포트> --requests <앞 차수 수정 요청서>'로 정한다(승인한 옵션 변경은 출처 '요청 <ID>')",
            detail, EXIT_PASS)


def cmd_view(args):
    path = os.path.abspath(args.json_path)
    m = OWN_NAME.fullmatch(nfc(os.path.basename(path)))
    if not m:
        raise Stop(PLAN_INPUT, "보기를 그릴 JSON 이름이 정해진 형식이 아니다",
                   detail={"파일": path, "맞아야 할 이름": "<이름>-온톨로지-수정-요청-<N>차.json 또는 <이름>-온톨로지-수정-계획-<N>차.json"})
    folder_path = os.path.dirname(path)
    ensure_no_old(folder_path)
    n = int(m.group(3))
    if m.group(2) == "요청":
        req = load_request(path, n)
        written = write_views(req, path)
    else:
        plan = load_json(path, "수정 계획서를")
        faults = plan_shape_faults(plan, n)
        if faults:
            raise form_stop("수정 계획서의 형식이 맞지 않아 보기를 그리지 않았다", prefixed(faults, "수정 계획서"))
        req = load_request(resolve_path(folder_path, plan["request_file"]), n)
        written = [view_path(path)] if write_text(view_path(path), render_plan(plan, req, path)) else []
    return None, "보기를 다시 그렸다", "보기는 손으로 고치지 않는다", {"보기": view_path(path), "쓴 파일": written}, EXIT_PASS


# ── 실행 ──────────────────────────────────────────────────────────────────────

COMMANDS = {"add": cmd_add, "log": cmd_log, "record": cmd_record, "check": cmd_check, "carry": cmd_carry,
            "resolve": cmd_resolve, "drop": cmd_drop, "regen": cmd_regen, "view": cmd_view}


def parse_args(argv=None):
    p = argparse.ArgumentParser(prog="fix_plan.py", description="수정 요청서·수정 계획서 JSON 기록과 검사, 보기 그리기")
    sub = p.add_subparsers(dest="command", required=True)

    def command(name, help_text):
        c = sub.add_parser(name, help=help_text)
        c.add_argument("--json", action="store_true", help="결과를 JSON 하나로 낸다")
        return c
    c = command("add", "요청 행을 요청서에 더한다")
    c.add_argument("request_json", metavar="<요청서 JSON>")
    c.add_argument("--rows", required=True, metavar="<행 JSON 파일>")
    c.add_argument("--analysis", metavar="<검증 분석 결과>")
    command("log", "설계 리포트 12절 표를 다시 그린다").add_argument("report", metavar="<설계 리포트>")
    command("record", "계획서를 검사하고 기록한다").add_argument("plan", metavar="<계획서>")
    command("check", "--apply 시작 검사").add_argument("plan", metavar="<계획서>")
    c = command("carry", "보류 요청과 반영 기록을 다음 차수로 옮긴다")
    c.add_argument("source", metavar="<계획서 N차, --no-apply 면 요청서 N차>")
    c.add_argument("--to", required=True, metavar="<요청서 N+1차>")
    c.add_argument("--analysis", required=True, metavar="<검증 분석 결과 N+1차>")
    c.add_argument("--no-apply", action="store_true", help="검증만 모드가 올린 차수로 옮긴다. 반영 기록과 다음 차수 계획서를 쓰지 않는다")
    c = command("resolve", "해결 표기를 기록한다")
    c.add_argument("request_json", metavar="<요청서 JSON>")
    c.add_argument("--id", required=True, type=int, metavar="<ID>")
    c.add_argument("--design-report", required=True, metavar="<설계 리포트>")
    mark = c.add_mutually_exclusive_group()
    mark.add_argument("--accept", action="store_true")
    mark.add_argument("--reject", action="store_true")
    c.add_argument("--reason-file", metavar="<파일>")
    c.add_argument("--extra", nargs="+", metavar="<경로>")
    c = command("drop", "삭제 표기를 기록한다")
    c.add_argument("request_json", metavar="<요청서 JSON>")
    c.add_argument("--id", required=True, type=int, metavar="<ID>")
    c = command("regen", "승인된 재생성 요청을 알리고 --start 면 다음 차수 요청서를 쓴다")
    c.add_argument("folder", metavar="<작업 폴더>")
    c.add_argument("--start", action="store_true")
    command("view", "보기만 다시 그린다").add_argument("json_path", metavar="<JSON>")
    return p.parse_args(argv)


def write_out(body):
    try:
        json.dump(body, sys.stdout, ensure_ascii=False)
        print()
        sys.stdout.flush()
    except OSError as err:  # 읽는 쪽이 먼저 닫힌 파이프
        print("결과를 내지 못했다: %s" % (err.strerror or err), file=sys.stderr)
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return False
    return True


def emit(args, code_name, message, hint, detail, exit_code):
    detail = dict(detail)
    detail["종료 코드"] = exit_code
    if args.json:
        if not write_out({"code": code_name, "passed": exit_code == EXIT_PASS, "message_ko": message, "model_hint": hint,
                          "detail": detail}):
            return EXIT_ENV
        return exit_code
    stream = sys.stdout if exit_code == EXIT_PASS else sys.stderr
    print(message, file=stream)
    for key, value in detail.items():
        if key == "종료 코드":
            continue
        for item in value if isinstance(value, list) else [value]:
            print("- %s: %s" % (key, item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)), file=stream)
    return exit_code


def main(argv=None):
    args = parse_args(argv)
    try:
        return emit(args, *COMMANDS[args.command](args))
    except Stop as e:
        return emit(args, e.code, e.message, e.hint or "멈춘 까닭을 사용자에게 알린다", e.detail, EXIT_OF[e.code])
    except OutputFail as e:
        return emit(args, "OUTPUT_WRITE_FAILED", e.message, "작업 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 명령을 다시 수행한다",
                    e.detail, EXIT_ENV)
    except Exception as e:  # 처리하지 못한 예외
        return emit(args, "SKILL_UNEXPECTED", "수정 계획 스크립트가 끝나지 못했다", "스크립트를 고치지 말고 사용자에게 알린다",
                    {"까닭": repr(e)}, EXIT_SKILL)


if __name__ == "__main__":
    sys.exit(main())
