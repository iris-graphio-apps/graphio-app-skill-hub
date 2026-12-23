#!/usr/bin/env python3
"""입력 문서가 바뀐 설계 리포트를 다룬다. 바뀐 입력을 문서 종류와 다시 할 단계로 가르고(changed), 다시 가린 역할을
3절과 대조하고(roles), 생성 중 ⑥ 답 나(입력 문서 수정)에서 CQ 문서가 바뀐 몫은 증분 반영 부합 조건의 스크립트 몫
11건 가운데 조건 15를 뺀 10건을 센다. 조건 15(설계 리포트 전체 정합)는 check_design_report.py --stage 설계가 센다.
규칙 번호를 내지 않는다. 걸리면 결과 보고 첫 줄 형식으로 걸린 조건과 까닭을 낸다.

    python3 input_delta.py snapshot <설계 리포트>
    python3 input_delta.py changed <설계 리포트> [--map <바꿀 입력 대응표>] [--extra <경로> ...]
    python3 input_delta.py roles <설계 리포트> --rejudged <다시 가린 역할 JSON>
    python3 input_delta.py compare <설계 리포트> --map <바꿀 입력 대응표>
    python3 input_delta.py labels <설계 리포트>
    python3 input_delta.py pair <설계 리포트> --before <설계-리포트-증분앞.md> [--no-record]
    python3 input_delta.py check <설계 리포트> --before <설계-리포트-증분앞.md>
    python3 input_delta.py source_rows <설계 리포트> --names <원천 문서 이름> [...] [--source-report <원천 대조 보고서>]

종료 코드: 0 통과(changed·roles 는 결과가 어떻든 0), 1 CQ 문서 몫이 부합 조건에 걸림(①부터 다시), 2 입력 쪽 멈춤,
3 처리하지 못한 예외. 입력-사본/ 아래 출력 파일이나 설계 리포트, 증분 앞 사본, 표준 출력(--json)을 쓰지 못하면
4(멈춤 목록의 출력 쓰기 실패와 같은 뜻)다.

문서 종류와 다시 할 단계(changed·compare 가 입력마다 낸다). 3절 역할 칸으로 가른다

    CQ 문서                                  증분 반영(compare 부터 부합 조건으로 가름)
    참고 문서(용어 자료 역할을 맡음)          ②부터
    참고 문서(업무 범위 역할만 맡음)          ③부터
    참고 문서(판정 불가)                      없음
    참고 문서(역할을 아직 가리지 않은 새 문서) ②부터
    원천 역할 문서(원천(참고)·정형 원천·비정형 원천만 맡음)  원천 참고 범위 1·2는 없음, 3·4는 ②부터(설계 리포트 2절 값표
                                             design_options.SOURCE_USE 의 redo_on_source_change, 결정 157)
    스타일 가이드·서식 가이드                ⑦부터
    내용 해시가 같고 경로만 바뀐 파일         경로만
    바뀌지 않은 입력                          없음

    한 문서가 역할을 여럿 맡으면 가장 앞 단계를 쓴다.

하위 명령과 부합 조건(조건 번호 뒤 괄호가 그 조건의 뜻이다)

    snapshot  ① 답 뒤 한 번. 설계 리포트 3절 입력마다 '입력 No. 해시앞12자' 줄을 문서 정보 표 아래 입력 확인 값 묶음(HTML
              주석)에 직접 쓴다(경로를 적지 않으므로 실행 폴더를 옮겨도 묶음이 맞다, 결정 254). CQ 문서만 입력-사본/<해시>-<파일 이름> 으로 복사하고 필수 CQ 기준을
              입력-사본/필수-CQ-기준.json 에 남긴다. 증분 반영 때는 조건 1~14를 지난 뒤 관문 1 앞에 다시 돌린다. 3절 입력
              No.가 비었거나 1 이상 정수가 아니거나 겹치면 묶음을 쓰지 않고 입력 쪽 멈춤이다(detail 「까닭」에 그 행들, 결정 281)
    changed   입력마다 같음·내용 바뀜·새 파일·뺌·경로만 바뀜과 3절 역할, 문서 종류, 다시 할 단계를 낸다. 파일을 쓰지
              않는다. 3절 경로의 파일이 없어졌고 대응표가 그 입력의 새 경로를 적지 않았으면 멈추지 않고 '뺌'으로 낸다(결정
              115). 대응표가 적은 새 경로나 --extra 경로의 파일이 없을 때만 입력 쪽 멈춤이다. compare 는 대응표로 밝히지
              않은 빠짐을 그대로 입력 쪽 멈춤으로 본다. --extra 는 3절에 없는 참고 문서 경로이고 '새 파일'로 낸다(no 는 null)
    roles     다시 가린 역할 JSON({"inputs": [{"no", "path", "roles", "grounds"}]})을 3절 역할 판정 표와 대조한다.
              같은 문서의 역할 값이 달라지거나, 역할을 맡은 문서가 빠지거나, 3절에서 이미 다른 문서가 맡은 역할을 맡는
              새 문서가 더해지면 role_changed 가 참이다. 새 문서가 맡은 역할이 모두 3절에서 어느 문서도 맡지 않았던
              미제공 역할이면 역할 변경이 아니고(결정 84 고침, 결정 기록 61번) filled 에 그 문서 종류의 다시 할 단계와
              함께 낸다. 뺀 문서는 roles 를 빈 목록으로 적고, 3절에 없는 새 문서는 no 를 null 로 둔다. CQ 문서와 두
              가이드는 역할을 가리지 않으므로 대조하지 않는다(CQ 문서를 더하거나 빼는 것은 CQ 변경이다). '판정 불가'는
              역할을 맡지 않은 것으로 보고, 원천(참고)·정형 원천·비정형 원천은 같은 원천 역할로 본다. 원천 역할만
              맡던 문서가 빠진 것은 역할 변경이 아니고(결정 131, 결정 기록 65번) source_dropped 에 낸다.
              파일을 쓰지 않고 멈추지 않는다
    compare   조건 1(바뀐 입력을 문서 종류로 가름)·2(CQ 문서 짝이 정해짐). 조건 1은 걸리지 않는다. CQ 밖 입력이 바뀌면
              inputs 의 단계를 알린다. CQ 문서가 바뀌었으면 CQ 사본과 새 CQ 문서의 차이를 덩어리마다
              입력-사본/CQ-차이.md 에 쓰고, 번호 형식 낱말과 CQ 명세에 없는 옛 줄을 [표시] 줄로 미리 표시한다. 바뀐
              입력이 있으면 설계 리포트를 작업 폴더의 설계-리포트-증분앞.md(pair·check 의 --before)로 바이트 그대로 복사하고
              detail 「증분 앞 사본」에 그 경로를 담는다(사람용 출력이면 표준 오류에 한 줄)
    labels    조건 3(꼬리표가 덩어리마다 하나). 입력-사본/CQ-차이-꼬리표.md 를 센다. 처음 걸리면 한 번 다시 붙이게 한다
    pair      조건 6(CQ 번호 안정). --before 설계 리포트의 CQ 명세와 <설계 리포트>의 CQ 명세를 대조해(명세 비교)
              짝·더함·뺌·바뀜 목록을 <설계 리포트> 폴더의 입력-사본/CQ-짝.json 에 쓴다(check 가 읽음). --no-record 면 그
              파일을 쓰지 않는다. --json 이면 옵션과 관계없이 같은 목록을 detail 「명세 비교」에 모두 낸다.
              ⑥ 증분 반영은 지금 설계 리포트와 증분 앞 사본으로 부른다. 검증 분석 뒤 --note 는 N차 설계 리포트를 작업 폴더
              밖 임시 파일로 복사해 4절 CQ 명세를 지금 CQ 문서로 다시 쓰고(CQ 문서 경로가 바뀌었으면 사본 3절의 그 CQ 행
              경로도 새 경로로, 입력 No.는 그대로) pair <그 사본> --before <N차 설계 리포트> --no-record --json 으로 부른다
    check     조건 5(필수 CQ 기준 그대로)·8(새 답 요소 0건)·9(새 구조 0건)·10(필수 CQ 경로 있음)·11(필수 아닌 CQ
              경로 없음 사유). 모두 지나면 조건 14(근거 CQ 다시 셈)로 근거 CQ를 잃은 요소를 lost_basis 로 낸다

CQ 문서와 다른 입력이 함께 바뀌었으면 CQ 몫의 labels·pair·check 를 먼저 지나고 나서 CQ 밖 입력의 단계를 이어 간다.
조건 9는 바뀌지 않은 CQ의 구조 칸이 증분 앞 사본과 같아야 지나기 때문이다.

바꿀 입력 대응표(--map)는 JSON 객체다. 열쇠는 설계 리포트 3절 입력 No. 이고, 적지 않은 입력은 그대로 둔다.
답 데이터로 받은 답 나는 check_design_report.py --stage 멈춤 --answers 가 대조를 지난 뒤
이 형식(<이름>-입력대응-<stop>-<seq>.json)으로 써 준다.

    {"2": "<새 경로>"}                             그 입력의 새 경로(내용 바뀜·경로만 바뀜·교체)
    {"5": {"경로": "<새 경로>", "역할": "CQ"}}     3절에 없는 새 파일. 역할을 CQ 로 지정해야 CQ 문서로 본다.
                                                   다른 역할(예 '용어 자료')을 적으면 changed 가 그 역할로 가른다
    {"1": {"뺌": "<옛 경로>"}}                     입력을 뺌. 옛 경로를 밝힌다

꼬리표 파일에는 덩어리마다 '덩어리 <번호>: 질문 행(<CQ 번호>)' 또는 '덩어리 <번호>: 질문 밖(<종류>)' 한 줄을 적고,
CQ-차이.md 의 [표시] 줄을 그대로 옮겨 둔다. 표시 줄을 지우면 조건 3에 걸린다.

--json 이면 표준 출력에 JSON 하나를 낸다. 칸은 code·passed·message_ko·model_hint·detail 과 하위 명령마다
inputs(snapshot 은 '경로 (해시)' 글 목록, changed·compare 는 입력마다 {no, label, path, roles, kind, change, stage})·
kinds(compare)·role_changed·changes(roles, 행은 {no, path, before, after, change, grounds})·filled(roles, changes 행에
stage 를 더한 행)·source_dropped(roles, changes 행과 같은 칸)·lost_basis(check) 이다. pair 의 detail 「명세 비교」는 CQ-짝.json 과 같은 객체다. 칸은 pairs([앞 행, 뒤 행]
목록)·added·removed(행 목록)·changed({cq, 갈래} 목록, 갈래는 문장 바뀜·값 칸 바뀜·등급 바뀜·통과 조건 바뀜)이고 행은 {출처,
번호, 질문, 값, 등급, 통과 조건}이다(결정 332). 사람용 출력이면 detail 칸마다 표준 오류에 한 줄(글이 아닌 값은 JSON)로 낸다.
code 는 멈춤 목록 1장 표의 코드 이름이고 통과하면 null 이다.
"""
import argparse
import difflib
import json
import os
import re
import shutil
import sys

import definition_index as di
import design_options as opt
import design_report_index as dri
import option_gate as og
import analyze_findings as af  # 미응답 사유 닫힌 값은 검증 분석 스크립트 한 곳

COPIES = "입력-사본"
BEFORE_FILE = "설계-리포트-증분앞.md"  # compare 가 남기는 증분 앞 사본. pair·check 의 --before 로 준다
DIFF_FILE, LABEL_FILE = "CQ-차이.md", "CQ-차이-꼬리표.md"
PAIR_FILE, BASIS_FILE = "CQ-짝.json", "필수-CQ-기준.json"
MATCH_FILE = "CQ-대응.json"       # compare 가 정한 CQ 문서 짝(옛 사본 → 새 경로). pair 가 읽는다
ATTEMPT_FILE = "꼬리표-시도.json"  # labels 시도 횟수. compare 가 새 차이를 쓸 때와 snapshot 때 지운다
CQ_ROLE = "CQ"
KINDS = ("같음", "내용 바뀜", "새 파일", "뺌", "경로만 바뀜")

# 문서 종류와 다시 할 단계. 3절 역할 값 → (문서 종류, 단계)이고, 표에 없는 역할과 역할을 아직 가리지 않은 새 문서는
# UNJUDGED 다. 한 문서가 역할을 여럿 맡으면 STAGES 차례로 가장 앞 단계를 쓴다
INCREMENTAL, NO_STAGE, PATH_ONLY = "증분 반영", "없음", "경로만"
STAGES = (INCREMENTAL, "②부터", "③부터", "⑦부터", NO_STAGE)
SOURCE_KIND, REF_KIND = "원천 역할 문서", "참고 문서"
SOURCE_ROLES = ("원천(참고)", "정형 원천", "비정형 원천")
UNJUDGED_ROLE = "판정 불가"
FILLED = "미제공 역할을 채움"   # 3절에서 어느 문서도 맡지 않았던 역할만 맡는 새 문서. 역할 변경이 아니다
SOURCE_DROPPED = "원천 역할 문서가 빠짐"   # 원천 역할만 맡던 문서를 뺌. 역할 변경이 아니다(결정 131)
SOURCE_ADDED = "원천 역할 문서가 더해짐"   # 원천 역할만 맡는 새 문서. 역할 변경이 아니다(결정 157)
SOURCE_ONLY = frozenset({"원천"})       # role_key 가 원천 역할 이름 셋을 하나로 본 값
FIXED_ROLES = (CQ_ROLE, "스타일 가이드", "서식 가이드")   # 받은 자리로 정해져 역할을 가리지 않는 입력
ROUTE = {CQ_ROLE: ("CQ 문서", INCREMENTAL), "스타일 가이드": ("스타일 가이드", "⑦부터"),
         "서식 가이드": ("서식 가이드", "⑦부터"), "용어 자료": (REF_KIND, "②부터"), "업무 범위": (REF_KIND, "③부터"),
         UNJUDGED_ROLE: (REF_KIND, NO_STAGE), **{r: (SOURCE_KIND, NO_STAGE) for r in SOURCE_ROLES}}
UNJUDGED = (REF_KIND, "②부터")
KIND_LABEL = {"CQ 문서": "CQ 문서", REF_KIND: "참고 문서", SOURCE_KIND: "참고 문서", "스타일 가이드": "스타일 가이드",
              "서식 가이드": "서식 가이드"}   # 문서 종류 → 문서 정보 표 행 이름

EXIT_PASS, EXIT_BLOCKED, EXIT_INPUT, EXIT_SKILL, EXIT_ENV = 0, 1, 2, 3, 4
STOP_CODE = {EXIT_BLOCKED: "DELTA_CONDITION", EXIT_INPUT: "DELTA_INPUT", EXIT_SKILL: "SKILL_UNEXPECTED",
             EXIT_ENV: "OUTPUT_WRITE_FAILED"}
HINT = {EXIT_BLOCKED: "증분 반영을 하지 않는다. 입력 목록을 고쳐 ①부터 다시 한다",
        EXIT_INPUT: "증분 반영을 하지 않는다. 입력 목록을 고쳐 ①부터 다시 한다",
        EXIT_SKILL: "스크립트를 고치지 말고 사용자에게 알린다",
        EXIT_ENV: "작업 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 하위 명령을 다시 수행한다"}
# changed·roles 는 증분 반영 걸음이 아니어서 입력 쪽 멈춤의 안내를 따로 둔다
INPUT_HINT = {"changed": "바꿀 입력 대응표('--map')에 적은 새 경로와 '--extra'로 준 경로에 파일이 있는지, 설계 리포트에 입력 "
                         "확인 값 묶음이 있는지 확인한 뒤 같은 하위 명령을 다시 수행한다",
              "roles": "다시 가린 역할 JSON의 형식을 확인한 뒤 같은 하위 명령을 다시 수행한다"}
ROUTE_NEXT = ("바뀐 입력마다 'inputs'의 'stage' 단계부터 이어 가고, 내용이 바뀌거나 더하거나 뺀 참고 문서는 역할을 다시 "
              "가려 'roles'로 대조한다")
NEXT = {"snapshot": "설계 리포트에 쓴 입력 확인 값 묶음은 고치거나 지우지 않고 다음 단계로 간다",
        "changed": ROUTE_NEXT + ". 'CQ 문서'의 '증분 반영'은 'compare'부터 부합 조건으로 가른다",
        "compare": "'CQ-차이.md'의 덩어리마다 꼬리표를 붙여 'CQ-차이-꼬리표.md'에 쓰고 'labels'를 수행한다",
        "labels": "증분 앞 사본('compare'가 남긴 '설계-리포트-증분앞.md')은 고치지 않고, 바뀐 CQ 문서대로 4절 CQ 명세 행을 "
                  "다시 적은 뒤 'pair'를 수행한다",
        "pair": "바뀐 CQ의 나머지 행을 다시 적은 뒤 'check'를 수행한다",
        "source_rows": "'rows'의 요소마다 바뀐 원천 문서로 다시 판정해 수정 계획 행으로 적는다(원천 위치만 바뀌면 '정비', 원천 "
                       "연결 키가 사라지거나 값 4에서 판정이 '없음'·'확인 필요'로 바뀌면 '결정 필요')",
        "check": "'lost_basis' 요소를 ⑥ 개별 확인 항목으로 한 건씩 올리고(기본값 '지움') 설계 리포트를 고치고, 7절 '방향 근거'를 "
                 "바뀐 5.1절 경로에 맞추고 거치는 쪽을 잃은 관계는 '방향'도 맞춘 뒤 'snapshot'을 다시 "
                 "돌리고 ⑥ 설계안 확인 앞 단계 끝 검사를 수행한다"}

SOURCE_LINE = re.compile(r"(?<![\d.])(\d+)\s*줄|:(\d+)(?!\d)")   # CQ 명세 출처 칸 위치의 줄 번호('12줄'·'파일:12')
NO_PATH = dri.NO_PATH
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


class DeltaReport(dri.Report):
    """증분 반영이 읽는 설계 리포트. 3절 입력, 5.1절 경로, 절별 열쇠 행을 더 읽는다."""
    rule, grades = None, {}

    def inputs(self):
        """3절 입력 [(입력 No., Item)]."""
        return [(no, Item(CQ_ROLE if role.upper().startswith(CQ_ROLE) else role, self.resolve(raw)))
                for no, raw, role in self.input_rows()]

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
        return [(c, dri.route(dri.pick(self.cq_row(c), "응답 경로")) if self.cq_row(c) is not None else None)
                for c in cqs]

    def paths_all(self):
        return [(dri.cq_number(dri.pick(r, "CQ")), dri.route(dri.pick(r, "응답 경로"))) for _, r in self.rows("5.1")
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
    """{입력 No.: (경로, 해시)}. 경로는 3절이고, 해시는 입력 확인 값 묶음에서 3절 입력 No.로 찾는다(결정 254). 옛 경로 묶음은
    문서 정보 표에 적힌 같은 파일을 찾아 읽고, 옛 경로 줄과 입력 No. 줄이 섞였으면 멈춘다. 스킬 기본 가이드는 스킬의 일부라 글이
    바뀐 것을 입력 변경으로 세지 않게 지금 파일의 해시를 낸다(작업목록 47-5-11-2)."""
    form, defaults = rep.input_block_form(), dri.skill_default_nos(rep)
    if form == dri.MIXED_FORM:
        raise InputStop("입력 확인 값 묶음에 옛 경로 줄과 입력 No. 줄이 섞였다", detail=rep.path)
    if form == dri.PATH_FORM:
        rows = ("CQ 문서", "참고 문서", "스타일 가이드", "서식 가이드")
        by_file = {os.path.realpath(rep.resolve(p)): h for _, p, h in rep.input_hashes(rows) if h}

        def written(no, item):
            return by_file.get(os.path.realpath(item.path))
    else:
        values = rep.input_values() or {}

        def written(no, item):
            return values.get(str(no))
    out = {}
    for no, item in rep.inputs():
        h = written(no, item)
        if h is None:
            raise InputStop("입력 확인 값 묶음에 입력 해시가 없다", detail="입력 No.%s %s" % (no, item.path))
        if str(no) in defaults and os.path.exists(item.path):
            h = sha12(item.path)
        out[no] = (item.path, h)
    return out


# ── snapshot ─────────────────────────────────────────────────────────────────

def snapshot(rep):
    if not rep.has_info_table():
        raise InputStop("설계 리포트에 문서 정보 표가 없다", detail=rep.path)
    faults = rep.input_no_faults()
    if faults:      # 입력 No.를 열쇠로 쓰는 묶음이 행을 잃거나 엉뚱한 No.를 적으므로 쓰지 않는다(결정 281)
        raise InputStop("설계 리포트 3절 입력 No.가 비었거나 1 이상 정수가 아니거나 겹친다(%s). 3절 No. 칸을 고친 뒤 같은 명령을 "
                        "다시 수행한다" % dri.input_no_fault_text(faults), detail={"3절 어긋난 행": faults})
    copies = os.path.join(rep.folder, COPIES)
    try:
        os.makedirs(copies, exist_ok=True)
    except OSError as e:
        raise OutputFail("입력 사본 폴더를 만들지 못했다", detail=str(e))
    reset_attempts(copies)  # 꼬리표 시도 횟수 파일을 지움(재스냅숏)
    values, shown = [], []
    for no, item in rep.inputs():  # 3절: 입력 No.·역할·경로
        if not os.path.exists(item.path):
            raise InputStop("입력 파일이 없다", detail="입력 No.%s %s" % (no, item.path))
        h = sha12(item.path)
        values.append((str(no), h))
        shown.append("No.%s %s (%s)" % (no, os.path.abspath(item.path), h))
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
    return Outcome(EXIT_PASS, [message], {"inputs": shown}, message=message)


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

    def role(self, no):
        """3절에 없는 새 파일에 대응표가 적은 역할. CQ 로 지정했으면 'CQ', 적지 않았으면 빈 글자."""
        e = self.data.get(no)
        if self.designated_cq(no):
            return CQ_ROLE
        return dri.clean(str(e.get("역할", ""))) if isinstance(e, dict) else ""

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


def merged_roles(rep, mapping):
    roles = dict(rep.roles())  # 3절 입력 No. → 역할
    roles.update({no: mapping.role(no) for no in mapping.new_numbers(roles)})
    return roles


# ── 조건 1: 문서 종류 가르기(changed·compare) ────────────────────────────────

def split_roles(cell):
    """3절 역할 칸의 역할 값 목록. 겸한 역할은 쉼표나 가운뎃점으로 이어 적는다."""
    return [r for r in re.split(r"\s*[,，、·]\s*", dri.clean(cell)) if r]


def doc_route(roles):
    """역할 값 목록 → (문서 종류, 다시 할 단계)."""
    found = [ROUTE.get(r, UNJUDGED) for r in roles] or [UNJUDGED]
    return min(found, key=lambda kind_stage: STAGES.index(kind_stage[1]))


def entry(no, path, roles, change):
    kind, stage = doc_route(roles)
    if change == "같음":
        stage = NO_STAGE
    elif change == "경로만 바뀜":
        stage = PATH_ONLY
    return {"no": no, "label": KIND_LABEL[kind], "path": os.path.abspath(path), "roles": roles, "kind": kind,
            "change": change, "stage": stage}


def routes(roles, old, new, kinds):
    """입력마다 문서 종류와 다시 할 단계. roles 는 merged_roles, old·new·kinds 는 classify 의 입력과 결과다."""
    return [entry(no, new.get(no) or old[no][0], split_roles(roles.get(no, "")), kinds[no])
            for no in sorted(kinds, key=str)]


def extra_routes(rep, old, new, extra):
    """--extra 로 받은 3절 밖 참고 문서. 3절이나 대응표에 이미 있는 경로는 다시 내지 않는다."""
    known = {os.path.realpath(p) for p in list(new.values()) + [p for p, _ in old.values()]}
    out = []
    for raw in extra or ():
        path = rep.resolve(raw)
        if os.path.realpath(path) in known:
            continue
        if not os.path.exists(path):
            raise InputStop("더한 입력 파일이 없다", detail=path)
        known.add(os.path.realpath(path))
        out.append(entry(None, path, [], "새 파일"))
    return out


def route_line(r):
    where = "입력 No.%s" % r["no"] if r["no"] is not None else "새 입력 %s" % r["path"]
    roles = "(%s)" % ", ".join(r["roles"]) if r["roles"] else ""
    return "%s %s%s %s: %s" % (where, r["kind"], roles, r["change"], r["stage"])


def source_stage(rep):
    """원천 역할 문서가 바뀌었을 때 다시 할 단계. 설계 리포트 2절 원천 참고 범위 값표(design_options.SOURCE_USE)의
    redo_on_source_change 다. 1·2는 '없음', 3·4는 '②부터'(결정 157). 2절 행을 읽지 못하면 None(문서 종류 표의 '없음' 그대로)."""
    try:
        return opt.SOURCE_USE[opt.read_options(rep).source_use].redo_on_source_change
    except opt.OptionRowError:
        return None


def source_rows(rep, args):
    """바뀌거나 빠진 원천 역할 문서(--names)를 원천 위치 칸에서 가리키는 설계 리포트 6.5절 행과 원천 대조 보고서 3절 행을 모두
    낸다. 파일을 쓰지 않고 멈추지 않는다. 다시 판정하는 일은 모델이 --note 에서 한다(결정 157)."""
    names = [dri.nfc(os.path.basename(n)) for n in args.names]
    known = list(dict.fromkeys(og.source_documents(rep) + names))   # 앞머리가 같은 다른 원천 문서를 가르려고 함께 본다(결정 167)

    def hits(where, no, kind, element, verdict, place):
        place = dri.nfc(dri.clean(place).replace("`", ""))
        found = og.place_document(place, known)
        return [{"자리": "%s No.%s" % (where, no), "요소 종류": kind, "요소": element, "판정": verdict, "원천 위치": place}] \
            if found and found[0] in names else []

    out = []
    for no, r, kind, element in og.record_rows(rep):
        out += hits("설계 리포트 6.5절", no, kind, element, dri.clean(dri.pick(r, "원천 판정")), dri.pick(r, "원천 위치"))
    if args.source_report:
        report = read_report(args.source_report, "원천 대조 보고서를")
        for no, r in report.rows("3", "판정"):
            out += hits("원천 대조 보고서 3절", no, dri.clean(dri.pick(r, "요소 종류")), dri.clean(dri.pick(r, "요소")),
                        dri.clean(dri.pick(r, "판정")), dri.pick(r, "원천 위치"))
    message = "바뀐 원천 문서를 가리키는 행이 %d건이다" % len(out) if out else "바뀐 원천 문서를 가리키는 행이 없다"
    return Outcome(EXIT_PASS, [message] + ["%s %s '%s' %s (%s)" % (r["자리"], r["요소 종류"], r["요소"], r["판정"], r["원천 위치"])
                                          for r in out], {"rows": out}, message=message)


def changed(rep, args):
    mapping = Mapping.load(args.map, rep) if args.map else Mapping({}, rep)
    old = old_inputs(rep)
    new = mapping.apply(old)
    # --note 는 사람에게 대응표를 받는 길이 없어 3절 파일이 없어진 것을 뺌으로 읽는다(결정 115). compare 는 그대로 멈춘다
    gone = [no for no in old if no in new and not mapping.path_of(no) and not os.path.exists(new[no])]
    for no in gone:
        del new[no]
    rows = routes(merged_roles(rep, mapping), old, new, classify(old, new)) + extra_routes(rep, old, new, args.extra)
    redo = source_stage(rep)
    for r in rows:
        if r["kind"] == SOURCE_KIND and r["change"] not in ("같음", "경로만 바뀜") and redo:
            r["stage"] = redo
    differ = [r for r in rows if r["change"] != "같음"]
    message = ("입력 %d건 가운데 바뀐 입력은 %d건이다" % (len(rows), len(differ)) if differ
               else "입력 %d건 가운데 바뀐 입력이 없다" % len(rows))
    hint = None
    if gone:
        hint = (NEXT["changed"] + ". 3절 경로에 파일이 없어 '뺌'으로 가린 입력(No.%s)이 있다. 다른 경로의 파일로 바꾼 것이면 "
                "'--map'에 3절 입력 No.와 새 경로를 주고 같은 하위 명령을 다시 수행한다" % ", ".join(map(str, gone)))
    return Outcome(EXIT_PASS, [message] + [route_line(r) for r in rows], {"inputs": rows}, message=message, hint=hint)


# ── roles: 역할 재판정 대조 ──────────────────────────────────────────────────

def role_key(roles):
    """대조 열쇠. 판정 불가는 역할을 맡지 않은 것이고, 원천 역할 이름 셋은 3절 뼈대 이름과 입력 문서 읽기 문서 이름이
    갈려 쓰이므로 하나로 본다."""
    return frozenset("원천" if r in SOURCE_ROLES else r for r in roles if r != UNJUDGED_ROLE)


def read_rejudged(path):
    data = read_json(path, "다시 가린 역할 JSON을")
    rows = data.get("inputs") if isinstance(data, dict) else None
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise InputStop("다시 가린 역할 JSON을 읽지 못했다", detail="%s: 'inputs' 가 객체 목록이 아니다" % path)
    out = []
    for r in rows:
        roles, no = r.get("roles"), r.get("no")
        if isinstance(roles, str):
            roles = split_roles(roles)
        if not isinstance(roles, list) or not all(isinstance(x, str) for x in roles):
            raise InputStop("다시 가린 역할 JSON을 읽지 못했다", detail="%s: 'roles' 가 글 목록이 아니다: %r" % (path, r))
        ascii_no = (isinstance(no, int) and not isinstance(no, bool)) or (isinstance(no, str) and dri.INPUT_NO.fullmatch(no.strip()))
        if no is not None and not ascii_no:     # ①·²·true 는 3절 입력 No.가 아니다(결정 305)
            raise InputStop("다시 가린 역할 JSON을 읽지 못했다", detail="%s: 'no' 가 3절 입력 No.나 null 이 아니다: %r" % (path, r))
        out.append({"no": int(no) if no is not None else None, "path": r.get("path"),
                    "roles": [dri.clean(x) for x in roles if dri.clean(x)], "grounds": r.get("grounds")})
    return out


def role_changes(rep, rejudged):
    """(역할 변경, 미제공 역할을 채운 새 문서, 원천 역할만 맡던 빠진 문서). 행은 {no, path, before, after, change, grounds}이고
    채운 문서 행에는 그 문서 종류의 다시 할 단계(stage)가 더 붙는다. 3절에 없는 문서가 맡은 역할이 모두 3절의 어느 문서도
    맡지 않았던 역할이면 채운 문서다(결정 기록 61번). 원천 역할(원천(참고)·정형 원천·비정형 원천)만 맡던 문서가 빠진 것은
    생성 재료가 빠진 것이 아니라 역할 변경이 아니다(결정 기록 65번). CQ 문서와 두 가이드는 대조하지 않는다."""
    written = {no: (item.path, split_roles(item.role)) for no, item in rep.inputs()}
    held = set().union(*(role_key(roles) for _, roles in written.values()))
    changes, filled, dropped, added = [], [], [], []
    redo = source_stage(rep) or NO_STAGE
    for r in rejudged:
        path, before = written.get(r["no"], (r["path"], []))
        if set(before + r["roles"]) & set(FIXED_ROLES):
            continue
        old, now = role_key(before), role_key(r["roles"])
        if old == now:
            continue
        row = {"no": r["no"], "path": r["path"] or path, "before": before, "after": r["roles"], "grounds": r["grounds"]}
        if r["no"] not in written and now == SOURCE_ONLY:
            added.append(dict(row, change=SOURCE_ADDED, stage=redo))
            continue
        if r["no"] not in written and not now & held:
            filled.append(dict(row, change=FILLED, stage=doc_route(r["roles"])[1]))
            continue
        if old == SOURCE_ONLY and not now:
            dropped.append(dict(row, change=SOURCE_DROPPED, stage=redo))
            continue
        row["change"] = "역할 값 바뀜" if old and now else "역할을 맡은 문서가 빠짐" if old else "역할을 맡은 문서가 더해짐"
        changes.append(row)
    return changes, filled, dropped, added


def role_line(c):
    where = "입력 No.%s" % c["no"] if c["no"] is not None else "새 입력 %s" % c["path"]
    change = "%s, %s" % (c["change"], c["stage"]) if "stage" in c else c["change"]
    return "%s: %s → %s(%s)" % (where, ", ".join(c["before"]) or "역할 없음", ", ".join(c["after"]) or "역할 없음", change)


FILLED_HINT = ("미제공 역할을 채운 새 입력은 역할 변경이 아니다. 다시 가린 역할과 근거를 사람에게 보이고(검증 분석 뒤는 그 입력 "
               "변경 요청의 계획 행 판단 근거, 생성 중은 다시 보인 ⑥의 3절 역할 판정 표) 'filled'의 'stage' 단계부터 이어 간다")


SOURCE_DROPPED_HINT = ("원천 역할만 맡는 문서를 빼거나 더한 것은 역할 변경이 아니다. 'stage'와 설계 리포트 2절 원천 참고 범위대로 "
                      "처리한다(fix-procedure.md 원천 역할 문서 변경 표). 1이면 계획서 'no_change'에 「원천 참고 범위 1이라 원천 문서를 "
                      "쓰지 않아 바꿀 곳 없음」만 적고, 2이면 '입력 변경' 계획 행 하나로 다음 차수 ⑧이 원천 대조 보고서를 다시 내며, "
                      "3·4이면 'source_rows'로 그 문서를 가리키는 행을 찾아 다시 판정해 계획한다. 생성 중은 다시 보인 ⑥의 3절 역할 "
                      "판정 표에 보인다")


def roles_cmd(rep, args):
    found, filled, dropped, added = role_changes(rep, read_rejudged(args.rejudged))
    lines = [role_line(c) for c in found + filled + dropped + added]
    message = "역할이 바뀐 입력이 %d건 있다" % len(found) if found else "역할이 바뀐 입력이 없다"
    if filled:
        message += ". 미제공 역할을 채운 새 입력이 %d건 있다" % len(filled)
    if dropped:
        message += ". 원천 역할만 맡던 입력이 %d건 빠졌다" % len(dropped)
    if added:
        message += ". 원천 역할만 맡는 입력이 %d건 더해졌다" % len(added)
    hints = []
    if found:
        hints.append("다시 가린 역할과 근거를 사람에게 보이고 ①부터 다시 할지 승인을 받는다. 검증 분석 뒤는 그 입력 변경 요청을 "
                     "'보류(재생성 승인 필요)'로 두고, 생성 중은 ⑥ 개별 확인 항목으로 묻는다")
    hints += [FILLED_HINT] if filled else []
    hints += [SOURCE_DROPPED_HINT] if dropped or added else []
    hint = ". ".join(hints) or "역할 변경이 아니다. 'changed'의 'stage' 단계부터 이어 간다"
    return Outcome(EXIT_PASS, [message] + lines,
                   {"role_changed": bool(found), "changes": found, "filled": filled, "source_dropped": dropped,
                    "source_added": added},
                   message=message, hint=hint)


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
    new = mapping.apply(old)
    kinds = classify(old, new)
    if all(k == "같음" for k in kinds.values()):
        return Outcome(EXIT_PASS, ["바뀐 입력이 없다"], {"kinds": {}}, hint="⑥ 답을 다시 받는다")
    roles = merged_roles(rep, mapping)
    blocked = cond2(kinds, roles, old, mapping, rep)
    if blocked:
        return blocked
    rows = [r for r in routes(roles, old, new, kinds) if r["change"] != "같음"]
    cq = any(r["stage"] == INCREMENTAL for r in rows)
    others = [r for r in rows if r["stage"] != INCREMENTAL]
    n = write_diff(rep, kinds, roles, old, new) if cq else 0
    listed = ["입력 No.%s(%s)" % (r["no"], r["change"]) for r in rows]
    moved = [r["path"] for r in rows if r["change"] == "경로만 바뀜"]
    tail = "차이 덩어리는 %d건이다" % n if cq else "CQ 문서는 바뀌지 않아 차이 덩어리가 없다"
    first = "부합 조건 1·2를 지났다: %s. %s" % (", ".join(listed), tail)
    if cq:
        hint = NEXT["compare"] + (". CQ 밖 입력은 'check'를 지난 뒤 'inputs'의 'stage' 단계부터 이어 간다" if others else "")
    else:
        hint = "CQ 문서는 바뀌지 않아 'labels'·'pair'·'check'를 하지 않는다. " + ROUTE_NEXT
    before = os.path.join(rep.folder, BEFORE_FILE)
    try:
        shutil.copyfile(rep.path, before)
    except OSError as e:
        raise OutputFail("증분 앞 사본을 쓰지 못했다", detail=str(e))
    return Outcome(EXIT_PASS, [first] + moved + [route_line(r) for r in others],
                   {"kinds": {str(k): v for k, v in kinds.items()}, "paths": moved, "inputs": rows},
                   hint=hint, detail={"증분 앞 사본": before})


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
    """짝지을 CQ 명세 행: (출처, 번호, 질문 원문, 값 뜻·단위, 등급, 통과 조건). 출처는 명세 출처 칸이 가리키는 CQ 문서의 3절
    입력 No. 다(찾지 못하면 None). 질문 원문과 통과 조건은 clean 뒤 글자, 등급은 CQ 확인 값 셋째 토막과 같은 값이다(결정 332)."""

    def __init__(self, src, row):
        self.src, self.no, self.text = src, row.no, dri.clean(row.text)
        self.value, self.grade, self.cond = row.value, dri.spec_grade(row.grade), dri.clean(row.cond)

    def key(self):
        return self.no

    def as_dict(self):
        return {"출처": self.src, "번호": self.no, "질문": self.text, "값": self.value, "등급": self.grade, "통과 조건": self.cond}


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


def is_changed(old, new):  # 질문 원문·값 뜻·단위·등급·통과 조건 가운데 하나라도 다름(결정 332)
    return (old.text, old.value, old.grade, old.cond) != (new.text, new.value, new.grade, new.cond)


def pair_cqs(old_rows, new_rows):
    """명세 비교 결과. CQ-짝.json 과 --json detail 「명세 비교」에 같은 객체로 낸다. 번호가 겹치면 Blocked."""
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
                else "등급 바뀜" if o.grade != n.grade else "통과 조건 바뀜"} for o, n in pairs if is_changed(o, n)]
    return {"pairs": [[o.as_dict(), n.as_dict()] for o, n in pairs], "added": [r.as_dict() for r in added],
            "removed": [r.as_dict() for r in removed], "changed": changed}


NO_RECORD_HINT = ("기록 파일을 쓰지 않았다. 'detail'의 '명세 비교'에서 바뀐 CQ('changed'의 갈래)·더한 CQ('added')·뺀 CQ"
                  "('removed')를 CQ 번호와 바뀜 종류마다 요청으로 적는다")


def pair(rep, before, record=True):
    result = pair_cqs(spec_cqs(before), spec_cqs(rep, matched_names(rep)))
    if isinstance(result, Blocked):
        return result
    if record:
        write_json(os.path.join(copies_of(rep), PAIR_FILE), result)  # check 가 읽음
    first = "부합 조건 6을 지났다: 짝 %d건(바뀜 %d건), 더함 %d건, 뺌 %d건" % (
        len(result["pairs"]), len(result["changed"]), len(result["added"]), len(result["removed"]))
    return Outcome(EXIT_PASS, [first], hint=None if record else NO_RECORD_HINT, detail={"명세 비교": result})


# ── check: 조건 5·8·9·10·11, 그리고 14 ───────────────────────────────────────

class CQs:
    """pair 가 쓴 CQ-짝.json."""

    def __init__(self, data):
        self.data = data

    def new_rows(self):
        return [p[1] for p in self.data.get("pairs", [])] + self.data.get("added", [])

    def changed(self):  # 더함·문장 바뀜·값 칸 바뀜·등급 바뀜·통과 조건 바뀜 CQ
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


def cq_items(rep, what):
    """항목 분해표(5.4절)를 CQ로 모은 {CQ 번호: 항목 이름 집합}. 연결표(5.1절)에 행이 있는데 항목 분해표나 그 칸이 없으면 입력 쪽
    멈춤(종료 코드 2)이다. 글은 read_report 가 ReportError(절·칸 없음)를 바꾸는 것과 같고, detail 에 그 파일 경로가 든다.
    표가 없는 리포트를 빈 이름 집합으로 세면 조건 8이 늘 지나기 때문이다."""
    try:
        return rep.item_names()
    except dri.ReportError as e:
        if not rep.rows("5.1"):
            return {}
        raise InputStop("%s 읽지 못했다(%s)" % (what, e.problem), detail=str(e))


def cond8(rep, before, cqs):
    """항목 분해표(5.4절)의 항목 칸으로 센다. 바뀌지 않은 CQ의 항목 이름 집합이 증분 앞 사본과 같고, 바뀐 CQ의 항목 이름이
    증분 앞 사본의 5.4절 항목·5.1절 사용 속성 이름 안에 있으면 지난다. CQ는 연결표(5.1절) 행 차례로 보고, 연결표에 행이 없는
    5.4절 CQ를 그 뒤에 본다."""
    old, now = cq_items(before, "증분 앞 사본을"), cq_items(rep, "설계 리포트를")
    changed = cqs.changed()
    known = {n for names in old.values() for n in names}
    known |= {n for pair in before.names("5.1", "사용 속성") for n in pair}
    order = [cq for cq, _ in rep.keyed_rows("5.1")]
    for cq in order + [c for c in now if c not in order]:
        names = now.get(cq, set())
        bad = bool(names - known) if cq in changed else names != old.get(cq, set())
        if bad:
            return "%s 5.4절 항목에 기존에 없는 답 요소" % cq
    return None


def cond9(rep, before, cqs):
    props = before.names("5.1", "사용 속성").union(before.names("6.3", "속성"))
    rels = set(before.rel_keys("7"))  # (관계, 출발, 도착)
    # 7절 방향이 허용하는 화살표. 한 관계는 한쪽 화살표만 받는다(작업목록 29). 방향이 닫힌 값(dri.REPORT_DIRECTS) 밖인 관계를
    # 거치면 받을 쪽을 정할 수 없어 새 구조로 센다
    ways = {d: w for w, d in dri.DIRECT_BY_WAYS.items()}
    allowed = {k: ways.get(dri.clean(r.get("방향", ""))) for k, r in before.keyed_rows("7")}
    for cq, path in rep.paths(cqs.changed()):  # 5.1 경로: 사용 속성과 홉 (관계, 출발, 도착)
        if path is None:
            return "%s의 5.1절 행이 없다" % cq
        if [p for p in path.props if p not in props]:
            return "%s 경로에 기존에 없는 속성" % cq
        if [h for h in path.hops if h not in rels]:
            return "%s 경로의 홉이 7절 관계와 다르다" % cq
        turned = [h for h, (_, _, _, arrow) in zip(path.hops, path.steps) if arrow not in (allowed.get(h) or ())]
        if turned:
            return "%s 경로가 7절 관계 '%s'의 방향이 허용하지 않는 쪽으로 거친다" % (cq, turned[0][0])
        written = dri.first_int(dri.pick(rep.cq_row(cq), "홉 수"))
        if written is not None and path.hop_counts and written != dri.route_hops(path):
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
        if reason == "설계 누락":
            return "%s 경로 없음 사유가 '설계 누락'이다" % c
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
        description="바뀐 입력을 문서 종류와 다시 할 단계로 가르고 다시 가린 역할을 대조하며, CQ 문서가 바뀐 몫은 증분 반영 "
                    "부합 조건의 스크립트 몫을 센다. 규칙 번호를 내지 않는다.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    helps = {"snapshot": "① 답 뒤 입력 확인 값 묶음을 설계 리포트에 쓰고 CQ 문서 사본을 남긴다",
             "changed": "입력마다 바뀐 종류, 3절 역할, 문서 종류, 다시 할 단계",
             "roles": "다시 가린 역할을 3절 역할 판정 표와 대조",
             "compare": "부합 조건 1·2: 바뀐 입력을 문서 종류로 가르기와 CQ 문서 짝",
             "labels": "부합 조건 3: 차이 덩어리마다 꼬리표 하나",
             "pair": "부합 조건 6: CQ 명세 짝짓기와 번호 안정",
             "check": "부합 조건 5·8·9·10·11과 14",
             "source_rows": "바뀌거나 빠진 원천 역할 문서를 가리키는 6.5절·원천 대조 보고서 행(결정 157)"}
    for name in ("snapshot", "changed", "roles", "compare", "labels", "pair", "check", "source_rows"):
        sp = sub.add_parser(name, help=helps[name]); sp.add_argument("report", help="설계 리포트")
        sp.add_argument("--json", action="store_true", help="표준 출력에 JSON 하나를 낸다")
        if name in ("changed", "compare"):
            sp.add_argument("--map", required=name == "compare", metavar="파일",
                            help="바꿀 입력 대응표(JSON). 3절 입력 No. → 새 경로")
        if name == "changed":
            sp.add_argument("--extra", nargs="+", action="extend", default=[], metavar="경로",
                            help="3절에 없는 참고 문서 경로")
        if name == "roles":
            sp.add_argument("--rejudged", required=True, metavar="파일",
                            help="다시 가린 역할 JSON({\"inputs\": [{\"no\", \"path\", \"roles\", \"grounds\"}]})")
        if name in ("pair", "check"):
            sp.add_argument("--before", required=True, metavar="파일",
                            help="증분 앞 사본(설계-리포트-증분앞.md). --note 의 명세 비교는 N차 설계 리포트")
        if name == "source_rows":
            sp.add_argument("--names", nargs="+", required=True, metavar="문서 이름",
                            help="바뀌거나 빠진 원천 역할 문서의 파일 이름")
            sp.add_argument("--source-report", metavar="파일", help="원천 대조 보고서(없으면 6.5절만 본다)")
        if name == "pair":
            sp.add_argument("--no-record", action="store_true",
                            help="입력-사본/CQ-짝.json 을 쓰지 않는다(--note 의 명세 비교)")
    return ap.parse_args()


def main(args):
    rep = read_report(args.report)
    if args.cmd == "snapshot":
        return snapshot(rep)
    if args.cmd == "changed":
        return changed(rep, args)
    if args.cmd == "roles":
        return roles_cmd(rep, args)
    if args.cmd == "compare":
        return compare(rep, args)
    if args.cmd == "labels":
        return labels(rep)
    if args.cmd == "source_rows":
        return source_rows(rep, args)
    before = read_report(args.before, "증분 앞 사본을")
    if args.cmd == "pair":
        return pair(rep, before, record=not args.no_record)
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
            text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
            print("%s: %s" % (name, text), file=sys.stderr)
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
        hint = INPUT_HINT.get(getattr(args, "cmd", None), HINT[code]) if code == EXIT_INPUT else HINT[code]
        body = {"code": STOP_CODE[code], "passed": False, "message_ko": message, "model_hint": hint,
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
