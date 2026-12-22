#!/usr/bin/env python3
"""작업 폴더와 출력 폴더를 정하고, 명령이 완료로 끝날 때 마지막 차수의 사용자용 문서를 출력 폴더에 복사한다
(17 설계 문서 21장, 결정 218~227).

    python3 scripts/publish_outputs.py where [--inputs <inputs.json>] [--out <출력 폴더>] [--work <작업 폴더>]
                                             [--from <받은 파일>] [--name <이름>]
    python3 scripts/publish_outputs.py copy <작업 폴더> <출력 폴더> --name <이름>
    python3 scripts/publish_outputs.py check <작업 폴더> --name <이름>
    python3 scripts/publish_outputs.py result <작업 폴더> --name <이름> --mode <create|note|apply|verify> --status <상태>
    python3 scripts/publish_outputs.py result-check <실행 결과 파일> [--id <ID> ...] [--plan <P-n> ...]

작업 폴더는 모든 차수의 문서와 작업 파일(회차 사본, 멈춤 질문 파일, 진행 상태 파일, 수정 요청서·계획서, 실행 결과
파일, 입력 사본, 이름 대응표, 출력 기록 파일)을 담는 원본이다. 출력 폴더는 작업 폴더와 같은 위 폴더 아래에 있고,
마지막 완료 차수의 다섯 문서(정의 문서, 설계 리포트, 검증 리포트, 검증 분석 결과, 원천 대조 보고서)를 차수 없는
이름(<이름>-온톨로지-정의.md 등)으로 담는다.

where: 두 폴더를 정한다(21.5절 표, 22.3·22.6·22.9절). --inputs 를 받으면 inputs.json 폴더 기준 output_dir(필수)과
work_dir(없으면 <output_dir>-작업)이다. 두 칸은 비지 않은 상대 경로이고 '..'을 받지 않으며 '.'(inputs.json 폴더 자신)도
받지 않는다. 함께 받은 --out·--work 가 그 값과 다르면 거절한다. --inputs 가 없으면 --work·--out 을 쓴다. --work 만 받으면
출력 폴더는 작업 폴더 출력 기록 파일의 output_dir(이름은 --name, 없으면 --from 파일 이름의 <이름>. 이름이 없고 기록이
여럿이면 그 output_dir 이 하나로 모일 때만 쓴다), 기록이 없으면 작업 폴더 이름 끝의 '-작업'을 뗀 옆 폴더다. --out 만
받으면 작업 폴더는 출력 폴더의 짝 작업 폴더다. 같은 위 폴더 아래에서 출력 기록 파일의 output_dir 이 그 출력 폴더를
가리키는 폴더가 하나면 그 폴더, 없으면 <출력 폴더 이름>-작업, 둘 이상이면 거절한다. --from 을 받고 --work 가 없으면
그 파일의 폴더에 출력 기록 파일(*-출력-기록.json)이나 진행 상태 파일(*-진행.json)이 있거나 그 파일 이름이 스킬이 쓰는
차수 이름(ROUND_NAME)일 때 그 폴더가 작업 폴더다. 아니면 --out 을 받았으면 --out 만 받은 때와 같고, 그 파일의 폴더가
<출력 폴더>/사람-수정/<YYYY-MM-DD> 이면 그 <출력 폴더>가, 아니면 그 파일의 폴더가 출력 폴더다. 아무것도 없으면 명령을
돌리는 폴더에 inputs.json 이 있으면 그것을, 그 폴더가 작업 폴더이면 그 폴더를 쓴다. 두 폴더가 같거나, 위 폴더가
다르거나, 출력 폴더에 출력 기록 파일이나 진행 상태 파일이 있거나, 위 폴더의 inputs.json 이 이 작업 폴더의 출력 폴더를
달리 정하면 거절한다. 폴더 경로와 이름은 NFC 로 맞춰 견준다. 두 경로가 같은지는 둘 다 있으면 파일 시스템에 묻고
(samefile), 하나라도 없으면 심볼릭 링크를 푼 경로를 NFC 로 맞추고 대소문자를 접어 견준다(결정 260). 작업 폴더 바로 위
폴더의 inputs.json 을 읽지 못하거나 칸이 맞지 않으면 거절하고(더 위 폴더의 것은 건너뛴다), inputs.json 칸이나 출력 기록
파일의 경로 칸에 NUL 글자가 있어도 거절한다(결정 261). 폴더는 만들지 않는다. 결과의 outputs 는 출력 기록 파일이
적은 출력 사본 가운데 지금 출력 폴더에 있는 것이고, started_at 은 where 를 부른 시각이다(실행 결과 elapsed 의 시작).
--from 으로 받은 파일이 정의 문서(파일 이름이 '<이름>-온톨로지-정의'로 시작하거나, 첫 '# ' 제목이 '<이름> 온톨로지 정의'이거나,
'## Object Type'절과 '## Link Type'절이 모두 있음. 첫 BOM 은 떼고 읽음, 결정 324)이면
대조할 이름을 정한다. --name 을 받았으면 그 이름, 파일 이름의 <이름>에 검증 분석 결과가 있으면 그 이름, 아니면 작업 폴더에서
검증 분석 결과가 있는 이름이 하나일 때 그 이름이다. 이름이 여럿이면 FOLDER_INPUT 으로 거절하고 detail 에 후보 이름을 담는다.
정한 작업 폴더가 없거나 그 폴더에 대조할 이름의 검증 분석 결과가 없어도 FOLDER_INPUT 으로 거절한다(결정 278·297). 결과 JSON 의
name 은 정의 문서로 정한 이름이나 --name 이고, 그 밖에는 null 이다.
--from 으로 받은 파일 규모 표에 차수 표지('| 차수 | <N>차 |', check_design_doc.round_mark)가 있으면 그 차수가 바탕 차수이고
출력 기록은 보지 않는다. 표지가 없으면 받은 파일이 출력 기록 moved[]의 정의 문서 원소와 같은 파일(그 to 자리이거나 해시가
같음)일 때 그 원소의 바탕 차수(base_round)를 쓰고, 그런 원소가 여럿이면 바탕 차수를 아는 원소 가운데 가장 이른 값을 쓴다
(결정 279). 바탕 차수가 작업 폴더의 마지막 차수보다 앞이면, 옛 차수 출력을 바탕으로
고친 파일이라 종료 코드 2, EXTERNAL_DESIGN_CHANGE 로 멈추고 detail 에 두 차이(바탕 → 받은 파일, 바탕 → 마지막 차수)와 바탕
뒤 스킬 수정 기록을 자르지 않고 담는다(결정 255). 표지가 마지막 차수보다 뒤이거나 '<N>차'로 읽히지 않으면 같은 코드로 멈추고
detail 에 받은 파일, 표지 글, 마지막 차수와 알림만 담는다(결정 278). 받은 정의 문서가 작업 폴더의
<이름>-온톨로지-정의-<마지막+1>차.md 그 파일(검증만 모드가 남긴 작업본, --apply 초안, 사람이 복사해 둔 사본)이고 차수 표지가
마지막 차수나 마지막+1차이면 바탕을 마지막 차수로 보고 옮김 이력을 보지 않는다(결정 296·323). 표지가 그 밖이거나 없으면 이
자리 밖의 파일과 같이 대조한다. 같은 글이라도 다른 자리의 사본은 표지로 바탕을 정한다. 작업 폴더에 그 이름의 출력 기록
파일이 있는데 받은 정의 문서에 표지가 없고 바탕 차수를 아는 같은 옮김 원소도 없거나, 받은 정의 문서를 읽지 못하면 같은 코드로
멈추고 detail 에 받은 파일, 표지(null), 마지막 차수, 출력 기록 파일과 알림을 담는다(결정 295). 출력 기록이 없는 작업 폴더와
정의 문서가 아닌 받은 파일은 지금처럼 지난다.

copy: 작업 폴더에서 검증 분석 결과가 있는 가장 높은 차수 N을 고르고, N차 정의 문서·설계 리포트·검증 리포트·
검증 분석 결과와, N차 설계 리포트 2절 원천 참고 범위가 2~4이면 N차 원천 대조 보고서를 출력 폴더에 바이트 그대로
복사한다. 출력 폴더의 다섯 이름마다, 지금 파일이 이번 원본과 바이트가 같으면 그대로 두고, 앞 출력 기록의 해시와
같으면 덮어쓰거나(이번 결과에 없는 역할이면 지우고), 기록과 다르거나 기록이 없으면 출력 폴더 안 사람-수정/<YYYY-MM-DD>/
로 옮긴 뒤 복사한다(옮길 자리에 같은 이름이 있으면 확장자 앞에 -2, -3). 정의 문서는 맨 앞 '## 규모' 절의 제목 줄, 첫 표,
빈 줄만 빼고 견주어 이번 원본과 같으면 옮기지 않고 덮어쓴다(검증만 모드가 사본에서 고치는 곳은 규모 표뿐이다). 그 절에
사람이 적은 글(표 밖 메모, '### ' 소절)은 견주는 글에 들어 사람-수정으로 옮긴다(결정 256). 다섯 이름 밖 파일은 건드리지
않는다. 앞 출력 기록 뒤로 출력 폴더의 정의 문서가 바뀌었는데(이번 복사가 덮어썼거나, 출력 정의 문서가 이번 원본과 같은데
앞 기록 files[]의 정의 문서 해시와 다름. 뒤의 것은 앞 복사가 덮어쓰고 끝 기록을 남기지 못한 경우다, 결정 280) 출력 폴더에
converter 산출물(<정의 문서 이름>-ontology.json, -ontology-report.md)이 있으면 지우지 않고 converter_outputs 에 적는다. 출력 폴더가 없으면 만든다. 사본은 원본과 같은 권한으로, 출력 기록 파일은
umask 를 따른 권한으로 쓴다. 마지막에 작업 폴더 <이름>-출력-기록.json 을 쓴다(칸 name, round, copied_at, output_dir,
files[], removed[], moved[], converter_outputs[]). moved[] 원소는 role·output·to·sha256·recorded_sha256·round(옮긴
복사의 차수)·base_round(정의 문서 규모 표에 차수 표지가 있으면 그 차수이고 읽지 못하거나 이번 차수보다 뒤이면 null(결정 306), 표지가 없으면 앞 기록 files[]에서
같은 출력 이름 원소의 source 차수. 표지 없는 정의 문서의 해시가 앞 기록 moved[] 정의 문서 원소와 같으면 그 원소들의 가장
이른 바탕 차수, 결정 279. 모르면 null)·how 이고, 정의 문서 how 는
바탕 차수가 이번 차수와 같으면 '--verify <옮긴 파일>'을 권하고, 앞이면 권하지 않으며, 모르면 바탕 차수를 표지 행으로
적어 '--verify <옮긴 파일>'로 넘기거나 출력 폴더의 지금 정의 문서에 다시 정비하거나 '--note'로 요청하라고 하고, 쓰지 못한 표지가
있으면 그 표지 글을 앞에 붙인다(결정 306). moved 는 차수가 바뀌어도 앞 기록에 쌓고(결정 255), removed·converter_outputs 는 앞 기록의 차수가 이번과
같거나 앞 기록이 incomplete 일 때만 이어 적는다. 이어 적을 때 role·to·sha256 이 같은 옮김 원소는 하나만 둔다. copy 결과의
moved 는 이번 차수 원소만이다. 차례는 계획, 앞 기록, 적용, 끝 기록이다(결정 257). 계획은 모든 원본·출력 해시를 읽고 역할마다
할 일과 옮길 자리를 정하므로 읽기 실패는 아무것도 바꾸기 전에 난다. 계획에 옮김이나 지움이 있으면 차수·files[]는 앞 기록
그대로 두고 계획한 moved·removed·converter_outputs 를 더한 incomplete 기록을 먼저 쓰고, 못 쓰면 아무것도 바꾸지 않고
종료 4다. 적용 중 어떤 예외가 나도 실제로 한 일의 incomplete 기록(files[]는 앞 기록에 이번에 처리한 사본을 덮어씀,
converter_outputs 는 정의 문서를 실제로 덮어썼을 때의 converter 산출물, 결정 258)을 쓰고 처음 예외를 낸다. 실제로 바꾼 것이
없으면 앞 기록을 처음 바이트로 되돌린다(앞 기록이 없었으면 먼저 쓴 기록을 지운다). 끝 기록을 쓰지 못하면 앞 기록이
남는다. 앞 출력 기록 파일의 형식이 맞지 않으면 거절하고 그 파일을 보관 폴더로 옮기라고 안내한다.

check: 출력 기록 파일이 없거나 읽지 못하거나 형식이 맞지 않거나 incomplete 이거나, 기록 차수가 copy 가 지금 고를
차수와 다르거나, 복사할 역할·원본이 다르거나, 출력 이름이 역할마다 정한 이름이 아니거나, 기록의 출력 폴더가 작업
폴더와 같은 위 폴더 아래 다른 폴더가 아니거나 위 폴더의 inputs.json 이 정한 출력 폴더와 다르거나, 작업 폴더 원본이나
출력 사본의 해시가 기록과 다르면 맞지 않다고 본다. progress.py finish 가 걸음과 관계없이 check_record 를 부르고, 같은 작업
폴더에서 출력 기록 파일이 있는 다른 이름도 check_other_records 로 본다(결정 259). 작업 폴더에 차수 문서가 하나도 남지
않은 다른 이름은 보지 않는다(결정 283).

result: 실행 결과 파일 <이름>-실행결과-<N>차.json 의 경로를 정한다(references/run-result-format.md 3장, 작업목록 33-11).
실행 결과 파일을 쓰기 바로 앞의 작업 폴더를 보고, 남은 실행 결과 파일의 번호는 보지 않는다. --note 는 검증 분석 결과가 있는
가장 높은 차수다. status 가 완료이면 그 실행이 낸 차수(검증 분석 결과가 있는 가장 높은 차수)다. 완료가 아닌 --create 는 진행
상태 파일 waiting_stop 이 overwrite(덮어쓰기 확인)이면 1, 아니면 설계 리포트·정의 문서·수정 요청서 차수 가운데 가장 높은 값
(없으면 1)이다. 완료가 아닌 --apply·--verify 는 설계 리포트나 정의 문서의 가장 높은 차수가 검증 분석 결과보다 높으면 그 차수,
출력 기록의 round 가 검증 분석 결과보다 낮으면(검증 분석 결과를 쓰고 출력하지 못함) 검증 분석 결과 차수, 둘 다 아니면 검증 분석
결과 차수에 1을 더한 값이다. 결과 JSON 은 file·round·mode·status·까닭이다.
result-check: 끝 검사. 쓴 실행 결과 파일의 칸이 references/run-result-format.md 3장 계약과 같은지 보고(result_faults), mode·status 와
그 파일의 폴더로 result 와 같이 번호를 다시 정해 견준다. 파일 이름이 '<이름>-실행결과-<N>차.json' 이 아니거나, JSON 객체로 읽지
못하거나, mode·status 가 네 명령과 여섯 상태의 값이 아니거나(안내 호출의 빈 mode 포함), 칸이 계약과 다르거나, 번호가 다르면 종료
코드 1, GATE_FAILED 로 막는다. 칸이 다르면 다른 곳을 모두 detail 「고칠 칸」에 칸·적힌 값·맞는 값으로 내고, 번호가 다르면 detail 에
맞는 이름을 낸다. 칸은 3장 표의 모든 칸이 있고 표에 없는 맨 위 칸이 없는지, stop_reason·next[]·leftovers[] 따위의 중첩 칸,
next[].action 이 2장 표의 코드인지, 완료의 message_ko 가 명령마다 정한 한 줄인지, 경로가 절대 경로인지, 사람에게 보이는 칸
(next[].label·condition, stop_reason.message_ko)에 가나나 따로 쓴 한자 한 글자가 없는지를 본다(작업목록 47-5-2·47-5-9). 3장 표가
모드나 끝난 상태마다 정한 값(--note 의 reached 빈 글자, 완료가 아닌 끝의 moved 빈 목록, --verify 가 아닌 모드의 ignored_sections 빈
목록), hold_results[] 의 결과 낱말과 호출 뒤 상태의 짝(「풀림」 '일반', 「승인」 '보류(재생성 승인 필요)', 「지움」 '삭제'), 「틀린 번호가
섞여 호출 전체를 받지 않았다」 까닭이 있는 호출이 받은 번호를 모두 못 한 결과로 적고 완료가 아닌지도 본다(관문 48 야간 대리 결정 21).
받은 번호를 하나도 처리하지 못한 해결·삭제 표기는 완료·멈춤 대기가 아니고, '입력 필요'면 stop_reason.code 가 UNDONE_CODES 가운데
하나인지(hold_results[].reason 이 REFUSED_HEAD 의 한 표기 머리글로 시작하면 그 표기의 거절 코드인지, 관문 48 2차 결함 3),
거절 코드(DROP_REFUSED·RESOLVE_REFUSED)를 적은 호출은 --note 이고 '입력 필요'이며 받은 번호를 모두 못 한 결과로 적었는지도
본다(undone_pair, 작업목록 48-3, 야간 대리 결정 25). 그런 호출의 stop_reason.message_ko 가 완료 글(DONE_MESSAGES, 끝 마침표는 떼고
견줌)이면 막고 멈춘 스크립트의 글을 옮기라고 짚는다(UNDONE_MESSAGE, 작업목록 48-4, 야간 대리 결정 26).
「고칠 칸」의 맞는 값은 그 자리에 적을 값을 짚는다. 해결·삭제 표기가 받은 번호는 --id(요청
ID)와 --plan(계획 No.)으로 받아 hold_results·plan_results 에 빠짐없이 있는지 견준다. 두 칸 가운데 하나라도 비지 않았는데 번호를 받지
않았거나, 받은 번호와 적힌 번호가 다르면 「고칠 칸」에 넣는다(작업목록 47-4-3).
통과하면 결과 보고 차례 1 의 산출물 표를 그려 「산출물 표」(줄 목록)와 「산출물 표 종류」로 낸다(output_table, 작업목록 47-5-4-1).
작업 폴더를 정한 inputs.json 의 env 가 app 이면 「앱 실행」 표(문서 이름과 차수만, 경로 없음)이고, 아니면 「대화 실행」 표(작업
폴더 원본 경로, 완료면 출력 폴더 사본과 두 폴더 경로)다. 문서는 work_outputs 에서 명령마다 정한 차례(MAIN_ORDER·VERIFY_ORDER·
FIX_ORDER, --note 는 수정 요청서·계획서와 두 보기)로 고르고, 차수는 파일 이름의 -<N>차(없으면 1차)다. 모델은 이 줄을 고치지 않고 옮긴다.

출력: 표준 출력에 JSON 하나. 통과하면 code null, message_ko 와 결과 칸이고, 거절·멈춤이면 code·message_ko·
model_hint·detail 이다. where 가 폴더를 정한 뒤 EXTERNAL_DESIGN_CHANGE 로 멈추면 통과 결과와 같은 work_dir·output_dir·
started_at·outputs 도 담는다(결정 283). 거절·멈춤은 표준 오류에도 사람용 한 줄을 낸다. 글을 자르거나 목록을 접지 않는다.

종료 코드: 0 통과, 1 출력 사본이 마지막 차수와 맞지 않음(OUTPUT_NOT_COPIED)이나 실행 결과 파일 번호·칸이 규칙과 다름
(GATE_FAILED, result-check), 2 두 폴더를 정하지 못함(FOLDER_INPUT, 인자 잘못 포함)이나
옛 차수를 바탕으로 고친 정의 문서를 받음(EXTERNAL_DESIGN_CHANGE), 3 처리하지 못한 예외(SKILL_UNEXPECTED), 4 출력 쓰기 실패(OUTPUT_WRITE_FAILED).
"""
import argparse
import datetime
import difflib
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import typing
import unicodedata

import check_design_doc as cdd     # 정의 문서 규모 표의 차수 표지(round_mark, 결정 278)

RECORD_SUFFIX = "-출력-기록.json"
PROGRESS_SUFFIX = "-진행.json"
WORK_SUFFIX = "-작업"
HUMAN_DIR = "사람-수정"
# (역할, 파일 이름 조각). 앞 넷은 늘 복사하고, 원천 대조 보고서는 원천 참고 범위 2~4일 때만 복사한다(결정 219)
ROLES = (("정의 문서", "정의"), ("설계 리포트", "설계-리포트"), ("검증 리포트", "검증-리포트"),
         ("검증 분석 결과", "검증-분석-결과"), ("원천 대조 보고서", "원천-대조-보고서"))
ALWAYS = tuple(role for role, _ in ROLES[:4])
SOURCE_REPORT = ROLES[4][0]
CONVERTER_TAILS = ("-ontology.json", "-ontology-report.md")
DEFINITION_HOW = "정비만 고쳤으면 '--verify <옮긴 파일>'로, 설계를 바꿨으면 '--note'로 요청한다"
# 옮긴 정의 문서의 바탕 차수가 이번 차수보다 앞일 때와 모를 때의 반영 방법(결정 255). %d 는 바탕 차수와 이번 차수다
OLD_BASE_HOW = ("이 파일은 %d차 출력을 바탕으로 고쳤고, 그 뒤 %d차까지 반영된 수정이 빠져 있다. 이 파일을 '--verify'로 넘기지 말고, "
                "출력 폴더의 지금 정의 문서에 같은 정비를 다시 한 뒤 '--verify'로 넘기거나 바꾼 뜻을 '--note'로 요청한다")
# 표지 없는 정의 문서의 바탕 차수를 앞 기록 files[]로 짐작했고 그 차수가 이번 차수보다 앞일 때의 반영 방법(결정 359)
FILES_BASE_HOW = ("이 파일에는 차수 표지가 없어 앞 출력 기록대로 %d차 출력을 바탕으로 고친 것으로 보았다. 사람이 그보다 옛 사본을 "
                  "고쳤으면 실제 바탕은 더 앞이다. 어느 쪽이든 %d차까지 반영된 수정이 빠져 있다. 이 파일을 '--verify'로 넘기지 말고, "
                  "출력 폴더의 지금 정의 문서에 같은 정비를 다시 한 뒤 '--verify'로 넘기거나 바꾼 뜻을 '--note'로 요청한다")
UNKNOWN_BASE_HOW = ("바탕 차수를 알 수 없다. 이 파일이 바탕으로 삼은 출력 정의 문서의 차수를 맨 앞 규모 표 첫 행에 '| 차수 | <N>차 |'로 "
                    "적어 '--verify <옮긴 파일>'로 넘기거나, 출력 폴더의 지금 정의 문서에 같은 정비를 다시 한 뒤 '--verify'로 넘기거나, "
                    "바꾼 뜻을 '--note'로 요청한다")
# 옮긴 정의 문서의 표지가 읽히지 않거나 이번 차수보다 뒤일 때 UNKNOWN_BASE_HOW 앞에 붙이는 글(결정 306). %s 는 표지 글이다
UNUSABLE_MARK_HOW = "규모 표의 차수 표지(%s)를 읽지 못했거나 이번 차수보다 뒤다. "
# 받은 정의 문서를 대조할 작업 폴더를 찾지 못했을 때와 차수 표지로 바탕 차수를 정하지 못했을 때의 글(결정 278)
NO_WORK_FOR_DEFINITION = "받은 정의 문서를 대조할 작업 폴더를 찾지 못했다. 그 정의 문서를 낸 작업 폴더를 '--work'로 준다"
MARK_UNUSABLE = "표지로 바탕 차수를 정하지 못했다"
MARK_UNUSABLE_HINT = ("검사하지 않는다. detail의 표지 글과 마지막 차수를 결과 보고에 보이고, 출력 폴더의 지금 정의 문서에 같은 정비를 "
                      "다시 해 '--verify'로 넘기거나 바꾼 뜻을 '--note'로 요청하라고 안내한다. 실행 결과 status는 '입력 필요'다")
# 출력 기록이 있는 작업 폴더에서 받은 정의 문서에 표지도 옮김 이력도 없을 때와 받은 정의 문서를 읽지 못했을 때의 글(결정 295)
NO_MARK_STOP = "받은 정의 문서 규모 표에 차수 표지가 없고 출력 기록 옮김 이력에도 없어 바탕 차수를 정하지 못해 검사하지 않았다"
NO_MARK = "차수 표지가 없고 옮김 이력에도 없어 바탕 차수를 알 수 없다"
NO_MARK_HINT = ("검사하지 않는다. 받은 파일이 바탕으로 삼은 출력 정의 문서의 차수를 맨 앞 '## 규모' 절 첫 표의 첫 행에 "
                "'| 차수 | <N>차 |'로 적어 같은 파일을 다시 '--verify'로 넘기게 하고, 바탕 차수를 모르면 출력 폴더의 지금 정의 "
                "문서에 같은 정비를 다시 해 '--verify'로 넘기거나 바꾼 뜻을 '--note'로 요청하라고 안내한다. 실행 결과 status는 "
                "'입력 필요'다")
NO_READ = "받은 정의 문서를 읽지 못해 바탕 차수를 정하지 못했고 검사하지 않았다"
NO_READ_NOTE = "받은 파일을 읽지 못해 차수 표지를 볼 수 없다"
NO_READ_HINT = ("검사하지 않는다. 받은 파일의 읽기 권한을 확인해 읽을 수 있게 한 뒤 같은 파일을 다시 '--verify'로 넘기게 "
                "안내한다. 실행 결과 status는 '입력 필요'다")
SOURCE_ROUND = re.compile(r"-([1-9]\d*)차\.md$")
SKILL_LOG_HEAD = "## 스킬 수정 기록"
SKILL_LOG_ROUND = re.compile(r"- ([1-9]\d*)차 ·")
BROKEN_HINT = ("출력 기록 파일을 작업 폴더 안 보관/<YYYY-MM-DD>/ 로 옮긴 뒤 같은 하위 명령을 다시 부른다. 같은 이름이 이미 있으면 덮어쓰지 않고 확장자 앞에 -2, -3을 붙인다(결정 312). 기록이 없으면 copy 는 "
               "출력 폴더의 다섯 이름 파일을 사람이 고친 파일로 보고 사람-수정/<YYYY-MM-DD>/ 로 옮긴 뒤 복사한다")
SCALE_HEAD = "## 규모"
DATE_DIR = re.compile(r"\d{4}-\d{2}-\d{2}")
REPORT_HOW = "스킬은 이 문서를 다시 읽지 않으므로 고친 뜻을 '--note'로 요청한다"
# 실행 결과 파일의 mode·status 값(run-result-format.md 3장)과 이름, 번호를 정할 때 보는 파일
RESULT_MODES = ("--create", "--note", "--apply", "--verify")
RESULT_STATUSES = ("완료", "멈춤 대기", "입력 필요", "실패(스킬 쪽)", "실패(환경)", "중단")
DONE = "완료"
RESULT_NAME = re.compile(r"(.+)-실행결과-([1-9]\d*)차\.json")
REQUEST_NAME = r"%s-온톨로지-수정-요청-([1-9]\d*)차\.json"
OVERWRITE = "overwrite"     # 덮어쓰기 확인 멈춤 표지(design-report-review.md 4.1)
RESULT_HINT = ("그 파일을 detail 「맞는 이름」으로 옮겨 쓰고(같은 이름이 있으면 덮어쓴다) 'result-check'를 다시 부른다. 실행 결과 파일 "
               "이름은 'publish_outputs.py result'가 낸 file 을 쓰고, 작업 폴더에 남은 실행 결과 파일의 번호로 정하지 않는다")


class Stop(Exception):
    """거절·멈춤. 갈래마다 종료 코드·멈춤 코드·model_hint 가 정해져 있다."""

    exit, code = 2, "FOLDER_INPUT"
    hint = "작업 폴더와 출력 폴더를 같은 위 폴더 아래 서로 다른 폴더로 주고(앱은 inputs.json work_dir) 다시 부른다"
    extra = None    # 결과 JSON 맨 위에 더할 칸. where 가 폴더를 정한 뒤 멈추면 그 폴더를 담는다(결정 283 라)

    def __init__(self, message, detail=None, hint=None):
        super().__init__(message)
        self.detail = detail or {}
        if hint:
            self.hint = hint


class NotCopied(Stop):
    exit, code = 1, "OUTPUT_NOT_COPIED"
    hint = ("작업 폴더의 마지막 차수 문서를 갖춘 뒤 'publish_outputs.py copy'를 부르고 'progress.py finish'를 다시 "
            "부른다. 문서를 갖출 수 없으면 실패(스킬 쪽)로 끝낸다")


class WriteFail(Stop):
    exit, code = 4, "OUTPUT_WRITE_FAILED"
    hint = "출력 폴더와 작업 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 하위 명령을 다시 부른다"


class OldBase(Stop):
    """받은 정의 문서가 옛 차수 출력을 바탕으로 고친 파일이다(결정 255)."""
    exit, code = 2, "EXTERNAL_DESIGN_CHANGE"
    hint = ("검사하지 않는다. detail의 두 차이와 바탕 뒤 스킬 수정 기록을 결과 보고에 보이고, 출력 폴더의 지금 정의 문서에 같은 "
            "정비를 다시 해 '--verify'로 넘기거나 바꾼 뜻을 '--note'로 요청하라고 안내한다. 실행 결과 status는 '입력 필요'다")


class ResultMisnamed(Stop):
    """끝 검사(result-check)에서 실행 결과 파일의 이름·번호·mode·status 가 규칙과 다르다."""
    exit, code = 1, "GATE_FAILED"
    hint = RESULT_HINT


class ResultCellsWrong(Stop):
    """끝 검사(result-check)에서 실행 결과 파일의 칸이 실행 결과 서식(references/run-result-format.md 3장)과 다르다(작업목록 47-5-9)."""
    exit, code = 1, "GATE_FAILED"
    hint = ("detail 「고칠 칸」의 칸마다 「맞는 값」대로 고쳐 같은 파일에 다시 쓰고 'result-check'를 다시 부른다. 칸의 뜻은 "
            "references/run-result-format.md 3장 표에 있다. outputs(출력 폴더 사본)·output_record(출력 기록 파일)·moved(옮긴 사람 수정 "
            "파일) 는 'publish_outputs.py copy'나 'where'가 낸 값을, 해결·삭제 표기를 받은 --note 의 hold_results(보류 요청 처리 결과) 는 "
            "'fix_plan.py resolve'·'drop' detail 「보류 처리 결과」를, plan_results(계획 처리 결과) 는 "
            "'drop' detail 「계획 취소 결과」를 그대로 옮긴다. 그 호출의 'result-check'에는 표기가 받은 번호를 '--id'와 '--plan'으로 함께 준다")


RESULT_DOC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "run-result-format.md")
STOP_DOC = os.path.join(os.path.dirname(RESULT_DOC), "stop-catalog.md")
# 완료로 끝난 실행의 stop_reason.message_ko 는 명령마다 이 한 줄이다(결정 201)
DONE_MESSAGES = {"--create": "생성을 마쳤다", "--note": "수정 계획을 세웠다", "--apply": "수정 계획대로 고쳐 다음 차수를 냈다",
                 "--verify": "고친 정의 문서를 다시 검증했다"}
ANSWER_WAIT = "ANSWER_WAIT"         # 멈춤 대기로 끝난 실행의 stop_reason.code
NEXT_CELLS = ("action", "label", "condition", "command", "args")
LEFTOVER_CELLS = ("role", "path", "edition", "usable")
MOVED_CELLS = ("role", "output", "to", "sha256", "recorded_sha256", "round", "base_round", "how")
COUNT_CELLS = ("error", "warning", "no_human_check")
REASON_CELLS = ("code", "message_ko", "detail")
WORK_ROLES = tuple(r for r, _ in ROLES) + ("수정 요청서", "수정 요청서 보기", "수정 계획서", "수정 계획서 보기", "누적 이름 대응표")
PLAN_NO = re.compile(r"P-[1-9]\d*")


class NumberCell(typing.NamedTuple):
    """해결·삭제 표기가 받은 번호마다의 결과를 적는 칸의 규칙(작업목록 47-4·47-4-3)."""
    keys: tuple[str, ...]      # 원소 칸. 첫 칸이 번호다
    words: tuple[str, ...]     # 결과 낱말
    undone: str                # 못 한 결과. 이때만 reason 을 적는다
    form: str                  # 번호 형식 글
    is_number: typing.Callable[[object], bool]
    order: typing.Callable[[typing.Any], int]
    status_of: dict            # 결과 낱말 → 호출 뒤 요청 상태(run-result-format.md 3장 hold_results[] 줄). 없는 낱말은 상태를 정하지 않는다


NUMBER_CELLS = {
    "hold_results": NumberCell(("id", "result", "status", "reason"), ("풀림", "승인", "지움", "못 풂"), "못 풂", "요청 ID(정수)",
                               lambda v: type(v) is int, lambda v: v,
                               {"풀림": "일반", "승인": "보류(재생성 승인 필요)", "지움": "삭제"}),
    "plan_results": NumberCell(("plan_no", "result", "reason"), ("취소", "못 지움"), "못 지움", "계획 No.(P-<숫자> 글자)",
                               lambda v: isinstance(v, str) and PLAN_NO.fullmatch(v) is not None, lambda v: int(v[2:]), {}),
}
NOT_RUN = "틀린 번호가 섞여 호출 전체를 받지 않았다"   # 호출 전체를 받지 않아 멈춘 호출의 틀리지 않은 번호 까닭(3장 plan_results[] 줄)
INPUT_NEEDED, WAITING = "입력 필요", "멈춤 대기"
# 받을 수 없는 번호로 해결·삭제 표기 호출 전체를 거절한 멈춤(stop-catalog.md 1장). 종료 코드 2라 status 는 '입력 필요'다
REFUSED = {"DROP_REFUSED": "삭제 표기", "RESOLVE_REFUSED": "해결 표기"}
# 그 멈춤에서 받을 수 없는 번호의 까닭 글 머리. fix_plan.py 가 이 상수로 까닭을 쓰고, 결과 파일에 표기를 가를 칸이 없어 끝 검사는
# hold_results[].reason 이 어느 머리로 시작하는지로 표기를 가린다(관문 48 2차 결함 3)
REFUSED_HEAD = {"DROP_REFUSED": "삭제 표기는 보류 요청과 반영 전 계획만 받는다", "RESOLVE_REFUSED": "해결 표기를 받을 수 없는 요청이다"}
# 받은 번호를 하나도 처리하지 못하고 '입력 필요'로 끝난 해결·삭제 표기의 stop_reason.code(run-result-format.md 3장, 작업목록 48-3).
# plan_results 에 원소가 있으면 삭제 표기다
UNDONE_CODES = {"hold_results": ("DROP_REFUSED", "RESOLVE_REFUSED", "PLAN_INPUT", "OLD_OUTPUT_REGENERATE"),
                "plan_results": ("DROP_REFUSED", "PLAN_INPUT")}
UNDONE_SAYS = {"DROP_REFUSED": "삭제 표기가 받을 수 없는 번호로 호출 전체를 거절함",
               "RESOLVE_REFUSED": "해결 표기가 받을 수 없는 번호로 호출 전체를 거절했거나 하나도 풀지 못함",
               "PLAN_INPUT": "수정 요청서·수정 계획서·설계 리포트·바꿀 입력 대응표를 읽지 못함",
               "OLD_OUTPUT_REGENERATE": "해결 표기가 0.5.5보다 앞 판본 설계 리포트를 받음"}
# 그런 호출의 stop_reason.message_ko 에 완료 글이 남았을 때의 맞는 값(작업목록 48-4, 야간 대리 결정 26)
UNDONE_MESSAGE = ("멈춘 스크립트가 JSON message_ko 로 낸 사람용 한 줄(삭제 표기는 'fix_plan.py drop', 해결 표기는 'fix_plan.py resolve'의 "
                  "멈춤 글)을 고치지 않고 옮긴다. 받은 번호를 하나도 처리하지 못한 호출이라 완료 글(「%s」)은 적지 않는다")
# 모드나 끝난 상태마다 3장 표가 값을 정한 칸. (칸, 값을 정하는 조건, 정한 값, 맞는 값 글)
FIXED_CELLS = (("reached", lambda body: body["mode"] == "--note", "", "빈 글자. --note 는 걸음을 열지 않는다(3장 reached 줄)"),
               ("moved", lambda body: body["status"] != DONE, [], "빈 목록. 완료가 아닌 끝은 빈 목록이다(3장 moved[] 줄)"),
               ("ignored_sections", lambda body: body["mode"] != "--verify", [],
                "빈 목록. 범위 밖 절을 무시하는 것은 검증만 모드(--verify)다(3장 ignored_sections 줄)"))
KANA = re.compile(r"[ぁ-ゟァ-ヺー-ヿｦ-ﾟ]")
HAN = "々㐀-䶿一-鿿豈-﫿"
LONE_HAN = re.compile(r"(?<!\w)[%s](?!\w)" % HAN)      # 앞뒤에 붙은 글자가 없는 한자 한 글자
QUOTED = re.compile(r"「[^「」]*」|`[^`]*`")               # 사람이 준 문서의 이름과 글을 옮긴 부분


def doc_column(path, head):
    """Markdown 문서 path 에서 머리글 첫 칸이 head 인 표의 첫 칸 값들. 실행 결과 칸과 행동 코드를 문서에서 읽어 코드에 목록을 또 두지
    않는다. 표를 찾지 못하면 RuntimeError(스킬 쪽 결함)."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for i, line in enumerate(lines):
        if line.startswith("| %s |" % head):
            out = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                out.append(row.split("|")[1].strip().strip("`"))
            return out
    raise RuntimeError("%s 에서 머리글이 '%s'인 표를 찾지 못했다" % (path, head))


def foreign_letters(text):
    """사람에게 보이는 칸 글의 가나와, 앞뒤에 붙은 글자가 없는 한자 한 글자. 「」와 백틱 안의 한자는 사람이 준 문서의 이름일 수 있어
    세지 않는다. 둘 이상 이어진 한자와 한글에 붙은 한자(「新사업」)도 사람이 준 이름으로 보고 세지 않는다(작업목록 47-5-2)."""
    return KANA.findall(text) + LONE_HAN.findall(QUOTED.sub(" ", text))


def result_faults(body):
    """실행 결과 파일 내용 body 가 run-result-format.md 3장 계약과 다른 곳 [{칸, 적힌 값, 맞는 값}]. 다른 곳을 모두 모은다.
    mode·status 는 부르는 쪽이 먼저 본다."""
    faults = []

    def bad(cell, got, want):
        faults.append({"칸": cell, "적힌 값": got, "맞는 값": want})

    def text(cell, got, want="글자"):
        if not isinstance(got, str):
            bad(cell, got, want)
        return isinstance(got, str)

    def cells(cell, got, names):
        """got 이 names 칸만 모두 가진 객체인가."""
        if isinstance(got, dict) and set(got) == set(names):
            return True
        bad(cell, got, "칸이 %s 인 객체" % "·".join(names))
        return False

    def absolute(cell, got, null="null"):
        if not (got is None or (isinstance(got, str) and os.path.isabs(got))):
            bad(cell, got, "/로 시작하는 절대 경로나 %s" % null)

    def shown(cell, got):
        """사람에게 보이는 칸. 비지 않은 글자이고 가나와 따로 쓴 한자 한 글자가 없다."""
        found = foreign_letters(got)
        if found:
            bad(cell, got, "한국어로 쓴 글. 가나와 따로 쓴 한자(%s)를 한국어로 고친다" % ", ".join(found))

    def items(cell):
        """목록 칸의 [(원소 이름, 원소)]. 목록이 아니면 []."""
        got = body[cell]
        if not isinstance(got, list):
            bad(cell, got, "목록")
            return []
        return [("%s 의 %d번째 원소" % (cell, i), x) for i, x in enumerate(got, 1)]

    table = [re.sub(r"\[\]$", "", c) for c in doc_column(RESULT_DOC, "칸")]
    for c in table:
        if c not in body:
            bad(c, "(칸 없음)", "run-result-format.md 3장 표의 %s 줄대로 적은 값" % c)
    for c in body:
        if c not in table:
            bad(c, body[c], "(칸 없음). run-result-format.md 3장 표에 없는 칸이라 뺀다")
    have = [c for c in table if c in body]
    for c, when, want, said in FIXED_CELLS:
        if c in have and when(body) and body[c] != want:
            bad(c, body[c], said)
    if "reached" in have:
        text("reached", body["reached"], "글자. 걸음을 열지 않는 실행은 빈 글자")
    pair = undone_pair(body, have)
    if "stop_reason" in have and cells("stop_reason", body["stop_reason"], REASON_CELLS):
        reason = body["stop_reason"]
        done, waits = (body["status"] == s and pair is None for s in (DONE, WAITING))
        codes = doc_column(STOP_DOC, "코드")
        if done:
            for c, want in (("code", None), ("message_ko", DONE_MESSAGES[body["mode"]]), ("detail", "")):
                if reason[c] != want:
                    bad("stop_reason.%s" % c, reason[c], want)
        elif waits and reason["code"] != ANSWER_WAIT:
            bad("stop_reason.code", reason["code"], ANSWER_WAIT)
        elif pair and pair.codes:
            if reason["code"] not in pair.codes:
                bad("stop_reason.code", reason["code"], pair.code_want)
        elif reason["code"] not in codes:
            bad("stop_reason.code", reason["code"], "stop-catalog.md 1장 표의 코드 가운데 하나. %s" % ", ".join(codes))
        if not done and text("stop_reason.detail", reason["detail"]) and waits and not reason["detail"].endswith(".json"):
            bad("stop_reason.detail", reason["detail"], "기다리는 멈춤 질문 파일 이름(<이름>-멈춤-<표지>-<회차>.json)")
        if not done and text("stop_reason.message_ko", reason["message_ko"], "사람용 한 줄"):
            if not reason["message_ko"].strip():
                bad("stop_reason.message_ko", reason["message_ko"], "사람용 한 줄")
            elif pair and reason["message_ko"].strip().rstrip(".") in DONE_MESSAGES.values():
                bad("stop_reason.message_ko", reason["message_ko"], UNDONE_MESSAGE % reason["message_ko"].strip().rstrip("."))
            shown("stop_reason.message_ko", reason["message_ko"])
    if "ignored_sections" in have:
        for where, x in items("ignored_sections"):
            text(where, x, "절 이름 글자")
    for c, roles in (("outputs", [r for r, _ in ROLES]), ("work_outputs", WORK_ROLES)):
        if c in have and cells(c, body[c], roles):
            for role in roles:
                absolute("%s.%s" % (c, role), body[c][role])
    if "output_record" in have:
        absolute("output_record", body["output_record"])
    if "moved" in have:
        for where, x in items("moved"):
            cells(where, x, MOVED_CELLS)
    if "counts" in have and cells("counts", body["counts"], COUNT_CELLS):
        for c in COUNT_CELLS:
            if type(body["counts"][c]) is not int:
                bad("counts.%s" % c, body["counts"][c], "정수")
    if "next" in have:
        codes = doc_column(RESULT_DOC, "코드")
        for where, x in items("next"):
            if not cells(where, x, NEXT_CELLS):
                continue
            if x["action"] not in codes:
                bad(where + " action", x["action"], "run-result-format.md 2장 행동 코드 가운데 하나. %s" % ", ".join(codes))
            for c in ("label", "condition", "command"):
                if text("%s %s" % (where, c), x[c]) and c != "command":
                    shown("%s %s" % (where, c), x[c])
            if x["label"] == "":
                bad(where + " label", "", "사람에게 보일 한 줄")
            if not isinstance(x["args"], dict):
                bad(where + " args", x["args"], "행동에 넘길 인자 객체. 없으면 {}")
    if "leftovers" in have:
        for where, x in items("leftovers"):
            if cells(where, x, LEFTOVER_CELLS):
                text(where + " role", x["role"])
                if not (isinstance(x["path"], str) and os.path.isabs(x["path"])):
                    bad(where + " path", x["path"], "/로 시작하는 작업 폴더 절대 경로")
                text(where + " edition", x["edition"], "'1차'처럼 적은 글자")
                if type(x["usable"]) is not bool:
                    bad(where + " usable", x["usable"], "true 나 false")
    for c in NUMBER_CELLS:
        for fault in number_cell_faults(c, body[c], body["mode"]) if c in have else ():
            bad(*fault)
    for fault in pair.faults if pair else ():
        bad(*fault)
    if "resume_from" in have and not isinstance(body["resume_from"], (str, type(None))):
        bad("resume_from", body["resume_from"], "글자나 null")
    if "self_repairs" in have:
        items("self_repairs")
    if "elapsed" in have and (type(body["elapsed"]) is not int or body["elapsed"] < 0):
        bad("elapsed", body["elapsed"], "초 단위 정수")
    return faults


class UndonePair(typing.NamedTuple):
    """해결·삭제 표기가 멈춘 호출의 결과와 끝난 상태의 짝을 어긴 곳."""
    faults: list        # [(칸, 적힌 값, 맞는 값)]. 번호마다의 결과, 빈 두 칸, status
    codes: tuple        # 맞는 stop_reason.code 들. 비었으면 짝으로 보지 않고 멈춤 목록의 코드인지만 본다
    code_want: str      # stop_reason.code 의 맞는 값 글


def undone_pair(body, have):
    """받은 번호를 하나도 처리하지 못한 해결·삭제 표기(두 칸의 원소가 모두 「못 풂」·「못 지움」)와 받을 수 없는 번호로 거절한 멈춤
    코드(DROP_REFUSED·RESOLVE_REFUSED)의 짝(run-result-format.md 3장, 작업목록 48-1·48-3). 그런 호출이 아니면 None 이다.
    번호를 하나도 처리하지 못한 호출은 스크립트가 멈춘 호출이라 완료·멈춤 대기가 아니고, '입력 필요'면 코드는 UNDONE_CODES 가운데
    하나다. 「틀린 번호가 섞여 …」 까닭이 있거나 거절 코드를 적은 호출은 거절한 호출이라 '입력 필요'이고 번호를 모두 못 한 결과로
    적는다."""
    reason = body["stop_reason"] if isinstance(body.get("stop_reason"), dict) else {}
    code, status = reason.get("code"), body["status"]
    if body["mode"] != "--note":    # 두 칸에 원소가 있으면 number_cell_faults 가 빈 목록으로 고치라고 한다
        return UndonePair([("stop_reason.code", code, "멈춘 까닭의 코드. %s 는 해결·삭제 표기를 받는 --note 만 낸다" % code)], (), "") \
            if code in REFUSED and status != DONE else None
    items = [(c, i, x) for c in NUMBER_CELLS if c in have and isinstance(body[c], list)
             for i, x in enumerate(body[c], 1) if isinstance(x, dict)]
    not_run = any(x.get("reason") == NOT_RUN for _, _, x in items)
    stopped = bool(items) and all(x.get("result") == NUMBER_CELLS[c].undone for c, _, x in items)
    refused = code in REFUSED and status != DONE      # 완료면 code 를 null 로 고치라는 완료 글 검사가 먼저다
    if not (stopped or not_run or refused):
        return None
    faults = []
    if not_run or refused:
        why = "「%s」 까닭이 있는 호출은" % NOT_RUN if not_run else "멈춤 코드가 %s 인 호출은" % code
        for c, i, x in items:
            undone = NUMBER_CELLS[c].undone
            if x.get("result") != undone:
                faults.append(("%s 의 %d번째 원소 result" % (c, i), x.get("result"),
                               "「%s」. %s 받은 번호를 모두 「%s」으로 적는다" % (undone, why, undone)))
        if not items:
            faults.append(("hold_results", body.get("hold_results"), "받은 번호를 모두 「못 풂」으로 적은 목록(계획 No.는 plan_results 에 "
                           "「못 지움」으로 적는다). %s 는 %s가 받은 번호를 거절한 멈춤이다. 스크립트 detail 「보류 처리 결과」·「계획 취소 결과」를 "
                           "옮긴다" % (code, REFUSED[code])))
    if (not_run or refused) and status != INPUT_NEEDED:
        faults.append(("status", status, "'%s'. %s 받을 수 없는 번호로 호출 전체를 거절한 입력 쪽 멈춤이다(stop-catalog.md 3장 종료 코드 "
                       "2)" % (INPUT_NEEDED, code + " 는" if refused else "「%s」 까닭이 있는 호출은" % NOT_RUN)))
    elif stopped and status in (DONE, WAITING):
        faults.append(("status", status, "'%s'. 받은 번호를 모두 「못 풂」·「못 지움」으로 적은 호출은 해결·삭제 표기가 멈춘 호출이라 완료나 "
                       "멈춤 대기가 아니다. 받을 수 없는 번호로 거절했거나 파일을 읽지 못했으면 '%s'이고, 형식 어긋남이 두 번 걸렸으면 "
                       "'실패(스킬 쪽)'다" % (INPUT_NEEDED, INPUT_NEEDED)))
    codes, headed = (), None
    if (stopped or not_run) and status in (INPUT_NEEDED, DONE, WAITING):   # 실패·중단으로 끝난 멈춤은 그 까닭의 코드를 적는다
        codes = UNDONE_CODES["plan_results" if any(c == "plan_results" for c, _, _ in items) else "hold_results"]
        codes = tuple(c for c in codes if c in REFUSED or not not_run)
        heads = {c for c, head in REFUSED_HEAD.items() for _, _, x in items if str(x.get("reason") or "").startswith(head)}
        if len(heads) == 1 and heads <= set(codes):
            codes = tuple(heads)
            headed = "까닭 글이 「%s」로 시작해 %s가 받은 번호를 거절한 호출이다" % (REFUSED_HEAD[codes[0]], REFUSED[codes[0]])
    said = "; ".join("%s 는 %s" % (c, UNDONE_SAYS[c]) for c in codes)
    want = ("'%s'. %s" % (codes[0], headed or "「%s」 까닭이 있어 받은 번호를 거절한 호출이다" % NOT_RUN if not_run else headed or said)
            if len(codes) == 1 else
            "%s 가운데 하나. 받은 번호를 하나도 처리하지 못하고 '%s'로 끝난 해결·삭제 표기의 코드다(%s)"
            % ("·".join("'%s'" % c for c in codes), INPUT_NEEDED, said))
    return UndonePair(faults, codes, want)


def number_cell_faults(cell, items, mode):
    """번호마다의 결과 칸 cell 이 규칙과 다른 곳 [(칸, 적힌 값, 맞는 값)]. 맞는 값 글은 그 자리에 적을 값을 짚는다."""
    rule = NUMBER_CELLS[cell]
    no = rule.keys[0]
    if not isinstance(items, list):
        return [(cell, items, "목록. 해결·삭제 표기가 없는 호출은 빈 목록")]
    if items and mode != "--note":
        return [(cell, items, "빈 목록. 원소는 해결·삭제 표기를 받는 --note 에만 둔다")]
    out = []
    for i, x in enumerate(items, 1):
        where = "%s 의 %d번째 원소" % (cell, i)
        if not isinstance(x, dict) or set(x) != set(rule.keys):
            out.append((where, x, "칸이 %s 인 객체" % "·".join(rule.keys)))
            continue
        if not rule.is_number(x[no]):
            out.append(("%s %s" % (where, no), x[no], rule.form))
        if "status" in x and not (x["status"] is None or isinstance(x["status"], str)):
            out.append(("%s status" % where, x["status"], "호출 뒤 요청 상태 글자. 요청서에 없는 번호면 null"))
        if x["result"] not in rule.words:
            out.append(("%s result" % where, x["result"], "「%s」 가운데 하나" % "」·「".join(rule.words)))
        elif x["result"] in rule.status_of and x["status"] != rule.status_of[x["result"]]:
            out.append(("%s status" % where, x["status"], "'%s'. 결과가 「%s」인 번호의 호출 뒤 요청 상태다" % (
                rule.status_of[x["result"]], x["result"])))
        told = isinstance(x["reason"], str) and x["reason"] != ""
        if x["result"] == rule.undone and not told:
            out.append(("%s reason" % where, x["reason"], "못 한 까닭 한 줄. 결과가 「%s」이다" % rule.undone))
        elif x["result"] != rule.undone and x["reason"] is not None:
            out.append(("%s reason" % where, x["reason"], "null. 결과가 「%s」이 아니다" % rule.undone))
    numbers = [x[no] for x in items if isinstance(x, dict) and no in x]
    if not out and numbers != sorted(set(numbers), key=rule.order):
        want = sorted(set(numbers), key=rule.order)
        out.append((cell, numbers, "번호가 %s 인 목록. %s 차례로 놓고 같은 번호를 겹쳐 적지 않는다" % (
            json.dumps(want, ensure_ascii=False), rule.form.split("(")[0])))
    return out


def received_faults(body, received):
    """해결·삭제 표기가 받은 번호 received({칸: 번호 목록})와 두 칸에 적힌 번호가 다른 곳(작업목록 47-4-3). 번호를 하나도 받지 않았으면 두
    칸이 모두 비어 있어야 한다."""
    faults = []
    for cell, rule in NUMBER_CELLS.items():
        written, want = [x[rule.keys[0]] for x in body.get(cell) or []], sorted(set(received[cell]), key=rule.order)
        if written != want:
            said = ("번호가 %s 인 목록. 이 호출의 해결·삭제 표기가 받은 번호를 빠짐없이 차례대로 적는다" % json.dumps(want, ensure_ascii=False)
                    if want else "빈 목록. 'result-check'에 받은 번호를 주지 않았다")
            faults.append({"칸": cell, "적힌 값": written, "맞는 값": said + ". 받은 번호가 다르면 'result-check'에 '--id'와 '--plan'으로 "
                                                                      "다시 준다"})
    return faults


class Parser(argparse.ArgumentParser):
    def error(self, message):  # 인자 오류도 거절 형식(종료 2, JSON 하나)으로 낸다
        raise Stop("인자를 읽지 못했다: %s" % message)


def nfc(text):
    return unicodedata.normalize("NFC", text)


def _fold(path):
    """두 경로를 견줄 글자. 심볼릭 링크를 풀고 NFC 로 맞춘 뒤 대소문자를 접는다(결정 260)."""
    return nfc(os.path.realpath(path)).casefold()


def same(a, b):
    """두 경로가 같은 폴더·파일인가. 둘 다 있으면 파일 시스템에 묻는다(대소문자·정규화를 가리는지는 파일 시스템마다
    다르다). 하나라도 없으면 접은 글자로 견준다(결정 239·260)."""
    if os.path.exists(a) and os.path.exists(b):
        try:
            return os.path.samefile(a, b)
        except (OSError, ValueError):
            pass
    return _fold(a) == _fold(b)


def path_key(path):
    """같은 파일을 한 번만 세는 열쇠. 있는 파일은 (st_dev, st_ino), 없는 파일은 same 이 견주는 접은 글자다. 대소문자만 다른
    경로와 하드 링크가 같은 열쇠를 받는다(결정 282)."""
    try:
        st = os.stat(path)
    except (OSError, ValueError):
        return ("글자", _fold(path))
    return ("파일", st.st_dev, st.st_ino)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def names(folder):
    """폴더의 {NFC 이름: 실제 이름}. 폴더가 없으면 빈 사전."""
    try:
        return {nfc(raw): raw for raw in sorted(os.listdir(folder))}
    except FileNotFoundError:
        return {}
    except OSError as e:
        raise Stop("폴더를 읽지 못했다", {"폴더": folder, "까닭": e.strerror or str(e)})


def is_work(folder):
    """출력 기록 파일이나 진행 상태 파일이 있으면 작업 폴더다."""
    return any(n.endswith(RECORD_SUFFIX) or n.endswith(PROGRESS_SUFFIX) for n in names(folder))


#: 스킬이 쓰는 차수 이름(차수 파일, 회차 사본, 외부 수정 사본, 수정 요청서·계획서, 이름 대응표, 실행 결과). 출력 폴더에는
#: 차수 없는 이름만 두므로(결정 220) 받은 파일 이름이 이 모양이면 그 파일의 폴더는 작업 폴더다. 「인사-CQ-1차.md」처럼
#: 차수로 끝나는 입력 문서 이름은 이 모양이 아니다(결정 237)
DOC_PARTS = r"온톨로지-(?:정의|설계-리포트|검증-리포트|검증-분석-결과|원천-대조-보고서|수정-요청|수정-계획)"
ROUND_NAME = re.compile(r"-%s-[1-9]\d*차(?:-r[1-9]\d*|-외부수정)?\.(?:md|json)$|-(?:이름-대응표|실행결과)-[1-9]\d*차\.json$"
                        % DOC_PARTS)
#: 받은 파일 이름에서 <이름>을 읽는다(결정 234). 사람-수정으로 옮기며 붙은 '-2' 같은 꼬리도 받는다
NAMED = re.compile(r"(.+?)-(?:%s|이름-대응표|실행결과)(?:-[1-9]\d*차)?(?:-r[1-9]\d*|-외부수정)?(?:-[1-9]\d*)?\.(?:md|json)" % DOC_PARTS)


def record_path(work, name):
    return os.path.join(work, "%s%s" % (name, RECORD_SUFFIX))


def output_name(name, part):
    return "%s-온톨로지-%s.md" % (name, part)


# ── where ─────────────────────────────────────────────────────────────────────

def _relative(base, value, key):
    if not isinstance(value, str) or not value.strip():
        raise Stop("inputs.json '%s' 칸이 비지 않은 글자가 아니다" % key, {"칸": key, "값": value})
    if "\x00" in value:
        raise Stop("inputs.json '%s' 칸에 NUL 글자가 있다" % key, {"칸": key, "값": value})
    parts = value.replace("\\", "/").split("/")
    if os.path.isabs(value) or ".." in parts:
        raise Stop("inputs.json '%s' 칸은 inputs.json 폴더 기준 상대 경로여야 하고 '..'을 받지 않는다" % key,
                   {"칸": key, "값": value})
    if os.path.normpath(value.replace("\\", "/")) == ".":
        raise Stop("inputs.json '%s' 칸이 inputs.json 폴더 자신을 가리킨다. 그 폴더 아래 하위 폴더 이름을 준다" % key,
                   {"칸": key, "값": value})
    return os.path.normpath(os.path.join(base, value))


def _from_inputs(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise Stop("inputs.json 을 읽지 못했다", {"파일": path, "까닭": str(e)})
    if not isinstance(data, dict):
        raise Stop("inputs.json 이 JSON 객체가 아니다", {"파일": path})
    return _inputs_folders(data, os.path.dirname(os.path.abspath(path)))


def _inputs_folders(data, base):
    """inputs.json 칸(data)과 그 폴더(base)로 정한 (작업 폴더, 출력 폴더). work_dir 칸이 없으면 <output_dir>-작업 이다. 칸이 맞지
    않으면 Stop. where·expected_out·run_env 가 같은 규칙으로 작업 폴더를 정한다(관문 51 결함 4)."""
    out = _relative(base, data.get("output_dir"), "output_dir")
    work = data.get("work_dir")
    work = _relative(base, work, "work_dir") if work is not None else out + WORK_SUFFIX
    return work, out


def expected_out(work):
    """작업 폴더의 정해진 출력 폴더(결정 233). 위 폴더들 가운데 inputs.json 이 있고 그 work_dir 이 이 작업 폴더이면 그
    output_dir 이다. 그런 inputs.json 이 없으면 None(대화 실행은 where 가 받은 값과 출력 기록을 따른다). 작업 폴더 바로 위
    폴더의 inputs.json 은 앱 배치에서 이 작업 폴더를 정하는 파일이라 읽지 못하거나 칸이 맞지 않으면 Stop 이고, 더 위 폴더의
    것은 다른 실행의 것일 수 있어 건너뛴다(결정 261)."""
    folder = os.path.dirname(os.path.abspath(work))
    first = True
    while True:
        path = os.path.join(folder, "inputs.json")
        if os.path.isfile(path):
            try:
                got_work, got_out = _from_inputs(path)
            except Stop as e:
                if first:
                    raise Stop("작업 폴더 바로 위 폴더의 inputs.json 을 읽지 못해 정해진 출력 폴더를 확인하지 못했다. "
                               "inputs.json 을 고치거나 다른 곳으로 옮긴 뒤 다시 부른다",
                               dict(e.detail, 파일=path, 까닭="%s(%s)" % (e, e.detail["까닭"]) if "까닭" in e.detail else str(e)),
                               hint="작업 폴더 바로 위 폴더의 inputs.json 을 고치거나 다른 곳으로 옮긴 뒤 같은 하위 명령을 다시 부른다")
                got_work = None
            if got_work is not None and same(got_work, work):
                return got_out
        parent = os.path.dirname(folder)
        if parent == folder:
            return None
        folder, first = parent, False


def record_faults(rec):
    """출력 기록 파일 칸의 형식 어긋남 목록(결정 233)."""
    faults = []
    if not isinstance(rec.get("name"), str) or not rec["name"]:
        faults.append("name 칸이 비지 않은 글자가 아니다")
    if not _positive(rec.get("round")):
        faults.append("round 칸이 1 이상 정수가 아니다")
    od = rec.get("output_dir")
    if not isinstance(od, str) or not od.strip() or os.path.isabs(od) or os.path.normpath(od) == ".":
        faults.append("output_dir 칸이 작업 폴더 기준 비지 않은 상대 경로가 아니거나 작업 폴더 자신('.')이다")
    if not isinstance(rec.get("files"), list):
        faults.append("files 칸이 목록이 아니다")
    for key in ("removed", "moved", "converter_outputs"):   # 이력 칸은 없으면 빈 목록으로 본다
        if key in rec and not isinstance(rec[key], list):
            faults.append("%s 칸이 목록이 아니다" % key)
    for i, f in enumerate(rec["files"] if isinstance(rec.get("files"), list) else []):
        if not isinstance(f, dict) or not all(isinstance(f.get(k), str) for k in ("role", "output", "source", "sha256")):
            faults.append("files[%d] 가 role·output·source·sha256 글자 칸을 가진 객체가 아니다" % i)
    for i, m in enumerate(rec["moved"] if isinstance(rec.get("moved"), list) else []):
        if not isinstance(m, dict) or not all(isinstance(m.get(k), str) for k in ("role", "output", "to", "sha256", "how")) \
                or not isinstance(m.get("recorded_sha256"), (str, type(None))):
            faults.append("moved[%d] 가 role·output·to·sha256·how 글자 칸과 recorded_sha256(글자나 null)을 가진 객체가 아니다" % i)
            continue
        if "round" in m and not _positive(m["round"]):     # round·base_round 가 없는 옛 원소는 받는다(결정 255)
            faults.append("moved[%d].round 칸이 1 이상 정수가 아니다" % i)
        if "base_round" in m and m["base_round"] is not None and not _positive(m["base_round"]):
            faults.append("moved[%d].base_round 칸이 1 이상 정수나 null 이 아니다" % i)
    if "incomplete" in rec and not isinstance(rec["incomplete"], bool):
        faults.append("incomplete 칸이 참·거짓이 아니다")
    faults += ["%s 칸에 NUL 글자가 있다" % where for where, value in _path_cells(rec)
               if isinstance(value, str) and "\x00" in value]
    return faults


def _positive(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def _path_cells(rec):
    """이름과 경로로 쓰는 글자 칸의 (자리, 값) 목록(결정 261). 형이 맞지 않는 칸은 다른 검사가 맡는다."""
    cells = [("name", rec.get("name")), ("output_dir", rec.get("output_dir"))]
    for key, subkeys in (("files", ("role", "output", "source")), ("moved", ("output", "to"))):
        items = rec.get(key) if isinstance(rec.get(key), list) else []
        cells += [("%s[%d].%s" % (key, i, k), item.get(k)) for i, item in enumerate(items) if isinstance(item, dict)
                  for k in subkeys]
    return cells


def read_record(path, broken=Stop):
    """출력 기록 파일 사전. 파일이 없으면 None. 읽지 못하거나 형식이 맞지 않으면 broken(Stop 또는 NotCopied)."""
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError) as e:
        raise broken("출력 기록 파일을 읽지 못했다", {"출력 기록 파일": path, "까닭": str(e)}, hint=BROKEN_HINT)
    faults = ["JSON 객체가 아니다"] if not isinstance(rec, dict) else record_faults(rec)
    if faults:
        raise broken("출력 기록 파일의 형식이 맞지 않는다", {"출력 기록 파일": path, "어긋남": faults}, hint=BROKEN_HINT)
    return rec


def _record_files(work, name=None):
    """작업 폴더의 (이름, 출력 기록 파일 경로) 목록. name 을 받으면 그 이름의 기록만."""
    return [(n[:-len(RECORD_SUFFIX)], os.path.join(work, raw)) for n, raw in names(work).items()
            if n.endswith(RECORD_SUFFIX) and (name is None or n == nfc(name) + RECORD_SUFFIX)]


def _out_of_work(work, name=None):
    """작업 폴더만 받았을 때의 출력 폴더. 그 이름(없으면 모든 이름)의 출력 기록 파일 output_dir 이 하나로 모이면 그 폴더,
    갈리면 거절, 기록이 없으면 이름 끝 '-작업'을 뗀 옆 폴더(결정 234)."""
    outs = {}
    for _, path in _record_files(work, name):
        rec = read_record(path)
        out = os.path.normpath(os.path.join(work, rec["output_dir"]))
        outs.setdefault(_fold(out), out)
    if len(outs) == 1:
        return next(iter(outs.values()))
    if len(outs) > 1:
        raise Stop("작업 폴더에 출력 기록 파일이 여럿이고 적힌 출력 폴더가 서로 다르다. '--name'으로 이름을 준다",
                   {"작업 폴더": work, "출력 폴더 후보": sorted(outs.values())})
    base = nfc(os.path.basename(work))
    if base.endswith(WORK_SUFFIX) and len(base) > len(WORK_SUFFIX):
        return os.path.join(os.path.dirname(work), base[:-len(WORK_SUFFIX)])
    raise Stop("작업 폴더에 출력 기록 파일이 없고 이름이 '-작업'으로 끝나지 않아 출력 폴더를 정하지 못했다. "
               "'--work <그 폴더>'와 '--out <새 출력 폴더>'를 함께 주거나, '--from'과 '--out'을 함께 준다", {"작업 폴더": work})


def _paired_work(out, name=None):
    """출력 폴더만 알 때의 작업 폴더(결정 231). 같은 위 폴더 아래에서 출력 기록 파일의 output_dir 이 이 출력 폴더를
    가리키는 폴더가 하나면 그 폴더, 없으면 <출력 폴더 이름>-작업, 둘 이상이면 거절."""
    parent, found = os.path.dirname(out), []
    try:
        siblings = sorted(os.listdir(parent))
    except OSError:
        siblings = []
    for raw in siblings:
        cand = os.path.join(parent, raw)
        if not os.path.isdir(cand) or same(cand, out):
            continue
        try:
            entries = os.listdir(cand)
        except OSError:
            continue
        for entry in sorted(entries):
            n = nfc(entry)
            if not n.endswith(RECORD_SUFFIX) or (name and n != nfc(name) + RECORD_SUFFIX):
                continue
            rec = _load(os.path.join(cand, entry))
            if rec is not None and record_faults(rec):   # 형식이 맞지 않는 옆 폴더 기록은 건너뛴다(결정 261)
                rec = None
            od = rec.get("output_dir") if rec else None
            if isinstance(od, str) and od.strip() and same(os.path.join(cand, od), out):
                found.append(cand)
                break
    if len(found) > 1:
        raise Stop("출력 폴더를 가리키는 출력 기록 파일이 있는 작업 폴더가 여럿이다. '--work'로 작업 폴더를 준다",
                   {"출력 폴더": out, "작업 폴더 후보": found})
    return found[0] if found else os.path.join(parent, os.path.basename(out) + WORK_SUFFIX)


def _human_parent(folder):
    """폴더가 <출력 폴더>/사람-수정/<YYYY-MM-DD> 이면 그 <출력 폴더>, 아니면 None(결정 231)."""
    up = os.path.dirname(folder)
    if DATE_DIR.fullmatch(nfc(os.path.basename(folder))) and nfc(os.path.basename(up)) == HUMAN_DIR:
        return os.path.dirname(up)
    return None


def name_of(received):
    """받은 파일 이름에서 읽은 <이름>. 스킬이 쓰는 이름이 아니면 None."""
    m = NAMED.fullmatch(nfc(os.path.basename(received))) if received else None
    return m.group(1) if m else None


def check_pair(work, out):
    """두 폴더가 같은 위 폴더 아래 서로 다른 폴더이고 출력 폴더가 작업 폴더가 아닌지 본다. NFC 로 맞춰 견주고, 출력 폴더
    경로는 작업 폴더의 위 폴더 글자로 다시 짓는다."""
    work, out = os.path.abspath(work), os.path.abspath(out)
    detail = {"작업 폴더": work, "출력 폴더": out}
    if same(work, out):
        raise Stop("작업 폴더와 출력 폴더가 같다", detail)
    if not same(os.path.dirname(work), os.path.dirname(out)):
        raise Stop("작업 폴더와 출력 폴더의 위 폴더가 다르다. 두 폴더는 같은 위 폴더 아래 나란히 둔다", detail)
    out = os.path.join(os.path.dirname(work), os.path.basename(out))
    if is_work(out):
        raise Stop("출력 폴더에 출력 기록 파일이나 진행 상태 파일이 있다. 작업 폴더를 출력 폴더로 준 것이면 "
                   "'--work'로 주고, 나누기 전 판본이 쓴 폴더이면 '--out'에 새 폴더를 준다", detail)
    return work, out


def check_expected(work, out):
    """위 폴더의 inputs.json 이 이 작업 폴더의 출력 폴더를 정했으면 out 이 그 폴더인지 본다(결정 233)."""
    exp = expected_out(work)
    if exp is not None and not same(exp, out):
        raise Stop("출력 폴더가 inputs.json 이 정한 출력 폴더와 다르다", {"작업 폴더": work, "출력 폴더": out,
                                                                 "inputs.json 의 출력 폴더": exp})


def where(inputs=None, out=None, work=None, received=None, cwd=None, name=None):
    """(작업 폴더 절대 경로, 출력 폴더 절대 경로, 이름). 이름은 받은 파일이 정의 문서이면 대조할 이름(결정 297), 아니면
    받은 name 이다."""
    cwd = cwd or os.getcwd()
    folder_name = name or name_of(received)
    if inputs is None and out is None and work is None and received is None:
        if os.path.isfile(os.path.join(cwd, "inputs.json")):
            inputs = os.path.join(cwd, "inputs.json")
        elif is_work(cwd):
            work = cwd
        else:
            raise Stop("작업 폴더와 출력 폴더를 정할 입력이 없다. '--out'이나 '--work'를 준다", {"명령을 돌리는 폴더": cwd})
    if inputs is not None:
        got_work, got_out = _from_inputs(inputs)
        for given, got, flag in ((work, got_work, "--work"), (out, got_out, "--out")):
            if given is not None and not same(given, got):
                raise Stop("'%s' 값이 inputs.json 값과 다르다" % flag, {flag: os.path.abspath(given), "inputs.json": got})
        work, out = got_work, got_out
    elif work is None and received is not None:
        folder = os.path.dirname(os.path.abspath(received))
        if is_work(folder) or ROUND_NAME.search(nfc(os.path.basename(received))):
            work = folder
        elif out is None:
            out = _human_parent(folder) or folder
    if work is not None and out is None:
        out = _out_of_work(os.path.abspath(work), folder_name)
    elif out is not None and work is None:
        out = os.path.abspath(out)
        work = _paired_work(out, folder_name)
    work, out = check_pair(work, out)
    check_expected(work, out)
    if received is not None and is_definition(received):
        name = definition_name(work, received, name)
    return work, out, name


def definition_name(work, received, name=None):
    """받은 정의 문서와 대조할 이름(결정 297). --name, 파일 이름의 <이름>에 검증 분석 결과가 있으면 그 이름, 아니면 작업
    폴더에서 검증 분석 결과가 있는 이름이 하나일 때 그 이름이다. 정하지 못하면 FOLDER_INPUT 으로 거절한다."""
    if name:
        if analysis_names(work, name):
            return nfc(name)
        missing = name
    else:
        missing = name_of(received)
        if missing and analysis_names(work, missing):
            return missing
        found = analysis_names(work)
        if len(found) == 1:
            return found[0]
        if len(found) > 1:
            raise Stop("받은 정의 문서와 대조할 이름을 정하지 못했다. 작업 폴더에 이름이 여럿이니 '--name <이름>'으로 대조할 "
                       "이름을 준다", {"받은 파일": os.path.abspath(received), "작업 폴더": work, "후보 이름": found,
                                     "까닭": "작업 폴더에 검증 분석 결과가 있는 이름이 여럿이다"},
                       hint="받은 정의 문서가 어느 온톨로지의 것인지 후보 이름에서 사람에게 고르게 하고, '--name <이름>'을 더해 "
                            "같은 하위 명령을 다시 부른다")
    raise Stop(NO_WORK_FOR_DEFINITION, {"받은 파일": os.path.abspath(received), "작업 폴더": work,
                                        "까닭": "작업 폴더에 %s검증 분석 결과가 없다" % ("'%s'의 " % missing if missing else "")
                                        if os.path.isdir(work) else "작업 폴더가 없다"},
               hint="받은 정의 문서를 낸 작업 폴더를 '--work'로 주고 같은 하위 명령을 다시 부른다")


DEFINITION_NAME = re.compile(r".+-온톨로지-정의")
DEFINITION_TITLE = re.compile(r"#\s+\S.*\s온톨로지 정의\s*")
ANALYSIS_NAME = re.compile(r"(.+)-온톨로지-검증-분석-결과(?:-[1-9]\d*차)?\.md")


def is_definition(path):
    """받은 파일이 정의 문서인가. NFC 로 맞춘 파일 이름이 '<이름>-온톨로지-정의'로 시작하거나 첫 '# ' 제목이
    '<이름> 온톨로지 정의'이거나(결정 278), '## Object Type'절과 '## Link Type'절이 모두 있다(결정 324). 절 제목은
    정의 문서 검사기와 같이 check_design_doc.section_key 로 읽는다. 첫 BOM 은 _text_lines 가 뗀다."""
    if DEFINITION_NAME.match(nfc(os.path.basename(path))):
        return True
    lines = _text_lines(path) or []
    heading = next((ln for ln in lines if ln.startswith("# ")), None)
    if heading is not None and DEFINITION_TITLE.fullmatch(nfc(heading.rstrip("\r\n"))) is not None:
        return True
    keys = {cdd.section_key(nfc(ln)) for ln in lines}
    return bool(keys & {"objecttype", "오브젝트타입"}) and bool(keys & {"linktype", "링크타입"})


def analysis_names(work, name=None):
    """작업 폴더에 검증 분석 결과가 있는 이름 목록. name 을 받으면 그 이름만 본다. 폴더가 없으면 빈 목록이다."""
    found = sorted({m.group(1) for m in (ANALYSIS_NAME.fullmatch(n) for n in names(work)) if m})
    return [n for n in found if name is None or n == nfc(name)]


# ── 복사할 묶음 ─────────────────────────────────────────────────────────────────

def round_files(work, name):
    """역할마다 {차수: 경로}. 1차는 차수 없는 이름이고, '-1차' 이름이 함께 있으면 차수 없는 이름을 쓴다(결정 239).
    회차 사본·외부수정 파일은 이름이 달라 들지 않는다."""
    found = {role: {} for role, _ in ROLES}
    pats = {role: re.compile(r"%s-온톨로지-%s(?:-([1-9]\d*)차)?\.md" % (re.escape(nfc(name)), part)) for role, part in ROLES}
    for n, raw in names(work).items():
        for role, pat in pats.items():
            m = pat.fullmatch(n)
            if not m:
                continue
            path = os.path.join(work, raw)
            if m.group(1) is None:
                found[role][1] = path
            else:
                found[role].setdefault(int(m.group(1)), path)
    return found


def wanted(work, name):
    """(차수 N, {역할: 작업 폴더 원본 경로}). 마지막 차수의 문서를 갖추지 못하면 NotCopied."""
    files = round_files(work, name)
    analyses = files["검증 분석 결과"]
    if not analyses:
        raise NotCopied("작업 폴더에 '%s'의 검증 분석 결과가 없다" % name, {"작업 폴더": work})
    n = max(analyses)
    missing = [role for role in ALWAYS if n not in files[role]]
    if missing:
        raise NotCopied("작업 폴더에 %d차 문서가 모두 있지 않다" % n, {"작업 폴더": work, "없는 문서": missing})
    pick = {role: files[role][n] for role in ALWAYS}
    if _match_report(pick["설계 리포트"], n):
        if n not in files[SOURCE_REPORT]:
            raise NotCopied("%d차 설계 리포트 2절 원천 참고 범위가 2~4인데 작업 폴더에 %d차 원천 대조 보고서가 없다" % (n, n),
                            {"작업 폴더": work})
        pick[SOURCE_REPORT] = files[SOURCE_REPORT][n]
    return n, pick


def _match_report(report, n):
    """설계 리포트 2절 원천 참고 범위가 원천 대조 보고서를 내는 값(2~4)인가."""
    import design_options as opt
    import design_report_index as dri
    try:
        opts = opt.read_options(dri.read_report(report))
    except (dri.ReportError, opt.OptionRowError) as e:
        raise NotCopied("%d차 설계 리포트 2절 원천 참고 범위를 읽지 못했다" % n, {"설계 리포트": report, "까닭": str(e)})
    return opt.SOURCE_USE[opts.source_use].match_report


# ── 출력 기록 파일 ───────────────────────────────────────────────────────────────

def _load(path):
    """JSON 객체. 없거나 읽지 못하거나 객체가 아니면 None."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _umask_mode():
    """보통 파일 권한(0o666)에서 umask 를 뺀 값(결정 239)."""
    mask = os.umask(0)
    os.umask(mask)
    return 0o666 & ~mask


def _write_atomic(path, write, mode):
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".publish-", dir=os.path.dirname(path))
        with os.fdopen(fd, "wb") as f:
            write(f)
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    except OSError as e:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)
        raise WriteFail("파일을 쓰지 못했다", {"파일": path, "까닭": e.strerror or str(e)})


def _copy_file(src, dst):
    def write(f):
        with open(src, "rb") as s:
            shutil.copyfileobj(s, f)
    _write_atomic(dst, write, stat.S_IMODE(os.stat(src).st_mode))


def _write_record(rec_file, record):
    _write_atomic(rec_file, lambda f: f.write((json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")),
                  _umask_mode())


def _aside(out, dst, today, taken):
    """사람이 고친 출력 파일을 옮길 자리(계획). 파일이 있거나 이번 계획이 잡은 자리면 확장자 앞에 -2, -3 을 붙인다."""
    folder = os.path.join(out, HUMAN_DIR, today)
    stem, ext = os.path.splitext(os.path.basename(dst))
    to, k = os.path.join(folder, stem + ext), 2
    while os.path.lexists(to) or to in taken:
        to, k = os.path.join(folder, "%s-%d%s" % (stem, k, ext)), k + 1
    taken.add(to)
    return to


def _move_aside(out, dst, to):
    """dst 를 계획한 자리 to 로 옮기고 옮긴 자리를 돌려준다. 그새 to 에 파일이 생겼으면 다음 꼬리 번호 자리로 옮긴다."""
    try:
        os.makedirs(os.path.dirname(to), exist_ok=True)
        if os.path.lexists(to):
            to = _aside(out, dst, os.path.basename(os.path.dirname(to)), set())
        os.replace(dst, to)
    except OSError as e:
        raise WriteFail("사람이 고친 출력 파일을 옮기지 못했다", {"파일": dst, "까닭": e.strerror or str(e)})
    return to


def _without_scale(path):
    """정의 문서 글에서 맨 앞 '## ' 절이 '## 규모'이면 그 절(다음 '## ' 제목 앞까지)의 제목 줄, 빈 줄, 첫 표(이어진 '|' 줄
    묶음)만 뺀 글. 그 절의 다른 글은 남긴다(결정 256). 읽지 못하면 None."""
    try:
        with open(path, encoding="utf-8", newline="") as f:
            lines = f.read().splitlines(keepends=True)
    except (OSError, UnicodeDecodeError):
        return None
    for i, line in enumerate(lines):
        if not line.startswith("## "):
            continue
        if line.rstrip() != SCALE_HEAD:
            break
        j = i + 1
        while j < len(lines) and not lines[j].startswith("## "):
            j += 1
        kept, table = [], "앞"            # 첫 표의 앞·안·뒤
        for row in lines[i + 1:j]:
            if row.startswith("|") and table != "뒤":
                table = "안"
                continue
            if table == "안":
                table = "뒤"
            if row.strip():
                kept.append(row)
        return "".join(lines[:i] + kept + lines[j:])
    return "".join(lines)


def _same_but_scale(a, b):
    """두 정의 문서가 맨 앞 규모 절만 다른가(결정 236)."""
    x = _without_scale(a)
    return x is not None and x == _without_scale(b)


def _base_round(prev, role, oname, dst, cur, n):
    """옮길 출력 파일의 (바탕 차수, 쓰지 못한 표지 글, 앞 기록 files[]로 짐작했는가). 정의 문서 규모 표에 차수 표지가 있으면
    그 차수이고, 읽지 못하거나 이번 차수 n 보다 뒤이면 바탕 차수는 None 이고 표지 글을 함께 돌려준다(결정 278·306). 표지가
    없는 정의 문서의 해시 cur 가 앞 기록 moved[] 정의 문서 원소의 해시와 같으면 그 원소들의 가장 이른 바탕 차수다(사람이 옮긴
    파일을 출력 폴더로 되돌린 경우, 결정 279). 그 밖은 앞 기록 files[]에서 같은 출력 이름 원소의 source 차수(차수 없는 이름은
    1)이고 셋째 값이 참이다(결정 255·359). 앞 기록이나 그 원소가 없으면 None 이다."""
    if role == ALWAYS[0]:
        mark = _round_mark(dst)
        if mark is not None:
            base, text = mark
            return (base, None, False) if base is not None and base <= n else (None, text or "빈 칸", False)
        known = [m["base_round"] for m in (prev or {}).get("moved", [])
                 if m["role"] == role and m["sha256"] == cur and _positive(m.get("base_round"))]
        if known:
            return min(known), None, False
    for f in (prev or {}).get("files", []):
        if nfc(f["output"]) == oname:
            m = SOURCE_ROUND.search(nfc(f["source"]))
            return (int(m.group(1)) if m else 1), None, True
    return None, None, False


def _how(role, base, n, unusable=None, guessed=False):
    """옮긴 파일의 반영 방법. 정의 문서는 바탕 차수로 가르고, 쓰지 못한 표지가 있으면 그 표지 글을 앞에 붙인다(결정 255·306).
    바탕을 앞 기록 files[]로 짐작했으면(guessed) 앞 차수 글에 그 짐작을 밝힌다(결정 359)."""
    if role != ALWAYS[0]:
        return REPORT_HOW
    if base == n:
        return DEFINITION_HOW
    if base is not None and base < n:
        return (FILES_BASE_HOW if guessed else OLD_BASE_HOW) % (base, n)
    return (UNUSABLE_MARK_HOW % unusable if unusable else "") + UNKNOWN_BASE_HOW


def _plan(out, pick, name, prev, n, today):
    """역할마다 할 일(옮김·지움·복사)과 옮길 자리. 파일을 읽기만 하므로 읽기 실패는 아무것도 바꾸기 전에 난다(결정 257)."""
    recorded = {f["output"]: f["sha256"] for f in (prev or {}).get("files", [])}
    steps, taken = [], set()
    for role, part in ROLES:
        oname = output_name(name, part)
        dst, src = os.path.join(out, oname), pick.get(role)
        new = sha256(src) if src else None
        cur = sha256(dst) if os.path.isfile(dst) else None
        move = None
        if cur is not None and cur != new and cur != recorded.get(oname) \
                and not (role == ALWAYS[0] and src and _same_but_scale(dst, src)):
            base, unusable, guessed = _base_round(prev, role, oname, dst, cur, n)
            move = {"role": role, "output": oname, "to": os.path.relpath(_aside(out, dst, today, taken), out), "sha256": cur,
                    "recorded_sha256": recorded.get(oname), "round": n, "base_round": base,
                    "how": _how(role, base, n, unusable, guessed)}
            cur = None
        steps.append({"role": role, "output": oname, "dst": dst, "src": src, "sha256": new, "move": move,
                      "remove": src is None and cur is not None, "copy": src is not None and cur != new})
    return steps


def copy(work, out, name, today=None):
    """출력 폴더를 채우고 출력 기록 파일을 쓴 뒤 결과 사전을 돌려준다. 차례는 계획, 앞 기록, 적용, 끝 기록이다(결정 257).
    옮기거나 지우기 전에 끝나지 않은 앞 기록을 쓰고, 적용 중 어떤 예외가 나도 실제로 한 일을 기록에 남긴 뒤 그 예외를 낸다."""
    name = nfc(name)
    work, out = check_pair(work, out)
    check_expected(work, out)
    if not os.path.isdir(work):
        raise Stop("작업 폴더가 없다", {"작업 폴더": work})
    n, pick = wanted(work, name)
    rec_file = record_path(work, name)
    prev = read_record(rec_file)
    today = today or datetime.date.today().isoformat()
    steps = _plan(out, pick, name, prev, n, today)
    try:
        os.makedirs(out, exist_ok=True)
    except OSError as e:
        raise WriteFail("출력 폴더를 만들지 못했다", {"출력 폴더": out, "까닭": e.strerror or str(e)})
    carry = bool(prev) and (prev.get("round") == n or prev.get("incomplete") is True)
    book = _Book(rec_file, prev, carry, name, n, os.path.relpath(out, work))
    stem = output_name(name, ROLES[0][1])[:-len(".md")]

    def converter_names():
        return [stem + tail for tail in CONVERTER_TAILS if os.path.isfile(os.path.join(out, stem + tail))]

    # 앞 출력 기록 뒤로 출력 폴더의 정의 문서가 바뀌었다. 이번 복사가 덮어쓰거나, 앞 복사가 덮어쓰고 끝 기록을 남기지
    # 못해 출력 정의 문서가 이번 원본과 같은데 앞 기록 files[]의 해시와 다른 경우다(결정 280)
    recorded_def = {f["output"]: f["sha256"] for f in (prev or {}).get("files", [])}.get(steps[0]["output"])
    def_changed = steps[0]["copy"] or (steps[0]["src"] is not None and steps[0]["sha256"] != recorded_def)
    planned_moved = [st["move"] for st in steps if st["move"]]
    planned_removed = [st["output"] for st in steps if st["remove"]]
    if planned_moved or planned_removed:      # 옮기거나 지우기 전에 끝나지 않은 기록을 먼저 쓴다. 못 쓰면 아무것도 바꾸지 않았다
        book.write_ahead(planned_removed, planned_moved, converter_names() if def_changed else [])
    files, removed, moved, converter, changed = [], [], [], [], False
    try:
        for st in steps:
            if st["move"]:
                to = _move_aside(out, st["dst"], os.path.join(out, st["move"]["to"]))
                moved.append(dict(st["move"], to=os.path.relpath(to, out)))
                changed = True
            if st["remove"]:
                try:
                    os.unlink(st["dst"])
                except OSError as e:
                    raise WriteFail("이번 결과에 없는 출력 파일을 지우지 못했다", {"파일": st["dst"], "까닭": e.strerror or str(e)})
                removed.append(st["output"])
                changed = True
            if st["src"] is None:
                continue
            if st["copy"]:
                _copy_file(st["src"], st["dst"])
                changed = True
            if st["role"] == ALWAYS[0] and def_changed:
                converter = converter_names()
            files.append({"role": st["role"], "output": st["output"], "source": os.path.basename(st["src"]),
                          "sha256": st["sha256"]})
    except Exception:
        book.after_failure(changed, files, removed, moved, converter)
        raise
    record = {"name": name, "round": n, "copied_at": _now(), "output_dir": book.output_dir, "files": files}
    record.update(book.history(removed, moved, converter))
    _write_record(rec_file, record)          # 못 쓰면 앞 기록(끝나지 않은 기록)이 남는다
    return result(work, out, name, record, this_round=n)


class _Book:
    """copy 한 번의 출력 기록 쓰기. 앞 기록(prev)과 그 파일의 처음 바이트를 쥐고, 끝나지 않은 기록을 쓰거나 되돌린다."""

    def __init__(self, rec_file, prev, carry, name, n, output_dir):
        self.rec_file, self.prev, self.carry, self.name, self.n, self.output_dir = rec_file, prev, carry, name, n, output_dir
        self.original = None      # 앞 기록을 먼저 쓴 뒤에만 (처음 바이트 또는 None, 권한)
        self.ahead = False

    def history(self, removed, moved, converter):
        """이력 칸. moved 는 늘 앞 기록에 쌓고(결정 255), removed·converter_outputs 는 같은 차수를 다시 복사하거나 앞 기록이
        incomplete 일 때만 이어 적는다(결정 235)."""
        before = self.prev or {}
        return {"removed": _merged(before.get("removed"), removed) if self.carry else removed,
                "moved": _merged(before.get("moved"), moved),
                "converter_outputs": _merged(before.get("converter_outputs"), converter) if self.carry else converter}

    def interim(self, files, removed, moved, converter):
        """끝나지 않은 기록. 차수는 앞 기록 그대로이고 files[]는 앞 기록 해시에 이번에 처리한 사본을 덮어쓴다(결정 235·257)."""
        kept = {f["output"]: f for f in (self.prev or {}).get("files", [])}
        kept.update({f["output"]: f for f in files})
        record = {"name": self.name, "round": (self.prev or {}).get("round", self.n), "copied_at": _now(),
                  "output_dir": self.output_dir, "files": list(kept.values())}
        record.update(self.history(removed, moved, converter))
        record["incomplete"] = True
        return record

    def write_ahead(self, removed, moved, converter):
        """계획한 옮김·지움과 converter 산출물을 담은 끝나지 않은 기록을 바꾸기 전에 쓴다. 못 쓰면 WriteFail(종료 4)."""
        try:
            with open(self.rec_file, "rb") as f:
                self.original = (f.read(), stat.S_IMODE(os.stat(self.rec_file).st_mode))
        except FileNotFoundError:
            self.original = (None, None)
        _write_record(self.rec_file, self.interim([], removed, moved, converter))
        self.ahead = True

    def after_failure(self, changed, files, removed, moved, converter):
        """적용 중 예외가 났을 때. 바꾼 것이 있으면 실제로 한 일의 끝나지 않은 기록을 쓰고, 없으면 앞 기록을 처음 바이트로
        되돌린다(앞 기록이 없었으면 먼저 쓴 기록을 지운다). 이 쓰기마저 실패하면 처음 예외를 알리고 지금 기록을 남긴다."""
        try:
            if changed:
                _write_record(self.rec_file, self.interim(files, removed, moved, converter))
            elif self.ahead and self.original[0] is None:
                os.unlink(self.rec_file)
            elif self.ahead:
                data, mode = self.original
                _write_atomic(self.rec_file, lambda f: f.write(data), mode)
        except (OSError, WriteFail):
            pass


def _now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _key(item):
    """이어 적을 때 같은 원소로 보는 열쇠. 옮김 원소는 role·to·sha256 이다(결정 257)."""
    if isinstance(item, dict):
        return ("옮김", item.get("role"), item.get("to"), item.get("sha256"))
    return ("값", json.dumps(item, ensure_ascii=False, sort_keys=True))


def _merged(before, now):
    seen = {_key(x) for x in now}
    items = [x for x in (before or []) if _key(x) not in seen] if isinstance(before, list) else []
    return items + now


def result(work, out, name, record, this_round=None):
    """where·copy 결과 칸. outputs 는 기록이 적은 출력 사본 가운데 지금 있는 것이다. this_round 를 받으면(copy) moved 는
    그 차수에 옮긴 원소만 담고, 받지 않으면(where·check) 기록 전체 이력이다(결정 255)."""
    by_role = {f["role"]: f for f in (record or {}).get("files", [])}
    outputs, work_outputs = {}, {}
    for role, _ in ROLES:
        f = by_role.get(role)
        path = os.path.join(out, f["output"]) if f else None
        outputs[role] = path if path and os.path.isfile(path) else None
        work_outputs[role] = os.path.join(work, f["source"]) if f else None
    rec_file = record_path(work, name) if name else None
    moved = (record or {}).get("moved", [])
    if this_round is not None:
        moved = [m for m in moved if isinstance(m, dict) and m.get("round") == this_round]
    return {"code": None, "work_dir": work, "output_dir": out, "round": (record or {}).get("round"),
            "outputs": outputs, "work_outputs": work_outputs,
            "output_record": rec_file if rec_file and os.path.isfile(rec_file) else None,
            "removed": (record or {}).get("removed", []), "moved": moved,
            "converter_outputs": (record or {}).get("converter_outputs", [])}


# ── check ─────────────────────────────────────────────────────────────────────

def check_record(work, name):
    """출력 기록 파일이 작업 폴더의 마지막 차수와 맞으면 기록 사전. 아니면 NotCopied."""
    work, name = os.path.abspath(work), nfc(name)
    rec_file = record_path(work, name)
    rec = read_record(rec_file, broken=NotCopied)
    if rec is None:
        raise NotCopied("출력 기록 파일이 없다. 출력 폴더에 복사하지 않았다", {"출력 기록 파일": rec_file})
    n, pick = wanted(work, name)
    faults = []
    if rec.get("incomplete") is True:
        faults.append("앞 copy 가 쓰기 실패로 끝나지 못해 기록이 incomplete 이다")
    if nfc(rec["name"]) != name:
        faults.append("기록 이름 %r 가 %r 와 다르다" % (rec["name"], name))
    if rec["round"] != n:
        faults.append("기록 차수 %r 가 작업 폴더의 마지막 차수 %d와 다르다" % (rec["round"], n))
    files = {f["role"]: f for f in rec["files"]}
    if set(files) != set(pick):
        faults.append("기록한 역할 %s 가 복사할 역할 %s와 다르다" % (sorted(files), sorted(pick)))
    out = os.path.normpath(os.path.join(work, rec["output_dir"]))
    try:
        work, out = check_pair(work, out)
        check_expected(work, out)
    except Stop as e:
        faults.append("기록의 출력 폴더 %s: %s" % (out, e))
    parts = dict(ROLES)
    for role, src in sorted(pick.items()):
        f = files.get(role)
        if f is None:
            continue
        if nfc(f["output"]) != output_name(name, parts[role]):
            faults.append("%s 출력 이름 %s 가 정한 이름 %s 가 아니다" % (role, f["output"], output_name(name, parts[role])))
            continue
        if nfc(f["source"]) != nfc(os.path.basename(src)):
            faults.append("%s 원본이 기록(%s)과 다르다(%s)" % (role, f["source"], os.path.basename(src)))
        elif sha256(src) != f["sha256"]:
            faults.append("%s 원본 %s 가 복사한 뒤 바뀌었다" % (role, os.path.basename(src)))
        dst = os.path.join(out, f["output"])
        if not os.path.isfile(dst):
            faults.append("%s 출력 사본 %s 가 없다" % (role, dst))
        elif sha256(dst) != f["sha256"]:
            faults.append("%s 출력 사본 %s 가 기록한 해시와 다르다" % (role, dst))
    if faults:
        raise NotCopied("출력 기록 파일이 작업 폴더의 마지막 차수와 맞지 않는다", {"출력 기록 파일": rec_file, "어긋남": faults})
    return rec


# ── where --from 의 바탕 차수 대조 ──────────────────────────────────────────────────

def check_base(work, out, received, name=None):
    """받은 파일 규모 표에 차수 표지가 있으면 그 차수가 바탕 차수이고 출력 기록은 보지 않는다. 바탕 차수가 작업 폴더의 마지막
    차수(검증 분석 결과가 있는 가장 높은 차수)보다 앞이면 OldBase 이고, 표지가
    마지막 차수보다 뒤이거나 읽히지 않아도 OldBase 다(결정 278). 표지가 없으면 받은 파일이 출력 기록 moved[]의 정의 문서 원소와
    같은 파일(그 to 자리이거나 해시가 같음)이고 그 원소의 바탕 차수가 마지막 차수보다 앞일 때 OldBase 다(결정 255). 같은 원소가
    여럿이면 바탕 차수를 아는 원소 가운데 가장 이른 바탕 차수를 쓴다(결정 279). 정의 문서는 where 가 이름을 정해 넘기므로(결정
    297), 이름이 없어 작업 폴더의 모든 출력 기록을 보는 것은 정의 문서가 아닌 받은 파일뿐이다. 받은 정의 문서가 작업 폴더의
    <이름>-온톨로지-정의-<마지막+1>차.md 그 파일이고 차수 표지가 마지막 차수나 마지막+1차이면 마지막 차수를 바탕으로 만든 작업본이라
    옮김 이력을 보지 않고 지난다(결정 296·323). 표지가 그 밖이거나 없으면 이 자리 밖의 파일과 같이 대조한다. 그 이름의 출력
    기록 파일이 있는 작업 폴더에서 받은 정의 문서를 읽지 못하거나, 표지도 바탕 차수를 아는 같은 옮김 원소도 없으면 바탕 차수를
    몰라 OldBase 다(결정 295)."""
    definition =bool(name) and is_definition(received)
    if definition:
        files = round_files(work, name)
        if files["검증 분석 결과"]:
            last = max(files["검증 분석 결과"])
            nxt = files["정의 문서"].get(last + 1)
            mark = _round_mark(received) if nxt and same(received, nxt) else None
            if mark is not None and mark[0] in (last, last + 1):
                return
    rec_file = record_path(work, name) if definition and os.path.isfile(record_path(work, name)) else None
    if rec_file and _text_lines(received) is None:
        raise _unknown_base(work, received, name, rec_file, NO_READ, NO_READ_NOTE, NO_READ_HINT)
    mark = _round_mark(received)
    if mark is not None:
        return _check_mark(work, received, name, mark)
    got = None
    if os.path.isfile(received):
        try:
            got = sha256(received)
        except OSError:
            got = None
    hits = []
    for nm, path in ([(name, record_path(work, name))] if name else _record_files(work)):
        for m in (read_record(path) or {}).get("moved", []):
            if m["role"] != ALWAYS[0] or not _positive(m.get("base_round")):
                continue
            if same(received, os.path.join(out, m["to"])) or (got is not None and got == m["sha256"]):
                hits.append((m["base_round"], nm, path))
    if not hits:
        if rec_file:
            raise _unknown_base(work, received, name, rec_file, NO_MARK_STOP, NO_MARK, NO_MARK_HINT)
        return
    base, nm, path = min(hits)
    files = round_files(work, nm)
    last = max(files["검증 분석 결과"]) if files["검증 분석 결과"] else None
    if last is None or base >= last:
        return
    raise OldBase("받은 정의 문서는 %d차 출력을 바탕으로 고쳤고 그 뒤 %d차까지 반영된 수정이 빠져 있어 검사하지 않았다"
                  % (base, last), _base_detail(received, base, last, files["정의 문서"], path))


def _unknown_base(work, received, name, rec_file, message, note, hint):
    """출력 기록이 있는 작업 폴더에서 받은 정의 문서의 바탕 차수를 모를 때의 멈춤(결정 295). 바탕을 모르므로 두 차이와 바탕 뒤
    스킬 수정 기록은 담지 않는다."""
    analyses = round_files(work, name)["검증 분석 결과"]
    return OldBase(message, {"받은 파일": os.path.abspath(received), "표지": None,
                             "마지막 차수": max(analyses) if analyses else None, "출력 기록 파일": rec_file, "알림": note},
                   hint=hint)


def _round_mark(path):
    """파일 규모 표의 차수 표지(check_design_doc.round_mark). 파일을 읽지 못하면 None(표지 없음)이다."""
    lines = _text_lines(path)
    return cdd.round_mark(lines) if lines is not None else None


def _check_mark(work, received, name, mark):
    """차수 표지로 바탕 차수를 정한 받은 파일의 대조(결정 278). 정의 문서는 where 가 정한 이름 하나의 마지막 차수와 견준다
    (결정 297). 검증 분석 결과가 없으면 where 가 이미 거절했으므로 지난다."""
    found = [(max(round_files(work, nm)["검증 분석 결과"]), nm) for nm in analysis_names(work, name)]
    if not found:
        return
    last, nm = max(found)
    base, text = mark
    if base == last:
        return
    if base is not None and base < last:
        raise OldBase("받은 정의 문서는 %d차 출력을 바탕으로 고쳤고 그 뒤 %d차까지 반영된 수정이 빠져 있어 검사하지 않았다"
                      % (base, last), _base_detail(received, base, last, round_files(work, nm)["정의 문서"]))
    raise OldBase("받은 정의 문서 규모 표의 차수 표지(%s)로 바탕 차수를 정하지 못해 검사하지 않았다" % (text or "빈 칸"),
                  {"받은 파일": os.path.abspath(received), "표지": text, "마지막 차수": last, "알림": MARK_UNUSABLE},
                  hint=MARK_UNUSABLE_HINT)


def _text_lines(path):
    """파일의 줄 목록(줄 끝 포함). 없거나 읽지 못하면 None. 첫 BOM 은 떼고 읽는다(결정 324)."""
    if path is None:
        return None
    try:
        with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
            return f.read().splitlines(keepends=True)
    except OSError:
        return None


def _diff(a, b, a_name, b_name):
    return "".join(difflib.unified_diff(a, b, fromfile=a_name, tofile=b_name)) if a is not None and b is not None else ""


def _base_detail(received, base, last, definitions, rec_file=None):
    """바탕 차수 멈춤의 detail. 두 차이와 바탕 뒤 스킬 수정 기록을 자르지 않고 담는다(결정 255). 차수 표지로 정한 바탕이면
    출력 기록 파일 칸이 없다(결정 278)."""
    received = os.path.abspath(received)
    base_doc, last_doc = definitions.get(base), definitions.get(last)
    base_lines, got_lines, last_lines = _text_lines(base_doc), _text_lines(received), _text_lines(last_doc)
    log, inside = [], False
    for line in last_lines or []:
        if line.startswith("## "):
            inside = line.rstrip() == SKILL_LOG_HEAD
            continue
        m = SKILL_LOG_ROUND.match(line) if inside else None
        if m and int(m.group(1)) > base:
            log.append(line.rstrip("\r\n"))
    detail = {"받은 파일": received, "바탕 차수": base, "마지막 차수": last, "바탕 정의 문서": base_doc,
              "마지막 정의 문서": last_doc, "사람 수정 차이": _diff(base_lines, got_lines, base_doc, received),
              "바탕 뒤 스킬 수정 기록": log, "바탕 뒤 정의 문서 차이": _diff(base_lines, last_lines, base_doc, last_doc)}
    if rec_file is not None:
        detail["출력 기록 파일"] = rec_file
    if base_lines is None:
        detail["알림"] = "작업 폴더에 바탕 %d차 정의 문서가 없거나 읽지 못해 두 차이를 만들지 못했다" % base
    return detail


def check_other_records(work, name):
    """같은 작업 폴더에서 출력 기록 파일이 있는 다른 이름마다 check_record 를 부르고, 맞지 않는 이름이 있으면 그 이름을 붙인
    어긋남을 모아 NotCopied(결정 259). 출력 기록 파일이 없는 이름(나누기 전 판본이 남긴 이름, 처음 만드는 이름)과 작업 폴더에
    차수 문서(다섯 역할의 원본)가 하나도 남지 않은 이름(차수 문서를 모두 보관 폴더로 옮긴 이름, 결정 283)은 보지 않는다."""
    work, name = os.path.abspath(work), nfc(name)
    faults = []
    for other, _ in _record_files(work):
        if other == name or not any(round_files(work, other).values()):
            continue
        try:
            check_record(work, other)
        except Stop as e:
            detail = e.detail.get("어긋남") or [v for _, v in sorted(e.detail.items())]
            faults.append("'%s' 출력 기록: %s(%s)" % (other, e, "; ".join(str(x) for x in detail)))
    if faults:
        raise NotCopied("같은 작업 폴더에서 출력 기록 파일이 있는 다른 이름의 출력 기록이 그 이름의 마지막 차수와 맞지 않는다",
                        {"작업 폴더": work, "어긋남": faults},
                        hint="어긋남에 적힌 이름으로 'publish_outputs.py copy <작업 폴더> <출력 폴더> --name <그 이름>'을 부르거나, "
                             "그 이름이 남긴 <N+1>차 파일을 <작업 폴더>/보관/<YYYY-MM-DD>/ 로 옮긴 뒤 'finish'를 다시 부른다. "
                             "그 이름을 더 쓰지 않으면 남은 차수 문서를 모두 보관 폴더로 옮긴다. 같은 이름이 이미 있으면 덮어쓰지 않고 확장자 앞에 -2, -3을 붙인다(결정 312)")


# ── 실행 결과 파일 이름 ─────────────────────────────────────────────────────────────

def result_file(work, name, n):
    return os.path.join(work, "%s-실행결과-%d차.json" % (name, n))


def result_round(work, name, mode, status):
    """(실행 결과 파일의 <N>, 까닭). 실행 결과 파일을 쓰기 바로 앞의 작업 폴더로 정한다(run-result-format.md 3장).
    남은 실행 결과 파일의 번호는 보지 않는다."""
    files = round_files(work, name)
    last = max(files["검증 분석 결과"], default=0)
    if mode == "--note":
        return max(last, 1), "--note 가 읽은 검증 분석 결과의 차수(작업 폴더에서 가장 높은 차수)"
    if status == DONE:
        return max(last, 1), "완료한 실행이 낸 차수(검증 분석 결과가 있는 가장 높은 차수)"
    made = max(set(files["설계 리포트"]) | set(files["정의 문서"]), default=0)
    if mode == "--create":
        progress = _load(os.path.join(work, name + PROGRESS_SUFFIX)) or {}
        if progress.get("waiting_stop") == OVERWRITE:
            return 1, "덮어쓰기 확인을 기다리거나 그 답을 받은 생성은 앞 산출물을 보관한 뒤 1차부터 낸다"
        asked = REQUEST_NAME % re.escape(nfc(name))
        requests = [int(m.group(1)) for m in (re.fullmatch(asked, n) for n in names(work)) if m]
        return max([made, 1] + requests), "이 생성이 내는 차수(설계 리포트·정의 문서·수정 요청서의 가장 높은 차수)"
    if made > last:
        return made, "이 명령이 쓰기 시작한 차수(검증 분석 결과보다 높은 설계 리포트·정의 문서의 차수)"
    record = _load(record_path(work, name))
    copied = record.get("round") if record and _positive(record.get("round")) else None
    if copied is not None and copied < last:
        return last, "출력 폴더에 아직 내지 않은 검증 분석 결과의 차수"
    return last + 1, "산출물을 내기 전에 끝나 작업 폴더의 마지막 차수에 1을 더한 차수"


# ── 거절 글의 칸 이름(작업목록 47-5-13) ─────────────────────────────────────────
# 모델이 거절 글의 칸 이름(leftovers 등)을 진행 글에 그대로 옮겨 앱 사용자가 알아듣지 못했다(실행 232). 거절 글에서는 칸 이름
# 뒤 괄호에 references/run-result-format.md 3장 표가 적은 뜻의 업무 이름을 붙인다. detail 「고칠 칸」의 칸 값은 그대로다
RESULT_FIELD_NAMES = {"mode": "명령", "reached": "마친 단계", "status": "끝난 상태", "stop_reason": "멈춘 까닭",
                      "ignored_sections": "무시한 절", "outputs": "출력 폴더 사본", "work_outputs": "작업 폴더 원본",
                      "output_record": "출력 기록 파일", "moved": "옮긴 사람 수정 파일", "counts": "지적 건수", "next": "다음 할 일",
                      "leftovers": "남은 산출물", "hold_results": "보류 요청 처리 결과", "plan_results": "계획 처리 결과",
                      "resume_from": "다시 시작할 곳", "self_repairs": "스스로 고친 일", "elapsed": "걸린 시간"}


# 3장 표의 줄 이름 「moved[]」처럼 [] 를 단 이름 뒤에 빈칸이나 글 끝이 오면 업무 이름을 [] 뒤에 붙인다(작업목록 51-4)
BARE_FIELD = re.compile(r"(?<![A-Za-z_.(])(%s)(?:(\[\])(?=\s|$)|(?![A-Za-z_(]))"
                        % "|".join(sorted(RESULT_FIELD_NAMES, key=len, reverse=True)))


def cell_label(cell):
    """「고칠 칸」의 칸 글 맨 앞 칸 이름 뒤에 업무 이름을 괄호로 붙인다(보기: 「leftovers 의 1번째 원소」 → 「leftovers(남은 산출물) 의
    1번째 원소」). 표에 없는 칸 이름은 그대로다."""
    m = re.match(r"([a-z_]+)", cell)
    if not m or m.group(1) not in RESULT_FIELD_NAMES:
        return cell
    return "%s(%s)%s" % (m.group(1), RESULT_FIELD_NAMES[m.group(1)], cell[m.end():])


def label_fields(text):
    """사람용 글(message_ko)에 옮기는 맞는 값 글 안에 괄호 없이 나온 실행 결과 칸 이름 뒤에 업무 이름을 붙인다(관문 51 결함 6).
    detail 「고칠 칸」의 「맞는 값」에는 붙이지 않는다(작업목록 51-3). 이미 괄호가 붙은 이름과 다른 낱말의
    일부(work_outputs 의 outputs, stop_reason.code 의 code 같은 것)는 그대로다. 「(3장 moved[] 줄)」은 「(3장 moved[](옮긴 사람 수정
    파일) 줄)」이 된다."""
    if not isinstance(text, str):
        return text
    return BARE_FIELD.sub(lambda m: "%s%s(%s)" % (m.group(1), m.group(2) or "", RESULT_FIELD_NAMES[m.group(1)]), text)


# ── 결과 보고 차례 1 의 산출물 표(작업목록 47-5-4-1) ──────────────────────────────
# 실행 231 은 앱 실행의 마지막 말에 서버 경로 넷을 적은 산출물 표를 냈다. 규칙 문장만으로는 막지 못해, 끝 검사가 통과하면
# 표를 그려 내고 모델은 그 줄을 고치지 않고 옮긴다. 문서 차례도 여기서 정한다
MAIN_ORDER = ("설계 리포트", "정의 문서", "검증 리포트", "검증 분석 결과", "원천 대조 보고서")
VERIFY_ORDER = ("정의 문서", "설계 리포트", "검증 리포트", "검증 분석 결과", "원천 대조 보고서")
FIX_ORDER = ("수정 요청서", "수정 요청서 보기", "수정 계획서", "수정 계획서 보기", "누적 이름 대응표")
FILE_ROUND = re.compile(r"-([1-9]\d*)차(?:-r[1-9]\d*|-외부수정)?\.(?:md|json)$")
APP_TABLE, TALK_TABLE = "앱 실행", "대화 실행"
TABLE_TODO = "결과 보고 첫머리의 산출물 표는 「산출물 표」의 줄을 차례대로 고치지 않고 옮긴다. 줄을 더하거나 경로를 덧붙이지 않는다"


def run_env(work):
    """작업 폴더를 정한 inputs.json 의 env 값. 위 폴더들 가운데 where 와 같은 규칙(work_dir 칸이 없으면 <output_dir>-작업,
    _inputs_folders)으로 정한 작업 폴더가 이 작업 폴더인 inputs.json 의 env 이고, 그런 파일이 없거나 읽지 못하면 None 이다(대화
    실행)."""
    folder = os.path.dirname(os.path.abspath(work))
    while True:
        path = os.path.join(folder, "inputs.json")
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            data = None
        try:
            got = _inputs_folders(data, folder)[0] if isinstance(data, dict) else None
        except Stop:
            got = None
        if got is not None and same(got, work):
            return data.get("env")
        parent = os.path.dirname(folder)
        if parent == folder:
            return None
        folder = parent


def file_round(path):
    """문서 파일 이름의 차수. 이름에 '-<N>차'가 없으면 1차다(「2) 산출물」 절의 1차 이름)."""
    m = FILE_ROUND.search(nfc(os.path.basename(path)))
    return int(m.group(1)) if m else 1


def output_table(body, work, app):
    """결과 보고 차례 1 의 산출물 표 줄 목록(references/run-result-format.md 1장). 작업 폴더 원본(work_outputs)을 명령마다 정한
    차례로 적는다. 앱 실행은 문서 이름과 차수만, 대화 실행은 경로를 적고 완료면 출력 폴더 사본과 두 폴더 경로를 잇는다.
    적을 문서가 없으면 빈 목록이다."""
    mode, status = body.get("mode"), body.get("status")
    originals = body.get("work_outputs") if isinstance(body.get("work_outputs"), dict) else {}
    copies = body.get("outputs") if isinstance(body.get("outputs"), dict) else {}
    order = FIX_ORDER[:4] if mode == "--note" else (VERIFY_ORDER if mode == "--verify" else MAIN_ORDER) + FIX_ORDER
    rows = [(role, originals[role]) for role in order if isinstance(originals.get(role), str) and originals[role]]
    if not rows:
        return []
    if app:
        return ["| 문서 | 차수 |", "|---|---|"] + ["| %s | %d차 |" % (role, file_round(p)) for role, p in rows]
    cell = lambda p: p.replace("|", "\\|")  # noqa: E731
    lines = ["| 문서 | 경로 |", "|---|---|"] + ["| %s | %s |" % (role, cell(p)) for role, p in rows]
    done = [(role, copies[role]) for role in order if role in copies and isinstance(copies[role], str) and copies[role]] \
        if status == "완료" and mode != "--note" else []
    if done:
        lines += ["| %s 사본 | %s |" % (role, cell(p)) for role, p in done]
        lines += ["| 작업 폴더 | %s |" % cell(work), "| 출력 폴더 | %s |" % cell(os.path.dirname(done[0][1]))]
    return lines


def check_result(path, ids=(), plans=()):
    """끝 검사. 쓴 실행 결과 파일의 칸이 실행 결과 서식과 같은지, 해결·삭제 표기가 받은 번호(ids·plans)가 빠짐없이 적혔는지 보고,
    mode·status 와 그 폴더로 번호를 다시 정해 파일 이름의 번호와 견준다."""
    path = os.path.abspath(path)
    m = RESULT_NAME.fullmatch(nfc(os.path.basename(path)))
    if m is None:
        raise ResultMisnamed("실행 결과 파일 이름이 '<이름>-실행결과-<N>차.json' 형식이 아니다", {"실행 결과 파일": path})
    try:
        with open(path, encoding="utf-8") as f:
            body = json.load(f)
    except (OSError, ValueError) as e:
        raise ResultMisnamed("실행 결과 파일을 JSON 으로 읽지 못했다", {"실행 결과 파일": path, "까닭": str(e)})
    mode, status = (body.get("mode"), body.get("status")) if isinstance(body, dict) else (None, None)
    if mode not in RESULT_MODES or status not in RESULT_STATUSES:
        raise ResultMisnamed("실행 결과 파일의 mode(명령)·status(끝난 상태) 가 네 명령과 여섯 상태의 값이 아니다. 안내 호출과 FOLDER_INPUT 으로 "
                             "거절한 실행의 실행 결과 파일은 이 검사가 받지 않는다",
                             {"실행 결과 파일": path, "mode": mode, "status": status})
    faults = result_faults(body)
    if not any(x["칸"].split(" ")[0] in NUMBER_CELLS for x in faults):
        faults += received_faults(body, {"hold_results": ids, "plan_results": plans})
    if faults:
        raise ResultCellsWrong("실행 결과 파일에서 칸 %d곳이 실행 결과 서식과 다르다. %s" % (len(faults), " / ".join(
            "%d) %s 칸의 맞는 값은 %s" % (i, cell_label(x["칸"]), "빈 글자" if x["맞는 값"] == "" else "null" if x["맞는 값"] is None else label_fields(x["맞는 값"]))
            for i, x in enumerate(faults, 1))), {"실행 결과 파일": path, "고칠 칸": faults})
    work, name, written = os.path.dirname(path), m.group(1), int(m.group(2))
    n, why = result_round(work, name, mode, status)
    if n != written:
        raise ResultMisnamed("실행 결과 파일 번호 %d차가 규칙의 %d차와 다르다" % (written, n),
                             {"실행 결과 파일": path, "mode": mode, "status": status, "적힌 차수": written, "맞는 차수": n,
                              "맞는 이름": result_file(work, name, n), "까닭": why})
    app = run_env(work) == "app"
    return {"code": None, "passed": True, "message_ko": "실행 결과 파일의 번호와 칸이 규칙과 맞다", "file": path, "round": n, "까닭": why,
            "산출물 표 종류": APP_TABLE if app else TALK_TABLE, "산출물 표": output_table(body, work, app), "할 일": TABLE_TODO}


# ── 명령줄 ─────────────────────────────────────────────────────────────────────

def build_parser():
    ap = Parser(prog="publish_outputs.py", description="작업 폴더와 출력 폴더를 정하고 마지막 차수 문서를 출력 폴더에 복사한다")
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("where", help="작업 폴더와 출력 폴더를 정한다")
    w.add_argument("--inputs", metavar="<inputs.json>")
    w.add_argument("--out", metavar="<출력 폴더>")
    w.add_argument("--work", metavar="<작업 폴더>")
    w.add_argument("--from", dest="received", metavar="<받은 파일>", help="--create 첫 CQ 문서, --verify 정의 문서, --apply 계획서")
    w.add_argument("--name", metavar="<이름>")
    c = sub.add_parser("copy", help="마지막 차수의 다섯 문서를 출력 폴더에 복사한다")
    c.add_argument("work", metavar="<작업 폴더>")
    c.add_argument("out", metavar="<출력 폴더>")
    c.add_argument("--name", required=True, metavar="<이름>")
    k = sub.add_parser("check", help="출력 기록 파일이 마지막 차수와 맞는지 본다")
    k.add_argument("work", metavar="<작업 폴더>")
    k.add_argument("--name", required=True, metavar="<이름>")
    r = sub.add_parser("result", help="실행 결과 파일 이름을 정한다")
    r.add_argument("work", metavar="<작업 폴더>")
    r.add_argument("--name", required=True, metavar="<이름>")
    r.add_argument("--mode", required=True, choices=[m[2:] for m in RESULT_MODES], help="명령 이름에서 '--'를 뗀 값")
    r.add_argument("--status", required=True, choices=RESULT_STATUSES)
    e = sub.add_parser("result-check", help="쓴 실행 결과 파일의 번호가 규칙과 맞는지 본다")
    e.add_argument("file", metavar="<실행 결과 파일>")
    e.add_argument("--id", type=int, action="append", default=[], metavar="<ID>", help="해결·삭제 표기가 받은 요청 ID. 번호마다 거듭 쓴다")
    e.add_argument("--plan", action="append", default=[], metavar="<P-n>", help="삭제 표기가 받은 계획 No. 번호마다 거듭 쓴다")
    return ap


def _record_name(work, name):
    """결과에 쓸 이름. 받은 이름, 없으면 작업 폴더의 출력 기록 파일이 하나일 때 그 이름."""
    if name:
        return nfc(name)
    found = [n for n, _ in _record_files(work)]
    return found[0] if len(found) == 1 else None


def run(argv):
    args = build_parser().parse_args(argv)
    if args.cmd == "where":
        started = _now()
        work, out, decided = where(args.inputs, args.out, args.work, args.received, name=nfc(args.name) if args.name else None)
        name = _record_name(work, decided or name_of(args.received))
        rec = read_record(record_path(work, name)) if name else None
        if args.received:
            try:
                check_base(work, out, args.received, name)
            except OldBase as e:    # 멈춰도 실행 결과 파일을 쓸 작업 폴더와 시작 시각을 정상 결과와 같은 칸으로 낸다(결정 283 라)
                e.extra = {"work_dir": work, "output_dir": out, "started_at": started,
                           "outputs": result(work, out, name, rec)["outputs"]}
                raise
        res = result(work, out, name, rec)
        res["name"] = decided
        res["started_at"] = started
        res["message_ko"] = "작업 폴더와 출력 폴더를 정했다"
        return res
    if args.cmd == "copy":
        res = copy(args.work, args.out, args.name)
        res["message_ko"] = "%d차 문서를 출력 폴더에 복사하고 출력 기록 파일을 썼다" % res["round"]
        return res
    if args.cmd == "result":
        work, name, mode = os.path.abspath(args.work), nfc(args.name), "--" + args.mode
        n, why = result_round(work, name, mode, args.status)
        return {"code": None, "message_ko": "실행 결과 파일 이름을 정했다", "file": result_file(work, name, n), "round": n,
                "mode": mode, "status": args.status, "까닭": why}
    if args.cmd == "result-check":
        bad = [x for x in args.plan if not PLAN_NO.fullmatch(x)]
        if bad:
            raise Stop("인자를 읽지 못했다: '--plan' 은 P-<숫자> 를 받는다(%s)" % ", ".join(bad))
        return check_result(args.file, args.id, args.plan)
    work = os.path.abspath(args.work)
    rec = check_record(work, args.name)
    out = os.path.join(os.path.dirname(work), os.path.basename(os.path.normpath(os.path.join(work, rec["output_dir"]))))
    res = result(work, out, nfc(args.name), rec)
    res["message_ko"] = "출력 기록 파일이 작업 폴더의 마지막 차수와 맞다"
    return res


def main(argv):
    try:
        res = run(argv)
    except Stop as e:
        print("%s: %s" % (e.code, e), file=sys.stderr)
        detail = dict(e.detail, **{"종료 코드": e.exit})
        body = {"code": e.code, "message_ko": str(e), "model_hint": e.hint, "detail": detail}
        body.update(e.extra or {})
        print(json.dumps(body, ensure_ascii=False))
        return e.exit
    except Exception as e:  # 처리하지 못한 예외
        message = "출력 복사 스크립트가 예상하지 못한 오류로 멈췄다(%s: %s)" % (type(e).__name__, e)
        print(message, file=sys.stderr)
        print(json.dumps({"code": "SKILL_UNEXPECTED", "message_ko": message, "model_hint": "스크립트를 고치지 말고 사용자에게 알린다",
                          "detail": {"종료 코드": 3}}, ensure_ascii=False))
        return 3
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
