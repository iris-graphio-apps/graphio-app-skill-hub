#!/usr/bin/env python3
"""걸음마다 진행 표지 줄을 내고 진행 상태 파일을 쓴다. 진행 상태 파일은 이 스크립트와, 이 스크립트의
함수로 기다리는 멈춤을 적는 멈춤 질문 파일 검사(check_design_report.py --stage 멈춤)만 쓴다.

    python3 scripts/progress.py <진행 상태 파일> start <걸음 식별자> [--n <수>] [--count <건수 이름>=<수> …] [--new-round] [--json]
    python3 scripts/progress.py <진행 상태 파일> pause <all | none | 걸음 식별자[,걸음 식별자…]> [--json]
    python3 scripts/progress.py <진행 상태 파일> wait <멈춤 질문 파일> [--json]
    python3 scripts/progress.py <진행 상태 파일> finish [--count <건수 이름>=<수> …] [--json]
    python3 scripts/progress.py <진행 상태 파일> restore --answers <답 파일> [--json]
    python3 scripts/progress.py <진행 상태 파일> reads [<걸음 식별자 또는 멈춤 표지>] [--json]

진행 상태 파일은 <작업 폴더>/<이름>-진행.json 이다(작업 폴더와 출력 폴더는 17 설계 문서 21장).

걸음 표와 멈춤 표지: start 와 wait 는 실행 때 stage_contract.load() 로 단계 계약 표(스크립트 폴더 기준
../references/stage-contract.md)를 읽는다. start 는 1.1절 걸음 표의 원문자·걸음 식별자·「done[] 비움」·문구를 쓰고, 표
차례가 걸음 차례다. wait 는 1.3절 멈춤 표지를 쓴다. 표가 stage_contract.py 가 정한 것과 다르면(머리 칸, 원문자 ①~⑧, 겹친
걸음 식별자, 닫힌 값 등. 그 스크립트 머리 설명) 종료 3 SKILL_VERSION_MISMATCH 이고 파일을 쓰지 않는다.
load_steps(path=None) 는 평가 도구가 읽는 진행 표지 네 칸 목록을 돌려준다. 행마다 (원문자, 걸음 식별자, 비움, 문구)이고,
path 를 주지 않으면 위 문서를 읽는다.

진행 상태 파일 칸: stage(원문자 한 글자), stage_key(걸음 식별자), step(문구. <n>건 자리는 스크립트가 센 건수로 채운 글),
started_at(스크립트가 지금 시각을 초까지, 지역 시간대를 붙인 ISO 8601), done(행마다 {stage, stage_key, counts}, 출구
관문을 지나 옮긴 행은 gate 칸도 있다. counts 는 {이름: 0 이상 정수}), waiting_stop, waiting_file, pause(경계 멈춤을 둘 뒤 걸음
식별자 목록), furthest(이번 흐름에서 연 걸음 가운데 표 차례가 가장 뒤인 걸음). waiting_counts({이름: 0 이상 정수})는 경계
멈춤으로 멈춘 start 가 받은 --count 건수이고 그 start 가 처음 적는다. 그 뒤 waiting_stop·waiting_file 을 null 로 두는 start 와
finish 가 null 로 비운다. 걸음 없이 wait·pause 가 새로 만든 파일은
stage·stage_key·step·started_at·furthest 가 null 이다. JSON 은 ensure_ascii 거짓, 들여쓰기 2, 끝에 줄 바꿈 하나로 쓴다.
gate 는 {step, passed, checks, report_sha12, prefilled}로 stage_gate.py 판정 결과를 옮긴 것이다(references/stage-contract.md
1.2절, 18 설계 문서 5.3절).
멈춤 질문 파일 검사는 round_copy_file·answered_file 칸도 적는다(check_design_report.py). done[]를 비우는 start 는 두 칸이
있으면 null 로 비우고(지난 흐름의 회차 사본과 답 파일을 새 흐름에 남기지 않는다, 결정 283), 그 밖에는 두 칸을 그대로 둔다.

start: 걸음 식별자가 표에 없거나, 문구에 <n>건 자리가 없는데 --n 을 받았거나, --n·--count 값이
0 이상 정수 글자가 아니거나(--count 는 <비지 않은 건수 이름>=<수>), --new-round 를 「done[] 비움」 칸이 「--new-round를
받을 때」가 아닌 걸음에 받았으면 거절한다. 진행 상태 파일이 없으면 done 이 빈 새 파일로 시작하고, 있으면 읽는다(읽지
못하거나 JSON 객체가 아니면 거절). 지금 걸음이 이미 done 에 있는 파일(finish 로 끝난 파일)이면 「done[] 비움」이 「늘」인
걸음이나 --new-round 를 받은 start 만 받는다. 새 걸음의 「done[] 비움」이 「늘」이거나 --new-round 를 받았으면 done 을
비운다(앞 걸음을 옮기지 않고 받은 --count 는 쓰지 않음). 아니면 지금 걸음이 있고 done 에 아직 없으면 {stage, stage_key,
counts}(counts 는 --count 로 받은 건수, 없으면 빈 객체)로 done 끝에 옮긴 뒤, done 에서 새 걸음보다 표 차례가 같거나 뒤인
행을 지운다. stage·stage_key·step·started_at 을 새 걸음 값으로 쓰고 waiting_stop·waiting_file 을 null 로 둔다. 표준
출력에 「[진행 <원문자>/⑧] <step>」 한 줄을 낸다(--json 이면 그 줄을 detail 「진행 표지 줄」에 담음).

start 의 건수(작업목록 47-5-14, 사용자 답 2026-12-21 「가. 스크립트가 세고, 다른 값은 거절」): 문구에 <n>건 자리가 있는 걸음은
--n 을 받지 않아도 스크립트가 건수를 센다. concepts 는 진행 상태 파일 폴더의 가장 높은 차수 설계 리포트 4절의 필수 CQ 수
(design_report_index.required_cq_basis 로 기준 줄을 읽고 required_cqs 로 가린 수)이고, fix_design 은 같은 폴더의 가장 높은
차수 수정 계획서 <이름>-온톨로지-수정-계획-<N>차.json 의 수정 가능 여부 '가능' 행 수다. --n 을 받았는데 센 값과 다르면 파일을
쓰지 않고 종료 2 PROGRESS_INPUT 로 센 값과 센 곳을 알린다(--json detail 「받은 값」·「센 값」·「센 곳」). 셀 문서가 없거나
기준 줄·CQ 명세 표·계획서를 읽지 못하면 출구 관문이 설계 리포트를 찾지 못할 때와 같이 파일을 쓰지 않고 종료 1 STAGE_CONTRACT 다.
건수는 파일을 쓰지 않는 검사를 모두 마친 뒤, 파일을 쓰기 전에 센다(관문 51 결함 1). 차례는 인자 검사(--n·--count 표기,
--new-round, finish 로 끝난 파일), 경계 멈춤 답 대조 확인, 걸음 건너뛰기, 출구 관문 판정, 건수 세기, 경계 멈춤 파일 쓰기나 걸음
열기다. 그래서 인자 실수는 종료 2 PROGRESS_INPUT, 건너뛰기는 종료 2 STEP_SKIPPED, 출구 관문에 걸리면 걸린 검사를 알리는 종료 1
STAGE_CONTRACT 로 건수보다 먼저 거절되고, 건수로 거절된 start 는 경계 멈춤 파일과 되돌림 지점도 쓰지 않는다. 출구 관문 판정은
파일을 쓰지 않는다(stage_gate.judge 판정 전용).

start 의 경계 처리(18 설계 문서 5.2절). 「done[] 비움」이 「늘」이거나 --new-round 를 받은 start 는 경계가 아니다. furthest 를
새 걸음으로 되돌리고, 새 걸음이 첫 생성 걸음(roles)이 아니면 pause 도 비운다. 그 밖의 start 는 다음 차례로 처리한다.
1. waiting_stop 이 bd(경계 멈춤)이면 이어 가는 start 다. answered_file 이 waiting_file 과 다르면(답 대조 전) 「경계 멈춤이
   답을 기다린다」로, 새 걸음이 그 파일의 boundary.next 와 다르면 그 걸음을 연다고 알려 거절한다(종료 2 PROGRESS_INPUT).
   맞으면 지금 걸음의 출구 관문을 2번과 같이 다시 돌린다. 답을 기다리는 동안이나 대조한 뒤에 설계 리포트가 바뀔 수 있고(답
   대조는 경계 멈춤 파일 해시를 지금 리포트와 견주지 않는다), 대조한 뒤에 입력 파일이 바뀔 수 있어 멈출 때 돈 판정을 쓰지 않는다. 걸리거나 입력 쪽 멈춤으로 끝나면 2번과 같은 코드로 파일을 쓰지 않고 멈춘다. 지나면 새 걸음을 열고
   앞 걸음의 done 행에 다시 돌린 gate 를 붙인다. 그 행의 counts 는 이 start 가 받은 --count 이고, --count 가 없으면 멈춘
   start 가 남긴 waiting_counts 다.
2. 지금 걸음과 새 걸음이 모두 생성 걸음(단계 계약 표 1.1절 출구 관문이 있는 걸음)이고 finish 로 끝나지 않았을 때, 새 걸음이
   생성 차례에서 바로 다음 걸음이면 경계다. 진행 상태 파일 폴더의 가장 높은 차수 설계 리포트
   <이름>-온톨로지-설계-리포트[-N차].md 에 stage_gate.judge(지금 걸음)를 판정 전용으로 돌린다. 리포트가 없거나 걸리면 파일을
   쓰지 않고 종료 1 STAGE_CONTRACT 로 걸린 검사와 내용을 모두 알린다. 판정이 입력 쪽 멈춤으로 끝나면(입력 파일이 바뀌었거나
   재생성 경계보다 앞 판 등) 파일을 쓰지 않고 그 멈춤 코드로 종료 2 다. 지나면 앞 걸음 done 행에 gate 를 붙인다. 새 걸음이
   pause 에 있고 furthest 보다 표 차례가 뒤이거나, 다음 경계 멈춤 요청을 받으면(아래 「다음 경계 멈춤 요청」)
   stage_gate.pause_file 로 경계 멈춤 파일 <이름>-멈춤-bd-<seq>.json 을 쓰고
   waiting_stop 을 bd, waiting_file 을 그 파일 이름으로 적는다. 이때 지금 걸음은 그대로 두고 새 걸음을 열지 않으며 done 행도
   옮기지 않는다(이어 가는 start 가 옮김). 받은 --count 는 waiting_counts 에 남긴다. 표준 출력에 그 파일의 멈춤 글과
   「확인 질문 파일: <파일 이름>」을 내고 종료 0이다(모델이 이 글을 그대로 내므로 폴더 경로와 내부 용어는 적지 않는다. --json 이면 detail
   「경계 멈춤 파일」에 경로를 담음).
3. 같은 조건에서 새 걸음이 바로 다음 걸음보다 뒤이면 걸음 건너뛰기다. 파일을 쓰지 않고 종료 2 STEP_SKIPPED 다. 처음 여는
   start(지금 걸음 없음)와 지금 걸음이 생성 걸음이 아닌 start(fix_design 뒤)는 건너뛰기로 보지 않는다.
4. 새 걸음이 지금 걸음보다 앞이면 경계로 보지 않고 연다. 새 걸음을 열면 furthest 를 표 차례가 더 뒤인 쪽으로 둔다.
미리 채움(stage_gate.judge 의 prefilled)은 gate.prefilled 에 기록만 하고 판정을 바꾸지 않는다(결정 361). 관문에 주는
furthest 는 진행 상태 파일의 furthest 가 생성 걸음이고 지금 걸음보다 뒤이면 그것, 아니면 지금 걸음이다.

다음 경계 멈춤 요청(18a 설계 문서 13장, 작업목록 42-1): 요청 파일은 진행 상태 파일과 같은 폴더의 <이름>-경계멈춤-요청.json
이다. 부르는 쪽이 --create 호출이 도는 동안 만들고, 이 스크립트는 있는지만 본다(이름은 NFC 로 견주고 내용은 읽지 않음). 받는
자리는 위 경계 처리 2번 하나다. done 에 생성 걸음이 아닌 행(--apply 의 fix_design)이 있으면 받지 않는다. 요청으로 멈추면
furthest 를 보지 않으므로 앞 걸음으로 돌아갔다 다시 지나는 경계에서도 멈추고, 경계 멈춤 파일은 정책으로 멈출 때와 같다. 요청은
그 호출에만 걸린다. 경계 멈춤 파일을 쓴 start, wait, 종료 0으로 끝난 finish 는 진행 상태 파일을 쓴 뒤 요청 파일을 지운다(멈춤
질문 파일 검사도 기다리는 멈춤을 적은 뒤 지운다). 그 사이에 끊겨 남은 요청은 가려 지우지 않고 언제나 새 요청으로 본다
(작업목록 47-2). 요청 파일의 수정 시각은 답 대조가 경계 멈춤 파일을 다시 쓰거나 폴더를 복사하면 차례가 바뀌기 때문이다. 지우지
못해도 실패로 보지 않는다. 남은 요청은 다음 경계에서 한 번 더 멈추게 할 뿐이기 때문이다. pause 와 restore 는 요청 파일을
건드리지 않는다.

pause: 값 all 은 단계 계약 표 1.1절 「경계 멈춤」이 「받음」인 걸음 모두를 표 차례로, none 은 빈 목록으로, 쉼표로 이은 걸음
식별자는 표 차례로 겹침 없이 적는다. 표에 없거나 「받지 않음」인 걸음(roles, fix_design)이 있으면 파일을 쓰지 않고 종료 2
PROGRESS_INPUT 이다. 진행 상태 파일이 없으면 새로 만들고, 있으면 pause 칸만 바꾼다. 표준 출력에는 내지 않는다.

wait: 진행 상태 파일이 없으면 done 이 비고 stage·stage_key·step·started_at 이 null 인 새 파일로 시작하고, 있으면
읽는다(읽지 못하거나 JSON 객체가 아니면 거절). 지금 걸음이 없어도 거절하지 않는다. 실행 첫머리의 되묻기
(overwrite)는 start roles 앞에 서기 때문이다. 멈춤 질문 파일을 읽어(읽지 못하거나 JSON 객체가 아니거나 stop 이
단계 계약 표 1.3절 멈춤 표지 밖이면 거절) waiting_stop 에 stop 값을, waiting_file 에 그 파일 이름(경로를 뺀
이름)을 적는다. done·stage·stage_key·step·started_at 은 그대로다(같은 작업 폴더에 남은 앞 실행의 done 을 묻기 전에
지우지 않음). 표준 출력에는 내지 않는다.

finish: 진행 상태 파일이 없거나 지금 걸음이 없으면 거절한다. 지금 걸음과 관계없이, 이미 done 에 있어도 먼저
publish_outputs.check_record 로 작업 폴더(진행 상태 파일의 폴더)의 출력 기록 파일 <이름>-출력-기록.json 이 마지막 차수와
맞는지 보고, 이어서 같은 작업 폴더에서 출력 기록 파일이 있는 다른 이름도 publish_outputs.check_other_records 로 본다.
하나라도 맞지 않으면 파일을 바꾸지 않고 종료 1 OUTPUT_NOT_COPIED 이고 어긋남에 그 이름을 붙인다(결정 221·238·259). 그 밖에
지금 걸음이 이미 done 에 있으면 파일을 바꾸지 않고 종료 0이다. 지금 걸음이 verify 가 아니면 파일을 바꾸지 않고
거절한다(결정 356). 진행 상태 파일 이름이 <이름>-진행.json 이 아니면 거절한다. 아니면 지금 걸음을 --count
건수와 함께 done 끝에 옮기고 waiting_stop·waiting_file 을 null 로 둔다(stage·stage_key·step 은 그대로). 표준 출력에는
내지 않는다.

되돌림 지점(18a 설계 문서 3장, restore_point.py 머리 설명): start 가 걸음을 열 때는 진행 상태 파일을 쓰기 앞에 걸음 열기 지점을
남긴다. 디스크의 진행 상태 파일 JSON(없으면 null)을 되돌릴 상태로, 쓸 상태를 지점 직후 상태로 담는다. 경계 멈춤 파일을 쓰고
멈추는 start 와 거절·관문 실패로 끝난 start 는 남기지 않는다. 지점을 남기지 못하면 진행 상태 파일을 쓰지 않고 종료 4
OUTPUT_WRITE_FAILED 다.

restore: 걸음 도중에 끊긴 생성을 마지막 되돌림 지점으로 되돌린다(18a 설계 문서 3.4~3.7절). 모델이 --create --answers 호출마다
답 대조보다 먼저 부른다. 진행 상태 파일만 보고 끊김을 가르고, 지점의 파일 sha256, 진행 상태 파일 여섯 칸(stage_key·started_at·
done·furthest·waiting_stop·waiting_file)과 지점 직후 상태, 답 파일의 stop·seq·design_report_sha12 와 지점이 가리키는 멈춤 질문
파일이 모두 맞을 때만 되돌린다. 처리는 셋이다. 「그대로」는 아무것도 쓰지 않는다. 「멈춤으로 되돌림」과 「걸음 앞으로 되돌림」은
실행 산출물 묶음에서 지점에 없거나 내용이 다른 파일을 <작업 폴더>/보관/<날짜>/ 로 옮기고(같은 이름이 있으면 -2, -3), 지점에 있는데
없는 파일을 복사해 넣은 뒤, 진행 상태 파일을 지점의 state_target 으로 쓴다. 다른 파일만 옮기고 복사하므로 같은 명령을 다시
불러도, 도중에 끊긴 뒤 다시 불러도 같은 상태로 끝난다. 진행 상태 파일이 이미 걸음 열기 지점의 상태이면 같은 처리를 내고 묶음만
다시 맞춘다. 다만 그때 답 파일의 rows 가 그 지점으로 처음 되돌린 restore 가 받은 답(지점 폴더의 answer.json)과 다르면 「그대로」다
(restore_point.py 머리 설명, 작업목록 33-5). 표준 출력에 「[처리] 까닭」, 옮긴 파일 건수와 보관 폴더, 걸음 앞으로 되돌렸으면
「다음 명령: <같은 start>」를 낸다(--json 이면 detail 「처리」·「까닭」·「되돌림 지점」·「옮긴 파일」·「보관 폴더」·「다음 명령」). 진행 상태 파일이나 답 파일을 읽지
못하면 종료 2 PROGRESS_INPUT, 옮기거나 쓰지 못하면 종료 4 OUTPUT_WRITE_FAILED 다.

reads: 걸음을 열 때나 멈춤의 답을 처리할 때 읽을 참고 문서 범위를 낸다(작업목록 33-21). 인자가 없으면 진행 상태 파일의
waiting_stop, 그것도 없으면 stage_key 를 쓰고 둘 다 없거나 파일이 없으면 종료 2 PROGRESS_INPUT 이다. 범위는 단계 계약 표 1.4절
행을 stage_contract.read_ranges 로 줄 범위와 글자 수로 바꾼 것이고, 머리글을 찾지 못하면 종료 3 SKILL_VERSION_MISMATCH 다. 표준
출력에 「[읽을 범위] …」 줄과 범위마다 「- <문서> <시작>-<끝>줄 「<절>」 (읽는 때: …)」 줄을 내고, 걸음이면 그 걸음이 첫 유효
걸음인 출구 관문 검사를 「[이 단계에서 처음 도는 단계 끝 검사]」 아래에 낸다(--json 이면 detail 「읽을 대상」·「읽을 범위」·
「늘 읽는 글자 수」·「처음 도는 검사」). 파일은 쓰지 않는다.

쓰기: 같은 폴더의 임시 파일에 쓴 뒤 os.replace 로 바꿔 넣는다. 거절·멈춤에서는 파일을 바꾸지 않는다.

종료 코드: 0 통과(경계 멈춤 파일을 쓰고 멈춘 경우 포함), 1 출력 사본이 마지막 차수와 맞지 않음(OUTPUT_NOT_COPIED)과 출구
관문에 걸림과 진행 표지 건수를 셀 문서가 없음(STAGE_CONTRACT), 2 거절(PROGRESS_INPUT, 받은 --n 이 센 건수와 다름 포함), 걸음 건너뛰기(STEP_SKIPPED), 출구 관문의 입력 쪽 멈춤(그 멈춤 코드),
3 처리하지 못한 예외(SKILL_UNEXPECTED)와 걸음 표가 다름(SKILL_VERSION_MISMATCH), 4 출력 쓰기 실패(OUTPUT_WRITE_FAILED).
거절·멈춤은 표준 오류에 사람용 글을 내고(출구 관문에 걸리면 걸린 검사마다 줄을 더함), --json 이면 표준 출력에 JSON
하나(칸 code·message_ko·model_hint·detail, 통과하면 code null, detail 에 「종료 코드」와 진행 상태 파일 경로. 출구 관문에
걸리면 「설계 리포트」와 「걸린 검사」)를 낸다.
"""
import sys

if __name__ == "__main__":  # 출구 관문 모듈이 이 모듈을 다시 부르므로, 스크립트로 돌 때 두 번 읽히지 않게 한다
    sys.modules.setdefault("progress", sys.modules[__name__])

import argparse
import datetime
import json
import os
import re
import shlex
import tempfile
import unicodedata

import definition_index as di
import stage_contract as sc

READ_ALWAYS = "늘"   # 단계 계약 표 1.4절 「읽는 때」 칸의 조건 없는 값
COUNT_SLOT = "<n>건"   # 진행 표지 문구의 건수 자리(references/stage-contract.md 1.1절 표의 `<n>건`. 칸을 읽을 때 백틱은 뗀다)
PROGRESS_SUFFIX = "-진행.json"
REQUEST_SUFFIX = "-경계멈춤-요청.json"   # 다음 경계 멈춤 요청 파일(18a 설계 문서 13.3절)
NUMBER = re.compile(r"[0-9]+")
BOUNDARY = "bd"   # 경계 멈춤 표지(references/stage-contract.md 1.3절)
ALL, NONE = "all", "none"   # pause 값
REPORT_FILE = "%s-온톨로지-설계-리포트%s.md"
FEASIBLE = "가능"   # 수정 계획서 plans[].feasibility 의 고칠 수 있는 행(fix_plan.py FEASIBLE)
# reads 가 사람 말로 적는 멈춤 이름(작업목록 47-5-11). 멈춤 표지는 stage-contract.md 1.3절 표의 표지이고, 이름은 dialog-output.md
# 1장 대응표의 「멈춤 표지 → 멈춘 확인 단계의 이름」이다. 표에 없는 표지는 표지 그대로 적는다
STOP_TITLES = {"s1": "① 확인 질문", "s3": "③ 끝 확인 질문", "s4": "④ 끝 확인 질문", "s5": "⑤ 끝 확인 질문", "s6": "⑥ 설계안 확인 질문",
               "bd": "단계 사이 멈춤", "overwrite": "덮어쓰기 확인 질문", "unreadable": "해석하지 못한 말 되묻기"}


def step_name(step):
    """진행 표지 문구에서 「 시작」 앞의 단계 이름(예: 개념 정하기). 사람용 글에 걸음 식별자 대신 쓴다."""
    return step.phrase.split(" 시작", 1)[0]


class Stop(Exception):
    """파일을 쓰지 않고 멈춘다. 갈래마다 종료 코드·멈춤 코드·model_hint 가 정해져 있다. detail 은 --json 출력 detail 에 더할 칸이다."""

    exit, code, hint = 2, "PROGRESS_INPUT", "인자를 고쳐 같은 하위 명령을 다시 부른다"

    def __init__(self, message, detail=None):
        super().__init__(message)
        self.detail = detail or {}


class GateFail(Stop):
    exit, code = 1, "STAGE_CONTRACT"
    hint = ("걸린 검사가 가리키는 설계 리포트 칸을 고친 뒤 같은 'start'를 다시 부른다. 같은 까닭으로 두 번 걸리면 멈추고 "
            "사람에게 알린다")


class CountFail(GateFail):
    """진행 표지의 건수를 셀 문서가 없거나 읽지 못했다. 출구 관문이 설계 리포트를 찾지 못할 때와 같은 종료 1 STAGE_CONTRACT 다."""

    hint = ("설계 리포트 4절의 필수 CQ 기준 줄과 CQ 명세 표(③), 또는 수정 계획서(⑤ 설계 수정 반영)를 먼저 쓰거나 고친 뒤 같은 'start'를 "
            "다시 부른다. 같은 까닭으로 두 번 걸리면 멈추고 사람에게 알린다")


class CountMismatch(Stop):
    """받은 '--n' 이 스크립트가 센 건수와 다르다. 종료 2 PROGRESS_INPUT 이다."""

    hint = "'--n'을 빼고 같은 'start'를 다시 부른다. 진행 표지의 건수는 스크립트가 센다"


class Skipped(Stop):
    exit, code = 2, "STEP_SKIPPED"
    hint = "건너뛴 걸음을 먼저 열어 마친 뒤 생성 차례대로 'start'를 부른다"


class GateInput(Stop):
    """출구 관문 판정이 입력 쪽 멈춤으로 끝났다. 멈춤 코드와 hint 는 그 멈춤의 것이다."""

    def __init__(self, message, code, hint, detail=None):
        super().__init__(message, detail)
        self.code = code
        self.hint = hint or Stop.hint


class TableMismatch(Stop):
    exit, code = 3, "SKILL_VERSION_MISMATCH"
    hint = "스킬 문서와 스크립트의 판본이 맞지 않는 문제라 인자로 풀리지 않는다. 스크립트를 고치지 말고 사용자에게 알린다"


class WriteFail(Stop):
    exit, code = 4, "OUTPUT_WRITE_FAILED"
    hint = "작업 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 하위 명령을 다시 부른다"


class NotCopied(Stop):
    exit, code = 1, "OUTPUT_NOT_COPIED"
    hint = "'publish_outputs.py copy <작업 폴더> <출력 폴더> --name <이름>'을 부른 뒤 'finish'를 다시 부른다"


class Parser(argparse.ArgumentParser):
    def error(self, message):  # 인자 오류도 거절 형식(종료 2, --json 이면 JSON 하나)으로 낸다
        raise Stop("인자를 읽지 못했다: %s" % message)


def contract(path=None):
    """단계 계약 표(stage_contract.Contract). 표가 정한 것과 다르면 TableMismatch."""
    try:
        return sc.load(path)
    except sc.TableMismatch as e:
        raise TableMismatch(str(e))


def load_steps(path=None):
    """진행 표지 네 칸 목록. 행마다 (원문자, 걸음 식별자, 비움, 문구)이고 표 차례가 걸음 차례다."""
    return [(s.mark, s.key, s.clear, s.phrase) for s in contract(path).steps]


def new_state():
    return {"stage": None, "stage_key": None, "step": None, "started_at": None, "done": [],
            "waiting_stop": None, "waiting_file": None, "pause": [], "furthest": None}


def read_json(path, what):
    try:
        data = json.loads(di.read_text(path))
    except di.ReadError as e:
        raise Stop("%s 읽지 못했다: %s" % (what, e))
    except ValueError as e:
        raise Stop("%s 읽지 못했다: %s: %s" % (what, path, e))
    if not isinstance(data, dict):
        raise Stop("%s 읽지 못했다: %s: JSON 객체가 아니다" % (what, path))
    return data


def read_state(path, must=False):
    """진행 상태 파일. 없으면 새 파일 값이고, must 가 참이면 거절한다."""
    if not os.path.exists(path):
        if must:
            raise Stop("진행 상태 파일이 없다: %s" % path)
        return new_state()
    data = read_json(path, "진행 상태 파일을")
    done = data.get("done", [])
    if not isinstance(done, list) or not all(isinstance(r, dict) for r in done):
        raise Stop("진행 상태 파일 'done' 칸이 객체 목록이 아니다: %s" % path)
    pause = data.get("pause", [])
    if not isinstance(pause, list) or not all(isinstance(k, str) for k in pause):
        raise Stop("진행 상태 파일 'pause' 칸이 글자 목록이 아니다: %s" % path)
    counts = data.get("waiting_counts")
    if counts is not None and not (isinstance(counts, dict) and all(
            isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in counts.values())):
        raise Stop("진행 상태 파일 'waiting_counts' 칸이 {이름: 0 이상 정수} 객체나 null 이 아니다: %s" % path)
    state = new_state()
    state.update(data)
    state["done"] = list(done)
    return state


def finished(state):
    """지금 걸음이 이미 done 에 있는가(finish 로 끝난 파일)."""
    key = state["stage_key"]
    return key is not None and any(r.get("stage_key") == key for r in state["done"])


def parse_counts(items):
    counts = {}
    for item in items or ():
        name, eq, value = item.partition("=")
        if not eq or not name.strip() or not NUMBER.fullmatch(value):
            raise Stop("'--count' 값이 '<비지 않은 건수 이름>=<0 이상 정수>'가 아니다: %s" % item)
        counts[name.strip()] = int(value)
    return counts


def start(state, contract, args, path):
    """새 걸음을 열거나 경계 멈춤 파일을 쓰고 멈춘다. 돌려주는 값은 (표준 출력 글, 경계 멈춤 파일 경로 또는 None)이다."""
    steps = contract.steps
    order = {s.key: i for i, s in enumerate(steps)}
    if args.key not in order:
        raise Stop("걸음 식별자가 진행 표지 표에 없다: %s" % args.key)
    step = steps[order[args.key]]
    wants_n = COUNT_SLOT in step.phrase
    if not wants_n and args.n is not None:
        raise Stop("문구에 <n>건 자리가 없는 걸음인데 '--n'을 받았다: %s" % step.key)
    if args.n is not None and not NUMBER.fullmatch(args.n):
        raise Stop("'--n' 값이 0 이상 정수가 아니다: %s" % args.n)
    counts = parse_counts(args.count)
    if args.new_round and step.clear != sc.ON_NEW_ROUND:
        raise Stop("'--new-round'를 받지 않는 걸음이다: %s" % step.key)
    fresh = step.clear == sc.ALWAYS or args.new_round
    if finished(state) and not fresh:
        raise Stop("'finish'로 끝난 진행 상태 파일에 '늘'이 아닌 걸음을 '--new-round' 없이 열었다: %s" % step.key)
    gen = [s.key for s in steps if s.gate]
    here, gate, pause = state["stage_key"], None, False
    # 파일을 쓰지 않는 검사(인자, 경계 멈춤 답 대조, 건너뛰기, 출구 관문 판정)를 모두 마친 뒤 건수를 센다(관문 51 결함 1)
    if not fresh:
        if state.get("waiting_stop") == BOUNDARY:
            resume(state, path, step.key)
            gate = exit_gate(state, contract, path, here, gen)  # 답 대조 뒤에도 리포트·입력이 바뀔 수 있어 멈출 때의 판정을 쓰지 않는다
            if not args.count:
                counts = state.get("waiting_counts") or {}
        elif here in gen and step.key in gen and not finished(state):
            skip = gen.index(step.key) - gen.index(here)
            if skip > 1:
                raise Skipped("'%s' 다음 생성 걸음은 '%s'다. '%s'를 건너뛰어 열 수 없다"
                              % (here, gen[gen.index(here) + 1], "', '".join(gen[gen.index(here) + 1:gen.index(step.key)])))
            if skip == 1:
                gate = exit_gate(state, contract, path, here, gen)
                furthest = state.get("furthest")
                pause = step.key in state["pause"] and (furthest not in order or order[step.key] > order[furthest]) \
                    or all(r.get("stage_key") in gen for r in state["done"]) and request_file(path)
    n = slot_count(step, path) if wants_n else None   # 진행 표지의 건수는 스크립트가 센다(작업목록 47-5-14)
    if n is not None and args.n is not None and int(args.n) != n[0]:
        raise CountMismatch("%s %s의 진행 표지에 넣을 건수가 스크립트가 센 값과 다르다. 받은 값 %d건, 센 값 %d건(%s)"
                            % (step.mark, step_name(step), int(args.n), n[0], n[1]),
                            {"받은 값": int(args.n), "센 값": n[0], "센 곳": n[1]})
    if pause:
        return pause_here(state, contract, path, here, step.key, gate, counts)
    if fresh:
        state["done"] = []
        for key in ("answered_file", "round_copy_file"):
            if key in state:
                state[key] = None
        state["furthest"] = step.key
        if step.key != gen[0]:
            state["pause"] = []
    else:
        if here is not None and not finished(state):
            row = {"stage": state["stage"], "stage_key": here, "counts": counts}
            if gate is not None:
                row["gate"] = gate
            state["done"].append(row)
        state["done"] = [r for r in state["done"] if order.get(r.get("stage_key"), -1) < order[step.key]]
        furthest = state.get("furthest")
        if furthest not in order or order[step.key] > order[furthest]:
            state["furthest"] = step.key
    text = step.phrase.replace(COUNT_SLOT, "%d건" % n[0], 1) if wants_n else step.phrase
    state.update(stage=step.mark, stage_key=step.key, step=text,
                 started_at=datetime.datetime.now().astimezone().isoformat(timespec="seconds"))
    clear_waiting(state)
    return "[진행 %s/⑧] %s" % (step.mark, text), None


def same_name(a, b):
    return isinstance(a, str) and isinstance(b, str) and unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b)


def resume(state, path, key):
    """경계 멈춤에서 이어 가는 start 가 답 대조를 마쳤고 새 걸음이 그 멈춤의 다음 걸음인지 본다. 아니면 Stop."""
    name = state.get("waiting_file")
    if not same_name(name, state.get("answered_file")):
        raise Stop("단계 사이 멈춤 '%s'이 답을 기다린다. 'check_design_report.py --stage 멈춤 --stop-file <그 파일> --answers "
                   "<답 데이터>'로 답을 대조한 뒤 단계 시작('progress.py start')을 부른다" % name)
    data = read_json(os.path.join(os.path.dirname(os.path.abspath(path)), name), "단계 사이 멈춤 파일을")
    boundary = data.get("boundary") if isinstance(data.get("boundary"), dict) else {}
    if boundary.get("next") != key:
        raise Stop("단계 사이 멈춤 '%s'은 '%s' 걸음을 연다. 받은 걸음: %s" % (name, boundary.get("next"), key))


def name_of(path):
    base = unicodedata.normalize("NFC", os.path.basename(path))
    if not base.endswith(PROGRESS_SUFFIX) or base == PROGRESS_SUFFIX:
        raise Stop("진행 상태 파일 이름이 '<이름>%s' 형식이 아니다: %s" % (PROGRESS_SUFFIX, path))
    return os.path.dirname(os.path.abspath(path)), base[:-len(PROGRESS_SUFFIX)]


def request_file(path):
    """진행 상태 파일 옆에 있는 다음 경계 멈춤 요청 파일의 경로. 없거나 진행 상태 파일 이름이 '<이름>-진행.json'이 아니면 None."""
    base = unicodedata.normalize("NFC", os.path.basename(path))
    if not base.endswith(PROGRESS_SUFFIX) or base == PROGRESS_SUFFIX:
        return None
    work, want = os.path.dirname(os.path.abspath(path)), base[:-len(PROGRESS_SUFFIX)] + REQUEST_SUFFIX
    try:
        names = os.listdir(work)
    except OSError:
        return None
    return next((os.path.join(work, f) for f in names if unicodedata.normalize("NFC", f) == want), None)


def drop_request(path):
    """요청 파일을 지운다. 지우지 못해도 실패로 보지 않는다."""
    found = request_file(path)
    try:
        if found:
            os.unlink(found)
    except OSError:
        pass


def design_report(path):
    """진행 상태 파일 폴더에서 이름이 같은 가장 높은 차수 설계 리포트 경로. 없으면 None."""
    work, name = name_of(path)
    form = re.compile(r"^%s(?:-(\d+)차)?\.md$" % re.escape((REPORT_FILE % (name, ""))[:-3]))
    found = []
    for f in os.listdir(work):
        m = form.match(unicodedata.normalize("NFC", f))
        if m:
            found.append((int(m.group(1) or 1), f))
    return os.path.join(work, max(found)[1]) if found else None


def slot_count(step, path):
    """문구에 <n>건 자리가 있는 걸음의 건수와 센 곳(작업목록 47-5-14). concepts(③)는 진행 상태 파일 폴더의 가장 높은 차수 설계
    리포트 4절에서 필수 CQ 기준 줄(design_report_index.required_cq_basis)과 CQ 명세로 가린 필수 CQ(required_cqs) 수이고,
    fix_design 은 같은 폴더의 가장 높은 차수 수정 계획서 <이름>-온톨로지-수정-계획-<N>차.json 의 plans[] 가운데 수정 가능 여부가
    '가능'인 행 수다. 셀 문서가 없거나 읽지 못하면 출구 관문이 설계 리포트를 찾지 못할 때와 같이 CountFail(종료 1 STAGE_CONTRACT)
    이다. 표에 더한 다른 <n>건 걸음은 셀 곳이 정해지지 않아 TableMismatch 다."""
    work, name = name_of(path)
    where = step_name(step)
    if step.key == "concepts":
        import design_report_index as dri   # 출구 관문 모듈과 같이 늦게 부른다
        report = design_report(path)
        if report is None:
            raise CountFail("%s %s의 진행 표지에 넣을 필수 CQ 건수를 셀 설계 리포트(%s)가 작업 폴더에 없다"
                            % (step.mark, where, REPORT_FILE % (name, "")))
        file = os.path.basename(report)
        try:
            rep = dri.read_report(report)
            dri.read_cq_spec(rep)
        except di.ReadError as e:
            raise CountFail("%s %s의 진행 표지에 넣을 필수 CQ 건수를 세지 못했다. 설계 리포트 %s 4절의 CQ 명세 표를 읽지 못했다(%s)"
                            % (step.mark, where, file, e), {"설계 리포트": file})
        if dri.required_cq_basis(rep) is None:
            raise CountFail("%s %s의 진행 표지에 넣을 필수 CQ 건수를 세지 못했다. 설계 리포트 %s 4절의 「%s」 줄이 없거나 읽을 수 없다"
                            % (step.mark, where, file, dri.BASIS_HEAD[2:-1]), {"설계 리포트": file})
        return len(dri.required_cqs(rep)), "설계 리포트 %s 4절 필수 CQ 기준으로 가린 필수 CQ" % file
    if step.key == "fix_design":
        form = re.compile(r"^%s-온톨로지-수정-계획-([1-9]\d*)차\.json$" % re.escape(name))
        found = sorted((int(m.group(1)), f) for f in os.listdir(work) for m in [form.match(unicodedata.normalize("NFC", f))] if m)
        if not found:
            raise CountFail("%s %s의 진행 표지에 넣을 고칠 항목 수를 셀 수정 계획서(%s-온톨로지-수정-계획-<N>차.json)가 작업 폴더에 없다"
                            % (step.mark, where, name))
        file = found[-1][1]
        try:
            with open(os.path.join(work, file), encoding="utf-8") as f:
                plan = json.load(f)
        except (OSError, ValueError) as e:
            raise CountFail("%s %s의 진행 표지에 넣을 고칠 항목 수를 세지 못했다. 수정 계획서 %s를 읽지 못했다(%s)"
                            % (step.mark, where, file, getattr(e, "strerror", None) or e), {"수정 계획서": file})
        rows = plan.get("plans") if isinstance(plan, dict) else None
        if not isinstance(rows, list):
            raise CountFail("%s %s의 진행 표지에 넣을 고칠 항목 수를 세지 못했다. 수정 계획서 %s에 계획 행 목록(plans)이 없다"
                            % (step.mark, where, file), {"수정 계획서": file})
        return sum(1 for r in rows if isinstance(r, dict) and r.get("feasibility") == FEASIBLE), \
            "수정 계획서 %s의 수정 가능 여부 '%s' 행" % (file, FEASIBLE)
    raise TableMismatch("진행 표지 문구에 <n>건 자리가 있는데 이 스크립트가 셀 곳을 모르는 걸음이다: %s" % step.key)


def gate_furthest(state, gen, here):
    furthest = state.get("furthest")
    return furthest if furthest in gen and gen.index(furthest) > gen.index(here) else here


def exit_gate(state, contract, path, here, gen):
    """지금 걸음 here 의 출구 관문을 판정 전용으로 돌린다. 지나면 done 행과 경계 멈춤 파일에 옮길 gate 를 돌려준다."""
    import stage_gate as sg
    cdr = sg.cdr
    report = design_report(path)
    step = next(s for s in contract.steps if s.key == here)
    mark, title = step.mark, step_name(step)
    if report is None:
        raise GateFail("%s %s 단계의 단계 끝 검사를 돌릴 설계 리포트가 없다(%s)" % (mark, title, REPORT_FILE % (name_of(path)[1], "")))
    try:
        v = sg.judge(report, here, gate_furthest(state, gen, here))
    except sg.pg.GuideTableError as e:
        raise TableMismatch(str(e))
    except sc.TableMismatch as e:
        raise TableMismatch(str(e))
    except cdr.INPUT_ERRORS as e:
        message = getattr(e, "message", None) or str(e)
        raise GateInput("%s %s 단계의 단계 끝 검사가 입력 쪽 멈춤으로 끝났다: %s" % (mark, title, message),
                        getattr(e, "code", None) or "GATE_INPUT", getattr(e, "hint", None),
                        {"설계 리포트": report, "멈춤 detail": str(getattr(e, "detail", "") or "")})
    if not v.passed:
        lines = ["- %s %s: %s" % (f.check, item["갈래"], item_text(item["내용"])) for f in v.failed for item in f.items]
        raise GateFail("%s %s 단계의 단계 끝 검사를 지나지 못했다(걸린 검사 %d개)\n%s" % (mark, title, len(v.failed), "\n".join(lines)),
                       {"설계 리포트": report, "걸린 검사": [{"check": f.check, "items": f.items} for f in v.failed]})
    return {"step": here, "passed": True, "checks": v.checks, "report_sha12": cdr.sha12(report), "prefilled": v.prefilled}


def item_text(item):
    return item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)


def pause_here(state, contract, path, here, nxt, gate, counts):
    """경계 멈춤 파일을 쓰고 진행 상태 파일에 기다리는 멈춤으로 적는다. 지금 걸음과 done 은 그대로 두고, 앞 걸음 건수는 이어
    가는 start 가 done 행에 옮기도록 waiting_counts 에 남긴다."""
    import stage_gate as sg
    work, name = name_of(path)
    try:
        stop_path, data = sg.pause_file(design_report(path), gate, here, nxt, work, name)
    except OSError as e:
        raise WriteFail("단계 사이 멈춤 파일을 쓰지 못했다: %s (%s)" % (work, e.strerror or e))
    state.update(waiting_stop=BOUNDARY, waiting_file=os.path.basename(stop_path), waiting_counts=counts)
    return "%s\n확인 질문 파일: %s" % (data["text_md"], os.path.basename(stop_path)), stop_path


def set_pause(state, contract, value):
    pausable = [s.key for s in contract.steps if s.pausable]
    if value == ALL:
        wanted = pausable
    elif value == NONE:
        wanted = []
    else:
        keys = [k.strip() for k in value.split(",")]
        wrong = [k for k in keys if k not in pausable]
        if wrong or not keys:
            raise Stop("'pause' 값은 '%s', '%s', 쉼표로 이은 걸음 식별자(%s) 가운데 하나다. 받을 수 없는 값: %s"
                       % (ALL, NONE, ", ".join(pausable), ", ".join(wrong) or value))
        wanted = [k for k in pausable if k in keys]
    state["pause"] = wanted


def wait(state, stop_path, marks):
    data = read_json(stop_path, "멈춤 질문 파일을")
    if data.get("stop") not in marks:
        raise Stop("멈춤 질문 파일 'stop' 값이 정한 표지(%s) 밖이다: %s" % (" / ".join(marks), data.get("stop")))
    state.update(waiting_stop=data["stop"], waiting_file=os.path.basename(stop_path))


def finish(state, args, path=None):
    """지금 걸음을 done 끝에 옮긴다. 이미 옮겼으면 False(파일을 바꾸지 않음). path 를 받았으면 걸음과 관계없이, 이미
    옮겼어도 먼저 출력 기록 파일을 확인한다(결정 238·259). 1차를 끝낸 뒤 어느 걸음을 열고 2차를 만들어도 복사를 빠뜨린 채
    완료로 끝나지 못한다."""
    if state["stage_key"] is None:
        raise Stop("지금 걸음 없이 'finish'를 불렀다")
    counts = parse_counts(args.count)
    if path is not None:
        check_copied(path)
    if finished(state):
        return False
    if state["stage_key"] != "verify":
        raise Stop("'finish'는 ⑧ verify 걸음을 닫는다. 지금 걸음이 '%s'이다. 'start verify'를 먼저 부른다" % state["stage_key"])
    state["done"].append({"stage": state["stage"], "stage_key": state["stage_key"], "counts": counts})
    clear_waiting(state)
    return True


def clear_waiting(state):
    """waiting_counts 는 경계 멈춤이 처음 적는 칸이라, 그 칸이 없는 진행 상태 파일에는 더하지 않는다."""
    state.update(waiting_stop=None, waiting_file=None)
    if "waiting_counts" in state:
        state["waiting_counts"] = None


def check_copied(path):
    """진행 상태 파일 폴더(작업 폴더)의 출력 기록 파일이 마지막 차수와 맞는지 보고, 같은 작업 폴더에서 출력 기록 파일이 있는
    다른 이름도 본다(결정 259). 하나라도 맞지 않으면 어긋남을 모아 NotCopied."""
    import publish_outputs as po
    base = unicodedata.normalize("NFC", os.path.basename(path))
    if not base.endswith(PROGRESS_SUFFIX) or base == PROGRESS_SUFFIX:
        raise Stop("진행 상태 파일 이름이 '<이름>%s' 형식이 아니라 출력 기록 파일을 찾지 못했다" % PROGRESS_SUFFIX)
    work, name = os.path.dirname(os.path.abspath(path)), base[:-len(PROGRESS_SUFFIX)]
    faults, hints = [], []
    for check in (lambda: po.check_record(work, name), lambda: po.check_other_records(work, name)):
        try:
            check()
        except po.Stop as e:
            detail = e.detail.get("어긋남") or [v for k, v in sorted(e.detail.items())]
            faults.append("%s(%s)" % (e, "; ".join(str(x) for x in detail)))
            hints.append(e.hint if isinstance(e, po.NotCopied) and e.hint != po.NotCopied.hint else NotCopied.hint)
    if faults:
        err = NotCopied("; ".join(faults))
        err.hint = ". ".join(dict.fromkeys(hints))
        raise err


def start_args(args):
    """되돌린 뒤 같은 start 를 다시 부를 인자 목록."""
    out = ["start", args.key] + (["--n", args.n] if args.n is not None else [])
    for item in args.count or ():
        out += ["--count", item]
    return out + (["--new-round"] if args.new_round else [])


def state_text(state):
    return json.dumps(state, ensure_ascii=False, indent=2) + "\n"


def write_state(path, state):
    """같은 폴더의 임시 파일에 쓴 뒤 바꿔 넣는다. 쓰다 실패하면 임시 파일을 남기지 않는다."""
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".progress-", suffix=".json", dir=os.path.dirname(os.path.abspath(path)))
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(state_text(state))
        os.replace(tmp, path)
    except OSError as e:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)
        raise WriteFail("진행 상태 파일을 쓰지 못했다: %s (%s)" % (path, e.strerror or e))


def restore(path, answers):
    """restore 하위 명령. (사람용 글, message_ko, detail 칸)."""
    import restore_point as rp
    verdict, box, moved = rp.restore(path, *rp.answer_parts(answers))
    point = verdict.point or {}
    command = None
    if verdict.action == rp.TO_START:
        command = " ".join(["python3 scripts/progress.py"] + [shlex.quote(a) for a in [path] + point["start_args"]])
    head = "[%s] %s" % (verdict.action, verdict.reason)
    if verdict.action != rp.STAY:
        step = next((s for s in contract().steps if s.key == point["step"]), None)
        mark, title = (step.mark, step_name(step)) if step else ("", point["step"])
        head = {rp.TO_START: "[되돌림] %s %s 단계가 끝나지 않고 끊겼다. 이 단계를 시작하기 바로 앞으로 되돌렸다.",
                rp.TO_STOP: "[되돌림] %s %s 단계가 확인 질문 '%s'의 답을 반영하다 끊겼다. 이 확인 질문을 낸 바로 뒤로 되돌렸다."}[verdict.action] \
            % ((mark, title) + ((point["stop_file"],) if verdict.action == rp.TO_STOP else ()))
    lines = [head]
    if verdict.action != rp.STAY:
        lines.append("옮긴 파일 %d건%s" % (len(moved), ": %s" % box if box else ""))
    if command:
        lines.append("다음 명령: %s" % command)
    where = verdict.point_dir and os.path.join(os.path.dirname(path), os.path.relpath(verdict.point_dir, name_of(path)[0]))
    more = {"처리": verdict.action, "까닭": verdict.reason, "되돌림 지점": where, "옮긴 파일": moved, "보관 폴더": box,
            "다음 명령": command}
    return "\n".join(lines), "%s: %s" % (verdict.action, verdict.reason), more


def read_list(path, key):
    """reads 하위 명령(작업목록 33-21). (사람용 글, detail). key 가 없으면 진행 상태 파일이 기다리는 멈춤의 표지, 없으면 지금
    걸음 식별자다. 범위는 단계 계약 표 1.4절이고, 걸음이면 그 걸음에서 처음 도는 출구 관문 검사(3절 첫 유효 걸음)를 함께 낸다."""
    table = contract()
    if key is None:
        state = read_state(path, must=True)
        key = state.get("waiting_stop") or state.get("stage_key")
        if not key:
            raise Stop("진행 상태 파일에 지금 걸음과 기다리는 멈춤이 없다. 읽을 걸음 식별자나 멈춤 표지를 준다: %s" % path)
    steps = {s.key: s for s in table.steps}
    if key not in steps and key not in table.stop_marks:
        raise Stop("단계 계약 표의 걸음 식별자나 멈춤 표지가 아니다: %s" % key)
    try:
        rows = sc.read_ranges(key, table=table)
    except sc.TableMismatch as e:
        raise TableMismatch(str(e))
    always = sum(r["글자 수"] for r in rows if r["읽는 때"] == READ_ALWAYS)
    what = "%s %s 단계" % (steps[key].mark, step_name(steps[key])) if key in steps else "%s의 답 처리" % STOP_TITLES.get(key, key)
    lines = ["[읽을 범위] %s. 참고 문서 %d곳, 늘 읽는 글 %d자(조건이 붙은 곳까지 %d자). 이 범위만 읽는다"
             % (what, len(rows), always, sum(r["글자 수"] for r in rows))]
    lines += ["- %s %d-%d줄 「%s」 (읽는 때: %s)" % (r["문서"], r["시작 줄"], r["끝 줄"], r["절"], r["읽는 때"]) for r in rows]
    checks = []
    if key in steps:
        import stage_gate as sg   # 출구 관문 모듈이 이 모듈을 부르므로 여기서 늦게 부른다
        checks = [{"검사": c.id, "보는 것": c.looks, "판정 기준": c.rule} for c in sg.CHECKS if c.first == key]
        if checks:
            lines.append("[이 단계에서 처음 도는 단계 끝 검사] 앞 단계의 검사도 함께 돈다")
            lines += ["- %s: %s. %s" % (c["검사"], c["보는 것"], c["판정 기준"]) for c in checks]
    return "\n".join(lines), {"읽을 대상": key, "읽을 범위": rows, "늘 읽는 글자 수": always, "처음 도는 검사": checks}


def build_parser():
    ap = Parser(prog="progress.py", description="진행 표지 줄을 내고 진행 상태 파일을 쓴다")
    ap.add_argument("progress", metavar="<진행 상태 파일>")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start", help="걸음을 연다")
    s.add_argument("key", metavar="<걸음 식별자>")
    s.add_argument("--n", default=None, metavar="<수>", help="문구의 <n>건 자리에 넣을 수. 주지 않으면 스크립트가 센 값을 쓰고, 주면 센 값과 같아야 한다")
    s.add_argument("--count", action="append", metavar="<건수 이름>=<수>", help="앞 걸음에서 센 건수")
    s.add_argument("--new-round", action="store_true", help="'done[]'를 비우고 연다(그 칸이 '--new-round를 받을 때'인 걸음)")
    pz = sub.add_parser("pause", help="단계 사이 멈춤 정책을 적는다")
    pz.add_argument("value", metavar="<all | none | 걸음 식별자[,걸음 식별자…]>")
    w = sub.add_parser("wait", help="기다리는 멈춤을 적는다")
    w.add_argument("stop_file", metavar="<멈춤 질문 파일>")
    f = sub.add_parser("finish", help="지금 걸음을 'done[]' 끝에 옮긴다")
    f.add_argument("--count", action="append", metavar="<건수 이름>=<수>", help="지금 걸음에서 센 건수")
    r = sub.add_parser("restore", help="끊긴 걸음을 마지막 되돌림 지점으로 되돌린다")
    r.add_argument("--answers", required=True, metavar="<답 파일>", help="끊긴 호출이 받은 답 파일")
    rd = sub.add_parser("reads", help="걸음이나 멈춤 답 처리에서 읽을 참고 문서 범위를 낸다")
    rd.add_argument("key", nargs="?", default=None, metavar="<걸음 식별자 또는 멈춤 표지>")
    for p in (s, pz, w, f, r, rd):
        p.add_argument("--json", action="store_true", help="표준 출력에 JSON 하나를 낸다")
    return ap


def emit(as_json, path, exit_code, code, message, hint, line=None, more=None):
    if not as_json:
        if line:
            print(line)
        return
    detail = {"종료 코드": exit_code, "진행 상태 파일": path}
    if line:
        detail["진행 표지 줄"] = line
    detail.update(more or {})
    print(json.dumps({"code": code, "message_ko": message, "model_hint": hint, "detail": detail}, ensure_ascii=False))


def main(argv):
    as_json, path = "--json" in argv, (argv[0] if argv else None)
    try:
        args = build_parser().parse_args(argv)
        as_json, path, line, more = args.json, args.progress, None, {}
        if args.cmd == "start":
            table = contract()
            before = read_json(path, "진행 상태 파일을") if os.path.exists(path) else None
            state = read_state(path)
            line, stopped = start(state, table, args, path)
            if not stopped:
                import restore_point as rp
                rp.start_point(path, start_args(args), before, state)
            write_state(path, state)
            if stopped:   # 경계 멈춤으로 끝나는 호출의 요청(18a 13.5절)
                drop_request(path)
            if stopped:
                message, more = "단계 사이 멈춤 파일을 쓰고 멈췄다", {"경계 멈춤 파일": stopped}
                if as_json:
                    more["멈춤 글"], line = line, None
            else:
                message = "걸음을 열고 진행 상태 파일을 썼다"
        elif args.cmd == "pause":
            table = contract()
            state = read_state(path)
            set_pause(state, table, args.value)
            write_state(path, state)
            message = "단계 사이 멈춤 정책을 진행 상태 파일에 적었다"
        elif args.cmd == "wait":
            marks = contract().stop_marks
            state = read_state(path)
            wait(state, args.stop_file, marks)
            write_state(path, state)
            drop_request(path)
            message = "기다리는 멈춤을 진행 상태 파일에 적었다"
        elif args.cmd == "reads":
            line, more = read_list(path, args.key)
            message = "읽을 참고 문서 범위를 냈다. 파일은 쓰지 않았다"
            if as_json:
                line = None
        elif args.cmd == "restore":
            line, message, more = restore(path, args.answers)
            if as_json:   # 사람용 글은 detail 칸으로 대신한다
                line = None
        else:
            state = read_state(path, must=True)
            if finish(state, args, path):
                write_state(path, state)
                message = "지금 걸음을 'done' 끝에 옮겼다"
            else:
                message = "지금 걸음이 이미 'done'에 있어 진행 상태 파일을 바꾸지 않았다"
            drop_request(path)
    except Stop as e:
        print("진행 상태 파일을 쓰지 않았다: %s" % e, file=sys.stderr)
        emit(as_json, path, e.exit, e.code, str(e), e.hint, more=e.detail)
        return e.exit
    except Exception as e:  # 처리하지 못한 예외
        message = "진행 스크립트가 예상하지 못한 오류로 멈췄다(%s: %s)" % (type(e).__name__, e)
        print("진행 상태 파일을 쓰지 않았다: %s" % message, file=sys.stderr)
        emit(as_json, path, 3, "SKILL_UNEXPECTED", message, "스크립트를 고치지 말고 사용자에게 알린다")
        return 3
    emit(as_json, path, 0, None, message, None, line, more)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
