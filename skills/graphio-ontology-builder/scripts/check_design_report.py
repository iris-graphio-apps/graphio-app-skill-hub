#!/usr/bin/env python3
"""설계 리포트가 다음 단계로 가도 되는지 가리는 관문 검사.
규칙 번호(DOC·CQS 등)를 내지 않는다. 산출물 품질 지적이 아니라 다음 단계로 가도 되는지 가리는 관문이기 때문이다.

    python3 check_design_report.py <설계 리포트> --stage 설계 [--stop-file <멈춤 질문 파일>] [--json]
    python3 check_design_report.py <설계 리포트> --stage 검증뒤 --definition <정의 문서> [--json]

정의 문서만 보는 검사는 check_design_doc.py 가 맡는다. 이 스크립트는 그 검사를 넓히지 않는다.
읽는 설계 리포트(앞 차수 리포트·회차 사본 포함)의 문서 정보 표 스킬 판본이 재생성 경계(rule_catalog.REGENERATE_BEFORE)보다
앞이면 검사하지 않고 재생성 멈춤(종료 코드 2, OLD_OUTPUT_REGENERATE)으로 끝난다. 옛 형식을 읽는 분기는 두지 않는다.
종료 코드: 0 통과, 1 빠짐·어긋남(다음 단계로 가지 않음), 2 입력 쪽 멈춤(설계를 바꾸는 외부 수정 포함),
3 처리하지 못한 예외(구조 패턴 문서·관계 설정 가이드의 표가 어긋난 것 포함), 4 출력 쓰기 실패(파일·표준 출력).

관문은 --stage 로 고른다.

    설계     관문 1(⑥ 출력 앞). 문서 정보 표, 리포트 판 「설계 단계」, 2절 설계안 확인 「확인 대기」, 12절 정한 쪽,
             2절 건수와 뒤 절 줄 수, 입력 해시(입력 확인 값 묶음은 3절 입력 No.마다 '입력 No. 해시앞12자' 줄이고 문서 정보 표
             입력 행 경로를 같은 파일인 3절 행의 No.로 찾는다. 문서 정보 표 칸에는 해시 없음), 같은 폴더 <N-1>차 수정 계획서
             base.new_inputs 의 새 문서가 3절 같은 No. 행과 같은 파일인지, CQ 번호 참조,
             정의 문서가 아직 없음, 개인정보 패턴,
             같은 차수 회차 사본이 남은 채 ⑥에서 기다리던 판을 덮어쓰지 않았는지(진행 상태 파일이 마지막 회차 사본을 남긴
             ⑥ 큰 답 멈춤 질문 파일에서 기다리고 그 파일의 답 데이터를 아직 대조하지 않았으면, 그 사본 뒤에 사람이 답하기
             전 고친 판으로 본다).
             관계 설계 절 근거 칸에 원천 역할 문서가 오르지 않았는지.
             설계 원칙 관문(principle_gate)의 하위 검사: 6.1절 정의 근거, 7절 관계유형·뜻 근거, 6.4절 「속성과
             제약」 표, 7절 방향·방향 근거와 5.1절 응답 경로(거친 쪽으로 정한 방향, 화살표와 출발·도착 자리, 거치지 않는
             관계).
             위 검사와 5.4절 항목 분해표 검사는 출구 관문(stage_gate.py)의 검사 목록에서 `relations` 까지의 검사와 W-건수로
             부르고, 2절 '확인 대기'와 회차 사본, CQ 확인 값 쓰기만 이 관문이 따로 한다. --apply 가 낸 차수면 확인할 문제가
             있는데 「결정할 것」 승인 답을 반영한 계획 행이 없는 사람 관계(principle_gate.check_apply_approvals)도 막는다.
             4절 필수 CQ 기준 줄(사람이 정한 기준이면 필수 질문 차례 결과 줄도)이 하나이고 정한 표기인지. 1차는 늘,
             N차는 앞 차수 설계 리포트의 그 줄을 읽을 수 있을 때만 센다.
             4절 CQ 명세를 읽어 표 아래 CQ 확인 값 묶음(번호별 질문 원문 해시 앞 12자/값 뜻·단위 해시 앞
             12자/등급, HTML 주석)을 새로 쓴다. 원문 CQ 문서에서는 CQ 명세의 질문 원문 인용이 그 출처에 글자 그대로
             있는지와 CQ 명세 건수 줄을 대조하고 후보 물음(물음표로 끝나는 줄·질문 칸 머리글 표의 그 칸)을 세어 명세에 없는 물음 목록을
             낸다. 설계 리포트에서 이 묶음만 고쳐 쓰고 그 밖의 결과는 표준 출력으로만 낸다
    확인     관문 2(⑦ 진입 앞). 설계안 확인 결과, 2절 사유(사람 확인·사전 지시·수정 계획)와 12절 답이 온 길,
             2절 회차·건수와 회차 사본·12절 행, 입력 해시. --apply 가 낸 차수는 2절이 「수정 계획대로(수정 계획서 K차)」이고
             12절 이번 차수 행의 멈춤 칸이 「수정 계획(N차)」, 답이 온 길이 '수정 계획'이며 회차 사본이 없다. 그 2절 값이면
             설계 리포트 차수 N이 2 이상이고 K가 N-1인지, 같은 폴더에 수정 계획서 <이름>-온톨로지-수정-계획-K차.json 이
             있는지도 대조한다(<이름>은 설계 리포트 파일 이름 <이름>-온톨로지-설계-리포트[-N차].md 에서 얻는다).
             9.3절 가이드 위반 후보 행마다 12절 이번 차수 행의 대상에 '가이드:<요소 이름>'이 있는지 본다. 이 검사들은
             출구 관문(stage_gate.py) 검사 W-출구와 같은 함수다.
             지나면 ⑥ 동안만 두는 작업 폴더의 입력-사본/ 을 지우고 detail 「지운 입력 사본」에 그 경로를
             담는다(사람용 출력이면 지웠다는 한 줄을 더 낸다). 지우지 못하면 종료 코드 4다
    검증뒤   관문 4(검증 분석 앞). 리포트 판 「검증 뒤」, 남은 「정의 문서 작성 뒤 기재」·「확인 대기」와 제목·표 칸·※ 줄의 뼈대
             자리표시(결정 336)(주석·제목·굵은 줄 머리의 경계는 결정 345)와 「이 줄을 지운다」 뼈대 지시 줄(결정 357), 2절
             건수와 정의 문서
             규모 표, 정의 문서와의 이름 대조(설계 리포트 먼저 차례), 입력 해시, CQ 명세에서 다시 셈한 CQ 확인
             값(세 토막)과 CQ 명세 인용의 실재. CQ 문서 입력 해시가 다르면 GATE_CQ_HASH. 이름 대조는 관계 방향(출발·도착
             맞바꿈, 7절 방향 칸과 정의 문서 방향 칸)도 본다. --external 이 없으면 정의 문서 규모 표의 차수 행이 없거나 그
             차수가 설계 리포트 차수와 다를 때 어긋남이고, model_hint 에 규모 표를 --stats 표 그대로 붙이라는 안내를 더한다(결정 278).
             관계 설계 절 근거 칸에 원천 역할 문서가 오르지 않았는지.
             설계 원칙 관문(principle_gate.check_after_verify): 관문 1의 설계 원칙 검사와 정의 문서 속성 설명 [제약]
             구간. DSN-01·DSN-08 후보(principle_gate.principle_candidates)는 principle_candidates[] 에 내고 판정과 종료
             코드에 넣지 않는다.
             설계 차이는 design_diff[] 에 내기만 하고 수정 요청서에는 아무것도 쓰지 않는다. 바뀐 설계를 반영하려면
             --note 로 요청을 적어 계획을 세운다

대조 옵션
    --envelope <답 데이터>
             --stage 검증뒤 --findings 와 함께 준다. 받는 쪽이 검증 분석 결과에서 고른 지적의 답 데이터를 --findings 로
             받은 검증 분석 결과와 대조한다. stop 이 analyzed 가 아니거나, seq 가 그 문서 정보 표 차수와 다르거나,
             design_report_sha12 가 설계 리포트 해시와 다르거나, analysis_sha12 가 검증 분석 결과 해시와 다르거나,
             rows[].key 가 3절 지적 식별자에 없으면 「이전 화면의 답」으로 입력 쪽 멈춤(종료 코드 2, GATE_INPUT).
             key 를 적은 지적 행의 choice_id 가 '고침'이 아니어도 입력 쪽 멈춤(GATE_INPUT, 결정 272)
    --allow-input-change
             --stage 검증뒤 와 함께 준다(--note 차례 1). CQ 문서 밖 입력(참고 문서·스타일 가이드·서식 가이드)의 해시가
             입력 확인 값 묶음과 다르거나 그 파일이 없어도 멈추지 않고 changed_inputs[] 에 {label, path, written, now}로
             낸다(파일이 없으면 now 는 '없음'). CQ 문서 해시가 다르면 이 옵션과 상관없이 GATE_CQ_HASH 다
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
줄과 필수 질문 차례 결과 줄, 2절 옵션과 '옵션:원천 참고 범위' 항목도 센다. 승인된 재생성 차수에서 승인 요청으로 정한 옵션은
2절 값을 그 요청 값과 대조하고 그 항목을 막는다), 통과하면 accept[] 를 멈춤 표지·설계 리포트 차수·남은 항목·파일 종류로 채우고 칸에서
그린 글을 그 파일 text_md 에 넣고 표준 출력에 낸다. 채운 파일의 바이트가 이미 파일과 같으면 다시 쓰지 않는다(수정 시각도
그대로다). --answers <답 데이터> 를 더하면 답 데이터를 그 파일과 대조한다. 경계 멈춤(bd) 파일은 design_report.sha12 를 지금
설계 리포트와 견주지 않는다. 답 데이터의 stop·seq·design_report_sha12 는 그 파일 값과 견주고, 입력 파일 해시는 다른 멈춤처럼
다시 계산해 inputs_sha12 와 견준다. 기다리는 동안 리포트가 바뀌었으면 이어 가는 progress.py start 가 지금 리포트로 출구 관문을
다시 돌려 판정한다. 답 '나'
행이면 바꿀 입력(inputs[])을 3절·실행 폴더·입력 목록 파일과 대조하고(입력 목록 파일은 최상위 inputs 목록만 읽음), 지나면
input_delta.py 대응표 형식의 <이름>-입력대응-<stop>-<seq>.json 을 작업 폴더에 쓴다.
단계 멈춤(s1·s3·s4·s5·s6)이면 그 멈춤의 걸음(STOP_STEPS)이 같은 작업 폴더의 진행 상태 파일 <이름>-진행.json 에 열려 있는지도
세고, 열려 있지 않으면 어긋남 행에 부를 progress.py start 명령을 적는다. 진행 상태 파일이 걸음 도중에 끊긴 상태이고 이
멈춤(답 데이터를 받았으면 그 답)과 맞는 되돌림 지점이 있으면, 그 어긋남 행과 멈춤 질문 파일 설계 리포트 해시 어긋남 행(「할 일」
칸)에 start 대신 progress.py restore 명령을 적는다(18a 설계 문서 3.8절). 코드와 종료 코드는 같다. 되묻기 둘은 걸음을 세지 않는다.
걸음 열기 지점으로 되돌린 뒤 다시 보인 멈춤(경계 멈춤 밖)에 key 를 비운 「중단」만 온 답 데이터는(restore_point.reshown) 멈춤
질문 파일을 설계 리포트와 견주는 검사(설계 리포트 해시, 물을 항목, ① 기준 줄 등)를 하지 않고 칸 형, 열린 걸음, 답 데이터만
대조하며 멈춤 질문 파일을 다시 쓰지 않는다. 설계 리포트가 그 멈춤의 앞 답을 반영한 뒤라 견줄 수 없다(작업목록 33-5). --answers 없이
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
--answers 없이 지난 멈춤이 사람에게 묻는 멈춤(s1·s3~s6·unreadable)이고 진행 상태 파일에 끝나지 않은 걸음이 열려 있으면, 위
쓰기를 모두 마친 뒤 멈춤 되돌림 지점을 남긴다(restore_point.py 머리 설명, 18a 설계 문서 3.1절). 남기지 못하면 종료 코드 4다.
--answers 없이 지나 기다리는 멈춤을 적은 검사는 그 멈춤으로 호출이 끝나므로, 진행 상태 파일 옆에 다음 경계 멈춤 요청 파일
<이름>-경계멈춤-요청.json 이 있으면 위 쓰기를 모두 마친 뒤 지운다(progress.py 머리 설명, 18a 설계 문서 13.5절). 지우지 못해도
실패로 보지 않는다. 답 대조(--answers)는 호출을 끝내지 않으므로 지우지 않는다.
①·⑥ 요약은 목록을 건수로 접지 않고 줄 끝을 자르지 않는다. 항목을 모두 그리고 120칸(한글 2칸)이 넘는 줄만 빈칸
자리에서 나눈다. 실행 환경(입력 목록 파일 inputs.json 의 env)과 상관없이 같은 글이다. 줄이는 일은 스킬을 부르는 쪽이 한다.
--render-stage6 은 칸 형 표로 형만 세고(어긋나면 종료 코드 1) 멈춤 질문 파일로 출력을 다시 그린다. ①·⑥에서 큰 답을
묻는 파일은 설계 리포트에서 그린 요약을 앞에 붙인다. 요약에 옮기는 설계 리포트 칸의 스크립트 옵션 이름은 업무 말로
바꿔 그리고, 설계 리포트 파일 글자는 바꾸지 않는다.

--json 이면 표준 출력에 JSON 하나를 낸다. 칸은 code·stage·passed·missing·mismatches·design_diff·cq_changes·nature·
principle_candidates·changed_inputs·hop_limits·message_ko·model_hint·detail 이다. principle_candidates 와 changed_inputs 는
관문 4 밖에서는 빈 목록이다. hop_limits 는 관문 1·4에서 5.1절 CQ마다 {cq, hops, limit, origin, handling}(홉 수, 적용 상한,
상한 출처 'CQ 조건'·'옵션', 상한 처리 칸)이고, ⑧ CQ 통과 조건 검사는 홉 수를 세지 않고 관문 4의 이 목록을 쓴다. code 는 멈춤 목록(references/stop-catalog.md) 1장 표의 코드 이름이고 통과하면 null
이다. message_ko 는 사람용 문장이라 해시·옵션 이름을 넣지 않는다. 원문 예외와 종료 코드 숫자는 detail 에만 둔다.
"""
import argparse
import collections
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
import restore_point as rp  # 사람에게 묻는 멈춤을 적은 뒤 멈춤 되돌림 지점을 남긴다(18a 설계 문서 3.1절)
import stage_contract as sc  # 멈춤 표지는 단계 계약 표에서 읽는다
if __name__ == "__main__":  # stage_gate 가 이 스크립트를 다시 불러 예외 클래스가 둘이 되지 않게 한다
    sys.modules.setdefault("check_design_report", sys.modules[__name__])
    sc.stop_if_broken(sys.argv[1:])  # 아래 STOP_MARKS 가 불러올 때 단계 계약 표를 읽으므로 표가 깨졌으면 그 앞에서 종료 3
import stage_gate as sg  # 관문 1·2의 검사는 출구 관문 검사 목록에서 부른다
import principle_gate as gate  # 관문 1·4의 설계 원칙 관문. pg 는 progress 가 쓴다
import option_gate as og  # 단계 끝 멈춤(s3·s4·s5)의 물을 항목과 ⑥ 요약 목록

STAGES = ("설계", "확인", "검증뒤", "멈춤")
# 사람에게 보이는 검사 이름. dialog-output.md 1장 대응표의 업무 말(관문 → 단계 끝 검사, 멈춤 질문 파일 → 확인 질문)로 쓴다
# (작업목록 47-5-11). 문서가 부르는 관문 1·2·4 는 이 차례다
GATES = {"설계": "⑥ 설계안 확인 앞 단계 끝 검사", "확인": "⑦ 정의 문서 쓰기 앞 단계 끝 검사", "검증뒤": "검증 분석 앞 단계 끝 검사",
         "멈춤": "확인 질문 검사"}
NEXT = {"설계": "⑥ 출력을 내지 않는다", "확인": "⑦로 가지 않는다", "검증뒤": "검증 분석을 하지 않는다",
        "멈춤": "멈춤 질문을 내지 않는다"}

EXIT_PASS, EXIT_BLOCKED, EXIT_INPUT, EXIT_SKILL, EXIT_ENV = 0, 1, 2, 3, 4  # 4는 출력 쓰기 실패(파일·표준 출력)만, 10은 내지 않음
# 멈춤 JSON code. 멈춤 목록 1장 표의 코드 이름이다. 같은 종료 코드라도 어느 자리인지 이 이름으로 가른다
GATE_FAILED, GATE_CQ_HASH, DESIGN_FIRST_ORDER = "GATE_FAILED", "GATE_CQ_HASH", "DESIGN_FIRST_ORDER"
EXTERNAL_DESIGN_CHANGE = "EXTERNAL_DESIGN_CHANGE"   # 외부 설계 변경 2
OLD_OUTPUT_REGENERATE = "OLD_OUTPUT_REGENERATE"
REGENERATE_HINT = ("이 폴더의 산출물을 고쳐 맞추지 않는다. 새 작업 폴더에서 --create 로 생성부터 다시 한다(멈춤 목록 "
                   "OLD_OUTPUT_REGENERATE 행)")
STOP_CODE = {EXIT_INPUT: "GATE_INPUT", EXIT_SKILL: "SKILL_UNEXPECTED", EXIT_ENV: "OUTPUT_WRITE_FAILED"}
HINT = {EXIT_INPUT: "입력 문서나 경로를 확인한다. 생성 중에 입력이 바뀌었으면 ⑥ 답 '나'로 바뀐 문서를 받아 문서 종류마다 영향받는 "
                    "단계부터 다시 한다. 검증 분석 뒤에 바뀌었으면 '--note'로 입력 변경 요청을 적는다. 설계 리포트를 고쳐 입력에 "
                    "맞추지 않는다",
        EXIT_SKILL: "스크립트를 고치지 말고 사용자에게 알린다",
        EXIT_ENV: "작업 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 단계 끝 검사를 다시 수행한다"}

PENDING = dri.PENDING
PENDING_SECTIONS = ("10", "13")  # 이 표기를 절 전체에 허용. 6.1절은 대표 표시 칸만
CQ_BLOCK_MISSING = "4절 CQ 명세 표 아래 CQ 확인 값 묶음(⑥ 설계안 확인 앞 단계 끝 검사가 쓰는 HTML 주석)"
UNLISTED = "명세에 없는 물음"      # --json detail 칸. CQ 문서 후보 물음 가운데 4절 CQ 명세 질문 원문에 없는 것
HUMAN_DETAIL = "사람 관계 확인"    # --json detail 칸. ⑥ '사람 관계:' 항목의 질문 의도와 선택지 영향에 옮겨 적을 값(설계 문서 19 15.3절)
WAITING = "확인 대기"
STOP_HASH = "멈춤 질문 파일 설계 리포트 해시"
# 해시를 대조한 자리의 사람용 문장. 사람용 출력에는 해시 값을 싣지 않는다
HASH_TEXT = {STOP_HASH: "설계 리포트가 멈춤 질문 파일을 쓴 뒤 바뀌었다"}
SKELETON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "design-report-skeleton.md")
PLACEHOLDER = re.compile(r"`[^`\n]*<[^`>\n]+>[^`\n]*`")   # 뼈대 자리표시. 백틱 안 꺾쇠 글(design-report-format.md 「뼈대」)
PLACEHOLDER_FIX = ("자리표시는 채워서 바꾸고, ' / '로 이어 적은 값은 하나만 고르며, 해당 없음인 ※ 줄은 지운다"
                   "(references/design-report-format.md 「뼈대」)")
_SKELETON_MARKS = []
_SKELETON_TOLD = []
TOLD = "이 줄을 지운다"   # 뼈대 설명 글머리의 지시(결정 357)
TOLD_WHY = ("검증 뒤 판에 뼈대 지시 줄이 그대로 남았다. 줄 끝 괄호의 지시대로 그 줄을 채우거나 지운다"
            "(references/design-report-format.md 「뼈대」)")


def closed_comment_lines(lines):
    """닫힌 HTML 주석 묶음의 줄 번호 집합(결정 345). 주석 묶음은 <!-- 로 시작하는 줄부터 --> 가 든 줄까지이고, 그 안에서
    새 <!-- 줄이 오거나 문서가 끝나 닫히지 않은 묶음의 줄은 넣지 않는다."""
    hidden, block = set(), None
    for n, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("<!--"):
            block = [n]
        elif block is not None:
            block.append(n)
        else:
            continue
        if "-->" in s:
            hidden.update(block)
            block = None
    return hidden


def placeholder_spots(lines):
    """제목(처음 나오는 비지 않은 줄)·표 칸(| 로 시작하는 줄)·※ 줄(줄 머리의 굵게 표시를 뗀 뒤)의 백틱 안 꺾쇠 글
    [(줄 번호, 자리, 글)]. 닫힌 HTML 주석 묶음 안과 설명 글머리·본문 줄은 보지 않는다(결정 336·345). 뼈대 설명 글머리는 꺾쇠가
    든 백틱 글을 산출물에 그대로 남기기 때문이다."""
    hidden = closed_comment_lines(lines)
    title = next((n for n, line in enumerate(lines, 1) if line.strip()), None)
    out = []
    for n, line in enumerate(lines, 1):
        if n in hidden:
            continue
        s = re.sub(r"^(?:\*\*|__)\s*", "", line.strip())
        where = "제목" if n == title else "표 칸" if s.startswith("|") else "※ 줄" if s.startswith("※") else None
        if where:
            out += [(n, where, t) for t in PLACEHOLDER.findall(line)]
    return out


def skeleton_marks():
    """뼈대의 제목·표 칸·※ 줄에 있는 자리표시 글 집합(결정 336). 뼈대를 읽지 못하면 ReadError(종료 코드 2)."""
    if not _SKELETON_MARKS:
        _SKELETON_MARKS.append({t for _, _, t in placeholder_spots(di.read_text(SKELETON).splitlines())})
    return _SKELETON_MARKS[0]


def skeleton_told():
    """뼈대에서 - 로 시작하고 「이 줄을 지운다」가 든 설명 글머리(앞뒤 빈칸을 뗀 글) 집합(결정 357). 뼈대를 읽지 못하면
    ReadError(종료 코드 2)."""
    if not _SKELETON_TOLD:
        _SKELETON_TOLD.append({s for s in (line.strip() for line in di.read_text(SKELETON).splitlines())
                               if s.startswith("-") and TOLD in s})
    return _SKELETON_TOLD[0]


def told_spots(lines):
    """닫힌 HTML 주석 묶음 밖에서 앞뒤 빈칸을 뗀 글이 뼈대 지시 줄과 같은 줄 번호 목록(결정 357)."""
    told, hidden = skeleton_told(), closed_comment_lines(lines)
    return [n for n, line in enumerate(lines, 1) if n not in hidden and line.strip() in told]


class InputStop(Exception):
    """입력 쪽 멈춤(종료 코드 2). message 는 사람용 문장이고 해시·경로는 detail 에만 둔다.
    hint 를 주면 멈춤 JSON 의 model_hint 를 그 글자로 낸다."""

    def __init__(self, message, detail="", hint=None, code=None):
        super().__init__(message)
        self.message, self.detail, self.hint, self.code = message, detail, hint, code


class OutputFail(Exception):
    """출력 파일 쓰기 실패(종료 코드 4). 설계 리포트 CQ 확인 값, 멈춤 질문 파일 text_md, 진행 상태 파일, 회차 사본,
    바꿀 입력 대응표를 쓰다 실패할 때 난다."""

    def __init__(self, message, detail=""):
        super().__init__(message)
        self.message, self.detail = message, detail


INPUT_ERRORS = (InputStop, di.ReadError, af.PreviousError, json.JSONDecodeError)
Write = collections.namedtuple("Write", "kind path content")   # judge 가 정하고 apply_writes 가 하는 쓰기 한 건. kind 는 WRITERS 열쇠


class Result:
    """관문 한 번의 결과. missing 은 빠진 칸, mismatches 는 어긋난 자리, blocks 는 차례 위반 같은 멈춤이다.
    cq_changes 는 관문 4가 찾은 CQ 변경이고 이것만 있어도 막는다(CQ 문서의 질문 밖 줄만 바뀐 경우).
    external 은 검증만 모드 외부 수정 자리에서 설계 차이가 나와 검사하지 않고 멈춘 것(종료 코드 2)이다.
    principle_candidates 는 관문 4의 DSN-01·DSN-08 후보, changed_inputs 는 --allow-input-change 로 받은 CQ 밖 입력의
    해시 차이이고 둘 다 판정에 넣지 않는다. hop_limits 는 5.1절 CQ마다 홉 수·적용 상한·출처·상한 처리이고(결정 152)
    관문 1·4가 채우며 판정에 넣지 않는다."""

    def __init__(self, stage):
        self.stage = stage
        self.missing, self.mismatches, self.design_diff, self.cq_changes, self.nature = [], [], [], [], []
        self.principle_candidates, self.changed_inputs, self.hop_limits = [], [], []
        self.blocks, self.detail = [], {}
        self.external = False
        self.hints = []     # 어긋남 자리에 딸린 안내. 막힐 때 model_hint 끝에 붙인다
        self.next = NEXT[stage]     # 통과하기 전에 하지 않는 다음 단계. model_hint 첫 문장에 쓴다(결정 360)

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
        return GATE_FAILED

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
        if code == GATE_CQ_HASH:
            return "CQ 문서를 바꿨으면 '--note'로 계획에 올린 뒤 '--apply'로 반영한다"
        if code == DESIGN_FIRST_ORDER:
            return self.blocks[0]["할 일"]
        return " ".join(["'missing'·'mismatches'의 자리를 고친 뒤 같은 '--stage'로 다시 수행한다. 통과하기 전에는 %s."
                         % self.next] + self.hints)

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
                print("- 어긋남: %s: %s" % (m.get("자리") or m.get("대상 키"), m["까닭"]))
            elif "해시" in where:     # 해시 값은 사람용 줄에 싣지 않는다
                print("- 어긋남: %s%s" % (HASH_TEXT.get(where, "%s가 다르다" % where), ". %s" % m["할 일"] if m.get("할 일") else ""))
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
                        code=OLD_OUTPUT_REGENERATE, hint=REGENERATE_HINT)
    return rep


def report_stage(rep):
    """문서 정보 표 「리포트 판」 값. 행이 없으면 입력 쪽 멈춤."""
    if "리포트 판" not in rep.info:
        raise InputStop("설계 리포트 문서 정보 표에 리포트 판 행이 없다", detail=rep.path)
    return rep.info["리포트 판"]


# ── 관문 1: --stage 설계 ──────────────────────────────────────────────────────

DECIDED_BY = ("사람 수정", "사람", "추천(사람 확인 없음)")


def decided_head(row):  # 정한 쪽 칸에서 ' · ' 앞 글자
    return dri.clean(row.get("정한쪽", "")).split(" · ")[0].strip()


def no_human(row):
    return decided_head(row) == "추천(사람 확인 없음)"


# 2절 행 이름과 뒤 절. 절 항목은 절 번호 또는 (절, 행 거르기 함수)
COUNT_SECTIONS = (("개념", ("6.1",)), ("관계", ("7",)), ("확인 필요 사항", ("8",)),
                  ("제외 항목", ("9.1", "9.2")), ("입력 문서 간 불일치", ("11",)),
                  ("사람 확인 없음", (("12", no_human),)))


OLD_GRADE_ROW = "자료 등급"  # 0.5.0에서 지운 문서 정보 표 행. 옛 리포트에 남았으면 읽지 않고 알리기만 한다


def check_info_rows(rep, res):
    """문서 정보 표 행마다 값이 있는지. 옛 '자료 등급' 행은 읽지 않고 알리기만 한다."""
    if OLD_GRADE_ROW in rep.info:
        res.detail["알림"] = "옛 '자료 등급' 행은 읽지 않았다"
    for key, value in rep.info.items():
        if key == OLD_GRADE_ROW:
            continue
        if not value.strip():
            res.missing.append("문서 정보 표 '%s' 행" % key)


def check_report_stage(rep, res):
    res.expect("리포트 판", report_stage(rep), "설계 단계")


def check_waiting(rep, res):  # 관문 1에만. ⑥ 뒤에는 확인 결과가 적힌다
    res.expect("2절 설계안 확인", rep.summary_value("설계안 확인"), WAITING)


def check_decided_by(rep, res):
    """12절 이번 차수 행 가운데 '확인 대기'가 아닌 행의 정한 쪽이 정해진 값인지."""
    for no, row in this_round_rows(rep):
        if dri.clean(row.get("고른값", "")) == WAITING and not row.get("정한쪽", "").strip():
            continue
        if decided_head(row) not in DECIDED_BY:
            res.mismatch("12절 No.%s 정한 쪽" % no, row.get("정한쪽"), " / ".join(DECIDED_BY))


def check_pending_places(rep, res):
    """'정의 문서 작성 뒤 기재'가 10절, 13절, 6.1절 대표 표시 속성 칸 밖에 없는지."""
    rep.pending_outside(PENDING, PENDING_SECTIONS, allow=("6.1", "대표표시"), res=res)


def check_summary_counts(rep, res):
    """2절 건수 행이 뒤 절의 행 수와 같은지. 그 절이 '정의 문서 작성 뒤 기재'이면 세지 않는다."""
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
OUTSIDE_CQ = INPUT_ROWS[1:]  # --allow-input-change 가 멈추지 않고 changed_inputs[] 로 내는 입력 행
NO_FILE = "없음"  # changed_inputs[].now 에서 파일이 없는 입력. 입력 묶음 해시(fix_plan.py)와 같은 글자다
RESNAPSHOT = "'input_delta.py snapshot'을 다시 돌린다. 묶음은 손으로 고치지 않는다"


def check_new_inputs(rep, res):
    """관문 1. 같은 작업 폴더에 <N-1>차 수정 계획서가 있고 그 base.new_inputs 가 비어 있지 않으면, 그 No.마다 이 <N>차 설계
    리포트 3절 행이 같은 파일을 가리키는지 본다. new_inputs 는 새로 준 문서와 바꿀 입력 대응표로 교체한 No.를 함께 담는다. 행이
    없거나 다른 파일이면 빠짐이다(결정 254, 결정 기록 155·156번)."""
    n = rep.round_no()
    m = REPORT_NAME.match(dri.nfc(os.path.basename(rep.path)))
    if not m or n is None or n < 2:
        return
    plan = os.path.join(rep.folder, PLAN_FILE % (m.group(1), n - 1))
    if not os.path.isfile(plan):
        return
    try:
        with open(plan, encoding="utf-8") as f:
            base = json.load(f).get("base")
    except (OSError, ValueError, AttributeError) as e:
        res.missing.append("%d차 수정 계획서 base.new_inputs 대조(계획서를 읽지 못했다: %s)" % (n - 1, e))
        return
    new = base.get("new_inputs") if isinstance(base, dict) else None
    if not isinstance(new, dict):
        return
    rows = {str(no): raw for no, raw, _ in rep.input_rows()}
    for no, spelled in sorted(new.items(), key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else 0):
        want = os.path.join(os.path.dirname(plan), str(spelled)) if not os.path.isabs(str(spelled)) else str(spelled)
        if no not in rows:
            res.missing.append("설계 리포트 3절 입력 No.%s 행(%d차 수정 계획서 base.new_inputs 의 파일 %s). --apply 는 새로 준 문서와 "
                               "교체한 파일을 같은 No.로 3절에 적는다" % (no, n - 1, spelled))
        elif not same_file(rep.resolve(rows[no]), want):
            res.missing.append("설계 리포트 3절 입력 No.%s 행이 %d차 수정 계획서 base.new_inputs 의 파일(%s)과 같은 파일(지금 %s)"
                               % (no, n - 1, spelled, rows[no]))


def check_guide_rows(rep, res):
    """3절 '서식 가이드'·'스타일 가이드' 행의 경로가 스킬 폴더 둘 가운데 하나 안이면 그 역할의 기본 문서와 같은 파일인지 본다(결정 316).
    사람이 --style·--format 으로 스킬 폴더 안의 다른 문서를 일부러 준 경우도 막는다. 관문은 그 값이 사람이 준 것인지 모른다.
    스킬 폴더 안인지는 글자 앞부분이 아니라 파일 위 폴더를 뿌리까지 늘어놓고 same_file 로 견주어 가린다. 대소문자만 다른 경로도
    같은 폴더로 본다(결정 316 보강, 결정 기록 172번)."""
    for no, raw, role in rep.input_rows():
        want = dri.DEFAULT_GUIDES.get(role)
        if want is None:
            continue
        ups = [os.path.dirname(os.path.realpath(rep.resolve(raw)))]      # 파일의 위 폴더부터 파일 시스템 뿌리까지
        while os.path.dirname(ups[-1]) != ups[-1]:
            ups.append(os.path.dirname(ups[-1]))
        inside = any(same_file(up, d) for up in ups for d in (dri.BUILDER_DIR, dri.CONVERTER_DIR))
        if inside and not same_file(rep.resolve(raw), want):
            res.mismatches.append({"자리": "3절 No.%s '%s' 행" % (no, role),
                                   "까닭": "경로가 스킬 폴더 안의 다른 문서 '%s'를 가리킨다. 기본 %s는 '%s'다" % (raw, role, want)})


PATH_ROWS = INPUT_ROWS + ("정의 문서", "검증 리포트", "원천 대조 보고서")   # 문서 정보 표에서 경로를 적는 행


def check_path_basis(rep, res):
    """문서 정보 표 경로 행과 3절 입력 행의 상대 경로가 작업 폴더(설계 리포트가 있는 폴더) 기준으로 열리는지 본다. 작업 폴더
    기준으로는 없고 명령을 돌리는 폴더 기준으로만 있으면 어긋남이다. 그런 경로는 다른 폴더에서 부른 관문이 찾지 못한다(작업목록 44).
    아직 없는 파일(⑦ 앞의 정의 문서 등)은 가리지 못하므로 그 파일이 생긴 뒤의 관문부터 본다."""
    spots = [("문서 정보 표 '%s' 행" % label, p) for label in PATH_ROWS for p in rep.info_paths(label)]
    spots += [("설계 리포트 3절 입력 No.%s 행" % no, raw) for no, raw, _ in rep.input_rows()]
    for where, raw in spots:
        fixed = rep.cwd_only(raw)
        if fixed:
            res.mismatches.append({"자리": where, "까닭": "경로 '%s'는 작업 폴더(설계 리포트가 있는 폴더) 기준으로 열리지 않고 명령을 "
                                                        "돌린 폴더 기준으로만 열린다. 다른 폴더에서 부른 단계 끝 검사가 찾지 못하므로 작업 "
                                                        "폴더 기준 '%s'로 고쳐 적는다" % (raw, fixed)})


def same_file(a, b):
    """두 경로가 같은 파일인가. 둘 다 있으면 파일 시스템에 묻고, 아니면 심볼릭 링크를 푼 경로를 NFC 로 맞춰 견준다."""
    if os.path.exists(a) and os.path.exists(b):
        try:
            return os.path.samefile(a, b)
        except OSError:
            pass
    return dri.nfc(os.path.realpath(a)) == dri.nfc(os.path.realpath(b))


def check_input_hashes(rep, res, skip=(), allow=()):
    """입력 확인 값 묶음의 해시를 문서 정보 표 입력 행 경로마다 지금 파일과 대조한다. 다르면 입력 쪽 멈춤.
    묶음은 3절 입력 No.를 열쇠로 쓰고, 표 경로마다 같은 파일인 3절 행의 No. 값을 본다(결정 254). 옛 경로 묶음은 같은 파일인
    경로 값을 본다. 3절 입력 No.가 비었거나 1 이상 정수가 아니거나 겹치면 그 어긋남 하나만 세고 대조하지 않는다(결정 281).
    묶음이 없거나 옛 경로 줄과 No. 줄이 섞였거나, 표 경로에 맞는 3절 행이나 그 No. 줄이 없거나, 묶음에
    3절에 없는 No.가 있거나 3절 행이 표에 없으면 res 의 빠짐으로, 문서 정보 표 칸에 드러난 해시는 어긋남으로 센다.
    skip 에 든 행은 해시가 달라도 멈추지 않는다. allow 에 든 행은 해시가 다르거나 파일이 없어도 멈추지 않고, 그 입력을
    [{label, path, written, now}] 로 돌려준다(파일이 없으면 now 는 NO_FILE). 해시를 대조하기 앞에 경로의 기준을 본다
    (check_path_basis)."""
    changed = []
    for key, value in rep.info.items():
        if dri.HASH12.search(value):
            res.mismatches.append({"자리": "문서 정보 표 '%s' 행" % key,
                                   "까닭": "표 칸에 해시를 적지 않는다. 해시는 스크립트가 입력 확인 값 묶음에 쓴다"})
    check_path_basis(rep, res)
    check_guide_rows(rep, res)
    faults = rep.input_no_faults()
    if faults:      # 묶음 열쇠인 입력 No.를 믿을 수 없으므로 입력 변경·빠짐을 세지 않는다(결정 281)
        res.mismatches.append({"자리": "설계 리포트 3절 입력 표",
                               "까닭": "3절 입력 No.가 비었거나 1 이상 정수가 아니거나 겹친다(%s)" % dri.input_no_fault_text(faults)})
        return changed
    form = rep.input_block_form()
    if form == dri.MIXED_FORM:
        res.missing.append("입력 확인 값 묶음에 옛 경로 줄과 입력 No. 줄이 섞였다. %s" % RESNAPSHOT)
        return changed
    for stray in rep.stray_input_values(INPUT_ROWS):
        res.missing.append("문서 정보 표 입력 행의 경로(%s). 표의 경로나 3절을 바로잡는다. %s" % (stray, RESNAPSHOT))
    for label, path, written in rep.input_hashes(INPUT_ROWS):
        if written is None and form == dri.NO_FORM and rep.input_no_of(path) is None:
            res.missing.append("문서 정보 표 '%s' 행 경로(%s)에 맞는 설계 리포트 3절 행. 표의 경로나 3절을 바로잡는다" % (label, path))
            continue
        if written is None:
            res.missing.append("입력 확인 값 묶음의 입력 해시('%s' 행 경로: %s). %s" % (label, path, RESNAPSHOT))
            continue
        full = rep.resolve(path)
        now = sha12(full) if os.path.exists(full) else NO_FILE
        if now == written or (label in skip and now != NO_FILE):
            continue
        if label in allow:
            changed.append({"label": label, "path": path, "written": written, "now": now})
        elif now == NO_FILE:
            raise InputStop("입력 파일이 없다", detail=path)
        else:
            raise InputStop("입력 문서가 설계 리포트를 쓴 뒤 바뀌었다", detail="%s (%s → %s)" % (label, written, now))
    return changed


def skill_default_nos(rep):
    """3절에서 역할이 스타일 가이드나 서식 가이드이고 문서 칸이나 판정 근거가 '스킬 기본'인 행의 입력 No. 글자 집합(AI 결정 8).
    이 가이드는 입력이 아니라 스킬의 일부라 입력 해시 대조에서 뺀다."""
    return {str(no) for no, _, r in rep._input_table() if dri.clean(dri.pick(r, "역할")) in dri.DEFAULT_GUIDES
            and any(dri.clean(dri.pick(r, col)).startswith(dri.SKILL_DEFAULT) for col in ("문서", "판정 근거"))}


def skill_default_labels(rep):
    """문서 정보 표 가이드 행 가운데 경로가 모두 스킬 기본 가이드 3절 행을 가리키는 행 이름. 입력 해시를 견주지 않는다."""
    nos = skill_default_nos(rep)
    return tuple(label for label in dri.DEFAULT_GUIDES if rep.info_paths(label)
                 and all(rep.input_no_of(p) in nos for p in rep.info_paths(label)))


def kept_inputs(rep):
    """입력 확인 값 묶음 {열쇠: 해시 앞 12자}에서 스킬 기본 가이드 행을 뺀 것. 열쇠는 입력 No.이고 옛 묶음은 경로다. 묶음이
    없거나 옛 경로 줄과 No. 줄이 섞였으면 빈 사전이다."""
    form, nos = rep.input_block_form(), skill_default_nos(rep)
    if form not in (dri.NO_FORM, dri.PATH_FORM):
        return {}
    return {k: v for k, v in rep.input_values().items() if (k if form == dri.NO_FORM else rep.input_no_of(k)) not in nos}


def input_changes(rep, kept):
    """kept({입력 No. 또는 경로: 해시 앞 12자})마다 지금 파일 해시가 다른 입력을 '<열쇠>(<경로>): <적힌 값> → <지금 값>' 글로 모은다.
    입력 No.가 3절에 없으면 견주지 않는다(R-입력해시가 센다). 파일이 없으면 지금 값은 NO_FILE 이다."""
    files, out = rep.input_files(), []
    for key, written in kept.items():
        path = files.get(str(key)) if str(key).isdigit() else rep.resolve(key)
        if path is None:
            continue
        now = sha12(path) if os.path.exists(path) else NO_FILE
        if now != written:
            out.append("입력 No.%s(%s): %s → %s" % (key, path, written, now) if str(key).isdigit()
                       else "%s: %s → %s" % (key, written, now))
    return out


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


# 후보 물음으로 읽는 표의 질문 칸 머리글. 공백을 빼고 대소문자를 가리지 않고 견준다(결정 176)
QUESTION_HEADS = ("질문", "질문 원문", "검증질문", "검증 질문", "역량 질문", "CQ 질문", "물음", "Question", "Competency Question")
QUESTION_HEAD_KEYS = {re.sub(r"\s+", "", h).lower() for h in QUESTION_HEADS}


def candidate_questions(lines):
    """CQ 문서의 후보 물음 [(줄 번호(1부터), 글)]. 표 밖에서 물음표로 끝나는 줄과, 머리글이 QUESTION_HEADS 에 든 표의 그 칸
    글을 모양으로만 센다(결정 176). 질문 칸이 없는 표(조건 표 등)의 행은 세지 않는다. CQ 를 해석하지 않으므로 물음표 없이
    표 밖에 쓴 물음은 잡지 못한다."""
    out, cols = [], None    # cols: 지금 표의 질문 칸 자리 목록. 표 밖이면 None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s.startswith("|"):
            cols = None
            if s.endswith(QUESTION_END):
                out.append((i + 1, s))
            continue
        cells = af.split_row(s)
        if all(dri.SEPARATOR.fullmatch(c or "-") for c in cells):
            continue
        if cols is None:    # 표의 첫 줄은 머리
            cols = [k for k, c in enumerate(cells) if re.sub(r"\s+", "", dri.clean(c)).lower() in QUESTION_HEAD_KEYS]
            continue
        for k in cols:
            text = dri.clean(cells[k]) if k < len(cells) else ""
            if text and not dri.is_none(text) and not cq_numbers_only(text):
                out.append((i + 1, text))
    return out


CQ_REF = re.compile(r"(?:CQ|Q)\s*-?\s*\d+(?:\s*[%s-]\s*(?:(?:CQ|Q)\s*-?\s*)?\d+)?" % dri.WAVES, re.I)
CQ_REF_GAP = re.compile(r"[\s%s,，、;/%s-]*" % (dri.MIDDOTS, dri.WAVES))     # 구분 글자 표는 dri 하나(결정 270)


def cq_numbers_only(text):
    """칸 글이 CQ 번호와 구분 글자뿐인가(결정 210). 'CQ-09 · CQ-22' 같은 칸은 물음이 아니라 다른 물음을 가리키는 목록이다."""
    return bool(CQ_REF.search(text)) and CQ_REF_GAP.fullmatch(CQ_REF.sub("", text)) is not None


QUESTION_EXTRA = re.compile(r"[(（\[][^()（）\[\]]*[)）\]]")     # 물음 글 앞뒤에 붙은 괄호 덧붙임((필수) 등)
QUESTION_WORD = re.compile(r"[가-힣A-Za-z]")


def same_question(cand, quote):
    """CQ 문서 후보 물음 글(cand)이 4절 질문 원문(quote, squeeze 한 글자)과 같은 물음인가(결정 214 가). cand 가 quote 를 품고,
    quote 를 뗀 나머지가 목록 표지·CQ 번호·괄호 덧붙임·문장 부호뿐이어야 한다(남은 글자 셋 이하). 한 토막(quote 를 품지 않은
    글)이나 다른 물음을 이어 붙인 겹물음은 같은 물음이 아니다."""
    c = squeeze(cand).replace("**", "").replace("__", "")
    if not quote or quote not in c:
        return False
    rest = CQ_REF.sub("", QUESTION_EXTRA.sub("", c.replace(quote, "", 1)))
    return len(QUESTION_WORD.findall(rest)) <= 3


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
            if not any(same_question(text, q) for q in quotes):   # 한 토막·겹물음은 명세에 없는 물음이다(결정 214 가)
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


UNLISTED_KEY = "물음:%s %d줄"     # ① 명세에 없는 물음 개별 확인 항목의 열쇠(결정 192)
UNLISTED_HEAD = "물음:"
UNLISTED_EXACT = re.compile(r"^물음:(\S(?:.*\S)?) ([1-9]\d*)줄$")   # 수정 요청서와 12절이 받는 열쇠 글자(결정 264)
# 명세에 없는 물음 열쇠로 가리는 모양. 파일 이름 뒤 줄 번호 토막 '<n>줄'·'<n> 줄'·'제<n>줄'·'<n>행'을 넓게 가리고, 받는 글자는
# UNLISTED_EXACT 하나다(결정 266·289 (나))
UNLISTED_PLACE = re.compile(r"^(\S(?:.*\S)?)\s+(?:제\s*)?\d+\s*(?:줄|행)$")
ADDED = "명세에 더함"
ADDED_NOTE = re.compile(r"^명세에 더함\(12절 No\.\s*([1-9]\d*)\)$")    # 4절 더한 행의 비고(결정 211·264)
LOG_NO = re.compile(r"12절\s*No\.\s*([1-9]\d*)")                     # 9.1절 제외 행 근거 칸의 12절 번호(결정 264)
LOG_FIX = "12절은 손으로 고치지 않는다. 수정 요청서의 그 요청을 고친 뒤 fix_plan.py log 를 다시 돌린다"


def unlisted_keys(rep):
    """① 큰 답 파일에 둘 명세에 없는 물음 개별 확인 항목의 열쇠 목록. 열쇠는 '물음:<CQ 문서 파일 이름> <줄 번호>줄'이다."""
    return [UNLISTED_KEY % (q["문서"], q["줄"]) for q in stage1_unlisted(rep)]


def request_rows(rep):
    """설계 리포트와 같은 차수의 수정 요청서 requests 를 {요청 ID: 행}으로 돌려준다(결정 333). 요청서가 없거나 읽지 못하거나
    모양이 다르면 빈 사전이다. 그러면 ①은 앞 회차 답을 이어 받지 않고 지금처럼 묻는다."""
    m = og.REPORT_STEM.match(dri.nfc(os.path.basename(rep.path)))
    if m is None:
        return {}
    path = os.path.join(rep.folder, "%s-온톨로지-수정-요청-%d차.json" % (m.group(1), rep.round_no() or 1))
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError):
        return {}
    rows = doc.get("requests") if isinstance(doc, dict) else None
    return ({r["id"]: r for r in rows if isinstance(r, dict) and isinstance(r.get("id"), int)}
            if isinstance(rows, list) else {})


def unlisted_history(rep):
    """12절 명세에 없는 물음 행을 12절 차례로 [(No., 열쇠, 고른 값, 적용 상태)]. 닫힌 값이 어긋난 행은 뺀다(결정 333)."""
    rows, _ = unlisted_log_rows(rep, Result("멈춤"))
    return [(str(no), dri.stop_key(og.cell_pieces(dri.pick(row, "대상"))[0]), rows[str(no)][0], rows[str(no)][1])
            for no, row in rep.rows("12") if str(no) in rows]


def answered_unlisted(rep):
    """① 다시 멈춤에서 앞 회차 답이 있는 명세에 없는 물음 {열쇠: (12절 No., 고른 값)}(결정 333). 같은 열쇠는 12절 뒤 행이
    앞선다. 그 행이 '적용'이고, 같은 ID 의 요청이 멈춤 s1·같은 열쇠이며, 요청의 cq_sha12 가 지금 그 CQ 문서 해시와 같을 때만 든다."""
    reqs = request_rows(rep)
    now = {dri.nfc(os.path.basename(p)): dri.sha12_file(rep.resolve(p)) for p in rep.info_paths("CQ 문서")
           if os.path.isfile(rep.resolve(p))}
    out = {}
    for no, key, chosen, state in unlisted_history(rep):
        r, m = reqs.get(int(no)) or {}, UNLISTED_EXACT.match(key)
        if (state == og.APPLIED_STATE and m is not None and isinstance(r.get("stop"), dict) and r["stop"].get("stop") == "s1"
                and dri.stop_key(r.get("target_key")) == key and r.get("cq_sha12") is not None
                and r.get("cq_sha12") == now.get(dri.nfc(m.group(1)))):
            out[key] = (no, chosen)
        else:
            out.pop(key, None)
    return out


def superseded_rows(rep):
    """같은 열쇠의 12절 뒤 행에 밀린 명세에 없는 물음 행 {No.: 뒤 행 No.}(결정 333)."""
    history = unlisted_history(rep)
    last = {key: no for no, key, _, _ in history}
    return {no: last[key] for no, key, _, _ in history if last[key] != no}


def unlisted_target(key):
    """명세에 없는 물음 열쇠로 볼 글인가(결정 264). 결정 266 맞춤(dri.read_key) 뒤 머리말이 '물음'이거나, 쌍점 뒤(쌍점이
    없으면 글 전체)가 '<파일 이름> <줄 번호 토막>' 모양이면 참이다. 줄 번호 토막은 '<n>줄'·'<n> 줄'·'제<n>줄'·'<n>행'이다
    (결정 289 (나)). 수정 요청서 검사, 12절에 그릴 요청 가림, 관문 1·2가 함께 쓴다."""
    text = unicodedata.normalize("NFKC", "" if key is None else str(key)).strip()
    got = dri.read_key(text)
    if got is not None and got[0] == "물음":
        return True
    _, colon, rest = text.partition(":")
    return UNLISTED_PLACE.match((rest if colon else text).strip()) is not None


HOP_EXACT = re.compile(r"^홉 수:(\S+)$")     # ① 홉 수 요청과 12절 행이 받는 대상 글자(결정 275)


def hop_target(key):
    """① 홉 수 항목 열쇠로 볼 글인가(결정 275). NFKC 로 맞추고 쌍점 앞 머리말에서 빈칸을 빼면 '홉수'인 글이다. 수정 요청서
    검사, 12절에 그릴 요청 가림, 관문 1·2가 함께 쓴다."""
    head, colon, _ = unicodedata.normalize("NFKC", "" if key is None else str(key)).strip().partition(":")
    return bool(colon) and re.sub(r"\s+", "", head) == "홉수"


def hop_exact(piece):
    """'홉 수:<CQ 번호>' 글자 그대로이고 CQ 번호가 4절과 같은 읽기로 그대로인가."""
    m = HOP_EXACT.match(piece or "")
    return m is not None and dri.cq_number(m.group(1)) == m.group(1)


def unlisted_log_rows(rep, res):
    """관문 1·2. 12절에서 멈춤이 ① 이름이거나 대상 조각 하나가 명세에 없는 물음 열쇠인 행을 고른다(결정 264). 멈춤·대상(한
    조각, 글자 그대로)·고른 값(og.UNLISTED_ANSWERS)·적용 상태(og.APPLIED_STATES) 가운데 어긋난 것이 있으면 그 행을 어긋남으로
    res 에 더하고 뺀다. 맞는 행은 {No.: (고른 값, 적용 상태, 근거 칸 「」 안 물음 글 또는 None)}으로 돌려준다. ① 행은 대상
    머리말로 나눠 '홉 수:' 행은 결정 275의 닫힌 값(고른 값 og.HOP_PICK_ANSWERS)으로 대조하고 돌려주지 않으며, 둘 다 아닌 ①
    행도 어긋남이다."""
    out, bad = {}, set()
    for no, row in rep.rows("12"):
        stop, target = dri.clean(dri.pick(row, "멈춤")), dri.clean(dri.pick(row, "대상"))
        pieces = og.cell_pieces(dri.pick(row, "대상"))
        hop = any(hop_target(p) for p in pieces)
        if stop != og.UNLISTED_STOP and not hop and not any(unlisted_target(p) for p in pieces):
            continue
        chosen, state = dri.clean(dri.pick(row, "고른 값")), dri.clean(dri.pick(row, "적용 상태"))
        kind, answers = ("① 홉 수 행", og.HOP_PICK_ANSWERS) if hop else ("명세에 없는 물음 행", og.UNLISTED_ANSWERS)
        wrong = []
        if stop != og.UNLISTED_STOP:
            wrong.append("멈춤 칸이 ① 멈춤 이름이 아니다(적힌 값 '%s', 맞는 값 '%s')" % (stop, og.UNLISTED_STOP))
        if hop and not (len(pieces) == 1 and hop_exact(pieces[0])):
            wrong.append("대상이 '홉 수:<CQ 번호>' 한 조각이 아니다(적힌 값 '%s')" % target)
        elif not hop and not (len(pieces) == 1 and UNLISTED_EXACT.match(pieces[0])):
            wrong.append("대상이 '물음:<CQ 문서 파일 이름> <줄 번호>줄'이나 '홉 수:<CQ 번호>' 한 조각이 아니다(적힌 값 '%s')" % target)
        if chosen not in answers:
            wrong.append("고른 값이 %s 가운데 하나가 아니다(적힌 값 '%s')" % (og._quoted(answers), chosen))
        if state not in og.APPLIED_STATES:
            wrong.append("적용 상태가 %s 가운데 하나가 아니다(적힌 값 '%s')" % (og._quoted(og.APPLIED_STATES), state))
        if wrong:
            bad.add(str(no))
            res.mismatches.append({"자리": "12절 No.%s" % no, "까닭": "%s의 %s. %s" % (kind, ". ".join(wrong), LOG_FIX)})
            continue
        if hop:
            continue
        found = re.search(r"「(.+?)」", dri.pick(row, "근거"))
        out[str(no)] = (chosen, state, found.group(1) if found and squeeze(found.group(1)) else None)
    return out, bad


def quote_missing(no, chosen):
    return {"자리": "12절 No.%s 근거" % no, "까닭": "고른 값이 '%s'인 행의 근거 칸에 물음 글 「…」이 없다. "
                                                   "보인 근거를 '<CQ 문서> <n>줄 「<물음 글>」'로 적는다" % chosen}


def check_unlisted_rows(rep, res):
    """관문 1·2(결정 192·211·246·264). 12절 명세에 없는 물음 행(unlisted_log_rows)과 4절 비고 '명세에 더함(12절 No.<n>)',
    9.1절 '이번 범위에서 제외된 CQ' 행 근거 칸의 '12절 No.<n>'을 양쪽으로 대조한다. 적용 상태가 '적용'인 '명세에 더함'·'이번
    범위에서 제외된 CQ' 행은 그 번호를 가리키는 4절 행이나 9.1절 행이 정확히 하나 있고 그 질문 원문이나 항목이 근거 칸 물음
    글과 같은 물음이어야 한다. 거꾸로 4절 비고와 9.1절 행이 가리키는 번호는 맞는 행이고 '적용'이며 고른 값이 그 자리의 값이거나
    '직접 입력'이어야 한다. 9.1절 제외 사유 글자와 근거 칸 번호 하나도 본다. 같은 열쇠의 12절 행이 여럿이면 뒤 행만 짝짓고,
    앞 행을 가리키는 4절·9.1절 행은 어긋남이다(결정 333)."""
    rows, bad = unlisted_log_rows(rep, res)
    later = superseded_rows(rep)
    try:
        spec = [(s.no, squeeze(s.text), s.note) for s in dri.read_cq_spec(rep)]
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        spec = None     # 4절 표는 check_cq_spec 이 빠짐으로 센다
    added, excluded = {}, {}
    for cq, text, note in spec or ():
        m = ADDED_NOTE.match(note)
        if m:
            added.setdefault(m.group(1), []).append(("4절 %s" % cq, text))
    items = []
    for no91, r in dri.excluded_cq_rows(rep):
        where, reason, item = "9.1절 No.%s" % no91, dri.clean(dri.pick(r, "제외 사유")), squeeze(dri.pick(r, "항목"))
        items.append(item)
        if reason != dri.EXCLUDED_CQ_REASON:
            res.mismatches.append({"자리": where + " 제외 사유", "까닭": "제외 사유는 '%s' 글자 그대로 적는다(적힌 값 '%s')"
                                                                     % (dri.EXCLUDED_CQ_REASON, reason)})
        nums = LOG_NO.findall(dri.pick(r, "근거"))
        if len(nums) != 1:
            res.mismatches.append({"자리": where + " 근거", "까닭": "근거 칸에 그 답이 그려진 12절 번호 '12절 No.<번호>'를 하나 "
                                                                 "적는다(적힌 번호 %d개)" % len(nums)})
            continue
        excluded.setdefault(nums[0], []).append((where, item))
    for value, table, place, same, how in (
            (ADDED, added, "4절", lambda q, t: same_question(q, t),
             "그 물음을 CQ 명세 행으로 더하고 건수 줄의 n을 고치며 비고에 '명세에 더함(12절 No.%s)'을 적는다"),
            (dri.EXCLUDED_CQ, excluded, "9.1절", lambda q, t: same_question(q, t) or same_question(t, q),
             "9.1절에 항목 칸은 그 질문 원문, 제외 사유 칸은 '" + dri.EXCLUDED_CQ_REASON + "', 근거 칸은 CQ 문서 절과 '12절 No.%s'인 행을 더한다")):
        if value == ADDED and spec is None:
            continue
        everyone = [t for t in (items if value != ADDED else [t for _, t, _ in spec]) if t]
        for no, (chosen, state, quote) in rows.items():
            if chosen != value or state != og.APPLIED_STATE or no in later:
                continue
            if quote is None:
                res.mismatches.append(quote_missing(no, value))
                continue
            got = table.get(no, [])
            if not got:
                hint = ("%s의 같은 물음 행 비고(근거 칸)에 이 행 번호를 '12절 No.%s' 형식으로 적는다" % (place, no)
                        if any(same(squeeze(quote), t) for t in everyone) else how % no)
                res.mismatches.append({"자리": "12절 No.%s" % no, "까닭": "고른 값이 '%s'인 물음(「%s」)을 가리키는 %s 행이 없다. %s"
                                                                       % (value, quote, place, hint)})
            elif len(got) == 1 and not same(squeeze(quote), got[0][1]):
                res.mismatches.append({"자리": got[0][0], "까닭": "12절 No.%s 행을 가리키는데 그 행의 물음 글(「%s」)과 같은 "
                                                                  "물음이 아니다" % (no, quote)})
        for no, owners in sorted(table.items(), key=lambda kv: int(kv[0])):
            if no in bad:
                continue
            row = rows.get(no)
            why = ("12절 No.%s 행을 가리키는 %s 행이 %d개다. 한 번호는 한 행만 가리킨다" % (no, place, len(owners)) if len(owners) > 1 else
                   "가리키는 12절 No.%s 행은 같은 물음에 뒤에 다시 답한 No.%s 행에 밀린 앞 답이다. 뒤 행 번호를 적는다" % (no, later[no])
                   if no in later else
                   "가리키는 12절 No.%s 행은 명세에 없는 물음 행이 아니다" % no if row is None else
                   "가리키는 12절 No.%s 행의 적용 상태가 '적용'과 다르다(적힌 값 '%s')" % (no, row[1])
                   if row[1] != og.APPLIED_STATE else
                   "가리키는 12절 No.%s 행의 고른 값이 이 자리의 값('%s')이나 '직접 입력'과 다르다(적힌 값 '%s')" % (no, value, row[0])
                   if row[0] not in (value, og.DIRECT.chosen) else None)
            if why:
                res.mismatches.append({"자리": ", ".join(w for w, _ in owners), "까닭": why})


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


def has_cq_spec(rep):
    """4절 CQ 명세 표와 읽는 칸이 있는가. 세지 않는다(check_cq_spec 이 센다)."""
    try:
        dri.read_cq_spec(rep)
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return False
    return True


def check_cq_refs(rep, res, sections=("6.1", "7")):
    known = dri.spec_numbers(rep)
    for sec in sections:
        for no, cq in rep.cited_cqs(sec, "근거cq"):
            if cq not in known:
                res.mismatch("%s절 No.%s 근거 CQ" % (sec, no), cq, "4절 CQ 명세에 있는 CQ 번호")


def check_row_numbers(rep, res, *sections):
    """출구 관문. sections 절 표의 No. 칸이 행 차례대로 1부터 빈 번호 없이 이어지는지 본다. 다른 절이 「5.4절 No.51」처럼 이 번호로
    행을 가리키고, 번호가 비면 읽는 사람이 빠진 행이 있는 것으로 본다(작업목록 47-5-7). 표가 없는 절은 보지 않는다."""
    for sec in sections:
        rows = [dri.clean(r.get("no.", "")) for _, r in rep.rows(sec)]
        wrong = [k for k, no in enumerate(rows, 1) if no != str(k)]
        if wrong:
            first = wrong[0]
            res.mismatches.append({"자리": "%s절 표의 No. 칸" % sec,
                                   "까닭": "행 %d건의 번호가 1부터 빈 번호 없이 이어지지 않는다. 처음 어긋난 %d번째 행은 No.%s인데 "
                                           "No.%d이어야 한다. 그 행부터 표 차례대로 번호를 다시 매기고, 이 리포트에서 옛 번호로 그 행을 "
                                           "가리킨 글도 새 번호로 고친다" % (len(rows), first, rows[first - 1] or "(빈칸)", first)})


def check_join_sources(rep, res):
    """관문 1·4. 3절에서 원천 역할(원천(참고)·정형 원천·비정형 원천) 하나만 맡은 문서를 7절 관계 행의 연결 근거 칸이
    가리키면 어긋남이다. 겸한 역할이 있는 문서는 설계 재료로 쓸 수 있어 보지 않는다. 가리키는지는 파일 이름이나 확장자를 뗀
    이름의 원천 위치로 본다(option_gate.source_mentioned, 결정 189). 다만 원천 참고 범위가 원천을 읽는 값(값 표 reads_source,
    3·4)이고 6.5절 그 관계의 연결 키 행 판정이 '있음'이며 연결 근거에 적은 원천 위치가 '<원천 문서 이름> <테이블 또는 문서
    종류 이름> <n>줄'로 읽히면 원천 연결 키를 고른 근거로 받는다(결정 180)."""
    view = idl.DeltaReport(rep.path, rep.lines, rep.info, rep.heads, rep.text)
    sources = sorted({dri.nfc(os.path.basename(item.path)) for _, item in view.inputs() if item.role in idl.SOURCE_ROLES})
    try:
        reads = og.opt.SOURCE_USE[og.opt.read_options(rep).source_use].reads_source
    except og.opt.OptionRowError:
        reads = False       # 2절 행은 관문 1이 센다
    keys = {name: dri.clean(dri.pick(r, "원천 판정")) for _, r, kind, name in og.record_rows(rep) if kind == "연결 키"}
    for _, row in rep.rows("7"):
        basis = dri.nfc(dri.clean(dri.pick(row, "연결 근거")).replace("`", ""))
        if not og.source_mentioned(basis, sources):
            continue
        rel = dri.clean(row.get("관계", ""))
        if reads and keys.get("%s의 연결 키" % rel) == "있음" and source_place_in(basis, og.source_documents(rep)):
            continue
        res.mismatches.append({"자리": "7절 %s 근거 칸" % rel,
                               "까닭": "원천 역할 문서를 연결 근거로 썼다. 원천 참고 범위 3·4에서 원천 연결 키를 고른 관계만 "
                                       "6.5절 연결 키 행 판정이 '있음'일 때 '<원천 문서 이름> <테이블 또는 문서 종류 이름> "
                                       "<n>줄'로 적을 수 있다"})


def source_place_in(text, names):
    """글 안에 원천 문서 이름으로 시작해 '<n>줄'로 끝나는 원천 위치가 있는가(option_gate.place_fault, 결정 167·180)."""
    for name in names:
        for spelled in (name, os.path.splitext(name)[0]):
            at = text.find(spelled) if spelled else -1
            while at >= 0:
                m = re.match(r".+?\d+줄", text[at:])
                if m and og.place_fault(m.group(0), names) is None:
                    return True
                at = text.find(spelled, at + 1)
    return False


def this_round_rows(rep):
    """12절에서 이번 차수에 더한 행만 고른다. 앞 차수 행으로 관문 1·2를 통과시키지 않는다."""
    rows = rep.rows("12")
    prev_path = dri.prev_report_path(rep)
    if not prev_path:
        return rows
    prev = read_report(prev_path, "앞 차수 설계 리포트를")  # 읽지 못하면 InputStop, 종료 코드 2
    old = {no for no, _ in prev.rows("12")}
    return [(no, row) for no, row in rows if no not in old]


def check_definition_absent(rep, res):
    own = rep.info_path("정의 문서")
    if not own:
        res.missing.append("문서 정보 표 '정의 문서' 행의 경로")
        return
    prev_path = dri.prev_report_path(rep)
    if prev_path and own == read_report(prev_path, "앞 차수 설계 리포트를").info_path("정의 문서"):
        res.mismatches.append({"자리": "문서 정보 표 '정의 문서' 행", "까닭": "정의 문서 행을 이번 차수 경로로 갱신하지 않았다"})
        return
    path = rep.resolve(own)
    if os.path.exists(path):
        res.mismatches.append({"자리": "문서 정보 표 '정의 문서' 행", "경로": path,
                               "까닭": "정의 문서가 설계안 확인보다 먼저 생겼다"})


def copy_round(path):  # 회차 사본 이름 -r<n> 의 n
    m = re.search(r"-r(\d+)\.md$", dri.nfc(os.path.basename(path)))
    return int(m.group(1)) if m else 0


def six_row(row):
    """12절 행이 ⑥ 답 행인가(결정 205·269). 정한 쪽이 '일괄'로 끝나지 않는 '사람 수정' 행은 멈춤 「⑥(N차)」, 그 밖의 행(일괄
    승인 포함)은 「설계안 확인」이다. 짝은 수정 계획서 요청 검사와 같은 og.six_round_label 이 정한다(결정 288)."""
    stop = dri.clean(row.get("멈춤", ""))
    return bool(SIX_ROUND.match(stop)) if og.six_round_label(row.get("정한쪽")) else stop == "설계안 확인"


def answer_rows(rep):
    """12절에서 ⑥ 답을 적은 행의 No. 집합. 멈춤과 정한 쪽이 ⑥ 답 행의 짝(six_row)이거나 대상이 입력 문서인 행이다."""
    return {str(no) for no, row in rep.rows("12")
            if six_row(row) or dri.clean(dri.pick(row, "대상")).startswith("입력 문서")}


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
STOP_MARKS = sc.load().stop_marks
STAGE_END = tuple(og.STAGE_STOPS)  # ③·④·⑤ 끝 멈춤. 큰 답 파일 없이 개별 확인 항목 파일만 쓴다(결정 147)
ASK_BACK = ("overwrite", "unreadable")  # 고르는 되묻기 둘. 큰 답이 없어 개별 확인 항목 파일만 쓴다(결정 276)
ACCEPT_WORDS = ("가", "나", "다", "질문", "처음부터", "중단", "남은 항목 추천대로")
REST = "남은 항목 추천대로"   # 옛 낱말 「남은 항목 기본값대로」는 받지 않는다(작업목록 33-19, 사용자 결정 2026-12-14)
REST_KEEP = "추천대로 정하지 않고 다시 물을 항목"   # rest_held 가 고른 항목(사람 관계, 원천 확인 잃음, 추천 하나로 못 정함)
REST_PICKED = "추천으로 정할 항목"   # 「남은 항목 추천대로」로 추천을 쓰는 항목과 그 추천(결정 311). 정한 쪽은 '추천(사람 확인 없음)'
REST_ALL_RECHECK = "남은 항목이 모두 한 건씩 다시 묻는 항목이라"   # 단계 끝에서 REST 를 받지 않는 까닭(all_recheck, 작업목록 33-12)
# 멈춤마다 받을 수 있는 답(references/design-report-review.md 3.3 「받을 수 있는 답 표」). 열쇠는 stop 갈래, 값은 큰 답 파일의
# 낱말 차례다. 개별 확인 항목 파일은 같은 열쇠의 낱말에서 '가'를 빼고, remaining[] 이 있으면 끝에 REST 를 둔다. 설계 리포트
# 차수와 상관없이 같다(--apply 는 ⑥을 열지 않으므로 ⑥은 늘 생성 중 ⑥이다)
ACCEPT_TABLE = {"s1": ("가", "나", "다", "질문", "중단"),
                "s6": ("가", "나", "다", "질문", "처음부터", "중단"),
                "단계 끝": ("질문", "처음부터", "중단"),
                "되묻기": ("질문", "중단"),
                "bd": ("가", "중단")}
BOUNDARY = "bd"   # 경계 멈춤. progress.py start 가 쓰고 물을 항목이 없다(18 설계 문서 5.4절)
# 답 대조가 입력 파일 해시를 다시 계산해 견주는 멈춤(AI 결정 8). s1 은 입력 확인 값 묶음을 쓰기 전에 멈춘다
HASHED_STOPS = (BOUNDARY, "s3", "s4", "s5", "s6")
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
PROGRESS_FILE = "%s-진행.json"  # 진행 상태 파일(references/run-result-format.md 4장). 멈춤 질문 파일과 같은 작업 폴더에 있다
PROGRESS_SCRIPT = "python3 scripts/progress.py"
PROGRESS_PLACE = "진행 상태 파일 열린 걸음"
PROGRESS_WAIT = "진행 상태 파일 기다리는 멈춤"
PROGRESS_KEY = "진행 상태 파일"  # 통과한 멈춤 검사가 이 멈춤을 적은 파일 경로를 담는 detail 칸(progress.py detail 과 같은 이름)
ROUND_COPY = "회차 사본"  # 통과한 ⑥ 큰 답 멈춤 검사가 남긴 회차 사본 경로를 담는 detail 칸
ROUND_COPY_OF = "round_copy_file"  # 진행 상태 파일 칸. 마지막 회차 사본을 남긴 멈춤 질문 파일 이름
ANSWERED = "answered_file"  # 진행 상태 파일 칸. 답 데이터 대조(--answers)가 마지막으로 지난 멈춤 질문 파일 이름
COPIES_REMOVED = "지운 입력 사본"  # 통과한 관문 2가 지운 입력-사본/ 경로를 담는 detail 칸
REPORT_NAME = re.compile(r"^(.+)-온톨로지-설계-리포트(?:-\d+차)?\.md$")  # 설계 리포트 이름의 <이름>(진행 상태 파일 이름에 씀)
# 단계 멈춤을 물을 때 진행 상태 파일에 열려 있어야 할 걸음(references/stage-contract.md 1.1절 걸음 식별자). 열린 걸음이 없으면
# 첫 걸음을 열라고 알린다. 되묻기 둘은 걸음을 요구하지 않는다. overwrite 는 start roles 앞에서, unreadable 은 어느 자리에서든
# 묻는다
STOP_STEPS = {"s1": ("roles",), "s3": ("concepts",), "s4": ("properties",), "s5": ("relations",), "s6": ("review",)}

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
              "recommend_reason": TEXT, "evidence": TEXT,
              "allow_later": ("참거짓", ABSENT_OK)}
STOP_CELLS = {"stop": TEXT, "seq": ("1 이상 정수", MUST),
              "design_report": ("객체", MUST, {"path": ("글자", ABSENT_OK), "sha12": TEXT}),
              # 스크립트가 채우는 칸(fill_accept). 모델이 써 두면 형만 셈
              "accept": ("목록", ABSENT_OK, TEXT), "on_no_answer": ("글자", ABSENT_OK),
              "upper": ("목록", EMPTY_OK, ("객체", MUST, ITEM_CELLS)),
              # 남은 개별 확인 항목. upper[] 행과 같은 칸이고 ①·⑥ 요약이 항목마다 모두 그린다(item_lines, 작업목록 33-19).
              # 요약이 열쇠 옆에 제목을 그리므로 title 은 남은 항목 행에서 꼭 있다
              "remaining": ("목록", EMPTY_OK, ("객체", MUST, dict(ITEM_CELLS, title=TEXT))),
              "count": ("0 이상 정수", ABSENT_OK),  # 큰 답 파일에서는 꼭 있고 remaining[] 행 수와 같음(check_stop_file)
              "lower": ("객체", ABSENT_OK, {"count": ("0 이상 정수", ABSENT_OK), "location": ("글자", ABSENT_OK)}),
              "examples_for_edit": ("목록", ABSENT_OK, TEXT),
              # ①·⑥ 큰 답 물음. 모델은 쓰지 않고 검사를 지나면 스크립트가 채운다(fill_big, 결정 276). 써 두면 형만 세고 덮어씀
              "big": ("객체", ABSENT_OK, {"question": TEXT, "why": TEXT,
                                          "recommend": ("목록", MUST, ("객체", MUST, {"when": ("글자", ABSENT_OK), "choice_id": TEXT})),
                                          "recommend_reason": TEXT}),
              "text_md": ("글자", ABSENT_OK),  # text_md 는 검사를 통과한 뒤 스크립트가 그려 넣음
              # 경계 멈춤(bd)만 쓰는 칸. bd 에서는 셋 다 있어야 한다(check_boundary)
              "boundary": ("객체", ABSENT_OK, {"after": TEXT, "next": TEXT}),
              "gate": ("객체", ABSENT_OK, {"step": TEXT, "passed": ("참거짓", MUST), "checks": ("목록", EMPTY_OK, TEXT),
                                           "report_sha12": ("글자", ABSENT_OK), "prefilled": ("목록", EMPTY_OK)}),
              "inputs_sha12": ("객체", ABSENT_OK)}


def as_list(value):
    return value if isinstance(value, list) else []


def blank(value):
    if isinstance(value, str):
        return not value.strip()
    return value is None or value in ([], {})


def key_text(value):
    """대조하는 key 글자. 글자·정수 key 는 글자로 바꿔 대조한다(정수 1과 글자 '1'은 같은 key). 그 밖의 형은 None."""
    return str(value) if KINDS[KEY](value) else None


def answer_key(value):
    """답 행 열쇠와 항목 열쇠를 견줄 모양(결정 289 (라)). 멈춤 질문 파일 열쇠와 같은 맞춤(NFKC, 쌍점 앞뒤와 끝의 빈칸, 머리말
    대소문자, 결정 241)을 열쇠 읽기 함수(dri.read_key, 결정 266) 하나가 맡는다. 그 함수가 읽지 못하는 열쇠는 글자 그대로다.
    그 앞에 _answer_text 로 보이지 않는 글자와 겹친 빈칸을 맞춘다(결정 300)."""
    text = key_text(value)
    if text is None:
        return None
    text = _answer_text(text)
    return dri.read_key(text) or text


def _answer_text(text):
    """답 행 열쇠 글의 맞춤(결정 300). NFKC, 빈칸 글자는 빈칸 하나로, 제어·서식 글자(Cc·Cf)와 한글 채움 글자는 지우고, 이어진
    빈칸을 하나로 줄여 앞뒤 빈칸을 뗀다. 빈칸을 빠뜨린 열쇠는 맞추지 않는다."""
    text = "".join(" " if c.isspace() else c for c in unicodedata.normalize("NFKC", text))
    text = "".join(c for c in text if unicodedata.category(c) not in ("Cc", "Cf") and c not in HANGUL_FILLERS)
    return " ".join(text.split())


HANGUL_FILLERS = "\u115f\u1160\u3164\uffa0"   # 한글 채움 글자(결정 286)


def shown(text):
    """보이는 글자가 하나 이상인 글자인가(결정 286). 빈칸 글자(유니코드 분류 Z), 제어 글자(Cc), 서식 글자(Cf. U+200B·U+FEFF·
    U+2060·U+00AD 등)와 한글 채움 글자만 든 글은 빈 글이다. 글자가 아닌 값은 거짓이다."""
    return isinstance(text, str) and any(unicodedata.category(ch)[0] != "Z" and unicodedata.category(ch) not in ("Cc", "Cf")
                                         and ch not in HANGUL_FILLERS for ch in text)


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


def check_stop_file(rep, res, path, report_sha):
    """멈춤 질문 파일을 칸 형 표로 센 뒤 닫힌 값과 칸 사이 규칙을 센다. accept[] 는 세지 않는다(검사를 지나면 main 이
    fill_accept 로 채움). stop 이 s1 이면 설계 리포트 4절 기준 줄도 센다(check_basis_line). 빠진 칸은 res.missing, 값이 어긋나면
    res.mismatches(GATE_FAILED, 스킬이 칸을 고쳐 다시 씀). upper[] 가 0건이면 큰 답 파일이고 count 칸이 remaining[] 행 수와
    같아야 한다. 1건이면 개별 확인 항목 파일이다. design_report.sha12 는 report_sha(judge 가 정한 쓰기를 한 뒤의 설계 리포트
    해시)와 견준다. 경계 멈춤(bd)은 견주지 않는다. 그 파일은 progress.py 가 관문을 지난 때의 해시를 적어 쓰고 모델이 고쳐 쓸 수
    없으며, 기다리는 동안 리포트가 바뀌어도 이어 가는 start 가 지금 리포트로 출구 관문을 다시 돌려 판정하기 때문이다(18 설계 문서
    11.3절). 답 데이터의 해시는 check_answers 가 그 파일 값과 견준다. 읽은 파일을 돌려준다."""
    data = load_stop(path)
    check_cells(res, data)
    if KINDS["글자"](data.get("stop")) and not blank(data["stop"]) and data["stop"] not in STOP_MARKS:
        res.mismatch("%s 멈춤 표지" % STOP_FILE, data["stop"], " / ".join(STOP_MARKS))
    upper, rest = data.get("upper"), data.get("remaining")
    if KINDS["목록"](upper) and len(upper) > 1:
        res.mismatch("%s 'upper[]' 건수" % STOP_FILE, len(upper), "0건(큰 답 파일) 또는 1건(개별 확인 항목 파일)")
    elif KINDS["목록"](upper) and upper and KINDS["객체"](upper[0]):
        check_stop_item(res, upper[0], "개별 확인 항목")
    elif upper == [] and KINDS["목록"](rest):  # 큰 답 파일
        count = data.get("count")
        if count is None:
            res.missing.append("%s(큰 답 파일)" % cell_name(("count",)))
        elif KINDS["0 이상 정수"](count) and count != len(rest):
            res.mismatch(cell_name(("count",)), count, "'remaining[]' 행 수 %d" % len(rest))
    for row in as_list(rest):      # 작업목록 33-19: 남은 항목 행도 지금 항목과 같은 칸 사이 규칙
        if isinstance(row, dict):
            check_stop_item(res, row, "'remaining[]' %s" % row.get("key"))
    if data.get("stop") in ASK_BACK and upper == []:
        res.mismatch("%s 'upper[]' 건수" % STOP_FILE, 0, "1건(되묻기는 개별 확인 항목 파일만 쓴다)")
    if data.get("stop") == BOUNDARY:
        check_boundary(res, data)
    report = data.get("design_report")
    if data.get("stop") != BOUNDARY and KINDS["객체"](report) and KINDS["글자"](report.get("sha12")) and not blank(report["sha12"]):
        res.expect(STOP_HASH, report["sha12"], report_sha)
    if data.get("stop") in dri.STOP_KEY_HEADS and KINDS["목록"](upper) and KINDS["목록"](rest):
        check_key_kinds(rep, res, data, data["stop"])
    if data.get("stop") == "s1":  # ① 멈춤 질문 파일: 사람이 ①에서 볼 기준 줄을 먼저 셈
        check_basis_line(rep, res)
        check_options(rep, res, data)
        if KINDS["목록"](upper) and KINDS["목록"](rest):
            check_unlisted_items(rep, res, data)
    if data.get("stop") in STAGE_END:
        check_stage_end(rep, res, data)
    if data.get("stop") == "s6" and upper == [] and KINDS["목록"](rest):    # ⑥ 큰 답 파일(결정 182·194·201)
        check_individual(rep, res, data)
    elif data.get("stop") == "s6" and KINDS["목록"](upper) and upper:     # ⑥ 개별 확인 항목 파일(결정 194·267)
        fixed_item(res, data, pathless_keys(rep), "경로 없는 필수 CQ")
        fixed_item(res, data, composite_keys(rep), "합친 키 관계")
        fixed_item(res, data, type_check_keys(rep), "관계유형 확인")
        fixed_item(res, data, human_keys(rep), "사람 관계 확인")
        fixed_item(res, data, condition_keys(rep), "조건 낱말 확인")
    if data.get("stop") == "s6":
        res.detail[HUMAN_DETAIL] = human_detail(rep)
    return data


def check_boundary(res, data):
    """경계 멈춤 파일(stop bd)의 칸 사이 규칙. boundary·gate·inputs_sha12 가 있고, boundary 가 단계 계약 표의 경계 하나이며,
    gate 가 boundary.after 걸음의 통과한 관문이고, 물을 항목(upper[]·remaining[])이 없다."""
    for name in ("boundary", "gate", "inputs_sha12"):
        if data.get(name) is None:
            res.missing.append(cell_name((name,)))
    boundary, gate = data.get("boundary"), data.get("gate")
    if KINDS["객체"](boundary):
        pair = (boundary.get("after"), boundary.get("next"))
        known = [(b.after, b.next) for b in sc.load().boundaries]
        if all(KINDS["글자"](v) for v in pair) and pair not in known:
            res.mismatch(cell_name(("boundary",)), "%s→%s" % pair, " / ".join("%s→%s" % b for b in known))
        if KINDS["객체"](gate) and gate.get("step") != boundary.get("after"):
            res.mismatch(cell_name(("gate", "step")), gate.get("step"), boundary.get("after"))
    if KINDS["객체"](gate) and gate.get("passed") is not True:
        res.mismatch(cell_name(("gate", "passed")), gate.get("passed"), True)
    for name in ("upper", "remaining"):
        if as_list(data.get(name)):
            res.mismatch("%s '%s[]' 건수" % (STOP_FILE, name), len(data[name]), "0건(단계 사이 멈춤은 물을 항목이 없다)")


OPTION_ITEM = "옵션:원천 참고 범위"   # 값 3·4인데 원천 역할 문서가 없을 때만 ①에 두는 개별 확인 항목 key(결정 146·274)


def stop_keys(data):
    return [key_text(i.get("key")) for name in ("upper", "remaining") for i in as_list(data.get(name)) if isinstance(i, dict)]


def no_source(rep, value):
    """2절 원천 참고 범위 값이 원천을 읽는데(3·4) 3절에 원천 역할 문서가 없는가."""
    return og.opt.SOURCE_USE[value].reads_source and not og.source_documents(rep)


def check_options(rep, res, data):
    """① 멈춤 질문 파일의 2절 옵션. 승인된 재생성 차수에서 승인 요청으로 정한 옵션(og.requested_options)은 2절 값이 그 요청
    값이어야 하고 ①에서 바꾸지 않으므로 OPTION_ITEM 항목을 두면 어긋남이다(결정 250·252). 그 밖에는 2절 원천 참고 범위가
    3·4인데 3절에 원천 역할 문서가 없을 때만 OPTION_ITEM 항목이 필요하다(결정 146·274). 필요한데 큰 답 파일 remaining[]에
    없으면, 필요하지 않은데(원천 역할 문서가 있음, 원천 참고 범위 1·2) 두면 어긋남이다. 개별 확인 항목 파일은 빠진 항목을
    세지 않는다. 둔 항목은 선택지 이름 차례와 기본값 '가'를 본다(og.FIXED_CHOICES '원천 참고 범위 옵션')."""
    opts = og._options(rep, res)    # 2절 두 행이 없거나 자리표시·다른 형식이면 빠짐·어긋남(결정 272)
    if opts is None:
        return
    og.check_requested_options(rep, res, opts)
    requested = og.requested_options(rep)
    listed = any(dri.read_key(k) == ("옵션", og.opt.SOURCE_ROW) for k in stop_keys(data))
    needed = "source_use" not in requested and no_source(rep, opts.source_use)
    big = as_list(data.get("upper")) == []
    where = "%s 개별 확인 항목" % STOP_FILE
    if listed and "source_use" in requested:
        res.mismatches.append({"자리": where, "까닭": "원천 참고 범위는 생성부터 다시 하기로 승인한 옵션 변경 요청 %d로 정한 값이라 "
                                                   "①에서 바꾸지 않는다. key '%s' 항목을 뺀다. 원천 역할 문서가 없다는 것은 ① "
                                                   "요약이 알린다" % (requested["source_use"][1], OPTION_ITEM)})
    elif listed and not needed:
        if og.opt.SOURCE_USE[opts.source_use].reads_source:
            why = ("원천 역할 문서(%s)가 있어 key '%s' 항목을 두지 않는다. 같은 답에서 3절 역할을 바로잡았으면 그 항목 답은 "
                   "적용하지 않고 바로잡은 3절로 항목을 다시 정한다" % (", ".join(og.source_documents(rep)), OPTION_ITEM))
        else:
            why = "원천 참고 범위가 %d라 ②~⑤에서 원천을 열지 않으므로 key '%s' 항목을 두지 않는다" % (opts.source_use, OPTION_ITEM)
        res.mismatches.append({"자리": where, "까닭": why})
    elif needed and not listed and big:
        res.mismatches.append({"자리": where, "까닭": "원천 참고 범위가 %d인데 원천 역할 문서가 없다. key '%s' 항목(가. 원천 참고 "
                                                   "범위를 2로 낮춤 (추천), 나. 그대로 진행, 다. 직접 입력)을 둔다"
                                                   % (opts.source_use, OPTION_ITEM)})
    elif needed and listed:
        fixed_item(res, data, (OPTION_ITEM,), "원천 참고 범위 옵션")
    hop_keys = og.hop_pick_keys(rep)       # 결정 275: 2절 홉 수와 CQ 조건이 다른 질문은 ① 개별 확인 항목으로 묻는다
    have = {dri.stop_key(k) for k in stop_keys(data)}
    lost = [k for k in hop_keys if dri.stop_key(k) not in have]
    if lost and big:
        res.mismatches.append({"자리": where, "까닭": "2절 경로 홉 수 상한(%d홉, 출처 '%s')과 CQ 조건이 다른 질문(%s)의 항목이 없다. "
                                                   "질문마다 key '홉 수:<CQ 번호>' 항목(가. CQ 조건 따름 (추천), 나. 옵션 따름, "
                                                   "다. 직접 입력)을 둔다"
                                                   % (opts.max_hops, opts.hops_origin, ", ".join(k.split(":", 1)[1] for k in lost))})
    fixed_item(res, data, hop_keys, "홉 수 조건 차이")


COMPOSITE_HEAD = "합친 키"       # 7절 연결 근거 칸 첫머리. 두 값을 합친 키 속성으로 잇는 관계(결정 267)


def composite_keys(rep):
    """⑥ 개별 확인 항목 셋째 목록. 7절에서 연결 근거 칸(NFKC 로 맞추고 앞 빈칸을 뗀 글)이 '합친 키'로 시작하는 관계의
    '합친 키:<관계 이름>'이다(결정 267). 선택지는 「합친 키로 잇는다」·「관계를 뺀다」로 고정한다."""
    return ["%s:%s" % (COMPOSITE_HEAD, dri.clean(dri.pick(r, "관계")).replace("`", "")) for _, r in rep.rows("7")
            if unicodedata.normalize("NFKC", dri.clean(dri.pick(r, "연결 근거"))).lstrip().startswith(COMPOSITE_HEAD)]


TYPE_CHECK_HEAD = gate.TYPE_CHECK_HEAD     # 7절 뜻 근거가 gate.TYPE_UNSURE 로 끝나는 관계의 ⑥ 개별 확인 항목 머리말(관계 설정 가이드 3.4절)


def type_check_keys(rep):
    """⑥ 개별 확인 항목 넷째 목록. 7절에서 뜻 근거 칸(NFKC 로 맞추고 끝 빈칸을 뗀 글)이 '관계유형 확인 필요'로 끝나는 관계의
    '관계유형:<관계 이름>'이다. 선택지는 「이 유형으로 둔다」·「관계유형을 바꾼다」로 고정하고 「관계유형을 바꾼다」는 관계유형
    이름 하나를 값으로 받는다(og.VALUE_CHOICES)."""
    return ["%s:%s" % (TYPE_CHECK_HEAD, dri.clean(dri.pick(r, "관계")).replace("`", "")) for _, r in rep.rows("7")
            if unicodedata.normalize("NFKC", dri.clean(dri.pick(r, "뜻 근거"))).rstrip(" .").endswith(gate.TYPE_UNSURE)]


HUMAN_HEAD = gate.HUMAN_HEAD     # 확인할 문제가 있는 사람 관계의 ⑥ 개별 확인 항목 머리말(관계 설정 가이드 4.5절)


def human_keys(rep):
    """⑥ 개별 확인 항목 다섯째 목록. 확인할 문제가 있는데 12절 승인 행이 없는 사람 관계(gate.human_checks)의
    '사람 관계:<관계 이름>'이다. 사람이 뺀 관계는 빼기 전 이름이다. 선택지는 「승인한다」·「요청을 취소한다」·「CQ 문서를
    고친다」(takes 'file')로 고정하고, 「남은 항목 추천대로」와 사전 지시로 정하지 않는다."""
    return [gate.human_key(c.name) for c in gate.human_checks(rep) if not c.approved]


def human_detail(rep):
    """⑥ '사람 관계:' 항목마다 모델이 질문 의도(why)와 선택지 영향(effect)에 옮겨 적을 값(설계 문서 19 15.3절). 관계, 출발 →
    도착, 연결 속성, 방향, 관계유형, 남긴 12절 No.와 원문, 문제, 쓰이는 CQ, 답할 수 없게 되는 CQ(번호, 질문, 필수 여부, 앞
    경로)다. 사람이 뺀 관계의 칸 값은 기준 리포트(gate.base_report) 7절 행이다."""
    checks = [c for c in gate.human_checks(rep) if not c.approved]
    if not checks:
        return []
    base = gate.base_report(rep)
    rows = {str(no): r for no, r in rep.rows("7")}
    gone = {dri.squeeze_name_key(dri.clean(r.get("관계", "")).replace("`", "")): r for _, r in base.rows("7")} if base else {}
    log = {str(no): r for no, r in rep.rows(og.LOG_SECTION)}
    asked = {dri.cq_number(dri.pick(r, "CQ 번호")): dri.clean(dri.pick(r, "질문 원문")) for _, r in rep.rows("4")}
    before = {dri.cq_number(dri.pick(r, "CQ")): dri.clean(dri.pick(r, "응답 경로")) for _, r in base.rows("5.1")} if base else {}
    required = dri.required_cqs(rep)
    out = []
    for c in checks:
        r = rows.get(str(c.no)) if c.no is not None else gone.get(dri.squeeze_name_key(c.name), {})
        said = log.get(c.log_no, {})
        out.append({"열쇠": gate.human_key(c.name), "관계": c.name,
                    "출발 → 도착": "%s → %s" % (dri.clean(r.get("출발", "")), dri.clean(r.get("도착", ""))),
                    "연결 속성": dri.clean(dri.pick(r, "연결 속성")), "방향": dri.clean(r.get("방향", "")),
                    "관계유형": dri.clean(dri.pick(r, "관계유형")), "사람이 뺀 관계": c.no is None,
                    "12절 No.": c.log_no, "원문": dri.clean(dri.pick(said, "원문")) if said else "",
                    "문제": list(c.problems), "쓰이는 CQ": list(c.used) or ["없음"],
                    "답할 수 없게 되는 CQ": [{"CQ": cq, "질문": asked.get(cq, ""), "필수": cq in required, "앞 경로": before.get(cq, "")}
                                         for cq in c.lost]})
    return out


CONDITION_HEAD = dri.CONDITION_HEAD     # 5.4절 조건 항목 끝 표시를 단 조건 낱말의 ⑥ 개별 확인 항목 머리말(SKILL.md ③)


def condition_keys(rep):
    """⑥ 개별 확인 항목 여섯째 목록. 5.4절 조건 항목 칸 끝에 '가리키는 개념 확인 필요' 표시를 단 조건 낱말마다
    '조건 낱말:<조건 낱말>'이다(5.4절 차례, 같은 낱말은 하나). 관문이 이름이나 식별 신호로 알아보는 낱말은 빼고(작업목록
    33-19), 선택지는 「이대로 둔다」·「개념에 묶는다」(6.1절 개념
    이름 하나를 값으로 받음)·「값으로 둔다」로 고정한다(작업목록 33-16). 5.4절을 읽지 못하면 빈 목록이다."""
    try:
        return ["%s:%s" % (CONDITION_HEAD, w) for w in dri.unsure_condition_words(rep)]
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return []


def individual_keys(rep):
    """⑥ 개별 확인 항목 가운데 스크립트가 설계 리포트에서 고르는 열쇠 목록(결정 182·267). 필수 CQ 가운데 5.1절 응답 경로가
    '경로 없음'인 CQ('CQ:<CQ 번호>')와, 필수 CQ의 5.2절 행 가운데 대안 패턴이 있는 행('5.2절 No.<n>'), 두 값을 합친 키로 잇는
    관계('합친 키:<관계 이름>', composite_keys), 맞는 관계유형이 없거나 틀이 어색한 관계('관계유형:<관계 이름>',
    type_check_keys), 확인할 문제가 있는 사람 관계('사람 관계:<관계 이름>', human_keys), 가리키는 개념을 확인할 조건
    낱말('조건 낱말:<조건 낱말>', condition_keys)이다. 필수 CQ는 4절 필수 CQ 기준 줄의 등급 말로 가리고, 그 줄을 읽지 못하거나
    기준이 전체 CQ이면 모든 CQ, 등급이 「확인 필요」인 CQ도 필수로 본다."""
    required = dri.required_cqs(rep)
    out = ["CQ:%s" % cq for cq in (dri.cq_number(dri.pick(r, "CQ")) for _, r in rep.rows("5.1")
                                   if dri.clean(dri.pick(r, "응답 경로")).startswith(dri.NO_PATH)) if cq in required]
    for no, r in rep.rows("5.2"):
        alt = dri.clean(dri.pick(r, "대안 패턴"))
        if dri.cq_number(dri.pick(r, "CQ")) in required and alt and alt != "-" and not dri.is_none(alt):
            out.append("5.2절 No.%s" % no)
    return out + composite_keys(rep) + type_check_keys(rep) + human_keys(rep) + condition_keys(rep)


GUIDE_NAME = re.compile(r"「([^」]+)」")


def guide_keys(rep):
    """설계 리포트 9.3절 가이드 위반 후보 행마다 ⑥ 개별 확인 항목 열쇠 '가이드:<요소 이름>'. 요소 칸에 낫표가 있으면 낫표
    안 글이 요소 이름이고 없으면 칸 글 전체다. 9.3절이 없으면 빈 목록이다."""
    try:
        rows = rep.guide_rows()
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return []
    out = []
    for row in rows:
        cell = row.cells["요소"]
        m = GUIDE_NAME.search(cell)
        out.append("가이드:%s" % (m.group(1) if m else cell).strip())
    return out


def check_guide_answers(rep, res):
    """⑥ 답 뒤. 9.3절 가이드 위반 후보 행마다 12절 이번 차수 행의 대상이나 연쇄 대상에 '가이드:<요소 이름>'이 있는지."""
    rows = [row for _, row in this_round_rows(rep)]
    for key in guide_keys(rep):
        if not any(og.names_target(row, key) for row in rows):
            res.missing.append("12절 '%s' 행(9.3절 가이드 위반 후보를 ⑥에서 물은 답)" % key)


def pathless_keys(rep):
    """⑥ 개별 확인 항목 가운데 경로가 없는 필수 CQ 열쇠('CQ:<CQ 번호>'). 선택지를 고정한다(결정 194)."""
    return [k for k in individual_keys(rep) if k.startswith("CQ:")]


BATCH_LISTS = (("6.1", "개념", "개념:%s"), ("7", "관계", "관계:%s"), ("8", "대상 항목", "8절 No.%s"),
               ("9.1", "항목", "9.1절 No.%s"), ("9.2", "대상", "9.2절 No.%s"), ("11", "항목", "11절 No.%s"))
BATCH_FORM = re.compile(r"^(?:(?:개념|관계):\S.*|(?:8|9\.1|9\.2|11)절 No\.\S+)$")


def batch_keys(rep):
    """⑥ 일괄 확인 항목 열쇠 목록(결정 197). ⑥ 요약 목록과 같은 행(그 목록의 이름 칸이 '해당 없음'이 아닌 행)을 고른다.
    개념·관계는 이름으로, 8절·9.1절·9.2절·11절은 No.로 적는다."""
    out = []
    for sec, col, form in BATCH_LISTS:
        for no, r in rep.rows(sec):
            if dri.is_none(dri.pick(r, col)):
                continue
            out.append(form % (dri.clean(dri.pick(r, col)).replace("`", "") if sec in ("6.1", "7") else no))
    return out


BATCH_CHOSEN = re.compile(r"^(?:가(?:\s*[.．]\s*.*|\s*[(（].*[)）])?|이상 없음)$")   # ⑥ 큰 답 '가'로 읽는 고른 값(결정 205)


def batch_row(row):
    """12절 행이 ⑥ 일괄 승인 행인가(결정 205). 멈춤 칸이 '설계안 확인'(뒤 괄호는 뗌)이고, 고른 값이 '가'로 읽히거나 정한 쪽이
    '일괄'로 끝나는 행이다. 대상 조각이 모두 ⑥ 개별 확인 항목 열쇠(dri.STOP_KEY_HEADS 의 ⑥ 머리말)인 행은 개별 확인 항목의
    답이라 뺀다(결정 266)."""
    if re.sub(r"\s*[(（][^()（）]*[)）]$", "", dri.clean(row.get("멈춤", ""))) != "설계안 확인":
        return False
    if not (BATCH_CHOSEN.match(dri.clean(dri.pick(row, "고른 값"))) or decided_tail(row) == "일괄"):
        return False
    pieces = og.cell_pieces(dri.pick(row, "대상"))
    return not (pieces and all((dri.read_key(p) or ("",))[0] in dri.STOP_KEY_HEADS["s6"] for p in pieces))


def check_batch_rows(rep, res):
    """관문 2. 이번 차수 12절 일괄 승인 행(⑥ 큰 답 '가', 일괄 확인 항목 전체 승인) 가운데 마지막 행의 대상 조각이 닫힌
    목록 형식인지, 설계 리포트에 있는 열쇠인지, batch_keys 를 빠짐없이 담았는지 본다(결정 197·205). 앞 행은 그때 보인 설계를
    승인한 기록이라 대조하지 않는다. 2절 설계안 확인이 사람 확인이나 사전 지시인데 일괄 승인 행이 없으면 어긋남이다."""
    want = batch_keys(rep)
    have = {dri.squeeze_name(k) for k in want}
    rows = [(no, row) for no, row in this_round_rows(rep) if batch_row(row)]
    if not rows:
        value = dri.clean(rep.summary_value("설계안 확인") or "")
        if confirm_reason(value)[0] in ("사람 확인", "사전 지시"):
            res.mismatches.append({"자리": "12절 설계안 확인 행", "까닭": "2절 설계안 확인이 '%s'인데 이번 차수 12절에 ⑥ 답 "
                                                                   "'가'(일괄 승인) 행이 없다. 일괄 확인 항목 열쇠를 빠짐없이 "
                                                                   "담은 일괄 승인 요청 하나를 적는다" % value})
        return
    for no, row in rows[-1:]:
        pieces = [og.KEY_FORM.sub(lambda m: m.group(1) + ":", p) for p in og.cell_pieces(dri.pick(row, "대상"))]
        bad = [p for p in pieces if not BATCH_FORM.match(p)]
        gone = [p for p in pieces if BATCH_FORM.match(p) and dri.squeeze_name(p) not in have]
        got = {dri.squeeze_name(p) for p in pieces}
        lost = [k for k in want if dri.squeeze_name(k) not in got]
        for what, keys in (("닫힌 목록('개념:<이름>', '관계:<이름>', '8절 No.<n>', '9.1절 No.<n>', '9.2절 No.<n>', '11절 No.<n>') "
                            "형식이 아닌 대상", bad), ("설계 리포트에 없는 일괄 확인 항목", gone), ("빠진 일괄 확인 항목", lost)):
            if keys:
                res.mismatches.append({"자리": "12절 No.%s 대상" % no, "까닭": "⑥ 답 '가'(일괄 승인) 행에 %s이 있다: %s"
                                                                       % (what, ", ".join(keys))})


def check_individual(rep, res, data):
    """⑥ 큰 답 파일. individual_keys 가 고른 열쇠가 remaining[] 에 모두 있어야 한다. 그 밖의 항목(근거 CQ를 잃은 요소, 스타일
    가이드 절대 규칙 위반, 문서 역할 변경 승인, 원천 참고 범위 옵션 항목)은 더 있어도 된다."""
    have = {dri.stop_key(k) for k in stop_keys(data)}
    lost = [k for k in individual_keys(rep) if dri.stop_key(k) not in have]
    if lost:
        res.mismatches.append({"자리": "%s 'remaining[]' key" % STOP_FILE,
                               "까닭": "⑥ 개별 확인 항목에 %s가 없다. 필수 CQ 가운데 경로가 없는 CQ('CQ:<CQ 번호>'), 필수 CQ의 "
                                       "대안 패턴 결정('5.2절 No.<n>'), 두 값을 합친 키로 잇는 관계('합친 키:<관계 이름>'), "
                                       "7절 뜻 근거가 '%s'로 끝나는 관계('관계유형:<관계 이름>'), 확인할 문제가 있는 사람 "
                                       "관계('사람 관계:<관계 이름>')는 개별 확인 항목에 둔다" % (", ".join(lost), gate.TYPE_UNSURE)})
    lost = [k for k in guide_keys(rep) if dri.stop_key(k) not in have]
    if lost:
        res.mismatches.append({"자리": "%s 'remaining[]' key" % STOP_FILE,
                               "까닭": "⑥ 개별 확인 항목에 %s가 없다. 설계 리포트 9.3절 가이드 위반 후보는 행마다 "
                                       "'가이드:<요소 이름>' 개별 확인 항목으로 묻는다" % ", ".join(lost)})
    fixed_item(res, data, pathless_keys(rep), "경로 없는 필수 CQ")
    fixed_item(res, data, composite_keys(rep), "합친 키 관계")
    fixed_item(res, data, type_check_keys(rep), "관계유형 확인")
    fixed_item(res, data, condition_keys(rep), "조건 낱말 확인")
    fixed_item(res, data, human_keys(rep), "사람 관계 확인")
    lower = data.get("lower") if isinstance(data.get("lower"), dict) else {}
    count, want = lower.get("count"), len(batch_keys(rep))
    if count is None:
        res.missing.append("%s 'lower.count' 칸(⑥ 큰 답 파일)" % STOP_FILE)
    elif KINDS["0 이상 정수"](count) and count != want:   # 결정 201 (나)
        res.mismatch(cell_name(("lower", "count")), count, "일괄 확인 항목 수 %d(⑥ 요약 목록의 개념·관계·8절·9.1절·9.2절·11절 행)" % want)


def fixed_key(key, keys):
    """멈춤 질문 파일 열쇠가 keys 가운데 하나인가. 두 쪽을 stop_key 로 맞춰 견준다(결정 214 다·241)."""
    return dri.stop_key(key) in {dri.stop_key(k) for k in keys}


def item_rows(data):
    """멈춤 질문 파일의 지금 항목(upper[] 첫 건)과 남은 항목(remaining[]) 행을 (자리 이름, 행)으로. 두 칸은 같은 항목
    모양이라(작업목록 33-19) 고정 선택지와 추천 규칙을 같은 검사로 센다."""
    rows = [("개별 확인 항목", u) for u in as_list(data.get("upper"))[:1] if isinstance(u, dict)]
    return rows + [("'remaining[]' %s" % r.get("key"), r) for r in as_list(data.get("remaining")) if isinstance(r, dict)]


def no_rest_note(res, item, kind, place):
    """사람 관계 확인 항목의 질문 글에 「이 항목은 추천대로 정하지 않습니다」가 없으면 어긋남(설계 문서 19 15.4.1절)."""
    if kind == "사람 관계 확인" and og.HUMAN_NO_REST not in str(item.get("question", "")):
        res.mismatches.append({"자리": "%s %s 질문" % (STOP_FILE, place),
                               "까닭": "사람 관계 확인 항목은 「%s」와 사전 지시로 정하지 않으므로 질문 글에 「%s」를 "
                                       "적는다" % (REST, og.HUMAN_NO_REST)})


def takes_check(res, item, kind, place):
    """고정 선택지 항목의 선택지 받는 값이 정한 값과 다르면 어긋남(결정 287, og.takes_fault)."""
    why = og.takes_fault(item, kind)
    if why:
        res.mismatches.append({"자리": "%s %s 선택지 받는 값" % (STOP_FILE, place), "까닭": why})


def fixed_item(res, data, keys, kind):
    """지금 항목과 남은 항목 가운데 열쇠가 keys 에 든 행의 선택지 이름 차례(결정 192·194), 받는 값(결정 287), 사람 관계
    질문 글, 합친 키 관계의 추천 '가' 하나(결정 267)를 센다. 고정 기본값은 추천으로 합쳐 없앴다(작업목록 33-19)."""
    for place, item in item_rows(data):
        if not fixed_key(item.get("key"), keys):
            continue
        why = og.labels_fault(item, kind)
        if why:
            res.mismatches.append({"자리": "%s %s 선택지" % (STOP_FILE, place), "까닭": why})
        takes_check(res, item, kind, place)
        no_rest_note(res, item, kind, place)
        picks = sorted({r.get("choice_id") for r in as_list(item.get("recommend")) if isinstance(r, dict)}, key=str)
        if kind == "합친 키 관계" and picks != ["가"]:
            res.mismatches.append({"자리": "%s %s 추천" % (STOP_FILE, place),
                                   "까닭": "합친 키 관계 항목의 추천은 '가'(합친 키로 잇는다) 하나다(적힌 추천 %s)"
                                           % ("·".join(map(str, picks)) or "없음")})


OPTION_NAMES = (og.opt.SOURCE_ROW,)     # ①·⑥ '옵션:' 열쇠가 받는 옵션 이름 닫힌 목록(결정 266)
NAME_SEPARATORS = re.compile(r"[,、;]")      # 12절 대상 구분 글자(og.TARGET_SPLIT). NFKC 뒤라 전각 쉼표는 ','다
KEY_FORMS = {"s1": "'물음:<CQ 문서 파일 이름> <줄 번호>줄'(명세에 없는 물음 목록), '옵션:원천 참고 범위', "
                   "'홉 수:<CQ 번호>'(2절 경로 홉 수 상한과 CQ 조건이 다른 질문)",
             "s6": "'CQ:<CQ 번호>'·'5.2절 No.<n>'·'합친 키:<관계 이름>'·'관계유형:<관계 이름>'·'사람 관계:<관계 이름>'·"
                   "'조건 낱말:<조건 낱말>'"
                   "(⑥ 개별 확인 항목 목록), "
                   "'요소:<요소 이름>', '가이드:<요소 이름>', "
                   "'역할:<입력 문서 파일 이름>', '옵션:원천 참고 범위'"}


def key_kind_fault(rep, stop, key, lists):
    """멈춤 질문 파일 열쇠 하나가 그 멈춤의 닫힌 머리말 표(dri.STOP_KEY_HEADS)와 나머지 조건에 맞으면 None, 아니면 무엇이
    어긋났는지(결정 266). lists 는 {머리말: 받는 열쇠의 stop_key 집합}이다."""
    got = dri.read_key(key)
    if got is None:
        return "정한 머리말을 쌍점(:)과 함께 읽지 못한 열쇠가 있다"
    head, rest = got
    if head not in dri.STOP_KEY_HEADS[stop]:
        return "이 멈춤이 받지 않는 머리말('%s')의 열쇠가 있다" % head
    if head in lists and dri.stop_key(key) not in lists[head]:
        return {"물음": "명세에 없는 물음 목록(detail '%s')에 없는 열쇠가 있다" % UNLISTED,
                "CQ": "⑥ 개별 확인 항목 목록(경로 없는 필수 CQ, 필수 CQ의 대안 패턴 결정)에 없는 열쇠가 있다",
                dri.SECTION_HEAD: "⑥ 개별 확인 항목 목록(경로 없는 필수 CQ, 필수 CQ의 대안 패턴 결정)에 없는 열쇠가 있다",
                COMPOSITE_HEAD: "⑥ 개별 확인 항목 목록(7절 연결 근거가 '합친 키'로 시작하는 관계)에 없는 열쇠가 있다",
                TYPE_CHECK_HEAD: "⑥ 개별 확인 항목 목록(7절 뜻 근거가 '%s'로 끝나는 관계)에 없는 열쇠가 있다" % gate.TYPE_UNSURE,
                HUMAN_HEAD: "⑥ 개별 확인 항목 목록(확인할 문제가 있고 승인 행이 없는 사람 관계)에 없는 열쇠가 있다",
                CONDITION_HEAD: "⑥ 개별 확인 항목 목록(5.4절 항목 칸이 '%s'로 끝나는 조건 항목의 조건 낱말)에 없는 열쇠가 "
                                "있다" % dri.CONDITION_UNSURE,
                og.HOP_HEAD: "① 홉 수 항목 목록(2절 홉 수의 처음 출처가 사람이 정한 값이고 CQ 조건이 그 값과 다른 질문)에 "
                             "없는 열쇠가 있다"}[head]
    if head == "옵션" and rest not in OPTION_NAMES:
        return "옵션 이름 닫힌 목록(%s)에 없는 옵션 열쇠가 있다" % ", ".join("'%s'" % n for n in OPTION_NAMES)
    if head in ("요소", "가이드", "역할", CONDITION_HEAD) and (not rest or NAME_SEPARATORS.search(rest)):
        return "이름이 비었거나 12절 대상 구분 글자(쉼표 , 、 쌍반점 ;)가 든 열쇠가 있다"
    return None


def check_key_kinds(rep, res, data, stop):
    """①·⑥ 멈춤 질문 파일 upper[]·remaining[] 열쇠를 그 멈춤의 닫힌 머리말 표 안에서만 받는다(결정 266). 표 밖 머리말,
    머리말 없는 열쇠, 그 멈춤이 받지 않는 머리말, 나머지가 조건에 맞지 않는 열쇠는 한 건씩 어긋남이다. 까닭 글은 받은 열쇠의
    보이지 않는 글자를 드러내고 그 멈춤이 받는 열쇠 형식을 붙인다. ⑥에서 승인된 재생성 차수가 원천 참고 범위를 정했으면
    '옵션:원천 참고 범위'도 막는다(①은 check_options 가 막는다, 결정 252)."""
    individual = {dri.stop_key(k) for k in individual_keys(rep)} if stop == "s6" else set()
    lists = ({"물음": {dri.stop_key(k) for k in unlisted_keys(rep)}, og.HOP_HEAD: {dri.stop_key(k) for k in og.hop_pick_keys(rep)}}
             if stop == "s1"
             else {"CQ": individual, dri.SECTION_HEAD: individual, COMPOSITE_HEAD: individual, TYPE_CHECK_HEAD: individual,
                   HUMAN_HEAD: individual, CONDITION_HEAD: individual})
    requested = og.requested_options(rep) if stop == "s6" else {}
    for key in stop_keys(data):
        why = key_kind_fault(rep, stop, key, lists)
        if why is None and stop == "s6" and "source_use" in requested and dri.read_key(key) == ("옵션", og.opt.SOURCE_ROW):
            why = "원천 참고 범위는 생성부터 다시 하기로 승인한 옵션 변경 요청 %d로 정한 값이라 바꾸지 않는 열쇠가 있다" \
                  % requested["source_use"][1]
        if why:
            res.mismatches.append({"자리": "%s 'upper[]'·'remaining[]' key" % STOP_FILE,
                                   "까닭": "%s('%s'). %s 멈춤 질문 파일이 받는 열쇠는 %s뿐이다"
                                           % (why, dri.shown_key(key), {"s1": "①", "s6": "⑥"}[stop], KEY_FORMS[stop])})


def check_unlisted_items(rep, res, data):
    """① 멈춤 질문 파일. 큰 답 파일 remaining[] 에 명세에 없는 물음마다 '물음:' 열쇠 항목이 있고, 그 항목들의 선택지가
    「CQ 아님」·「명세에 더함」·「이번 범위에서 제외된 CQ」·「직접 입력」 차례인지 본다(결정 192·246). 개별 확인 항목 파일이면
    그 한 건의 선택지와 기본값을 본다. 목록 밖 '물음:' 열쇠는 check_key_kinds 가 두 파일 모두에서 막는다(결정 266). 같은 CQ
    문서에서 12절에 앞 회차 답이 있는 물음(answered_unlisted)은 요구하지 않는다. 두는 것은 막지 않는다(결정 333)."""
    keys = unlisted_keys(rep)
    if as_list(data.get("upper")):
        asked = [k for k in stop_keys(data) if dri.stop_key(k).startswith(UNLISTED_HEAD)]
        fixed_item(res, data, asked, "명세에 없는 물음")
        return
    answered = answered_unlisted(rep)
    res.detail["답이 있는 명세에 없는 물음"] = [{"열쇠": k, "12절 No.": no, "고른 값": c} for k, (no, c) in answered.items()]
    have = {dri.stop_key(k) for k in stop_keys(data)}
    lost = [k for k in keys if dri.stop_key(k) not in have and dri.stop_key(k) not in answered]
    if lost:
        res.mismatches.append({"자리": "%s 'remaining[]' key" % STOP_FILE,
                               "까닭": "① 개별 확인 항목에 명세에 없는 물음(%s)의 항목이 없다. 앞 회차 답이 12절에 없는 명세에 없는 "
                                       "물음마다 'CQ 아님'·'명세에 더함'·'이번 범위에서 제외된 CQ'를 묻는 항목을 둔다" % ", ".join(lost)})
    fixed_item(res, data, [k for k in have if k and k.startswith(UNLISTED_HEAD)], "명세에 없는 물음")


def check_stage_end(rep, res, data):
    """단계 끝 멈춤(s3·s4·s5). 개별 확인 항목 파일만 받고, upper[]·remaining[] key 를 설계 리포트에서 만든 물을 항목과
    대조하며, 선택지 이름 차례와 기본값을 센다."""
    if as_list(data.get("upper")) == [] and isinstance(data.get("upper"), list):
        res.mismatch("%s 'upper[]' 건수" % STOP_FILE, 0, "1건(단계 끝 멈춤은 개별 확인 항목 파일만 쓴다)")
        return
    want = og.stage_keys(rep, data["stop"])
    got = stop_keys(data)
    if sorted(got) != sorted(want):
        res.mismatches.append({"자리": "%s 'upper[]'·'remaining[]' key" % STOP_FILE,
                               "까닭": "설계 리포트에서 물어야 할 항목은 %s인데 파일에 있는 항목은 %s이다"
                                       % (", ".join(want) or "없음", ", ".join(map(str, got)) or "없음")})
    for row in as_list(data.get("remaining")):     # 결정 287: 남은 항목 행도 takes 칸이 있으면 받는 값을 센다
        if isinstance(row, dict):
            takes_check(res, row, og.stage_kind(row), "'remaining[]' %s" % row.get("key"))
    for item in as_list(data.get("upper"))[:1]:
        why = og.choice_fault(item) if isinstance(item, dict) else None
        if why:
            res.mismatches.append({"자리": "%s 개별 확인 항목 선택지" % STOP_FILE, "까닭": why})
        if isinstance(item, dict):
            takes_check(res, item, og.stage_kind(item), "개별 확인 항목")
        key = key_text(item.get("key")) if isinstance(item, dict) else None
        if not key or key.startswith("CQ:"):
            continue
        picks = sorted({r.get("choice_id") for r in as_list(item.get("recommend")) if isinstance(r, dict)}, key=str)
        if og.loses_required(rep, key, stop=data["stop"]) and picks != [KEEP_PLACE]:      # 결정 193·245
            res.mismatches.append({"자리": "%s 개별 확인 항목 추천" % STOP_FILE,
                                   "까닭": "이 항목('%s')의 요소를 빼면 필수 CQ가 답 요소나 경로를 잃으므로 추천은 '%s. 원천 위치 알려 줌' 하나다(적힌 추천 %s)"
                                           % (key, KEEP_PLACE, "·".join(map(str, picks)) or "없음")})
        if data["stop"] == "s5":
            link_keys_fault(rep, res, item, key, want)


KEEP_PLACE = "다"   # 원천 확인 항목의 「다. 원천 위치 알려 줌」(결정 148·172)


def link_keys_fault(rep, res, item, key, asked):
    """s5 관계 항목(그 관계의 '연결 키:' 항목, 그 항목을 묻지 않으면 '관계:' 항목)의 질문 의도나 근거 위치에 그 관계에만
    쓰이는 원천 확인 대상 연결 속성 열쇠가 있는지 본다(결정 173·201). 공백을 빼고 견준다."""
    kind, _, rel = key.partition(":")
    if kind not in ("연결 키", "관계") or (kind == "관계" and "연결 키:%s" % rel in asked):
        return
    props = og.link_only_props(rep).get(rel, [])
    text = dri.squeeze_name("%s %s" % (plain(item.get("why")), plain(item.get("evidence"))))
    lost = [k for k in props if dri.squeeze_name(k) not in text]
    if lost:
        res.mismatches.append({"자리": "%s 개별 확인 항목 '%s' 질문 의도·근거" % (STOP_FILE, key),
                               "까닭": "이 관계에만 쓰이는 연결 속성의 열쇠(%s)를 질문 의도나 근거 위치에 보인다. 연결 속성은 "
                                       "따로 묻지 않고 관계 항목에서 함께 정한다" % ", ".join(lost)})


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


def restore_command(stop, stop_path, answers):
    """진행 상태 파일이 걸음 도중에 끊긴 상태이고 이 멈춤(답 데이터를 받았으면 그 답)과 맞는 되돌림 지점이 있으면 부를 restore
    명령, 아니면 None(18a 설계 문서 3.8절). 파일을 쓰지 않는다."""
    m = STOP_NAME.match(dri.nfc(os.path.basename(stop_path)))
    if not m:
        return None
    path = os.path.join(os.path.dirname(os.path.abspath(stop_path)), PROGRESS_FILE % m.group(1))
    try:
        verdict = rp.judge(path, *(rp.answer_parts(answers) if answers else (rp.stop_key(stop), None)))
    except pg.Stop:
        return None
    if verdict.action == rp.STAY:
        return None
    return progress_command(path, "restore", "--answers", answers) if answers else \
        progress_command(path, "restore", "--answers") + " <답 데이터>"


RESTORE_TODO = "진행 상태 파일이 걸음 도중에 끊긴 상태이고 이 멈춤과 맞는 되돌림 지점이 있다. %s 를 부르고 그 출력의 처리대로 이어 간다"
CANCEL = "중단"


def reshown_cancel(stop_path, answers):
    """답 데이터의 행이 모두 key 를 비운 「중단」이고, 걸음 열기 지점으로 되돌린 뒤 다시 보인 멈춤에 온 다른 답인가
    (restore_point.reshown, 작업목록 33-5, 사용자 답 2026-12-11 「가. 이 상태의 「중단」은 해시와 상관없이 받음」). 경계 멈춤은
    설계 리포트 해시를 견주지 않아 지금 길로 받으므로 들지 않는다."""
    m = STOP_NAME.match(dri.nfc(os.path.basename(stop_path)))
    if not m:
        return False
    path = os.path.join(os.path.dirname(os.path.abspath(stop_path)), PROGRESS_FILE % m.group(1))
    try:
        key, rows = rp.answer_parts(answers)
        return (key[0] != BOUNDARY and isinstance(rows, list) and bool(rows)
                and all(isinstance(r, dict) and blank(r.get("key")) and r.get("choice_id") == CANCEL for r in rows)
                and rp.reshown(path, key, rows))
    except pg.Stop:
        return False


def check_reshown_cancel(rep, res, args, writes):
    """걸음 열기 지점으로 되돌린 뒤 다시 보인 멈춤의 「중단」 답 대조(reshown_cancel). 그 상태의 설계 리포트는 이 멈춤의 앞 답을
    반영한 뒤라 멈춤 질문 파일과 견주는 검사(설계 리포트 해시, 물을 항목, ① 기준 줄 등)를 하지 않는다. 칸 형, 열린 걸음, 답
    데이터(멈춤 표지·회차·해시와 멈춤 질문 파일, 입력 해시, 받을 수 있는 답)만 대조하고, 사람이 본 멈춤 질문 파일은 다시 쓰지
    않는다. 지나면 진행 상태 파일 answered_file 에 이 멈춤을 적는다."""
    stop = load_stop(args.stop_file)
    check_cells(res, stop)
    progress = check_open_step(res, stop, args.stop_file, args.answers)
    if res.blocked():
        return
    res.detail["답 데이터"] = check_answers(rep, stop, args.stop_file, args.answers)
    state = answered_state(res, progress, args.stop_file)
    if state is not None:
        writes.append(Write("progress", progress, state))


def check_open_step(res, stop, stop_path, answers=None):
    """단계 멈춤(s1·s3·s4·s5·s6)은 그 멈춤의 걸음이, 경계 멈춤(bd)은 boundary.after 걸음이 진행 상태 파일에 열려 있어야 지난다. 열려 있지 않으면 어긋남 행에 부를 start 명령을
    적는다. 다만 걸음 도중에 끊긴 상태이고 맞는 되돌림 지점이 있으면 start 대신 restore 명령을 적는다(restore_command). 지날 수
    있으면 진행 상태 파일 경로를 돌려준다."""
    m = STOP_NAME.match(dri.nfc(os.path.basename(stop_path)))
    if not m:
        res.mismatches.append({"자리": PROGRESS_PLACE, "까닭": "멈춤 질문 파일 이름이 '<이름>-멈춤-<stop>-<seq>.json' 형식이 아니어서 "
                                                         "진행 상태 파일 자리를 정하지 못했다"})
        return None
    path = os.path.join(os.path.dirname(os.path.abspath(stop_path)), PROGRESS_FILE % m.group(1))
    mark = stop.get("stop")
    steps = STOP_STEPS.get(mark, ()) if isinstance(mark, str) else ()
    if mark == BOUNDARY and isinstance(stop.get("boundary"), dict) and KINDS["글자"](stop["boundary"].get("after")):
        steps = (stop["boundary"]["after"],)   # 경계 멈춤은 다음 걸음을 열기 전에 생기므로 앞 걸음이 열려 있다
    fault = open_step_fault(path, steps) if steps else None
    if fault:
        command = restore_command(stop, stop_path, answers)
        todo = RESTORE_TODO % command if command else "%s 를 부른 뒤 이 검사를 다시 한다" % progress_command(path, "start", steps[0])
        res.mismatches.append({"자리": PROGRESS_PLACE, "까닭": "%s. 이 멈춤은 '%s' 걸음 안에서 묻는다. %s" % (fault, "' 또는 '".join(steps), todo)})
        return None
    return path


def waiting_state(res, path, stop_path):
    """진행 상태 파일을 읽어 waiting_stop·waiting_file 칸에 이 멈춤을 채운 값(progress.py wait 와 같은 함수)과 마지막 회차
    사본을 남긴 멈춤 질문 파일 이름(round_copy_file)의 쌍. 다른 칸은 그대로다. 진행 상태 파일이나 멈춤 질문 파일을 읽지
    못하면 어긋남 행을 적고 None 이다. 파일은 쓰지 않는다."""
    try:
        state = pg.read_state(path)
        before = state.get(ROUND_COPY_OF)
        pg.wait(state, stop_path, STOP_MARKS)
    except pg.Stop as e:
        res.mismatches.append({"자리": PROGRESS_WAIT, "까닭": str(e)})
        return None
    return state, before


def answered_state(res, path, stop_path):
    """답 데이터 대조가 지난 뒤 진행 상태 파일에 쓸 값. answered_file 칸에 이 멈춤 질문 파일 이름을 적고 기다리는 멈춤 칸은
    그대로 둔다. 진행 상태 파일을 읽지 못하면 어긋남 행을 적고 None 이다."""
    try:
        state = pg.read_state(path)
    except pg.Stop as e:
        res.mismatches.append({"자리": PROGRESS_WAIT, "까닭": str(e)})
        return None
    state[ANSWERED] = os.path.basename(stop_path)
    return state


def waiting_six(rep):
    """설계 리포트와 같은 작업 폴더의 진행 상태 파일이 ⑥ 큰 답 멈춤 질문 파일(stop s6, upper[] 0건)에서 사람의 답을 기다리고,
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


def recheck_keys(rep, stop):
    """단계 끝 멈춤(s3·s4·s5)의 지금 항목과 남은 항목 가운데 「남은 항목 추천대로」로도 추천으로 정하지 않고 한 건씩 다시 물을
    항목의 열쇠. 빼면 필수 CQ가 답 요소나 경로를 잃는 원천 확인 항목이고 'CQ:' 항목은 들지 않는다(결정 193·245). 지금 항목 다음에
    남은 항목을 열쇠 차례로 둔다. 단계 끝 밖의 멈춤이면 빈 목록이다."""
    if stop.get("stop") not in STAGE_END:
        return []
    losses = og.required_losses(rep, stop.get("stop"))      # ③ 끝은 6.1절 근거 CQ 칸으로도 가린다(결정 245)
    item = next((u for u in as_list(stop.get("upper")) if isinstance(u, dict)), {})
    keys = [key_text(item.get("key"))] + sorted((key_text(r.get("key")) for r in as_list(stop.get("remaining"))
                                                 if isinstance(r, dict) and key_text(r.get("key")) is not None), key=str)
    return [k for k in keys if k and not k.startswith("CQ:") and og.loses_required(rep, k, losses)]


def rest_pick(item):
    """「남은 항목 추천대로」가 이 항목에 쓸 추천 선택지(choices[] 행). 조건 없는 추천 한 행이고, 그 선택지가 값·파일을 받지
    않으며 사람만 정할 수 있는 선택지(og.HUMAN_ONLY: 「직접 입력」, 「고쳐서 경로를 만듦」, 「옵션 따름」 등)가 아닐 때만
    정해진다. 아니면 None 이고 그 항목은 한 건씩 다시 묻는다(작업목록 33-19)."""
    recs = [r for r in as_list(item.get("recommend")) if isinstance(r, dict)]
    if len(recs) != 1 or plain(recs[0].get("when")).strip():
        return None
    pick = next((c for c in as_list(item.get("choices")) if isinstance(c, dict) and c.get("id") == recs[0].get("choice_id")), None)
    if pick is None or pick.get("takes", "none") != "none" or og.human_only(str(pick.get("label", ""))):
        return None
    return pick


def rest_held(stop):
    """지금 항목과 남은 항목 가운데 「남은 항목 추천대로」로도 추천으로 정하지 않고 한 건씩 다시 물을 항목의 열쇠(파일 차례).
    사람 관계 확인 항목(설계 문서 19 15.4.1절)과 추천 하나로 정할 수 없는 항목(rest_pick 이 None)이다. 빼면 필수 CQ가 답
    요소를 잃는 원천 확인 항목은 추천이 '다. 원천 위치 알려 줌'(값을 받음) 하나로 막혀 있어 여기에 든다(결정 193·245)."""
    return [k for k, item in ((key_text(i.get("key")), i) for _, i in item_rows(stop))
            if k and ((dri.read_key(k) or ("",))[0] == HUMAN_HEAD or rest_pick(item) is None)]


def all_recheck(rep, stop):
    """지금 항목과 남은 항목이 모두 다시 물을 항목(rest_held·recheck_keys)이라 「남은 항목 추천대로」가 추천으로 정할 항목이
    없는가(작업목록 33-12, 사용자 답 2026-12-11 「가. 그 경우 답 목록에서 빼고 멈춤 글에 까닭을 적음」. 33-19 에서 모든 멈춤으로 넓힘)."""
    keys = {key_text(r.get("key")) for _, r in item_rows(stop)}
    return bool(as_list(stop.get("remaining"))) and set(rest_held(stop)) | set(recheck_keys(rep, stop)) >= keys


def fill_accept(rep, data):
    """멈춤 질문 파일 accept[] 를 ACCEPT_TABLE 로 정해 data 에 넣는다(모델이 써 둔 값은 덮어씀). s1 은 ① 갈래, s6 은 ⑥ 갈래(재생성한
    <N+1>차 설계 리포트도 같다), s3·s4·s5 는 질문·처음부터·중단, bd 는 가·중단, 그 밖(되묻기 둘)은 질문·중단이다. s1·s6 에서 upper[] 가 1건(개별 확인 항목 파일)이면 '가'를 빼고,
    remaining[] 이 비지 않았으면 끝에 REST 를 둔다. 다만 지금 항목과 남은 항목이 모두 다시 물을 항목이면(all_recheck)
    REST 를 두지 않는다."""
    mark = data.get("stop")
    rest = (REST,) if as_list(data.get("remaining")) and not all_recheck(rep, data) else ()
    if mark in STAGE_END:
        words = ACCEPT_TABLE["단계 끝"] + rest
    elif mark in ("s1", "s6"):
        words = ACCEPT_TABLE[mark]
        if as_list(data.get("upper")):
            words = tuple(w for w in words if w != "가")
        words += rest
    elif mark == BOUNDARY:
        words = ACCEPT_TABLE[BOUNDARY]
    else:
        words = ACCEPT_TABLE["되묻기"]
    data["accept"] = list(words)
    return data


BASIS_FORMS = ("CQ 문서 등급 '<등급 말>' / CQ 문서 최고 등급 '<등급 말>'(스킬 판단) / 전체 CQ(필수 등급 판별 불가) / "
               "사람이 정한 등급 '<등급 말>'(① 정정), 백틱 없이")
ORDER_FORMS = "CQ 문서 등급 '<등급 말>' / CQ 문서 최고 등급 '<등급 말>'(스킬 판단) / 전체 CQ(필수 등급 판별 불가), 백틱 없이"
HUMAN_BASIS = "사람이 정한 등급 '"  # 사람이 ① 답 '다'로 바로잡은 기준 표기의 앞머리


def check_basis_line(rep, res, gate=False):
    """설계 리포트 4절 필수 CQ 기준 줄과 필수 질문 차례 결과 줄을 센다(① 멈춤 질문 파일 검사·관문 1, GATE_FAILED). gate 가
    참(관문 1)이면 1차는 늘, N차는 앞 차수 설계 리포트의 기준 줄을 읽을 수 있을 때만 센다. 옛 폴더의 --apply 가 줄을 새로
    지어 넣지 않게 한다. 한 Result 에 한 번만 센다."""
    if getattr(res, "basis_counted", False):
        return
    res.basis_counted = True
    prev_path = dri.prev_report_path(rep) if gate else None
    if prev_path and dri.required_cq_basis(read_report(prev_path, "앞 차수 설계 리포트를")) is None:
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


def choice_faults(item, free_end=True):
    """고르는 물음 한 건의 짜임(결정 276). 기호 차례 가·나·다, free_end 이면 끝 선택지 「직접 입력」(takes 칸이 있으면 none),
    추천 기호가 선택지 안인지, 추천 조건 글이 겹치지 않는지(조건 없는 추천은 한 행만) 센다. 멈춤 질문 파일 항목과 수정
    계획서 「결정할 것」·승인 필요 보류 요청 ask 가 함께 쓴다. [(자리, 적힌 값, 맞아야 할 값)]을 돌려준다."""
    out = []
    choices = [c if isinstance(c, dict) else {} for c in as_list(item.get("choices"))]
    ids = [c.get("id") for c in choices]
    if ids != list(CHOICE_IDS[:len(ids)]):
        out.append(("선택지 기호 차례", "·".join(map(str, ids)), "·".join(CHOICE_IDS[:len(ids)])))
    if free_end and choices and (choices[-1].get("label") != FREE_INPUT or choices[-1].get("takes", "none") != "none"):
        out.append(("끝 선택지", choices[-1].get("label"), "「%s」(takes none)" % FREE_INPUT))
    recs = [r if isinstance(r, dict) else {} for r in as_list(item.get("recommend"))]
    for r in recs:
        if r.get("choice_id") not in ids:
            out.append(("추천 'choice_id'", r.get("choice_id"), "선택지 기호(%s)" % "·".join(map(str, ids))))
    whens = [dri.clean(plain(r.get("when"))) for r in recs]
    if len(set(whens)) < len(whens) or ("" in whens and len(whens) > 1):
        out.append(("추천 조건 글", " / ".join(whens), "겹치지 않는 조건 글(조건 없는 추천은 한 행만)"))
    return out


OLD_DEFAULT_CELLS = ("default", "default_reason")  # 추천(recommend·recommend_reason)으로 합쳐 없앤 칸(작업목록 33-19)


def check_stop_item(res, item, place):
    """개별 확인 항목 한 건(지금 항목이나 남은 항목 행)의 칸 사이 규칙. 칸마다 빈칸과 형은 check_cells 가 칸 형 표로 이미
    셌다. 받는 값 takes 가 닫힌 값인지와 value·file 이면 takes_hint 가 있는지, 없앤 기본값 칸이 남았는지 센다. 기호 차례
    가·나·다와 끝의 「직접 입력」, 추천이 선택지 안이고 추천 조건 글이 겹치지 않는지는 choice_faults 가 센다(결정 276)."""
    where = "%s %s" % (STOP_FILE, place)
    for cell in (c for c in OLD_DEFAULT_CELLS if c in item):
        res.mismatches.append({"자리": "%s '%s' 칸" % (where, cell),
                               "까닭": "기본값 칸은 추천(recommend·recommend_reason)으로 합쳐 없앴다. 이 칸을 지우고 "
                                       "「%s」가 쓸 값은 추천에 적는다" % REST})
    choices = [c if isinstance(c, dict) else {} for c in as_list(item.get("choices"))]
    for n, c in enumerate(choices, 1):
        label = "%s 선택지 %s" % (where, c.get("id") or n)
        if KINDS["글자"](c.get("takes")) and not blank(c["takes"]) and c["takes"] not in TAKES:
            res.mismatch("%s takes" % label, c.get("takes"), " / ".join(TAKES))
        if c.get("takes") in ("value", "file") and blank(c.get("takes_hint")):
            res.missing.append("%s 'takes_hint' 칸" % label)
    for place, written, want in choice_faults(item):
        res.mismatch("%s %s" % (where, place), written, want)


STALE = "이전 화면의 답"
SHOW_AGAIN = "같은 멈춤 질문 파일의 글('text_md')을 다시 보이고 답을 기다린다"  # 답만 거절하는 안내 끝. ①부터 다시 하면 앞 답이 모두 버려짐
STALE_HINT = "이전 화면의 답이라 쓰지 않는다. " + SHOW_AGAIN
# 입력이 바뀐 채로는 같은 멈춤에 다시 답해도 같은 까닭으로 거절되므로 빠져나갈 길을 함께 적는다(SKILL.md 「끊긴 생성은 …로 잇는다」 문단)
STALE_INPUT_HINT = ("멈춘 뒤 입력 문서가 바뀌어 이 답을 쓰지 않는다. 입력을 멈출 때로 되돌리면 같은 멈춤 질문 파일의 글('text_md')을 다시 "
                    "보이고 답을 받는다. 바뀐 입력으로 하려면 산출물을 <작업 폴더>/보관/<날짜>/ 로 옮긴 뒤 --create 로 다시 한다")


def stale(why, detail, hint=STALE_HINT):
    """답 데이터의 stop·seq·설계 리포트 해시가 지금 멈춤과 달라 「이전 화면의 답」으로 거절하는 입력 쪽 멈춤."""
    return InputStop("%s: %s" % (STALE, why), detail=detail, hint=hint)


def answer_state(row, choices):
    """답 행이 답인지 가린다(결정 265). choices 는 {기호: 선택지} 로 지금 항목은 upper[] 의 선택지, 남은 항목은 그 remaining[]
    행의 choices 다. 기호가 선택지 밖이면 'outside', 기호가 「직접 입력」인데 글이 없거나 기호도 글도 없으면 'empty',
    그 밖은 'ok'(기호 없이 글만 있으면 글로 답한 행이다). 글은 보이는 글자가 하나 이상일 때만 있다고 본다(shown, 결정 286)."""
    pick, text = row.get("choice_id"), row.get("free_text")
    if pick is not None:
        if pick not in choices:
            return "outside"
        return "empty" if choices[pick].get("label") == FREE_INPUT and not shown(text) else "ok"
    return "empty" if not shown(text) else "ok"


def check_answers(rep, stop, stop_path, answers_path):
    """--answers 멈춤 답 데이터를 지금 멈춤 질문 파일과 대조한다. stop 이 다르거나, seq 가 가리키는 회차 파일이 없거나
    지금보다 뒤이거나, design_report_sha12 가 그 회차 파일과 다르거나 그 파일에 해시가 없으면 「이전 화면의 답」이다. 경계
    멈춤(bd)은 seq 가 지금 멈춤 질문 파일과 같아야 한다. 경계 멈춤은 회차마다 새로 멈춘 자리라 같은 물음을 다시 묻지 않기
    때문이다. 멈춤이
    bd·s3~s6 이면 지금 멈춤 질문 파일의 inputs_sha12(없으면 설계 리포트 입력 확인 값 묶음)마다 지금 입력 파일 해시를 다시
    계산해 다르면 「이전 화면의 답」이다. 출처가 '스킬 기본'인 가이드 행은 견주지 않는다(AI 결정 8). 고른 값이
    선택지(key 를 비운 행이면 accept[]) 밖이면 선택지 밖으로 입력 쪽 멈춤(GATE_INPUT). key 가 글자·정수·null 이 아니거나
    choice_id 가 글자·null 이 아닌 행도 선택지 밖으로 센다. free_text 가 있는데 글자가 아니면(참거짓·수·목록·객체) 그 행은
    「<열쇠>: free_text 는 글자다」로 입력 쪽 멈춤이고, 보이는 글자가 없는 글은 빈 글로 본다(shown, 결정 286). key 는 글자로
    바꾸고 멈춤 질문 파일 열쇠와 같은 맞춤을 거쳐 항목 key 와 대조한다(answer_key, 결정 289 (라)).
    고른 선택지가 요구한 값·파일만 빠졌으면 고른 값은 받아 두고 값·파일만 다시 묻게 따로 멈춘다. seq 가 앞 회차면
    그 회차 파일의 같은 항목과 지금 항목의 question·choices[] 글자가 같을 때만 미리 준 답을 쓰고, 다르면 다시 물을
    항목으로 낸다. key 를 비운 답 '나' 행은 앞 회차를 가리키면 「이전 화면의 답」이고, 바꿀 입력(inputs[])이 대조
    (input_change_faults)에 걸리면 고른 '나'는 받아 두고 바꿀 입력만 다시 묻게 따로 멈추며, 지나면 돌려주는 값
    「입력 바꿈」에 싣는다. '나' 행이 여럿이면 행마다 대조하고 바꿀 입력을 이어 붙이며, 같은 입력 No.·경로는 행 사이도
    겹침으로 센다. 까닭 표지는 '나' 행이 하나면 「나:」, 둘 이상이면 몇째 '나' 행인지 적은 「나(행 k):」이고, 사람용 줄의
    건수는 걸린 바꿀 입력 항목 수다(항목을 가를 수 없는 행 전체 까닭은 '나' 행마다 1건). '나' 행이 있으면 입력 목록 파일을
    read_ledger 로 한 번 읽고, 형식 오류면 바꿀 입력을 다시 묻지 않고 입력 쪽 멈춤(행동 correct_input_list)으로 멈춘다.
    고른 값도 글도 없는 행(지금 항목·남은 항목·key 를 비운 행)은 답으로 쓰지 않고 입력 쪽 멈춤이며, 남은 항목 행의 기호도
    그 행의 선택지와 대조한다(answer_state, 결정 265). 「남은 항목 추천대로」에서 빼는 항목은 답으로 받은 행의 열쇠뿐이다.
    「남은 항목 추천대로」를 받으면 멈춤과 상관없이 추천으로 정할 항목과 그 추천을 멈춤 질문 파일 차례로 낸다(결정 311·321). 단계 끝
    멈춤에서는 다시 물을 항목을, ⑥에서는 '사람 관계:' 항목을 그 목록에서 뺀다(설계 문서 19 15.4.1절)."""
    env = load_stop(answers_path, "답 데이터를")
    if env.get("stop") != stop.get("stop"):
        raise stale("멈춤 표지가 지금 멈춤 질문 파일과 다르다",
                    "%s: stop %s → %s" % (answers_path, env.get("stop"), stop.get("stop")))
    seq = env.get("seq")
    current = KINDS["1 이상 정수"](seq) and seq == stop["seq"]
    if not current and stop.get("stop") == BOUNDARY:  # 경계 멈춤은 회차마다 새로 멈춘 자리라 앞 회차의 답은 이 멈춤을 보고 준 답이 아니다
        raise stale("답 데이터 회차가 지금 멈춤 질문 파일과 다르다", "%s: seq %s → %s" % (stop_path, seq, stop["seq"]))
    base = stop if current else earlier_stop(stop, stop_path, seq)
    report = base.get("design_report") if isinstance(base.get("design_report"), dict) else {}
    if not KINDS["글자"](report.get("sha12")):
        raise stale("답 데이터 회차의 멈춤 질문 파일에 설계 리포트 해시가 없다", "%s: seq %s" % (stop_path, seq))
    if env.get("design_report_sha12") != report["sha12"]:
        raise stale("답 데이터를 쓴 뒤 설계 리포트가 바뀌었다", answers_path)
    if stop.get("stop") in HASHED_STOPS:     # AI 결정 8. 스킬 기본 가이드 행은 견주지 않는다
        kept = stop["inputs_sha12"] if isinstance(stop.get("inputs_sha12"), dict) else kept_inputs(rep)
        nos = skill_default_nos(rep)
        changed = input_changes(rep, {k: v for k, v in kept.items() if str(k) not in nos})
        if changed:
            raise stale("멈춘 뒤 입력 문서가 바뀌었다", "; ".join(changed), hint=STALE_INPUT_HINT)
    item = next((u for u in as_list(stop.get("upper")) if isinstance(u, dict)), {})
    now, now_key = key_text(item.get("key")), answer_key(item.get("key"))
    then = next((u for u in as_list(base.get("upper"))
                 if isinstance(u, dict) and now_key is not None and answer_key(u.get("key")) == now_key), None)
    same = then is not None and ask_text(then) == ask_text(item)
    choices = {c.get("id"): c for c in as_list(item.get("choices")) if isinstance(c, dict)}
    later = {answer_key(r.get("key")): (r.get("key"), {c.get("id"): c for c in as_list(r.get("choices")) if isinstance(c, dict)})
             for r in as_list(stop.get("remaining")) if isinstance(r, dict) and key_text(r.get("key")) is not None}
    outside, short, asked, used, ahead, changes, empty, answered, typed = [], [], [], [], [], [], [], set(), []
    unmatched = []      # 결정 300. 어느 항목 열쇠와도 맞지 않는 답 행
    picks = {}          # 결정 355. 맞춘 열쇠 → (보이는 열쇠, 나온 차례대로 서로 다른 (고른 값, 앞뒤 빈칸을 뗀 글) 짝)
    before = set() if base is stop else {answer_key(u.get("key")) for u in as_list(base.get("upper")) + as_list(base.get("remaining"))
                                         if isinstance(u, dict) and key_text(u.get("key")) is not None}
    seen, na_faults, listed, ledger_read = set(), [], None, False  # na_faults: '나' 행마다 input_change_faults 가 돌려준 걸린 항목별 까닭 목록
    rows = [r for r in as_list(env.get("rows")) if isinstance(r, dict)]
    if not rows:     # 답이 없는 답 데이터를 답한 파일로 적지 않는다(결정 175)
        raise InputStop("답 데이터에 답 행이 없다", detail=answers_path,
                        hint="'rows[]'에 지금 묻는 항목의 답이나 큰 답(key 를 비운 행)을 적어 다시 부른다. " + SHOW_AGAIN)
    for row in rows:
        key, pick = row.get("key"), row.get("choice_id")
        if not (key is None or KINDS[KEY](key)) or not (pick is None or KINDS["글자"](pick)):
            outside.append("%s: %s" % ("'key' 없는 행" if blank(key) else key, pick))
            continue
        if row.get("free_text") is not None and not isinstance(row.get("free_text"), str):     # 결정 286
            typed.append("%s: free_text 는 글자다" % ("'key' 없는 행" if blank(key) else key))
            continue
        row_key = answer_key(key)
        if not blank(key):
            pairs = picks.setdefault(row_key, (dri.shown_key(key_text(key)), []))[1]
            pair = (pick, (row.get("free_text") or "").strip())
            if pair not in pairs:
                pairs.append(pair)
        if blank(key):
            if pick is None and not shown(row.get("free_text")):
                empty.append("큰 답: 고른 값도 글도 없음")
            elif pick is not None and pick not in as_list(base.get("accept")):
                why = REST_ALL_RECHECK if as_list(base.get("remaining")) else "남은 항목이 없어"     # 결정 178, 작업목록 33-12
                outside.append("'key' 없는 행: %s%s" % (pick, "(%s 받지 않는다. 이 항목의 선택지로 답한다)" % why if pick == REST else ""))
            elif pick == "나":
                if base is not stop:  # 사람이 지금 설계를 보지 않고 미리 준 '나'는 받지 않음
                    raise stale("앞 회차를 가리키는 답 '나'는 받지 않는다", "%s: seq %s → %s" % (answers_path, seq, stop["seq"]))
                if not ledger_read:  # 입력 목록 파일 형식 오류는 바꿀 입력 대조와 따로 멈춤
                    listed, ledger_read = read_ledger(run_root(stop_path)), True
                faults = input_change_faults(rep, row, stop_path, seen, listed)
                na_faults.append(faults)
                changes += [] if faults else row["inputs"]
        elif now_key is not None and row_key == now_key:
            if not same:
                asked.append(item.get("key"))
                continue
            if base is not stop:
                used.append(item.get("key"))
            state = answer_state(row, choices)
            if state == "outside":
                outside.append("%s: %s" % (key, pick))
                continue
            if state == "empty":
                empty.append("%s: 고른 값도 글도 없음" % key)
                continue
            answered.add(now)
            choice = choices.get(pick)
            if choice is None:  # 기호 없이 글로 답한 행
                continue
            value = row.get("value")
            if choice.get("takes") == "value" and value is not None and not isinstance(value, str):     # 결정 307
                typed.append("%s: value 는 글자다" % key)
            elif choice.get("takes") == "value" and (blank(value) or not shown(value)):
                short.append("%s: 값" % key)
            elif choice.get("takes") == "file":
                short += ["%s: 파일 %s" % (key, f) for f in missing_files(row, stop_path)]
        elif row_key in later:
            item_key, item_choices = later[row_key]
            state = answer_state(row, item_choices)
            if state == "outside":
                outside.append("%s: %s(선택지 밖)" % (key, pick))
            elif state == "empty":
                empty.append("%s: 고른 값도 글도 없음" % key)
            else:
                answered.add(key_text(item_key))
                ahead.append(item_key)  # 그 항목을 물을 때 앞 회차 글자와 대조해 가림
        elif row_key not in before:
            unmatched.append(dri.shown_key(key_text(key)))
    if outside:
        raise InputStop("답 데이터의 고른 값 %d건이 선택지 밖이다" % len(outside), detail="; ".join(outside),
                        hint="고른 값이 선택지 밖이라 쓰지 않는다. " + SHOW_AGAIN)
    if typed:     # 결정 286: 글자가 아닌 free_text 는 선택지 밖과 같이 답으로 쓰지 않는다
        kinds = "·".join(k for k in ("free_text", "value") if any(t.endswith(": %s 는 글자다" % k) for t in typed))
        raise InputStop("답 데이터의 %s %d건이 글자가 아니다" % (kinds, len(typed)), detail="; ".join(typed),
                        hint="그 행은 답으로 쓰지 않는다. " + SHOW_AGAIN)
    clash = ["%s: %s" % (label, " / ".join(("고른 값 '%s'" % chosen if chosen is not None else "고른 값 없음")
                                          + ("(글 '%s')" % text if text else "") for chosen, text in pairs))
             for label, pairs in picks.values() if len(pairs) > 1]
    if clash:
        raise InputStop("답 데이터에 같은 항목의 다른 답이 %d건 있다" % len(clash), detail="; ".join(clash),
                        hint="어느 답을 따를지 정할 수 없어 쓰지 않는다. 항목마다 답 행을 하나만 적는다. " + SHOW_AGAIN)
    if unmatched:
        raise InputStop("답 데이터의 열쇠 %d건이 멈춤 질문 파일의 어느 항목과도 맞지 않는다" % len(unmatched), detail="; ".join(unmatched),
                        hint="그 행은 어느 항목의 답으로도 쓰지 않는다. 열쇠는 멈춤 질문 파일 항목의 'key' 글자 그대로 적는다. " + SHOW_AGAIN)
    if empty:
        raise InputStop("답 데이터에 고른 값도 글도 없는 답 행이 %d건 있다" % len(empty), detail="; ".join(empty),
                        hint="그 행은 답으로 쓰지 않는다. " + SHOW_AGAIN)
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
    if any(blank(r.get("key")) and r.get("choice_id") == REST for r in rows):
        held = set(rest_held(stop)) | set(recheck_keys(rep, stop))
        left = [(k, i) for k, i in ((key_text(i.get("key")), i) for _, i in item_rows(stop)) if k and k not in answered]
        keep = [k for k, _ in left if k in held]     # 같은 답에서 사람이 답한 항목은 뺀다(결정 214 사·265)
        if keep or stop.get("stop") in STAGE_END:
            got[REST_KEEP] = keep
        got[REST_PICKED] = [{"열쇠": k, "기호": c.get("id"), "이름": c.get("label")}    # 결정 311·321. 멈춤 질문 파일 차례
                            for k, i in left if k not in held for c in (rest_pick(i),)]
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
    """takes file 선택지에 함께 온 files[] 가운데 실행 폴더(작업 폴더의 위 폴더) 밖이거나 없는 경로. 상대 경로는 실행
    폴더 기준이다. files[] 가 비었으면 ['(없음)']. NUL 글자가 든 경로는 경로 함수가 받지 못하므로 없는 파일로 센다."""
    root = run_root(stop_path)
    files = [f for f in as_list(row.get("files")) if isinstance(f, str) and f.strip()]
    if not files:
        return ["(없음)"]
    return [f for f in files if not os.path.isfile(in_run(root, f) or "")]


def run_root(stop_path):  # 실행 폴더(작업 폴더의 위 폴더)의 실제 경로. 답 데이터의 파일 경로는 이 폴더 기준이다
    return os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(stop_path))))


def in_run(root, path):
    """실행 폴더 기준 경로(절대 경로도 됨)의 실제 경로. 실행 폴더 밖이거나 NUL 글자가 들어 경로 함수가 받지 못하면 None."""
    if "\0" in path:
        return None
    real = os.path.realpath(os.path.join(root, path))
    return real if real.startswith(root + os.sep) else None


INPUT_CELLS = {"no": KEY, "slot": "글자", "path": "글자", "remove": "참거짓"}  # 답 '나' inputs[] 행의 칸 형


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
    더함(no 없이 slot·path), 뺌(no 와 remove 참) 가운데 하나다. 대조는 일곱이다. (1) inputs[] 가 있고 비지 않음 (2) 칸 형
    (3) no 가 설계 리포트 3절 입력 No. 안 (4) 더함은 slot 이 cq·ref 이고 path 있음, 바꿈은 path 있고 적은 slot 이 3절 자리와
    같음, 뺌은 path 없음 (5) path 가 실행 폴더 안의 파일(missing_files 와 같은 기준) (6) 같은 no·path 가 두 번 오지 않음
    (seen 은 한 답 데이터의 '나' 행이 모두 함께 써서 행 사이 겹침도 셈) (7) 실행 폴더에 inputs.json 이 있으면 path 마다 최상위
    inputs 목록에 그 파일 행이 있음(목록은 check_answers 가 read_ledger 로 한 번 읽어 listed 로 넘김). 바꾸는 입력의 문서
    종류는 가리지 않는다(문서 종류마다 영향받는 단계부터 다시 하는 일은 스킬 지시문이 맡는다)."""
    inputs = row.get("inputs")
    if blank(inputs):
        return [["'inputs[]'에 바꿀 입력이 없다"]]
    if not KINDS["목록"](inputs):
        return [["'inputs[]' 칸 형이 어긋난다(적힌 형 %s, 맞아야 할 형 목록)" % WRITTEN[type(inputs)]]]
    root, olds = run_root(stop_path), report_inputs(rep)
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
        faults += [hit] if hit else []
    return faults


def input_map(rep, stop, stop_path, inputs):
    """대조를 지난 바꿀 입력(inputs[])을 input_delta.py 대응표 형식으로 작업 폴더 <이름>-입력대응-<stop>-<seq>.json 에 쓰는
    쓰기 항목. 바꿈은 {No.: 경로}, 더함은 3절 마지막 No. 뒤 번호로 {경로, 역할}(역할 CQ 는 자리가 cq 일 때만),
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
    return Write("input_map", path, json_text(out))


# ── 관문 2: --stage 확인 ──────────────────────────────────────────────────────

# 2절 사유마다 12절 정한 쪽 뒤에 올 수 있는 답이 온 길. 모든 답이 답 파일로 오므로 '채팅'·'버튼'은 스킬이 가를 수 없어 받지 않는다
REASON_TAILS = {"사람 확인": ("답 파일", "일괄"), "사전 지시": ("사전 지시",), "수정 계획": ("수정 계획",)}
DIRECTIVE_SOURCES = ("멈춤 답", "run_directives")
CONFIRMED = re.compile(r"^\d{4}-\d{2}-\d{2}, 확인\(\d+회\. .+\)$")       # 사람 확인
UNCONFIRMED = re.compile(r"^미확인 진행\(사전 지시: (.+)\)$")              # 사전 지시
PLANNED = re.compile(r"^\d{4}-\d{2}-\d{2}, 수정 계획대로\(수정 계획서 (\d+)차\)$")   # 수정 계획(--apply)
SIX_ROUND = re.compile(r"^⑥\(\d+차\)$")      # '사람 수정' 행의 멈춤 칸(서식 12절 칸 표 「멈춤」 행 예외)
PLAN_ROUND = re.compile(r"^수정 계획\(\d+차\)$")   # --apply 가 수정 계획서대로 반영한 행의 멈춤 칸
PLAN_FILE = "%s-온톨로지-수정-계획-%d차.json"   # fix_plan.py 가 작업 폴더에 쓰는 수정 계획서
REASON_FORMS = ("<YYYY-MM-DD>, 확인(<n>회. <답 내역>) / 미확인 진행(사전 지시: <출처>) / "
                "<YYYY-MM-DD>, 수정 계획대로(수정 계획서 <N>차)")


def confirm_reason(value):
    """2절 '설계안 확인' 값 → (사유, 출처). 수정 계획의 출처는 반영한 수정 계획서 차수(정수)다. 닫힌 형식이 아니면 (None, None)."""
    value = value.strip()
    if CONFIRMED.match(value):
        return "사람 확인", None
    m = PLANNED.match(value)
    if m:
        return "수정 계획", int(m.group(1))
    m = UNCONFIRMED.match(value)
    return ("사전 지시", m.group(1).strip()) if m else (None, None)


def check_plan_source(rep, res, plan_no):
    """2절 「수정 계획대로(수정 계획서 K차)」는 사람 확인 없이 관문 2를 지나는 값이라, 이 리포트가 K차 계획서를 반영한
    K+1차이고 그 계획서가 같은 폴더에 있는지 대조한다. 검증만 모드 사본은 이 값을 앞 차수 그대로 두고 관문 2를 돌리지
    않으므로 관문 4에서는 세지 않는다."""
    n = rep.round_no()
    if n is None or n < 2:
        res.mismatches.append({"자리": "2절 설계안 확인",
                               "까닭": "1차 설계 리포트는 수정 계획서를 반영한 차수가 아니다(수정 계획서 %d차)" % plan_no})
    elif plan_no != n - 1:
        res.mismatches.append({"자리": "2절 설계안 확인",
                               "까닭": "수정 계획서 %d차는 %d차 설계 리포트가 반영할 차수가 아니다. 설계 리포트 차수보다 하나 "
                                       "작은 %d차여야 한다" % (plan_no, n, n - 1)})
    m = REPORT_NAME.match(dri.nfc(os.path.basename(rep.path)))
    if not m:
        res.mismatch("설계 리포트 파일 이름", os.path.basename(rep.path), "<이름>-온톨로지-설계-리포트-<N>차.md")
        return
    plan = PLAN_FILE % (m.group(1), plan_no)
    try:
        found = next((name for name in os.listdir(rep.folder)
                      if dri.nfc(name) == plan and os.path.isfile(os.path.join(rep.folder, name))), None)
    except OSError:
        found = None
    if not found:
        res.mismatches.append({"자리": "2절 설계안 확인",
                               "까닭": "수정 계획대로 고친 차수인데 설계 리포트 폴더에 수정 계획서가 없다('%s')" % plan})
        return
    try:
        with open(os.path.join(rep.folder, found), encoding="utf-8") as f:
            readable = isinstance(json.load(f), dict)
    except (OSError, UnicodeDecodeError, ValueError):
        readable = False
    if not readable:        # 결정 309. 있는지만 보면 깨진 계획서를 받는다
        res.mismatches.append({"자리": "2절 '설계안 확인'",
                               "까닭": "'수정 계획대로(수정 계획서 %d차)'가 가리키는 수정 계획서 %d차를 UTF-8 JSON 으로 읽지 못했다. 그 "
                                       "파일을 읽을 수 있게 되돌린 뒤 ⑦ 정의 문서 쓰기 앞 단계 끝 검사를 다시 돌린다" % (plan_no, plan_no)})


def decided_tail(row):  # 12절 정한 쪽 칸에서 ' · ' 뒤 글자(답이 온 길)
    parts = dri.clean(row.get("정한쪽", "")).split(" · ", 1)
    return parts[1].strip() if len(parts) == 2 else ""


def check_reason_tail(rep, res):
    value = dri.clean(rep.summary_value("설계안 확인") or "")
    if not value or value.startswith(WAITING):
        return  # check_confirm_stage 가 빠짐으로 셈
    reason, source = confirm_reason(value)
    if reason is None:
        return res.mismatch("2절 설계안 확인", value, REASON_FORMS)
    if reason == "사전 지시" and source not in DIRECTIVE_SOURCES:
        res.mismatch("2절 사전 지시 출처", source, " / ".join(DIRECTIVE_SOURCES))
    if reason == "수정 계획":
        check_plan_source(rep, res, source)
    for no, row in this_round_rows(rep):
        stop = dri.clean(row.get("멈춤", ""))
        if stop != "설계안 확인" and not SIX_ROUND.match(stop) and not PLAN_ROUND.match(stop):  # 답과 수정 계획 행만 대조함
            continue
        if not PLAN_ROUND.match(stop) and not six_row(row):     # 결정 269: '⑥(N차)'는 '사람 수정' 행만, 그 밖은 '설계안 확인'
            res.mismatch("12절 No.%s 멈춤" % no, stop, "정한 쪽이 '일괄'로 끝나지 않는 '사람 수정'이면 '⑥(<N>차)', 그 밖은 '설계안 확인'")
        tail = decided_tail(row)
        if tail not in REASON_TAILS[reason]:
            res.mismatch("12절 No.%s 정한 쪽 답이 온 길" % no, tail, " / ".join(REASON_TAILS[reason]))


def uncarried_places(rep, copies):
    """2절 설계안 확인이 검증만 모드로 앞 차수 값을 이어 둔 것인지 가린다(결정 230·263). 검증만 모드는 그 칸을 앞 차수 그대로
    두고 ⑥을 열지 않는다. 2차 이상이고 승인된 재생성 차수가 아니며 이번 차수 회차 사본이 없고 값이 같은 폴더 <N-1>차 설계
    리포트의 그 값과 글자 그대로 같은 차수만 후보다. 후보가 아니면 None 이다. 관문 4는 명령이 --verify 였는지 모르므로 후보도
    검증만 모드가 앞 차수 그대로 두는 자리(12절 행, 2절 두 옵션 행의 값과 출처, 6.1절 행(대표 표시 속성 칸 빼고), 7절 행,
    개념·속성·관계 이름)가 <N-1>차와 같아야 이어 둔 것이다. 후보면 그 가운데 <N-1>차와 다른 자리의 이름 목록을 돌려주고,
    빈 목록이면 이어 둔 것이다."""
    n = rep.round_no() or 1
    if n < 2 or copies or og.regenerated(rep, n):
        return None
    value = dri.clean(rep.summary_value("설계안 확인") or "")
    try:
        prev = dri.read_report(os.path.join(rep.folder, dri.prev_report_name(rep.path, n)))
    except di.ReadError:      # dri.ReportError 도 이 갈래다. 앞 차수 행 어긋남은 관문 공통 검사가 센다
        return None
    if not value or value != dri.clean(prev.summary_value("설계안 확인") or ""):
        return None
    try:
        options_same = og.opt.read_options(rep) == og.opt.read_options(prev)
    except og.opt.OptionRowError:
        options_same = False
    same = ((rep.rows("12") == prev.rows("12"), "12절 행"), (options_same, "2절 옵션 행(값과 출처)"),
            (dri.names(rep) == dri.names(prev), "개념·속성·관계 이름"),
            (_design_rows(rep, "6.1") == _design_rows(prev, "6.1"), "6.1절 행(대표 표시 속성 칸 빼고)"),
            (_design_rows(rep, "7") == _design_rows(prev, "7"), "7절 행"))
    return [place for kept, place in same if not kept]


def _design_rows(rep, no):
    """검증만 모드가 고치지 않는 설계 칸. 6.1절은 정의 문서에서 옮겨 적는 대표 표시 속성 칸을 뺀다(rows 열쇠는 빈칸을 뺀 칸 이름)."""
    return [(k, {c: v for c, v in row.items() if c != "대표표시속성"}) for k, row in rep.rows(no)]


def check_summary_vs_log(rep, res, carry=False):
    """2절 회차·건수를 회차 사본과 12절 행 수와 대조한다. 2절 설계안 확인이 수정 계획이면 그 값에 회차가 없으므로 회수 대신
    이번 차수 회차 사본이 없는지 센다(--apply 는 ⑥을 열지 않는다). carry 는 관문 4다. 관문 4는 검증만 모드 차수가 앞 차수 값을
    이어 둔 칸(검증만 모드는 관문 1·2를 지나지 않고 그 칸을 앞 차수 그대로 둔다)의 회수를 견주지 않는다(결정 230). 검증만 모드
    차수인지는 uncarried_places 가 앞 차수와 같아야 할 자리로 가린다(결정 263). 관문 2는 ⑥을 연 차수만 받으므로 늘 견준다.
    값이 앞 차수와 같은데 그 자리가 달라 회수를 견주어 막을 때는 달라진 자리를 까닭에 적는다. 회수를 고치면 앞 차수 값과 달라져
    관문이 그 차수를 --apply 차수로 보므로, 고칠 곳은 회수가 아니라 달라진 자리다(작업목록 33-23)."""
    rows = [row for _, row in rep.rows("12")]
    copies = len(rep.round_copies())
    if copies and confirm_reason(dri.clean(rep.summary_value("설계안 확인") or ""))[0] == "수정 계획":
        res.mismatches.append({"자리": "2절 설계안 확인과 회차 사본",
                               "까닭": "수정 계획대로 고친 차수는 ⑥을 열지 않아 이번 차수 회차 사본이 없어야 하는데 %d건 있다" % copies})
    gaps = uncarried_places(rep, copies) if carry else None
    counts = {} if gaps == [] else {"설계안 확인": copies}  # 회차 사본 -r<n> 수
    counts["입력 문서 추가"] = sum(1 for row in rows if dri.clean(row.get("대상", "")).startswith("입력 문서"))
    if rep.summary_has("사람 수정"):  # 2절에 그 칸을 둔 경우만
        counts["사람 수정"] = sum(1 for row in rows if decided_head(row).startswith("사람 수정"))
    told = {"설계안 확인": "회차 사본 %d회", "입력 문서 추가": "12절 대상이 입력 문서인 행 %d행",  # 견준 대상(결정 178)
            "사람 수정": "12절 정한 쪽이 '사람 수정'인 행 %d행"}
    for name, n in counts.items():
        written = rep.summary_number(name)  # 2절 값에서 첫 숫자(회·건)를 읽음. 칸이 없으면 None
        if written is not None and written != n and name == "설계안 확인" and gaps:
            res.mismatches.append({"자리": "2절 설계안 확인", "까닭": (
                "회수 %d이 회차 사본 %d회와 다르다. 이 칸은 앞 차수 값과 같아 검증만 모드가 이어 둔 값일 수 있으나 앞 차수와 같아야 "
                "할 자리 가운데 %s이 앞 차수와 달라 이어 둔 값으로 보지 않았다. 검증만 모드 차수면 이 칸은 고치지 않고 그 자리를 앞 "
                "차수 그대로 적은 뒤 단계 끝 검사를 다시 돌린다. ⑥을 연 차수면 회수를 회차 사본 수에 맞춘다") % (written, n, ", ".join(gaps))})
        elif written is not None and written != n:
            res.mismatch("2절 %s" % name, written, told[name] % n)


PII_PATTERNS = {"전화번호": r"(?<!\d)01[016789]-?\d{3,4}-?\d{4}(?!\d)",
                "주민등록번호": r"(?<!\d)\d{6}-?[1-4]\d{6}(?!\d)",
                "이메일": r"[\w.+-]+@[\w-]+\.[\w.]+"}


# 사람이 한 말을 그대로 적을 때(설계 리포트 12절 '원문' 칸, 수정 요청서 요청의 바꿀 내용) 개인정보 패턴에 걸린 부분만 바꾸는 표시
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
    """관문 2. 출구 관문 검사 W-출구의 세 조각(check_confirm_result, check_confirm_log, check_guide_answers)과 R-입력해시,
    R-정의없음, C-명세밖행을 이 차례로 부른다."""
    check_confirm_result(rep, res, args)
    try:
        check_input_hashes(rep, res)
    except InputStop as e:
        raise InputStop("입력이 ⑥ 뒤에 바뀌었다", detail=e.detail)
    check_definition_absent(rep, res)
    check_confirm_log(rep, res)
    check_unlisted_rows(rep, res)
    check_guide_answers(rep, res)
    gate.check_human_approvals(rep, res)


def check_confirm_result(rep, res, args):
    """2절 설계안 확인 결과가 적혔는지, ⑥ 멈춤 파일(--stop-file)이 물음을 올렸으면 12절 설계안 확인 행이 있는지."""
    value = dri.clean(rep.summary_value("설계안 확인") or "")
    if not value or value.startswith(WAITING):
        res.missing.append("2절 설계안 확인 결과(아직 확인 대기)")
    stop = load_stop(args.stop_file) if getattr(args, "stop_file", None) else {}
    raised = as_list(stop.get("upper")) or as_list(stop.get("remaining"))  # 큰 답 파일은 upper[] 가 비고 remaining[] 에 항목
    if raised and not any(dri.clean(row.get("멈춤", "")) == "설계안 확인" for _, row in this_round_rows(rep)):
        res.missing.append("12절 설계안 확인 행")


def check_confirm_log(rep, res):
    """2절 확인 결과의 까닭 꼬리, 2절과 12절 기록의 일치, 일괄 승인 행."""
    check_reason_tail(rep, res)
    check_summary_vs_log(rep, res)
    check_batch_rows(rep, res)


# ── 관문 4: --stage 검증뒤 ────────────────────────────────────────────────────

def check_after_verify(rep, res, args):
    res.expect("리포트 판", report_stage(rep), "검증 뒤")
    for mark in (PENDING, WAITING):
        res.mismatches += [{"자리": "설계 리포트 %d줄" % n, "까닭": "검증 뒤 판에 '%s'가 남았다" % mark}
                           for n in rep.find_lines(mark)]
    marks = skeleton_marks()
    res.mismatches += [{"자리": "설계 리포트 %d줄(%s)" % (n, where), "까닭": "검증 뒤 판에 뼈대 자리표시(%s)가 남았다. %s"
                                                                     % (mark, PLACEHOLDER_FIX)}
                       for n, where, mark in placeholder_spots(rep.lines) if mark in marks]
    res.mismatches += [{"자리": "설계 리포트 %d줄(설명 글머리)" % n, "까닭": TOLD_WHY} for n in told_spots(rep.lines)]
    for key in ("정의 문서", "검증 리포트"):
        own = rep.info_path(key)
        if not own or not os.path.exists(rep.resolve(own)):
            res.missing.append("문서 정보 표 '%s' 행의 파일" % key)
    lines = di.read_text(args.definition).splitlines()  # ReadError 는 종료 코드 2
    st = cdd.collect_stats(lines, cdd.read_blocks(lines))
    for name in ("개념", "관계"):
        res.expect_count(name, rep.summary_count(name), st[name])
    if not args.external:   # 외부 수정 대조는 사람이 고친 파일을 받으므로 바탕 차수는 where --from 이 본다(결정 278)
        check_round_mark(rep, res, lines)
    if check_cq_spec(rep, res):
        check_cq_hashes(rep, res)
    # CQ 문서 바뀜은 GATE_CQ_HASH 로 낸다. 번호별 갈래는 --note 의 명세 비교가 가른다
    if cq_document_changed(rep):
        res.cq_changes.append({"cq": "(CQ 문서)", "갈래": "CQ 문서 바뀜"})
    check_join_sources(rep, res)
    gate.check_after_verify(rep, res, args.definition)
    res.principle_candidates = gate.principle_candidates(rep, args.definition)
    res.changed_inputs = check_input_hashes(rep, res, skip=("CQ 문서",),
                                            allow=OUTSIDE_CQ if args.allow_input_change else ())
    idx = di.DefinitionIndex(lines)
    check_title_marks(rep, res, idx)
    res.design_diff = dri.design_diff(rep, idx)
    check_order(res, args)
    if args.findings:
        res.nature = classify_natures(rep, idx, args.findings)
    if args.last_confirmed:
        check_after_confirm(rep, read_report(args.last_confirmed, "마지막 확인 회차 사본을"), res)


SCALE_HINT = "정의 문서 규모 표는 'check_design_doc.py --stats'가 낸 표를 차수 행까지 그대로 붙인다"


def check_round_mark(rep, res, lines):
    """관문 4(결정 278). 정의 문서 규모 표의 차수 표지가 없거나 설계 리포트 차수와 다르면 어긋남이다."""
    mark, n = cdd.round_mark(lines), rep.round_no()
    if mark is None:
        why = "정의 문서 규모 표에 차수 행이 없다"
    elif mark[0] != n:
        why = "정의 문서 규모 표 차수는 %s인데 설계 리포트는 %d차다" % (mark[1] or "빈 칸", n)
    else:
        return
    res.mismatches.append({"자리": "정의 문서 규모 표 차수", "까닭": why})
    res.hints.append(SCALE_HINT)


def check_title_marks(rep, res, idx):
    """관문 4(결정 273). 6.1절 대표 표시 속성 칸과 정의 문서 Title 표시가 다르면 어긋남이다. 대표 표시 속성은 정의 문서에서
    옮겨 적는 칸이라 설계 차이로 세지 않는다. 칸이 비었거나 설계 단계 판 표기이면, 정의 문서 첫 표를 읽지 못하면 견주지 않는다."""
    for _, row in rep.rows("6.1"):
        name, cell = dri.clean(dri.pick(row, "개념")), dri.clean(dri.pick(row, "대표 표시 속성"))
        if not name or dri.is_none(cell) or cell.startswith(PENDING):
            continue
        want = {dri.squeeze_name(p) for p in dri.split_items(cell)}
        for concept in idx.find_concepts(name):
            marked = idx.title_rows(concept)
            if marked is not None and want != {dri.squeeze_name(p.name) for p in marked}:
                res.mismatches.append({"자리": "6.1절 %s 대표 표시 속성" % name,
                                       "까닭": "6.1절 칸과 정의 문서 Title 표시가 다르다(6.1절 '%s', 정의 문서 '%s')" % (
                                           cell, ", ".join(p.name for p in marked) or "없음")})


EXTERNAL_STOP = "설계를 바꾸는 외부 수정이 있어 검사하지 않고 멈췄다"
EXTERNAL_TODO = "바뀐 설계를 '--note'로 수정 요청서에 적고 계획을 세운다"     # 사람용 줄
EXTERNAL_HINT = ("수정 요청서에 아무것도 쓰지 않는다. 사용자에게 바뀐 설계를 반영하려면 '--note'로 요청을 적어 계획을 세우라고 "
                 "안내한다")


def check_order(res, args):
    """1차 생성과 --apply 에서 설계 리포트와 정의 문서의 설계 차이가 한 건이라도 있으면 차례 위반으로 멈춘다.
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

def plan_cq_values(rep, path, writes):  # 관문 1(--stage 설계, ⑥ 출력 앞)
    """CQ 확인 값 묶음을 지금 CQ 명세로 다시 셈한 설계 리포트와, CQ 명세 행이 있어 셈했는지의 쌍. 글이 바뀌면 path 에 그 글을
    쓰는 항목을 writes 에 더하고, 뒤 검사가 쓴 뒤의 리포트를 보도록 그 글로 읽은 리포트를 돌려준다."""
    if not dri.read_cq_spec(rep):
        return rep, False  # CQ 명세 행이 없음
    now = dri.spec_hashes(rep)  # {CQ 번호: "질문 원문 해시 앞 12자/값 뜻·단위 해시 앞 12자/등급"}
    # 묶음을 늘 다시 쓴다. judge 가 입력 해시를 먼저 대조해 CQ 문서가 바뀌었으면 여기 오기 전에 멈추기 때문이다
    text = rep.with_cq_values(now)
    if text == rep.text:
        return rep, True
    writes.append(Write("cq_values", path, text))
    lines = text.splitlines()
    return dri.Report(path, lines, af.info_table(lines), af.headings(lines), text), True


def fill_cq_hashes(rep, path):
    """관문 1의 CQ 확인 값 쓰기를 판정 없이 바로 한다. CQ 명세 행이 없으면 쓰지 않고 False 다. 평가 도구 시험이 표본 설계
    리포트를 만들 때 부른다."""
    writes = []
    filled = plan_cq_values(rep, path, writes)[1]
    apply_writes(writes)
    return filled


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


# ── 고른 지적 답 데이터 대조: --envelope ─────────────────────────────────────

ANALYZED = "analyzed"  # 고르기 데이터의 stop. 검증 분석 결과를 보고 고른 답
PICK_HINT = "이전 화면의 답이라 쓰지 않는다. 지금 검증 분석 결과를 보고 다시 고른 답 데이터를 받아 다시 수행한다"
FIX_ONLY = "고침"     # 고르기 데이터 지적 행이 받는 choice_id 하나(결정 272)
FIX_ONLY_HINT = ("고르기 데이터의 지적 행은 choice_id '고침'만 받는다. 결정 필요 지적의 답이나 다른 해결 방안은 key 를 비운 "
                 "free_text 행이나 같은 --note 호출의 요청 문장에 지적 식별자와 함께 적어 다시 수행한다")


def check_envelope(envelope_path, findings_path, report_path):
    """--stage 검증뒤 에서 받은 고르기 데이터를 --findings 의 검증 분석 결과·설계 리포트(위치 인자)와 대조한다. stop 이
    analyzed 가 아니거나, seq 가 검증 분석 결과 문서 정보 표 차수와 다르거나, design_report_sha12 가 설계 리포트 바이트
    해시와 다르거나, analysis_sha12 가 검증 분석 결과 파일 바이트 해시와 다르거나, 빈 칸이 아닌 rows[].key 가 3절 지적
    식별자 칸에 없으면 「이전 화면의 답: <어긋난 칸>」 입력 쪽 멈춤(GATE_INPUT). 그다음 key 가 빈 칸이 아닌 행의 choice_id 가
    '고침'이 아니면 입력 쪽 멈춤(GATE_INPUT)이다. 결정 필요 지적의 답은 key 를 비운 free_text 행이나 요청 문장에 적는다(결정 272)."""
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
    picked = [r for r in as_list(env.get("rows")) if isinstance(r, dict) and not blank(r.get("key")) and r.get("choice_id") != FIX_ONLY]
    if picked:
        raise InputStop("고르기 데이터 지적 행의 choice_id 가 '고침'이 아니다: %s" % ", ".join(str(r.get("key")) for r in picked),
                        hint=FIX_ONLY_HINT,
                        detail="%s: %s" % (envelope_path, "; ".join("%s → %s" % (r.get("key"), r.get("choice_id")) for r in picked)))


# ── 성격 가르기: --findings ───────────────────────────────────────────────────
# 검증 분석 결과의 Error·Warning 지적마다 수정 성격을 가른다. 고정 성격은 규칙 번호로, 하위 경우마다 성격이 다른 규칙은
# 판정 지적의 외부 코드나 문제 설명 글자로 가른 뒤 설계 리포트 절·칸과 대조한다. 대조한 결과는 고칠 값이 설계 리포트에
# 이미 있으면 정비, 요소를 더하거나 지우거나 설계 칸 값을 바꿔야 하면 설계 변경이다. 설계 리포트가 가리키지 않는
# 요소를 지우는 수정은 정비다. 가르지 못하면 설계 변경으로 둔다. 지적 위치는 정의 문서 등록 이름이고 설계 리포트는 사람용
# 이름이라, 두 이름은 공백을 빼고 견준다(dri.same_name, 결정 187).

FIX, DESIGN, INPUT, DECIDE = "정비", "설계 변경", "입력 변경", "결정 필요"  # DECIDE 는 답을 받기 전 상태다
# fix-procedure.md 3장 규칙 표 성격 칸의 고정 값. Info 규칙(DOC-10·19·22·23, SPC-03, CQS-08)은 성격을 가르지 않아 두지 않는다.
# DSN-06 은 설명 첫 문장만 고치는 답이면 정비라 답에 따라 갈려 결정 필요다
FIXED = {"DOC-01": FIX, "DOC-02": FIX, "DOC-03": FIX, "DOC-04": FIX, "DOC-05": FIX, "DOC-06": FIX, "DOC-07": FIX,
         "DOC-11": FIX, "DOC-18": FIX, "DOC-20": DESIGN, "DOC-21": FIX,
         "CNV-01": FIX, "SPC-01": FIX, "SPC-02": FIX, "GDE-01": FIX, "GDE-02": FIX,
         "CQS-01": DECIDE, "CQS-02": DECIDE, "CQS-03": DESIGN, "CQS-04": DESIGN, "CQS-05": DESIGN,
         "CQS-06": INPUT, "CQS-07": INPUT, "INP-01": INPUT,
         "DSN-01": DESIGN, "DSN-02": DESIGN, "DSN-03": DESIGN, "DSN-04": DESIGN, "DSN-05": DESIGN, "DSN-06": DECIDE,
         "DSN-07": DESIGN, "DSN-08": DESIGN}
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
               "source 속성": "연결 속성", "target 속성": "연결 속성", "방향": "방향"}       # 관계 행 빈 칸 → 7절 칸


def located(f):
    """판정 지적의 첫 위치를 (머리말, 값) 으로. 풀지 못하면 ValueError(di.LocationError)."""
    return di.parse_location(di.split_locations(f["위치"])[0])


def element(f):
    return located(f)[1]


def row_of(rep, no, col, name):
    return next((r for _, r in rep.rows(no) if dri.same_name(dri.clean(dri.pick(r, col)), name)), None)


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
        found = [r for r in rows if all(dri.same_name(dri.clean(r.get(k, "")), v) for k, v in pairs)]
        if found:
            return found[0] if len(found) == 1 else None
    return None


def props_basis(rep, idx, f):
    """GOS61005·61010, 속성 표 없음: 그 개념(겹친 속성이면 그 속성)이 설계 속성 목록에 있으면 설계대로 적는 정비.
    6.1절 속성 수가 0이면 설계 변경."""
    head, v = located(f)
    design = rep.props()
    if head == "개념 › 속성":
        return FIX if any(dri.same_name(key, (v["concept"], v["name"])) for key in design) else None
    if head != "개념":
        return None
    row = row_of(rep, "6.1", "개념", v["name"])
    count = rep.int_cell(row, "속성 수") if row is not None else None
    return FIX if any(dri.same_name(c, v["name"]) for c, _ in design) and (count is None or count >= 1) else None


def blank_prop_basis(rep, idx, f):  # 속성 이름 빈칸: 정의 문서에 없는 그 개념의 설계 속성이 하나로 정해지면 정비
    v = element(f)
    el = idx.element_at(v["line"]) if v.get("line") else None
    block = el.parent if el is not None and el.kind == "속성" else el
    if block is None or block.kind != "개념":
        return None
    have = {dri.squeeze_name(p.name) for p in block.children if p.name}
    left = {p for c, p in rep.props() if dri.same_name(c, block.name) and dri.squeeze_name(p) not in have}
    return FIX if len(left) == 1 else None


def key_basis(rep, idx, f):  # GOS61008: 6.1절 식별 속성 칸이 속성 하나면 그것만 남기는 정비
    v = element(f)
    row = row_of(rep, "6.1", "개념", v.get("concept") or v.get("name"))
    keys = dri.identifier_props(dri.pick(row, "식별 속성")) if row else []     # 「없음(<까닭>)」은 속성이 없다(결정 198)
    return FIX if len(keys) == 1 else None


def link_join_of(row):
    """7절 행의 연결 속성 한 짝(dri.link_join). 행이 없거나, '없음' 류이거나, 한 짝 형식이 아니면 None(결정 267)."""
    if row is None:
        return None
    try:
        return dri.link_join(dri.pick(row, "연결 속성"))
    except dri.JoinCellError:
        return None


def join_basis(rep, idx, f):  # GOS61108·61110·61109·61111: 7절 그 관계 행의 연결 속성 칸이 한 짝으로 차 있으면 정비
    return FIX if link_join_of(relation_row(rep, *relation_of(idx, f))) else None


def link_key_basis(rep, idx, f):
    """C-15: 정의 문서 관계 행의 연결 속성이 7절 값과 다르면 7절 값으로 고치는 정비. 같으면
    연결 속성을 바꿔야 하므로 설계 변경."""
    name, source, target = relation_of(idx, f)
    join = link_join_of(relation_row(rep, name, source, target))
    have = next((r for r in idx.relations if (r.name, r.source, r.target) == (name, source, target)), None)
    if have is None or not join:
        return None
    return FIX if {dri.squeeze_name(j) for j in join} != {dri.squeeze_name(have.source_prop), dri.squeeze_name(have.target_prop)} \
        else None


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
    design, have = set(rep.col("6.1", "개념")), {dri.squeeze_name(c.name) for c in idx.concepts}
    ends = (dri.clean(row.get("출발", "")), dri.clean(row.get("도착", "")))
    return FIX if all(e and e in design and dri.squeeze_name(e) in have for e in ends) else None


def relation_basis(rep, idx, f):  # GOS61102: 7절에 그 양끝의 관계 이름이 하나 있으면 정비
    _, source, target = relation_of(idx, f)
    names = {dri.clean(r.get("관계", "")) for _, r in rep.rows("7")
             if dri.same_name(dri.clean(r.get("출발", "")), source) and dri.same_name(dri.clean(r.get("도착", "")), target)} - {""}
    return FIX if len(names) == 1 else None


def relation_row_basis(rep, idx, f):
    """관계 행 빈 칸: 발생 경로의 '빈 칸 …' 으로 빈 칸을 가려 빈 칸마다 7절 값이 있으면 정비."""
    m = re.search(r"빈 칸 ([^)]*)\)", f.get("발생 경로", ""))
    if not m:
        return None
    row = relation_row(rep, *relation_of(idx, f))
    for blank in (b.strip() for b in m.group(1).split(",")):
        col = BLANK_CELLS.get(blank)
        value = (row.get(col, "") if col in ("관계", "출발", "도착", "방향") else dri.pick(row, col)) if row and col else ""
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
                        code=OLD_OUTPUT_REGENERATE, hint=REGENERATE_HINT)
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


def file_name(path):
    """①·⑥ 요약 줄에 적는 파일 이름. 멈춤 글을 읽는 업무 담당자는 실행 폴더 구조를 볼 까닭이 없어 폴더 자리를 뗀다.
    경로가 필요한 쪽은 멈춤 질문 파일 design_report 칸과 --json detail 을 읽는다."""
    return "" if path is None else os.path.basename(str(path))


def shown_path(rep):
    """① 요약 「받은 입력」·역할 판정 행에 보이는 경로 글자를 정하는 함수 shown(raw, slot=False)를 돌려준다. 서버 절대 경로는
    보이지 않는다(작업목록 33-18). 스킬 기본 가이드(3절 문서 칸이나 판정 근거 '스킬 기본')는 「스킬 기본」, 실행 폴더(작업 폴더의 위 폴더)
    안이면 그 폴더 기준 상대 경로, 밖이면 파일 이름이고 slot 이면 문서 정보 표 입력 행 이름(자리)을 괄호로 붙인다. 이름이 같은
    다른 폴더의 문서는 상대 경로나 자리로 가린다. 사용자가 준 문서의 문서 정보 표 칸 경로는 스크립트가 읽으므로 그대로 둔다."""
    real = lambda raw: dri.nfc(os.path.realpath(rep.resolve(raw)))
    nos = skill_default_nos(rep)
    defaults = {real(raw) for no, raw, _ in rep.input_rows() if str(no) in nos}
    slots = {real(raw): label for label in INPUT_ROWS for raw in rep.info_paths(label)}
    root = dri.nfc(os.path.realpath(os.path.dirname(os.path.abspath(rep.folder))))

    def shown(raw, slot=False):
        full = real(raw)
        if raw == dri.SKILL_DEFAULT or full in defaults:
            return dri.SKILL_DEFAULT
        rel = os.path.relpath(full, root)
        if rel != os.pardir and not rel.startswith(os.pardir + os.sep):
            return rel.replace(os.sep, "/")
        return "%s(%s)" % (os.path.basename(full), slots[full]) if slot and full in slots else os.path.basename(full)
    return shown


def shown_cell(text, shown, slot=False):
    """설계 리포트 칸 글자의 경로를 shown 글자로 바꾼 글. 경로는 info_paths 처럼 백틱 안 글자(옵션 이름·자리 표시 빼고), 백틱이
    없으면 쉼표 앞 글자다. 옛 리포트의 스킬 기본 가이드 칸 「`경로`, 스킬 기본」도 「스킬 기본」 한 번만 적는다."""
    text = text or ""
    if "`" in text:
        out = re.sub(r"`([^`]+)`", lambda m: m.group(0) if re.fullmatch(r"\s*(?:-.*|<[^<>]+>)\s*", m.group(1))
                     else shown(m.group(1).strip(), slot), text)
    else:
        head, comma, tail = text.partition(",")
        out = text if dri.is_none(head) else shown(head.strip(), slot) + comma + tail
    return out.replace("%s, %s" % (dri.SKILL_DEFAULT, dri.SKILL_DEFAULT), dri.SKILL_DEFAULT)


FREE_HINT = "선택지로 풀리지 않으면 바라는 처리를 문장으로 적습니다"  # 「직접 입력」 받는 형식 안내는 칸이 아니라 이 한 줄
HOP_FREE_HINT = "그 질문에 쓸 상한을 1 이상 정수로 적습니다(보기 「3」)"   # ① 홉 수 항목의 「직접 입력」 받는 형식(결정 291 (가))
# ① 개별 확인 항목 글의 답하는 법에 붙이는 큰 답 풀이(결정 291 (나)). 큰 답 기호가 항목 선택지 기호와 겹치기 때문이다
S1_BIG_IN_ITEM = {"나": "항목과 상관없이 입력 문서를 더하거나 고치려면 열쇠를 비운 행에 큰 답 '나'를",
                  "다": "2절·3절을 바로잡으려면 큰 답 '다'를"}


def hop_item(stop, item):
    """① 홉 수 항목(열쇠 '홉 수:<CQ 번호>')인가(결정 275·291)."""
    return stop.get("stop") == "s1" and (dri.read_key(plain(item.get("key"))) or ())[:1] == (og.HOP_HEAD,)
BIG_ANSWERS = {"가": "이상 없음: 이대로 다음 단계로 갑니다. 한 건씩 정할 항목이 남았으면 이어서 하나씩 여쭙니다",
               "나": "입력 문서를 더하거나 고침: 바꿀 문서와 파일 경로를 함께 주세요. 바뀐 문서의 종류마다 영향받는 단계부터 "
                     "설계 리포트를 고쳐 다시 보여 드립니다. 문서의 역할이 바뀌면 ①부터 다시 해야 하는 까닭을 설명하고 다시 할지 "
                     "여쭙니다. 지난 답은 대상이 남은 것만 다시 씁니다",
               "다": "고칠 곳이 있음: 번호나 문장으로 주시면 그 자리만 고치고 다시 보여 드립니다"}
BIG_ANSWER_S1_NA = "입력 문서를 더하거나 고침: 바꿀 문서와 파일 경로를 함께 주세요. 바꾼 입력으로 ① 역할 가리기를 다시 합니다"
WORD_ANSWERS = {"질문": "설계를 묻는 말을 적으시면 설계는 바꾸지 않고 답한 뒤 이 물음을 다시 보입니다. 물음과 대답은 수정 요청서에 "
                      "남깁니다",
                "처음부터": "지금 입력으로 ① 역할 가리기부터 다시 합니다. 역할과 필수 CQ 기준을 다시 확인받고, 지난 답은 대상이 남은 것만 다시 씁니다",
                "중단": "실행을 끝냅니다"}
# ①·⑥ 큰 답 물음 글(결정 276). 앱이 문법 나무로 읽는 위 상수와 따로 둔다
BIG_QUESTION = {"s1": "위에 보인 문서 역할과 필수 CQ 기준대로 설계를 시작해도 될까요?",
                "s6": "위에 보인 설계안대로 정의 문서를 써도 될까요?"}
BIG_WHY = {"s1": "① 역할 가리기에서 정한 문서 역할, 필수 CQ 기준, 설계 옵션은 뒤 단계 설계 전체의 바탕이 됩니다. 설계를 시작한 "
                 "뒤에 이것을 바로잡으려면 ①부터 다시 해야 하므로 시작하기 전에 확인을 받습니다.",
           "s6": "확인을 받으면 이 설계안대로 정의 문서를 쓰고 검사합니다. 그 뒤에 바뀐 것은 설계 리포트에 적기만 하고 이 물음으로 "
                 "돌아와 다시 묻지 않으므로, 정의 문서를 쓰기 전에 확인을 받습니다."}
BIG_REASON_NONE = "스킬이 따로 여쭐 항목이 없습니다. 위 목록에서 고칠 곳이 보이지 않으면 '가'로 다음 단계로 갑니다."
BIG_REASON_LEFT = ("한 건씩 정할 항목이 %d건 남았습니다. '가'를 고르시면 이어서 하나씩 여쭙니다. 「남은 항목 추천대로」는 그 "
                   "항목을 사람 확인 없이 항목마다 위에 보인 추천으로 정하므로 추천하지 않습니다.")
BIG_REASON_LOST = ("대상이 사라져 적용하지 못한 지난 답이 %d건 있습니다. '가'로 넘어가면 그 답은 적용하지 않은 채 남고, 바뀐 설계에 "
                   "다시 주려면 '다'로 고칠 곳을 알려 주셔야 합니다.")
BIG_REASON_HELD = "그 가운데 %d건(%s)은 「남은 항목 추천대로」로도 정하지 않고 한 건씩 여쭙니다."
# 추천대로 정하지 않는 까닭. 사람 관계 확인, 원천 확인 잃음(추천 '다'), 조건 추천, 값·파일·직접 입력을 받거나 사람만 정하는 추천
HELD_WHY = ("사람이 정해야 하는 항목(사람 관계 확인, 빼면 필수 CQ가 답 요소나 경로를 잃는 원천 확인)이거나 추천이 하나로 정해지지 "
            "않은 항목(조건이 붙은 추천, 값·파일·직접 입력을 받거나 사람만 고를 수 있는 선택지를 추천한 항목)")
HELD_TEXT = "다만 %d건(%s)은 " + HELD_WHY + "이라 추천대로 정하지 않고 한 건씩 다시 여쭙니다"
HELD_ROW = "「남은 항목 추천대로」: 이 항목은 추천대로 정하지 않고 한 건씩 다시 여쭙니다"   # ①·⑥ 요약 남은 항목 아래 줄
REST_NONE_TEXT = "「남은 항목 추천대로」로는 답할 수 없습니다. %s 모두 " + HELD_WHY + "이라 한 건씩 다시 여쭙니다"
BIG_WHEN = ("적용하지 못한 지난 답을 다시 주지 않아도 되면", "그 답을 바뀐 설계에 다시 주려면")
SUMMARY_ROWS = ("개념", "관계", "확인 필요 사항", "제외 항목", "입력 문서 간 불일치")  # ⑥ 요약에 옮기는 2절 행
INCREMENT_HEAD = "CQ 문서 변경을 설계 리포트만 고쳐 반영했습니다(①~⑤는 다시 하지 않았습니다)."  # 증분 반영 뒤 다시 보인 ⑥ 머리 첫 줄
LOST = "적용 안 됨(대상이 사라짐)"  # 12절 적용 상태. 이 행은 ⑥ 요약에 함께 그림


def big_ask(rep, stop):
    """①·⑥ 큰 답 물음 칸 {question, why, recommend, recommend_reason}(결정 276). 추천은 '가'이고, ⑥ 설계 리포트 12절에 대상이
    사라져 적용하지 못한 지난 답이 있으면 조건 추천 둘(가·다)이다. 까닭 글은 남은 항목 수 n 과 그 지난 답 수 m 으로 정한다."""
    mark, n = stop.get("stop"), len(as_list(stop.get("remaining")))
    m = sum(1 for _, r in rep.rows("12") if dri.clean(dri.pick(r, "적용 상태")).startswith(LOST)) if mark == "s6" else 0
    if m:
        recommend = [{"when": BIG_WHEN[0], "choice_id": "가"}, {"when": BIG_WHEN[1], "choice_id": "다"}]
        reason = BIG_REASON_LOST % m + (" " + BIG_REASON_LEFT % n if n else "")
    else:
        recommend = [{"when": "", "choice_id": "가"}]
        reason = BIG_REASON_LEFT % n if n else BIG_REASON_NONE
    held = rest_held(stop)
    if held and n:
        reason += " " + BIG_REASON_HELD % (len(held), ", ".join(held))
    return {"question": BIG_QUESTION[mark], "why": BIG_WHY[mark], "recommend": recommend, "recommend_reason": reason}


def fill_big(rep, data):
    """검사를 지난 멈춤 질문 파일의 big 칸. ①·⑥ 큰 답 파일(upper[] 0건)이면 big_ask 로 덮어쓰고, 그 밖의 파일이면 지운다(결정 276)."""
    if data.get("stop") in BIG_QUESTION and as_list(data.get("upper")) == [] and isinstance(data.get("upper"), list):
        data["big"] = big_ask(rep, data)
    else:
        data.pop("big", None)
    return data


def stop_lines(stop):
    """멈춤 질문 파일 칸을 정해진 차례와 꼬리표로 그린 줄. 개별 확인 항목 파일은 질문 → 질문 의도 → 용어 풀이 →
    선택지마다(기호·이름, (추천)·(기본값), 영향, 선택지 근거, 장점, 리스크, 받는 형식 안내) → 추천과 추천 까닭 → 답하는 법,
    큰 답 파일(upper[] 0건)은 big 칸의 질문 → 질문 의도 → 추천 → 추천 까닭 뒤에 답하는 법을 그리고(추천한 큰 답 줄 이름
    뒤에 ' (추천)'), 답 '다' 아래에 examples_for_edit[] 문장을 「예:」로 그린다(결정 276). 큰 답 '나'
    글은 ①과 ⑥이 다르다. 30줄이 넘어도 한 줄 요약으로 바꾸지 않고 wrap 으로 줄을 나눈다. 버리는 글자는 없다."""
    accept = [a for a in as_list(stop.get("accept")) if isinstance(a, str)]
    left = len(as_list(stop.get("remaining")))
    item = next((u for u in as_list(stop.get("upper")) if isinstance(u, dict)), None)
    lines = []
    if item is None:
        answers = {**BIG_ANSWERS, "나": BIG_ANSWER_S1_NA} if stop.get("stop") == "s1" else BIG_ANSWERS
        big = stop.get("big") if isinstance(stop.get("big"), dict) else None
        picked = set()
        if big:     # 결정 276: 큰 답 물음의 질문·질문 의도·추천·추천 까닭
            recs = [r for r in as_list(big.get("recommend")) if isinstance(r, dict)]
            picked = {r.get("choice_id") for r in recs}
            name = lambda a: answers.get(a, "").split(":", 1)[0]
            lines += ["질문: %s" % plain(big.get("question")), "질문 의도: %s" % plain(big.get("why"))]
            if len(recs) == 1 and not plain(recs[0].get("when")).strip():
                lines.append("추천: %s. %s" % (plain(recs[0].get("choice_id")), name(recs[0].get("choice_id"))))
            else:
                lines.append("추천")
                lines += ["  %s: %s. %s" % (plain(r.get("when")), plain(r.get("choice_id")), name(r.get("choice_id"))) for r in recs]
            lines.append("추천 까닭: %s" % plain(big.get("recommend_reason")))
        lines.append("답하는 법: 아래 가운데 하나로 답해 주세요")
        for a in (a for a in accept if a in answers):
            head, colon, tail = answers[a].partition(":")
            lines.append("  %s. %s" % (a, "%s (추천):%s" % (head, tail) if a in picked and colon else answers[a]))
            if a == "다":
                lines += ["    예: %s" % e for e in as_list(stop.get("examples_for_edit")) if isinstance(e, str)]
        rest = "개별 확인 항목 %d건을" % left
    else:
        choices = [c for c in as_list(item.get("choices")) if isinstance(c, dict)]
        lines += question_lines(stop, item)
        lines.append("답하는 법: 선택지 기호(%s) 가운데 하나로 답해 주세요" % "·".join(plain(c.get("id")) for c in choices))
        big_help = [S1_BIG_IN_ITEM[a] for a in ("나", "다") if a in accept] if stop.get("stop") == "s1" else []
        if big_help:        # 결정 291 (나)
            lines.append("  %s 적습니다. 위 선택지 기호와 다른 답입니다" % ", ".join(big_help))
        rest = "이 항목과 남은 항목 %d건을" % left
    rest_text = "%s 모두 항목마다 보인 추천대로 정합니다" % rest
    held = rest_held(stop)
    if held:     # 답 대조가 이 항목을 추천으로 정하지 않는다(rest_held, 설계 문서 19 15.4.1절)
        rest_text += ". %s" % HELD_TEXT % (len(held), ", ".join(held))
    words = {**WORD_ANSWERS, REST: rest_text}
    lines += ["  「%s」: %s" % (a, words[a]) for a in accept if a in words]
    if left and accept and REST not in accept and stop.get("stop") in STAGE_END + ("s1", "s6"):     # fill_accept 가 all_recheck 로 뺐다
        lines.append("  " + REST_NONE_TEXT % ("이 항목과 남은 항목 %d건이" % left if item else "남은 항목 %d건이" % left))
    return [part for ln in "\n".join(lines).split("\n") for part in wrap(ln)]


def question_lines(stop, item):
    """개별 확인 항목 한 건(지금 항목이나 남은 항목 행)의 물음 줄. 질문 → 질문 의도 → 용어 풀이 → 선택지마다(기호·이름과
    (추천), 영향, 선택지 근거, 장점, 리스크, 받는 형식) → 추천 → 추천 까닭 차례다. 개별 확인 항목 파일과 ①·⑥ 요약의 남은
    항목 목록이 같은 함수로 그린다(작업목록 33-19). 버리는 칸은 없다."""
    choices = [c for c in as_list(item.get("choices")) if isinstance(c, dict)]
    recs = [r for r in as_list(item.get("recommend")) if isinstance(r, dict)]
    names = {c.get("id"): plain(c.get("label")) for c in choices}
    picked = {r.get("choice_id") for r in recs}
    lines = ["질문: %s" % plain(item.get("question")), "질문 의도: %s" % plain(item.get("why")), "용어 풀이"]
    lines += ["  %s: %s" % (plain(g.get("term")), plain(g.get("meaning")))
              for g in as_list(item.get("glossary")) if isinstance(g, dict)]
    lines.append("선택지")
    for c in choices:
        lines += ["  %s. %s%s" % (plain(c.get("id")), names[c.get("id")], " (추천)" if c.get("id") in picked else ""),
                  "    영향: %s" % plain(c.get("effect")), "    선택지 근거: %s" % plain(c.get("reason")),
                  "    장점: %s" % plain(c.get("pros")), "    리스크: %s" % plain(c.get("risks"))]
        if c.get("label") == FREE_INPUT:
            lines.append("    받는 형식: %s" % (HOP_FREE_HINT if hop_item(stop, item) else FREE_HINT))
        elif c.get("takes") in ("value", "file"):
            lines.append("    받는 형식: %s" % plain(c.get("takes_hint")))
    if len(recs) == 1 and not plain(recs[0].get("when")).strip():
        lines.append("추천: %s. %s" % (plain(recs[0].get("choice_id")), names.get(recs[0].get("choice_id"), "")))
    else:
        lines.append("추천")
        lines += ["  %s: %s. %s" % (plain(r.get("when")), plain(r.get("choice_id")), names.get(r.get("choice_id"), ""))
                  for r in recs]
    lines.append("추천 까닭: %s" % plain(item.get("recommend_reason")))
    return lines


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
    """큰 답 파일 remaining[] 의 (행 목록, 개별 확인 항목 줄). 항목마다 key·제목 줄 아래에 한 건씩 물을 때와 같은 물음 줄
    (question_lines: 질문, 질문 의도, 용어 풀이, 선택지마다 (추천)·영향·선택지 근거·장점·리스크·받는 형식, 추천, 추천 까닭)을
    모두 그리고, 「남은 항목 추천대로」로 정하지 않는 항목(rest_held)에는 그 사실을 한 줄 더 적는다(작업목록 33-19)."""
    items = [r for r in as_list(stop.get("remaining")) if isinstance(r, dict)]
    held = set(rest_held(stop))
    out = ["%s %d건" % (ITEM_LIST, len(items))]
    for r in items:
        out.append("  %s  %s" % (plain(r.get("key")), plain(r.get("title"))))
        out += ["    " + ln for ln in question_lines(stop, r)]
        if key_text(r.get("key")) in held:
            out.append("    " + HELD_ROW)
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
    """⑥ 요약 '정한 관계'. 7절 행마다 「관계: 출발 → 도착, 연결 속성 …, 방향 …(방향 근거), 관계유형 …, 근거 CQ …」 한 줄.
    짝 관계는 이름이 달라 두 줄이고 짝 관계 이름은 적지 않는다."""
    return ["    %s: %s → %s, 연결 속성 %s, 방향 %s(%s), 관계유형 %s, 근거 CQ %s"
            % (cell_of(r, "관계"), cell_of(r, "출발"), cell_of(r, "도착"), cell_of(r, "연결 속성"),
               said(dri.clean(r.get("방향", ""))), said(dri.clean(r.get("방향근거", ""))), cell_of(r, "관계유형"),
               cell_of(r, "근거 CQ"))
            for _, r in rep.rows("7") if not dri.is_none(dri.pick(r, "관계"))]


def optional_pathless_lines(rep):
    """⑥ 요약 '경로가 없는 필수 아닌 CQ'(결정 215 사). 필수가 아닌 CQ 가운데 5.1절 응답 경로가 '경로 없음'인 CQ와 그 칸
    글이다. 일괄 확인 항목 열쇠(batch_keys)에는 넣지 않는 알림 목록이다."""
    required = dri.required_cqs(rep)
    return ["    %s: %s" % (cell_of(r, "CQ"), cell_of(r, "응답 경로")) for _, r in rep.rows("5.1")
            if dri.clean(dri.pick(r, "응답 경로")).startswith(dri.NO_PATH)
            and dri.cq_number(dri.pick(r, "CQ")) not in required]


def stage6_summary(rep, stop):
    """⑥ 요약. 설계 리포트(파일 이름·2절·6.1절·7절·8절·9.1절·9.2절·11절·12절과 회차 사본)와 큰 답 파일의 remaining[](key·제목·
    선택지)에서 그린다. '목록으로 확인할 항목'은 2절 행 아래에 목록마다 항목을 모두 그리고 건수로 접지 않는다.
    '이번에 바뀐 것'에 12절 증분 반영 행(increment_row)이 있으면(증분 반영 바로 뒤 다시 보인 ⑥) 머리 첫 줄이
    INCREMENT_HEAD 다. 그 뒤 답 '다'로 다시 보인 ⑥에는 그리지 않는다. 첫머리 '이번에 바뀐 것'과 대상이 사라진 지난 답은
    12절 No.를 가리키는 색인으로 그린다."""
    items, lines = item_lines(stop)
    moved = changed_rows(rep)
    changed = ["  No.%s %s: %s%s" % (no, cell_of(r, "대상"), cell_of(r, "고른 값"),
                                     "" if dri.is_none(dri.pick(r, "연쇄 대상")) else ", 함께 바뀐 요소 %s" % cell_of(r, "연쇄 대상"))
               for no, r in moved if not batch_row(r)]   # 일괄 승인 행은 승인 기록이라 바뀐 것에 넣지 않는다(결정 206)
    lists = (("정한 개념", concept_lines(rep)), ("정한 관계", relation_lines(rep)),
             ("확인이 필요한 사항", report_lines(rep, "8", "대상 항목", "미확인 내용")),
             ("제외한 항목", report_lines(rep, "9.1", "항목", "제외 사유")),
             ("두지 않은 중간 개념", report_lines(rep, "9.2", "대상", "미충족 조건")),
             ("문서끼리 어긋나 정한 자리", report_lines(rep, "11", "항목", "처리")),
             ("대상이 사라져 적용하지 못한 지난 답", ["    No.%s %s" % (no, cell_of(r, "대상")) for no, r in rep.rows("12")
                                                      if dri.clean(dri.pick(r, "적용 상태")).startswith(LOST)]),
             ("경로가 없는 필수 아닌 CQ", optional_pathless_lines(rep)))
    head = [INCREMENT_HEAD] if any(increment_row(r) for _, r in moved) else []
    head += [file_name(rep.path), said("설계안 확인: %s" % rep.summary_value("설계안 확인"))]
    body = ["이번에 바뀐 것 %d건" % len(changed)] + changed if changed else []
    body += ["다음에 쓸 정의 문서: %s" % file_name(rep.info_path("정의 문서"))] + lines
    body += ["목록으로 확인할 항목"] + ["  %s: %s" % (name, said(dri.clean(rep.summary_value(name))))
                                       for name in SUMMARY_ROWS if rep.summary_has(name)]
    for title, rows in lists + tuple(og.six_lists(rep)):
        body += ["  %s %d건" % (title, len(rows))] + rows if rows else []
    return laid(head + body)


def role_line(row, shown):
    """설계 리포트 3절 역할 판정 표 한 행. 문서 칸 경로는 shown 글자(자리 함께)로 그린다. 비고가 「-」·「해당 없음」이면 비고를
    싣지 않는다."""
    role, basis, note = (said(dri.clean(dri.pick(row, name))) for name in ("역할", "판정 근거", "비고"))
    doc = said(dri.clean(shown_cell(dri.pick(row, "문서"), shown, slot=True)))
    line = "    %s. %s  %s  근거: %s" % (dri.clean(row.get("no.", "")), role, doc, basis)
    return line if dri.is_none(note) else "%s  비고: %s" % (line, note)


OPTION_ROWS = (og.opt.SOURCE_ROW, og.opt.HOPS_ROW)  # ① 요약 '받은 입력'에 옮기는 2절 옵션 두 행(결정 144)


def option_line(rep, name, requested):
    """① 요약 '받은 입력'의 2절 옵션 한 줄. 출처는 업무 말로 바꿔 그린다(작업목록 47-5-3). 승인 요청으로 정한 옵션
    (og.requested_options)이면 ①에서 바꾸지 않는 까닭과 바꾸는 길을 붙이고, 원천 참고 범위인데 원천 역할 문서가 없으면 그
    사실도 알린다. 그 옵션에는 OPTION_ITEM 을 두지 않는다(결정 252)."""
    value = og.opt.card_text(dri.clean(rep.summary_value(name)))
    key = og.opt.KEY_OF_ROW[name]
    if key in requested:
        asked, rid = requested[key]
        value += (". 생성부터 다시 하기로 승인한 옵션 변경 요청 %d로 정한 값이라 이 차수에서는 바꾸지 않는다. 바꾸려면 이 차수를 "
                  "마친 뒤 옵션 변경 요청을 새로 낸다" % rid)
        if key == "source_use" and no_source(rep, asked):
            value += ". 원천 역할 문서가 없어 참고할 원천이 없다"
            if og.opt.SOURCE_USE[asked].asks_missing:
                value += ". 만드는 요소가 모두 원천에 없는 요소가 되어 ③~⑤ 끝에서 남길지 묻는다"
    if name != og.opt.HOPS_ROW:
        return value
    asked = [k.split(":", 1)[1] for k in og.hop_pick_keys(rep)]     # 결정 275
    return value + (". CQ 문서가 홉 수 조건을 적은 질문은 그 조건을 따른다. 조건이 이 값과 다른 질문 %d건(%s)은 개별 확인 항목에서 "
                    "묻는다" % (len(asked), ", ".join(asked)) if asked else ". CQ 문서가 홉 수 조건을 적은 질문은 그 조건을 따른다")


def stage1_summary(rep, stop):
    """① 요약. ⑥과 같은 두 묶음이다. 개별 확인 항목은 큰 답 파일의 remaining[](key·제목·선택지), 일괄 확인 항목은
    '받은 입력'(문서 정보 표의 입력 행과 산출물 행, 작업 폴더)과 설계 리포트 3절 역할 판정 표(판정 근거 칸이 있는 표)의
    행이다. 머리 줄에는 설계 리포트 파일 이름과 4절 필수 CQ 기준 줄을 모두 둔다(① 멈춤 검사가 한 줄인지 센다). --render-stage6
    길은 ① 멈춤 검사를 거치지 않으므로 줄이 없으면 파일 이름만 둔다. 목록을 건수로 접거나 줄 끝을 자르지 않는다."""
    _, lines = item_lines(stop)
    roles = [row for _, row in rep.rows("3", col="판정 근거")]
    body = lines + ["목록으로 확인할 항목", "  받은 입력"]
    shown = shown_path(rep)
    body += ["    %s: %s" % (name, said(dri.clean(shown_cell(rep.info[name], shown)))) for name in RECEIVED_ROWS if name in rep.info]
    requested = og.requested_options(rep)
    body += ["    %s: %s" % (name, said(option_line(rep, name, requested))) for name in OPTION_ROWS if rep.summary_has(name)]
    body += ["    작업 폴더: %s" % shown(rep.folder), "  역할 판정 %d건" % len(roles)] + [role_line(r, shown) for r in roles]
    unlisted = stage1_unlisted(rep)
    if unlisted:  # 사람이 물음마다 'CQ 아님'·'명세에 더함'·'이번 범위에서 제외된 CQ'를 정한다(결정 246, reading-input-documents.md 2장)
        answered = answered_unlisted(rep)   # 같은 CQ 문서에서 앞 회차 답이 있는 물음은 그 답을 붙인다(결정 333)

        def carried(q):
            got = answered.get(dri.stop_key(UNLISTED_KEY % (q["문서"], q["줄"])))
            return "" if got is None else " (앞 회차 답 '%s', 12절 No.%s)" % (got[1], got[0])
        body += ["  %s %d건" % (UNLISTED, len(unlisted))] + ["    %s %d줄 「%s」%s" % (q["문서"], q["줄"], q["글"], carried(q))
                                                             for q in unlisted]
        if answered:
            body.append("  앞 회차 답이 있는 물음은 그 답을 그대로 쓴다. 바꾸려면 큰 답 '다'에서 그 물음과 새 값을 밝힌다")
    found = dri.spec_lines(rep, dri.BASIS_HEAD)  # --render-stage6 길은 검사를 거치지 않아 줄이 없을 수 있음
    return laid([file_name(rep.path)] + [said(ln[2:]) for ln in found] + body)


SUMMARIES = {"s1": stage1_summary, "s6": stage6_summary}  # 큰 답 파일(upper[] 0건)에서 큰 답 물음 앞에 그리는 요약
BOUNDARY_GO = "다음 단계로 감: %s 단계를 시작합니다"


def boundary_lines(stop):
    """경계 멈춤 파일(stop bd)의 대화 글. 마친 걸음과 관문 결과, 멈춘 까닭, 미리 채움 기록(모두), 답하는 법을 그린다. 걸음
    이름은 단계 계약 표 1.1절 문구에서 「 시작」 앞 글이다. 사람에게 보이는 글은 dialog-output.md 1장 대응표의 업무 말(단계,
    단계 끝 검사, 단계 사이 멈춤)로 쓴다(작업목록 33-18)."""
    names = {s.key: "%s %s" % (s.mark, s.phrase.split(" 시작")[0]) for s in sc.load().steps}
    marks = {s.key: s.mark for s in sc.load().steps}
    boundary = stop.get("boundary") if isinstance(stop.get("boundary"), dict) else {}
    gate = stop.get("gate") if isinstance(stop.get("gate"), dict) else {}
    after, nxt = boundary.get("after"), boundary.get("next")
    lines = ["[단계 사이 멈춤 %s→%s] %s 단계를 마쳤습니다. %s 단계 끝 검사(%d건)를 지났습니다."
             % (marks.get(after, after), marks.get(nxt, nxt), names.get(after, after), marks.get(after, after),
                len(as_list(gate.get("checks")))),
             "단계 사이 멈춤 정책이나 다음 단계 사이 멈춤 요청으로 %s 단계를 시작하기 전에 멈췄습니다." % names.get(nxt, nxt)]
    prefilled = [p for p in as_list(gate.get("prefilled")) if isinstance(p, dict)]
    if prefilled:
        lines.append("아직 시작하지 않은 단계가 맡는 칸에 글이 있습니다(미리 채움 %d건). 판정은 바꾸지 않고 기록만 합니다." % len(prefilled))
        lines += ["  %s절 %s 칸 '%s' 행(%s줄), 맡는 단계 %s" % (p.get("절"), p.get("칸"), p.get("행"), p.get("줄"),
                                                         names.get(p.get("걸음"), p.get("걸음")))
                  for p in prefilled]
    accept = [a for a in as_list(stop.get("accept")) if isinstance(a, str)]
    lines.append("답하는 법: 아래 가운데 하나로 답해 주세요")
    if "가" in accept:
        lines.append("  가. %s" % BOUNDARY_GO % names.get(nxt, nxt))
    lines += ["  「%s」: %s" % (a, WORD_ANSWERS[a]) for a in accept if a in WORD_ANSWERS]
    return [part for ln in "\n".join(lines).split("\n") for part in wrap(ln)]


def render_stage6(rep, stop):
    """멈춤 질문 파일 칸에서 대화 글을 그린다. ①·⑥에서 큰 답을 묻는 파일(stop s1·s6, upper[] 0건)은 설계 리포트에서 그린
    요약 뒤에 큰 답 물음을 붙인다. 요약은 멈춤 질문 파일 칸에 두지 않는다. 실행 환경(입력 목록 파일 env)과 상관없이 같은
    글을 그리고, 자르거나 접지 않는다."""
    if stop.get("stop") == BOUNDARY:
        return "\n".join(boundary_lines(stop))
    lines = stop_lines(stop)
    if stop.get("stop") in SUMMARIES and not as_list(stop.get("upper")):
        lines = SUMMARIES[stop["stop"]](rep, stop) + [""] + lines
    return "\n".join(lines)


def report_sha12(path, writes):
    """writes 를 모두 한 뒤의 설계 리포트 해시. 관문 1이 CQ 확인 값을 쓰기로 정했으면 그 글의 해시다."""
    texts = [w.content for w in writes if w.kind == "cq_values" and w.path == path]
    return dri.sha12_text(texts[-1]) if texts else sha12(path)


def json_text(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def same_bytes(path, text):
    """path 의 바이트가 write_text 로 text 를 쓴 바이트와 같은가. 읽지 못하면 다르다고 본다."""
    try:
        with open(path, "rb") as f:
            return f.read() == text.encode("utf-8")
    except OSError:
        return False


def copy_into(path, source):
    """source 를 path 에 바이트 그대로 남긴다. 같은 폴더의 임시 파일에 복사한 뒤 바꿔 넣는다. 반쯤 쓴 회차 사본이 마지막
    회차 사본으로 남으면 다음 검사가 회차를 잘못 세기 때문이다."""
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".round-copy-", suffix=".md", dir=os.path.dirname(os.path.abspath(path)))
        os.close(fd)
        shutil.copy(source, tmp)
        os.replace(tmp, path)
    except OSError:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)
        raise


def remove_tree(path, _content):
    shutil.rmtree(path)


WRITERS = {  # 쓰기 종류 → (쓰는 함수(경로, 내용), 쓰지 못했을 때 멈춤 글). 쓰지 못하면 종료 코드 4
    "cq_values": (write_text, "설계 리포트에 CQ 확인 값을 쓰지 못했다"),
    "stop_text": (write_text, "멈춤 질문 파일에 대화 글을 쓰지 못했다"),
    "input_map": (write_text, "바꿀 입력 대응표를 쓰지 못했다"),
    "progress": (pg.write_state, "진행 상태 파일에 이 멈춤을 적지 못했다"),
    "round_copy": (copy_into, "회차 사본을 남기지 못했다"),
    "remove_copies": (remove_tree, "입력 사본 폴더를 지우지 못했다"),
    "restore_point": (rp.stop_point, "멈춤 되돌림 지점을 남기지 못했다"),
    "drop_request": (lambda path, _content: pg.drop_request(path), "다음 단계 사이 멈춤 요청 파일을 지우지 못했다"),
}


def apply_writes(writes):
    """judge 가 정한 쓰기를 차례대로 한다. 한 건이라도 쓰지 못하면 뒤 건은 하지 않고 출력 쓰기 실패로 멈춘다."""
    for kind, path, content in writes:
        write, failed = WRITERS[kind]
        try:
            write(path, content)
        except (OSError, pg.WriteFail) as e:
            raise OutputFail(failed, detail=str(e))


# ── 실행 ─────────────────────────────────────────────────────────────────────

def parse_args():
    ap = argparse.ArgumentParser(
        description="설계 리포트가 다음 단계로 가도 되는지 가리는 단계 끝 검사. 규칙 번호를 내지 않는다.")
    ap.add_argument("report", help="설계 리포트")
    ap.add_argument("--stage", choices=STAGES, required=True,
                    help="설계: ⑥ 설계안 확인 앞 단계 끝 검사, 확인: ⑦ 정의 문서 쓰기 앞 단계 끝 검사, 검증뒤: 검증 분석 앞 단계 끝 검사, "
                         "멈춤: 멈춤 질문 파일 검사와 그리기")
    ap.add_argument("--definition", metavar="파일", help="정의 문서. '--stage 검증뒤'에서 반드시 준다")
    ap.add_argument("--stop-file", metavar="파일",
                    help="멈춤 질문 파일(<이름>-멈춤-<stop>-<seq>.json). '설계'에서 칸과 설계 리포트 해시를 대조하고, "
                         "'확인'에서 개별 확인 항목이 있는지 보며, '멈춤'에서 칸을 검사하고 그린다")
    ap.add_argument("--answers", metavar="답데이터",
                    help="멈춤 답 데이터. '--stage 멈춤'에서만 준다. 고른 값·선택지가 요구한 값과 파일·'stop'·'seq'·"
                         "설계 리포트 해시를 지금 멈춤 질문 파일과 대조한다. 답 '나' 행이면 바꿀 입력(inputs[])도 대조하고, "
                         "지나면 바꿀 입력 대응표(<이름>-입력대응-<stop>-<seq>.json)를 작업 폴더에 쓴다")
    ap.add_argument("--last-confirmed", metavar="파일",
                    help="마지막 확인 회차 사본. '검증뒤'에서 확인 뒤 바뀐 이름이 2절에 적혔는지 대조한다")
    ap.add_argument("--envelope", metavar="답데이터",
                    help="받는 쪽이 검증 분석 결과에서 고른 지적의 답 데이터. '--stage 검증뒤 --findings'와 함께 주고, 'stop'·"
                         "'seq'·'analysis_sha12'·'rows[].key'를 '--findings'로 받은 검증 분석 결과와, 'design_report_sha12'를 "
                         "설계 리포트와 대조한다")
    ap.add_argument("--allow-input-change", action="store_true",
                    help="'검증뒤'에서 CQ 문서 밖 입력(참고 문서·스타일 가이드·서식 가이드)의 해시가 다르거나 파일이 없어도 "
                         "멈추지 않고 'changed_inputs'에 낸다. CQ 문서 해시가 다르면 그대로 GATE_CQ_HASH 다")
    ap.add_argument("--findings", metavar="파일",
                    help="검증 분석 결과. '검증뒤' 끝에서 Error·Warning 지적마다 수정 성격을 갈라 'nature' 칸에 낸다. "
                         "지적의 규칙이 규칙 목록에 없거나 '사용'이 아니면 멈춘다")
    ap.add_argument("--external", action="store_true",
                    help="검증만 모드의 외부 수정 자리에서 부른다. '검증뒤'에서 설계 차이가 있으면 검사하지 않고 멈춘다")
    ap.add_argument("--diff", metavar="파일",
                    help="같은 차수의 앞 회차 사본이나 증분 앞 사본. 지금 판본과의 차이를 건수 줄과 바뀐 곳마다 한 줄로 낸다. "
                         "단계 끝 검사 판정에는 영향이 없다")
    ap.add_argument("--render-stage6", action="store_true",
                    help="칸 형만 세고 멈춤 질문 파일로 출력을 다시 그린다. 형이 어긋나면 그리지 않고 종료 코드 1로 끝난다. "
                         "'--stop-file'이 있어야 한다")
    ap.add_argument("--json", action="store_true", help="표준 출력에 JSON 하나를 낸다")
    args = ap.parse_args()
    if args.answers and args.stage != "멈춤":
        ap.error("'--answers'는 '--stage 멈춤'과 함께 준다")
    if args.envelope and not (args.stage == "검증뒤" and args.findings):
        ap.error("'--envelope'는 '--stage 검증뒤'와 '--findings'와 함께 준다")
    if args.allow_input_change and args.stage != "검증뒤":
        ap.error("'--allow-input-change'는 '--stage 검증뒤'와 함께 준다")
    return args


def judge(args, writes):
    """관문을 판정한 Result. 판정을 지나 할 쓰기는 하지 않고 writes 에 차례대로 더한다. 설계 리포트 해시와 그 해시를
    견주는 판정은 그 쓰기를 모두 한 뒤의 파일을 기준으로 낸다."""
    rep = read_report(args.report, "설계 리포트를")
    res = Result(args.stage)
    if args.stage == "설계" and og.round_mode(rep) == og.ROUND_APPLY:
        res.next = NEXT["확인"]     # --apply 가 낸 차수의 관문 1. --apply 는 ⑥을 열지 않는다(결정 360)
    res.detail["설계 리포트"] = args.report
    if args.diff:
        res.detail["설계 차이"] = diff_line(read_report(args.diff, "앞 회차 사본을"), rep)
    if args.stage == "설계":
        check_round_copies(rep)
        check_waiting(rep, res)
        check_pattern_basis(rep, res, args.stage)
        sg.judge(args.report, sg.LAST_DESIGN_STEP, rep=rep, res=res, args=args)  # ①~⑤ 출구 관문 검사
        sg.run_checks(sg.DESIGN_GATE_EXTRA, rep, res, args)  # ⑥ 안에서 쓴 2절 건수
        gate.check_apply_approvals(rep, res)  # --apply 차수만. 생성 차수는 ⑥에서 묻는다(설계 문서 19 15.4절)
        rep, filled = plan_cq_values(rep, args.report, writes) if has_cq_spec(rep) else (rep, False)
        check_cq_filled(rep, res, filled)
        if args.stop_file:
            check_stop_file(rep, res, args.stop_file, report_sha12(args.report, writes))
    elif args.stage == "확인":
        check_confirm_stage(rep, res, args)
        check_personal_data(rep, res)
    elif args.stage == "멈춤" and args.stop_file and args.answers and reshown_cancel(args.stop_file, args.answers):
        check_reshown_cancel(rep, res, args, writes)
    elif args.stage == "멈춤":
        if not args.stop_file:
            raise InputStop("검사할 멈춤 질문 파일이 없다", detail="--stop-file")
        stop = check_stop_file(rep, res, args.stop_file, report_sha12(args.report, writes))
        if stop.get("stop") == "s1" and check_cq_spec(rep, res):  # ①에서 사람이 명세에 없는 물음을 본다
            check_cq_quotes(rep, res)
        progress = check_open_step(res, stop, args.stop_file, args.answers)
        stale = next((m for m in res.mismatches if m.get("자리") == STOP_HASH), None)
        command = stale and restore_command(stop, args.stop_file, args.answers)
        if command:   # 답을 반영하다 끊겨 리포트 해시가 달라졌다(18a 설계 문서 3.8절)
            stale["할 일"] = RESTORE_TODO % command
        waiting = None if res.blocked() or args.answers else waiting_state(res, progress, args.stop_file)
        if not res.blocked():
            fill_accept(rep, stop)
            fill_big(rep, stop)
            stop["text_md"] = res.detail["text_md"] = render_stage6(rep, stop)
            text = json_text(stop)
            if not same_bytes(args.stop_file, text):  # 같은 글을 다시 쓰면 수정 시각만 바뀌어 부르는 쪽이 답한 멈춤을 새 멈춤으로 읽는다
                writes.append(Write("stop_text", args.stop_file, text))
            if args.answers:
                got = check_answers(rep, stop, args.stop_file, args.answers)
                res.detail["답 데이터"] = got
                if "입력 바꿈" in got:
                    writes.append(input_map(rep, stop, args.stop_file, got["입력 바꿈"]))
                    res.detail["입력 대응표"] = writes[-1].path
                state = answered_state(res, progress, args.stop_file)
                if state is not None:
                    writes.append(Write("progress", progress, state))
            else:  # 그린 글을 쓴 뒤에 적어 waiting_file 이 글이 든 파일만 가리키게 한다
                state, before = waiting
                target = round_copy_target(rep, stop, args.stop_file, before)
                writes.append(Write("progress", progress, dict(state)))
                res.detail[PROGRESS_KEY] = progress
                if target:
                    writes.append(Write("round_copy", target, rep.path))
                    res.detail[ROUND_COPY] = target
                    # 사본을 남긴 뒤에 적어야, 사본을 쓰다 멈춘 검사를 다시 돌릴 때 앞 회차 사본을 덮어쓰지 않는다
                    writes.append(Write("progress", progress, {**state, ROUND_COPY_OF: os.path.basename(args.stop_file)}))
                if rp.wants_stop_point(stop.get("stop"), state):  # 앞 쓰기를 마친 디스크 상태를 담도록 맨 끝에 둔다
                    writes.append(Write("restore_point", progress, os.path.basename(args.stop_file)))
                if pg.request_file(progress):   # 이 멈춤으로 호출이 끝나므로 진행 상태 파일을 쓴 뒤 요청을 지운다(18a 13.5절)
                    writes.append(Write("drop_request", progress, None))
    else:
        if not args.definition:
            raise InputStop("검증 분석 앞 단계 끝 검사에 대조할 정의 문서가 없다", detail="--definition")
        check_after_verify(rep, res, args)
        check_summary_vs_log(rep, res, carry=True)
        check_pattern_basis(rep, res, args.stage)
        check_personal_data(rep, res)
        if args.envelope:
            check_envelope(args.envelope, args.findings, args.report)
    if args.stage == "확인" and not res.blocked():
        copies = os.path.join(rep.folder, idl.COPIES)  # 관문 2를 지나면 ⑦에 들어가고 이 폴더는 ⑥ 동안만 둔다
        if os.path.isdir(copies):
            writes.append(Write("remove_copies", copies, None))
            res.detail[COPIES_REMOVED] = copies
    res.detail["설계 리포트 해시"] = report_sha12(args.report, writes)  # 멈춤 질문 파일 design_report.sha12 에 옮겨 적는 값
    return res


def main(args):
    if args.render_stage6:
        rep = read_report(args.report, "설계 리포트를")
        if not args.stop_file:
            raise InputStop("⑥ 출력을 다시 그릴 멈춤 질문 파일이 없다", detail="--stop-file")
        stop, res = load_stop(args.stop_file), Result("멈춤")
        check_cells(res, stop)
        res.missing.clear()  # 이 길은 형만 센다. 빈 칸은 빈 글자로 그림
        if res.blocked():
            return emit(args, res)
        print(render_stage6(rep, fill_big(rep, stop)))
        return EXIT_PASS
    writes = []
    try:
        res = judge(args, writes)
    finally:  # 판정이 입력 쪽 멈춤으로 끝나도 그 앞에 정한 쓰기는 한다. 답 데이터를 거절하면 모델이 멈춤 질문 파일의 text_md 를 다시 보이기 때문이다
        apply_writes(writes)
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
        if not write_json(body, "단계 끝 검사 결과"):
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
                "nature": res.nature, "principle_candidates": res.principle_candidates,
                "changed_inputs": res.changed_inputs, "hop_limits": res.hop_limits, "message_ko": res.message_ko(), "model_hint": res.model_hint(),
                "detail": res.detail}
        if not write_json(body, "단계 끝 검사 결과"):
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
    except gate.GuideTableError as e:  # 스킬 문서(구조 패턴 문서·관계 설정 가이드의 표)가 어긋난 스킬 쪽 실패
        sys.exit(fail_out(args, EXIT_SKILL, "단계 끝 검사가 끝나지 못했다. %s" % e, str(e)))
    except Exception as e:  # 처리하지 못한 예외
        sys.exit(fail_out(args, EXIT_SKILL, "단계 끝 검사가 끝나지 못했다", repr(e)))
