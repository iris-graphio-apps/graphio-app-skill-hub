#!/usr/bin/env python3
"""설계 리포트가 다음 단계로 가도 되는지 가리는 관문 검사.
규칙 번호(DOC·CQS 등)를 내지 않는다. 산출물 품질 지적이 아니라 다음 단계로 가도 되는지 가리는 관문이기 때문이다.

    python3 check_design_report.py <설계 리포트> --stage 설계 [--stop-file <멈춤 질문 파일>] [--json]
    python3 check_design_report.py <설계 리포트> --stage 검증뒤 --definition <정의 문서> [--json]

정의 문서만 보는 검사는 check_design_doc.py 가 맡는다. 이 스크립트는 그 검사를 넓히지 않는다.
읽는 설계 리포트(앞 차수 리포트·회차 사본 포함)의 문서 정보 표 스킬 판본이 재생성 경계(rule_catalog.REGENERATE_BEFORE)보다
앞이면 검사하지 않고 재생성 멈춤(종료 코드 2, OLD_OUTPUT_REGENERATE)으로 끝난다. 옛 형식을 읽는 분기는 두지 않는다.
종료 코드: 0 통과, 1 빠짐·어긋남·요청서 옮김 누락(다음 단계로 가지 않음), 2 입력 쪽 멈춤(설계를 바꾸는 외부 수정 포함),
3 처리하지 못한 예외, 4 출력 쓰기 실패(파일·표준 출력).

관문은 --stage 로 고른다.

    설계     관문 1(⑥ 출력 앞). 문서 정보 표, 리포트 판 「설계 단계」, 2절 설계안 확인 「확인 대기」, 12절 정한 쪽,
             2절 건수와 뒤 절 줄 수, 입력 해시(입력 확인 값 묶음, 문서 정보 표 칸에는 해시 없음), CQ 번호 참조,
             정의 문서가 아직 없음, 개인정보 패턴,
             같은 차수 회차 사본이 남은 채 ⑥에서 기다리던 판을 덮어쓰지 않았는지(진행 상태 파일이 마지막 회차 사본을 남긴
             ⑥ 큰 답 멈춤 질문 파일에서 기다리고 그 파일의 답 데이터를 아직 대조하지 않았으면, 그 사본 뒤에 사람이 답하기
             전 고친 판으로 본다).
             관계 설계 절 근거 칸에 원천 역할 문서가 오르지 않았는지.
             4절 필수 CQ 기준 줄(사람이 정한 기준이면 필수 질문 차례 결과 줄도)이 하나이고 정한 표기인지. 1차는 늘,
             N차는 앞 차수 설계 리포트의 그 줄을 읽을 수 있을 때만 센다.
             4절 CQ 명세를 읽어 표 아래 CQ 확인 값 묶음(번호별 질문 원문 해시 앞 12자/값 뜻·단위 해시 앞
             12자/등급, HTML 주석)을 새로 쓴다. 원문 CQ 문서에서는 CQ 명세의 질문 원문 인용이 그 출처에 글자 그대로
             있는지와 CQ 명세 건수 줄을 대조하고 의문형 줄(물음표로 끝나는 줄·표 행)을 세어 명세에 없는 물음 목록을
             낸다. 설계 리포트에서 이 묶음만 고쳐 쓰고 그 밖의 결과는 표준 출력으로만 낸다
    확인     관문 2(⑦ 진입 앞). 설계안 확인 결과, 2절 사유와 12절 답이 온 길, 2절 회차·건수와 회차 사본·12절 행,
             입력 해시. 지나면 ⑥ 동안만 두는 출력 폴더의 입력-사본/ 을 지우고 detail 「지운 입력 사본」에 그 경로를
             담는다(사람용 출력이면 지웠다는 한 줄을 더 낸다). 지우지 못하면 종료 코드 4다
    검증뒤   관문 4(검증 분석 앞). 리포트 판 「검증 뒤」, 남은 「정의 문서 작성 뒤 기재」·「확인 대기」, 2절 건수와 정의 문서
             규모 표, 정의 문서와의 이름 대조(설계 리포트 먼저 차례), 입력 해시, CQ 명세에서 다시 셈한 CQ 확인
             값(세 토막)과 CQ 명세 인용의 실재. CQ 문서 입력 해시가 다르면 GATE_CQ_HASH.
             관계 설계 절 근거 칸에 원천 역할 문서가 오르지 않았는지.
             설계 차이마다 수정 요청서 사람 요청 행 초안을 design_diff[] 의 '요청서 초안' 칸에 붙인다

대조 옵션
    --fix-request <N차 요청서> <N+1차 요청서>
             단계와 상관없이 N차 수정 요청서 「사람 요청과 CQ 변경」 절에서 옮겨야 할 행(출처와 상관없이 상태가
             「적용」·「적용 안 됨(…)」이 아닌 행)이 N+1차 요청서에 모두 있는지 No.로 대조한다. 빠지면 종료 코드 1.
             N+1차 요청서 표 비어 있지 않은 기준 칸이 <N>차 형식이 아니거나 옮겨야 할 행의 차수 값이 표 아래 묶음에 없어도 종료 코드 1.
             N+1차 요청서에 개인정보 패턴(전화번호·주민등록번호·이메일)이 있어도 종료 코드 1(걸린 줄과 패턴 이름만 냄)
    --envelope <답 데이터>
             --fix-request 와 함께 준다. 받는 쪽이 검증 분석 결과에서 고른 지적의 답 데이터를 --findings 로 받은 검증
             분석 결과와 대조한다. stop 이 analyzed 가 아니거나, seq 가 그 문서 정보 표 차수와 다르거나,
             design_report_sha12 가 설계 리포트 해시와 다르거나, analysis_sha12 가 검증 분석 결과 해시와 다르거나,
             rows[].key 가 3절 지적 식별자에 없으면 「이전 화면의 답」으로 입력 쪽 멈춤(종료 코드 2, GATE_INPUT).
             --findings 가 없어도 입력 쪽 멈춤
    --record-request-basis <요청서> [--basis-from <앞 요청서>]
             --stage 없이 부른다. 수정 요청서 「사람 요청과 CQ 변경」 절 표 아래 기준 확인 값 묶음(HTML 주석, 한 줄에
             <N>차 <해시 앞 12자>)을 쓴다. 이미 적힌 차수 값은 그대로 두고, 값이 없는 차수는 이 설계 리포트의 차수만 이
             파일로 센다. --basis-from 을 주면 그 파일의 묶음을 먼저 옮긴다. 옮겨야 할 행 가운데 기준이 이 설계
             리포트와 다른 행을 detail 「기준이 다른 행」에 낸다. 비어 있지 않은 기준 칸이 <N>차 형식이 아니거나 옮겨야 할 행의 차수 값이 묶음에 없으면 종료 코드 1.
             요청서에 개인정보 패턴이 있으면 묶음을 쓰지 않고 종료 코드 1(사람 말은 그대로 적되 걸린 부분만 가림)
    --external
             검증뒤 에서 검증만 모드의 외부 수정 자리임을 알린다. 설계 차이가 있으면 차례 위반 대신 설계를 바꾸는 외부
             수정으로 보고 검사하지 않고 멈춘다(종료 코드 2)
    --findings <검증 분석 결과>
             검증뒤 끝에서 검증 분석 결과의 Error·Warning 지적마다 수정 성격(정비·설계 변경·입력 변경, 답 전이면
             결정 필요)을 갈라 nature[] 에 낸다. 검증 분석 결과가 재생성 경계보다 앞 판이면 성격을 가르지 않고
             재생성 멈춤(종료 코드 2, OLD_OUTPUT_REGENERATE)으로 끝난다. 지적의 규칙이 규칙 목록에 없거나 상태가
             '사용'이 아니면 성격을 가르지 않고 입력 쪽 멈춤(종료 코드 2, GATE_INPUT)으로 끝난다. 그 밖에는 종료 코드에
             영향이 없다

보조 출력: --diff 는 같은 차수의 앞 사본과 지금 판의 차이를 낸다. 첫 줄은 건수이고 그 아래에 더하거나 뺀 개념·관계와
바뀐 5.1절 행을 하나마다 한 줄로 모두 적는다. 관문 판정에 영향이 없다.
--stage 멈춤 --stop-file <파일> 은 멈춤 질문 파일의 칸을 검사하고(① 멈춤 질문 파일이면 설계 리포트 4절 필수 CQ 기준
줄과 필수 질문 차례 결과 줄도 센다), 통과하면 accept[] 를 멈춤 표지·설계 리포트 차수·남은 항목·파일 종류로 채우고 칸에서
그린 글을 그 파일 text_md 에 넣고 표준 출력에 낸다. --answers <답 데이터> 를 더하면 답 데이터를 그 파일과 대조한다. 답 '나'
행이면 바꿀 입력(inputs[])을 3절·실행 폴더·입력 목록 파일과 대조하고(입력 목록 파일은 최상위 inputs 목록만 읽음), 지나면
input_delta.py 대응표 형식의 <이름>-입력대응-<stop>-<seq>.json 을 출력 폴더에 쓴다.
단계 멈춤(s1·s6)이면 그 멈춤의 걸음(STOP_STEPS)이 같은 출력 폴더의 진행 상태 파일 <이름>-진행.json 에 열려 있는지도
세고, 열려 있지 않으면 어긋남 행에 부를 progress.py start 명령을 적는다. 되묻기 넷은 걸음을 세지 않는다. --answers 없이
통과하면 그린 글을 쓴 뒤 진행 상태 파일에 이 멈춤을 progress.py wait 와 같은 함수로 적고(다시 돌리거나 wait 를 한 번 더
불러도 같은 파일이다) detail 「진행 상태 파일」에 그 경로를 담는다. 사람용 출력이면 적었다는 한 줄을 표준 오류에 낸다
(표준 출력은 그린 글 그대로다). 진행 상태 파일을 읽지 못하면 어긋남 행으로 막고, 쓰지 못하면 종료 코드 4다. 막히면
진행 상태 파일을 쓰지 않는다. --answers 대조가 지나면 진행 상태 파일 answered_file 칸에만 이 멈춤 질문 파일 이름을 적고
기다리는 멈춤 칸은 그대로 둔다(부르는 쪽은 그 칸으로 멈춤을 가른다).
⑥ 큰 답 멈춤 질문 파일(stop s6, upper[] 0건)이 --answers 없이 지나면 진행 상태 파일을 적은 뒤 설계 리포트를 그 차수의
회차 사본 <이름>-온톨로지-설계-리포트-N차-r<n>.md 로 바이트 그대로 남기고 detail 「회차 사본」에 그 경로를 담는다(사람용
출력이면 표준 오류에 한 줄). 사본을 남긴 뒤 진행 상태 파일 round_copy_file 칸에 이 멈춤 질문 파일 이름을 적는다. 회차
사본은 멈춤 질문 파일 회차 하나에 하나다. 검사 앞 round_copy_file 이 이 파일이고 마지막 회차 사본 뒤에 12절 ⑥ 답 행이
없으면, 같은 회차를 다시 검사한 것이라 사본을 더하지 않고 그 회차의 사본을 덮어쓴다. 사본을 쓰지 못하면 종료 코드 4다.
①·⑥ 요약은 목록을 건수로 접지 않고 줄 끝을 자르지 않는다. 항목을 모두 그리고 120칸(한글 2칸)이 넘는 줄만 빈칸
자리에서 나눈다. 실행 환경(입력 목록 파일 inputs.json 의 env)과 상관없이 같은 글이다. 줄이는 일은 스킬을 부르는 쪽이 한다.
--render-stage6 은 칸 형 표로 형만 세고(어긋나면 종료 코드 1) 멈춤 질문 파일로 출력을 다시 그린다. ①·⑥에서 큰 답을
묻는 파일은 설계 리포트에서 그린 요약을 앞에 붙인다. 요약에 옮기는 설계 리포트 칸의 스크립트 옵션 이름은 업무 말로
바꿔 그리고, 설계 리포트 파일 글자는 바꾸지 않는다.

--json 이면 표준 출력에 JSON 하나를 낸다. 칸은 code·stage·passed·missing·mismatches·design_diff·cq_changes·nature·
message_ko·model_hint·detail 이다. code 는 멈춤 목록(references/stop-catalog.md) 1장 표의 코드 이름이고 통과하면 null
이다. message_ko 는 사람용 문장이라 해시·옵션 이름을 넣지 않는다. 원문 예외와 종료 코드 숫자는 detail 에만 둔다.
"""
import argparse
import json
import os
import re
import shlex
import shutil
import sys
import tempfile
import unicodedata

import check_design_doc as cdd
import definition_index as di
import analyze_findings as af
import design_report_index as dri  # 읽기·비교·대조는 모두 이 모듈
import rule_catalog as rc  # --findings 지적의 규칙이 목록에 있고 '사용'인지 본다
import input_delta as idl  # 3절 입력은 바꿀 입력 대응표를 읽는 compare 와 같은 읽기로 센다
import progress as pg  # 진행 상태 파일은 progress.py 와 같은 함수로 읽고 적는다

STAGES = ("설계", "확인", "검증뒤", "멈춤")
GATES = {"설계": "관문 1(⑥ 출력 앞)", "확인": "관문 2(⑦ 진입 앞)", "검증뒤": "관문 4(검증 분석 앞)",
         "멈춤": "멈춤 질문 파일 검사"}
NEXT = {"설계": "⑥ 출력을 내지 않는다", "확인": "⑦로 가지 않는다", "검증뒤": "검증 분석을 하지 않는다",
        "멈춤": "멈춤 질문을 내지 않는다"}

EXIT_PASS, EXIT_BLOCKED, EXIT_INPUT, EXIT_SKILL, EXIT_ENV = 0, 1, 2, 3, 4  # 4는 출력 쓰기 실패(파일·표준 출력)만, 10은 내지 않음
# 멈춤 JSON code. 멈춤 목록 1장 표의 코드 이름이다. 같은 종료 코드라도 어느 자리인지 이 이름으로 가른다
GATE_FAILED, GATE_CQ_HASH, DESIGN_FIRST_ORDER = "GATE_FAILED", "GATE_CQ_HASH", "DESIGN_FIRST_ORDER"
CARRY_MISSING, EXTERNAL_DESIGN_CHANGE = "CARRY_MISSING", "EXTERNAL_DESIGN_CHANGE"   # 요청서 옮김 누락 1, 외부 설계 변경 2
OLD_OUTPUT_REGENERATE = "OLD_OUTPUT_REGENERATE"
STOP_CODE = {EXIT_INPUT: "GATE_INPUT", EXIT_SKILL: "SKILL_UNEXPECTED", EXIT_ENV: "OUTPUT_WRITE_FAILED"}
HINT = {EXIT_INPUT: "입력 문서나 경로를 확인한다. 입력이 바뀌었으면 입력 목록을 고쳐 ①부터 다시 한다. 설계 리포트를 고쳐 "
                    "입력에 맞추지 않는다",
        EXIT_SKILL: "스크립트를 고치지 말고 사용자에게 알린다",
        EXIT_ENV: "출력 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 관문을 다시 수행한다"}

PENDING = dri.PENDING
PENDING_SECTIONS = ("10", "13")  # 이 표기를 절 전체에 허용. 6.1절은 대표 표시 칸만
CQ_BLOCK_MISSING = "4절 CQ 명세 표 아래 CQ 확인 값 묶음(관문 1이 쓰는 HTML 주석)"
UNLISTED = "명세에 없는 물음"      # --json detail 칸. CQ 문서 후보 물음 가운데 4절 CQ 명세 질문 원문에 없는 것
WAITING = "확인 대기"
STOP_HASH = "멈춤 질문 파일 설계 리포트 해시"
# 해시를 대조한 자리의 사람용 문장. 사람용 출력에는 해시 값을 싣지 않는다
HASH_TEXT = {STOP_HASH: "설계 리포트가 멈춤 질문 파일을 쓴 뒤 바뀌었다"}


class InputStop(Exception):
    """입력 쪽 멈춤(종료 코드 2). message 는 사람용 문장이고 해시·경로는 detail 에만 둔다.
    hint 를 주면 멈춤 JSON 의 model_hint 를 그 글자로 낸다."""

    def __init__(self, message, detail="", hint=None, code=None):
        super().__init__(message)
        self.message, self.detail, self.hint, self.code = message, detail, hint, code


class OutputFail(Exception):
    """출력 파일 쓰기 실패(종료 코드 4). 설계 리포트 CQ 확인 값, 수정 요청서 기준 확인 값, 멈춤 질문 파일 text_md,
    바꿀 입력 대응표를 쓰다 실패할 때 난다."""

    def __init__(self, message, detail=""):
        super().__init__(message)
        self.message, self.detail = message, detail


INPUT_ERRORS = (InputStop, di.ReadError, af.PreviousError, json.JSONDecodeError)


class Result:
    """관문 한 번의 결과. missing 은 빠진 칸, mismatches 는 어긋난 자리, blocks 는 차례 위반 같은 멈춤이다.
    cq_changes 는 관문 4가 찾은 CQ 변경이고 이것만 있어도 막는다(CQ 문서의 질문 밖 줄만 바뀐 경우).
    external 은 검증만 모드 외부 수정 자리에서 설계 차이가 나와 검사하지 않고 멈춘 것(종료 코드 2), carry_lost 는
    N+1차 수정 요청서에 옮기지 않은 N차 요청서 행의 No. 목록이다."""

    def __init__(self, stage):
        self.stage = stage
        self.missing, self.mismatches, self.design_diff, self.cq_changes, self.nature = [], [], [], [], []
        self.blocks, self.detail = [], {}
        self.external, self.carry_lost = False, []

    def expect(self, label, actual, expected):
        if actual is None:
            self.missing.append(label)
        elif dri.clean(actual) != expected:
            self.mismatch(label, actual, expected)

    def expect_count(self, name, written, actual):
        if written is None:
            self.missing.append("2절 '%s' 건수" % name)
        elif written != actual:
            self.mismatch("2절 '%s' 건수" % name, written, actual)

    def mismatch(self, where, written, expected):
        self.mismatches.append({"자리": where, "적힌 값": written, "맞아야 할 값": expected})

    def block(self, message, hint):
        self.blocks.append({"까닭": message, "할 일": hint})

    def blocked(self):
        return bool(self.missing or self.mismatches or self.blocks or self.cq_changes)

    def hash_changed(self):
        """CQ 명세나 CQ 문서가 4절 CQ 명세 표 아래 CQ 확인 값 묶음과 달라졌는가."""
        return bool(self.cq_changes)

    def code(self):
        if not self.blocked():
            return None
        if self.external:
            return EXTERNAL_DESIGN_CHANGE
        if self.hash_changed():
            return GATE_CQ_HASH
        if self.blocks:
            return DESIGN_FIRST_ORDER
        return CARRY_MISSING if self.carry_lost else GATE_FAILED

    def exit_code(self):
        """설계를 바꾸는 외부 수정은 입력 쪽 멈춤 2, 그 밖의 막힘은 1, 통과는 0."""
        if self.external:
            return EXIT_INPUT
        return EXIT_BLOCKED if self.blocked() else EXIT_PASS

    def message_ko(self):
        gate = GATES[self.stage]
        code = self.code()
        if code is None:
            return "%s 통과" % gate
        if code == EXTERNAL_DESIGN_CHANGE:
            return ("%s에서 사람이 고친 정의 문서에 설계를 바꾸는 차이가 있어 검사하지 않고 멈췄다(설계 차이 %d건)"
                    % (gate, len(self.design_diff)))
        if code == CARRY_MISSING:
            return ("<N>차 수정 요청서의 행 %d건(No. %s)이 <N+1>차 수정 요청서에 옮겨지지 않아 다음 단계로 가지 않는다"
                    % (len(self.carry_lost), ", ".join(map(str, self.carry_lost))))
        if code == GATE_CQ_HASH:
            return ("%s에서 CQ 명세나 CQ 문서가 설계 리포트 4절 CQ 명세 표 아래 CQ 확인 값 묶음과 달라 다음 단계로 가지 "
                    "않는다(CQ %d건)"
                    % (gate, len(self.cq_changes)))
        if code == DESIGN_FIRST_ORDER:
            return "%s에서 %s" % (gate, self.blocks[0]["까닭"])
        return "%s에서 빠진 칸 %d건·어긋난 자리 %d건이 나와 다음 단계로 가지 않는다" % (
            gate, len(self.missing), len(self.mismatches))

    def model_hint(self):
        code = self.code()
        if code is None:
            return "'detail.text_md'를 고치지 않고 낸다" if self.stage == "멈춤" else "다음 단계로 간다"
        if code == EXTERNAL_DESIGN_CHANGE:
            return EXTERNAL_HINT
        if code == CARRY_MISSING:
            return ("빠진 No.의 행을 <N>차 수정 요청서 「사람 요청과 CQ 변경」 절에서 <N+1>차 수정 요청서의 같은 절로 옮겨 적은 뒤 "
                    "다시 검사한다")
        if code == GATE_CQ_HASH:
            return "CQ 문서를 바꿨으면 '--fix'로 설계 수정 차수에서 반영한다"
        if code == DESIGN_FIRST_ORDER:
            return self.blocks[0]["할 일"]
        return ("'missing'·'mismatches'의 자리를 고친 뒤 같은 '--stage'로 다시 수행한다. 통과하기 전에는 %s"
                % NEXT[self.stage])

    def print_human(self):
        if "text_md" in self.detail:  # 모델이 이 출력을 그대로 내므로 그린 글 밖의 줄을 앞에 섞지 않음
            print(self.detail["text_md"])
            for name, keys in self.detail.get("답 데이터", {}).items():
                if keys:
                    print("- %s: %s" % (name, ", ".join(map(str, keys))))
            if self.detail.get(PROGRESS_KEY):  # 표준 출력은 모델이 그대로 내는 글이라 적었다는 줄은 표준 오류로 낸다
                sys.stdout.flush()
                print("진행 상태 파일 '%s'에 이 멈춤을 적었으니 'progress.py wait'를 따로 부르지 않는다"
                      % os.path.basename(self.detail[PROGRESS_KEY]), file=sys.stderr)
            if self.detail.get(ROUND_COPY):
                sys.stdout.flush()
                print("이 회차의 설계 리포트를 '%s'로 남겼으니 회차 사본을 따로 쓰지 않는다"
                      % os.path.basename(self.detail[ROUND_COPY]), file=sys.stderr)
            return
        if "설계 차이" in self.detail:
            print(self.detail["설계 차이"])
        print(self.message_ko())
        if self.detail.get(COPIES_REMOVED):
            print("⑦로 가므로 입력 사본 폴더(%s)를 지웠다" % self.detail[COPIES_REMOVED])
        for m in self.missing:
            print("- 빠짐: %s" % m)
        for m in self.mismatches:
            where = str(m.get("자리", ""))
            if where.startswith("4절 CQ ") and where.endswith(" 확인 값"):
                continue        # CQ 확인 값 어긋남은 아래 CQ 변경 줄로 낸다
            if "까닭" in m:
                lost = "(No. %s)" % ", ".join(map(str, m["No."])) if m.get("No.") else ""
                print("- 어긋남: %s: %s%s" % (m.get("자리") or m.get("대상 키"), m["까닭"], lost))
            elif "해시" in where:     # 해시 값은 사람용 줄에 싣지 않는다
                print("- 어긋남: %s" % HASH_TEXT.get(where, "%s가 다르다" % where))
            else:
                print("- 어긋남: %s: %s → %s" % (m["자리"], m["적힌 값"], m["맞아야 할 값"]))
        for d in self.design_diff:
            print("- 설계 차이: %s %s %s" % (d["종류"], d["대상 키"], d["갈래"]))
        for c in self.cq_changes:
            print("- CQ 변경: %s %s" % (c["cq"], c["갈래"]))
        for q in self.detail.get(UNLISTED, []):
            print("- %s: %s %d줄 「%s」" % (UNLISTED, q["문서"], q["줄"], q["글"]))
        for b in self.blocks:
            print("- 멈춤: %s. %s" % (b["까닭"], b["할 일"]))
        for n in self.nature:
            where = "(대조한 곳: %s)" % n["대조한 곳"] if n.get("대조한 곳") else ""
            print("- 성격: %s %s %s%s" % (n["지적"], n["규칙"], n["성격"], where))


def read_report(path, what):
    """설계 리포트(또는 그 사본)를 읽는다. 읽지 못하면 입력 쪽 멈춤, 재생성 경계보다 앞 판이면 재생성 멈춤. what 은
    '…을/를' 까지 적은 이름이다."""
    try:
        rep = dri.read_report(path)
    except dri.ReportError as e:
        raise InputStop("%s 읽지 못했다(%s)" % (what, e.problem), detail=str(e))
    if dri.old_report(rep):  # 옛 칸 이름을 읽는 분기는 두지 않는다
        raise InputStop("%s 읽지 않는다(%s이다). 새 폴더에서 생성부터 다시 한다" % (what, af.OLD_OUTPUT), detail=path,
                        code=OLD_OUTPUT_REGENERATE)
    return rep


def report_stage(rep):
    """문서 정보 표 「리포트 판」 값. 행이 없으면 입력 쪽 멈춤."""
    if "리포트 판" not in rep.info:
        raise InputStop("설계 리포트 문서 정보 표에 리포트 판 행이 없다", detail=rep.path)
    return rep.info["리포트 판"]


# ── 관문 1: --stage 설계 ──────────────────────────────────────────────────────

DECIDED_BY = ("사람 수정", "사람", "기본값(사람 확인 없음)")


def decided_head(row):  # 정한 쪽 칸에서 ' · ' 앞 글자
    return dri.clean(row.get("정한쪽", "")).split(" · ")[0].strip()


def no_human(row):
    return decided_head(row) == "기본값(사람 확인 없음)"


# 2절 행 이름과 뒤 절. 절 항목은 절 번호 또는 (절, 행 거르기 함수)
COUNT_SECTIONS = (("개념", ("6.1",)), ("관계", ("7",)), ("확인 필요 사항", ("8",)),
                  ("제외 항목", ("9.1", "9.2")), ("입력 문서 간 불일치", ("11",)),
                  ("사람 확인 없음", (("12", no_human),)))


OLD_GRADE_ROW = "자료 등급"  # 0.5.0에서 지운 문서 정보 표 행. 옛 리포트에 남았으면 읽지 않고 알리기만 한다


def check_design_stage(rep, res):
    if OLD_GRADE_ROW in rep.info:
        res.detail["알림"] = "옛 '자료 등급' 행은 읽지 않았다"
    for key, value in rep.info.items():
        if key == OLD_GRADE_ROW:
            continue
        if not value.strip():
            res.missing.append("문서 정보 표 '%s' 행" % key)
    res.expect("리포트 판", report_stage(rep), "설계 단계")
    res.expect("2절 설계안 확인", rep.summary_value("설계안 확인"), WAITING)
    for no, row in this_round_rows(rep):
        if dri.clean(row.get("고른값", "")) == WAITING and not row.get("정한쪽", "").strip():
            continue
        if decided_head(row) not in DECIDED_BY:
            res.mismatch("12절 No.%s 정한 쪽" % no, row.get("정한쪽"), " / ".join(DECIDED_BY))
    rep.pending_outside(PENDING, PENDING_SECTIONS, allow=("6.1", "대표표시"), res=res)
    for name, secs in COUNT_SECTIONS:  # 2절 행 이름과 절
        if not any(rep.is_pending(s if isinstance(s, str) else s[0]) for s in secs):
            res.expect_count(name, rep.summary_count(name), sum(rep.count_rows(s) if isinstance(s, str)
                                                                else sum(1 for _, r in rep.rows(s[0]) if s[1](r))
                                                                for s in secs))


PATTERN_BASIS_TITLE = ("구조", "패턴", "근거")  # 제목 낱말
REQUIRE_PATTERN_BASIS = False


def check_pattern_basis(rep, res, stage):
    """구조 패턴 선택 근거 절. 번호가 아니라 제목 낱말로 찾고, 표만 있고 설명 문장이 없으면 빠짐으로 센다."""
    if not REQUIRE_PATTERN_BASIS:
        return
    span = af.find_section(rep.heads, PATTERN_BASIS_TITLE)
    if span is None:
        res.missing.append("구조 패턴 선택 근거 절")
        return
    table_mark = chr(124)  # 표 줄의 첫 글자
    prose = [ln for ln in rep.lines[span[0]:span[1]]
             if ln.strip() and not ln.lstrip().startswith(("#", table_mark))]
    if not prose:
        res.missing.append("구조 패턴 선택 근거 절의 설명 문장(표만 있음)")


def sha12(path):
    return dri.sha12_file(path)


INPUT_ROWS = ("CQ 문서", "참고 문서", "스타일 가이드", "서식 가이드")
RESNAPSHOT = "입력을 옮겼으면 'input_delta.py compare'로 내용이 그대로인지 먼저 확인한 뒤 'input_delta.py snapshot'을 다시 돌린다. 묶음은 손으로 고치지 않는다"


def check_input_hashes(rep, res, skip=()):
    """입력 확인 값 묶음의 해시를 문서 정보 표 입력 행 경로마다 지금 파일과 대조한다. 다르면 입력 쪽 멈춤.
    묶음에 값이 없는 경로와 묶음에만 있는 경로는 res 의 빠짐으로, 문서 정보 표 칸에 드러난 해시는 어긋남으로 센다.
    skip 에 든 행은 해시가 달라도 멈추지 않는다."""
    for key, value in rep.info.items():
        if dri.HASH12.search(value):
            res.mismatches.append({"자리": "문서 정보 표 '%s' 행" % key,
                                   "까닭": "표 칸에 해시를 적지 않는다. 해시는 스크립트가 입력 확인 값 묶음에 쓴다"})
    for path in rep.stray_input_values(INPUT_ROWS):
        res.missing.append("문서 정보 표 입력 행의 경로(입력 확인 값 묶음에만 있음: %s). 표의 경로를 바로잡는다. %s" % (path, RESNAPSHOT))
    for label, path, written in rep.input_hashes(INPUT_ROWS):
        if written is None:
            res.missing.append("입력 확인 값 묶음의 입력 해시('%s' 행 경로: %s). %s" % (label, path, RESNAPSHOT))
            continue
        full = rep.resolve(path)
        if not os.path.exists(full):
            raise InputStop("입력 파일이 없다", detail=path)
        if sha12(full) != written and label not in skip:
            raise InputStop("입력 문서가 설계 리포트를 쓴 뒤 바뀌었다", detail="%s (%s → %s)" % (label, written, sha12(full)))


def check_cq_spec(rep, res):
    """관문 1·4. 4절 CQ 명세 표와 읽는 칸이 있는가. 없으면 빠짐으로 세고 거짓이다. 이 표를 읽는 관문 검사는 참일
    때만 돈다. 'CQ 번호' 칸에서 번호를 읽지 못한 행은 CQ 확인 값 묶음에 들지 않아 관문 4·5 대조에서 빠지므로,
    그 행마다 빠짐 「4절 CQ 명세 n행 CQ 번호」(n은 표 안 행 차례) 한 건을 센다."""
    try:
        rows = dri.read_cq_spec(rep)
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        res.missing.append(e.detail)
        return False
    res.missing += ["4절 CQ 명세 %d행 CQ 번호" % (n + 1) for n, r in enumerate(rows) if r.no is None]
    return True


QUESTION_END = ("?", "？")
COUNT_LINE = re.compile(r"CQ\s*명세\s*(\d+)\s*건\s*[(（]\s*CQ\s*문서\s*(\d+)\s*건")   # 4절 건수 줄의 n·m
COUNT_LINE_MISSING = "4절 건수 줄('CQ 명세 <n>건(CQ 문서 <m>건에서)' 형식)"


def squeeze(text):
    """인용 대조용 글자. 줄바꿈(표 칸의 <br> 포함)과 연속 공백을 공백 하나로 맞춘다."""
    return re.sub(r"\s+", " ", re.sub(r"<br\s*/?>", " ", text or "")).strip()


def candidate_questions(lines):
    """CQ 문서의 후보 물음 [(줄 번호(1부터), 글)]. 물음표로 끝나는 줄과 표 행(머리·구분 줄 뺌)을 모양으로만 센다.
    CQ 를 해석하지 않으므로 물음표 없이 쓴 물음은 잡지 못한다."""
    out, in_table = [], False
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s.startswith("|"):
            in_table = False
            if s.endswith(QUESTION_END):
                out.append((i + 1, s))
            continue
        cells = af.split_row(s)
        if all(dri.SEPARATOR.fullmatch(c or "-") for c in cells):
            continue
        if in_table:
            out.append((i + 1, " | ".join(c for c in cells if c)))
        in_table = True  # 표의 첫 줄은 머리
    return out


def count_line(rep):
    """4절 표 밖 건수 줄 「CQ 명세 n건(CQ 문서 m건에서)」 의 (n, m). 없으면 None."""
    span = dri.section_span(rep, dri.CQ_SECTION)
    for ln in rep.lines[span[0]:span[1]] if span else []:
        m = COUNT_LINE.search(ln)
        if m and not ln.strip().startswith("|"):
            return int(m.group(1)), int(m.group(2))
    return None


def cq_documents(rep):
    """문서 정보 표 「CQ 문서」 행 파일 {파일 이름: 글}. 읽지 못하면 ReadError(종료 코드 2)."""
    return {dri.nfc(os.path.basename(p)): di.read_text(rep.resolve(p)) for p in rep.info_paths("CQ 문서")}


def unlisted_questions(docs, quotes):
    """CQ 문서마다 센 후보 물음 수와, 4절 CQ 명세 질문 원문(quotes, squeeze 한 글자)에 없는 후보 [{문서, 줄, 글}]."""
    found, unlisted = 0, []
    for name, doc in docs.items():
        for line, text in candidate_questions(doc.splitlines()):
            found += 1
            cand = squeeze(text)
            if not any(q in cand or cand in q for q in quotes):
                unlisted.append({"문서": name, "줄": line, "글": text})
    return found, unlisted


def stage1_unlisted(rep):
    """① 요약에 보일 명세에 없는 물음. 4절 CQ 명세 표가 없으면 견줄 명세가 없어 빈 목록이다(① 멈춤 검사는 그 표를 빠짐으로
    먼저 세어 그리지 않는다)."""
    try:
        rows = dri.read_cq_spec(rep)
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return []
    return unlisted_questions(cq_documents(rep), [q for q in (squeeze(r.text) for r in rows) if q])[1]


def check_cq_quotes(rep, res):
    """관문 1·4와 ① 멈춤 질문 파일 검사. 4절 CQ 명세 행마다 질문 원문이 출처 칸이 가리키는 CQ 문서(문서 정보 표 「CQ 문서」 행 파일 가운데
    이름이 맞는 것)에 글자 그대로 있는지 본다. 같은 자리에서 CQ 문서마다 후보 물음을 세어 건수 줄의 m과, 명세 행
    수를 n과 대조하고, 질문 원문에 없는 후보를 detail 「명세에 없는 물음」에 낸다. 이 목록은 관문을 막지 않고
    ① 멈춤에서 사람이 물음마다 확인한다."""
    rows = dri.read_cq_spec(rep)
    docs = cq_documents(rep)
    texts = {name: squeeze(text) for name, text in docs.items()}
    quotes = []
    for r in rows:
        quote, who = squeeze(r.text), r.key or "설계 리포트 %d줄" % (r.line + 1)
        if not quote:
            continue
        quotes.append(quote)
        name = dri.source_name(r.source, list(docs))
        if name is None:
            res.missing.append("4절 CQ 명세 %s 출처 칸의 CQ 문서 이름(문서 정보 표 'CQ 문서' 행의 파일 이름)" % who)
        elif quote not in texts[name]:
            res.mismatch("4절 CQ 명세 %s 질문 원문" % who, r.text, "CQ 문서에 그대로 있는 글자")
    found, unlisted = unlisted_questions(docs, quotes)
    res.detail[UNLISTED] = unlisted
    written = count_line(rep)
    if written is None:
        res.missing.append(COUNT_LINE_MISSING)
        return
    for label, value, actual in (("CQ 명세 <n>건", written[0], len(rows)), ("CQ 문서 <m>건", written[1], found)):
        if value != actual:
            res.mismatch("4절 건수 줄의 %s" % label, value, actual)


def check_cq_refs(rep, res):
    known = dri.spec_numbers(rep)
    for sec in ("6.1", "7"):
        for no, cq in rep.cited_cqs(sec, "근거cq"):
            if cq not in known:
                res.mismatch("%s절 No.%s 근거 CQ" % (sec, no), cq, "4절 CQ 명세에 있는 CQ 번호")


SOURCE_ROLE = "원천(참고)"  # 3절 역할 칸. 이 역할만 가진 문서는 설계 재료가 아니다(겸한 역할이 있으면 재료로 쓸 수 있음)


def check_join_sources(rep, res):
    """관문 1·4. 3절에서 역할이 「원천(참고)」인 문서의 파일 이름이 7절 관계 행의 연결 근거 칸에 나오면 어긋남이다."""
    view = idl.DeltaReport(rep.path, rep.lines, rep.info, rep.heads, rep.text)
    sources = {dri.nfc(os.path.basename(item.path)) for _, item in view.inputs() if item.role == SOURCE_ROLE}
    for _, row in rep.rows("7"):
        basis = dri.nfc(dri.pick(row, "연결 근거"))
        if any(name in basis for name in sources):
            res.mismatches.append({"자리": "7절 %s 근거 칸" % dri.clean(row.get("관계", "")),
                                   "까닭": "원천 역할 문서를 연결 근거로 썼다"})


def this_round_rows(rep):
    """12절에서 이번 차수에 더한 행만 고른다. 앞 차수 행으로 관문 1·2를 통과시키지 않는다."""
    rows = rep.rows("12")
    prev_path = rep.info_path("앞 차수 설계 리포트")
    if not prev_path:
        return rows
    prev = read_report(rep.resolve(prev_path), "앞 차수 설계 리포트를")  # 읽지 못하면 InputStop, 종료 코드 2
    old = {no for no, _ in prev.rows("12")}
    return [(no, row) for no, row in rows if no not in old]


def check_definition_absent(rep, res):
    own = rep.info_path("정의 문서")
    if not own:
        res.missing.append("문서 정보 표 '정의 문서' 행의 경로")
        return
    prev_path = rep.info_path("앞 차수 설계 리포트")
    if prev_path and own == read_report(rep.resolve(prev_path), "앞 차수 설계 리포트를").info_path("정의 문서"):
        res.mismatches.append({"자리": "문서 정보 표 '정의 문서' 행", "까닭": "정의 문서 행을 이번 차수 경로로 갱신하지 않았다"})
        return
    path = rep.resolve(own)
    if os.path.exists(path):
        res.mismatches.append({"자리": "문서 정보 표 '정의 문서' 행", "경로": path,
                               "까닭": "정의 문서가 설계안 확인보다 먼저 생겼다"})


def copy_round(path):  # 회차 사본 이름 -r<n> 의 n
    m = re.search(r"-r(\d+)\.md$", dri.nfc(os.path.basename(path)))
    return int(m.group(1)) if m else 0


def answer_rows(rep):
    """12절에서 ⑥ 답을 적은 행의 No. 집합. 멈춤이 「설계안 확인」·「⑥(N차)」 이거나 대상이 입력 문서인 행이다."""
    return {str(no) for no, row in rep.rows("12")
            if dri.clean(row.get("멈춤", "")) == "설계안 확인" or SIX_ROUND.match(dri.clean(row.get("멈춤", "")))
            or dri.clean(dri.pick(row, "대상")).startswith("입력 문서")}


def check_round_copies(rep):
    """관문 1. 같은 차수 회차 사본이 남았는데 설계 리포트가 새 판임을 보이지 못하면 앞 실행이 ⑥에서 기다리던
    「확인 대기」 판을 덮어쓴 것으로 보고 입력 쪽 멈춤. 관문 1에서는 2절 설계안 확인이 「확인 대기」라 회차 수가
    적히지 않으므로 셋 가운데 하나면 통과한다. 설계 리포트가 회차 사본 가운데 하나와 같은 판(이어 가기·되돌림)이거나,
    마지막 회차 사본에 없던 ⑥ 답 행이 12절에 있거나(답을 받아 고친 판), 진행 상태 파일이 마지막 회차 사본을 남긴 ⑥ 큰
    답 멈춤 질문 파일에서 아직 답을 받지 않음(waiting_six). 마지막은 그 사본 뒤에 사람이 답하기 전 리포트를 고친 판이다."""
    copies = [read_report(p, "회차 사본을") for p in sorted(rep.round_copies(), key=copy_round)]
    if not copies:
        return
    last = copies[-1]
    if any(c.text == rep.text for c in copies) or answer_rows(rep) - answer_rows(last) or waiting_six(rep):
        return
    raise InputStop("'확인 대기' 판본을 덮어썼다. 앞 판본은 회차 사본 r%d에 있다" % copy_round(last.path),
                    detail=last.path, hint="12절에 이번 ⑥ 답 행이 있는지 먼저 확인하고, 없으면 덮어쓴 리포트를 회차 사본으로 "
                                           "되돌리고 사람에게 알린다")


STOP_FILE = "멈춤 질문 파일"
STOP_MARKS = ("s1", "s6", "overwrite", "resume", "request", "unreadable")
ACCEPT_WORDS = ("가", "나", "다", "질문", "처음부터", "중단", "남은 항목 기본값대로")
REST = "남은 항목 기본값대로"
# 멈춤마다 받을 수 있는 답(references/design-report-review.md 3.3 「받을 수 있는 답 표」). 열쇠는 (stop 갈래, 차수 갈래), 값은
# 큰 답 파일의 낱말 차례다. 개별 확인 항목 파일은 같은 열쇠의 낱말에서 '가'를 빼고, remaining[] 이 있으면 끝에 REST 를 둔다
ACCEPT_TABLE = {("s1", "1차"): ("가", "나", "다", "질문", "중단"),
                ("s6", "1차"): ("가", "나", "다", "질문", "처음부터", "중단"),
                ("s6", "다시 연"): ("가", "나", "다", "질문", "중단"),
                ("되묻기", None): ("질문", "중단")}
assert {w for ws in ACCEPT_TABLE.values() for w in ws} | {REST} <= set(ACCEPT_WORDS)  # 채우는 낱말은 닫힌 낱말 목록 안
LEDGER = "inputs.json"  # 실행 폴더의 입력 목록 파일(SKILL.md 입력 목록 파일 문단)
LEDGER_KEY = "inputs"  # 입력 목록 파일(inputs.json)에서 파일 행 목록을 담는 최상위 열쇠(SKILL.md 입력 목록 파일 문단)
TAKES = ("none", "value", "file")
ADD_SLOTS = ("cq", "ref")  # 답 '나'로 더할 수 있는 자리. 가이드는 하나뿐이라 더하지 않고 No.로 바꿈
SLOT_OF = {"CQ": "cq", "스타일 가이드": "style", "서식 가이드": "format"}  # 3절 역할 칸 → 자리, 그 밖은 ref
INPUT_MAP = "%s-입력대응-%s-%d.json"  # 대조를 지난 답 '나'의 바꿀 입력 대응표(input_delta.py --map 형식)
CHOICE_IDS = "가나다라마바사아자차카타파하"
FREE_INPUT = "직접 입력"
STOP_NAME = re.compile(r"^(.+)-멈춤-(.+)-(\d+)\.json$")
PROGRESS_FILE = "%s-진행.json"  # 진행 상태 파일(references/run-result-format.md 4장). 멈춤 질문 파일과 같은 출력 폴더에 있다
PROGRESS_SCRIPT = "python3 scripts/progress.py"
PROGRESS_PLACE = "진행 상태 파일 열린 걸음"
PROGRESS_WAIT = "진행 상태 파일 기다리는 멈춤"
PROGRESS_KEY = "진행 상태 파일"  # 통과한 멈춤 검사가 이 멈춤을 적은 파일 경로를 담는 detail 칸(progress.py detail 과 같은 이름)
ROUND_COPY = "회차 사본"  # 통과한 ⑥ 큰 답 멈춤 검사가 남긴 회차 사본 경로를 담는 detail 칸
ROUND_COPY_OF = "round_copy_file"  # 진행 상태 파일 칸. 마지막 회차 사본을 남긴 멈춤 질문 파일 이름
ANSWERED = "answered_file"  # 진행 상태 파일 칸. 답 데이터 대조(--answers)가 마지막으로 지난 멈춤 질문 파일 이름
COPIES_REMOVED = "지운 입력 사본"  # 통과한 관문 2가 지운 입력-사본/ 경로를 담는 detail 칸
REPORT_NAME = re.compile(r"^(.+)-온톨로지-설계-리포트(?:-\d+차)?\.md$")  # 설계 리포트 이름의 <이름>(진행 상태 파일 이름에 씀)
# 단계 멈춤을 물을 때 진행 상태 파일에 열려 있어야 할 걸음(references/dialog-output.md 4장 걸음 식별자). 열린 걸음이 없으면
# 첫 걸음을 열라고 알린다. ⑥을 열지 않는 정비만 하는 차수는 fix_upkeep 안에서 같은 형식으로 묻는다(fix-procedure.md 4장).
# 되묻기 넷은 걸음을 요구하지 않는다. overwrite·resume 은 start roles 앞이고, request 는 걸음을 열지 않는 적어 두기
# 호출에서, unreadable 은 그 어느 자리에서든 묻는다
STOP_STEPS = {"s1": ("roles",), "s6": ("review", "fix_upkeep")}

# 칸 형. type 으로 세어 bool 을 정수로 치지 않는다. 형 이름은 어긋남 사유 줄의 맞아야 할 값이다
KEY = "글자 또는 정수"  # upper[].key·remaining[].key 와 답 데이터 rows[].key. 대조할 때는 글자로 바꿈(key_text)
KINDS = {"글자": lambda v: type(v) is str, "목록": lambda v: type(v) is list, "객체": lambda v: type(v) is dict,
         "참거짓": lambda v: type(v) is bool, KEY: lambda v: type(v) in (str, int),
         "0 이상 정수": lambda v: type(v) is int and v >= 0, "1 이상 정수": lambda v: type(v) is int and v >= 1}
WRITTEN = {str: "글자", int: "정수", float: "실수", bool: "참거짓", list: "목록", dict: "객체"}  # 적힌 값의 형 이름
# 빈칸 허용. MUST 는 칸이 없거나 비면 빠짐, EMPTY_OK 는 칸은 있어야 하고 빈 목록은 됨, ABSENT_OK 는 칸이 없어도 됨
MUST, EMPTY_OK, ABSENT_OK = "안 됨", "됨", "칸이 없어도 됨"

# 멈춤 질문 파일 칸 형 표. 칸 이름 → (형, 빈칸 허용[, 객체의 칸 표 또는 목록 행의 칸]). 원본은
# references/design-report-review.md 3.3 칸 표의 칸 목록이다. 칸 검사와 --render-stage6 길이 이 표 하나로 센다
TEXT = ("글자", MUST)
CHOICE_CELLS = {"id": TEXT, "label": TEXT, "effect": TEXT, "reason": TEXT, "pros": TEXT, "risks": TEXT, "takes": TEXT,
                "takes_hint": ("글자", ABSENT_OK)}
ITEM_CELLS = {"key": (KEY, MUST), "layer": ("글자", ABSENT_OK), "title": ("글자", ABSENT_OK), "question": TEXT,
              "why": TEXT, "glossary": ("목록", MUST, ("객체", MUST, {"term": TEXT, "meaning": TEXT})),
              "choices": ("목록", MUST, ("객체", MUST, CHOICE_CELLS)),
              "recommend": ("목록", MUST, ("객체", MUST, {"when": ("글자", ABSENT_OK), "choice_id": TEXT})),
              "recommend_reason": TEXT, "default": TEXT, "default_reason": TEXT, "evidence": TEXT,
              "allow_later": ("참거짓", ABSENT_OK)}
STOP_CELLS = {"stop": TEXT, "seq": ("1 이상 정수", MUST),
              "design_report": ("객체", MUST, {"path": ("글자", ABSENT_OK), "sha12": TEXT}),
              # 스크립트가 채우는 칸(fill_accept). 모델이 써 두면 형만 셈
              "accept": ("목록", ABSENT_OK, TEXT), "on_no_answer": ("글자", ABSENT_OK),
              "upper": ("목록", EMPTY_OK, ("객체", MUST, ITEM_CELLS)),
              # 남은 개별 확인 항목. ①·⑥ 요약이 항목마다 선택지를 「기호. 이름」으로 그린다(item_lines)
              "remaining": ("목록", EMPTY_OK, ("객체", MUST, {"key": (KEY, MUST), "title": TEXT,
                                                           "choices": ("목록", MUST, ("객체", MUST, {"id": TEXT, "label": TEXT}))})),
              "count": ("0 이상 정수", ABSENT_OK),  # 큰 답 파일에서는 꼭 있고 remaining[] 행 수와 같음(check_stop_file)
              "lower": ("객체", ABSENT_OK, {"count": ("0 이상 정수", ABSENT_OK), "location": ("글자", ABSENT_OK)}),
              "examples_for_edit": ("목록", ABSENT_OK, TEXT),
              "text_md": ("글자", ABSENT_OK)}  # text_md 는 검사를 통과한 뒤 스크립트가 그려 넣음


def as_list(value):
    return value if isinstance(value, list) else []


def blank(value):
    if isinstance(value, str):
        return not value.strip()
    return value is None or value in ([], {})


def key_text(value):
    """대조하는 key 글자. 글자·정수 key 는 글자로 바꿔 대조한다(정수 1과 글자 '1'은 같은 key). 그 밖의 형은 None."""
    return str(value) if KINDS[KEY](value) else None


def cell_name(path):
    """칸 경로의 사람용 이름. ('upper', 1, 'why') → 「멈춤 질문 파일 upper[1] 「why」 칸」, ('accept', 2) → 「… accept[2] 칸」."""
    where = ""
    for step in path[:-1]:
        where += "[%d]" % step if isinstance(step, int) else ("." if where else "") + step
    if isinstance(path[-1], int):
        return "%s %s[%d] 칸" % (STOP_FILE, where, path[-1])
    return "%s %s'%s' 칸" % (STOP_FILE, where + " " if where else "", path[-1])


def check_cell(res, value, rule, path):
    """칸 하나를 칸 형 표의 규칙으로 센다. 빈칸이 허용되지 않으면 res.missing, 형이 다르면 res.mismatches(적힌 값은 그 값의
    형 이름이라 해시 같은 값을 싣지 않음). 형이 맞으면 객체의 칸과 목록의 행을 이어 센다. 형이 다르면 그 아래는 세지 않는다."""
    kind, need, inner = (rule + (None,))[:3]
    if value is None or (need == MUST and blank(value)):
        if need == MUST or (value is None and need == EMPTY_OK):
            res.missing.append(cell_name(path))
        return
    if not KINDS[kind](value):
        return res.mismatch(cell_name(path), WRITTEN[type(value)], kind)
    if kind == "객체" and inner:
        for name, sub in inner.items():
            check_cell(res, value.get(name), sub, path + (name,))
    elif kind == "목록" and inner:
        for n, row in enumerate(value, 1):
            check_cell(res, row, inner, path + (n,))


def check_cells(res, data):
    """멈춤 질문 파일의 모든 칸을 칸 형 표(STOP_CELLS)로 센다."""
    for name, rule in STOP_CELLS.items():
        check_cell(res, data.get(name), rule, (name,))


def load_stop(path, what="멈춤 질문 파일을"):
    """멈춤 질문 파일이나 답 데이터(JSON)를 읽는다. 읽지 못하거나 JSON 객체가 아니면 입력 쪽 멈춤.
    what 은 '…을/를' 까지 적은 이름이다."""
    try:
        data = json.loads(di.read_text(path))
    except di.ReadError as e:  # 읽기 오류 문장에는 경로가 이미 있음(경로 한 번)
        raise InputStop("%s 읽지 못했다" % what, detail=str(e))
    except ValueError as e:
        raise InputStop("%s 읽지 못했다" % what, detail="%s: %s" % (path, e))
    if not isinstance(data, dict):
        raise InputStop("%s 읽지 못했다" % what, detail="%s: JSON 객체가 아니다" % path)
    return data


def check_stop_file(rep, res, path):
    """멈춤 질문 파일을 칸 형 표로 센 뒤 닫힌 값과 칸 사이 규칙을 센다. accept[] 는 세지 않는다(검사를 지나면 main 이
    fill_accept 로 채움). stop 이 s1 이면 설계 리포트 4절 기준 줄도 센다(check_basis_line). 빠진 칸은 res.missing, 값이 어긋나면
    res.mismatches(GATE_FAILED, 스킬이 칸을 고쳐 다시 씀). upper[] 가 0건이면 큰 답 파일이고 count 칸이 remaining[] 행 수와
    같아야 한다. 1건이면 개별 확인 항목 파일이다. 읽은 파일을 돌려준다."""
    data = load_stop(path)
    check_cells(res, data)
    if KINDS["글자"](data.get("stop")) and not blank(data["stop"]) and data["stop"] not in STOP_MARKS:
        res.mismatch("%s 멈춤 표지" % STOP_FILE, data["stop"], " / ".join(STOP_MARKS))
    upper, rest = data.get("upper"), data.get("remaining")
    if KINDS["목록"](upper) and len(upper) > 1:
        res.mismatch("%s 'upper[]' 건수" % STOP_FILE, len(upper), "0건(큰 답 파일) 또는 1건(개별 확인 항목 파일)")
    elif KINDS["목록"](upper) and upper and KINDS["객체"](upper[0]):
        check_stop_item(res, upper[0])
    elif upper == [] and KINDS["목록"](rest):  # 큰 답 파일
        count = data.get("count")
        if count is None:
            res.missing.append("%s(큰 답 파일)" % cell_name(("count",)))
        elif KINDS["0 이상 정수"](count) and count != len(rest):
            res.mismatch(cell_name(("count",)), count, "'remaining[]' 행 수 %d" % len(rest))
    report = data.get("design_report")
    if KINDS["객체"](report) and KINDS["글자"](report.get("sha12")) and not blank(report["sha12"]):
        res.expect(STOP_HASH, report["sha12"], sha12(rep.path))
    if data.get("stop") == "s1":  # ① 멈춤 질문 파일: 사람이 ①에서 볼 기준 줄을 먼저 셈
        check_basis_line(rep, res)
    return data


def progress_command(path, *args):
    return " ".join((PROGRESS_SCRIPT,) + tuple(shlex.quote(a) for a in (path,) + args))


def open_step_fault(path, steps):
    """진행 상태 파일에 steps 가운데 한 걸음이 열려 있고 아직 끝나지 않았으면 None, 아니면 지금 상태를 적은 글."""
    if not os.path.exists(path):
        return "진행 상태 파일이 없다"
    try:
        state = pg.read_state(path)
    except pg.Stop as e:
        return str(e)
    key = state["stage_key"]
    if key is None:
        return "진행 상태 파일에 열린 걸음이 없다"
    if pg.finished(state):
        return "진행 상태 파일의 마지막 걸음 '%s'는 이미 끝났다" % key
    return None if key in steps else "진행 상태 파일에 열린 걸음이 '%s'다" % key


def check_open_step(res, stop, stop_path):
    """단계 멈춤(s1·s6)은 그 멈춤의 걸음이 진행 상태 파일에 열려 있어야 지난다. 열려 있지 않으면 어긋남 행에 부를 start 명령을
    적는다. 지날 수 있으면 진행 상태 파일 경로를 돌려준다."""
    m = STOP_NAME.match(dri.nfc(os.path.basename(stop_path)))
    if not m:
        res.mismatches.append({"자리": PROGRESS_PLACE, "까닭": "멈춤 질문 파일 이름이 '<이름>-멈춤-<stop>-<seq>.json' 형식이 아니어서 "
                                                         "진행 상태 파일 자리를 정하지 못했다"})
        return None
    path = os.path.join(os.path.dirname(os.path.abspath(stop_path)), PROGRESS_FILE % m.group(1))
    mark = stop.get("stop")
    steps = STOP_STEPS.get(mark, ()) if isinstance(mark, str) else ()
    fault = open_step_fault(path, steps) if steps else None
    if fault:
        res.mismatches.append({"자리": PROGRESS_PLACE, "까닭": "%s. 이 멈춤은 '%s' 걸음 안에서 묻는다. %s 를 부른 뒤 이 검사를 다시 한다"
                                                         % (fault, "' 또는 '".join(steps), progress_command(path, "start", steps[0]))})
        return None
    return path


def waiting_state(res, path, stop_path):
    """진행 상태 파일을 읽어 waiting_stop·waiting_file 칸에 이 멈춤을 채운 값(progress.py wait 와 같은 함수)과 마지막 회차
    사본을 남긴 멈춤 질문 파일 이름(round_copy_file)의 쌍. 다른 칸은 그대로다. 진행 상태 파일이나 멈춤 질문 파일을 읽지
    못하면 어긋남 행을 적고 None 이다. 파일은 쓰지 않는다."""
    try:
        state = pg.read_state(path)
        before = state.get(ROUND_COPY_OF)
        pg.wait(state, stop_path)
    except pg.Stop as e:
        res.mismatches.append({"자리": PROGRESS_WAIT, "까닭": str(e)})
        return None
    return state, before


def record_answered(res, path, stop_path):
    """답 데이터 대조가 지나면 진행 상태 파일 answered_file 에 이 멈춤 질문 파일 이름을 적는다. 기다리는 멈춤 칸은 그대로 둔다.
    진행 상태 파일을 읽지 못하면 어긋남 행을 적고 None 이다."""
    try:
        state = pg.read_state(path)
    except pg.Stop as e:
        res.mismatches.append({"자리": PROGRESS_WAIT, "까닭": str(e)})
        return None
    state[ANSWERED] = os.path.basename(stop_path)
    return write_waiting(path, state)


def write_waiting(path, state):
    try:
        pg.write_state(path, state)
    except pg.WriteFail as e:  # 출력 파일 쓰기 실패 → 종료 코드 4
        raise OutputFail("진행 상태 파일에 이 멈춤을 적지 못했다", detail=str(e))
    return path


def waiting_six(rep):
    """설계 리포트와 같은 출력 폴더의 진행 상태 파일이 ⑥ 큰 답 멈춤 질문 파일(stop s6, upper[] 0건)에서 사람의 답을 기다리고,
    그 파일이 마지막 회차 사본을 남긴 파일(round_copy_file)이며 그 파일의 답 데이터를 아직 대조하지 않았는가(answered_file).
    기다리는 멈춤 칸(waiting_*)은 답을 받은 뒤에도 남으므로(앱이 그 칸으로 멈춤을 가른다) 그 칸만으로 답 전임을 가리지 않는다.
    리포트 이름이 <이름>-온톨로지-설계-리포트[-N차].md 형식이 아니거나 두 파일 가운데 하나라도 읽지 못하면 기다리지 않는다."""
    m = REPORT_NAME.match(dri.nfc(os.path.basename(rep.path)))
    if not m:
        return False
    try:
        state = pg.read_state(os.path.join(rep.folder, PROGRESS_FILE % m.group(1)))
        name = state.get("waiting_file") if state.get("waiting_stop") == "s6" else None
        return (isinstance(name, str) and same_name(name, state.get(ROUND_COPY_OF))
                and not same_name(name, state.get(ANSWERED))
                and not as_list(load_stop(os.path.join(rep.folder, name)).get("upper")))
    except (pg.Stop, InputStop):
        return False


def same_name(name, other):
    return isinstance(other, str) and dri.nfc(name) == dri.nfc(other)


def round_copy_target(rep, stop, stop_path, before):
    """⑥ 큰 답 멈춤 질문 파일(stop s6, upper[] 0건) 검사가 --answers 없이 지날 때 설계 리포트를 남길 회차 사본 경로. 그 밖의
    멈춤 질문 파일이면 None. 회차 사본은 멈춤 질문 파일 회차 하나에 하나다. 마지막 회차 사본을 이 파일의 검사가 남겼고
    (before 는 검사 앞 진행 상태 파일의 round_copy_file) 그 사본 뒤에 12절 ⑥ 답 행이 더해지지 않았으면, 같은 회차를 다시
    검사한 것이라 그 회차의 사본(마지막 회차 사본)을 덮어쓴다. 아니면 다음 회차 번호로 새로 남긴다. 기다리는 멈춤 칸
    (waiting_file)으로 가리지 않는 것은 progress.py wait 가 검사 앞에 그 칸을 새 회차 파일로 바꿀 수 있어서다."""
    if stop.get("stop") != "s6" or as_list(stop.get("upper")):
        return None
    copies = sorted(rep.round_copies(), key=copy_round)
    if (copies and same_name(os.path.basename(stop_path), before)
            and not answer_rows(rep) - answer_rows(read_report(copies[-1], "회차 사본을"))):
        return copies[-1]
    return rep.round_copy_path(copy_round(copies[-1]) + 1 if copies else 1)


def leave_round_copy(rep, target):
    """설계 리포트를 target 에 바이트 그대로 남긴다. 같은 폴더의 임시 파일에 복사한 뒤 바꿔 넣는다. 반쯤 쓴 사본이 마지막
    회차 사본으로 남으면 다음 검사가 회차를 잘못 세기 때문이다."""
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".round-copy-", suffix=".md", dir=rep.folder)
        os.close(fd)
        shutil.copy(rep.path, tmp)
        os.replace(tmp, target)
    except OSError as e:  # 출력 파일 쓰기 실패 → 종료 코드 4
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)
        raise OutputFail("회차 사본을 남기지 못했다", detail=str(e))
    return target


def remove_input_copies(rep):
    """출력 폴더의 입력-사본/ 을 지운다. 관문 2를 지나면 ⑦에 들어가고 이 폴더는 ⑥ 동안만 둔다. 지운 경로, 없었으면 None."""
    path = os.path.join(rep.folder, idl.COPIES)
    if not os.path.isdir(path):
        return None
    try:
        shutil.rmtree(path)
    except OSError as e:  # 출력 파일 쓰기 실패 → 종료 코드 4
        raise OutputFail("입력 사본 폴더를 지우지 못했다", detail=str(e))
    return path


def fill_accept(rep, data):
    """멈춤 질문 파일 accept[] 를 ACCEPT_TABLE 로 정해 data 에 넣는다(모델이 써 둔 값은 덮어씀). s1 은 ① 갈래, s6 은 설계
    리포트 차수가 1 이면 생성 중 ⑥, 2 이상이면 다시 연 ⑥ 갈래, 그 밖(되묻기 넷)은 질문·중단이다. s1·s6 에서 upper[] 가 1건(개별
    확인 항목 파일)이면 '가'를 빼고, remaining[] 이 비지 않았으면 끝에 REST 를 둔다."""
    mark = data.get("stop")
    if mark in ("s1", "s6"):
        words = ACCEPT_TABLE[(mark, "1차" if mark == "s1" or rep.round_no() < 2 else "다시 연")]
        if as_list(data.get("upper")):
            words = tuple(w for w in words if w != "가")
        words += (REST,) if as_list(data.get("remaining")) else ()
    else:
        words = ACCEPT_TABLE[("되묻기", None)]
    data["accept"] = list(words)
    return data


BASIS_FORMS = ("CQ 문서 등급 '<등급 말>' / CQ 문서 최고 등급 '<등급 말>'(스킬 판단) / 전체 CQ(필수 등급 판별 불가) / "
               "사람이 정한 등급 '<등급 말>'(① 정정), 백틱 없이")
ORDER_FORMS = "CQ 문서 등급 '<등급 말>' / CQ 문서 최고 등급 '<등급 말>'(스킬 판단) / 전체 CQ(필수 등급 판별 불가), 백틱 없이"
HUMAN_BASIS = "사람이 정한 등급 '"  # 사람이 ① 답 '다'로 바로잡은 기준 표기의 앞머리


def check_basis_line(rep, res, gate=False):
    """설계 리포트 4절 필수 CQ 기준 줄과 필수 질문 차례 결과 줄을 센다(① 멈춤 질문 파일 검사·관문 1, GATE_FAILED). gate 가
    참(관문 1)이면 1차는 늘, N차는 앞 차수 설계 리포트의 기준 줄을 읽을 수 있을 때만 센다. 옛 폴더의 --fix 가 줄을 새로
    지어 넣지 않게 한다. 한 Result 에 한 번만 센다."""
    if getattr(res, "basis_counted", False):
        return
    res.basis_counted = True
    prev_path = rep.info_path("앞 차수 설계 리포트") if gate else None
    if prev_path and dri.required_cq_basis(read_report(rep.resolve(prev_path), "앞 차수 설계 리포트를")) is None:
        return  # 읽지 못하면 InputStop, 종료 코드 2
    basis = dri.required_cq_basis(rep)
    if basis is None:
        res.mismatch("설계 리포트 4절 「필수 CQ 기준」 줄이 없거나 둘 이상이거나 정한 표기가 아니다",
                     " / ".join(dri.spec_lines(rep, dri.BASIS_HEAD)) or "줄 없음", "줄 하나(%s)" % BASIS_FORMS)
        return
    order, n = dri.required_cq_order(rep)
    written = " / ".join(dri.spec_lines(rep, dri.ORDER_HEAD)) or "줄 없음"
    if basis[0].startswith(HUMAN_BASIS) and order is None:
        res.mismatch("설계 리포트 4절 「필수 질문 차례 결과」 줄이 없거나 둘 이상이거나 정한 표기가 아니다", written,
                     "줄 하나(%s). 사람이 ①에서 기준을 바로잡았으면 바로잡기 전 기준 표기를 이 줄에 남긴다" % ORDER_FORMS)
    elif not basis[0].startswith(HUMAN_BASIS) and n:
        res.mismatch("사람이 정한 기준이 아닌데 설계 리포트 4절에 「필수 질문 차례 결과」 줄이 있다", written, "줄 없음")


def check_stop_item(res, item):
    """개별 확인 항목 한 건의 칸 사이 규칙. 칸마다 빈칸과 형은 check_cells 가 칸 형 표로 이미 셌다. 받는 값 takes 가 닫힌
    값인지와 value·file 이면 takes_hint 가 있는지, 기호 차례 가·나·다와 끝의 「직접 입력」, 추천·기본값이 선택지 안이고
    추천 조건 글이 겹치지 않는지(조건 없는 추천은 한 행만) 센다."""
    where = "%s 개별 확인 항목" % STOP_FILE
    choices = [c if isinstance(c, dict) else {} for c in as_list(item.get("choices"))]
    for n, c in enumerate(choices, 1):
        label = "%s 선택지 %s" % (where, c.get("id") or n)
        if KINDS["글자"](c.get("takes")) and not blank(c["takes"]) and c["takes"] not in TAKES:
            res.mismatch("%s takes" % label, c.get("takes"), " / ".join(TAKES))
        if c.get("takes") in ("value", "file") and blank(c.get("takes_hint")):
            res.missing.append("%s 'takes_hint' 칸" % label)
    ids = [c.get("id") for c in choices]
    if ids != list(CHOICE_IDS[:len(ids)]):
        res.mismatch("%s 선택지 기호 차례" % where, "·".join(map(str, ids)), "·".join(CHOICE_IDS[:len(ids)]))
    if choices and (choices[-1].get("label") != FREE_INPUT or choices[-1].get("takes") != "none"):
        res.mismatch("%s 끝 선택지" % where, choices[-1].get("label"), "「%s」(takes none)" % FREE_INPUT)
    recs = [r if isinstance(r, dict) else {} for r in as_list(item.get("recommend"))]
    for r in recs:
        if r.get("choice_id") not in ids:
            res.mismatch("%s 추천 'choice_id'" % where, r.get("choice_id"), "선택지 기호(%s)" % "·".join(map(str, ids)))
    whens = [dri.clean(plain(r.get("when"))) for r in recs]
    if len(set(whens)) < len(whens) or ("" in whens and len(whens) > 1):
        res.mismatch("%s 추천 조건 글" % where, " / ".join(whens), "겹치지 않는 조건 글(조건 없는 추천은 한 행만)")
    if not blank(item.get("default")) and item.get("default") not in ids:
        res.mismatch("%s 기본값" % where, item.get("default"), "선택지 기호(%s)" % "·".join(map(str, ids)))


STALE = "이전 화면의 답"
SHOW_AGAIN = "같은 멈춤 질문 파일의 글('text_md')을 다시 보이고 답을 기다린다"  # 답만 거절하는 안내 끝. ①부터 다시 하면 앞 답이 모두 버려짐
STALE_HINT = "이전 화면의 답이라 쓰지 않는다. " + SHOW_AGAIN


def stale(why, detail):
    """답 데이터의 stop·seq·설계 리포트 해시가 지금 멈춤과 달라 「이전 화면의 답」으로 거절하는 입력 쪽 멈춤."""
    return InputStop("%s: %s" % (STALE, why), detail=detail, hint=STALE_HINT)


def check_answers(rep, stop, stop_path, answers_path):
    """--answers 멈춤 답 데이터를 지금 멈춤 질문 파일과 대조한다. stop 이 다르거나, seq 가 가리키는 회차 파일이 없거나
    지금보다 뒤이거나, design_report_sha12 가 그 회차 파일과 다르거나 그 파일에 해시가 없으면 「이전 화면의 답」, 고른 값이
    선택지(key 를 비운 행이면 accept[]) 밖이면 선택지 밖으로 입력 쪽 멈춤(GATE_INPUT). key 가 글자·정수·null 이 아니거나
    choice_id 가 글자·null 이 아닌 행도 선택지 밖으로 센다. key 는 글자로 바꿔 항목 key 와 대조한다(key_text).
    고른 선택지가 요구한 값·파일만 빠졌으면 고른 값은 받아 두고 값·파일만 다시 묻게 따로 멈춘다. seq 가 앞 회차면
    그 회차 파일의 같은 항목과 지금 항목의 question·choices[] 글자가 같을 때만 미리 준 답을 쓰고, 다르면 다시 물을
    항목으로 낸다. key 를 비운 답 '나' 행은 앞 회차를 가리키면 「이전 화면의 답」이고, 바꿀 입력(inputs[])이 대조
    (input_change_faults)에 걸리면 고른 '나'는 받아 두고 바꿀 입력만 다시 묻게 따로 멈추며, 지나면 돌려주는 값
    「입력 바꿈」에 싣는다. '나' 행이 여럿이면 행마다 대조하고 바꿀 입력을 이어 붙이며, 같은 입력 No.·경로는 행 사이도
    겹침으로 센다. 까닭 표지는 '나' 행이 하나면 「나:」, 둘 이상이면 몇째 '나' 행인지 적은 「나(행 k):」이고, 사람용 줄의
    건수는 걸린 바꿀 입력 항목 수다(항목을 가를 수 없는 행 전체 까닭은 '나' 행마다 1건). '나' 행이 있으면 입력 목록 파일을
    read_ledger 로 한 번 읽고, 형식 오류면 바꿀 입력을 다시 묻지 않고 입력 쪽 멈춤(행동 correct_input_list)으로 멈춘다."""
    env = load_stop(answers_path, "답 데이터를")
    if env.get("stop") != stop.get("stop"):
        raise stale("멈춤 표지가 지금 멈춤 질문 파일과 다르다",
                    "%s: stop %s → %s" % (answers_path, env.get("stop"), stop.get("stop")))
    seq = env.get("seq")
    base = stop if KINDS["1 이상 정수"](seq) and seq == stop["seq"] else earlier_stop(stop, stop_path, seq)
    report = base.get("design_report") if isinstance(base.get("design_report"), dict) else {}
    if not KINDS["글자"](report.get("sha12")):
        raise stale("답 데이터 회차의 멈춤 질문 파일에 설계 리포트 해시가 없다", "%s: seq %s" % (stop_path, seq))
    if env.get("design_report_sha12") != report["sha12"]:
        raise stale("답 데이터를 쓴 뒤 설계 리포트가 바뀌었다", answers_path)
    item = next((u for u in as_list(stop.get("upper")) if isinstance(u, dict)), {})
    now = key_text(item.get("key"))
    then = next((u for u in as_list(base.get("upper"))
                 if isinstance(u, dict) and now is not None and key_text(u.get("key")) == now), None)
    same = then is not None and ask_text(then) == ask_text(item)
    choices = {c.get("id"): c for c in as_list(item.get("choices")) if isinstance(c, dict)}
    later = {key_text(r.get("key")) for r in as_list(stop.get("remaining")) if isinstance(r, dict)} - {None}
    outside, short, asked, used, ahead, changes = [], [], [], [], [], []
    seen, na_faults, listed, ledger_read = set(), [], None, False  # na_faults: '나' 행마다 input_change_faults 가 돌려준 걸린 항목별 까닭 목록
    for row in (r for r in as_list(env.get("rows")) if isinstance(r, dict)):
        key, pick = row.get("key"), row.get("choice_id")
        if not (key is None or KINDS[KEY](key)) or not (pick is None or KINDS["글자"](pick)):
            outside.append("%s: %s" % ("'key' 없는 행" if blank(key) else key, pick))
            continue
        if blank(key):
            if pick is not None and pick not in as_list(base.get("accept")):
                outside.append("'key' 없는 행: %s" % pick)
            elif pick == "나":
                if base is not stop:  # 사람이 지금 설계를 보지 않고 미리 준 '나'는 받지 않음
                    raise stale("앞 회차를 가리키는 답 '나'는 받지 않는다", "%s: seq %s → %s" % (answers_path, seq, stop["seq"]))
                if not ledger_read:  # 입력 목록 파일 형식 오류는 바꿀 입력 대조와 따로 멈춤
                    listed, ledger_read = read_ledger(run_root(stop_path)), True
                faults = input_change_faults(rep, row, stop_path, seen, listed)
                na_faults.append(faults)
                changes += [] if faults else row["inputs"]
        elif key_text(key) == now:
            if not same:
                asked.append(key)
                continue
            if base is not stop:
                used.append(key)
            if pick is None:  # 「직접 입력」은 free_text 로 받음
                continue
            choice = choices.get(pick)
            if choice is None:
                outside.append("%s: %s" % (key, pick))
            elif choice.get("takes") == "value" and blank(row.get("value")):
                short.append("%s: 값" % key)
            elif choice.get("takes") == "file":
                short += ["%s: 파일 %s" % (key, f) for f in missing_files(row, stop_path)]
        elif key_text(key) in later:
            ahead.append(key)  # 그 항목을 물을 때 앞 회차 글자와 대조해 가림
    if outside:
        raise InputStop("답 데이터의 고른 값 %d건이 선택지 밖이다" % len(outside), detail="; ".join(outside),
                        hint="고른 값이 선택지 밖이라 쓰지 않는다. " + SHOW_AGAIN)
    if short:
        raise InputStop("고른 선택지가 요구한 값·파일이 빠진 행이 %d건이다. 고른 값은 받아 두고 값·파일만 다시 묻는다" % len(short),
                        detail="; ".join(short), hint="고른 값은 받아 두고 빠진 값이나 실행 폴더 안 파일만 다시 묻는다")
    if any(na_faults):
        many = len(na_faults) > 1
        why = ["%s: %s" % ("나(행 %d)" % k if many else "나", text)
               for k, faults in enumerate(na_faults, 1) for hit in faults for text in hit]
        raise InputStop("바꿀 입력 %d건이 맞지 않는다. 고른 '나'는 받아 두고 바꿀 입력만 다시 묻는다" % sum(map(len, na_faults)),
                        detail="; ".join(why), hint="고른 '나'는 받아 두고 바꿀 입력(입력 No.·자리·실행 폴더 안 경로)만 "
                                                     "다시 묻는다")
    got = {"미리 준 답을 쓰는 항목": used, "다시 물을 항목": asked, "남은 항목의 미리 준 답": ahead}
    if changes:
        got["입력 바꿈"] = changes
    return got


def earlier_stop(stop, stop_path, seq):
    """답 데이터 seq 가 가리키는 앞 회차 멈춤 질문 파일 <이름>-멈춤-<stop>-<seq>.json. 지금 회차보다 앞이 아니거나
    파일이 없으면 「이전 화면의 답」 입력 쪽 멈춤."""
    m, now = STOP_NAME.match(dri.nfc(os.path.basename(stop_path))), stop["seq"]  # 지금 파일 seq 는 칸 검사를 지난 값
    if not (m and KINDS["1 이상 정수"](seq) and seq < now):
        raise stale("답 데이터 회차가 지금 멈춤 질문 파일과 다르다", "%s: seq %s → %s" % (stop_path, seq, now))
    path = os.path.join(os.path.dirname(stop_path), "%s-멈춤-%s-%d.json" % (m.group(1), stop.get("stop"), seq))
    if not os.path.exists(path):
        raise stale("답 데이터 회차의 멈춤 질문 파일이 없다", path)
    return load_stop(path, "앞 회차 멈춤 질문 파일을")


def ask_text(item):  # 미리 준 답을 쓸지 가르는 글자: 그 항목의 질문과 선택지
    return json.dumps([item.get("question"), item.get("choices")], ensure_ascii=False, sort_keys=True)


def missing_files(row, stop_path):
    """takes file 선택지에 함께 온 files[] 가운데 실행 폴더(출력 폴더의 위 폴더) 밖이거나 없는 경로. 상대 경로는 실행
    폴더 기준이다. files[] 가 비었으면 ['(없음)']. NUL 글자가 든 경로는 경로 함수가 받지 못하므로 없는 파일로 센다."""
    root = run_root(stop_path)
    files = [f for f in as_list(row.get("files")) if isinstance(f, str) and f.strip()]
    if not files:
        return ["(없음)"]
    return [f for f in files if not os.path.isfile(in_run(root, f) or "")]


def run_root(stop_path):  # 실행 폴더(출력 폴더의 위 폴더)의 실제 경로. 답 데이터의 파일 경로는 이 폴더 기준이다
    return os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(stop_path))))


def in_run(root, path):
    """실행 폴더 기준 경로(절대 경로도 됨)의 실제 경로. 실행 폴더 밖이거나 NUL 글자가 들어 경로 함수가 받지 못하면 None."""
    if "\0" in path:
        return None
    real = os.path.realpath(os.path.join(root, path))
    return real if real.startswith(root + os.sep) else None


INPUT_CELLS = {"no": KEY, "slot": "글자", "path": "글자", "remove": "참거짓"}  # 답 '나' inputs[] 행의 칸 형
REOPEN_CQ_ONLY = "검증 분석 뒤에는 CQ 문서만 바꿀 수 있다. 참고 문서·가이드를 바꾸려면 새 폴더에서 처음부터 한다"


LEDGER_FAIL = "입력 목록 파일('inputs.json')의 파일 행 목록 'inputs'를 읽지 못했다. 고른 '나'는 받아 두고, 입력 목록 파일을 고친 뒤 같은 답으로 다시 부른다"
LEDGER_HINT = "사람에게 바꿀 입력을 다시 묻지 않는다. 실행 결과 파일의 행동은 'correct_input_list'다"


def read_ledger(root):
    """실행 폴더 입력 목록 파일(inputs.json)의 최상위 inputs 목록에서 path 가 비지 않은 글자인 객체 행의 실제 경로 집합.
    파일이 없으면 None(대조 (7)을 하지 않음). 다른 최상위 목록은 세지 않는다. 읽지 못함·JSON 객체 아님·inputs 열쇠 없음·
    inputs 목록 아님은 바꿀 입력 대조와 따로 입력 쪽 멈춤(GATE_INPUT, 행동 correct_input_list). detail 은 「<까닭>: <자리>」다."""
    path = os.path.join(root, LEDGER)
    if not os.path.exists(path):
        return None
    try:
        data = json.loads(di.read_text(path))
    except di.ReadError as e:
        raise InputStop(LEDGER_FAIL, detail="읽지 못했다: %s" % e, hint=LEDGER_HINT)
    except ValueError as e:
        raise InputStop(LEDGER_FAIL, detail="읽지 못했다: %s: %s" % (path, e), hint=LEDGER_HINT)
    why = ("JSON 객체가 아니다" if not isinstance(data, dict) else "inputs 열쇠가 없다" if LEDGER_KEY not in data
           else "inputs 목록이 아니다" if not isinstance(data[LEDGER_KEY], list) else None)
    if why:
        raise InputStop(LEDGER_FAIL, detail="%s: %s" % (why, path), hint=LEDGER_HINT)
    return {in_run(root, r["path"]) for r in data[LEDGER_KEY]
            if isinstance(r, dict) and isinstance(r.get("path"), str) and r["path"].strip()} - {None}


def report_inputs(rep):
    """설계 리포트 3절 입력 {입력 No. 글자: (자리, 연 경로)}. input_delta.py compare 가 대응표를 읽을 때와 같은 읽기다."""
    view = idl.DeltaReport(rep.path, rep.lines, rep.info, rep.heads, rep.text)
    return {str(no): (SLOT_OF.get(item.role, "ref"), item.path) for no, item in view.inputs()}


def input_change_faults(rep, row, stop_path, seen, listed):
    """답 '나' 행의 바꿀 입력(inputs[])을 대조해, 걸린 항목마다 「inputs[n] 까닭」 목록을 하나씩 모아 돌려준다. 한 항목이
    여럿에 걸리면 그 목록에 까닭이 여럿이다. inputs[] 가 없거나 비었거나 칸 형이 목록이 아닌 것처럼 항목을 가를
    수 없는 행 전체 까닭은 목록 하나다. 까닭 앞 「나」 표지는 check_answers 가 붙인다. 행 하나는 바꿈(no·path),
    더함(no 없이 slot·path), 뺌(no 와 remove 참) 가운데 하나다. 대조는 여덟이다. (1) inputs[] 가 있고 비지 않음 (2) 칸 형
    (3) no 가 설계 리포트 3절 입력 No. 안 (4) 더함은 slot 이 cq·ref 이고 path 있음, 바꿈은 path 있고 적은 slot 이 3절 자리와
    같음, 뺌은 path 없음 (5) path 가 실행 폴더 안의 파일(missing_files 와 같은 기준) (6) 같은 no·path 가 두 번 오지 않음
    (seen 은 한 답 데이터의 '나' 행이 모두 함께 써서 행 사이 겹침도 셈) (7) 실행 폴더에 inputs.json 이 있으면 path 마다 최상위
    inputs 목록에 그 파일 행이 있음(목록은 check_answers 가 read_ledger 로 한 번 읽어 listed 로 넘김) (8) 설계 리포트 차수가 2
    이상(다시 연 ⑥)이면 바꾸는 입력이 모두 cq 자리."""
    inputs = row.get("inputs")
    if blank(inputs):
        return [["'inputs[]'에 바꿀 입력이 없다"]]
    if not KINDS["목록"](inputs):
        return [["'inputs[]' 칸 형이 어긋난다(적힌 형 %s, 맞아야 할 형 목록)" % WRITTEN[type(inputs)]]]
    root, olds, reopened = run_root(stop_path), report_inputs(rep), rep.round_no() >= 2
    faults = []
    for n, entry in enumerate(inputs, 1):
        at, hit = "inputs[%d]" % n, []
        if not KINDS["객체"](entry):
            faults.append(["%s 칸 형이 어긋난다(적힌 형 %s, 맞아야 할 형 객체)" % (at, WRITTEN[type(entry)])])
            continue
        wrong = ["%s 적힌 형 %s, 맞아야 할 형 %s" % (name, WRITTEN[type(entry[name])], kind)
                 for name, kind in INPUT_CELLS.items() if entry.get(name) is not None and not KINDS[kind](entry[name])]
        if wrong:
            faults.append(["%s 칸 형이 어긋난다(%s)" % (at, "; ".join(wrong))])
            continue
        no, slot, path = (None if blank(entry.get(name)) else entry[name] for name in ("no", "slot", "path"))
        no = None if no is None else key_text(no)
        removing = entry.get("remove") is True
        if removing:
            hit += ["%s 뺄 입력 No.가 없다" % at] if no is None else []
            hit += ["%s 뺄 입력에 경로가 있다: %s" % (at, path)] if path is not None else []
        elif no is None:
            hit += ["%s 더할 자리가 'cq'·'ref' 밖이다: %s" % (at, slot or "(없음)")] if slot not in ADD_SLOTS else []
            hit += ["%s 더할 파일 경로가 없다" % at] if path is None else []
        elif path is None:
            hit.append("%s 바꿀 파일 경로가 없다" % at)
        if no is not None and no not in olds:
            hit.append("%s 설계 리포트 3절에 없는 입력 No.: %s" % (at, no))
        elif no is not None and not removing and slot is not None and slot != olds[no][0]:
            hit.append("%s 적은 자리와 3절 자리가 다르다(적은 자리 %s, 3절 입력 No.%s 자리 %s)" % (at, slot, no, olds[no][0]))
        real = in_run(root, path) if path is not None else None
        if path is not None and real is None:
            hit.append("%s 실행 폴더 밖 경로: %s" % (at, path))
        elif real is not None and not os.path.isfile(real):
            hit.append("%s 실행 폴더 안에 없는 파일: %s" % (at, path))
        for what, key, shown in (("입력 No.", no, no), ("경로", real or path, path)):
            if key is not None and (what, key) in seen:
                hit.append("%s 같은 %s가 두 번 왔다: %s" % (at, what, shown))
            elif key is not None:
                seen.add((what, key))
        if listed is not None and real is not None and real not in listed:
            hit.append("%s 입력 목록 파일('inputs.json')에 행이 없는 경로: %s" % (at, path))
        changed = slot if no is None else olds.get(no, (None,))[0]
        if reopened and changed is not None and changed != "cq":
            hit.append("%s %s" % (at, REOPEN_CQ_ONLY))
        faults += [hit] if hit else []
    return faults


def write_input_map(rep, stop, stop_path, inputs):
    """대조를 지난 바꿀 입력(inputs[])을 input_delta.py 대응표 형식으로 출력 폴더 <이름>-입력대응-<stop>-<seq>.json 에 쓰고
    그 경로를 돌려준다. 바꿈은 {No.: 경로}, 더함은 3절 마지막 No. 뒤 번호로 {경로, 역할}(역할 CQ 는 자리가 cq 일 때만),
    뺌은 {뺌: 3절 옛 경로}. 경로는 설계 리포트 폴더 기준 상대 경로다(input_delta.py 가 그 기준으로 먼저 찾음)."""
    root, folder, olds = run_root(stop_path), os.path.realpath(rep.folder), report_inputs(rep)
    last = max([no for no, _ in rep.rows("3", "문서") if isinstance(no, int)], default=0)
    out = {}
    for entry in inputs:
        no = None if blank(entry.get("no")) else key_text(entry["no"])
        if entry.get("remove") is True:
            out[no] = {"뺌": os.path.relpath(os.path.realpath(olds[no][1]), folder)}
            continue
        rel = os.path.relpath(in_run(root, entry["path"]), folder)
        if no is not None:
            out[no] = rel
            continue
        last += 1
        out[str(last)] = {"경로": rel, "역할": idl.CQ_ROLE} if entry["slot"] == "cq" else {"경로": rel}
    m = STOP_NAME.match(dri.nfc(os.path.basename(stop_path)))
    name = m.group(1) if m else os.path.splitext(os.path.basename(stop_path))[0]
    path = os.path.join(os.path.dirname(stop_path), INPUT_MAP % (name, stop["stop"], stop["seq"]))
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
            f.write("\n")
    except OSError as e:  # 출력 파일 쓰기 실패 → 종료 코드 4
        raise OutputFail("바꿀 입력 대응표를 쓰지 못했다", detail=str(e))
    return path


# ── 관문 2: --stage 확인 ──────────────────────────────────────────────────────

REASONS = ("사람 확인", "사전 지시")
REASON_TAILS = {"사람 확인": ("채팅", "버튼", "답 파일", "일괄"), "사전 지시": ("사전 지시",)}
DIRECTIVE_SOURCES = ("호출 글", "멈춤 답", "run_directives")
CONFIRMED = re.compile(r"^\d{4}-\d{2}-\d{2}, 확인\(\d+회\. .+\)$")       # 사람 확인
UNCONFIRMED = re.compile(r"^미확인 진행\(사전 지시: (.+)\)$")              # 사전 지시
SIX_ROUND = re.compile(r"^⑥\(\d+차\)$")      # '사람 수정' 행의 멈춤 칸(서식 12절 칸 표 「멈춤」 행 예외)


def confirm_reason(value):  # 2절 '설계안 확인' 값 → (사유, 출처). 닫힌 형식이 아니면 (None, None)
    value = value.strip()
    if CONFIRMED.match(value):
        return "사람 확인", None
    m = UNCONFIRMED.match(value)
    return ("사전 지시", m.group(1).strip()) if m else (None, None)


def decided_tail(row):  # 12절 정한 쪽 칸에서 ' · ' 뒤 글자(답이 온 길)
    parts = dri.clean(row.get("정한쪽", "")).split(" · ", 1)
    return parts[1].strip() if len(parts) == 2 else ""


def check_reason_tail(rep, res):
    value = dri.clean(rep.summary_value("설계안 확인") or "")
    if not value or value.startswith(WAITING):
        return  # check_confirm_stage 가 빠짐으로 셈
    reason, source = confirm_reason(value)
    if reason is None:
        return res.mismatch("2절 설계안 확인", value, "<YYYY-MM-DD>, 확인(<n>회. <답 내역>) / 미확인 진행(사전 지시: <출처>)")
    if reason == "사전 지시" and source not in DIRECTIVE_SOURCES:
        res.mismatch("2절 사전 지시 출처", source, " / ".join(DIRECTIVE_SOURCES))
    for no, row in this_round_rows(rep):
        stop = dri.clean(row.get("멈춤", ""))
        if stop != "설계안 확인" and not SIX_ROUND.match(stop):  # 설계안 확인·⑥ 답 행만 대조함
            continue
        tail = decided_tail(row)
        if tail not in REASON_TAILS[reason]:
            res.mismatch("12절 No.%s 정한 쪽 답이 온 길" % no, tail, " / ".join(REASON_TAILS[reason]))


def check_summary_vs_log(rep, res):
    rows = [row for _, row in rep.rows("12")]
    counts = {"설계안 확인": len(rep.round_copies()),  # 회차 사본 -r<n> 수
              "입력 문서 추가": sum(1 for row in rows if dri.clean(row.get("대상", "")).startswith("입력 문서"))}
    if rep.summary_has("사람 수정"):  # 2절에 그 칸을 둔 경우만
        counts["사람 수정"] = sum(1 for row in rows if decided_head(row).startswith("사람 수정"))
    for name, n in counts.items():
        written = rep.summary_number(name)  # 2절 값에서 첫 숫자(회·건)를 읽음. 칸이 없으면 None
        if written is not None and written != n:
            res.mismatch("2절 %s" % name, written, "12절 %d행" % n)


PII_PATTERNS = {"전화번호": r"(?<!\d)01[016789]-?\d{3,4}-?\d{4}(?!\d)",
                "주민등록번호": r"(?<!\d)\d{6}-?[1-4]\d{6}(?!\d)",
                "이메일": r"[\w.+-]+@[\w-]+\.[\w.]+"}


# 사람이 한 말을 그대로 적을 때(설계 리포트 12절 '원문' 칸, 수정 요청서 사람 요청 행) 개인정보 패턴에 걸린 부분만 바꾸는 표시
PII_MASK = "[개인정보 가림: %s]"


def personal_data(lines, what):
    """줄마다 개인정보 패턴을 찾아 어긋남 행으로 낸다. 걸린 자리는 줄 번호와 패턴 이름만 내고 값은 싣지 않는다."""
    return [{"자리": "%s %d줄" % (what, n),
             "까닭": "%s에 %s 패턴이 있다. 걸린 부분만 '%s'로 바꾼다" % (what, name, PII_MASK % name)}
            for n, line in enumerate(lines, 1) for name, pat in PII_PATTERNS.items() if re.search(pat, line)]


def check_personal_data(rep, res):
    """설계 리포트의 모든 줄에서 개인정보 패턴을 찾는다. 12절 '원문' 칸에 그대로 적은 사람 말도 이 검사를 받는다."""
    res.mismatches += personal_data(rep.lines, "설계 리포트")


def check_confirm_stage(rep, res, args):
    value = dri.clean(rep.summary_value("설계안 확인") or "")
    if not value or value.startswith(WAITING):
        res.missing.append("2절 설계안 확인 결과(아직 확인 대기)")
    stop = load_stop(args.stop_file) if args.stop_file else {}
    raised = as_list(stop.get("upper")) or as_list(stop.get("remaining"))  # 큰 답 파일은 upper[] 가 비고 remaining[] 에 항목
    if raised and not any(dri.clean(row.get("멈춤", "")) == "설계안 확인" for _, row in this_round_rows(rep)):
        res.missing.append("12절 설계안 확인 행")
    try:
        check_input_hashes(rep, res)
    except InputStop as e:
        raise InputStop("입력이 ⑥ 뒤에 바뀌었다", detail=e.detail)
    check_definition_absent(rep, res); check_reason_tail(rep, res); check_summary_vs_log(rep, res)


# ── 관문 4: --stage 검증뒤 ────────────────────────────────────────────────────

def check_after_verify(rep, res, args):
    res.expect("리포트 판", report_stage(rep), "검증 뒤")
    for mark in (PENDING, WAITING):
        res.mismatches += [{"자리": "설계 리포트 %d줄" % n, "까닭": "검증 뒤 판에 '%s'가 남았다" % mark}
                           for n in rep.find_lines(mark)]
    for key in ("정의 문서", "검증 리포트"):
        own = rep.info_path(key)
        if not own or not os.path.exists(rep.resolve(own)):
            res.missing.append("문서 정보 표 '%s' 행의 파일" % key)
    lines = di.read_text(args.definition).splitlines()  # ReadError 는 종료 코드 2
    st = cdd.collect_stats(lines, cdd.read_blocks(lines))
    for name in ("개념", "관계"):
        res.expect_count(name, rep.summary_count(name), st[name])
    if check_cq_spec(rep, res):
        check_cq_hashes(rep, res)
    # CQ 문서 바뀜은 GATE_CQ_HASH 로 낸다. 번호별 갈래는 --fix 의 명세 비교가 가른다
    if cq_document_changed(rep):
        res.cq_changes.append({"cq": "(CQ 문서)", "갈래": "CQ 문서 바뀜"})
    check_join_sources(rep, res)
    check_input_hashes(rep, res, skip=("CQ 문서",))
    idx = di.DefinitionIndex(lines)
    res.design_diff = [dict(d, **{"요청서 초안": request_draft(d, rep.round_no())}) for d in dri.design_diff(rep, idx)]
    check_order(res, args)
    if args.findings:
        res.nature = classify_natures(rep, idx, args.findings)
    if args.last_confirmed:
        check_after_confirm(rep, read_report(args.last_confirmed, "마지막 확인 회차 사본을"), res)


def request_draft(d, round_no):
    """설계 차이 한 건의 수정 요청서 「사람 요청과 CQ 변경」 절 사람 요청 행 초안 칸. 파일은 쓰지 않고 값으로만 낸다.
    요청서에 옮겨 쓰는 일은 수정·검증 절차 지시문 몫이다."""
    return {"출처": "사람 요청", "기준": "%d차" % round_no, "대상 키": d["대상 키"],
            "바꿀 내용": "%s %s" % (d["종류"], d["갈래"]) + (" (%s)" % d["패턴"] if d.get("패턴") else ""),
            "성격": "설계 변경", "상태": "해석 필요", "근거": ""}


EXTERNAL_STOP = "설계를 바꾸는 외부 수정이 있어 검사하지 않고 멈췄다"
EXTERNAL_TODO = "바뀐 설계를 수정 요청서의 사람 요청 행으로 옮기고 설계 수정 차수에서 반영한다"     # 사람용 줄
EXTERNAL_HINT = "'design_diff[].요청서 초안'을 '-<N>차' 요청서 사람 요청 행으로 쓰고 '--record-request-basis'로 기준 확인 값 묶음을 쓴 뒤 사용자에게 '--fix'를 안내한다"


def check_order(res, args):
    """1차 생성과 설계 수정 차수에서 설계 리포트와 정의 문서의 설계 차이가 한 건이라도 있으면 차례 위반으로 멈춘다.
    검증만 모드의 외부 수정 자리(--external)에서는 같은 차이를 설계를 바꾸는 외부 수정으로 알리고 검사하지 않고
    멈춘다(종료 코드 2). 어긋남을 정의 문서 쪽으로 맞추라는 안내는 내지 않는다."""
    if not res.design_diff:
        return
    if args.external:
        res.external = True
        res.block(EXTERNAL_STOP, hint=EXTERNAL_TODO)
    else:
        res.block("설계 리포트 먼저 차례를 위반했다(⑦·⑧ 설계 변경이 설계 리포트에 먼저 들어가지 않았다)",
                  hint="설계 리포트를 먼저 고치고 정의 문서에 옮긴 뒤 다시 검사한다")


def round_of_copy(path):
    """회차 사본의 차수. 이름 <이름>-온톨로지-설계-리포트-N차-r<n>.md 의 N차, 그 형식이 아니면 사본의 「차수」 행."""
    n = dri.round_of_name(path)
    return n if n is not None else read_report(path, "사본을").round_no()


def same_round(rep, snap_path):  # 마지막 확인 회차 사본과 앞 회차 사본은 같은 차수 사본만 받음
    if rep.round_no() != round_of_copy(snap_path):
        raise InputStop("다른 차수의 회차 사본이다", detail=snap_path)


def check_after_confirm(rep, snap, res):
    same_round(rep, snap.path)
    noted = (rep.summary_value("설계안 확인 후 변경") or "") + "\n".join(rep.note_lines("※ 변경"))
    for key in sorted(dri.names(snap).symmetric_difference(dri.names(rep))):
        text = dri.key_text(key)  # 개념 이름, 개념 › 속성, 관계(출발 → 도착)
        if text not in noted:
            res.mismatches.append({"대상 키": text, "까닭": "설계안 확인 뒤 바뀌었는데 2절 기록이 없다"})


# ── CQ 확인 값(세 토막): 관문 1 씀, 관문 4 다시 셈 ────────────────────────────

def fill_cq_hashes(rep, path):  # 관문 1(--stage 설계, ⑥ 출력 앞)
    if not dri.read_cq_spec(rep):
        return False  # CQ 명세 행이 없음
    now = dri.spec_hashes(rep)  # {CQ 번호: "질문 원문 해시 앞 12자/값 뜻·단위 해시 앞 12자/등급"}
    # 묶음을 늘 다시 쓴다. main 이 입력 해시를 먼저 대조해 CQ 문서가 바뀌었으면 여기 오기 전에 멈추기 때문이다
    text = rep.with_cq_values(now)
    if text != rep.text:
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        except OSError as e:  # 출력 파일 쓰기 실패 → 종료 코드 4
            raise OutputFail("설계 리포트에 CQ 확인 값을 쓰지 못했다", detail=str(e))
    return True


def check_cq_filled(rep, res, filled):
    """관문 1이 채우지 못한 CQ 확인 값. 묶음이 없거나, CQ 명세 행 칸이 비어 묶음에 값이 없는 CQ 행이다.
    CQ 명세 행이 없으면(filled 가 거짓) 채우지 않는다."""
    if not filled:
        res.detail["CQ 확인 값"] = "CQ 명세 행이 없어 채우지 않았다"
        return
    values = rep.cq_values()
    if values is None:
        res.missing.append(CQ_BLOCK_MISSING)
        return
    for no in sorted(set(rep.cq_row_keys()) - set(values)):
        res.missing.append("4절 CQ %s 확인 값(CQ 명세 행의 칸이 비어 셈하지 못했다)" % no)


def check_cq_hashes(rep, res):  # 관문 4(--stage 검증뒤, 검증 분석 앞)
    if not dri.has_cq_hash(rep):
        res.missing.append(CQ_BLOCK_MISSING)
        return
    for no, kind, kept, now in dri.cq_hash_diff(rep):  # 더함·뺌·문장 바뀜·값 칸 바뀜·등급 바뀜
        res.cq_changes.append({"cq": no, "갈래": kind})
        res.mismatch("4절 CQ %s 확인 값" % no, kept, now)
    check_cq_quotes(rep, res)


def cq_document_changed(rep):
    """관문 4. 문서 정보 표 「CQ 문서」 행 파일 가운데 입력 확인 값 묶음의 해시와 지금 해시가 다른 것이 있는가.
    묶음에 값이 없거나 파일이 없는 경로는 check_input_hashes 가 따로 센다."""
    for _, path, written in rep.input_hashes(("CQ 문서",)):
        full = rep.resolve(path)
        if written and os.path.exists(full) and sha12(full) != written:
            return True
    return False


# ── 수정 요청서 옮김 누락: --fix-request ─────────────────────────────────────

REQUEST_SECTION = ("사람 요청", "CQ 변경")       # 수정 요청서 「사람 요청과 CQ 변경」 절 제목 낱말
ROUND_CELL = re.compile(r"[1-9]\d*차")            # 기준 칸의 차수. 기준 확인 값 묶음의 열쇠와 같은 글자
BASIS_TODO = ("기준 칸에 차수(<N>차)만 남기고 '--record-request-basis'로 묶음을 쓴다. 앞 차수 행의 값이 없으면 앞 요청서를 '--basis-from'으로 "
              "주거나 그 차수 설계 리포트로 다시 돌린다")


def request_section(path):
    """수정 요청서 (글자, 줄 목록, 「사람 요청과 CQ 변경」 절 범위 또는 None). 읽지 못하면 입력 쪽 멈춤."""
    try:
        text = di.read_text(path)
    except di.ReadError as e:  # 읽기 오류 문장에는 경로가 이미 있음(경로 한 번)
        raise InputStop("수정 요청서를 읽지 못했다(%s)" % e.problem, detail=str(e))
    lines = text.splitlines()
    return text, lines, af.find_section(af.headings(lines), REQUEST_SECTION)


def read_request(path):
    """수정 요청서 「사람 요청과 CQ 변경」 절 표의 행 [{no, 출처, 기준, 상태}]. 판정 지적 표(3·4·5절)는 세지 않는다.
    읽지 못하면 입력 쪽 멈춤. 그 절이 없거나 표 대신 「해당 없음」만 있으면 빈 목록이다."""
    _, lines, span = request_section(path)
    found = af.tables(lines, span) if span else []
    if not found:
        return []
    head, rows = found[0]
    ni, si, bi, ti = (af.column(head, name) for name in ("No.", "출처", "기준", "상태"))
    if None in (ni, si, ti):
        raise InputStop("수정 요청서 「사람 요청과 CQ 변경」 절 표에 No.·출처·상태 칸이 없다", detail=path)
    return [{"no": dri.clean(af.cell(r, ni)), "출처": dri.clean(af.cell(r, si)), "기준": dri.clean(af.cell(r, bi)),
             "상태": dri.clean(af.cell(r, ti))}
            for r in rows if dri.clean(af.cell(r, ni))]


def request_basis(path):
    """수정 요청서 기준 확인 값 묶음 {차수: 설계 리포트 해시 앞 12자}. 묶음이 없으면 빈 사전."""
    _, lines, span = request_section(path)
    return (dri.BASIS_BLOCK.read(lines, span) if span else None) or {}


def basis_faults(rows, values):
    """(비어 있지 않은 기준 칸이 <N>차 형식이 아닌 행의 No., 옮겨야 할 행 가운데 기준 칸의 차수 값이 묶음에 없는 행의 No.)."""
    wrong = [r["no"] for r in rows if r["기준"] and not ROUND_CELL.fullmatch(r["기준"])]
    return wrong, [r["no"] for r in rows if must_carry(r) and ROUND_CELL.fullmatch(r["기준"]) and r["기준"] not in values]


def must_carry(row):
    """N+1차 요청서로 옮겨야 하는 행. 출처와 상관없이 상태가 아직 「적용」·「적용 안 됨(…)」이 아닌 행이다."""
    state = row.get("상태", "")
    return not state.startswith(("적용 안 됨", "적용"))


def number_key(no):  # No. 차례. 정수가 아닌 No.는 뒤에 글자 차례로
    return (0, int(no), "") if no.isdigit() else (1, 0, no)


def check_request_carryover(prev_path, next_path, res):
    """N차 요청서에서 옮겨야 할 행의 No.가 N+1차 요청서에 모두 있는가. No.는 이어 매기고 지우지 않으므로 집합
    포함으로 센다. 빠지면 res 의 어긋남(종료 코드 1, code CARRY_MISSING). 빠진 No.는 요청서 칸 글자 그대로 낸다."""
    prev, nxt = read_request(prev_path), read_request(next_path)
    res.mismatches += personal_data(request_section(next_path)[1], "수정 요청서 N+1차")
    lost = sorted({r["no"] for r in prev if must_carry(r)} - {r["no"] for r in nxt}, key=number_key)
    if lost:
        res.carry_lost = lost
        res.mismatches.append({"자리": "수정 요청서 N+1차", "까닭": "옮기지 않은 행", "No.": lost})
    faulty = sum(basis_faults(nxt, request_basis(next_path)), [])
    if faulty:
        res.mismatches.append({"자리": "수정 요청서 N+1차 기준 확인 값 묶음", "까닭": BASIS_TODO, "No.": faulty})


ANALYZED = "analyzed"  # 고르기 데이터의 stop. 검증 분석 결과를 보고 고른 답
PICK_HINT = "이전 화면의 답이라 쓰지 않는다. 지금 검증 분석 결과를 보고 다시 고른 답 데이터를 받아 다시 수행한다"


def check_envelope(envelope_path, findings_path, report_path):
    """--fix-request 와 함께 받은 고르기 데이터를 --findings 의 검증 분석 결과·설계 리포트(위치 인자)와 대조한다. stop 이
    analyzed 가 아니거나, seq 가 검증 분석 결과 문서 정보 표 차수와 다르거나, design_report_sha12 가 설계 리포트 바이트
    해시와 다르거나, analysis_sha12 가 검증 분석 결과 파일 바이트 해시와 다르거나, 빈 칸이 아닌 rows[].key 가 3절 지적
    식별자 칸에 없으면 「이전 화면의 답: <어긋난 칸>」 입력 쪽 멈춤(GATE_INPUT)."""
    if not findings_path:
        raise InputStop("답 데이터를 대조할 검증 분석 결과가 없다", detail="--findings")
    env = load_stop(envelope_path, "답 데이터를")
    ids = {f.get("식별자") for f in read_findings(findings_path)} - {None}
    info = af.info_table(di.read_text(findings_path).splitlines())
    m = re.fullmatch(r"([1-9]\d*)\s*차", dri.clean(info.get("차수", "")))
    if not m:
        raise InputStop("검증 분석 결과 문서 정보 표의 차수 행을 읽지 못했다", detail=findings_path)
    round_no, now, report_now = int(m.group(1)), sha12(findings_path), sha12(report_path)
    keys = [r.get("key") for r in as_list(env.get("rows")) if isinstance(r, dict) and not blank(r.get("key"))]
    outside = [str(k) for k in keys if key_text(k) not in ids]
    bad = [name for name, wrong in (("stop", env.get("stop") != ANALYZED),
                                    ("seq", not (KINDS["1 이상 정수"](env.get("seq")) and env["seq"] == round_no)),
                                    ("design_report_sha12", env.get("design_report_sha12") != report_now),
                                    ("analysis_sha12", env.get("analysis_sha12") != now),
                                    ("rows[].key", bool(outside))) if wrong]
    if bad:
        raise InputStop("%s: %s" % (STALE, "·".join(bad)), hint=PICK_HINT,
                        detail="%s: stop %s, seq %s → %d차, design_report_sha12 %s → %s, analysis_sha12 %s → %s, "
                               "3절에 없는 key %s"
                               % (envelope_path, env.get("stop"), env.get("seq"), round_no,
                                  env.get("design_report_sha12"), report_now, env.get("analysis_sha12"), now,
                                  ", ".join(outside) or dri.NONE))


def record_request_basis(rep, args):
    """수정 요청서 표 아래 기준 확인 값 묶음을 쓰고 기준이 이 설계 리포트와 다른 행을 낸다. 표 칸은 고치지 않는다.
    이미 적힌 차수 값은 그 행을 올릴 때 본 리포트의 값이라 바꾸지 않는다. 같은 입력으로 다시 돌려도 파일이 그대로다."""
    path = args.record_request_basis
    rows = read_request(path)
    text, lines, span = request_section(path)
    found = personal_data(lines, "수정 요청서")
    if found:  # 사람 말을 그대로 적는 요청서도 개인정보 패턴을 가린 뒤에만 기준 확인 값을 쓴다
        return fail_out(args, EXIT_BLOCKED, "수정 요청서에 개인정보 패턴이 %d곳 있어 기준 확인 값을 쓰지 않았다" % len(found),
                        found, "걸린 부분만 '%s' 형식으로 가린 뒤 다시 수행한다" % (PII_MASK % "<패턴 이름>"), GATE_FAILED)
    values = request_basis(path)
    if args.basis_from:
        values.update(request_basis(args.basis_from))
    now, round_key = sha12(rep.path), "%d차" % rep.round_no()
    values.setdefault(round_key, now)
    used = {r["기준"] for r in rows if ROUND_CELL.fullmatch(r["기준"])}
    items = sorted(((k, v) for k, v in values.items() if k in used), key=lambda kv: int(kv[0][:-1]))
    if items:
        end = max(i for i in range(*span) if lines[i].strip().startswith("|"))
        dri.BASIS_BLOCK.write(lines, span, end, items)
        out = "\n".join(lines) + ("\n" if text.endswith("\n") else "")
        if out != text:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(out)
            except OSError as e:  # 출력 파일 쓰기 실패 → 종료 코드 4
                raise OutputFail("수정 요청서에 기준 확인 값을 쓰지 못했다", detail=str(e))
    wrong, gaps = basis_faults(rows, values)
    if wrong or gaps:
        return fail_out(args, EXIT_BLOCKED, "수정 요청서 행 %d건의 기준 칸을 묶음과 맞추지 못해 다음 단계로 가지 않는다" % len(wrong + gaps),
                        {"기준 칸이 차수가 아닌 행": wrong, "차수 값이 묶음에 없는 행": gaps}, BASIS_TODO, GATE_FAILED)
    differ = [r["no"] for r in rows if must_carry(r) and (r["기준"] != round_key or values[round_key] != now)]
    message = "수정 요청서 기준 확인 값을 썼다(기준이 이 설계 리포트와 다른 행 %d건)" % len(differ)
    if args.json:
        if not write_json({"code": None, "stage": args.stage, "passed": True, "message_ko": message,
                           "model_hint": "기준이 다른 행은 대상을 이 설계 리포트와 다시 대조한다",
                           "detail": {"기준이 다른 행": differ, "설계 리포트 해시": now, "종료 코드": EXIT_PASS}}, "기준 확인 값 결과"):
            return EXIT_ENV
    else:
        print(message)
    return EXIT_PASS


# ── 성격 가르기: --findings ───────────────────────────────────────────────────
# 검증 분석 결과의 Error·Warning 지적마다 수정 성격을 가른다. 고정 성격은 규칙 번호로, 하위 경우마다 성격이 다른 규칙은
# 판정 지적의 외부 코드나 문제 설명 글자로 가른 뒤 설계 리포트 절·칸과 대조한다. 대조한 결과는 고칠 값이 설계 리포트에
# 이미 있으면 정비, 요소를 더하거나 지우거나 설계 칸 값을 바꿔야 하면 설계 변경이다. 설계 리포트가 가리키지 않는
# 요소를 지우는 수정은 정비다. 가르지 못하면 설계 변경으로 둔다.

FIX, DESIGN, INPUT, DECIDE = "정비", "설계 변경", "입력 변경", "결정 필요"  # DECIDE 는 답 전 상태라 요청서 성격 칸에 적지 않음
FIXED = {"DOC-01": FIX, "DOC-02": FIX, "DOC-03": FIX, "DOC-04": FIX, "DOC-05": FIX, "DOC-06": FIX, "DOC-07": FIX,
         "DOC-11": FIX, "DOC-18": FIX, "CNV-01": FIX, "SPC-01": FIX, "SPC-02": FIX, "GDE-01": FIX, "GDE-02": FIX,
         "CQS-01": DECIDE, "CQS-02": DECIDE, "CQS-03": DESIGN, "CQS-04": DESIGN, "CQS-05": DESIGN,
         "CQS-06": INPUT, "CQS-07": DECIDE, "INP-01": INPUT}  # fix-procedure.md 3장 규칙 표 성격 칸의 고정 값
# 외부 코드 → 성격 또는 CASE_BY_CASE 열쇠. 외부 코드 칸은 가운뎃점(DOC-04)·쉼표(GDE)로 이어지므로 나눠 찾음
BY_CODE = {"GOS61011": DESIGN, "GOS61106": DESIGN, "GOS61203": DESIGN, "GOS61330": DECIDE,
           "C-01": DESIGN, "C-02": DESIGN, "C-03": DESIGN, "C-04": DESIGN,
           "GOS61005": "속성 수", "GOS61010": "속성 수", "GOS61008": "식별 속성",
           "GOS61108": "연결 속성", "GOS61110": "연결 속성", "GOS61109": "연결 속성", "GOS61111": "연결 속성",
           "GOS61002": "개념", "GOS61107": "끝 개념", "GOS61102": "관계",
           "C-14": "끝 개념", "C-15": "연결 키"}
# 외부 코드가 '해당 없음'인 지적(CNV-01 전부, SPC-01·02 코드 없는 지적)은 문제 설명 글자의 앞부분으로 찾음.
# 글자는 collect_findings.py 변환표의 문제 설명이다. CNV-01 서식 값 6종은 정비, 나머지 4종은 건마다 가름
BY_PROBLEM = {"참·거짓 칸의 값": FIX, "화면 색이 #RRGGBB 형식이 아니어서": FIX, "속성 표에 '속성' 또는": FIX,
              "데이터 타입이 7종에 없어": FIX, "관계 방향을 3종": FIX,
              "개념 이름이 규격 형식을 어겨": "개념", "속성 표가 없어": "속성 수", "속성 이름 칸이 비어": "빈 속성",
              "관계 행에 빈 칸이 있어": "관계 행",
              "양쪽 연결 속성의 데이터 타입이": DECIDE, "도착 쪽 연결 속성이 식별 속성이": DECIDE}
BY_RULE = {}  # 규칙 번호 → CASE_BY_CASE 열쇠
GDE02 = {"5.1": DESIGN, "5.4": DESIGN, "5.6": DESIGN, "10": DESIGN,  # 기본 서식 가이드 절 번호
         "4.1": "개념", "4.5": "식별 속성"}
NAME_RE = re.compile(r"^[a-zA-Z가-힣][a-zA-Z0-9가-힣_]{0,49}$")      # 규격의 개념 이름 형식
BLANK_CELLS = {"관계 이름": "관계", "source": "출발", "target": "도착",
               "source 속성": "연결 속성", "target 속성": "연결 속성"}       # 관계 행 빈 칸 → 7절 칸. 방향 칸은 7절에 없음


def located(f):
    """판정 지적의 첫 위치를 (머리말, 값) 으로. 풀지 못하면 ValueError(di.LocationError)."""
    return di.parse_location(di.split_locations(f["위치"])[0])


def element(f):
    return located(f)[1]


def row_of(rep, no, col, name):
    return next((r for _, r in rep.rows(no) if dri.clean(dri.pick(r, col)) == name), None)


def relation_of(idx, f):
    """관계 지적의 (이름, 출발, 도착). 위치가 '정의 문서 n줄' 이면 그 줄의 관계 행에서 읽는다."""
    head, v = located(f)
    if head == "관계":
        return v["name"], v["source"], v["target"]
    el = idx.element_at(v["line"]) if v.get("line") else None
    if el is None or el.kind != "관계":
        raise ValueError("관계를 가리키는 위치가 아니다")
    return el.name, el.source, el.target


def relation_row(rep, name, source=None, target=None):
    """7절 관계 행 하나. 이름·출발·도착이 모두 같은 행, 없으면 이름과 한쪽 끝이 같은 행, 그래도 없으면 이름이 같은
    행을 찾는다(끝 개념 이름이 틀린 지적). 이름이 비었으면 양끝으로 찾는다. 하나로 정해지지 않으면 None."""
    rows = [r for _, r in rep.rows("7")]
    tries = [[(k, v) for k, v in (("관계", name), ("출발", source), ("도착", target)) if v]]
    if name:
        tries += [[("관계", name), ("출발", source)], [("관계", name), ("도착", target)], [("관계", name)]]
    for pairs in tries:
        if not pairs or not all(v for _, v in pairs):
            continue
        found = [r for r in rows if all(dri.clean(r.get(k, "")) == v for k, v in pairs)]
        if found:
            return found[0] if len(found) == 1 else None
    return None


def props_basis(rep, idx, f):
    """GOS61005·61010, 속성 표 없음: 그 개념(겹친 속성이면 그 속성)이 설계 속성 목록에 있으면 설계대로 적는 정비.
    6.1절 속성 수가 0이면 설계 변경."""
    head, v = located(f)
    design = rep.props()
    if head == "개념 › 속성":
        return FIX if (v["concept"], v["name"]) in design else None
    if head != "개념":
        return None
    row = row_of(rep, "6.1", "개념", v["name"])
    count = rep.int_cell(row, "속성 수") if row is not None else None
    return FIX if any(c == v["name"] for c, _ in design) and (count is None or count >= 1) else None


def blank_prop_basis(rep, idx, f):  # 속성 이름 빈칸: 정의 문서에 없는 그 개념의 설계 속성이 하나로 정해지면 정비
    v = element(f)
    el = idx.element_at(v["line"]) if v.get("line") else None
    block = el.parent if el is not None and el.kind == "속성" else el
    if block is None or block.kind != "개념":
        return None
    left = {p for c, p in rep.props() if c == block.name} - {p.name for p in block.children if p.name}
    return FIX if len(left) == 1 else None


def key_basis(rep, idx, f):  # GOS61008: 6.1절 식별 속성 칸이 속성 하나면 그것만 남기는 정비
    v = element(f)
    row = row_of(rep, "6.1", "개념", v.get("concept") or v.get("name"))
    keys = dri.split_items(dri.pick(row, "식별 속성")) if row else []
    return FIX if len(keys) == 1 and not dri.is_none(keys[0]) else None


def join_basis(rep, idx, f):  # GOS61108·61110·61109·61111: 7절 그 관계 행의 연결 속성 칸이 차 있으면 정비
    row = relation_row(rep, *relation_of(idx, f))
    return FIX if row is not None and not dri.is_none(dri.pick(row, "연결 속성")) else None


def link_key_basis(rep, idx, f):
    """C-15: 정의 문서 관계 행의 연결 속성이 7절 값과 다르면 7절 값으로 고치는 정비. 같으면
    연결 속성을 바꿔야 하므로 설계 변경."""
    name, source, target = relation_of(idx, f)
    row = relation_row(rep, name, source, target)
    joins = dri.split_join(dri.pick(row, "연결 속성")) if row is not None else set()
    have = next((r for r in idx.relations if (r.name, r.source, r.target) == (name, source, target)), None)
    if have is None or not joins or any(dri.is_none(j) for j in joins):
        return None
    return FIX if joins != {have.source_prop, have.target_prop} else None


def squash(name):  # 공백과 규격 이름에 허용되지 않는 글자를 뺀 문자열
    return re.sub(r"[^a-zA-Z0-9가-힣_]", "", name or "")


def concept_name_basis(rep, idx, f):
    """GOS61002·개념 이름 형식: 공백과 허용되지 않는 글자를 뺀 문자열로 6.1절 개념을 찾아 그 이름이 규격 형식을
    지키거나 공백만 어기면(등록할 때 공백을 붙여 씀) 정비."""
    head, v = located(f)
    if head != "개념":
        return None
    found = [n for n in rep.col("6.1", "개념") if squash(n) == squash(v["name"])]
    return FIX if len(found) == 1 and NAME_RE.match(found[0].replace(" ", "")) else None


def ends_basis(rep, idx, f):
    """GOS61107·C-14: 7절에서 관계 이름으로 찾은 행의 출발·도착이 6.1절과 정의 문서에 모두 있으면 관계 행 칸만
    고치는 정비."""
    row = relation_row(rep, *relation_of(idx, f))
    if row is None:
        return None
    design, have = set(rep.col("6.1", "개념")), {c.name for c in idx.concepts}
    ends = (dri.clean(row.get("출발", "")), dri.clean(row.get("도착", "")))
    return FIX if all(e and e in design and e in have for e in ends) else None


def relation_basis(rep, idx, f):  # GOS61102: 7절에 그 양끝의 관계 이름이 하나 있으면 정비
    _, source, target = relation_of(idx, f)
    names = {dri.clean(r.get("관계", "")) for _, r in rep.rows("7")
             if dri.clean(r.get("출발", "")) == source and dri.clean(r.get("도착", "")) == target} - {""}
    return FIX if len(names) == 1 else None


def relation_row_basis(rep, idx, f):
    """관계 행 빈 칸: 발생 경로의 '빈 칸 …' 으로 빈 칸을 가려 빈 칸마다 7절 값이 있으면 정비. 방향 칸은 7절에 칸이
    없어 정비."""
    m = re.search(r"빈 칸 ([^)]*)\)", f.get("발생 경로", ""))
    if not m:
        return None
    row = relation_row(rep, *relation_of(idx, f))
    for blank in (b.strip() for b in m.group(1).split(",")):
        if blank == "방향":
            continue
        col = BLANK_CELLS.get(blank)
        value = (row.get(col, "") if col in ("관계", "출발", "도착") else dri.pick(row, col)) if row and col else ""
        if dri.is_none(value):
            return None
    return FIX


def guide_blocked(rep, f):
    """CQS-01~04 지적의 CQ가 설계 리포트 11절(입력 문서 간 불일치)에 스타일 가이드가 막은 것으로 적혔는가.
    11절 표에는 CQ 칸이 없어 행 글자에 그 CQ 번호와 '가이드' 가 함께 든 행을 찾는다."""
    try:
        head, v = located(f)
    except ValueError:
        return False
    if head != "CQ":
        return False
    return any(v["number"] in dri.CQ_ID.findall(dri.clean(" ".join(r.cells))) and "가이드" in " ".join(r.cells)
               for _, r in rep.rows("11"))


CASE_BY_CASE = {  # 건마다 가름: 열쇠 → (대조할 설계 리포트 절·칸, 대조하는 함수). 함수가 None 을 내면 설계 변경
    "속성 수": ("6.1절 속성 수, 설계 속성 목록", props_basis),
    "빈 속성": ("설계 속성 목록", blank_prop_basis),
    "식별 속성": ("6.1절 식별 속성", key_basis),
    "연결 속성": ("7절 연결 속성", join_basis),
    "연결 키": ("7절 연결 속성", link_key_basis),
    "개념": ("6.1절 개념", concept_name_basis),
    "끝 개념": ("7절 출발 → 도착, 6.1절 개념", ends_basis),
    "관계": ("7절 관계", relation_basis),
    "관계 행": ("7절 관계·출발 → 도착·연결 속성", relation_row_basis),
}


def gde02_section(code):  # GDE-02 외부 코드(서식 가이드 절 번호)를 GDE02 열쇠로. 10장 아래 소절은 '10'
    m = re.match(r"(\d+)(?:\.(\d+))?", code)
    if not m:
        return None
    return "10" if m.group(1) == "10" else ("%s.%s" % m.groups() if m.group(2) else m.group(1))


def nature_of(rep, idx, f):
    rule = f["규칙"]
    codes = [c.strip() for c in re.split(r"[·,]", f.get("외부 코드") or "") if c.strip() and c.strip() != dri.NONE]
    key = next((BY_CODE[c] for c in codes if c in BY_CODE), None)
    if key is None and rule == "GDE-02" and codes:
        key = GDE02.get(gde02_section(codes[0]))
    if key is None and rule == "GDE-01" and codes and not any(re.fullmatch(r"C-\d{2}", c) for c in codes):
        return DESIGN, "다른 스타일 가이드 항목"  # --style 로 준 가이드는 건마다 가름이라 가르지 못하면 설계 변경
    if key is None and not codes:
        key = next((v for k, v in BY_PROBLEM.items() if f.get("문제 설명", "").startswith(k)), None)
    if key is None:
        key = BY_RULE.get(rule)
    if key is None and rule in ("CQS-01", "CQS-02", "CQS-03", "CQS-04") and guide_blocked(rep, f):
        return INPUT, "11절"
    if key is None and rule == "CQS-07":  # 미응답 사유가 원천 선택 미채택이면 채택 답에 따라 갈림
        return (DECIDE if "원천 선택 미채택" in af.unanswered(f) else INPUT), None
    if key is None:
        return FIXED.get(rule, DESIGN), None
    if key in (FIX, DESIGN, INPUT, DECIDE):
        return key, None
    where, judge = CASE_BY_CASE[key]
    try:
        return judge(rep, idx, f) or DESIGN, where
    except (KeyError, ValueError, IndexError, TypeError, AttributeError):  # 위치를 풀지 못하면 가르지 못한 것으로 봄
        return DESIGN, where


def read_findings(findings_path):
    """검증 분석 결과의 Error·Warning 지적 목록(3절). 4절 Info 는 읽지 않는다. 읽지 못하면 입력 쪽 멈춤, 재생성 경계보다
    앞 판이면 재생성 멈춤."""
    try:
        return af.read_previous(findings_path, infos=False)["지적"]
    except af.RegenerateError:  # 재생성 경계보다 앞 판. 옛 형식을 읽는 분기는 두지 않는다
        raise InputStop("%s이라 읽지 않는다. 새 폴더에서 생성부터 다시 한다" % af.OLD_OUTPUT, detail=findings_path,
                        code=OLD_OUTPUT_REGENERATE)
    except af.PreviousError as e:
        raise InputStop("검증 분석 결과를 읽지 못했다", detail="%s: %s" % (findings_path, e))


def classify_natures(rep, idx, findings_path):
    """검증 분석 결과의 Error·Warning 지적마다 [{지적, 규칙, 성격, 대조한 곳}]. 검증 분석 결과를 읽지 못하거나 지적의
    규칙이 규칙 목록에 없거나 '사용'이 아니면 입력 쪽 멈춤."""
    found = read_findings(findings_path)
    try:
        rules = rc.load()
    except rc.RuleError as e:
        raise InputStop("규칙 목록 문서를 읽지 못했거나 확인에 걸렸다", detail=str(e))
    for f in found:
        rule = f["규칙"]
        if rule not in rules:
            raise InputStop("검증 분석 결과 지적 %s 규칙 번호가 규칙 목록에 없다: %s" % (f["번호"], rule),
                            detail="검증 분석 결과 3절")
        if rules.get(rule)["상태"] != "사용":
            raise InputStop("검증 분석 결과 지적 %s 규칙이 '사용하지 않음' 규칙이다: %s" % (f["번호"], rule),
                            detail="검증 분석 결과 3절")
    out = []
    for f in found:
        if f.get("등급") in ("Error", "Warning"):
            nature, where = nature_of(rep, idx, f)
            out.append({"지적": f["번호"], "규칙": f["규칙"], "성격": nature, "대조한 곳": where})
    return out


# ── 보조 출력 ────────────────────────────────────────────────────────────────

DIFF_LISTS = (("concepts_added", "개념 더함"), ("concepts_removed", "개념 뺌"), ("rels_added", "관계 더함"),
              ("rels_removed", "관계 뺌"), ("q_changed", "5.1절 바뀐 행"))


def diff_line(prev, rep):
    """--diff 글. 첫 줄은 건수, 그 아래는 바뀐 곳마다 한 줄(「개념 더함: 이름」 등)이다. 건수만 내지 않는다."""
    same_round(rep, prev.path)  # 앞 차수 사본과 대조하지 않음
    d = dri.report_diff(prev, rep)  # {concepts_added, concepts_removed, rels_added, rels_removed, q_changed} 이름 목록
    head = "개념 +%d −%d, 관계 +%d −%d, 5.1절 바뀐 행 %d건" % tuple(len(d[k]) for k, _ in DIFF_LISTS)
    return "\n".join([head] + ["  %s: %s" % (label, name) for key, label in DIFF_LISTS for name in d[key]])


def width(s):
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def wrap(s, limit=120):
    """그리는 글의 줄 나누기. 120칸(한글 2칸) 넘는 줄은 끝을 자르지 않고 120칸 안의 마지막 빈칸 자리에서 나누며(빈칸이
    없으면 120칸 자리), 이은 줄은 그 줄의 들여쓰기보다 두 칸 더 들여 쓴다. 버리는 글자는 없다."""
    indent = " " * (len(s) - len(s.lstrip(" "))) + "  "
    out = []
    while width(s) > limit and s.strip():
        cut = 0
        while width(s[:cut + 1]) <= limit:
            cut += 1
        lead = len(s) - len(s.lstrip(" "))  # 들여쓰기 안의 빈칸에서는 나누지 않음
        space = s.rfind(" ", lead + 1, cut + 1)
        at = space if space > lead else max(cut, lead + 1)
        out.append(s[:at].rstrip())
        s = indent + s[at:].lstrip(" ")
    return out + [s]


def plain(value):
    return "" if value is None else str(value)


FREE_HINT = "선택지로 풀리지 않으면 바라는 처리를 문장으로 적습니다"  # 「직접 입력」 받는 형식 안내는 칸이 아니라 이 한 줄
BIG_ANSWERS = {"가": "이상 없음: 이대로 다음 단계로 갑니다. 한 건씩 정할 항목이 남았으면 이어서 하나씩 여쭙니다",
               "나": "입력 문서를 더하거나 고침: 바꿀 문서와 파일 경로를 함께 주세요. CQ 문서만 바뀌면 설계 리포트만 고치고, "
                     "그 밖은 ① 역할 가리기부터 다시 합니다. 지난 답은 대상이 남은 것만 다시 씁니다",
               "다": "고칠 곳이 있음: 번호나 문장으로 주시면 그 자리만 고치고 다시 보여 드립니다"}
BIG_ANSWER_S1_NA = "입력 문서를 더하거나 고침: 바꿀 문서와 파일 경로를 함께 주세요. 바꾼 입력으로 ① 역할 가리기를 다시 합니다"
BIG_ANSWER_REOPEN_NA = ("입력 문서를 더하거나 고침: 바꾸거나 더할 CQ 문서와 파일 경로를 함께 주세요. 검증 분석 뒤에는 CQ 문서만 "
                        "바꿀 수 있고 설계 리포트만 고칩니다. 참고 문서·가이드를 바꾸려면 새 폴더에서 처음부터 합니다")  # 다시 연 ⑥
WORD_ANSWERS = {"질문": "설계를 묻는 말을 적으시면 설계는 바꾸지 않고 답한 뒤 이 물음을 다시 보입니다",
                "처음부터": "지금 입력으로 ① 역할 가리기부터 다시 합니다. 역할과 필수 CQ 기준을 다시 확인받고, 지난 답은 대상이 남은 것만 다시 씁니다",
                "중단": "실행을 끝냅니다"}
SUMMARY_ROWS = ("개념", "관계", "확인 필요 사항", "제외 항목", "입력 문서 간 불일치")  # ⑥ 요약에 옮기는 2절 행
INCREMENT_HEAD = "CQ 문서 변경을 설계 리포트만 고쳐 반영했습니다(①~⑤는 다시 하지 않았습니다)."  # 증분 반영 뒤 다시 보인 ⑥ 머리 첫 줄
LOST = "적용 안 됨(대상이 사라짐)"  # 12절 적용 상태. 이 행은 ⑥ 요약에 함께 그림


def stop_lines(stop, round_no):
    """멈춤 질문 파일 칸을 정해진 차례와 꼬리표로 그린 줄. 개별 확인 항목 파일은 질문 → 질문 의도 → 용어 풀이 →
    선택지마다(기호·이름, (추천)·(기본값), 선택지 근거, 장점, 리스크, 받는 형식 안내) → 추천과 추천 까닭 → 답하는 법,
    큰 답 파일(upper[] 0건)은 답하는 법만 그리고 답 '다' 아래에 examples_for_edit[] 문장을 「예:」로 그린다. 큰 답 '나'
    글은 ①, 1차 ⑥, 다시 연 ⑥(설계 리포트 차수 round_no 가 2 이상인 s6)마다 다르다. 30줄이 넘어도 한 줄 요약으로 바꾸지
    않고 wrap 으로 줄을 나눈다. 버리는 글자는 없다."""
    accept = [a for a in as_list(stop.get("accept")) if isinstance(a, str)]
    left = len(as_list(stop.get("remaining")))
    item = next((u for u in as_list(stop.get("upper")) if isinstance(u, dict)), None)
    lines = []
    if item is None:
        mark = stop.get("stop")
        na = (BIG_ANSWER_S1_NA if mark == "s1" else BIG_ANSWER_REOPEN_NA if mark == "s6" and round_no >= 2
              else BIG_ANSWERS["나"])
        answers = {**BIG_ANSWERS, "나": na}
        lines.append("답하는 법: 아래 가운데 하나로 답해 주세요")
        for a in (a for a in accept if a in answers):
            lines.append("  %s. %s" % (a, answers[a]))
            if a == "다":
                lines += ["    예: %s" % e for e in as_list(stop.get("examples_for_edit")) if isinstance(e, str)]
        rest = "개별 확인 항목 %d건을" % left
    else:
        choices = [c for c in as_list(item.get("choices")) if isinstance(c, dict)]
        recs = [r for r in as_list(item.get("recommend")) if isinstance(r, dict)]
        names = {c.get("id"): plain(c.get("label")) for c in choices}
        picked = {r.get("choice_id") for r in recs}
        lines += ["질문: %s" % plain(item.get("question")), "질문 의도: %s" % plain(item.get("why")), "용어 풀이"]
        lines += ["  %s: %s" % (plain(g.get("term")), plain(g.get("meaning")))
                  for g in as_list(item.get("glossary")) if isinstance(g, dict)]
        lines.append("선택지")
        for c in choices:
            marks = (" (추천)" if c.get("id") in picked else "") + (" (기본값)" if c.get("id") == item.get("default") else "")
            lines += ["  %s. %s%s" % (plain(c.get("id")), names[c.get("id")], marks),
                      "    선택지 근거: %s" % plain(c.get("reason")), "    장점: %s" % plain(c.get("pros")),
                      "    리스크: %s" % plain(c.get("risks"))]
            if c.get("label") == FREE_INPUT:
                lines.append("    받는 형식: %s" % FREE_HINT)
            elif c.get("takes") in ("value", "file"):
                lines.append("    받는 형식: %s" % plain(c.get("takes_hint")))
        if len(recs) == 1 and not plain(recs[0].get("when")).strip():
            lines.append("추천: %s. %s" % (plain(recs[0].get("choice_id")), names.get(recs[0].get("choice_id"), "")))
        else:
            lines.append("추천")
            lines += ["  %s: %s. %s" % (plain(r.get("when")), plain(r.get("choice_id")), names.get(r.get("choice_id"), ""))
                      for r in recs]
        lines.append("추천 까닭: %s" % plain(item.get("recommend_reason")))
        lines.append("답하는 법: 선택지 기호(%s) 가운데 하나로 답해 주세요" % "·".join(plain(c.get("id")) for c in choices))
        rest = "이 항목과 남은 항목 %d건을" % left
    words = {**WORD_ANSWERS, "남은 항목 기본값대로": "%s 모두 기본값으로 정합니다" % rest}
    lines += ["  「%s」: %s" % (a, words[a]) for a in accept if a in words]
    return [part for ln in "\n".join(lines).split("\n") for part in wrap(ln)]


RECEIVED_ROWS = INPUT_ROWS + ("정의 문서", "검증 리포트")  # ① 요약 '받은 입력'에 옮기는 문서 정보 표 행(입력과 산출물)
OPTION_WORDS = {"--style": "사용자가 따로 준 스타일 가이드",  # 설계 리포트 칸의 옵션 이름 → 요약에 그리는 업무 말
                "--format": "사용자가 따로 준 서식 가이드"}
OPTION_NAME = re.compile(r"(?<![^\s`(（「·,])`?(--[A-Za-z][A-Za-z0-9-]*)`?(?![A-Za-z0-9_/-]|\.[A-Za-z0-9])(?:\s*지정)?")


def said(text):
    """설계 리포트 칸 글자를 ①·⑥ 요약 줄로 옮길 때 스크립트 옵션 이름을 OPTION_WORDS 의 업무 말로 바꾼다(대화 출력 규칙
    2장). 뒤에 붙은 「지정」 은 업무 말에 든 뜻이라 함께 바꾸고, 경로 안의 같은 글자는 건드리지 않는다. 표에 없는 옵션
    이름은 짐작해 바꾸지 않고 적힌 대로 둔다. 멈춤 질문 파일 칸(사람이 부를 옵션 안내가 들 수 있음)에는 쓰지 않는다."""
    return OPTION_NAME.sub(lambda m: OPTION_WORDS.get(m.group(1), m.group(0)), text)


ITEM_LIST = "한 건씩 정해 주실 항목"  # 큰 답 파일 remaining[] 목록 이름. ①·⑥ 요약의 머리 줄이 씀


def item_lines(stop):
    """큰 답 파일 remaining[] 의 (행 목록, 개별 확인 항목 줄). 항목마다 key·제목 줄 아래에 선택지(choices[])를 「기호. 이름」
    줄로 모두 그린다. 질문 의도·근거 같은 나머지 칸은 그 항목을 한 건씩 물을 때 그린다."""
    items = [r for r in as_list(stop.get("remaining")) if isinstance(r, dict)]
    out = ["%s %d건" % (ITEM_LIST, len(items))]
    for r in items:
        out.append("  %s  %s" % (plain(r.get("key")), plain(r.get("title"))))
        out += ["    %s. %s" % (plain(c.get("id")), plain(c.get("label")))
                for c in as_list(r.get("choices")) if isinstance(c, dict)]
    return items, out


def laid(lines):
    """요약 줄을 그대로 둔 채 120칸이 넘는 줄만 wrap 으로 나눈다. 줄을 버리거나 목록을 건수로 접지 않는다. 대화나 화면에
    맞게 줄이는 일은 스킬을 부르는 쪽이 한다."""
    return [part for ln in lines for part in wrap(ln)]


def cell_of(row, name):
    return said(dri.clean(dri.pick(row, name)))


def report_lines(rep, sec, key, value):
    """설계 리포트 sec 절 첫 표의 행마다 「key 칸: value 칸」 줄. key 칸이 비었거나 「해당 없음」인 행은 싣지 않는다."""
    return ["    %s: %s" % (cell_of(row, key), cell_of(row, value)) for _, row in rep.rows(sec)
            if not dri.is_none(dri.pick(row, key))]


def changed_rows(rep):
    """다시 보인 ⑥의 '이번에 바뀐 것'. 12절 행(No.)이 지금 판과 다른 회차 사본 가운데 마지막 것의 12절에 없던 행이다.
    회차 사본이 없거나 모두 지금 판과 12절 행이 같으면(처음 보이는 ⑥) 없다. 12절 행이 같은 사본은 지금 판과 같은 판이거나,
    이 회차를 검사할 때 남긴 사본 뒤에 사람이 보기 전 리포트를 고친 판의 앞 판이라 세지 않는다."""
    now = {str(no) for no, _ in rep.rows("12")}
    older = [seen for seen in ({str(no) for no, _ in read_report(p, "회차 사본을").rows("12")}
                               for p in sorted(rep.round_copies(), key=copy_round)) if seen != now]
    if not older:
        return []
    return [(no, row) for no, row in rep.rows("12") if str(no) not in older[-1]]


def increment_row(row):
    """12절 증분 반영 행인가. 대상이 「입력 문서」로 시작하고 고른 값이 「설계 리포트만 고침」으로 끝나는 행이다
    (references/design-report-format.md 12절 증분 반영 행)."""
    return (dri.clean(dri.pick(row, "대상")).startswith("입력 문서")
            and dri.clean(dri.pick(row, "고른 값")).endswith("설계 리포트만 고침"))


def concept_lines(rep):
    """⑥ 요약 '정한 개념'. 6.1절 행마다 「개념: 근거 CQ …」 한 줄."""
    return ["    %s: 근거 CQ %s" % (cell_of(r, "개념"), cell_of(r, "근거 CQ")) for _, r in rep.rows("6.1")
            if not dri.is_none(dri.pick(r, "개념"))]


def relation_lines(rep):
    """⑥ 요약 '정한 관계'. 7절 행마다 「관계: 출발 → 도착, 연결 속성 …, 근거 CQ …」 한 줄."""
    return ["    %s: %s → %s, 연결 속성 %s, 근거 CQ %s" % tuple(cell_of(r, n) for n in ("관계", "출발", "도착", "연결 속성", "근거 CQ"))
            for _, r in rep.rows("7") if not dri.is_none(dri.pick(r, "관계"))]


def stage6_summary(rep, stop):
    """⑥ 요약. 설계 리포트(경로·2절·6.1절·7절·8절·9.1절·9.2절·11절·12절과 회차 사본)와 큰 답 파일의 remaining[](key·제목·
    선택지)에서 그린다. '목록으로 확인할 항목'은 2절 행 아래에 목록마다 항목을 모두 그리고 건수로 접지 않는다.
    '이번에 바뀐 것'에 12절 증분 반영 행(increment_row)이 있으면(증분 반영 바로 뒤 다시 보인 ⑥) 머리 첫 줄이
    INCREMENT_HEAD 다. 그 뒤 답 '다'로 다시 보인 ⑥에는 그리지 않는다. 첫머리 '이번에 바뀐 것'과 대상이 사라진 지난 답은
    12절 No.를 가리키는 색인으로 그린다."""
    items, lines = item_lines(stop)
    moved = changed_rows(rep)
    changed = ["  No.%s %s: %s" % (no, cell_of(r, "대상"), cell_of(r, "고른 값")) for no, r in moved]
    lists = (("정한 개념", concept_lines(rep)), ("정한 관계", relation_lines(rep)),
             ("확인이 필요한 사항", report_lines(rep, "8", "대상 항목", "미확인 내용")),
             ("제외한 항목", report_lines(rep, "9.1", "항목", "제외 사유")),
             ("두지 않은 중간 개념", report_lines(rep, "9.2", "대상", "미충족 조건")),
             ("문서끼리 어긋나 정한 자리", report_lines(rep, "11", "항목", "처리")),
             ("대상이 사라져 적용하지 못한 지난 답", ["    No.%s %s" % (no, cell_of(r, "대상")) for no, r in rep.rows("12")
                                                      if dri.clean(dri.pick(r, "적용 상태")).startswith(LOST)]))
    head = [INCREMENT_HEAD] if any(increment_row(r) for _, r in moved) else []
    head += [rep.path, said("설계안 확인: %s" % rep.summary_value("설계안 확인"))]
    body = ["이번에 바뀐 것 %d건" % len(changed)] + changed if changed else []
    body += ["다음에 쓸 정의 문서: %s" % plain(rep.info_path("정의 문서"))] + lines
    body += ["목록으로 확인할 항목"] + ["  %s: %s" % (name, said(dri.clean(rep.summary_value(name))))
                                       for name in SUMMARY_ROWS if rep.summary_has(name)]
    for title, rows in lists:
        body += ["  %s %d건" % (title, len(rows))] + rows if rows else []
    return laid(head + body)


def role_line(row):
    """설계 리포트 3절 역할 판정 표 한 행. 비고가 「-」·「해당 없음」이면 비고를 싣지 않는다."""
    role, doc, basis, note = (said(dri.clean(dri.pick(row, name))) for name in ("역할", "문서", "판정 근거", "비고"))
    line = "    %s. %s  %s  근거: %s" % (dri.clean(row.get("no.", "")), role, doc, basis)
    return line if dri.is_none(note) else "%s  비고: %s" % (line, note)


def stage1_summary(rep, stop):
    """① 요약. ⑥과 같은 두 묶음이다. 개별 확인 항목은 큰 답 파일의 remaining[](key·제목·선택지), 일괄 확인 항목은
    '받은 입력'(문서 정보 표의 입력 행과 산출물 행, 출력 폴더)과 설계 리포트 3절 역할 판정 표(판정 근거 칸이 있는 표)의
    행이다. 머리 줄에는 설계 리포트 경로와 4절 필수 CQ 기준 줄을 모두 둔다(① 멈춤 검사가 한 줄인지 센다). --render-stage6
    길은 ① 멈춤 검사를 거치지 않으므로 줄이 없으면 경로만 둔다. 목록을 건수로 접거나 줄 끝을 자르지 않는다."""
    _, lines = item_lines(stop)
    roles = [row for _, row in rep.rows("3", col="판정 근거")]
    body = lines + ["목록으로 확인할 항목", "  받은 입력"]
    body += ["    %s: %s" % (name, said(dri.clean(rep.info[name]))) for name in RECEIVED_ROWS if name in rep.info]
    body += ["    출력 폴더: %s" % rep.folder, "  역할 판정 %d건" % len(roles)] + [role_line(r) for r in roles]
    unlisted = stage1_unlisted(rep)
    if unlisted:  # 사람이 물음마다 'CQ 아님'·'명세에 더함'을 정한다(reading-input-documents.md 2장 「CQ 읽는 길」)
        body += ["  %s %d건" % (UNLISTED, len(unlisted))] + ["    %s %d줄 「%s」" % (q["문서"], q["줄"], q["글"]) for q in unlisted]
    found = dri.spec_lines(rep, dri.BASIS_HEAD)  # --render-stage6 길은 검사를 거치지 않아 줄이 없을 수 있음
    return laid([rep.path] + [said(ln[2:]) for ln in found] + body)


SUMMARIES = {"s1": stage1_summary, "s6": stage6_summary}  # 큰 답 파일(upper[] 0건)에서 큰 답 물음 앞에 그리는 요약


def render_stage6(rep, stop):
    """멈춤 질문 파일 칸에서 대화 글을 그린다. ①·⑥에서 큰 답을 묻는 파일(stop s1·s6, upper[] 0건)은 설계 리포트에서 그린
    요약 뒤에 큰 답 물음을 붙인다. 요약은 멈춤 질문 파일 칸에 두지 않는다. 실행 환경(입력 목록 파일 env)과 상관없이 같은
    글을 그리고, 자르거나 접지 않는다."""
    lines = stop_lines(stop, rep.round_no())
    if stop.get("stop") in SUMMARIES and not as_list(stop.get("upper")):
        lines = SUMMARIES[stop["stop"]](rep, stop) + [""] + lines
    return "\n".join(lines)


def write_stop_text(path, stop, text):
    """그린 글을 멈춤 질문 파일 text_md 에 쓴다. 칸이 같으면 다시 돌려도 같은 파일이 된다."""
    stop["text_md"] = text
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(stop, f, ensure_ascii=False, indent=2)
            f.write("\n")
    except OSError as e:  # 출력 파일 쓰기 실패 → 종료 코드 4
        raise OutputFail("멈춤 질문 파일에 대화 글을 쓰지 못했다", detail=str(e))
    return text


# ── 실행 ─────────────────────────────────────────────────────────────────────

def parse_args():
    ap = argparse.ArgumentParser(
        description="설계 리포트가 다음 단계로 가도 되는지 가리는 관문 검사. 규칙 번호를 내지 않는다.")
    ap.add_argument("report", help="설계 리포트")
    ap.add_argument("--stage", choices=STAGES,
                    help="설계: 관문 1(⑥ 출력 앞), 확인: 관문 2(⑦ 진입 앞), 검증뒤: 관문 4(검증 분석 앞), "
                         "멈춤: 멈춤 질문 파일 검사와 그리기. "
                         "'--record-request-basis'와 함께 주지 않고, 그것이 없으면 반드시 준다")
    ap.add_argument("--definition", metavar="파일", help="정의 문서. '--stage 검증뒤'에서 반드시 준다")
    ap.add_argument("--stop-file", metavar="파일",
                    help="멈춤 질문 파일(<이름>-멈춤-<stop>-<seq>.json). '설계'에서 칸과 설계 리포트 해시를 대조하고, "
                         "'확인'에서 개별 확인 항목이 있는지 보며, '멈춤'에서 칸을 검사하고 그린다")
    ap.add_argument("--answers", metavar="답데이터",
                    help="멈춤 답 데이터. '--stage 멈춤'에서만 준다. 고른 값·선택지가 요구한 값과 파일·'stop'·'seq'·"
                         "설계 리포트 해시를 지금 멈춤 질문 파일과 대조한다. 답 '나' 행이면 바꿀 입력(inputs[])도 대조하고, "
                         "지나면 바꿀 입력 대응표(<이름>-입력대응-<stop>-<seq>.json)를 출력 폴더에 쓴다")
    ap.add_argument("--last-confirmed", metavar="파일",
                    help="마지막 확인 회차 사본. '검증뒤'에서 확인 뒤 바뀐 이름이 2절에 적혔는지 대조한다")
    ap.add_argument("--fix-request", nargs=2, metavar=("N차요청서", "N+1차요청서"),
                    help="<N>차·<N+1>차 수정 요청서. 단계와 상관없이 <N>차 요청서 「사람 요청과 CQ 변경」 절에서 옮겨야 할 행이 "
                         "<N+1>차 요청서에 모두 있는지 대조한다")
    ap.add_argument("--envelope", metavar="답데이터",
                    help="받는 쪽이 검증 분석 결과에서 고른 지적의 답 데이터. '--fix-request'와 함께 주고, 'stop'·'seq'·"
                         "'analysis_sha12'·'rows[].key'를 '--findings'로 받은 검증 분석 결과와, 'design_report_sha12'를 "
                         "설계 리포트와 대조한다")
    ap.add_argument("--record-request-basis", metavar="요청서",
                    help="관문 검사 없이 수정 요청서 「사람 요청과 CQ 변경」 절 표 아래 기준 확인 값 묶음을 쓰고 끝낸다")
    ap.add_argument("--basis-from", metavar="앞요청서",
                    help="'--record-request-basis'에서 기준 확인 값을 옮겨 올 앞 수정 요청서나 같은 이름의 앞 판본 사본")
    ap.add_argument("--findings", metavar="파일",
                    help="검증 분석 결과. '검증뒤' 끝에서 Error·Warning 지적마다 수정 성격을 갈라 'nature' 칸에 낸다. "
                         "지적의 규칙이 규칙 목록에 없거나 '사용'이 아니면 멈춘다")
    ap.add_argument("--external", action="store_true",
                    help="검증만 모드의 외부 수정 자리에서 부른다. '검증뒤'에서 설계 차이가 있으면 검사하지 않고 멈춘다")
    ap.add_argument("--diff", metavar="파일",
                    help="같은 차수의 앞 회차 사본이나 증분 앞 사본. 지금 판본과의 차이를 건수 줄과 바뀐 곳마다 한 줄로 낸다. "
                         "관문 판정에는 영향이 없다")
    ap.add_argument("--render-stage6", action="store_true",
                    help="칸 형만 세고 멈춤 질문 파일로 출력을 다시 그린다. 형이 어긋나면 그리지 않고 종료 코드 1로 끝난다. "
                         "'--stop-file'이 있어야 한다")
    ap.add_argument("--json", action="store_true", help="표준 출력에 JSON 하나를 낸다")
    args = ap.parse_args()
    if bool(args.stage) == bool(args.record_request_basis):
        ap.error("'--stage'와 '--record-request-basis' 가운데 하나만 준다")
    if args.record_request_basis and args.fix_request:
        ap.error("'--fix-request'는 '--stage'와 함께 준다")
    if args.answers and args.stage != "멈춤":
        ap.error("'--answers'는 '--stage 멈춤'과 함께 준다")
    if args.envelope and not args.fix_request:
        ap.error("'--envelope'는 '--fix-request'와 함께 준다")
    return args


def main(args):
    rep = read_report(args.report, "설계 리포트를")
    if args.render_stage6:
        if not args.stop_file:
            raise InputStop("⑥ 출력을 다시 그릴 멈춤 질문 파일이 없다", detail="--stop-file")
        stop, res = load_stop(args.stop_file), Result("멈춤")
        check_cells(res, stop)
        res.missing.clear()  # 이 길은 형만 센다. 빈 칸은 빈 글자로 그림
        if res.blocked():
            return emit(args, res)
        print(render_stage6(rep, stop))
        return EXIT_PASS
    if args.record_request_basis:
        return record_request_basis(rep, args)
    res = Result(args.stage)
    res.detail["설계 리포트"] = args.report
    if args.diff:
        res.detail["설계 차이"] = diff_line(read_report(args.diff, "앞 회차 사본을"), rep)
    if args.stage == "설계":
        check_round_copies(rep)
        check_design_stage(rep, res)
        check_pattern_basis(rep, res, args.stage)
        check_input_hashes(rep, res)
        spec = check_cq_spec(rep, res)
        check_basis_line(rep, res, gate=True)  # 1차는 늘, N차는 앞 차수 기준 줄을 읽을 수 있을 때만
        if spec:
            check_cq_refs(rep, res)
            check_cq_quotes(rep, res)
        check_join_sources(rep, res)
        check_definition_absent(rep, res)
        check_personal_data(rep, res)
        filled = spec and fill_cq_hashes(rep, args.report)
        if filled:
            rep = read_report(args.report, "설계 리포트를")
        check_cq_filled(rep, res, filled)
        if args.stop_file:
            check_stop_file(rep, res, args.stop_file)
    elif args.stage == "확인":
        check_confirm_stage(rep, res, args)
        check_personal_data(rep, res)
    elif args.stage == "멈춤":
        if not args.stop_file:
            raise InputStop("검사할 멈춤 질문 파일이 없다", detail="--stop-file")
        stop = check_stop_file(rep, res, args.stop_file)
        if stop.get("stop") == "s1" and check_cq_spec(rep, res):  # ①에서 사람이 명세에 없는 물음을 본다
            check_cq_quotes(rep, res)
        progress = check_open_step(res, stop, args.stop_file)
        waiting = None if res.blocked() or args.answers else waiting_state(res, progress, args.stop_file)
        if not res.blocked():
            fill_accept(rep, stop)
            res.detail["text_md"] = write_stop_text(args.stop_file, stop, render_stage6(rep, stop))
            if args.answers:
                got = check_answers(rep, stop, args.stop_file, args.answers)
                res.detail["답 데이터"] = got
                if "입력 바꿈" in got:
                    res.detail["입력 대응표"] = write_input_map(rep, stop, args.stop_file, got["입력 바꿈"])
                record_answered(res, progress, args.stop_file)
            else:  # 그린 글을 쓴 뒤에 적어 waiting_file 이 글이 든 파일만 가리키게 한다
                state, before = waiting
                target = round_copy_target(rep, stop, args.stop_file, before)
                res.detail[PROGRESS_KEY] = write_waiting(progress, state)
                if target:
                    res.detail[ROUND_COPY] = leave_round_copy(rep, target)
                    # 사본을 남긴 뒤에 적어야, 사본을 쓰다 멈춘 검사를 다시 돌릴 때 앞 회차 사본을 덮어쓰지 않는다
                    state[ROUND_COPY_OF] = os.path.basename(args.stop_file)
                    write_waiting(progress, state)
    else:
        if not args.definition:
            raise InputStop("검증 뒤 관문에 대조할 정의 문서가 없다", detail="--definition")
        check_after_verify(rep, res, args)
        check_summary_vs_log(rep, res)
        check_pattern_basis(rep, res, args.stage)
        check_personal_data(rep, res)
    if args.fix_request:
        check_request_carryover(args.fix_request[0], args.fix_request[1], res)
        if args.envelope:
            check_envelope(args.envelope, args.findings, args.report)
    if args.stage == "확인" and not res.blocked():
        removed = remove_input_copies(rep)
        if removed:
            res.detail[COPIES_REMOVED] = removed
    res.detail["설계 리포트 해시"] = sha12(args.report)  # 멈춤 질문 파일 design_report.sha12 에 옮겨 적는 값
    return emit(args, res)


def write_json(body, what):
    """표준 출력에 JSON 하나를 쓴다. 읽는 쪽이 먼저 닫힌 파이프 같은 쓰기 실패면 표준 오류 한 줄을 내고 False.
    표준 출력을 os.devnull 로 돌려 해석기가 끝날 때 버퍼를 다시 비우다 실패하지 않게 한다."""
    try:
        json.dump(body, sys.stdout, ensure_ascii=False)
        print()
        sys.stdout.flush()
    except OSError as err:  # 읽는 쪽이 먼저 닫힌 파이프 → 종료 코드 4
        print("%s를 내지 못했다: %s" % (what, err.strerror or err), file=sys.stderr)
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return False
    return True


def fail_out(args, code, message, detail, hint=None, stop=None):
    if getattr(args, "json", False):
        body = {"code": stop or STOP_CODE[code], "stage": getattr(args, "stage", None), "passed": False,
                "message_ko": message, "model_hint": hint or HINT[code], "detail": {"종료 코드": code, "까닭": detail}}
        if not write_json(body, "관문 결과"):
            return EXIT_ENV
    else:
        print(message, file=sys.stderr)
    return code


def emit(args, res):
    code = res.exit_code()
    res.detail["종료 코드"] = code
    if args.json:
        body = {"code": res.code(), "stage": args.stage, "passed": not res.blocked(), "missing": res.missing,
                "mismatches": res.mismatches, "design_diff": res.design_diff, "cq_changes": res.cq_changes,
                "nature": res.nature, "message_ko": res.message_ko(), "model_hint": res.model_hint(),
                "detail": res.detail}
        if not write_json(body, "관문 결과"):
            return EXIT_ENV
    else:
        res.print_human()
    return code


if __name__ == "__main__":
    args = parse_args()
    try:
        sys.exit(main(args))
    except INPUT_ERRORS as e:  # 입력 쪽 멈춤. 해시·경로는 detail 에만
        if isinstance(e, InputStop):
            msg = e.message
        elif isinstance(e, di.ReadError):
            msg = "입력 파일을 읽지 못했다(%s)" % e.problem
        else:
            msg = "입력 파일을 읽지 못했다"
        sys.exit(fail_out(args, EXIT_INPUT, msg, getattr(e, "detail", "") or str(e), getattr(e, "hint", None),
                          getattr(e, "code", None)))
    except OutputFail as e:  # 출력 파일 쓰기 실패
        sys.exit(fail_out(args, EXIT_ENV, e.message, e.detail))
    except Exception as e:  # 처리하지 못한 예외
        sys.exit(fail_out(args, EXIT_SKILL, "관문 검사가 끝나지 못했다", repr(e)))
