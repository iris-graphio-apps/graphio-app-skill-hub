#!/usr/bin/env python3
"""수정 요청서·수정 계획서 JSON 을 쓰고 검사하고 옮기는 스크립트. 두 문서의 보기와 설계 리포트 12절 표도 이 스크립트가 그린다.

두 문서의 원본은 작업 폴더의 JSON(<이름>-온톨로지-수정-요청-<N>차.json, <이름>-온톨로지-수정-계획-<N>차.json)이고, 보기는 같은
이름의 .md 다. 보기 첫 줄은 '# <문서 이름>', 둘째 줄은 '<!-- 보기: <JSON 파일 이름> <JSON 파일 해시 앞 12자> -->' 이며 같은 JSON
에서 늘 같은 바이트로 그린다. 모델은 보기를 손으로 쓰지 않는다.

    python3 fix_plan.py add <요청서 JSON> [--answers <답 파일>] [--rows <행 JSON 파일>] [--analysis <검증 분석 결과>] [--json]
    python3 fix_plan.py log <설계 리포트> [--json]
    python3 fix_plan.py record <계획서> [--json]
    python3 fix_plan.py check <계획서> [--json]
    python3 fix_plan.py carry <계획서> --to <요청서 N+1차> --analysis <검증 분석 결과 N+1차> [--no-apply] [--json]
    python3 fix_plan.py resolve <요청서 JSON> --id <ID> --design-report <요청서와 같은 작업 폴더의 N차 설계 리포트>
                                [--accept | --reject [--reason-file <파일>]]
                                [--extra <경로> ...] [--json]
    python3 fix_plan.py drop <요청서 JSON> [--id <ID> ...] [--plan <P-n> ...] [--json]
    python3 fix_plan.py drop <요청서 JSON> --sentence <요청 문장> [--json]
    python3 fix_plan.py regen <작업 폴더> [--start | --archive] [--json]
    python3 fix_plan.py view <JSON> [--json]

명령
    add      --answers 는 생성 중 멈춤의 답 파일이다. ①·⑥ 큰 답 '가', 「남은 항목 추천대로」, 값·파일·글을 받지 않고 사람만
             고르는 선택지(og.human_only)도 아닌 개별 확인 항목 선택지는 같은 폴더의 멈춤 질문 파일 <이름>-멈춤-<stop>-<seq>.json
             에서 요청 행을 만들고(answer_rows), 그 밖의 답은 --rows 로 함께 받는다. 그런 답이 있는데 --rows 가 없거나 --rows 행이
             만든 요청과 회차·대상이 같으면 PLAN_FORM 이고, detail 「답 파일에서 만든 요청 ID」·「행으로 만들지 않은 답」을 더 낸다
             (작업목록 33-21). 답 파일의 「질문」 답마다 같은 멈춤·회차의 질문 행이 --rows 에 없거나, 고른 값이 「질문」인 생성 중
             요청 행이 오면 PLAN_FORM 이다(작업목록 48-1). 둘 다 없으면 PLAN_INPUT 이다.
             행 JSON 파일(요청 행 객체의 목록, id 칸 없음)의 행마다 요청 ID 를 작업 폴더 안에서 차수를 넘어 이어 매겨 요청서에
             더한다. 요청서가 없으면 assets/fix-request-skeleton.json 으로 새로 만든다. 행의 글 칸에서 개인정보 패턴에 걸린 부분은
             '[개인정보 가림: <패턴 이름>]'으로 바꾸어 적는다. 수정 단계 요청(stop 이 null)의 기준 차수마다 그 차수 설계 리포트
             해시를 basis_sha12 에 채우고(이미 적힌 값은 그대로 둔다) 요청서 보기를 그린다. detail 「매긴 ID」·「기준이 다른 행」·
             「가린 개인정보」를 낸다. 행에 스크립트가 채우는 칸(hold_inputs, hold_input_paths, hold_new_inputs, hold_input_sha12,
             hold_change_sha12, dropped, cq_sha12)이 있으면 값이 null 이어도 PLAN_FORM 으로 막으므로 새 요청은 언제나 입력 No.
             형식 행이다(결정 301). 멈춤 s1 의 명세에 없는 물음 요청에는 기준 차수 설계 리포트 「CQ 문서」 행의 그 파일 해시를
             cq_sha12 에 채우고, 같은 물음의 마지막 앞 요청(삭제 아님)이 '적용'이고 같은 CQ 문서 해시와 같은 답이면 PLAN_FORM
             이다(결정 333·341). 정한 쪽이 '추천(사람 확인 없음) · 답 파일'인 새 생성 중 요청(① 명세에 없는 물음 요청은 뺌)의
             보인 근거가 「남은 항목 추천대로」가 아니면 PLAN_FORM 이다(결정 353). 멈춤 표지가 경계 멈춤 bd 인 행(stop.stop 이
             bd)은 그 행의 다른 칸을 보지 않고 PLAN_FORM 으로 막는다. 경계 멈춤의 답은 요청서에 적지 않는다(18 설계 문서 5.5절)
    log      설계 리포트 12절 표 몸통만 요청서와 계획서에서 다시 그린다. 표 머리글, 12절의 다른 글, 다른 절은 바이트 그대로 둔다.
             설계 리포트 차수가 E 이면 생성 시작 차수 G 는 생성 중 요청(stop 이 있는 요청)의 basis 가운데 E 이하에서 가장 큰 값이고
             없으면 1 이다. 첫째 몫은 basis 가 G 인 s3·s4·s5·s6 요청 가운데 출처가 '멈춤 질문'이 아닌 것을 요청 ID 차례로, 둘째 몫은 G 이상
             E 미만의 차수 k 마다 계획서 k차의 '가능' 행 가운데 설계 리포트 자리가 '해당 없음'이 아닌 것을 계획 No. 차례로 그린다.
             k 가 E-1 보다 작으면 요청서 k+1차 applied[] 에 plan_edition k 로 적힌 계획 No. 의 행만 그리고, 요청서 k+1차가 없으면
             그 차수는 그리지 않는다(검증만 모드가 차수를 올리면 반영하지 않은 계획서가 남는다). ① 답과 「질문」은 그리지 않는다
    record   요청서와 계획서를 검사하고(계획서 칸, 13.6절 조건 1~11, 계획서 base 와 기준 산출물·설계 리포트 입력의 대조, 보류
             요청의 보류 이유, '보류(문서 보강 필요)'의 입력 묶음, '삭제' 요청의 삭제 기록) 계획 기준 확인 값을 쓰고 두 보기를
             그린다. 요청서의 plan 이 비었으면 이 계획서로, '보류(문서 보강 필요)'의 hold_inputs·hold_input_sha12 가
             비었으면 보류 때 입력 묶음의 입력 No.와 해시로 채운다(옛 요청서 행의 hold_input_paths 는 경로로 채운다). 이때 바꿀 입력
             hold_change_inputs 의 No.만 센 해시를 hold_change_sha12 에 함께 채우고, 바꿀 입력이 없으면 PLAN_FORM 이다(결정 283 (가)). 막는 행('결정 필요'·'수정 불가' 행, 승인된 재생성 요청,
             ⑦ 출구 관문을 막는 고르지 않은 지적)이 있어도 기록하고 detail 「막는 행」에 낸다. 고르지 않은 지적은 기준 정의 문서를
             check_design_doc.py --skill-made 처럼 검사해 막는 지적(Error 와 범위 밖 줄 DOC-18) 가운데 검증 분석 결과에 있으면서
             출처가 이 차수 그 지적 번호이고 규칙이 같은 요청(삭제 아님, 계획이 지워져 고칠 계획이 남지 않은 요청도 아님)이 없는 것이다. 받는 쪽이 고르지 않은 지적은 --apply 가 고치지
             않아 ⑦ 출구 관문(D-정의문서)에서 반드시 멈추기 때문이다(작업목록 33-13). hop_pick 고른 값을 마지막 답 글의 「P-<n> <기호>」와 견줄 때 행의 관계가
             '대체 P-<n>'이 아니면 6절의 끝낸 계획 No. 고리를 거슬러 「결정할 것」 행을 찾는다(결정 314·330). 계획서 no_change 는
             기준 설계 리포트 2절 원천 참고 범위가 1이고 출처가 '입력 변경'이고 3절 역할이 원천 역할인 요청만 받는다(결정
             329·343, 3절에 없는 새 문서는 역할을 보지 않음). 다시 돌려도 파일 바이트가 같다
    check    --apply 시작 검사. 파일을 쓰지 않는다. 막는 행(record 와 같은 목록)이 있으면 PLAN_REGENERATE 나 PLAN_UNRESOLVED 다.
             record·view·carry 는 계획서를 쓸 때 보기 차이를 뺀 같은 판정을 계획서 apply_block 에 적는다(시작할 수 있으면
             null, 막히면 code·message_ko·rows, 작업목록 33-20-1)
    carry    --apply 차례 6. 계획서 N차를 받아 보류 요청과 '다음 차수로 미룸' 행의 요청을 상태째 ID 그대로 요청서 N+1차로
             옮기고, '가능' 행이 맡은 요청을 요청서 N+1차 applied[] 에, '가능' 행을 계획서 N+1차 past_plans[] 에 '반영'으로
             적는다. 지운 계획이 맡았던 요청을 옮길 때는 그 계획의 취소 요청도 함께 옮긴다(작업목록 47-4-3). --no-apply 면(검증만 모드나 재생성이 올린 차수) 계획서가 아니라 요청서 N차를 받아 옮기기만 하고 반영 기록과
             계획서 N+1차는 쓰지 않는다. 계획서 N차가 없으면 앞 차수의 미룸 요청 가운데 요청서 N차에 '일반'으로 남은 요청을
             미룸 요청으로 본다. N차 파일은 고치지 않는다. 옮길 것도 반영한 것도 없으면 파일을 만들지 않는다. 다시 돌려도 요청과
             기록이 늘지 않는다. 글의 반영한 요청 건수는 서로 다른 요청 ID 수이고 괄호 안에 계획 행과의 짝 수를 적는다(결정 350)
    resolve  해결 표기. '보류(문서 보강 필요)'는 바꿀 입력 칸(hold_change_inputs)이 있으면 그 No.를 다시 센 해시가 hold_change_sha12 와
             다르거나, '새 문서'를 적었고 보류 때 입력 묶음에 없는 새 문서(--map 이 hold_inputs 밖 No.로 적은 경로와 --extra)를
             받았을 때만 '일반'으로 바꾸고 '입력 바뀜'을 남긴다. 아니면 RESOLVE_REFUSED 다. 칸이 없는 옛 요청은 hold_inputs(옛
             요청서는 hold_input_paths)와 --map·--extra 의 입력 묶음 해시가 보류 때와 다를 때만 푼다. 바꿀 입력 대응표 --map 은
             --note 차례 1의 대응표와 같은 모양이고, hold_inputs 의 No.로 적은 경로는 그 No.의 새 경로, 뺌은 '없음'으로 센다(결정
             283 (가)). 보류 때 입력 묶음이 없거나 보류 때 입력 해시(바꿀 입력 칸이 있으면 바꿀 입력 해시도)가 기록되지
             않았으면(record 전이거나 손으로 null 로 비우거나 지움) RESOLVE_REFUSED 이고 detail 「기록되지 않은 칸」을 낸다(결정
             301). 해시 칸에 12자 16진수가 아닌 값을 적은 요청서는 그보다 먼저 요청서 형식 검사가 PLAN_FORM(종료 1)으로 막는다. 대응표가
             적지 않은 센 입력(바꿀 입력 No., 칸 없는 행은 hold_inputs, 옛 행은 hold_input_paths)의 파일이 3절에 없거나, 없거나,
             읽지 못하거나, 실제 경로가 실행 폴더(작업 폴더의 위 폴더)와 스킬 폴더 밖이면, 실행 폴더 안의 다른 작업 폴더(진행 상태
             파일이나 출력 기록 파일이 있는 폴더) 안이면 묶음 해시를 세기 전에 RESOLVE_REFUSED 이고 detail 「막힌 입력」을 낸다(결정
             302, 결정 기록 169번). 대응표를 읽지 못했거나 --map·--extra 의 파일이 없으면
             PLAN_INPUT 이다. '보류(어긋남 승인 필요)'는 --accept 면 '승인', --reject 면 '거절'과 이유를 남기고
             '일반'으로 바꾼다. '보류(재생성 승인 필요)'는 --accept 면 상태를 그대로 두고 '승인'을 남기며, --reject 면 '거절'을
             남기고 '일반'으로 바꾼다. 해결 기록에는 그때의 보류 이유·해결 제안과 두 글에 나온 계획 No.를 함께 남긴다. 그 밖은
             RESOLVE_REFUSED 다. --design-report 가 요청서와 같은 작업 폴더의 N차 설계 리포트(N은 요청서 이름의 차수, 1차는 차수
             없는 이름이고 `-1차` 이름은 차수 없는 이름이 없을 때만 받음, 결정 340)가 아니면 요청 상태와 상관없이 RESOLVE_REFUSED
             이고 detail 「받은 설계 리포트」·「맞아야 할 설계 리포트」를 낸다(결정 325). 대조를 지난 뒤에는 받은 경로가 아니라 찾은
             N차 설계 리포트를 읽어 3절 상대 경로를 작업 폴더 기준으로 푼다(결정 339). --reason-file 글은 개인정보 패턴을 가린 뒤
             그대로 남긴다. 요청서가 작업 폴더에서 가장 높은 차수가 아니면 다른 검사보다 먼저 RESOLVE_REFUSED 이고 detail 「맞아야 할
             수정 요청서」·「맞아야 할 설계 리포트」(아직 없으면 null)를 낸다. drop 도 같은 때 DROP_REFUSED 다(작업목록 49-1)
    drop     삭제 표기. --id 의 보류 요청은 '삭제'로 바꾸고 삭제 기록(보류 이유·해결 제안 포함)을 남긴다. --plan 의 반영 전 계획은 '취소'로
             끝낸다(작업목록 47-4-3). 계획마다 취소 요청(글에 지운 계획의 바뀔 모습을 함께 적음)과 관계가 '취소 P-<n>'인 '할 일 없음'
             행을 하나씩 더하고, 지운 행은 past_plans 로 옮기고, decisions 의 그 행을 뺀다. plan_round 는 호출마다 한 번 올린다.
             --sentence 는 계획 번호와 「취소」만 적은 문장(「P-9 취소」)이면 그 번호를 --plan 으로 받은 것과 같고, 다른 말이 섞였으면
             아무것도 하지 않고 종료 0 으로 요청 행으로 적으라고 알린다. 받는 것은 보류 세 상태의 요청과, '할 일 없음'이 아닌 지금
             계획이다. 틀린 번호가 하나라도 섞이면 호출 전체를 DROP_REFUSED 로 거절하고 아무것도 쓰지 않으며, 까닭에 대신 고를
             번호를 적는다. 대신 고를 번호에는 고르면 다시 거절되는 계획을 넣지 않고 그 계획의 까닭을 따로 적는다(plan_refusals,
             작업목록 48-1). 홉 수 상한을 바꾸는 계획을 남긴 채 그 때문에 물은 홉 수 계획만 지우는 번호와 바뀐 입력 문서를 반영하는
             계획(changed_plan)도 틀린 번호다. 지운 계획과
             이어진 계획(review_rows, detail 「다시 볼 계획」)도, 계획 없는 요청도, 기록 뒤 바뀐 문서도 없으면 record 와 같은 검사와
             기록까지 마친다. 있으면 계획 기준 확인 값을 비워 apply_block 을 막힘으로 두고, 모델이 그 행만 다시 본 뒤 record 를
             돌린다. 쓰기 전에 검사하므로 다른 어긋남이 있으면 PLAN_FORM 이고 아무것도 쓰지 않는다. 앞 호출이 요청서만 쓰고 끊겼으면
             같은 명령을 다시 불러 마친다. 남은 취소 요청을 다시 쓰고, 그 호출이 지운 보류 요청은 이미 지운 것으로 받는다. 끊긴 호출은
             계획서가 기록한 요청서 해시가 지금 요청서와 다르고 요청서 보기 둘째 줄의 해시가 아직 그 기록과 같을 때로 알아본다(관문 48
             결함 2, 야간 대리 결정 24). 받은 번호가 모두 틀렸는데 계획이 지금 요청서로 기록되지 않았으면(기록 표가 빈 계획서
             포함) 이미 지운 요청의 까닭 글에 계획을 다시 세우라는 글(UNRECORDED_DROP)을 잇는다. detail
             「보류 처리 결과」·「계획 취소 결과」는 멈춘 호출에서도 받은 번호를 모두 담는다
    regen    승인된 재생성 요청(상태 '보류(재생성 승인 필요)'이고 resolutions 마지막 행이 '승인')이 작업 폴더에서 가장 높은 차수 N
             의 요청서에 있는지 알린다. --start 면 요청서 N+1차를 쓴다. 재생성 요청은 applied[] 에 계획 No. '재생성'으로 남기고,
             반영되지 않은 '일반' 요청과 보류 요청은 상태째 ID 그대로 옮긴다. '삭제' 요청과 생성 중 요청은 옮기지 않는다.
             승인된 재생성 요청이 없으면 detail 「보관할 파일」에 작업 폴더 바로 아래의 <이름>-온톨로지-·-이름-대응표-·
             -실행결과-·-멈춤- 파일(덮어쓰기 확인 멈춤의 -멈춤-overwrite- 파일은 뺀다)을 내고, 그 목록이 있으면 「덮어쓰기 확인」이
             참이다(결정 232). 이름은 설계 리포트에서, 없으면 알려진 산출물 파일 이름 형식(NAME_TAILS)에서 읽는다. 진행 상태·출력
             기록·덮어쓰기 확인 파일과 다른 이름의 파일은 뺀다(결정 303). --archive 면 승인된 재생성 요청이 없을 때 「보관할
             파일」을 <작업 폴더>/보관/<날짜>/ 로 옮기고 detail 「보관 폴더」·「옮긴 파일」을 낸다. 보관 폴더에 같은 이름이 있으면
             덮어쓰지 않고 확장자 앞(폴더는 끝)에 -2, -3을 붙인다. 승인된 재생성 요청이 있거나, --start 와 함께 받았거나, 옮기지
             못하면 PLAN_INPUT 이다(결정 312)
    view     JSON 하나의 보기만 다시 그린다

보류 때 입력 묶음은 record 가 기준 설계 리포트 3절 입력 No.와 계획서 base.cq·base.inputs 의 No.를 모아 요청의 hold_inputs 에
남긴 No. 목록이다. 입력 묶음 해시는 No. 차례로 '<No.>\\t<파일 해시 앞 12자 또는 없음>' 줄을 이은 글의 해시 앞 12자이고, No.가
가리키는 파일은 그 명령이 받은 설계 리포트(record 는 기준 설계 리포트, resolve 는 --design-report)의 3절 경로로 찾는다. resolve 의
--extra 파일은 3절 마지막 No. 뒤 번호를 차례로 받아 같은 줄로 센다(이미 센 파일과 같은 파일은 다시 세지 않는다). 계획서
base.cq·base.inputs 는 3절 입력 No. 글자 목록이고 계획 기준 확인 값의 열쇠는 'CQ 문서 No.<n>'·'입력 문서 No.<n>'이다(결정 254).
이번 --note 가 3절과 다른 파일을 가리키게 한 입력(새로 준 3절 밖 문서와 바꿀 입력 대응표로 교체한 3절 No.)은 그 No.와 경로를
base.new_inputs({No.: 경로})에 두고, 파일은 3절보다 new_inputs 로 먼저 찾는다. 새 문서는 3절 마지막 No. 다음부터 빈 번호 없이
번호를 받는다. 보류 때 입력 묶음에 그 No.가 들면 요청 행 hold_new_inputs 에 같은 모양으로 경로를 남긴다(결정 기록 155·156번).
바꿀 입력 해시(hold_change_sha12)는 hold_change_inputs 의 No.만 같은 줄 규칙으로 센 해시이고, '새 문서'는 줄을 만들지 않는다
('새 문서'만 적었으면 빈 글의 해시다. 결정 283 (가)). 스킬 기본 가이드의 글이 바뀐 것은 입력 변경으로 세지 않는다. 그 줄에 record 는
기준 설계 리포트 입력 확인 값 묶음의 해시를 적고, resolve 는 지금 파일과 작업 폴더의 차수마다 적힌 묶음 해시를 넣어 보아 하나라도 보류
때와 같으면 풀지 않는다(작업목록 51-6).
옛 계획서(base 가 경로 목록)와 옛 요청서 행(hold_input_paths 에 경로 목록)은 지금 자리에서 경로로 읽고, base 에 경로와 No.가
섞이면 PLAN_FORM 이다.

모든 명령은 작업 폴더에 옛 형식(Markdown 원본) 수정 요청서(<이름>-온톨로지-수정-요청-<N>차.md 가운데 같은 이름의 .json 이 없는
파일)가 있으면 PLAN_INPUT 으로 멈춘다. 같은 이름의 .json 이 있는 .md 는 보기이고, 사람이 고쳤으면 check 가 PLAN_STALE 로 막는다.
바뀐 파일이 보기뿐이면 view 로 다시 그린 뒤 다시 부른다(결정 350 보충).
add·record·check·resolve·drop 은 가장 높은 검증 분석 결과 차수보다 낮은 차수 요청서의 보류 요청이나 '다음 차수로 미룸' 요청이
다음 차수 요청서로 옮겨지지 않았으면 PLAN_CARRY 로 멈추고 마저 돌릴 carry 명령(경로는 셸 따옴표로 막음)을 detail 「옮길 명령」에
낸다.

종료 코드: 0 기록·통과·옮김(옮길 것이 없어도 0), 1 검사는 끝났고 다음으로 가지 않음, 2 입력 쪽 멈춤, 3 예상 밖 예외, 4 출력 쓰기 실패.

멈춤 코드(--json 의 code, 통과하면 null)
    PLAN_FORM              1  요청서·계획서 JSON 이나 더할 행의 칸·조건이 맞지 않는다(add·record·check·carry·log·regen·view)
    PLAN_CARRY             1  앞 차수 요청서의 보류 요청이 다음 차수 요청서로 옮겨지지 않았다(add·record·check·resolve·drop)
    PLAN_UNRESOLVED        1  답이 없는 '결정 필요' 행이나 '수정 불가' 행, ⑦ 출구 관문을 막는 고르지 않은 지적이 남았다(check)
    PLAN_EMPTY             1  '가능' 행이 없다. carry 가 처음 쓴 다음 차수 계획서처럼 계획 행이 없으면 기록 전이어도 이 코드다(check)
    PLAN_REGENERATE        1  생성부터 다시 하기로 승인한 요청이 있다(check)
    PLAN_STALE             2  기록 뒤 계획서·요청서·두 보기·앞 차수 산출물·CQ 문서·입력 문서가 바뀌었거나 더 높은 차수 검증 분석
                              결과가 있다(check. 가장 높은 차수 검사는 record 도)
    APPLY_OUTPUT_EXISTS    2  다음 차수 설계 리포트나 정의 문서가 이미 있다(check)
    PLAN_INPUT             2  파일을 읽지 못했거나 이름이 형식 밖이거나 옛 형식 수정 요청서가 있다(모든 명령)
    OLD_OUTPUT_REGENERATE  2  읽는 설계 리포트·검증 분석 결과의 스킬 판본이 재생성 경계보다 앞이다(record·check·resolve·log)
    RESOLVE_REFUSED        2  해결 표기를 받을 수 없는 요청이다(resolve)
    DROP_REFUSED           2  삭제 표기를 받을 수 없는 번호다. 보류 요청과 반영 전 계획만 받는다(drop)
    SKILL_UNEXPECTED       3  예상 밖 예외
    SKILL_VERSION_MISMATCH 3  단계 계약 표(references/stage-contract.md)가 스크립트와 맞지 않는다(명령을 읽기 전에 멈춘다)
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
import typing
import unicodedata

import stage_contract as sc
if __name__ == "__main__":
    sc.stop_if_broken(sys.argv[1:])  # check_design_report 가 불러올 때 단계 계약 표를 읽으므로 표가 깨졌으면 그 앞에서 종료 3
import check_design_report as cdr  # 개인정보 패턴(personal_data·PII_PATTERNS·PII_MASK)과 파일 해시(sha12)는 이 모듈 것을 쓴다
import collect_findings as cf      # 표 칸 막기(esc)와 읽기(split_row)
import design_options as opt         # 옵션 변경 요청의 바꿀 내용과 재생성 승인(결정 158)
import design_report_index as dri  # 설계 리포트 문서 정보 표·입력 확인 값 묶음·12절 자리
import input_delta as idl          # 입력 사본 폴더 이름(COPIES). 그 모듈은 이 모듈을 불러오지 않는다
import option_gate as og           # 12절 적용 상태·① 명세에 없는 물음의 닫힌 값(결정 264). 그 모듈은 함수 안에서만 이 모듈을 부른다
import publish_outputs as po       # 같은 파일 판단(same·path_key, 결정 282). 그 모듈은 이 모듈을 불러오지 않는다
import analyze_findings as af      # 검증 분석 결과 문서 정보 표와 3절 지적(read_previous)
import check_design_doc as cdd     # ⑦ 출구 관문을 막을 지적(skill_made_findings, 작업목록 33-13)
import rule_catalog as rc          # 스킬 판본과 재생성 경계
import progress as pg              # 다음 경계 멈춤 요청 파일 지우기(record). check_design_report 가 먼저 불러 둔다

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

CQ_NUMBER_SOURCE = "CQ 변경(CQ 번호)"     # CQ 번호마다 낸 명세 비교 요청의 출처(결정 298)
CQ_DOC_SOURCE = "CQ 변경(CQ 문서)"        # 검증만 모드가 CQ 문서 하나로 낸 요청의 출처
INPUT_SOURCE = "입력 변경"                # 계획서 no_change 가 받는 요청의 출처(결정 329)
CHANGED_INPUT = {CQ_NUMBER_SOURCE: "CQ 문서", CQ_DOC_SOURCE: "CQ 문서", INPUT_SOURCE: "입력 문서"}   # 바뀐 문서가 낳은 요청의 출처 → 그 문서
SOURCES = ("사람 요청", CQ_NUMBER_SOURCE, CQ_DOC_SOURCE, INPUT_SOURCE, "옵션 변경", "멈춤 답", "멈춤 질문", "사전 지시")
FINDING_SOURCE = re.compile(r"검증 분석 결과 [1-9]\d*차 (Error|Warning)-[1-9]\d*\([A-Z]{3}-\d{2}\)")
FINDING_PARTS = re.compile(r"검증 분석 결과 ([1-9]\d*)차 ((?:Error|Warning)-[1-9]\d*)\(([A-Z]{3}-\d{2})\)")    # 차수, 지적 번호, 규칙
# --apply 시작 검사가 막는 까닭 글. check 의 message_ko, 계획서 apply_block.message_ko, 실행 결과 stop_reason.message_ko 에 같은
# 글이 들어가고 앱은 일괄 처리 단추를 누르기 전에 이 글을 보이므로, 지금 무엇이 막혔는지와 무엇을 하면 되는지를 현재형 업무 말로
# 적고 dialog-output.md 1장 대응표의 내부 용어와 명령을 넣지 않는다(작업목록 33-22). 「'결정 필요' 계획」은 계획서 보기의 수정 가능
# 여부 값이다. ⑦ 출구 관문(D-정의문서)을 막는 고르지 않은 지적은 작업목록 33-13(사용자 답 2026-12-11 「가」)이다
START_BLOCK = {
    "not_planned": "이번 차수에는 아직 세운 수정 계획이 없어 계획대로 고칠 것이 없다. 고칠 것을 요청하면 계획을 세운다",
    "not_recorded": "수정 계획이 기록되지 않아 계획대로 고칠 수 없다. 고칠 것을 다시 요청해 계획을 세운다",
    "changed": ("계획을 세운 뒤 수정 계획서·수정 요청서·앞 차수 문서·CQ 문서·입력 문서가 바뀌어 계획대로 고칠 수 없다. "
                "고칠 것을 다시 요청해 계획을 새로 세운다"),
    "views": ("사람이 읽는 수정 요청서나 수정 계획서 보기가 원본과 달라 계획대로 고칠 수 없다. 보기를 원본에서 다시 그린다. "
              "바꿀 것은 고칠 것으로 요청한다"),
    "output_exists": ("다음 차수 설계 리포트나 정의 문서가 이미 있어 계획대로 고칠 수 없다. 그 파일을 작업 폴더 안 보관 폴더로 옮긴 뒤 "
                      "계획대로 고치기를 다시 요청한다"),
    "form": "수정 계획서의 형식이 맞지 않아 계획대로 고칠 수 없다. 고칠 것을 다시 요청해 계획을 세운다",
    "regenerate": "생성부터 다시 하기로 승인한 요청이 있어 계획대로 고칠 수 없다. 같은 작업 폴더에서 생성부터 다시 한다",
    "undecided": ("답하지 않은 '결정 필요' 계획이나 '수정 불가' 계획이 남아 계획대로 고칠 수 없다. "
                  "결정할 것에 답하거나 그 요청을 거둔다"),
    "unpicked": ("⑦ 정의 문서 쓰기의 단계 끝 검사를 막는 고르지 않은 지적이 남아 계획대로 고칠 수 없다. "
                 "그 지적을 골라 고칠 요청으로 준다"),
    "both": ("답하지 않은 '결정 필요' 계획이나 '수정 불가' 계획과 ⑦ 정의 문서 쓰기의 단계 끝 검사를 막는 고르지 않은 지적이 남아 "
             "계획대로 고칠 수 없다. 결정할 것에 답하거나 그 요청을 거두고, 그 지적을 골라 고칠 요청으로 준다"),
    "empty": "계획대로 고칠 수 있는 계획이 없다. 고칠 것을 요청해 계획을 세운다",
}
# 사람에게 보이는 까닭 글에는 명령을 넣지 않고 부를 명령은 「명령」 칸에 따로 둔다(작업목록 33-20, 사용자 결정 2026-12-14)
UNPICKED_WHY = ("받는 쪽이 고르지 않은 지적이라 고치지 않고 다음 차수 정의 문서에 남는다. 그래서 계획대로 고치기가 ⑦ 정의 문서 쓰기의 "
                "단계 끝 검사에서 반드시 멈춘다. 이 지적을 골라 고칠 요청으로 준다")
UNPICKED_COMMAND = "--note --answers <고르기 데이터>"
UNPICKED_HINT = (". '지적' 칸이 있는 막는 행은 고르지 않은 지적이다. 결과 보고의 계획대로 고치기 시작 가능 여부와 실행 결과 next[] label 에 "
                 "「고르지 않은 지적 <지적>(<규칙>)이 있어 계획대로 고치기가 ⑦ 단계 끝 검사에서 멈춘다. 그 지적을 골라 고칠 요청으로 준다」를 "
                 "명령 없이 적고, 막는 행의 '명령'은 next[] command 와 결과 보고 명령 묶음에만 적으며 next[]에 'apply'를 두지 않는다")


UNPICKED_TODO = "고르지 않은 지적 %s이 있어 계획대로 고치기가 ⑦ 단계 끝 검사에서 멈춘다. 그 지적을 골라 고칠 요청으로 준다."


def unpicked_hint(blocking):
    return UNPICKED_HINT if any("지적" in b for b in blocking) else ""


# 출처 '멈춤 질문'은 옛 판(작업목록 47-3 앞)이 생성 중 「질문」을 요청 행으로 적던 값이다. 지금 판은 질문을 요청서 questions[] 에
# 질문 행으로 적고(QUESTION_ROW), 이 출처의 요청 행은 옛 요청서에서 읽기만 한다. add 는 새로 받지 않는다
HUMAN, QUESTION = "사람 요청", "멈춤 질문"
GEN_SOURCES = ("멈춤 답", "멈춤 질문", "사전 지시")
NORMAL, DROPPED = "일반", "삭제"
NEED_DOC, NEED_OK, NEED_REGEN = "보류(문서 보강 필요)", "보류(어긋남 승인 필요)", "보류(재생성 승인 필요)"
# 승인 필요 두 보류 요청의 물음 칸 ask 선택지 이름(결정 276). 「직접 입력」은 두지 않는다. '가'는 --accept, '나'는 --reject
ASK_CHOICES = {NEED_OK: ("해결 제안대로 다시 계획", "앞 계획을 그대로 둠"), NEED_REGEN: ("생성부터 다시 함", "다시 하지 않음")}
HOLDS = (NEED_DOC, NEED_OK, NEED_REGEN)
STATUSES = (NORMAL,) + HOLDS + (DROPPED,)
ACCEPTED, REJECTED, INPUT_CHANGED = "승인", "거절", "입력 바뀜"
# 실행 결과 hold_results[].result 값(작업목록 47-4, 47-4-2). 「승인」은 '보류(재생성 승인 필요)'를 승인해 상태가 그대로인 번호다
RESOLVED, APPROVED_RESULT, DROPPED_RESULT, UNDONE = "풀림", "승인", "지움", "못 풂"
HOLD_RESULTS = "보류 처리 결과"                              # resolve·drop detail 칸. 실행 결과 hold_results[] 에 그대로 옮긴다
# 실행 결과 plan_results[].result 값과 그 detail 칸(작업목록 47-4-3)
PLAN_CANCELLED, PLAN_UNDONE, PLAN_RESULTS = "취소", "못 지움", "계획 취소 결과"
GEN_ONLY = ("shown", "chosen", "before", "after", "chained", "decided_by", "applied_state")
APPLIED_STATES = og.APPLIED_STATES
DECIDED_BY = re.compile(r"(사람 수정|사람|추천\(사람 확인 없음\)) · (답 파일|사전 지시|일괄)")
FEASIBLE, DECIDE, CANNOT, NOTHING, DEFER = "가능", "결정 필요", "수정 불가", "할 일 없음", "다음 차수로 미룸"
FEASIBILITY = (FEASIBLE, DECIDE, CANNOT, NOTHING, DEFER)
NATURES = ("설계 변경", "정비", "입력 변경", "답에 따라", "해당 없음")
# 수정 가능 여부마다 받는 수정 성격. '다음 차수로 미룸'은 07 13.6절 칸 표가 정하지 않아 답 전 값 '답에 따라'만 뺀다
NATURE_OF = {FEASIBLE: ("설계 변경", "정비", "입력 변경"), DECIDE: ("답에 따라",), CANNOT: ("해당 없음",),
             NOTHING: ("해당 없음",), DEFER: ("설계 변경", "정비", "입력 변경", "해당 없음")}
INPUT_NATURE = "입력 변경"   # 바뀐 입력 문서를 설계 리포트에 옮기는 계획의 성격. 설계 옵션 변경이 2절 행을 고치는 계획도 이 성격이다
INPUT_PLACE = re.compile(r"No\.\s*([1-9]\d*)(?:\s*~\s*([1-9]\d*))?")   # 설계 리포트 자리 칸 '3절 입력 No.1'·'No.1~3'의 입력 No.
BLOCKING = (DECIDE, CANNOT)
REFLECTED, CANCELLED = "반영", "취소"
ENDED = ("대체", CANCELLED, "다시 계획", REFLECTED)
REGEN_PLAN_NO = "재생성"
PLAN_NO = re.compile(r"P-([1-9]\d*)")
RELATION = re.compile(r"새로|(이어 고침|대체|취소) (P-[1-9]\d*)")
CONFLICT = re.compile(r"없음|(P-[1-9]\d*): [\s\S]*\S[\s\S]*")
ANSWER = re.compile(r"해당 없음|「[\s\S]*」")
APPLY_MARK = re.compile(r"--apply ([1-9]\d*)차")
APPLY_BLOCK = "apply_block"     # 계획서 JSON 의 --apply 시작 검사 판정 칸. 스크립트만 쓰고 계획 기준 확인 값에 세지 않는다(작업목록 33-20-1)
DATE =re.compile(r"\d{4}-\d{2}-\d{2}")
HEX12 = re.compile(r"[0-9a-f]{12}")
# 해결 표기가 실행 폴더 밖이어도 받는 스킬 폴더 둘(이 스킬과 기본 서식 가이드가 있는 형제 스킬, 결정 302)
_SKILL_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
SKILL_ROOTS = (_SKILL_DIR, os.path.realpath(os.path.join(os.path.dirname(_SKILL_DIR), "graphio-ontology-converter")))
HASH_KEYS = ("basis_sha12", "hold_input_sha12", "hold_change_sha12", "input_sha12", "cq_sha12")  # 개인정보 패턴을 보지 않는 해시 칸(16진 글자가 전화번호처럼 읽힌다)

OWN_NAME = re.compile(r"(.+)-온톨로지-수정-(요청|계획)-([1-9]\d*)차\.json")
REPORT_NAME = re.compile(r"(.+)-온톨로지-설계-리포트(?:-[1-9]\d*차)?\.md")
# 덮어쓰기 확인을 승인하면 <작업 폴더>/보관/<날짜>/ 로 옮길 산출물의 이름 머리(<이름> 뒤). 덮어쓰기 확인 멈춤 질문 파일과 그 답
# 파일은 옮기지 않는다. 진행 상태 파일(<이름>-진행.json)과 출력 기록 파일(<이름>-출력-기록.json)은 이 머리로 시작하지 않는다(결정 232)
ARCHIVE_HEADS = ("-온톨로지-", "-이름-대응표-", "-실행결과-", "-멈춤-", "-입력대응-", "-되짚기-",
                 "-역할-다시가림-")   # 결정 232·272·293
OVERWRITE_HEAD = "-멈춤-overwrite-"
SAME_NAME = "같은 이름이 이미 있으면 덮어쓰지 않고 확장자 앞에 -2, -3을 붙인다"   # 사람이나 모델에게 보관/<날짜>/ 로 옮기라는 안내에 붙이는 문장(결정 312)
_STOPS = "|".join(re.escape(m) for m in cdr.STOP_MARKS if m != "overwrite")
# 산출물 파일 이름의 <이름> 뒤 꼬리와 보관 여부(결정 303). 꼬리는 근거 상수에서 만든다. 남기는 것은 덮어쓰기 확인, 진행 상태,
# 출력 기록 파일이다
NAME_TAILS = (
    (re.compile(r"-%s(?:-[1-9]\d*차)?(?:-r[1-9]\d*|-외부수정)?\.(?:md|json)" % po.DOC_PARTS), True),   # 산출 문서, 회차 사본, 요청서·계획서와 보기
    (re.compile(r"-(?:이름-대응표|실행결과)-[1-9]\d*차\.json"), True),                                 # 결정 232, run-result-format.md
    (re.compile(r"-멈춤-(?:%s)-\d+(?:-답)?\.json" % _STOPS), True),                                    # cdr.STOP_NAME·STOP_MARKS
    (re.compile(r"-입력대응-(?:%s)-\d+\.json" % _STOPS), True),                                        # cdr.INPUT_MAP
    (re.compile(r"-되짚기-(?:%s)-\d+\.json" % _STOPS), True),                                          # design-report-review.md
    (re.compile(r"-역할-다시가림-s6-\d+\.json"), True),                                                 # 결정 293
    (re.compile(r"%s\d+(?:-답)?\.json" % re.escape(OVERWRITE_HEAD)), False),                          # 덮어쓰기 확인 멈춤과 답
    (re.compile(re.escape(po.PROGRESS_SUFFIX)), False),                                                 # cdr.PROGRESS_FILE
    (re.compile(re.escape(po.RECORD_SUFFIX)), False),                                                   # 출력 기록
)


def owner_name(filename):
    """파일 이름 하나의 주인 이름과 보관 여부(결정 303). '-' 자리마다 잘라 뒤쪽이 NAME_TAILS 의 꼬리와 통째로 맞을 때의 앞쪽이고,
    여럿이면 가장 긴 것이다. 맞는 꼬리가 없으면 (None, None)이다."""
    text = nfc(filename)
    for i in range(len(text) - 1, 0, -1):
        if text[i] != "-":
            continue
        for tail, keep in NAME_TAILS:
            if tail.fullmatch(text[i:]):
                return text[:i], keep
    return None, None
OLD_NAME = re.compile(r".+-온톨로지-수정-요청-[1-9]\d*차\.md")
PARTS = {"설계 리포트": ("설계-리포트", ".md"), "정의 문서": ("정의", ".md"), "검증 분석 결과": ("검증-분석-결과", ".md"),
         "수정 요청서": ("수정-요청", ".json"), "수정 계획서": ("수정-계획", ".json")}
NO_ROUND = ("설계 리포트", "정의 문서", "검증 분석 결과")  # 1차 파일 이름에 차수를 붙이지 않는 산출물

LOG_SECTION = "12"
LOG_COLUMNS = ("No.", "멈춤", "대상", "선택지", "기본값", "근거", "고른 값", "앞 값", "뒤 값", "연쇄 대상", "원문", "정한 쪽", "적용 상태")
VIEW_ONLY = "보기는 JSON에서 그린 읽기 전용 문서다. 바꿀 것은 '--note'로 요청한다"


class Stop(Exception):
    """멈춤 하나. code 는 멈춤 코드이고 종료 코드는 EXIT_OF 가 정한다. reason 은 보류 처리 결과의 까닭 칸에 적을 업무 말이고, message 에
    옵션 이름이 들 때만 따로 준다(작업목록 47-5-6)."""

    wrong = None    # 틀린 번호가 섞여 호출 전체를 거절했으면 {틀린 번호: 까닭}(refuse_wrong)

    def __init__(self, code, message, hint=None, detail=None, reason=None):
        super().__init__(message)
        self.code, self.message, self.hint, self.detail, self.reason = code, message, hint, detail or {}, reason or message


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


def canonical_sha12(doc, skip=("basis_sha12", APPLY_BLOCK)):
    """키를 정렬한 JSON 글의 해시 앞 12자. 해시 칸 자신과 시작 검사 판정 칸은 빼고 센다."""
    body = {k: v for k, v in doc.items() if k not in skip}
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
    """두 경로가 같은 파일인가. 출력 복사와 같은 규칙이다(publish_outputs.same, 결정 260·282)."""
    return po.same(a, b)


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
    """작업 폴더 하나에서 <이름>-온톨로지-... 이름 규칙을 따르는 산출물을 차수별로 찾는다. 1차 산출물은 차수 없는 이름이고,
    `-1차` 이름은 차수 없는 이름이 없을 때만 받는다(결정 340)."""

    def __init__(self, path, name):
        self.path, self.name = os.path.abspath(path), nfc(name)
        self.found = {kind: {} for kind in PARTS}
        for raw in listing(self.path):
            text = nfc(raw)
            for kind, (part, ext) in PARTS.items():
                m = re.fullmatch(r"%s-온톨로지-%s(?:-([1-9]\d*)차)?%s" % (re.escape(self.name), part, re.escape(ext)), text)
                if m and m.group(1):
                    self.found[kind].setdefault(int(m.group(1)), os.path.join(self.path, raw))
                elif m and kind in NO_ROUND:      # 1차는 차수 없는 이름이다. '-1차' 이름이 함께 있어도 이것을 쓴다(결정 239·340)
                    self.found[kind][1] = os.path.join(self.path, raw)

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


def carried_rows(rows, deferred, links=()):
    """옮길 요청. 생성 중 요청이 아닌 보류 요청과, '일반'이면서 미룸 요청인 요청이다. links(cancel_links)를 주면 지운 계획의 요청이
    옮겨질 때 그 계획을 지운 취소 요청도 옮긴다. 원래 요청만 옮기면 무엇을 지웠는지가 남지 않아 지운 부분이 다음 차수에서 다시
    계획되기 때문이다(작업목록 47-4-3)."""
    moving = {r.get("id") for r in rows if not is_generation(r)
              and (r.get("status") in HOLDS or (r.get("status") == NORMAL and r.get("id") in deferred))}
    cancels = {i for asked, by in links if asked & moving for i in by}
    return [r for r in rows if r.get("id") in moving
            or (r.get("id") in cancels and r.get("status") == NORMAL and not is_generation(r))]


def plan_links(plan):
    """계획서에서 '취소'로 끝난 계획마다 (그 계획이 맡은 요청 ID, 그 계획을 지운 취소 요청 ID). 취소 요청은 끝낸 계획 No.의 행이 맡은
    요청이고, 그 행이 다시 계획되어 지난 계획에 있어도 찾는다."""
    rows = [p for key in ("past_plans", "plans") for p in plan.get(key) or [] if isinstance(p, dict) and p.get("ended") != REFLECTED]
    held = {p.get("plan_no"): set(p.get("request_ids") or []) for p in rows}
    return [(set(p.get("request_ids") or []), held[p.get("ended_by")]) for p in rows
            if p.get("ended") == CANCELLED and p.get("ended_by") in held]


def cancel_links(folder, k):
    """k차까지의 계획서 plan_links 를 모은 것. 요청 ID 는 차수를 넘어 그대로라, 앞 차수에서 지우고 옮겨 온 요청도 함께 본다."""
    return [link for n in folder.editions("수정 계획서") if n <= k
            for link in plan_links(load_json(folder.get("수정 계획서", n), "수정 계획서를"))]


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
                   hint="옛 형식 요청서를 '<작업 폴더>/보관/<날짜>/'로 옮긴 뒤 남은 요청을 '--note'로 다시 적게 안내한다. %s" % SAME_NAME,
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
DECIDED = pattern("'<사람|사람 수정|추천(사람 확인 없음)> · <답 파일|사전 지시|일괄>'", DECIDED_BY)
PLAN_NUMBER = pattern("P-<n>", PLAN_NO)
PLAN_NUMBERS = Field("P-<n> 글의 목록", lambda v: isinstance(v, list) and all(isinstance(x, str) and PLAN_NO.fullmatch(x) for x in v),
                     echo=True)
PATHS = Field("빈칸이 아닌 경로 글의 목록(빈 목록 아님)", lambda v: isinstance(v, list) and v and all(is_text(x) for x in v))
SOME_LIST = Field("빈 목록이 아닌 목록", lambda v: isinstance(v, list) and len(v) > 0)

REQUEST_DOC = {"kind": one_of(("수정 요청서",)), "created": DATE_FIELD, "edition": POSITIVE, "skill_version": VERSION,
               "analysis": TEXT.or_null(), "plan": TEXT.or_null(), "basis_sha12": OBJECT, "requests": LIST, "questions": LIST,
               "applied": LIST}
REQUEST_DOC_OPTIONAL = ("questions",)   # 옛 판(47-3 앞)이 쓴 요청서는 이 칸이 없다
# 생성 중 멈춤 「질문」의 질문 행(작업목록 47-3, 사용자 답 2026-12-15 「나. 같은 요청서 안에 질문 목록을 따로 둠」). 번호는 요청 ID 와
# 같은 번호 줄에서 매기고, 물음은 사람이 쓴 글 그대로 「」 안에 둔다. 질문은 설계를 바꾸지 않아 상태·적용·계획이 없다
QUESTION_ROW = {"id": POSITIVE, "basis": POSITIVE, "stop": OBJECT, "question": TEXT, "reply": TEXT}
NO_TEXT = re.compile(r"[1-9]\d*")   # 설계 리포트 3절 입력 No. 글자(결정 254)
NOS = Field("설계 리포트 3절 입력 No. 글자의 목록(빈 목록 아님)",
            lambda v: isinstance(v, list) and v and all(isinstance(x, str) and NO_TEXT.fullmatch(x) for x in v), echo=True)
NEW_DOC = "새 문서"   # 바꿀 입력 칸에서 3절에 없는 문서를 더해야 풀리는 보류를 뜻하는 글자(결정 283 (가))
CHANGE_INPUTS = Field("설계 리포트 3절 입력 No. 글자나 '%s'를 겹치지 않게 적은 목록(빈 목록 아님)" % NEW_DOC,
                      lambda v: isinstance(v, list) and v and len(set(map(str, v))) == len(v)
                      and all(isinstance(x, str) and (NO_TEXT.fullmatch(x) or x == NEW_DOC) for x in v), echo=True)
NEW_INPUTS = Field("입력 No. 글자를 열쇠로, 빈칸이 아닌 경로 글을 값으로 하는 객체",
                   lambda v: isinstance(v, dict) and all(isinstance(k, str) and NO_TEXT.fullmatch(k) and is_text(p)
                                                         for k, p in v.items()), echo=True)
REQUEST_ROW = {"id": POSITIVE, "source": SOURCE, "basis": POSITIVE, "target_key": TEXT, "change": TEXT, "reason": TEXT,
               "status": one_of(STATUSES), "hold_reason": TEXT.or_null(), "hold_inputs": NOS.or_null(),
               "hold_new_inputs": NEW_INPUTS.or_null(), "hold_input_paths": PATHS.or_null(), "hold_input_sha12": HEX.or_null(),
               "hold_change_inputs": CHANGE_INPUTS.or_null(), "hold_change_sha12": HEX.or_null(), "proposal": TEXT.or_null(), "dropped": OBJECT.or_null(), "resolutions": LIST, "stop": OBJECT.or_null(),
               "shown": OBJECT.or_null(), "chosen": TEXT.or_null(), "before": TEXT.or_null(), "after": TEXT.or_null(),
               "chained": TEXT.or_null(), "decided_by": DECIDED.or_null(), "applied_state": one_of(APPLIED_STATES).or_null(),
               "reply": TEXT.or_null(), "ask": OBJECT.or_null(), "cq_sha12": HEX.or_null()}
# 빠져도 되는 요청 칸. ask 는 승인 필요 보류 요청의 물음 칸이라 다른 요청은 적지 않아도 된다(결정 276). 보류 때 입력 묶음은
# hold_inputs(입력 No.)나 옛 요청서의 hold_input_paths(경로) 가운데 하나만 둔다(결정 254). 바꿀 입력 두 칸이 없는 행은 결정 283 (가)
# 전에 기록한 보류다
REQUEST_ROW_OPTIONAL = ("ask", "hold_inputs", "hold_input_paths", "hold_new_inputs", "hold_change_inputs", "hold_change_sha12",
                        "cq_sha12", "reply")    # reply 는 옛 판(47-3 앞) 요청 행에만 있다
CHANGE_KEYS = ("hold_change_inputs", "hold_change_sha12")
CHANGE_LATE = "바꿀 입력은 보류를 처음 기록할 때 함께 적는다. 이미 기록된 보류 요청이면 '--note --drop <ID>'로 지운 뒤 다시 요청한다"
HOLD_KEYS = ("hold_inputs", "hold_input_paths")
# record·drop 이 채우거나 옛 형식 행에만 남는 칸. add 는 이 칸을 적은 행을 막는다(결정 301)
SCRIPT_OWNED = ("hold_inputs", "hold_input_paths", "hold_new_inputs", "hold_input_sha12", "hold_change_sha12", "dropped",
                "cq_sha12")
RESOLUTION = {"decision": one_of((ACCEPTED, REJECTED, INPUT_CHANGED)), "at": DATE_FIELD, "plan_round": NATURAL.or_null(),
              "reason": TEXT.or_null(), "input_sha12": HEX.or_null(), "hold_reason": TEXT.or_null(), "proposal": TEXT.or_null(),
              "plan_nos": PLAN_NUMBERS}
DROP_RECORD = {"at": DATE_FIELD, "plan_round": NATURAL.or_null(), "hold_reason": TEXT.or_null(), "proposal": TEXT.or_null()}
GEN_MARKS = ("s1", "s3", "s4", "s5", "s6")   # 사람에게 묻는 생성 중 멈춤. 요청 행과 질문 행의 stop.stop 은 이 가운데 하나다
STOP_RECORD = {"stop": one_of(GEN_MARKS), "seq": POSITIVE, "label": TEXT}
# ①·③~⑤ 멈춤 요청의 stop.label 닫힌 값(결정 150·201). ③~⑤ 는 s6 과 함께 12절 첫째 몫에 그린다
STAGE_LABELS = {"s1": (og.UNLISTED_STOP,), "s3": ("원천 확인(③)",), "s4": ("원천 확인(④)",),
                "s5": ("원천 확인(⑤)", "홉 수 상한(⑤)")}
DRAWN_STOPS = ("s3", "s4", "s5", "s6")
SIX_LABEL, SIX_ROUND, BATCH_TAIL = "설계안 확인", re.compile(r"⑥\([1-9]\d*차\)"), "일괄"   # s6 멈춤 이름과 일괄 승인(결정 205)
SHOWN = {"options": TEXT, "default": TEXT, "grounds": TEXT}
REST_GROUNDS, REST_DECIDED = "남은 항목 추천대로", "추천(사람 확인 없음) · "   # 결정 311 (나). add 가 새 생성 중 요청에 건다
# 사전 지시가 추천 대신 설계를 바꾸지 않는 값으로 정한 항목의 보인 근거(작업목록 33-19, 사용자 확인 2026-12-14 「가」)
NOT_SINGLE_GROUNDS = "추천이 하나로 정해지지 않아 설계를 바꾸지 않음"
APPLIED = {"id": POSITIVE, "applied_edition": POSITIVE, "plan_edition": POSITIVE,
           "plan_no": Field("P-<n> 또는 '재생성'", lambda v: v == REGEN_PLAN_NO or (isinstance(v, str) and PLAN_NO.fullmatch(v)),
                            echo=True)}
PLAN_DOC = {"kind": one_of(("수정 계획서",)), "created": DATE_FIELD, "edition": POSITIVE, "skill_version": VERSION,
            "request_file": TEXT, "base": OBJECT, "plan_round": NATURAL, "basis_sha12": OBJECT, "plans": LIST,
            "no_change": LIST, "decisions": LIST, "past_plans": LIST,
            APPLY_BLOCK: Field("null 또는 {code, message_ko, rows} 객체",
                               lambda v: isinstance(v, dict) and set(v) == {"code", "message_ko", "rows"} and is_text(v["code"])
                               and is_text(v["message_ko"]) and isinstance(v["rows"], list), null=True)}
PLAN_DOC_OPTIONAL = (APPLY_BLOCK,)    # 모델이 쓴 계획서와 옛 계획서는 이 칸이 없다
BASE ={"design_report": TEXT, "definition": TEXT, "analysis": TEXT, "cq": SOME_TEXTS, "inputs": TEXTS, "new_inputs": NEW_INPUTS}
BASE_OPTIONAL = ("new_inputs",)   # 새로 준 3절 밖 문서가 없는 계획서와 옛 계획서는 이 칸이 없어도 된다(결정 기록 155번)
PLAN_ROW = {"plan_no": PLAN_NUMBER, "request_ids": IDS, "feasibility": one_of(FEASIBILITY), "nature": one_of(NATURES),
            "report_places": TEXT, "definition_places": TEXT, "after": TEXT,
            "conflict": pattern("'없음' 또는 'P-<n>: <어긋나는 점>'", CONFLICT, echo=False),
            "relation": pattern("'새로' · '이어 고침 P-<n>' · '대체 P-<n>' · '취소 P-<n>' 가운데 하나", RELATION),
            "answer": pattern("'해당 없음' 또는 「<사람 답 그대로>」", ANSWER, echo=False), "grounds": STRING,
            "rename": OBJECT.or_null(), "chained": TEXT.or_null(), "hop_pick": OBJECT.or_null()}
PLAN_ROW_OPTIONAL = ("rename", "chained", "hop_pick")
RENAME = {"before": TEXT, "after": TEXT}
# 홉 수 「결정할 것」 답을 반영한 계획 행의 칸(결정 285). chosen 은 선택지 이름 그대로이고, hops 가 맞는지는 hop_decision_faults 가 본다
HOP_PICK = {"target": TEXT, "chosen": one_of(og.HOP_PICK_ANSWERS), "hops": NATURAL}
NO_CHANGE = {"request_id": POSITIVE, "note": TEXT}
# 고르는 물음 한 짜임(결정 276). 멈춤 질문 파일 upper[] 행과 같은 칸 이름이고 기본값·받는 값·근거 위치는 두지 않는다
ASK = {"question": TEXT, "why": TEXT, "glossary": SOME_LIST, "choices": SOME_LIST, "recommend": SOME_LIST, "recommend_reason": TEXT}
ASK_ROWS = {"glossary": {"term": TEXT, "meaning": TEXT},
            "choices": {"id": TEXT, "label": TEXT, "effect": TEXT, "reason": TEXT, "pros": TEXT, "risks": TEXT},
            "recommend": {"when": STRING, "choice_id": TEXT}}
ASK_ROW_OPTIONAL = {"recommend": ("when",)}
DECISION = dict(ASK, plan_no=PLAN_NUMBER, target=TEXT)
# target 은 ①을 거치지 않는 차수의 홉 수 물음 '홉 수:<CQ 번호>'(결정 기록 154번 (2))와 확인할 문제가 있는 사람 관계 요청의 승인 물음
# '사람 관계:<관계 이름>'(설계 문서 19 15.4.2절)만 적는다. 다른 결정 행은 두지 않는다
DECISION_OPTIONAL = ("target",)
HOP_DECISION = "홉 수 조건 차이"     # 그 행의 선택지는 ① 홉 수 항목과 같은 og.FIXED_CHOICES 행이다
TARGET_KINDS = {og.HOP_HEAD: HOP_DECISION, "사람 관계": "사람 관계 확인"}   # target 머리말 → og.FIXED_CHOICES 종류
PAST = {"plan_no": PLAN_NUMBER, "request_ids": IDS, "feasibility": one_of(FEASIBILITY), "after": TEXT,
        "ended": one_of(ENDED), "ended_by": TEXT}


FAULT_LABELS = {"계획_No": "계획 No."}  # 어긋남 행 덧붙임 칸 이름. 그 밖은 밑줄을 빈칸으로 바꾼 이름이다


def drawn_request(row):
    """12절 첫째 몫에 그리는 생성 중 요청인가. ③~⑥ 요청과, 대상이 명세에 없는 물음 열쇠(cdr.unlisted_target)나 홉 수 열쇠
    (cdr.hop_target)인 ① 요청이다(결정 192·264·275)."""
    stop = row.get("stop") if isinstance(row.get("stop"), dict) else {}
    return stop.get("stop") in DRAWN_STOPS or (stop.get("stop") == "s1" and (cdr.unlisted_target(row.get("target_key"))
                                                                              or cdr.hop_target(row.get("target_key"))))


def six_label_faults(row, stop, batch, where, faults):
    """s6 요청의 멈춤 이름(결정 243·269). '⑥(<N>차)'는 정한 쪽이 '사람 수정'인 요청(일괄 승인 아님)의 이름이고 <N>은 그
    요청의 기준 차수다. 그 요청은 '⑥(<N>차)'만, 그 밖의 s6 요청(일괄 승인 포함)은 '설계안 확인'만 받는다. 짝은 관문 2와 같은
    og.six_round_label 이 정한다(결정 288)."""
    label = str(stop.get("label"))
    human_edit = og.six_round_label(row.get("decided_by"))
    if human_edit:
        want = "⑥(%s차)" % row.get("basis")
        if label != want:
            faults.append(fault(join(where, "stop.label"), "정한 쪽이 '사람 수정'인 s6 요청의 멈춤 이름은 '⑥(<N>차)'이고 <N>은 이 "
                                "요청의 기준 차수다", 적힌_값=label, 맞아야_할_값=want))
    elif label != SIX_LABEL:
        faults.append(fault(join(where, "stop.label"), "정한 쪽이 '%s'로 끝나는 s6 요청(⑥ 일괄 승인)의 멈춤 이름은 '%s'이다"
                            % (BATCH_TAIL, SIX_LABEL) if batch else
                            "s6 요청의 멈춤 이름 '⑥(<n>차)'는 정한 쪽이 '사람 수정'인 요청에만 쓴다. 이 요청의 멈춤 이름은 '%s'이다"
                            % SIX_LABEL if SIX_ROUND.fullmatch(label) else
                            "s6 요청의 멈춤 이름은 '%s'이고, 정한 쪽이 '사람 수정'이면 '⑥(<N>차)'다" % SIX_LABEL))


def hop_request_faults(row, stop, where, faults):
    """대상이 ① 홉 수 열쇠인 생성 중 요청(결정 275). 멈춤은 s1, 대상은 '홉 수:<CQ 번호>' 글자 그대로, 고른 값은
    og.HOP_PICK_ANSWERS 셋 가운데 하나를 선택지 이름 그대로 적어야 한다. 출처 '멈춤 질문'은 고른 값이 없다."""
    if stop.get("stop") != "s1":
        faults.append(fault(join(where, "stop.stop"), "홉 수 요청(대상 '홉 수:…')의 멈춤은 s1(①)이다", 적힌_값=stop.get("stop")))
    if not cdr.hop_exact(str(row.get("target_key"))):
        faults.append(fault(join(where, "target_key"), "대상은 '홉 수:<CQ 번호>'로 적는다", 적힌_값=row.get("target_key")))
    if row.get("source") != QUESTION and row.get("chosen") not in og.HOP_PICK_ANSWERS:
        faults.append(fault(join(where, "chosen"), "① 홉 수 요청의 고른 값은 %s 가운데 하나를 선택지 이름 그대로 적는다(기호 "
                            "'가'~'다'가 아님)" % "·".join("'%s'" % v for v in og.HOP_PICK_ANSWERS), 적힌_값=row.get("chosen")))


def unlisted_request_faults(row, stop, where, faults):
    """대상이 명세에 없는 물음 열쇠인 생성 중 요청(결정 264). 멈춤은 s1, 대상은 '물음:<CQ 문서 파일 이름> <줄 번호>줄' 글자
    그대로, 고른 값은 og.UNLISTED_ANSWERS 넷 가운데 하나를 선택지 이름 그대로 적어야 한다. 출처 '멈춤 질문'은 고른 값이 없다."""
    if stop.get("stop") != "s1":
        faults.append(fault(join(where, "stop.stop"), "명세에 없는 물음 요청(대상 '물음:…')의 멈춤은 s1(①)이다",
                            적힌_값=stop.get("stop")))
    if not cdr.UNLISTED_EXACT.match(str(row.get("target_key"))):
        faults.append(fault(join(where, "target_key"), "대상은 '물음:<CQ 문서 파일 이름> <줄 번호>줄'로 적는다",
                            적힌_값=row.get("target_key")))
    if row.get("source") != QUESTION and row.get("chosen") not in og.UNLISTED_ANSWERS:
        faults.append(fault(join(where, "chosen"), "① 명세에 없는 물음 요청의 고른 값은 %s 가운데 하나를 선택지 이름 그대로 "
                            "적는다(기호 '가'~'라'가 아님)" % "·".join("'%s'" % v for v in og.UNLISTED_ANSWERS),
                            적힌_값=row.get("chosen")))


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


def regen_rejected(row):
    """재생성 승인을 거절해 '일반'으로 풀린 원천 참고 범위 3·4 옵션 변경 요청인가(결정 273). 값을 바꾸지 않는 요청이다."""
    marks = row.get("resolutions") or []
    parsed = opt.parse_change(row.get("change")) if row.get("source") == opt.OPTION_SOURCE else None
    return (parsed is not None and opt.needs_regen(*parsed) and row.get("status") == NORMAL and bool(marks)
            and isinstance(marks[-1], dict) and marks[-1].get("decision") == REJECTED)


def request_row_faults(row, where, edition, faults, hold_hash=False):
    if not check_object(row, REQUEST_ROW, where, faults, optional=REQUEST_ROW_OPTIONAL):
        return
    status, source, stop = row.get("status"), row.get("source"), row.get("stop")
    if is_int(row.get("basis"), 1) and row["basis"] > edition:
        faults.append(fault(join(where, "basis"), "기준 차수가 요청서 차수보다 크다"))
    if sum(key in row for key in HOLD_KEYS) != 1:
        faults.append(fault(join(where, "hold_inputs"), "보류 때 입력 묶음 칸은 hold_inputs(입력 No. 목록)와 옛 칸 "
                            "hold_input_paths(경로 목록) 가운데 하나만 적는다"))
    held = hold_key(row)
    rules = (("hold_reason", status in HOLDS, "보류 요청에는 보류 이유를 적는다"),
             ("proposal", status == NEED_OK, "'보류(어긋남 승인 필요)' 요청에는 해결 제안을 적는다"),
             ("dropped", status == DROPPED, "'삭제' 요청에는 삭제 기록을 적는다"),
             ("hold_input_sha12", status == NEED_DOC and hold_hash, "'보류(문서 보강 필요)' 요청에는 보류 때 입력 묶음 해시가 있어야 한다"),
             (held, status == NEED_DOC and hold_hash, "'보류(문서 보강 필요)' 요청에는 보류 때 입력 묶음이 있어야 한다"))
    for key, needed, why in rules:
        if needed and row.get(key) is None:
            faults.append(fault(join(where, key), why))
    if (row.get(held) is None) != (row.get("hold_input_sha12") is None):
        faults.append(fault(join(where, held), "보류 때 입력 묶음과 그 해시는 함께 적는다"))
    if isinstance(row.get("hold_new_inputs"), dict) and not set(row["hold_new_inputs"]) <= set(row.get("hold_inputs") or ()):
        faults.append(fault(join(where, "hold_new_inputs"), "새 문서 경로의 No.는 모두 hold_inputs 에 있어야 한다"))
    change = row.get("hold_change_inputs")
    if held == "hold_input_paths":       # 옛 요청서 행은 입력 No.가 없어 바꿀 입력 칸을 두지 않는다(결정 283 (가))
        for key in CHANGE_KEYS:
            if row.get(key) is not None:
                faults.append(fault(join(where, key), "옛 형식 행(hold_input_paths)에는 바꿀 입력 칸을 적지 않는다"))
    elif status == NEED_DOC and ((row.get("hold_change_sha12") is not None and change is None)
                                 or (hold_hash and change is not None and row.get("hold_change_sha12") is None)):
        faults.append(fault(join(where, "hold_change_inputs"), CHANGE_LATE))
    if CHANGE_INPUTS.accepts(change) and isinstance(row.get("hold_inputs"), list):
        outside = [x for x in change if x != NEW_DOC and x not in row["hold_inputs"]]
        if outside:
            faults.append(fault(join(where, "hold_change_inputs"), "바꿀 입력의 No.는 보류 때 입력 묶음(hold_inputs)에 있어야 한다",
                                적힌_값=", ".join(outside)))
    for key, allowed in (("hold_reason", HOLDS), ("proposal", (NEED_OK,)), ("dropped", (DROPPED,)),
                         ("hold_input_sha12", (NEED_DOC,)), (held, (NEED_DOC,)), ("hold_new_inputs", (NEED_DOC,)),
                         ("hold_change_inputs", (NEED_DOC,)), ("hold_change_sha12", (NEED_DOC,))):
        if status not in allowed and row.get(key) is not None:
            faults.append(fault(join(where, key), "이 상태의 요청에는 적지 않는다(null)", 상태=status))
    if row.get("cq_sha12") is not None and not unlisted_answer(row):    # 결정 333
        faults.append(fault(join(where, "cq_sha12"), "답할 때의 CQ 문서 해시는 ① 명세에 없는 물음 요청에만 둔다"))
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
        if isinstance(stop, dict) and stop.get("stop") == "s6":
            six_label_faults(row, stop, batch, where, faults)
        if batch and row.get("chosen") != "가":
            faults.append(fault(join(where, "chosen"), "정한 쪽이 '%s'로 끝나는 요청(⑥ 일괄 승인)의 고른 값은 '가'다"
                                % BATCH_TAIL))
        if isinstance(stop, dict) and cdr.hop_target(row.get("target_key")):
            hop_request_faults(row, stop, where, faults)
        elif isinstance(stop, dict) and cdr.unlisted_target(row.get("target_key")):
            unlisted_request_faults(row, stop, where, faults)
    else:
        if source in GEN_SOURCES:
            faults.append(fault(join(where, "stop"), "출처가 생성 중 멈춤인 요청에는 stop 칸을 적는다"))
        for key in GEN_ONLY:
            if row.get(key) is not None:
                faults.append(fault(join(where, key), "수정 단계 요청에는 적지 않는다(null)"))
    if source == opt.OPTION_SOURCE:
        option_row_faults(row, where, faults)
    if (source == QUESTION) != (row.get("reply") is not None):   # 옛 판 요청 행(47-3 앞)
        faults.append(fault(join(where, "reply"), "출처가 '멈춤 질문'인 옛 요청 행에만 스킬의 대답을 적는다"))
    if status == NEED_OK or (status == NEED_REGEN and not approved_regen(row)):    # 결정 276: 답을 기다리는 승인 필요 보류
        ask = row.get("ask")
        if ask is None:
            faults.append(fault(join(where, "ask"), "승인하거나 거절하기 전의 '%s' 요청에는 물음 칸 ask 를 적는다" % status))
        elif check_object(ask, ASK, join(where, "ask"), faults):
            ask_faults(ask, join(where, "ask"), faults, fixed=ASK_CHOICES[status])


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


def question_row_faults(row, where, edition, faults):
    """질문 행(작업목록 47-3). 칸은 QUESTION_ROW 다섯이고, 멈춤은 사람에게 묻는 생성 중 멈춤(s1·s3~s6)이다. 멈춤 이름은 그 멈춤
    요청과 같은 닫힌 값이고 s6 은 '설계안 확인'이다(질문에는 정한 쪽이 없어 '⑥(<N>차)'를 쓰지 않는다)."""
    if not check_object(row, QUESTION_ROW, where, faults):
        return
    if is_int(row.get("basis"), 1) and row["basis"] > edition:
        faults.append(fault(join(where, "basis"), "기준 차수가 요청서 차수보다 크다"))
    stop = row.get("stop")
    if isinstance(stop, dict) and check_object(stop, STOP_RECORD, join(where, "stop"), faults):
        labels = STAGE_LABELS.get(stop.get("stop"), (SIX_LABEL,))
        if stop.get("label") not in labels:
            faults.append(fault(join(where, "stop.label"), "%s 질문의 멈춤 이름은 %s 가운데 하나다"
                                % (stop.get("stop"), ", ".join("'%s'" % v for v in labels)), 적힌_값=stop.get("label")))


def questions_of(req):
    """요청서의 질문 목록(번호 차례). questions[] 와, 옛 판(47-3 앞)이 requests[] 에 적은 출처 '멈춤 질문' 요청 행을 질문 행 모양으로
    읽은 것이다. 옛 요청서 파일은 고쳐 쓰지 않는다."""
    old = [{"id": r["id"], "basis": r["basis"], "stop": r["stop"], "question": r["change"], "reply": r["reply"]}
           for r in req["requests"] if r["source"] == QUESTION]
    return sorted(old + list(req.get("questions") or []), key=lambda q: q["id"])


def request_faults(req, edition, hold_hash=False, coverage=True):
    """요청서 JSON 의 칸과 요청 행·질문 행 규칙, 기준 확인 값, 개인정보 패턴. coverage 가 거짓이면 기준 확인 값이 빠진 요청은 세지
    않는다."""
    faults = []
    if not check_object(req, REQUEST_DOC, "", faults, optional=REQUEST_DOC_OPTIONAL):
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
    asked = req.get("questions") if isinstance(req.get("questions"), list) else []
    for i, row in enumerate(asked):
        question_row_faults(row, "questions[%d]" % i, edition, faults)
    ids = [r.get("id") for r in rows + asked if isinstance(r, dict)]
    for rid in sorted({i for i in ids if ids.count(i) > 1 and is_int(i, 1)}):
        faults.append(fault("requests", "요청 ID와 질문 번호가 겹친다", 요청_ID=rid))
    for row in rows if coverage else ():
        if isinstance(row, dict) and not is_generation(row) and is_int(row.get("basis"), 1) and str(row["basis"]) not in basis:
            faults.append(fault("basis_sha12", "기준 확인 값이 없다", 요청_ID=row.get("id"), 기준=row["basis"]))
    applied = req.get("applied") if isinstance(req.get("applied"), list) else []
    for i, mark in enumerate(applied):
        check_object(mark, APPLIED, "applied[%d]" % i, faults)
    return faults + pii_faults(req, "수정 요청서")


def ask_faults(item, where, faults, fixed=None):
    """고르는 물음 한 건(수정 계획서 「결정할 것」 행, 승인 필요 보류 요청 ask)의 행 칸과 짜임(결정 276). 칸 형은
    check_object 가 이미 셌다고 보고 glossary·choices·recommend 행 칸을 세며, 기호 차례·추천·조건 글은 멈춤 질문 파일과 같은
    cdr.choice_faults 로 센다. fixed 가 없으면 끝 선택지가 「직접 입력」이어야 하고, 있으면 선택지 이름이 그 차례 그대로이고
    「직접 입력」을 두지 않는다."""
    for key, table in ASK_ROWS.items():
        for i, row in enumerate(item.get(key) if isinstance(item.get(key), list) else []):
            check_object(row, table, "%s.%s[%d]" % (where, key, i), faults, optional=ASK_ROW_OPTIONAL.get(key, ()))
    for place, written, want in cdr.choice_faults(item, free_end=fixed is None):
        faults.append(fault(where, "고르는 물음의 %s가 맞지 않는다" % place, 적힌_값=written, 맞아야_할_값=want))
    if fixed is not None:
        labels = tuple(c.get("label") for c in item.get("choices") or [] if isinstance(c, dict))
        if labels != fixed:
            faults.append(fault(join(where, "choices"), "선택지 이름은 %s 차례이고 「직접 입력」을 두지 않는다"
                                % "·".join("「%s」" % x for x in fixed), 적힌_값=" · ".join(map(str, labels))))


def target_faults(item, where, faults):
    """「결정할 것」 행의 target 칸(결정 기록 154번 (2), 설계 문서 19 15.4.2절). 적었으면 '홉 수:<CQ 번호>'나 '사람 관계:<관계
    이름>'이다. 선택지 이름은 홉 수면 ① 홉 수 항목과 같은 「CQ 조건 따름」·「옵션 따름」, 사람 관계면 ⑥ 사람 관계 항목과 같은
    「승인한다」·「요청을 취소한다」·「CQ 문서를 고친다」 차례에 「직접 입력」이다. 기본값은 두지 않으므로 이름 차례만 본다."""
    if not isinstance(item.get("target"), str):
        return
    kind = TARGET_KINDS.get((dri.read_key(dri.clean(item["target"])) or ("",))[0])
    if kind is None:
        faults.append(fault(join(where, "target"), "대상은 ①을 거치지 않는 차수의 홉 수 물음 '%s:<CQ 번호>'나 사람 관계 승인 물음 "
                            "'사람 관계:<관계 이름>'만 적는다" % og.HOP_HEAD, 적힌_값=item["target"]))
        return
    why = og.labels_fault(item, kind)
    if why:
        faults.append(fault(join(where, "choices"), why))


def no_change_doc(plan, rep, target):
    """'입력 변경' 요청 대상 '입력 문서(<경로>)'의 (3절 No., 역할). 계획서 base.new_inputs 를 먼저, 그다음 기준 설계 리포트 3절 행을
    같은 파일 판단(path_key)으로 견준다(결정 254·282). 찾지 못했거나 3절에 행이 없는 새 No.이면 None 이다(결정 343)."""
    m = re.fullmatch(r"입력 문서\((.+)\)", dri.clean(str(target or "")))
    if not m:
        return None
    try:
        key = po.path_key(resolve_path(rep.folder, m.group(1).strip()))
        roles = {str(no): role for no, _, role in rep.input_rows()}
        base = plan.get("base") if isinstance(plan.get("base"), dict) else {}
        for no, path in (base.get("new_inputs") or {}).items():
            if isinstance(path, str) and po.path_key(resolve_path(rep.folder, dri.clean(path))) == key:
                return (str(no), roles[str(no)]) if str(no) in roles else None
        for no, raw, role in rep.input_rows():
            if rep.file_key(raw) == key:
                return str(no), role
    except (OSError, ValueError):    # 경로 글자에 NUL 이 든 요청 등. 찾지 못한 것으로 본다
        return None
    return None


def no_change_faults(plan, req, rep):
    """계획서 no_change 행의 원천 참고 범위와 출처(결정 329). 기준 설계 리포트 2절 원천 참고 범위가 1이 아니면 N1, 1이어도 요청
    출처가 '입력 변경'이 아니면 N2 다. 2절 원천 참고 범위를 읽지 못하면 N1 은 보지 않는다(경로 홉 수 상한 행은 보지 않는다, 결정
    344)(2절 행은 관문 1이 막는다). 원천 참고 범위가 1이고 출처가 '입력 변경'이어도 대상 문서의 3절 역할이 원천 역할이 아니면 N3
    이다. 3절에 없는 새 문서는 보지 않는다(결정 343). 요청서에 없는 요청 ID 는 조건 3(plan_condition_faults)이 다룬다."""
    faults = []
    by_id = {r["id"]: r for r in req["requests"]}
    try:
        use = opt.parse_source_row(rep.summary().get(opt.SOURCE_ROW) or "")[0]
    except opt.OptionRowError:
        use = None
    for i, item in enumerate(plan["no_change"]):
        row = by_id.get(item["request_id"])
        if row is None:
            continue
        where = "no_change[%d].request_id" % i
        if use is not None and use != 1:
            faults.append(fault(where, "no_change 는 원천 참고 범위가 1일 때 원천 역할 문서의 입력 변경 요청만 받는다. 기준 설계 리포트 "
                                       "2절 원천 참고 범위는 %d이다. 2이면 원천 문서 경로를 바꾸는 '입력 변경' 계획 행을, 3·4이면 그 행에 "
                                       "더해 바뀐 문서를 가리키는 6.5절과 원천 대조 보고서 행을 다시 판정한 계획 행을 둔다"
                                       "(fix-procedure.md 7.4)" % use, 적힌_값=row["id"]))
        elif row.get("source") != INPUT_SOURCE:
            faults.append(fault(where, "no_change 는 출처가 '%s'인 요청만 받는다(지금 '%s'). 그 요청은 계획 행으로 계획한다"
                                % (INPUT_SOURCE, row.get("source")), 적힌_값=row["id"]))
        elif use == 1:
            found = no_change_doc(plan, rep, row.get("target_key"))
            if found and not any(r in found[1] for r in idl.SOURCE_ROLES):
                faults.append(fault(where, "no_change 는 원천 역할 문서의 입력 변경 요청만 받는다. 이 요청(요청 ID %d)이 바꾼 문서는 기준 "
                                           "설계 리포트 3절 No.%s 행의 문서이고 역할은 '%s'다. 그 요청은 fix-procedure.md 3장 표의 그 "
                                           "역할 행대로 계획 행으로 계획한다" % (row["id"], found[0], found[1]), 적힌_값=row["id"]))
    return faults


def decision_row_no(plan, row):
    """hop_pick 행 row 의 「결정할 것」 행 계획 No. 숫자(결정 314·330). 관계가 '대체 P-<n>'이면 n 이다. 아니면 6절에서 끝낸 계획
    No. 가 이 행인 행을 찾아, '대체'로 끝난 '결정 필요' 행을 모으고 '다시 계획'으로 끝난 행은 그 계획 No. 에서 찾기를 이어 간다.
    한 번 본 계획 No. 는 다시 보지 않는다. 모은 것이 하나이면 그 숫자, 없거나 둘 이상이면 None 이다."""
    rel = re.fullmatch(r"대체 P-([1-9]\d*)", dri.clean(str(row.get("relation") or "")))
    if rel:
        return int(rel.group(1))
    found, seen, todo = set(), set(), [row.get("plan_no")]
    while todo:
        no = todo.pop()
        if no in seen:
            continue
        seen.add(no)
        for p in plan["past_plans"]:
            if p["ended_by"] != no:
                continue
            if p["ended"] == "대체" and p["feasibility"] == DECIDE:
                found.add(p["plan_no"])
            elif p["ended"] == "다시 계획":
                todo.append(p["plan_no"])
    nums = {int(m.group(1)) for m in (re.fullmatch(r"P-([1-9]\d*)", n) for n in found) if m}
    return nums.pop() if len(nums) == 1 else None


def option_change(plan, by_id, key):
    """계획서 '가능' 행이 맡은 설계 옵션 key 의 변경 요청 (요청 ID, 새 값, 맡은 계획 No. 목록). 여럿이면 ID 가 가장 큰 요청이고 없으면
    None 이다."""
    held = {}
    for r in plan["plans"]:
        for rid in r["request_ids"] if r["feasibility"] == FEASIBLE else ():
            row = by_id.get(rid)
            parsed = opt.parse_change(row.get("change")) if row and row.get("source") == opt.OPTION_SOURCE else None
            if parsed is not None and row["status"] == NORMAL and parsed[0] == key:
                held.setdefault(rid, (rid, parsed[2], []))[2].append(r["plan_no"])
    return held[max(held)] if held else None


def hop_target(item):
    """「결정할 것」 행이나 hop_pick 의 대상 '홉 수:<CQ 번호>'에서 읽은 CQ 번호. 홉 수 대상이 아니면 None 이다."""
    key = dri.read_key(dri.clean(str(item.get("target") or ""))) if isinstance(item, dict) else None
    return key[1] if key and key[0] == og.HOP_HEAD else None


def hop_state(plan, req, rep):
    """계획서의 홉 수 물음 상태 (홉 수 상한 옵션 변경, 기준 값, 기준 값과 CQ 조건이 다른 질문, CQ 변경 요청의 질문, 물음도 답도 없는 질문).
    옵션 변경은 option_change 의 값이고 기준 값은 그 새 값, 없으면 기준 설계 리포트 2절 '경로 홉 수 상한' 값이다."""
    by_id = {r["id"]: r for r in req["requests"]}
    feasible = [r for r in plan["plans"] if r["feasibility"] == FEASIBLE]
    change = option_change(plan, by_id, "max_hops")
    try:
        v = change[1] if change else opt.read_options(rep).max_hops
    except opt.OptionRowError:
        v = None
    differ = og.hop_differs(rep, v) if v is not None else []
    moved = {}      # 'CQ 변경(CQ 번호)' 요청이 대상으로 삼은 CQ 번호마다 그 요청 ID 가운데 가장 큰 것
    for r in feasible:
        for rid in r["request_ids"]:
            row = by_id.get(rid)
            cq = dri.cq_number(dri.clean(str(row.get("target_key") or ""))) if row and row.get("source") == CQ_NUMBER_SOURCE \
                and row["status"] != DROPPED else None
            if cq:
                moved[cq] = max(moved.get(cq, 0), rid)
    asked = {hop_target(d) for d in plan["decisions"]} | {hop_target(r.get("hop_pick")) for r in feasible}
    missing = [cq for cq in differ if cq not in moved and cq not in asked] if change else []
    return change, v, differ, moved, missing


def hop_decision_faults(plan, req, rep):
    """계획서의 홉 수 「결정할 것」 답(결정 기록 154번 (2), 결정 285·298). 기준 값 v 는 '가능' 계획 행이 맡은 경로 홉 수 상한 옵션
    변경 요청(여럿이면 ID가 가장 큰 요청)의 새 값이고, 없으면 기준 설계 리포트 2절 '경로 홉 수 상한' 값이다. hop_pick 은 옵션 변경이
    없는 계획서에서도 받되 대상은 v 와 기준 설계 리포트 4절 CQ 조건(design_options.cq_hop_limit)이 다른 질문이어야 한다(P2). 이
    계획서 '가능' 행이 맡은 'CQ 변경(CQ 번호)' 요청의 대상 질문은 4절이 바뀌기 전 조건이라 차이 대조와 'CQ 조건 따름' 상한 대조를
    하지 않는다. 대상 '홉 수:<q>' 답 요청을 맡은 '가능' 행은 그 질문의 hop_pick 을 가지고(P3), 한 질문의 답 요청만 맡는다(P3b).
    옵션 변경이 있으면 차이 나는 질문마다 「결정할 것」 행이나 hop_pick 가운데 하나가 있어야 한다. hop_pick 은 질문마다 하나이고,
    hops 는 고른 값대로 4절 CQ 조건·v·답 글의 '<k>홉' 하나와 같아야 하며, 그 행 request_ids 에 그 질문의 마지막 답 요청이 들어야
    한다."""
    faults = []
    by_id = {r["id"]: r for r in req["requests"]}
    feasible = [(i, r) for i, r in enumerate(plan["plans"]) if r["feasibility"] == FEASIBLE]
    change, v, differ, moved, missing = hop_state(plan, req, rep)
    for i, r in feasible:
        held = {}
        for rid in r["request_ids"]:
            q = by_id.get(rid)
            key = dri.read_key(dri.clean(q.get("target_key") or "")) if q else None
            if key and key[0] == og.HOP_HEAD and q["status"] != DROPPED and not is_generation(q):
                held.setdefault(key[1], []).append(rid)
        pick = r.get("hop_pick") if isinstance(r.get("hop_pick"), dict) else None
        if len(held) > 1:
            faults.append(fault(join("plans[%d]" % i, "request_ids"), "한 '가능' 행은 한 질문의 홉 수 답 요청만 맡는다. 이 행은 %s의 "
                                "답 요청(%s)을 함께 맡았다. 질문마다 '가능' 행을 나눈다"
                                % (", ".join("'%s:%s'" % (og.HOP_HEAD, q) for q in held),
                                   ", ".join(str(x) for ids in held.values() for x in ids))))
        elif held:
            (q1, ids), = held.items()
            if pick is None or dri.read_key(dri.clean(str(pick["target"]))) != (og.HOP_HEAD, q1):
                faults.append(fault(join("plans[%d]" % i, "hop_pick"), "이 '가능' 행은 대상 '%s:%s' 답 요청 %s를 맡았는데 대상이 '%s:%s'인 "
                                    "hop_pick 이 없다. 「결정할 것」 답을 반영한 행은 hop_pick 에 그 답을 적는다"
                                    % (og.HOP_HEAD, q1, ", ".join(map(str, ids)), og.HOP_HEAD, q1),
                                    적힌_값=pick["target"] if pick else None))
    picks = {}
    for i, r in enumerate(plan["plans"]):
        if isinstance(r.get("hop_pick"), dict) and r.get("feasibility") == FEASIBLE:     # '가능' 행만(결정 299)
            picks.setdefault(hop_target(r["hop_pick"]), []).append(("plans[%d]" % i, r))
    if missing:
        faults.append(fault("decisions", "경로 홉 수 상한을 %d로 바꾸는 요청 %d의 새 값과 4절 CQ 조건이 다른 질문마다 대상 '%s:<CQ "
                            "번호>'인 결정할 것 행이나 그 답을 반영한 계획 행의 hop_pick 을 둔다. 빠진 질문은 %s이다"
                            % (change[1], change[0], og.HOP_HEAD, ", ".join(missing)), 요청_ID=change[0]))
    conds = og._conditions(rep)
    for cq, found in picks.items():
        for row_at, r in found:
            pick, where = r["hop_pick"], join(row_at, "hop_pick")
            if cq not in differ and cq not in moved:
                faults.append(fault(join(where, "target"), "대상은 기준 값 %s홉(이 계획서가 맡은 홉 수 옵션 변경 요청의 새 값, 없으면 기준 "
                                    "설계 리포트 2절 '경로 홉 수 상한' 값)과 기준 설계 리포트 4절 CQ 조건이 다른 질문 '%s:<CQ 번호>'다(%s). "
                                    "차이 나지 않는 질문은 고를 것이 없으므로 그 질문의 답 요청은 '수정 불가'로 계획하고 판단 근거에 그 "
                                    "까닭을 적는다" % (v if v is not None else "?", og.HOP_HEAD, ", ".join(differ) or "그런 질문 없음"),
                                    적힌_값=pick["target"]))
                continue
            if len(found) > 1:
                faults.append(fault(join(where, "target"), "hop_pick 행은 질문마다 하나다", 적힌_값=pick["target"]))
            key = "%s:%s" % (og.HOP_HEAD, cq)
            floors = ([("옵션 변경 요청", change[0])] if change else []) + ([("CQ 변경 요청", moved[cq])] if cq in moved else [])
            floor = max(floors, key=lambda f: f[1]) if floors else None
            answers = [q for q in req["requests"] if dri.read_key(dri.clean(q.get("target_key") or "")) == (og.HOP_HEAD, cq)
                       and (floor is None or q["id"] > floor[1]) and q["status"] != DROPPED and not is_generation(q)]
            last = max(answers, key=lambda q: q["id"]) if answers else None
            if last is None:
                faults.append(fault(join(where, "target"), "이 질문(%s)에 답한 수정 요청(대상 '%s', %s생성 중 요청 아님, 지우지 않음)이 "
                                    "없다" % (key, key, "%s %d보다 뒤, " % floor if floor else "")))
            elif last["id"] not in r["request_ids"]:
                faults.append(fault(join(row_at, "request_ids"), "이 질문(%s)의 마지막 답 요청 %d이 없다" % (key, last["id"]),
                                    적힌_값=" · ".join(str(i) for i in r["request_ids"])))
            want = {opt.HOP_PICK_CQ: None if cq in moved else opt.cq_hop_limit(conds.get(cq, "")),
                    opt.HOP_PICK_OPTION: v}.get(pick["chosen"])
            text = unicodedata.normalize("NFKC", str(last.get("change") or "")) if last else ""
            n = decision_row_no(plan, r)
            marks = {m for k, m in og.HOP_MARK.findall(text) if n is not None and int(k) == n}
            if last is not None and len(marks) == 1:      # 결정 314. 그 질문의 「결정할 것」 행 기호만 센다
                mark = marks.pop()
                name = og.HOP_PICK_ANSWERS["가나다".index(mark)]
                if name != pick["chosen"]:
                    faults.append(fault(join(where, "chosen"), "마지막 답 요청 %d의 글은 「P-%s %s」로 '%s'을 골랐는데 chosen 은 '%s'이다. 답 "
                                        "글대로 chosen 과 hops 를 적는다" % (last["id"], n, mark, name, pick["chosen"]),
                                        적힌_값=pick["chosen"]))
            if pick["chosen"] == opt.HOP_PICK_DIRECT:
                said = {int(x) for x in og.HOP_WORD.findall(dri.clean(text))}
                if pick["hops"] < 1:
                    faults.append(fault(join(where, "hops"), "'직접 입력'의 상한은 1 이상 정수다", 적힌_값=pick["hops"]))
                elif last is not None and (len(said) != 1 or pick["hops"] not in said):
                    faults.append(fault(join(where, "hops"), "'직접 입력' 답 요청 %d의 글에서 읽은 홉 수('<k>홉')가 하나가 아니거나 hops 와 "
                                        "다르다(읽은 값 %s)" % (last["id"], sorted(said)), 적힌_값=pick["hops"]))
            elif want is not None and pick["hops"] != want:
                faults.append(fault(join(where, "hops"), "'%s'의 상한은 %s이다" % (
                    pick["chosen"], ("4절 CQ 조건 %d" if pick["chosen"] == opt.HOP_PICK_CQ else
                                     "옵션 변경 요청의 새 값 %d" if change else "기준 설계 리포트 2절 값 %d") % want),
                    적힌_값=pick["hops"], 맞아야_할_값=want))
    return faults


def plan_shape_faults(plan, edition):
    """계획서 JSON 의 칸과 닫힌 값, 개인정보 패턴(조건 1·11)."""
    faults = []
    if not check_object(plan, PLAN_DOC, "", faults, optional=PLAN_DOC_OPTIONAL):
        return faults
    if plan.get("edition") != edition:
        faults.append(fault("edition", "파일 이름의 차수와 다르다", 적힌_값=plan.get("edition"), 맞아야_할_값=edition))
    if isinstance(plan.get("base"), dict):
        check_object(plan["base"], BASE, "base", faults, optional=BASE_OPTIONAL)
    basis = plan.get("basis_sha12") if isinstance(plan.get("basis_sha12"), dict) else {}
    for key, value in basis.items():
        if not (isinstance(value, str) and HEX12.fullmatch(value)):
            faults.append(fault(join("basis_sha12", key), "값은 해시 앞 12자다"))
    for name, table, optional in (("plans", PLAN_ROW, PLAN_ROW_OPTIONAL), ("no_change", NO_CHANGE, ()),
                                  ("decisions", DECISION, DECISION_OPTIONAL), ("past_plans", PAST, ())):
        items = plan.get(name) if isinstance(plan.get(name), list) else []
        for i, item in enumerate(items):
            where = "%s[%d]" % (name, i)
            if check_object(item, table, where, faults, optional) and name == "plans" and isinstance(item.get("rename"), dict):
                check_object(item["rename"], RENAME, join(where, "rename"), faults)
            if name == "plans" and isinstance(item, dict) and isinstance(item.get("hop_pick"), dict):
                check_object(item["hop_pick"], HOP_PICK, join(where, "hop_pick"), faults)
            if name == "decisions" and isinstance(item, dict):
                ask_faults(item, where, faults)
                target_faults(item, where, faults)
            if name == "past_plans" and isinstance(item, dict) and isinstance(item.get("ended_by"), str):
                by = item["ended_by"]
                if item.get("ended") == REFLECTED:
                    if by != "--apply %d차" % edition:
                        faults.append(fault(join(where, "ended_by"), "'반영' 행은 '--apply <이 계획서 차수>차'다", 적힌_값=by))
                elif not (by == NONE or PLAN_NO.fullmatch(by)):
                    faults.append(fault(join(where, "ended_by"), "끝낸 계획 No.는 'P-<n>' 또는 '해당 없음'이다", 적힌_값=by))
    return faults + pii_faults(plan, "수정 계획서")


def plan_condition_faults(plan, req):
    """13.6절 조건 2~10과 13(결정 273). (어긋남 목록, 계획 없는 요청 ID). 조건 10(2절 건수)은 2절을 JSON 에서 그리므로 늘 맞다."""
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
    for i, row in enumerate(rows):
        for rid in row["request_ids"]:
            r = by_id.get(rid)
            if r is not None and regen_rejected(r) and row["feasibility"] != NOTHING:
                faults.append(fault("plans[%d].feasibility" % i, "재생성 승인을 거절한 원천 참고 범위 3·4 옵션 변경 요청은 값을 바꾸지 "
                                    "않으므로 '%s' 행만 맡는다(조건 13)" % NOTHING, 요청_ID=rid, 적힌_값=row["feasibility"]))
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


def unlisted_answer(row):
    """멈춤 s1 이고 대상이 명세에 없는 물음 열쇠 글자 그대로인 요청인가(결정 333)."""
    stop = row.get("stop")
    return (isinstance(stop, dict) and stop.get("stop") == "s1"
            and cdr.UNLISTED_EXACT.match(row.get("target_key") or "") is not None)


def fill_cq_hash(req, folder, rows):
    """새 ① 명세에 없는 물음 요청에 답할 때의 CQ 문서 해시(cq_sha12)를 채우고, 같은 물음의 마지막 앞 요청(삭제 아님)이 '적용'이고
    같은 해시와 같은 답이면 막는다. 앞 회차 답으로 되돌리는 다시 고르기는 받는다(결정 333·341). 고장 목록을 돌려준다."""
    faults = []
    for row in rows:
        if not unlisted_answer(row):
            continue
        name = dri.nfc(cdr.UNLISTED_EXACT.match(row["target_key"]).group(1))
        path = folder.get("설계 리포트", row["basis"])
        try:
            rep = dri.read_report(path) if path else None
        except dri.ReportError:
            rep = None
        found = [p for p in (rep.info_paths("CQ 문서") if rep else ()) if dri.nfc(os.path.basename(p)) == name]
        if len(found) != 1 or not os.path.isfile(rep.resolve(found[0])):
            faults.append(fault("rows", "대상의 CQ 문서를 기준 차수 설계 리포트 문서 정보 표 'CQ 문서' 행에서 하나로 찾지 못했다",
                                요청_ID=row["id"], 대상=row["target_key"]))
            continue
        row["cq_sha12"] = dri.sha12_file(rep.resolve(found[0]))
        prior = [r for r in req["requests"]
                 if isinstance(r, dict) and is_int(r.get("id"), 1) and r["id"] < row["id"] and unlisted_answer(r)
                 and dri.stop_key(r["target_key"]) == dri.stop_key(row["target_key"]) and r.get("status") != DROPPED]
        now = max(prior, key=lambda r: r["id"]) if prior else None
        same = [now["id"]] if (now is not None and now.get("cq_sha12") == row["cq_sha12"] and now.get("chosen") == row.get("chosen")
                               and (row.get("chosen") != og.DIRECT.chosen or now.get("change") == row.get("change"))
                               and now.get("applied_state") == og.APPLIED_STATE) else []
        if same:
            faults.append(fault("rows", "같은 CQ 문서의 같은 물음에 같은 답을 적은 앞 요청(요청 ID %d)이 이미 있다. 앞 회차 답은 ①이 "
                                "이어 받으므로 이 행은 더하지 않는다" % same[-1], 요청_ID=row["id"], 대상=row["target_key"]))
    return faults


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
        key = po.path_key(resolve_path(folder_path, dri.clean(spelled)))
        if key not in seen:
            seen.add(key)
            out.append(nfc(os.path.normpath(dri.clean(spelled))))
    return sorted(out)


def guide_values(rep, source):
    """입력 묶음 해시를 셀 때 스킬 기본 가이드의 지금 파일 해시 대신 쓸 값 {rep 이 가리키는 파일의 열쇠: 해시 앞 12자}. 값은 설계
    리포트 source 의 입력 확인 값 묶음에서 같은 입력 No.로 찾는다. 두 리포트에서 모두 스킬 기본 가이드인 행만 담는다(작업목록 51-6)."""
    values = (source.input_values() or {}) if source.input_block_form() == dri.NO_FORM else {}
    files = rep.input_files()
    return {po.path_key(files[no]): values[no] for no in dri.skill_default_nos(rep) & dri.skill_default_nos(source) if no in values}


def held_guide_values(rep, folder):
    """보류 때 해시와 견줄 때 스킬 기본 가이드 자리에 넣어 볼 값의 목록. 보류를 어느 차수에서 적었는지 요청에 남지 않으므로 지금 파일
    (빈 사전)과 작업 폴더의 차수마다 적힌 확인 값을 모두 본다. 하나라도 보류 때와 같으면 입력이 바뀌지 않은 것이다. 읽지 못하는
    앞 차수 리포트는 건너뛴다."""
    out = [{}]
    for n in folder.editions("설계 리포트"):
        try:
            values = guide_values(rep, dri.read_report(folder.get("설계 리포트", n)))
        except dri.ReportError:
            continue
        if values not in out:
            out.append(values)
    return out


def counted_sha12(full, guides=None):
    """입력 묶음 줄에 적는 파일 해시 앞 12자. guides 에 든 파일(스킬 기본 가이드)은 그 값이고, 파일이 없으면 '없음'이다."""
    if full is None:
        return NO_FILE
    return (guides or {}).get(po.path_key(full)) or (sha12(full) if os.path.isfile(full) else NO_FILE)


def bundle_sha12(folder_path, paths, guides=None):
    """옛 요청서 행의 입력 묶음 해시. 경로마다 '<경로>\\t<파일 해시 앞 12자 또는 없음>' 줄을 이은 글의 해시 앞 12자다."""
    return dri.sha12_text("\n".join("%s\t%s" % (spelled, counted_sha12(resolve_path(folder_path, spelled), guides))
                                    for spelled in bundle_paths(folder_path, paths)))


def no_bundle_sha12(rep, nos, folder_path, extra=(), new=None, gone=(), guides=None):
    """입력 묶음 해시(결정 254). 입력 No. 차례로 '<No.>\\t<파일 해시 앞 12자 또는 없음>' 줄을 이은 글의 해시 앞 12자다. No.의
    파일은 new({No.: 작업 폴더 기준 경로}, 요청 행 hold_new_inputs)에 있으면 그 경로로, 없으면 rep(설계 리포트) 3절 경로로
    찾는다(결정 기록 155·156번). extra 파일은 3절과 new 의 마지막 No. 뒤 번호를 차례로 받고, 이미 센 파일은 다시 세지 않는다.
    gone 의 No.는 바꿀 입력 대응표가 뺌으로 적은 입력이라 '없음'으로 센다(결정 283 (가)). guides 는 스킬 기본 가이드 파일의 해시
    대신 쓸 값이다(guide_values)."""
    files = rep.input_files()
    files.update({no: resolve_path(folder_path, dri.clean(p)) for no, p in (new or {}).items()})
    files.update({no: None for no in gone})
    lines, seen = [], set()
    for no in sorted(set(nos), key=int):
        full = files.get(no)
        lines.append("%s\t%s" % (no, counted_sha12(full, guides)))
        if full is not None and os.path.isfile(full):
            seen.add(po.path_key(full))
    k = max((int(no) for no in files), default=0)
    for spelled in extra:
        full = resolve_path(folder_path, dri.clean(spelled))
        key = po.path_key(full)
        if key in seen:
            continue
        seen.add(key)
        k += 1
        lines.append("%d\t%s" % (k, counted_sha12(full, guides)))
    return dri.sha12_text("\n".join(lines))


def read_change_map(path, rep):
    """resolve --map 의 바꿀 입력 대응표(결정 283 (가)). {3절 입력 No. 글자: 연 경로 또는 None(뺌)}. 값은 경로 글, {"경로": …},
    뺌(null 이나 {"뺌": …}) 가운데 하나이고 경로는 설계 리포트 폴더 기준이다(input_delta.py 의 대응표와 같다)."""
    data = load_json(path, "바꿀 입력 대응표를")
    out, bad = {}, []
    for key, entry in data.items():
        no = str(key).strip()
        spelled = entry if isinstance(entry, str) else entry.get("경로") if isinstance(entry, dict) else None
        if not NO_TEXT.fullmatch(no):
            bad.append("열쇠 %s 는 3절 입력 No.가 아니다" % key)
        elif entry is None or (isinstance(entry, dict) and "뺌" in entry):
            out[no] = None
        elif is_text(spelled):
            out[no] = rep.resolve(spelled)
        else:
            bad.append("No.%s 의 값은 경로 글, {\"경로\": …}, 뺌 가운데 하나다" % no)
    if bad:
        raise Stop(PLAN_INPUT, "바꿀 입력 대응표를 읽지 못했다", detail={"파일": path, "까닭": bad})
    return out


def blocked_inputs(row, rep, folder_path, mapped):
    """resolve 가 센 입력 가운데 입력이 바뀌었는지 가릴 수 없는 것(결정 302). [{"No.", "경로", "까닭"}] 이고 옛 형식 행은 "No."가
    null 이다. 대응표가 경로나 뺌을 적은 No.는 사람이 자리를 정했으므로 가르지 않는다. 스킬 폴더 안의 파일(기본 가이드)은 실행
    폴더 밖이어도 막지 않는다. 실행 폴더 안이어도 지금 작업 폴더가 아닌 다른 작업 폴더(진행 상태 파일이나 출력 기록 파일이 있는
    폴더, po.is_work) 안의 파일은 막는다(결정 302 보강, 결정 기록 169번). 어느 폴더 안인지는 글자 앞부분이 아니라 파일 실제
    경로의 위 폴더를 뿌리까지 늘어놓고 same_file 로 견주어 가린다. 대소문자만 다른 경로도 같은 폴더로 본다(결정 기록 171번)."""
    root = os.path.realpath(os.path.dirname(os.path.abspath(folder_path)))
    work = os.path.realpath(os.path.abspath(folder_path))

    def why(full):
        if not os.path.isfile(full):
            return "없음"
        try:
            with open(full, "rb") as f:
                f.read(1)
        except OSError:
            return "읽지 못함"
        ups = [os.path.dirname(os.path.realpath(full))]      # 파일의 위 폴더부터 파일 시스템 뿌리까지
        while os.path.dirname(ups[-1]) != ups[-1]:
            ups.append(os.path.dirname(ups[-1]))
        if any(same_file(up, top) for up in ups for top in SKILL_ROOTS):
            return None
        at = next((i for i, up in enumerate(ups) if same_file(up, root)), None)
        if at is None:
            return "실행 폴더 밖"
        for up in ups[:at]:      # 실행 폴더보다 파일 쪽의 폴더만 본다. 지금 작업 폴더는 건너뛴다
            try:
                if not same_file(up, work) and po.is_work(up):
                    return "다른 작업 폴더 안"
            except po.Stop:
                return "읽지 못함"
        return None

    if hold_key(row) == "hold_input_paths":
        found = [(None, resolve_path(folder_path, dri.clean(p))) for p in row["hold_input_paths"]]
    else:
        nos = ([no for no in row["hold_change_inputs"] if no != NEW_DOC] if has_change_inputs(row)
               else list(row.get("hold_inputs") or []))
        files = rep.input_files()
        files.update({no: resolve_path(folder_path, dri.clean(p)) for no, p in (row.get("hold_new_inputs") or {}).items()})
        found = [(no, files.get(no)) for no in nos if no not in mapped]
    blocked = []
    for no, full in found:
        reason = "3절에 없음" if full is None else why(full)
        if reason:
            blocked.append({"No.": no, "경로": full, "까닭": reason})
    return blocked


def change_check(row, rep, folder_path, new, gone, fresh, guides):
    """바꿀 입력 칸이 있는 행의 해결 표기 대조(결정 283 (가)). 바꿀 입력 No.를 다시 센 해시가 hold_change_sha12 와 다르거나,
    '새 문서'를 적었고 fresh(대응표가 hold_inputs 밖 No.로 적은 경로와 --extra 의 연 경로) 가운데 보류 때 입력 묶음의 어느
    파일과도 같은 파일이 아닌 것이 있으면 None 이다. 아니면 RESOLVE_REFUSED 로 멈춘다. guides 는 held_guide_values 의 목록이다."""
    change = row["hold_change_inputs"]
    nos = [x for x in change if x != NEW_DOC]
    files = rep.input_files()
    files.update({no: resolve_path(folder_path, dri.clean(p)) for no, p in (new or {}).items()})
    files.update({no: None for no in gone})
    if nos and row["hold_change_sha12"] not in [no_bundle_sha12(rep, nos, folder_path, new=new, gone=gone, guides=g) for g in guides]:
        return
    if NEW_DOC in change:
        held = dict(rep.input_files())
        held.update({no: resolve_path(folder_path, dri.clean(p)) for no, p in (row.get("hold_new_inputs") or {}).items()})
        keys = {po.path_key(held[no]) for no in row["hold_inputs"] if held.get(no)}
        if any(po.path_key(full) not in keys for full in fresh):
            return
    shown = ", ".join(fresh)
    if nos:
        why = ("바꿀 입력(%s)이 보류 때와 같고, 받은 새 문서(%s)는 보류 때 바꿀 입력이 아니어서 세지 않아 풀지 않았다"
               % (change_names(nos), shown) if fresh else
               "바꿀 입력(%s)이 보류 때와 같고 새 문서도 받지 않아 풀지 않았다" % change_names(nos))
    else:
        why = ("받은 새 문서(%s)가 모두 보류 때 입력 묶음에 이미 있는 파일이라 새 문서로 세지 않아 풀지 않았다" % shown
               if fresh else "새 문서를 받지 않아 풀지 않았다")
    own = sorted(dri.skill_default_nos(rep) & set(nos), key=int)
    raise Stop(RESOLVE_REFUSED, RESOLVE_HEAD + ". %s" % why,
               hint="바꿀 입력을 고친 뒤 다시 부르게 안내한다. 고친 파일을 다른 경로에 두었으면 그 경로를 입력 경로 표기로 함께 주게 "
                    "한다. 바꿀 입력이 보류 이유와 다르면 '--note --drop <ID>'로 지운 뒤 '--note'로 다시 요청하게 안내한다"
                    + (". 스킬 기본 가이드(%s)는 글이 바뀌어도 바뀐 입력으로 세지 않으므로, 쓸 가이드 문서를 '--style'이나 "
                       "'--format'으로 함께 주게 안내한다" % change_names(own) if own else ""),
               detail={"요청 ID": row["id"], "상태": row["status"], "바꿀 입력": change,
                       "견준 파일": {no: files.get(no) or NO_FILE for no in nos}})


def hold_key(row):
    """요청 행의 보류 때 입력 묶음 칸 이름. 옛 요청서 행이면 hold_input_paths, 아니면 hold_inputs 다(결정 254)."""
    return "hold_input_paths" if "hold_input_paths" in row else "hold_inputs"


def clear_hold(row):
    """보류를 풀거나 지운 요청의 보류 칸을 비운다. 보류 때 입력 묶음은 행이 쓰던 칸 하나만 비운다."""
    row["hold_reason"] = row["hold_input_sha12"] = row["proposal"] = None
    row[hold_key(row)] = None
    row.pop("hold_new_inputs", None)
    for key in CHANGE_KEYS:        # 바꿀 입력 두 칸은 있는 행에서만 비우고, 칸이 없던 옛 행에는 만들지 않는다(결정 283 (가))
        if key in row:
            row[key] = None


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


VIEW_STAMP = re.compile(r"<!-- 보기: .+ ([0-9a-f]{12}) -->")


def view_stamp(json_path):
    """보기 둘째 줄(head_lines)에 적힌 JSON 해시. 보기가 없거나 그 줄을 읽지 못하면 None 이다."""
    try:
        lines = read_raw(view_path(json_path)).split("\n")
    except (OSError, UnicodeDecodeError):
        return None
    found = VIEW_STAMP.fullmatch(lines[1]) if len(lines) > 1 else None
    return found.group(1) if found else None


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
    rows = [r for r in req["requests"] if r["source"] != QUESTION]   # 옛 판의 질문 요청 행은 질문으로 보인다(47-3)
    asked = questions_of(req)
    fixing = [r for r in rows if not is_generation(r)]
    making = [r for r in rows if is_generation(r)]
    lines = head_lines("%s 온톨로지 수정 요청서" % name, json_path)
    lines += table(("항목", "내용"), [("작성일", req["created"]), ("차수", "%d차" % req["edition"]),
                                     ("스킬 판본", req["skill_version"]),
                                     ("대상 검증 분석 결과", code(req["analysis"]) if req["analysis"] else NONE),
                                     ("수정 계획서", code(req["plan"]) if req["plan"] else NONE)])
    lines += ["", "## 1. 개요", "", "### 1.1 목적", "",
              "이 문서는 수정 요청서 JSON 원본에서 그린 읽기 전용 보기다. 생성 중 멈춤에서 받은 답, 검증 분석 뒤 받은 요청과 그 "
              "상태, 해결·삭제 기록을 요청 ID와 함께 담는다. 생성 중 멈춤에서 받은 「질문」과 스킬의 대답은 요청이 아니어서 "
              "3.4절에 질문 번호와 함께 따로 담는다. 질문 번호는 요청 ID와 같은 번호 줄에서 매긴다. 요청을 어떻게 고칠지는 같은 "
              "차수의 수정 계획서가 보인다.", "",
              "### 1.2 요청하는 법", "",
              "요청은 요청 적기와 계획 세우기로만 더하거나 바꾼다. 이 보기를 고쳐도 요청서에 반영되지 않고, 고친 보기는 계획대로 "
              "고치기를 시작할 때 막힌다. 계획을 세운 반영 전 요청은 요청 ID가 아니라 그 요청을 맡은 계획의 번호로 지운다. %s"
              % COMMAND_NOTE, ""]
    lines += table(("하려는 일", COMMAND_HEAD), REQUEST_WAYS) + ["", "## 2. 요청 요약", ""]
    groups = [("출처", s) for s in ("사람 요청", "검증 분석 결과 Error", "검증 분석 결과 Warning") + SOURCES[1:] if s != QUESTION]
    summary = [("전체", "요청", count(len(rows)))]
    summary += [(kind, value, count(sum(1 for r in rows if source_group(r["source"]) == value))) for kind, value in groups]
    summary += [("상태", s, count(sum(1 for r in rows if r["status"] == s))) for s in STATUSES]
    summary += [("반영 기록", "반영한 요청", count(len({a.get("id") for a in req["applied"] if isinstance(a, dict)})))]
    summary += [("질문", "생성 중 멈춤 질문", count(len(asked)))]
    lines += table(("구분", "값", "건수"), summary)
    lines += ["", "## 3. 요청과 질문 목록", "", "### 3.1 수정 단계 요청", ""]
    if fixing:
        lines += ["검증 분석 뒤 받은 요청을 요청 ID 차례로 모두 보인다. 기준은 요청을 받을 때 읽은 설계 리포트의 차수다.", ""]
    lines += table(("No.", "출처", "기준", "대상 키", "바꿀 내용", "근거", "상태", "보류 이유", "해결 제안", "해결·삭제 기록"),
                   [(r["id"], r["source"], "%d차" % r["basis"], r["target_key"], r["change"], r["reason"], r["status"],
                     r["hold_reason"], r["proposal"], records_text(r)) for r in sorted(fixing, key=lambda r: r["id"])])
    lines += ["", "### 3.2 생성 중 멈춤 요청", ""]
    if making:
        lines += ["생성 중 참고 문서 역할 가리기(①), 단계 끝 원천 확인·홉 수 상한(③~⑤), 설계안 확인(⑥) 멈춤에서 받은 답을 요청 ID "
                  "차례로 모두 보인다. 이 요청은 계획을 거치지 않고 생성이 바로 반영했다.", ""]
    lines += table(("No.", "출처", "기준", "멈춤", "대상 키", "바꿀 내용", "보인 선택지", "보인 기본값", "고른 값", "정한 쪽", "적용 상태"),
                   [(r["id"], r["source"], "%d차" % r["basis"], stop_text(r["stop"]), r["target_key"], r["change"],
                     (r["shown"] or {}).get("options"), (r["shown"] or {}).get("default"), r["chosen"], r["decided_by"],
                     r["applied_state"]) for r in sorted(making, key=lambda r: r["id"])])
    lines += ["", "### 3.3 반영 기록", ""]
    if req["applied"]:
        lines += ["앞 차수 수정 계획서나 생성부터 다시 하기로 반영한 요청이다. 반영한 요청은 3.1절에 다시 두지 않는다.", ""]
    lines += table(("요청 ID", "반영 차수", "계획서 차수", "계획 No."),
                   [(a["id"], "%d차" % a["applied_edition"], "%d차" % a["plan_edition"], a["plan_no"]) for a in req["applied"]])
    lines += ["", "### 3.4 생성 중 멈춤 질문", ""]
    if asked:
        lines += ["생성 중 멈춤에서 사람이 「질문」으로 물은 것과 스킬의 대답을 질문 번호 차례로 모두 보인다. 질문은 설계를 바꾸지 않아 "
                  "상태와 계획이 없다.", ""]
    lines += table(("No.", "기준", "멈춤", "물음", "대답"),
                   [(q["id"], "%d차" % q["basis"], stop_text(q["stop"]), q["question"], q["reply"]) for q in asked])
    lines += ["", "## 4. 후속 조치", ""] + table(("할 일", COMMAND_HEAD), request_actions(req))
    return "\n".join(lines) + "\n"


def stop_text(stop):
    return "%s(%s-%d)" % (stop["label"], stop["stop"], stop["seq"])


def request_actions(req):
    """요청서 보기 4절 후속 조치 행. 행마다 (사람에게 보일 할 일, 부를 명령)이다(작업목록 33-20)."""
    rows = req["requests"]
    regen = [r["id"] for r in rows if approved_regen(r)]
    holds = [r["id"] for r in rows if r["status"] in HOLDS and not approved_regen(r)]
    fixing = [r for r in rows if not is_generation(r) and r["status"] == NORMAL]
    out = []
    if regen:
        out.append(("생성부터 다시 하기로 승인한 요청(%s)이 있다. 같은 작업 폴더에서 생성부터 다시 한다." % ids_text(regen), code("--create")))
    bundles = hold_bundles(rows)
    for row in (r for r in rows if r["id"] in holds):
        if has_change_inputs(row):      # 바꿀 입력 칸이 있는 문서 보강 보류는 묶음마다 한 줄이고 묶음의 가장 앞 요청 자리에 둔다(작업목록 47-4)
            out += [bundle_action(keys, ids) for keys, ids in bundles if ids[0] == row["id"]]
            continue
        text, command = unlock(row)
        text, command = text + " 풀지 않고 지울 수도 있다.", "%s · 지우기 %s" % (command, code("--note --drop %d" % row["id"]))
        out.append(("요청 %d의 상태는 '%s'이다. %s" % (row["id"], row["status"], text), command))
    if fixing and not req["plan"]:
        out.append(("아직 수정 계획서가 없다. 요청 적기와 계획 세우기가 이 요청서로 계획을 세운다.", code("--note")))
    elif (fixing or holds) and req["plan"]:
        out.append(("계획과 다음 할 일은 수정 계획서 보기 `%s`에 있다." % view_path(req["plan"]), ""))
    return out


# 두 보기에서 부를 명령은 머리글이 「명령」인 표 칸에만 둔다. 앱은 이 칸을 걸러 내고 대화 실행은 함께 보인다(작업목록 33-20)
COMMAND_HEAD = "명령"
COMMAND_NOTE = "「%s」 칸은 대화 실행에서 부를 명령이다." % COMMAND_HEAD
DROP_PLAN_WAY = ("반영 전 계획을 지운다. 보류 요청 번호와 섞어 함께 지울 수도 있다", "`--note --drop <P-n> [<ID 또는 P-n> ...]`")
REQUEST_WAYS = (("요청을 더한다", "`--note <요청 문장>` · `--note --answers <고르기 데이터>`"),
                ("'보류(문서 보강 필요)' 요청을 바꿀 입력을 고친 뒤 푼다", "`--note --resolve <ID> [<ID> ...]`"),
                ("'보류(어긋남 승인 필요)'와 '보류(재생성 승인 필요)' 요청을 승인한다", "`--note --resolve <ID> [<ID> ...] --accept`"),
                ("같은 요청을 거절한다. 거절 이유는 글 파일로 줄 수 있다",
                 "`--note --resolve <ID> [<ID> ...] --reject` · `--reason-file <파일>`"),
                ("보류 요청을 지운다. 바꿀 입력이 틀린 보류 요청은 지운 뒤 다시 요청한다", "`--note --drop <ID> [<ID> ...]`"),
                DROP_PLAN_WAY)
PLAN_WAYS = (("정할 것에 답하거나 바꿀 것을 요청한다", "`--note <요청 문장>`"), DROP_PLAN_WAY,
             ("보류 요청을 푼다", "`--note --resolve <ID> [<ID> ...]`"),
             ("보류 요청을 지운다", "`--note --drop <ID> [<ID> ...]`"))
FEASIBILITY_ROWS = ((FEASIBLE, "지금 입력과 앞 계획으로 바뀔 모습이 하나로 정해진다.", "반영한다."),
                    (DECIDE, "고칠 방향이 둘 이상이거나 대상이나 새 값을 정하지 못했다. 4절에 정할 것을 적는다.",
                     "반영하지 않고 고치기 시작을 막는다."),
                    (CANNOT, "이 스킬의 범위나 규칙으로는 할 수 없다.", "반영하지 않고 고치기 시작을 막는다."),
                    (NOTHING, "고칠 것이 없다.", "반영하지 않는다."),
                    (DEFER, "사람이 다음 차수로 미루라고 답했다.", "반영하지 않고 요청을 다음 차수 요청서로 옮긴다."))
RELATION_ROWS = (("새로", "지금 계획의 다른 행과 이어지지 않는다."),
                 ("이어 고침 P-<n>", "P-<n>이 낸 모습 위에서 고친다. P-<n>을 먼저 반영한다."),
                 ("대체 P-<n>", "P-<n>의 계획을 이 행으로 바꾼다. P-<n>은 6절로 옮긴다."),
                 ("취소 P-<n>", "사람이 P-<n>의 계획을 지웠다. 이 행은 '할 일 없음'이고 P-<n>은 6절로 옮긴다."))


def unrecorded_cells(row):
    """'보류(문서 보강 필요)' 요청에서 record 가 남겼어야 할 칸 가운데 비었거나 12자 16진수가 아닌 칸(결정 301). 보류 묶음,
    보류 때 입력 해시, 바꿀 입력 칸이 있으면 바꿀 입력 해시다."""
    hex12 = lambda value: isinstance(value, str) and HEX12.fullmatch(value) is not None
    cells = [hold_key(row)] if row.get(hold_key(row)) is None else []
    if not hex12(row.get("hold_input_sha12")):
        cells.append("hold_input_sha12")
    if has_change_inputs(row) and not hex12(row.get("hold_change_sha12")):
        cells.append("hold_change_sha12")
    return cells


def has_change_inputs(row):
    """바꿀 입력 칸을 적은 '보류(문서 보강 필요)' 요청인가. 칸이 없거나 null 이면 결정 283 (가) 전에 기록한 보류다."""
    return row["status"] == NEED_DOC and isinstance(row.get("hold_change_inputs"), list)


def hold_bundles(requests):
    """바꿀 입력 칸이 있는 '보류(문서 보강 필요)' 요청을 바꿀 입력 열쇠(3절 No.와 '새 문서')마다 모은 묶음(작업목록 47-4). 그 열쇠의 문서를
    바꾸면 묶음의 요청을 한 호출로 함께 풀 수 있다. 묶은 요청이 같은 열쇠끼리는 한 묶음으로 합친다. [(열쇠 목록, 요청 ID 목록)]이고
    가장 앞 요청 ID, 열쇠 차례(No. 숫자 차례, '새 문서' 끝)로 놓는다."""
    order = lambda key: (key == NEW_DOC, int(key) if key != NEW_DOC else 0)
    members = {}
    for row in requests:
        if has_change_inputs(row):
            for key in row["hold_change_inputs"]:
                members.setdefault(key, set()).add(row["id"])
    merged = {}
    for key in sorted(members, key=order):
        merged.setdefault(tuple(sorted(members[key])), []).append(key)
    return sorted(((keys, list(ids)) for ids, keys in merged.items()), key=lambda b: (b[1][0], order(b[0][0])))


def change_how(keys, together=False):
    """바꿀 입력 열쇠가 keys 인 보류를 푸는 길."""
    nos, word = [x for x in keys if x != NEW_DOC], "함께 푼다" if together else "푼다"
    if nos and NEW_DOC in keys:
        return ("바꿀 입력(%s)을 고치거나 새 문서를 더한 뒤 %s. 다른 경로의 파일로 바꿨거나 새 문서를 더했으면 그 경로를 입력 경로 "
                "표기로 함께 준다." % (change_names(nos), word))
    if nos:
        return "바꿀 입력(%s)을 고친 뒤 %s. 다른 경로의 파일로 바꿨으면 그 경로를 입력 경로 표기로 함께 준다." % (change_names(nos), word)
    return "새 문서를 더한 뒤 그 경로를 입력 경로 표기로 주고 %s." % word


def bundle_line(keys, ids):
    """둘 이상 묶음의 「함께 풀 수 있다」 글. 명령은 넣지 않는다."""
    nos = [x for x in keys if x != NEW_DOC]
    when = ("바꿀 입력(%s)을 고쳤거나 새 문서를 더했으면" % change_names(nos) if nos and NEW_DOC in keys else
            "바꿀 입력(%s)을 고쳤으면" % change_names(nos) if nos else "새 문서를 더했으면 그 경로를 입력 경로 표기로 주고")
    return "%s 보류 요청(%s)을 함께 풀 수 있다." % (when, dotted(ids))


def resolve_command(ids):
    return "풀기 %s" % code("--note --resolve %s" % " ".join(str(i) for i in ids))


def bundle_action(keys, ids):
    """요청서 보기 4절의 묶음 줄. 혼자인 요청은 요청마다 그리던 글 그대로다."""
    head = "요청 %s의 상태는 '%s'이다. %s" % (dotted(ids), NEED_DOC, change_how(keys, len(ids) > 1))
    if len(ids) == 1:
        return ("%s 바꿀 입력이 보류 이유와 다르면 이 요청을 지운 뒤 다시 요청한다." % head,
                "%s · 지우기 %s" % (resolve_command(ids), code("--note --drop %d" % ids[0])))
    return ("%s 바꿀 입력이 보류 이유와 다른 요청은 지운 뒤 다시 요청한다." % head,
            "%s · 지우기 %s" % (resolve_command(ids), code("--note --drop <ID>")))


def unlock(row, bundles=()):
    """보류 요청이 풀리는 길. (사람에게 보일 글, 부를 명령)이고 글에는 명령을 넣지 않는다(작업목록 33-20). 바꿀 입력 칸이 있는 문서
    보강 보류는 그 요청이 든 묶음(hold_bundles)마다 풀기 명령을 두고, 둘 이상 묶음은 함께 풀 수 있다고 적는다(작업목록 47-4)."""
    resolve = "풀기 %s" % code("--note --resolve %d" % row["id"])
    if row["status"] == NEED_DOC:
        if not has_change_inputs(row):
            return "보류 이유대로 입력 문서를 바꾼 뒤 푼다.", resolve
        mine = [b for b in bundles if row["id"] in b[1]] or [(row["hold_change_inputs"], [row["id"]])]
        how = change_how(row["hold_change_inputs"]) + "".join(" " + bundle_line(*b) for b in mine if len(b[1]) > 1)
        return ("%s 바꿀 입력이 보류 이유와 다르면 이 요청을 지운 뒤 다시 요청한다." % how,
                "%s · 지우기 %s" % (" · ".join(resolve_command(ids) for _, ids in mine), code("--note --drop %d" % row["id"])))
    if approved_regen(row):
        return "승인했다. 같은 작업 폴더에서 생성부터 다시 한다.", code("--create")
    return ("승인하거나 거절한다.", "승인 %s · 거절 %s" % (code("--note --resolve %d --accept" % row["id"]),
                                                  code("--note --resolve %d --reject" % row["id"])))


def change_names(nos):
    """바꿀 입력 No. 목록을 「3절 No.1, No.7」로 적는다(결정 283 (가))."""
    return "3절 " + ", ".join("No.%s" % no for no in nos)


def base_by_no(base):
    """계획서 base.cq·base.inputs 가 입력 No. 글자 목록이면 True, 경로 목록(옛 계획서)이면 False, 섞였으면 None(결정 254)."""
    found = {bool(NO_TEXT.fullmatch(x)) for k in ("cq", "inputs") for x in base.get(k) or [] if isinstance(x, str)}
    return None if len(found) > 1 else found == {True}


def base_item(value, new=None):
    """계획서 보기의 base.cq·base.inputs 원소. 입력 No.는 'No.<n>'(새로 준 문서는 뒤에 경로), 옛 계획서의 경로는 코드 글자다."""
    if not NO_TEXT.fullmatch(value):
        return code(value)
    path = (new or {}).get(value) if isinstance(new, dict) else None
    return "No.%s(%s)" % (value, code(path)) if path else "No.%s" % value


def ask_lines(item, answer):
    """고르는 물음 한 건의 글(결정 276). 개별 확인 항목 글과 같은 꼬리표와 차례(질문, 질문 의도, 용어 풀이, 선택지마다 기호와
    이름과 추천 표시·영향·선택지 근거·장점·리스크, 추천, 추천 까닭, 답하는 법)의 Markdown 목록이다. 줄을 자르지 않는다."""
    choices = [c for c in item.get("choices") or [] if isinstance(c, dict)]
    recs = [r for r in item.get("recommend") or [] if isinstance(r, dict)]
    names = {c.get("id"): c.get("label") for c in choices}
    picked = {r.get("choice_id") for r in recs}
    out = ["- 질문: %s" % item.get("question"), "- 질문 의도: %s" % item.get("why"), "- 용어 풀이"]
    out += ["  - %s: %s" % (g.get("term"), g.get("meaning")) for g in item.get("glossary") or [] if isinstance(g, dict)]
    out.append("- 선택지")
    for c in choices:
        out += ["  - %s. %s%s" % (c.get("id"), c.get("label"), " (추천)" if c.get("id") in picked else ""),
                "    - 영향: %s" % c.get("effect"), "    - 선택지 근거: %s" % c.get("reason"),
                "    - 장점: %s" % c.get("pros"), "    - 리스크: %s" % c.get("risks")]
    if len(recs) == 1 and not str(recs[0].get("when") or "").strip():
        out.append("- 추천: %s. %s" % (recs[0].get("choice_id"), names.get(recs[0].get("choice_id"), "")))
    else:
        out.append("- 추천")
        out += ["  - %s: %s. %s" % (r.get("when"), r.get("choice_id"), names.get(r.get("choice_id"), "")) for r in recs]
    return out + ["- 추천 까닭: %s" % item.get("recommend_reason"), "- 답하는 법: %s" % answer]


def decision_lines(plan):
    """수정 계획서 4절 「결정할 것」 물음 글. 결정마다 계획 No. 소제목 아래에 ask_lines 를 그린다(결정 276). 답하는 법은 대화와 앱
    어느 쪽에서도 맞는 말로 적고, 「P-4 가」 같은 받는 형식은 7절 명령 칸에만 둔다(answer_command, 결정 383)."""
    out = []
    for d in sorted(plan["decisions"], key=lambda d: plan_key(d["plan_no"])):
        free = "그 질문에 쓸 상한을 홉 수 하나로 적습니다" if is_hop_decision(d) else "바라는 처리를 문장으로 적습니다"
        out += ["### %s" % d["plan_no"], ""] + ask_lines(d, "정할 것마다 선택지 하나를 골라 답합니다. 「직접 입력」이면 %s" % free) + [""]
    return out


def is_hop_decision(d):
    """결정할 것 d 가 질문의 홉 수 상한을 묻는 행인가(대상 열쇠 '홉 수:<CQ 번호>')."""
    return hop_target(d) is not None


def answer_command(plan):
    """4절의 정할 것에 답하는 명령 칸 글. 받는 형식은 `--note` 뒤에 계획 No.와 선택지 기호이고(결정 66), 보기는 이 계획의 정할 것을
    모두 넣어 그린다. 홉 수를 묻는 정할 것의 「직접 입력」은 기호 뒤에 '<k>홉'을 붙인다(결정 291 (가))."""
    decisions = sorted(plan["decisions"], key=lambda d: plan_key(d["plan_no"]))

    def mark(d, label=None):
        return next((c["id"] for c in d["choices"] if label is None or c.get("label") == label), None)
    shown = ["보기 " + code("--note " + ", ".join("%s %s" % (d["plan_no"], mark(d)) for d in decisions))]
    hops = ["%s %s, 3홉" % (d["plan_no"], mark(d, "직접 입력")) for d in decisions if is_hop_decision(d) and mark(d, "직접 입력")]
    if hops:
        shown.append("「직접 입력」이면 " + code("--note " + ", ".join(hops)))
    return "%s(%s)" % (code("--note <요청 문장>"), ", ".join(shown))


def hold_lines(req):
    """답을 기다리는 승인 필요 보류 요청(승인 전 '보류(어긋남 승인 필요)'와 '보류(재생성 승인 필요)')의 물음 글(결정 276)."""
    out = []
    for r in sorted(req["requests"], key=lambda r: r["id"]):
        if isinstance(r.get("ask"), dict) and (r["status"] == NEED_OK or (r["status"] == NEED_REGEN and not approved_regen(r))):
            out += ["### 요청 %d" % r["id"], ""] + ask_lines(r["ask"], "'가'는 승인, '나'는 거절로 답합니다") + [""]
    return out


def hop_pick_text(pick):
    """계획 행 hop_pick 의 보기 글(결정 285). 보기 「Q1 홉 수 상한: 직접 입력 3홉」."""
    key = dri.read_key(dri.clean(str(pick.get("target") or ""))) or (None, pick.get("target"))
    return "%s 홉 수 상한: %s %s홉" % (key[1], pick.get("chosen"), pick.get("hops"))


def render_plan(plan, req, json_path, unpicked=()):
    """unpicked 는 PlanCase.unpicked() 의 막는 행이다. 있으면 7절이 그 지적을 골라야 고칠 수 있다고 보인다(작업목록 33-13-1)."""
    name = OWN_NAME.fullmatch(nfc(os.path.basename(json_path))).group(1)
    base, rows, past = plan["base"], sorted(plan["plans"], key=lambda r: plan_key(r["plan_no"])), plan["past_plans"]
    holds = sorted((r for r in req["requests"] if r["status"] in HOLDS), key=lambda r: r["id"])
    bundles = hold_bundles(req["requests"])
    lines = head_lines("%s 온톨로지 수정 계획서" % name, json_path)
    lines += table(("항목", "내용"), [("작성일", plan["created"]), ("차수", "%d차" % plan["edition"]),
                                     ("스킬 판본", plan["skill_version"]), ("대상 수정 요청서", code(plan["request_file"])),
                                     ("기준 설계 리포트", code(base["design_report"])), ("기준 정의 문서", code(base["definition"])),
                                     ("기준 검증 분석 결과", code(base["analysis"])),
                                     ("CQ 문서", ", ".join(base_item(p, base.get("new_inputs")) for p in base["cq"])),
                                     ("입력 문서", ", ".join(base_item(p, base.get("new_inputs")) for p in base["inputs"])),
                                     ("계획 회차", "%d회" % plan["plan_round"])])
    lines += ["", "## 1. 개요", "", "### 1.1 목적", "",
              "이 문서는 수정 계획서 JSON 원본에서 그린 읽기 전용 보기다. 같은 차수 수정 요청서의 수정 단계 요청을 어떻게 고칠지, "
              "고칠 수 있는지, 영향 범위와 바뀔 모습, 앞 계획과의 관계를 보인다. 계획대로 고치기는 이 계획서대로 고친다.", "",
              "### 1.2 판단 기준", "", "수정 가능 여부는 아래 다섯 값 가운데 하나다.", ""]
    lines += table(("값", "뜻", "고치기 처리"), FEASIBILITY_ROWS)
    lines += ["", "앞 계획과의 관계는 아래 네 값 가운데 하나다.", ""] + table(("값", "뜻"), RELATION_ROWS)
    lines += ["", "### 1.3 계획을 고치는 법", "",
              "계획은 요청 적기와 계획 세우기로만 고친다. 정할 것의 답과 바꿀 것은 새 요청으로 주고, 반영 전 계획은 계획 번호로 "
              "지우며, 보류 요청은 풀거나 지운다. 이 보기나 JSON을 손으로 고치면 계획 기준 확인 값과 맞지 않아 계획대로 고치기를 시작할 때 막힌다. %s"
              % COMMAND_NOTE, ""]
    lines += table(("하려는 일", COMMAND_HEAD), PLAN_WAYS) + ["", "## 2. 계획 요약", ""]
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
    picked = [r for r in rows if isinstance(r.get("hop_pick"), dict)]
    if picked:
        lines += ["", "아래 계획 행은 ①을 거치지 않는 차수의 홉 수 「결정할 것」 답을 반영한다. ⑥ 설계안 확인 앞과 검증 분석 앞 단계 끝 검사는 이 고른 값과 상한으로 설계 "
                  "리포트 5.1절 홉 수 상한 칸을 다시 계산한다.", ""]
        lines += table(("계획 No.", "대상", "고른 값과 상한"),
                       [(r["plan_no"], r["hop_pick"]["target"], hop_pick_text(r["hop_pick"])) for r in picked])
    if plan["no_change"]:
        lines += ["", "아래 요청은 계획 행 없이 끝냈다.", ""]
        lines += ["- 요청 %d. %s" % (n["request_id"], n["note"]) for n in sorted(plan["no_change"], key=lambda n: n["request_id"])]
    lines += ["", "## 4. 결정할 것", ""]
    decisions = sorted(plan["decisions"], key=lambda d: plan_key(d["plan_no"]))
    if decisions:
        lines += ["3절 '결정 필요' 행마다 물음을 보인다. 답은 다음 요청으로 준다.", ""] + decision_lines(plan)
    else:
        lines += [NONE]
    lines += ["", "## 5. 보류 요청", ""]
    if holds:
        lines += ["수정 요청서의 보류 요청을 요청 ID 차례로 모두 보인다. 보류 요청은 계획 행이 없다. '보류(재생성 승인 필요)' "
                  "요청의 보류 이유에는 다시 가린 역할과 근거, ①부터 다시 해야 하는 이유가 있다.", ""]
    lines += table(("요청 ID", "상태", "대상 키", "보류 이유", "풀리는 길", COMMAND_HEAD, "해결 제안"),
                   [(r["id"], r["status"], r["target_key"], r["hold_reason"]) + unlock(r, bundles) + (r["proposal"],) for r in holds])
    asked = hold_lines(req)
    if asked:
        lines += ["", "답을 기다리는 승인 필요 보류 요청마다 물음을 보인다.", ""] + asked
    lines += ["", "## 6. 지난 계획", ""]
    if past:
        lines += ["3절에서 대체·취소·다시 계획으로 끝난 행과, 앞 차수 계획서에서 반영한 행을 보인다. 반영한 행의 계획 No.는 앞 차수 "
                  "계획서의 번호다.", ""]
    lines += table(("계획 No.", "요청 No.", "수정 가능 여부", "바뀔 모습", "끝난 까닭", "끝낸 계획 No."),
                   [(past_number(p), " · ".join(str(i) for i in p["request_ids"]), p["feasibility"], p["after"], p["ended"],
                     ended_by_text(p)) for p in past])
    lines += ["", "## 7. 후속 조치", ""] + table(("할 일", COMMAND_HEAD), plan_actions(plan, req, unpicked))
    return "\n".join(lines) + "\n"


def past_number(row):
    m = APPLY_MARK.fullmatch(row["ended_by"]) if row["ended"] == REFLECTED else None
    return "%d차 %s" % (int(m.group(1)) - 1, row["plan_no"]) if m else row["plan_no"]


def ended_by_text(row):
    """6절 끝낸 계획 No. 칸. '반영' 행의 ended_by(--apply <N>차)는 사람용 칸이라 명령 없이 그린다(작업목록 33-20-1)."""
    m = APPLY_MARK.fullmatch(row["ended_by"]) if row["ended"] == REFLECTED else None
    return "%s차 계획대로 고치기" % m.group(1) if m else row["ended_by"]


def plan_actions(plan, req, unpicked=()):
    """계획서 보기 7절 후속 조치 행. 행마다 (사람에게 보일 할 일, 부를 명령)이다(작업목록 33-20). 고르지 않은 지적이 ⑦에서
    계획대로 고치기를 막으면 「계획대로 고칠 수 있다」 대신 그 지적을 골라야 한다고 보인다(작업목록 33-13-1)."""
    rows, requests = plan["plans"], req["requests"]
    regen = [r["id"] for r in requests if approved_regen(r)]
    holds = [r["id"] for r in requests if r["status"] in HOLDS and not approved_regen(r)]
    planned = {i for r in rows + [p for p in plan["past_plans"] if p["ended"] != REFLECTED] for i in r["request_ids"]}
    planned |= {n["request_id"] for n in plan["no_change"]}
    unplanned = [r["id"] for r in requests if r["status"] == NORMAL and not is_generation(r) and r["id"] not in planned]
    kinds = {r["feasibility"] for r in rows}
    out = []
    ask = code("--note <요청 문장>")
    if regen:
        out.append(("생성부터 다시 하기로 승인한 요청(%s)이 있다. 같은 작업 폴더에서 생성부터 다시 한다. 그동안 계획대로 고치기는 "
                    "시작하지 않는다." % ids_text(regen), code("--create")))
    if unplanned:
        out.append(("계획이 없는 요청(%s)이 있다. 요청 적기와 계획 세우기가 계획을 세운다." % ids_text(unplanned), code("--note")))
    if DECIDE in kinds:
        out.append(("4절의 정할 것에 답해야 한다.", answer_command(plan)))
    if CANNOT in kinds:
        nos = sorted((r["plan_no"] for r in rows if r["feasibility"] == CANNOT), key=plan_key)
        out.append(("'수정 불가' 계획을 지우거나 그 요청을 바꿔야 한다.", "%s · 지우기 %s" % (ask, code("--note --drop %s" % " ".join(nos)))))
    if holds:
        out.append(("보류 요청(%s)이 있다. 보류 이유대로 입력을 바꾸거나 승인·거절을 정한 뒤 풀거나 지울 수 있다." % ids_text(holds),
                    "풀기 %s · 지우기 %s" % (code("--note --resolve <ID>"), code("--note --drop <ID>"))))
        out += [(bundle_line(keys, ids), resolve_command(ids)) for keys, ids in hold_bundles(requests) if len(ids) > 1]
    if unpicked:
        out.append((UNPICKED_TODO % ", ".join("%s(%s)" % (u["지적"], u["규칙"]) for u in unpicked), code(UNPICKED_COMMAND)))
    if FEASIBLE in kinds and not regen and not unplanned and not unpicked and not kinds & set(BLOCKING):
        out.append(("계획대로 고칠 수 있다.", code("--apply")))
    return out or [("반영할 계획 행이 없다. 고칠 것이 있으면 요청한다.", ask)]


def write_views(req, req_path, plan=None, plan_path=None, unpicked=()):
    """두 보기를 그려 쓰고 쓴 경로 목록을 돌려준다."""
    written = []
    if write_text(view_path(req_path), render_request(req, req_path)):
        written.append(view_path(req_path))
    if plan is not None and write_text(view_path(plan_path), render_plan(plan, req, plan_path, unpicked)):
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
        for key in ("requests", "questions", "applied"):   # 질문 번호도 요청 ID 와 같은 번호 줄이다(47-3)
            used += [r.get("id") for r in req.get(key) or [] if isinstance(r, dict) and is_int(r.get("id"), 1)]
    return max(used) + 1


def directive_faults(row, folder_path, where):
    """사전 지시로 추천이 하나로 정해지지 않은 항목을 정한 새 생성 중 요청은 보인 근거를 NOT_SINGLE_GROUNDS 로 적고 보인 선택지에
    그 항목의 선택지를 모두 적는다. 12절이 대상·선택지·근거 칸으로 그 사실을 보인다(작업목록 33-19, 사용자 확인 2026-12-14 「가」).
    항목은 그 요청의 멈춤 질문 파일에서 찾고(stop_item), 찾지 못하면 근거와 정한 쪽만 맞춰 본다."""
    shown = row.get("shown") if isinstance(row.get("shown"), dict) else {}
    grounds = str(shown.get("grounds") or "").strip().strip("「」").strip()
    directed = str(row.get("decided_by") or "") == REST_DECIDED + "사전 지시"
    if not directed:
        return [fault(join(where, "decided_by"), "보인 근거가 '%s'인 요청의 정한 쪽은 '%s사전 지시'이다"
                      % (NOT_SINGLE_GROUNDS, REST_DECIDED))] if grounds == NOT_SINGLE_GROUNDS else []
    item = stop_item(folder_path, row)
    if item is None:
        return []
    if cdr.rest_pick(item) is not None:
        return [fault(join(where, "shown.grounds"), "추천이 하나로 정해지는 항목이다. 보인 근거를 '%s'로 두지 않고 추천대로 정한다"
                      % NOT_SINGLE_GROUNDS)] if grounds == NOT_SINGLE_GROUNDS else []
    out = []
    if grounds != NOT_SINGLE_GROUNDS:
        out.append(fault(join(where, "shown.grounds"), "사전 지시로 추천이 하나로 정해지지 않은 항목을 정한 요청의 보인 근거는 '%s'이다"
                         % NOT_SINGLE_GROUNDS))
    options = str(shown.get("options") or "")
    missing = [str(c.get("label")) for c in item.get("choices") or [] if isinstance(c, dict) and str(c.get("label") or "") not in options]
    if missing:
        out.append(fault(join(where, "shown.options"), "보인 선택지에 그 항목이 받는 선택지를 모두 적는다", 빠진_선택지=missing))
    return out


def stop_item(folder_path, row):
    """요청 행 stop·seq 의 멈춤 질문 파일(<이름>-멈춤-<stop>-<seq>.json)에서 대상 열쇠가 같은 지금 항목이나 남은 항목. 없으면 None."""
    mark = row.get("stop") if isinstance(row.get("stop"), dict) else {}
    want, key = (str(mark.get("stop")), str(mark.get("seq"))), cdr.key_text(row.get("target_key"))
    if key is None or not os.path.isdir(folder_path):
        return None
    for name in sorted(os.listdir(folder_path)):
        m = cdr.STOP_NAME.match(unicodedata.normalize("NFC", name))
        if not (m and (m.group(2), m.group(3)) == want):
            continue
        try:
            with open(os.path.join(folder_path, name), encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            hit = next((i for _, i in cdr.item_rows(data) if isinstance(i, dict) and cdr.key_text(i.get("key")) == key), None)
            if hit is not None:
                return hit
    return None


ANSWER_REASON = "사람 요청(까닭 미기재)"
UNREAD_TARGET = "해석 필요"   # 대상을 정하지 못한 요청의 대상 키
S1_TARGET = "① 역할 판정과 필수 CQ 기준"   # ① 큰 답 '가' 요청의 대상. 12절에 그리지 않는다
BIG_OPTIONS = ", ".join("%s. %s" % (k, v.split(":", 1)[0]) for k, v in cdr.BIG_ANSWERS.items())
BATCH_SECTIONS = {"개념": "6.1절", "관계": "7절"}   # 일괄 확인 항목 열쇠 머리 → 보인 근거의 절. 'N절 No.' 열쇠는 그 절이다
ANSWER_LEFT = "행으로 만들지 않은 답"
ASK_WORD = "질문"   # 생성 중 멈춤의 낱말 답 「질문」. 요청 행이 아니라 질문 행으로 적는다(작업목록 47-3)
assert ASK_WORD in cdr.ACCEPT_WORDS


def stop_label(mark, item):
    """요청 stop.label. ①·⑥은 정한 이름이고, ③~⑤ 끝 멈춤은 항목의 layer 가 STAGE_LABELS 에 있으면 그 글, 그 멈춤이 받는 이름이
    하나뿐이면 그 이름이다. 아니면 None 이다(⑤ 끝은 원천 확인과 홉 수 상한 두 이름이라 layer 로 가린다)."""
    if mark == "s1":
        return og.UNLISTED_STOP
    if mark == "s6":
        return SIX_LABEL
    allowed = STAGE_LABELS.get(mark, ())
    layer = str((item or {}).get("layer") or "")
    return layer if layer in allowed else allowed[0] if len(allowed) == 1 else None


def choice_text(c):
    return "%s. %s" % (c.get("id"), c.get("label"))


def item_shown(item, grounds):
    """개별 확인 항목 요청의 보인 값. 선택지는 항목의 선택지 모두, 기본값은 조건 없는 추천 하나(rest_pick)이고 없으면 '해당 없음'이다."""
    choices = [c for c in item.get("choices") or [] if isinstance(c, dict)]
    pick = cdr.rest_pick(item)
    return {"options": ", ".join(choice_text(c) for c in choices), "default": choice_text(pick) if pick else NONE,
            "grounds": grounds}


def answer_rows(folder, name, n, answers_path):
    """답 파일에서 수정 요청서 행을 만든다(작업목록 33-21 안 2). (만든 행 목록, 행으로 만들지 않은 답 목록, (멈춤 표지, 회차))를 돌려준다.
    만드는 답은 ①·⑥ 큰 답 '가', 「남은 항목 추천대로」, 값·파일·글을 받지 않고 사람만 고르는 선택지(og.human_only)도 아닌
    개별 확인 항목 선택지다. 그 밖의 답(나·다·처음부터·중단, 「직접 입력」, 값·파일을 받는 선택지, 고쳐서 경로를 만듦)은
    모델이 요청 행을, 「질문」은 질문 행을 써서 --rows 로 함께 준다. 멈춤 질문 파일은 같은 폴더의 <이름>-멈춤-<stop>-<seq>.json 이다."""
    env = load_json(answers_path, "답 파일을")
    if not isinstance(env.get("rows"), list):
        raise Stop(PLAN_INPUT, "답 파일에 rows 목록이 없다", detail={"파일": answers_path})
    mark, seq = env.get("stop"), env.get("seq")
    if mark == cdr.BOUNDARY:
        raise form_stop("단계 사이 멈춤의 답은 수정 요청서에 적지 않는다", [fault("stop", "단계 사이 멈춤(%s)의 답은 실행을 이어 갈지만 정한다. "
                        "'progress.py start <boundary.next>'로 다음 걸음을 연다" % cdr.BOUNDARY, 적힌_값=cdr.BOUNDARY)])
    stop_path = os.path.join(folder.path, "%s-멈춤-%s-%s.json" % (name, mark, seq))
    if not os.path.isfile(stop_path):
        raise Stop(PLAN_INPUT, "답 파일의 stop·seq 가 가리키는 멈춤 질문 파일을 찾지 못했다", detail={"파일": stop_path})
    stop = load_json(stop_path, "멈춤 질문 파일을")
    report = folder.get("설계 리포트", n)
    if not report:
        raise Stop(PLAN_INPUT, "요청서 차수의 설계 리포트가 작업 폴더에 없다", detail={"차수": n})
    rep = read_design_report(report)
    items = {cdr.answer_key(i.get("key")): i for _, i in cdr.item_rows(stop) if isinstance(i, dict)}

    def row(key, label, change, shown, chosen, decided, memo=None):
        return {"source": "멈춤 답", "basis": n, "target_key": key, "change": change,
                "reason": memo.strip() if isinstance(memo, str) and memo.strip() else ANSWER_REASON, "status": NORMAL,
                "hold_reason": None, "proposal": None, "stop": {"stop": mark, "seq": seq, "label": label}, "shown": shown,
                "chosen": chosen, "before": None, "after": None, "chained": None, "decided_by": decided, "applied_state": "적용"}

    made, left, answered = [], [], set()
    for i, a in enumerate(env["rows"]):
        a = a if isinstance(a, dict) else {}
        key, choice = cdr.key_text(a.get("key")), a.get("choice_id")
        item = items.get(cdr.answer_key(a.get("key"))) if key else None
        if item is not None:
            answered.add(cdr.key_text(item.get("key")))
        if not key and choice == "가" and mark in ("s1", "s6"):
            if mark == "s1":
                made.append(row(S1_TARGET, og.UNLISTED_STOP, "답 '가'(이상 없음). ① 역할 판정과 필수 CQ 기준을 보인 그대로 확정한다",
                                {"options": BIG_OPTIONS, "default": NONE, "grounds": "설계 리포트 3절, 4절"}, "가", "사람 · 답 파일",
                                a.get("memo")))
                continue
            keys = cdr.batch_keys(rep)
            if not keys:        # 일괄 확인 항목이 없으면 일괄 승인 요청의 대상을 정할 수 없다
                left.append({"행": i, "열쇠": "", "고른 값": choice})
                continue
            sections = list(dict.fromkeys(BATCH_SECTIONS.get(k.split(":", 1)[0]) or k.split(" ", 1)[0] for k in keys))
            made.append(row(", ".join(keys), SIX_LABEL, "답 '가'(이상 없음). 설계안 확인에서 목록으로 보인 일괄 확인 항목 %d건을 보인 "
                            "그대로 승인한다" % len(keys),
                            {"options": BIG_OPTIONS, "default": NONE, "grounds": "설계 리포트 " + ", ".join(sections)},
                            "가", "사람 · " + BATCH_TAIL, a.get("memo")))
            continue
        if not key and choice == cdr.REST:
            continue        # 사람이 같은 답에서 정한 항목을 뺀 뒤 아래에서 만든다
        pick = next((c for c in (item or {}).get("choices") or [] if isinstance(c, dict) and c.get("id") == choice), None)
        label = stop_label(mark, item)
        if (pick is None or label is None or pick.get("takes", "none") != "none" or og.human_only(str(pick.get("label", "")))
                or not cdr.blank(a.get("free_text"))):
            left.append({"행": i, "열쇠": key or "", "고른 값": choice})
            continue
        made.append(row(key, label, "%s 물음의 답 '%s'" % (item.get("title") or key, choice_text(pick)),
                        item_shown(item, str(item.get("evidence") or NONE)), pick.get("label"), "사람 · 답 파일", a.get("memo")))
    if any(isinstance(a, dict) and cdr.blank(a.get("key")) and a.get("choice_id") == cdr.REST for a in env["rows"]):
        held = set(cdr.rest_held(stop)) | set(cdr.recheck_keys(rep, stop))
        for _, item in cdr.item_rows(stop):
            key = cdr.key_text(item.get("key"))
            pick = cdr.rest_pick(item)
            label = stop_label(mark, item)
            if not key or key in answered or key in held or pick is None or label is None:
                continue
            grounds = str(item.get("evidence") or NONE) if cdr.unlisted_target(key) else REST_GROUNDS
            made.append(row(key, label, "「%s」로 %s 물음의 답을 추천 선택지 '%s'에 맞춰 정했다"
                            % (cdr.REST, item.get("title") or key, choice_text(pick)),
                            item_shown(item, grounds), pick.get("label"), REST_DECIDED + "답 파일"))
    return made, left, (mark, seq)


def cmd_add(args):
    req_path = os.path.abspath(args.request_json)
    name, n = own_name(req_path, "요청")
    folder_path = os.path.dirname(req_path)
    ensure_no_old(folder_path)
    folder = Folder(folder_path, name)
    ensure_carried(folder)
    if not (args.rows or args.answers):
        raise Stop(PLAN_INPUT, "더할 행이 없다. '--answers <답 파일>'이나 '--rows <행 JSON 파일>'을 준다")
    rows = load_rows(args.rows) if args.rows else []
    made, left, (mark, seq) = answer_rows(folder, name, n, args.answers) if args.answers else ([], [], (None, None))
    if left and not args.rows:
        raise form_stop("답 파일에 스크립트가 요청 행으로 만들지 못하는 답이 있어 더하지 않았다",
                        [fault("답 파일 rows[%d]" % x["행"], "이 답의 행은 모델이 써서 '--rows'로 함께 준다", 열쇠=x["열쇠"],
                               고른_값=x["고른 값"]) for x in left],
                        hint="그 답의 요청 행(「질문」이면 질문 행)만 행 JSON 파일에 써서 '--answers'와 '--rows'를 함께 주어 다시 "
                             "부른다")
    asks = [x for x in left if x["고른 값"] == ASK_WORD] if mark in GEN_MARKS else []
    given = sum(1 for r in rows if isinstance(r, dict) and "question" in r and isinstance(r.get("stop"), dict)
                and (r["stop"].get("stop"), r["stop"].get("seq")) == (mark, seq))
    if given < len(asks):       # 관문 48 결함 1. 질문 행이 모자라면 물음이 요청으로 적히거나 요청서에서 사라진다
        raise form_stop("답 파일의 「%s」 답을 적은 질문 행이 모자라 더하지 않았다" % ASK_WORD,
                        [fault("답 파일 rows[%d]" % x["행"], "「%s」 답은 같은 멈춤(%s)·회차(%s)의 질문 행({basis, stop, question, reply})"
                               "으로 적어 '--rows'로 함께 준다. 「%s」 답은 %d건이고 이 멈춤·회차의 질문 행은 %d건이다"
                               % (ASK_WORD, mark, seq, ASK_WORD, len(asks), given), 열쇠=x["열쇠"], 고른_값=ASK_WORD) for x in asks],
                        hint="「%s」 답마다 질문 행 하나를 행 JSON 파일에 써서 '--answers'와 '--rows'를 함께 주어 다시 부른다. 요청 행으로 "
                             "적지 않는다" % ASK_WORD)
    mine = {(r["stop"]["seq"], r["target_key"]) for r in made}
    twice = [i for i, r in enumerate(rows) if isinstance(r, dict) and isinstance(r.get("stop"), dict)
             and (r["stop"].get("seq"), r.get("target_key")) in mine]
    if twice:
        raise form_stop("답 파일에서 만든 요청과 겹치는 행이 있어 더하지 않았다",
                        [fault("rows[%d]" % i, "답 파일에서 스크립트가 만든 요청과 대상·회차가 같다. 이 행을 뺀다") for i in twice])
    said = [quoted(r["change"]) for r in rows if isinstance(r, dict) and r.get("source") == HUMAN and is_text(r.get("change"))]
    if said and all(cancel_sentence(part) for s in said for part in s.split(" / ")):
        raise form_stop("계획 번호와 「%s」만 적은 문장이라 요청으로 더하지 않았다" % CANCELLED,
                        [fault("rows", "이 문장은 'drop <요청서 JSON> --sentence \"%s\"'로 지운다" % s) for s in said],
                        hint="요청 행을 쓰지 않고 '형식 어긋남'에 적힌 명령으로 지운다")
    rows = made + rows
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
    faults, hidden, fresh, asked = [], [], [], []
    # 결정 311 (다). 생성 중 요청과 질문의 기준 차수는 같은 요청서의 앞 생성 중 요청·질문 기준 차수보다 작지 않다
    top = max((r["basis"] for r in req["requests"] + (req.get("questions") or [])
               if isinstance(r, dict) and (is_generation(r) or "question" in r) and is_int(r.get("basis"), 1)), default=None)
    for i, raw in enumerate(rows):
        where = "rows[%d]" % i
        if not isinstance(raw, dict):
            faults.append(fault(where, "객체가 아니다"))
            continue
        if isinstance(raw.get("stop"), dict) and raw["stop"].get("stop") == cdr.BOUNDARY:
            faults.append(fault(join(where, "stop.stop"), "단계 사이 멈춤(%s)의 답은 실행을 이어 갈지만 정하므로 수정 요청서에 적지 "
                                "않는다. 이 행을 빼고 'progress.py start <boundary.next>'로 다음 걸음을 연다" % cdr.BOUNDARY,
                                적힌_값=cdr.BOUNDARY))
            continue
        if "question" in raw:       # 생성 중 멈춤 「질문」의 질문 행(작업목록 47-3)
            if "id" in raw:
                faults.append(fault(join(where, "id"), "질문 번호는 스크립트가 매긴다. 행에 적지 않는다"))
            for key in raw:
                if key not in QUESTION_ROW:
                    faults.append(fault(join(where, key), "질문 행에 없는 칸이다. 질문 행은 basis·stop·question·reply 넷이다"))
            row = {"id": first + len(fresh) + len(asked)}
            row.update({key: raw.get(key) for key in ("basis", "stop", "question", "reply")})
            for key in ("question", "reply"):
                cleaned = mask_value(row[key])
                if cleaned != row[key]:
                    hidden.append({"질문 번호": row["id"], "칸": key, "패턴": found_patterns(row[key])})
                    row[key] = cleaned
            question_row_faults(row, where, n, faults)
            if top is not None and is_int(row.get("basis"), 1) and row["basis"] < top:
                faults.append(fault(join(where, "basis"), "질문의 기준 차수가 같은 요청서의 앞 생성 중 요청·질문 기준 차수(%d차)보다 "
                                    "작다. 이번 생성의 차수를 적는다" % top, 적힌_값=row["basis"]))
            if is_int(row.get("basis"), 1):
                top = max(top or 0, row["basis"])
            asked.append(row)
            continue
        if raw.get("source") == QUESTION or raw.get("reply") is not None:
            faults.append(fault(join(where, "source" if raw.get("source") == QUESTION else "reply"),
                                "생성 중 멈춤의 「질문」은 요청 행이 아니라 질문 행({basis, stop, question, reply})으로 적는다. "
                                "물음은 question 의 「」 안에, 스킬의 대답은 reply 에 둔다"))
            continue
        if "reply" in raw:
            faults.append(fault(join(where, "reply"), "reply 칸은 옛 판(작업목록 47-3 앞) 요청 행에만 있다. 새 요청 행에는 적지 않는다"))
            continue
        if isinstance(raw.get("stop"), dict) and raw.get("chosen") == ASK_WORD:
            faults.append(fault(join(where, "chosen"), "생성 중 멈춤의 낱말 답 「%s」은 요청 행이 아니라 질문 행({basis, stop, question, "
                                "reply})으로 적는다. 물음은 question 의 「」 안에, 스킬의 대답은 reply 에 둔다" % ASK_WORD, 적힌_값=ASK_WORD))
            continue
        if "id" in raw:
            faults.append(fault(join(where, "id"), "요청 ID는 스크립트가 매긴다. 행에 적지 않는다"))
        for key in raw:
            if key in SCRIPT_OWNED:
                faults.append(fault(join(where, key), "스크립트가 채우는 칸이다. 행에 적지 않는다"))
            elif key not in REQUEST_ROW:
                faults.append(fault(join(where, key), "계약에 없는 칸이다"))
        # 새 요청은 입력 No. 형식 행이다(결정 254·301). 보류 칸과 바꿀 입력 해시는 record 가 채우므로 null 로 둔다
        row = {key: raw.get(key, [] if key == "resolutions" else None) for key in REQUEST_ROW
               if key not in ("hold_input_paths", "hold_new_inputs", "reply")}
        row["id"] = first + len(fresh) + len(asked)
        if raw.get("status") == NEED_DOC and raw.get("hold_change_inputs") is None:
            faults.append(fault(join(where, "hold_change_inputs"),
                                "'보류(문서 보강 필요)'로 더하는 요청에는 바꿀 입력(hold_change_inputs)을 적는다"))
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
        if is_generation(row):      # 결정 311 (나)·(다). 이번에 더하는 새 행에만 건다(옛 행은 request_row_faults 가 그대로 받는다)
            grounds = (row.get("shown") or {}).get("grounds") if isinstance(row.get("shown"), dict) else None
            if (isinstance(grounds, str) and grounds.strip().strip("「」").strip() == REST_GROUNDS
                    and not str(row.get("decided_by") or "").startswith(REST_DECIDED)):
                faults.append(fault(join(where, "decided_by"), "보인 근거가 '%s'인 요청의 정한 쪽은 '%s<답이 온 길>'이다"
                                    % (REST_GROUNDS, REST_DECIDED)))
            if (str(row.get("decided_by") or "") == REST_DECIDED + "답 파일" and not cdr.unlisted_target(row.get("target_key"))
                    and not (isinstance(grounds, str) and grounds.strip().strip("「」").strip() == REST_GROUNDS)):
                faults.append(fault(join(where, "shown.grounds"), "정한 쪽이 '%s답 파일'인 요청(「%s」로 정한 항목)의 보인 근거는 "
                                    "'%s'이다" % (REST_DECIDED, REST_GROUNDS, REST_GROUNDS)))
            faults += directive_faults(row, folder_path, where)
            if top is not None and is_int(row.get("basis"), 1) and row["basis"] < top:
                faults.append(fault(join(where, "basis"), "생성 중 요청의 기준 차수가 같은 요청서의 앞 생성 중 요청 기준 차수(%d차)보다 "
                                    "작다. 이번 생성의 차수를 적는다" % top, 적힌_값=row["basis"]))
            if is_int(row.get("basis"), 1):
                top = max(top or 0, row["basis"])
        fresh.append(row)
    if faults:
        raise form_stop("수정 요청서에 더할 행의 형식이 맞지 않아 더하지 않았다", faults)
    req["requests"].extend(fresh)
    if asked:
        req["questions"] = list(req.get("questions") or []) + asked
    for rid, basis in fill_basis(req, folder, fresh):
        faults.append(fault("rows", "기준 차수의 설계 리포트가 작업 폴더에 없다", 요청_ID=rid, 기준=basis))
    faults += fill_cq_hash(req, folder, fresh)
    faults += prefixed(option_basis_faults({"requests": fresh}, folder), "수정 요청서")
    faults += prefixed(request_faults(req, n, coverage=not faults), "수정 요청서")
    if faults:
        raise form_stop("수정 요청서에 더할 행의 형식이 맞지 않아 더하지 않았다", faults)
    written = [req_path] if write_json(req, req_path) else []
    written += write_views(req, req_path)
    ids, qids = [r["id"] for r in fresh], [q["id"] for q in asked]
    detail = {"매긴 ID": ids, "매긴 질문 번호": qids, "기준이 다른 행": basis_differs(req, folder), "가린 개인정보": hidden,
              "요청서": req_path, "쓴 파일": written}
    if args.answers:
        detail["답 파일에서 만든 요청 ID"] = ids[:len(made)]
        detail[ANSWER_LEFT] = left
    detail.update(notes)
    said = ["요청 %d건(요청 ID %s)" % (len(ids), ids_text(ids))] if ids else []
    said += ["질문 %d건(질문 번호 %s)" % (len(qids), ids_text(qids))] if qids else []
    return (None, "수정 요청서에 %s을 더했다" % "과 ".join(said) if said else "더할 요청이 없었다",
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


def cancelled_ids(plan):
    """계획을 지워 고칠 계획이 남지 않은 요청 ID. '취소'로 끝난 계획이 맡았고, '할 일 없음'이 아닌 지금 계획이 맡지 않은 요청이다."""
    kept = {i for r in plan["plans"] if r["feasibility"] != NOTHING for i in r["request_ids"]}
    return {i for p in plan["past_plans"] if p["ended"] == CANCELLED for i in p["request_ids"]} - kept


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
            check_object(self.plan["base"], BASE, "base", located, optional=BASE_OPTIONAL)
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
        self.by_no = base_by_no(base)
        if self.by_no is None:
            raise form_stop("수정 계획서의 짝 파일 칸이 맞지 않아 진행하지 않았다",
                            [fault("수정 계획서 base", "cq·inputs 에 입력 No.와 경로가 섞였다. 모두 설계 리포트 3절 입력 No.로 적는다",
                                   적힌_값=json.dumps({k: base[k] for k in ("cq", "inputs")}, ensure_ascii=False))])
        self.base = {"설계 리포트": resolve_path(self.folder_path, base["design_report"]),
                     "정의 문서": resolve_path(self.folder_path, base["definition"]),
                     "검증 분석 결과": resolve_path(self.folder_path, base["analysis"])}
        self.rep = read_design_report(self.base["설계 리포트"])
        if self.by_no:     # No.의 파일은 base.new_inputs 경로(새 문서·교체)로 먼저, 없으면 기준 설계 리포트 3절 경로로 찾는다(결정 254, 155·156번)
            files = self.rep.input_files()
            self.new_inputs = {no: resolve_path(self.folder_path, dri.clean(p)) for no, p in (base.get("new_inputs") or {}).items()}
            gone = {no: base["new_inputs"][no] for no, full in sorted(self.new_inputs.items()) if not os.path.isfile(full)}
            if gone:
                raise Stop(PLAN_INPUT, "계획서 base.new_inputs 가 가리키는 새 입력 문서를 찾지 못했다",
                           hint="새로 준 입력 문서의 경로를 확인해 계획서 base.new_inputs 를 고친 뒤 다시 부른다",
                           detail={"없는 파일": gone})
            found = dict(files, **self.new_inputs)
            self.cq = [(p, found.get(p)) for p in base["cq"]]
            self.inputs = [(p, found.get(p)) for p in base["inputs"]]
        else:
            self.new_inputs = {}
            self.cq = [(p, resolve_path(self.folder_path, p)) for p in base["cq"]]
            self.inputs = [(p, resolve_path(self.folder_path, p)) for p in base["inputs"]]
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
        묶음의 그 밖의 경로는 모두 base.inputs 에 있어야 한다. 계획 기준 확인 값이 base 에 적힌 파일만 세기 때문이다. base 가 입력
        No. 목록이면 기준 설계 리포트 3절의 No.와 대조한다(결정 254)."""
        def key(path):
            return po.path_key(resolve_path(self.folder_path, dri.clean(path)))
        values = self.rep.input_values()
        if values is None:
            return [fault("수정 계획서 base.design_report", "기준 설계 리포트에 입력 확인 값 묶음이 없다", 적힌_값=self.plan["base"]["design_report"])]
        if self.by_no:
            return self.base_no_faults()
        if self.plan["base"].get("new_inputs"):
            return [fault("수정 계획서 base.new_inputs", "경로 목록 base(옛 계획서)에는 적지 않는다. base 를 입력 No. 목록으로 적는다")]
        cq_docs = {key(p): p for p in self.rep.info_paths("CQ 문서")}
        others = {key(p): p for p in self.block_paths() if key(p) not in cq_docs}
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

    def base_no_faults(self):
        """입력 No. 목록인 base 를 기준 설계 리포트 3절과 대조한다. 문서 정보 표 'CQ 문서' 행 경로와 같은 파일인 3절 행의 No.는 모두
        base.cq 에, 3절의 그 밖의 No.는 모두 base.inputs 에 있어야 한다. 3절에 없는 No.는 이번 --note 에 새로 준 문서라
        base.new_inputs 에 경로가 있어야 하고, new_inputs 의 No.는 모두 목록에 있으며 3절 마지막 No. 다음부터 빈 번호 없이
        이어져야 한다. 3절에 있는 No.의 new_inputs 줄은 바꿀 입력 대응표의 교체라 차례 검사에서 빼되, 그 No.의 3절 행과 같은
        파일이면 교체가 아니다. 교체와 새 번호를 적용한 뒤 두 No.가 같은 파일을 가리키면 안 된다(결정 기록 155·156번)."""
        rows = self.rep.input_files()
        cq_nos = {no for no in (self.rep.input_no_of(p) for p in self.rep.info_paths("CQ 문서")) if no is not None}
        others = set(rows) - cq_nos
        base_cq, base_inputs = set(self.plan["base"]["cq"]), set(self.plan["base"]["inputs"])
        new = self.plan["base"].get("new_inputs") or {}
        faults = [fault("수정 계획서 base.%s" % kind, "기준 설계 리포트 3절에 없는 입력 No.다. 이번 --note 에 새로 준 문서면 "
                        "base.new_inputs 에 그 No.의 경로를 적는다", 적힌_값=no)
                  for kind, nos in (("cq", base_cq), ("inputs", base_inputs)) for no in sorted(nos - set(rows) - set(new), key=int)]
        faults += [fault("수정 계획서 base.new_inputs", "base.cq·base.inputs 에 없는 No.다", 적힌_값=no)
                   for no in sorted(set(new) - base_cq - base_inputs, key=int)]
        last = max((int(no) for no in rows), default=0)
        fresh = sorted((no for no in new if no not in rows), key=int)
        want = [str(k) for k in range(last + 1, last + 1 + len(fresh))]
        if fresh != want:
            faults.append(fault("수정 계획서 base.new_inputs", "새로 준 문서의 No.는 기준 설계 리포트 3절 마지막 No.(%d) 다음부터 "
                                "빈 번호 없이 매긴다" % last, 적힌_값=fresh, 맞아야_할_값=want))

        def key(path):
            return po.path_key(path)
        faults += [fault("수정 계획서 base.new_inputs", "No.%s 경로가 그 No.의 3절 행과 같은 파일이라 교체가 아니다. 그 줄을 지운다" % no,
                         적힌_값=new[no])
                   for no in sorted(set(new) & set(rows), key=int) if key(self.new_inputs[no]) == key(rows[no])]
        seen = {}
        for no, full in sorted(dict(rows, **self.new_inputs).items(), key=lambda kv: int(kv[0])):
            first = seen.setdefault(key(full), no)
            if first != no and (no in new or first in new):
                faults.append(fault("수정 계획서 base.new_inputs", "No.%s 와 No.%s 가 같은 파일을 가리킨다. 같은 파일은 한 번만 번호를 받는다"
                                    % (first, no), 적힌_값=new.get(no, new.get(first))))
        faults += [fault("수정 계획서 base.cq", "기준 설계 리포트의 CQ 문서가 없다", 입력_No=no) for no in sorted(cq_nos - base_cq, key=int)]
        faults += [fault("수정 계획서 base.inputs", "기준 설계 리포트 3절의 입력 문서가 없다", 입력_No=no)
                   for no in sorted(others - base_inputs, key=int)]
        faults += [fault("수정 계획서 base.cq", "기준 설계 리포트의 CQ 밖 입력이다. base.inputs 에 적는다", 입력_No=no)
                   for no in sorted(base_cq & others, key=int)]
        faults += [fault("수정 계획서 base.inputs", "기준 설계 리포트의 CQ 문서다. base.cq 에 적는다", 입력_No=no)
                   for no in sorted(base_inputs & cq_nos, key=int)]
        return faults

    def hold_nos(self):
        """보류 때 입력 묶음 No.(결정 254). 기준 설계 리포트 3절의 No.와 계획서 base.cq·base.inputs 의 No.다."""
        nos = set(self.rep.input_files()) | ({p for p, _ in self.cq + self.inputs} if self.by_no else set())
        return sorted(nos, key=int)

    def hold_new(self, nos):
        """보류 때 입력 묶음 No. 가운데 new_inputs 에 든 No.(새 문서와 교체)의 {No.: 계획서에 적힌 경로}(결정 기록 155·156번)."""
        new = self.plan["base"].get("new_inputs") or {}
        return {no: new[no] for no in nos if no in new}

    def block_paths(self):
        """기준 설계 리포트 입력 확인 값 묶음의 입력 경로. 옛 경로 묶음은 열쇠 그대로이고, 입력 No. 묶음은 그 No.의 3절 경로다."""
        written = {str(no): raw for no, raw, _ in self.rep.input_rows()}
        return [written[k] if k.isdigit() else k for k in self.rep.input_values() or {} if not k.isdigit() or k in written]

    def hold_paths(self):
        """옛 요청서 행의 보류 때 입력 묶음 경로. 기준 설계 리포트 입력 확인 값 묶음의 경로와 계획서 base.cq·base.inputs 의
        경로(입력 No.면 3절에 적힌 경로)다."""
        block = self.block_paths()
        if self.by_no:
            written = {str(no): raw for no, raw, _ in self.rep.input_rows()}
            spelled = [written[p] for p, _ in self.cq + self.inputs if p in written]
        else:
            spelled = [p for p, _ in self.cq + self.inputs]
        return bundle_paths(self.folder_path, block + spelled)

    def form_faults(self, hold_hash, coverage=True):
        faults = list(self.pair_faults)
        faults += prefixed(request_faults(self.req, self.n, hold_hash, coverage), "수정 요청서")
        shape = plan_shape_faults(self.plan, self.n)
        faults += prefixed(shape, "수정 계획서")
        if not shape:       # 결정 299. log·carry·view 가 부르는 plan_shape_faults 에는 두지 않는다
            faults += prefixed([fault(join("plans[%d]" % i, "hop_pick"), "hop_pick 은 수정 가능 여부가 '%s'인 계획 행에만 둔다(지금 '%s'). "
                                      "「결정할 것」 홉 수 답을 반영한 행은 답이 「%s」이어도 5.1절 칸을 그 답대로 적는 행이라 '%s'(수정 "
                                      "성격 '설계 변경')으로 적는다" % (FEASIBLE, r.get("feasibility"), opt.HOP_PICK_CQ, FEASIBLE))
                                for i, r in enumerate(self.plan.get("plans") or [])
                                if isinstance(r, dict) and r.get("hop_pick") is not None and r.get("feasibility") != FEASIBLE],
                               "수정 계획서")
        unplanned = []
        if not shape and not request_faults(self.req, self.n, coverage=False):
            more, unplanned = plan_condition_faults(self.plan, self.req)
            faults += prefixed(more + hop_decision_faults(self.plan, self.req, self.rep) +
                               no_change_faults(self.plan, self.req, self.rep), "수정 계획서")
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
                key = "%s No.%s" % (what, spelled) if self.by_no else "%s %s" % (what, spelled)
                values[key] = sha12(full) if full is not None and os.path.isfile(full) else NO_FILE
        return values

    def moved_since(self, basis):
        """기록한 계획 기준 확인 값(basis)과 지금 값이 다른 이름. 교체하지 않은 스킬 기본 가이드는 스킬의 일부라 파일이 있으면 세지
        않는다(작업목록 47-5-11-2)."""
        now = self.basis_values()
        own = {"입력 문서 No.%s" % no for no in dri.skill_default_nos(self.rep) - set(self.new_inputs)} if self.by_no else set()
        return [k for k in list(now) + [k for k in basis if k not in now]
                if now.get(k) != basis.get(k) and not (k in own and now.get(k) != NO_FILE)]

    def blocking(self):
        rows = [{"계획 No.": r["plan_no"], "수정 가능 여부": r["feasibility"]}
                for r in sorted(self.plan["plans"], key=lambda r: plan_key(r["plan_no"])) if r["feasibility"] in BLOCKING]
        regen = [{"요청 ID": r["id"], "까닭": "생성부터 다시 하기로 승인한 재생성 요청이다", "코드": PLAN_REGENERATE}
                 for r in self.req["requests"] if approved_regen(r)]
        return regen + rows + self.unpicked()

    def unpicked(self):
        if getattr(self, "_unpicked", None) is None:
            self._unpicked = self.find_unpicked()
        return self._unpicked

    def find_unpicked(self):
        """기준 정의 문서에서 ⑦ 출구 관문(D-정의문서, check_design_doc.py --skill-made)을 막는 지적 가운데 받는 쪽이 고르지 않은 것.
        --apply 는 고르지 않은 지적을 고치지 않으므로 그 지적이 다음 차수 정의 문서에 남아 ⑦에서 반드시 멈춘다(작업목록 33-13).
        고른 지적은 출처가 이 차수 검증 분석 결과의 그 지적 번호이고 상태가 '삭제'가 아닌 요청이다. 골랐어도 그 요청의 계획을 지워 고칠
        계획이 남지 않았으면(cancelled_ids) 고르지 않은 지적으로 센다(작업목록 47-4-3). 지적은 규칙과 위치로 짝짓는다.
        검증 분석 결과에 없어 고를 수 없는 것(범위 밖 절)은 세지 않는다."""
        try:
            gate = {(f["규칙"], f["위치"]) for f in cdd.skill_made_findings(self.base["정의 문서"])}
        except cdd.di.ReadError as e:
            raise Stop(PLAN_INPUT, "기준 정의 문서를 읽지 못했다", detail={"파일": self.base["정의 문서"], "까닭": e.problem})
        if not gate:
            return []
        try:
            found = af.read_previous(self.base["검증 분석 결과"], infos=False)["지적"]
        except af.PreviousError as e:
            raise Stop(PLAN_INPUT, "검증 분석 결과의 지적을 읽지 못해 고르지 않은 지적을 가리지 못했다",
                       detail={"파일": self.base["검증 분석 결과"], "까닭": str(e)})
        by_no = {f["번호"]: f for f in found}
        picked, gone = set(), cancelled_ids(self.plan)
        for r in self.req["requests"]:
            m = FINDING_PARTS.fullmatch(r["source"])
            f = by_no.get(m.group(2)) if m and int(m.group(1)) == self.n and r["status"] != DROPPED and r["id"] not in gone else None
            if f is not None and f["규칙"] == m.group(3):
                picked.add((f["규칙"], f["위치"]))
        return [{"지적": f["번호"], "규칙": f["규칙"], "위치": f["위치"], "까닭": UNPICKED_WHY, "명령": UNPICKED_COMMAND} for f in found
                if (f["규칙"], f["위치"]) in gate - picked]


def cmd_record(args):
    return record_case(PlanCase(args.plan))


def record_case(case):
    """계획서와 요청서를 검사하고 기록한 뒤 두 보기를 그린다. record 와 drop 이 함께 쓴다. 어긋나면 아무것도 쓰지 않고 멈춘다."""
    req, plan = case.req, case.plan
    gaps, unchanged = [], []
    if not request_faults(req, case.n, coverage=False):
        if req["plan"] is None:
            req["plan"] = stored_path(case.folder_path, case.plan_path)
        gaps = fill_basis(req, case.folder)
        guides = guide_values(case.rep, case.rep)
        for i, row in enumerate(req["requests"]):
            if row["status"] != NEED_DOC or row["hold_input_sha12"] is not None:
                continue
            if hold_key(row) == "hold_input_paths":       # 옛 요청서 행은 경로로 채운다
                paths = case.hold_paths()
                row["hold_input_paths"], row["hold_input_sha12"] = paths, bundle_sha12(case.folder_path, paths, guides)
                continue
            nos = case.hold_nos()
            new = case.hold_new(nos)
            row["hold_inputs"], row["hold_input_sha12"] = nos, no_bundle_sha12(case.rep, nos, case.folder_path, new=new, guides=guides)
            if new:
                row["hold_new_inputs"] = new
            if row.get("hold_change_inputs") is None:     # 새로 기록하는 보류는 바꿀 입력이 있어야 한다(결정 283 (가))
                unchanged.append(fault("수정 요청서 requests[%d].hold_change_inputs" % i,
                                       "'보류(문서 보강 필요)'로 처음 기록하는 요청에는 바꿀 입력(hold_change_inputs)을 적는다"))
            else:
                row["hold_change_sha12"] = no_bundle_sha12(case.rep, [x for x in row["hold_change_inputs"] if x != NEW_DOC],
                                                           case.folder_path, new=new, guides=guides)
    faults, unplanned = case.form_faults(hold_hash=True, coverage=not gaps)
    faults += unchanged
    for rid, basis in gaps:
        faults.append(fault("수정 요청서 basis_sha12", "기준 확인 값이 없고 그 차수 설계 리포트도 작업 폴더에 없다", 요청_ID=rid, 기준=basis))
    if faults:
        raise form_stop("수정 계획서의 형식이 맞지 않아 기록하지 않았다", faults, unplanned)
    unpicked = case.unpicked()      # 쓰기 앞에 읽어, 기준 산출물을 읽지 못하면 아무것도 쓰지 않고 멈춘다
    left = [] if plan["basis_sha12"] else review_rows(plan, cancelled_nos(plan), req)
    written = [case.req_path] if write_json(req, case.req_path) else []
    plan["basis_sha12"] = case.basis_values()
    if put_block(plan, case.plan_path, case):
        written.append(case.plan_path)
    written += write_views(req, case.req_path, plan, case.plan_path, unpicked)
    blocking = case.blocking()
    feasible = [r["plan_no"] for r in sorted(plan["plans"], key=lambda r: plan_key(r["plan_no"])) if r["feasibility"] == FEASIBLE]
    detail = {"막는 행": blocking, "가능 행": feasible, "기준이 다른 행": basis_differs(req, case.folder),
              "결정할 것 글": decision_lines(plan) + hold_lines(req),
              "보류 요청": [{"요청 ID": r["id"], "상태": r["status"]} for r in req["requests"] if r["status"] in HOLDS],
              "계획 없는 요청": [], "요청서": case.req_path, "계획서": case.plan_path, "쓴 파일": written}
    if left:
        detail[LEFT_AS_IS] = left
    message = "수정 계획을 기록했다(막는 행 %d건)" % len(blocking) if blocking else "수정 계획을 기록했다"
    hint = ("'막는 행'을 사람에게 보이고 '--note'로 답하거나 승인·거절하게 안내한다" + unpicked_hint(blocking) if blocking else
            "'가능' 행이 있으면 '--apply'로 고칠 수 있다고 알린다")
    # --note 는 다음 경계 멈춤 요청을 받지 않으므로 그 호출 도중의 요청을 끝에서 지운다(run-result-format.md 4.2절)
    pg.drop_request(os.path.join(case.folder_path, case.name + pg.PROGRESS_SUFFIX))
    return None, message, hint, detail, EXIT_PASS


def cmd_check(args):
    feasible, holds = start_check(PlanCase(args.plan), see_views=True)
    return (None, "계획대로 고치기를 시작해도 된다", "'--apply' 차례 2로 간다",
            {"가능 행": feasible, "막는 행": [], "보류 요청": holds}, EXIT_PASS)


def apply_block(plan_path, case=None):
    """계획서 JSON apply_block 값. check 와 같은 판정(start_check)으로 정하고 시작할 수 있으면 None 이다. 보기 차이는 세지 않는다.
    이 값을 적는 호출이 보기를 다시 그리기 때문이다. case 가 없으면 디스크의 계획서로 판정한다(작업목록 33-20-1)."""
    try:
        start_check(case or PlanCase(plan_path))
    except Stop as s:
        return {"code": s.code, "message_ko": s.message, "rows": s.detail.get("막는 행", [])}
    return None


def put_block(plan, plan_path, case=None):
    """계획서 JSON 에 apply_block 을 적어 쓰고, 파일이 바뀌었으면 참이다. 보기는 이 JSON 의 해시를 머리에 적으므로 이 뒤에 그린다."""
    plan[APPLY_BLOCK] = apply_block(plan_path, case)
    return write_json(plan, plan_path)


def start_check(case, see_views=False):
    """--apply 시작 검사. 막히면 Stop 을 던지고, 시작할 수 있으면 (가능 행, 보류 요청)이다. see_views 가 참이면 보기 차이도 본다."""
    plan, req = case.plan, case.req
    recorded = plan.get("basis_sha12")
    if not isinstance(recorded, dict) or not recorded:
        if not plan.get("plans"):   # carry 가 처음 쓴 다음 차수 계획서처럼 계획 행이 없으면 기록 여부가 아니라 계획이 없는 것이다
            raise Stop(PLAN_EMPTY, START_BLOCK["not_planned"], hint="고칠 것이 있으면 '--note'로 요청하게 안내한다",
                       detail={"막는 행": []})
        raise Stop(PLAN_STALE, START_BLOCK["not_recorded"],
                   hint="'--note'로 계획을 세우고 'record'로 기록한 뒤 다시 부른다", detail={"바뀐 파일": ["계획 기준 확인 값 없음"]})
    changed = case.moved_since(recorded)
    views = []
    if see_views and not request_faults(req, case.n, True) and not plan_shape_faults(plan, case.n):
        for label, path, text in (("수정 요청서 보기", view_path(case.req_path), render_request(req, case.req_path)),
                                  ("수정 계획서 보기", view_path(case.plan_path), render_plan(plan, req, case.plan_path, case.unpicked()))):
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
        raise Stop(PLAN_STALE, START_BLOCK["changed" if changed else "views"],
                   hint="'--note'로 계획을 다시 세운다. 바뀐 파일이 보기뿐이면 'view'로 다시 그린 뒤 다시 부른다", detail=detail)
    exists = [p for p in (case.folder.get("설계 리포트", case.n + 1), case.folder.get("정의 문서", case.n + 1)) if p]
    if exists:
        raise Stop(APPLY_OUTPUT_EXISTS, START_BLOCK["output_exists"],
                   hint="그 파일을 '<작업 폴더>/보관/<날짜>/'로 옮긴 뒤 '--apply'를 다시 부르게 안내한다. %s" % SAME_NAME,
                   detail={"있는 파일": exists})
    faults, unplanned = case.form_faults(hold_hash=True)
    if faults:
        raise form_stop(START_BLOCK["form"], faults, unplanned,
                        hint="'--note'로 계획서를 고치고 'record'로 기록한 뒤 다시 부른다")
    blocking = case.blocking()
    detail = {"막는 행": blocking}
    if any(b.get("코드") == PLAN_REGENERATE for b in blocking):
        raise Stop(PLAN_REGENERATE, START_BLOCK["regenerate"],
                   hint="'--create'로 같은 작업 폴더에서 생성부터 다시 하게 안내한다", detail=detail)
    if blocking:
        undecided, unpicked = any("계획 No." in b for b in blocking), any("지적" in b for b in blocking)
        raise Stop(PLAN_UNRESOLVED, START_BLOCK["both" if undecided and unpicked else "unpicked" if unpicked else "undecided"],
                   hint="'막는 행'을 사람에게 보이고 '--note'로 답하거나 거두게 안내한다" + unpicked_hint(blocking), detail=detail)
    feasible = [r["plan_no"] for r in sorted(plan["plans"], key=lambda r: plan_key(r["plan_no"])) if r["feasibility"] == FEASIBLE]
    if not feasible:
        raise Stop(PLAN_EMPTY, START_BLOCK["empty"],
                   hint="고칠 것이 있으면 '--note'로 요청하게 안내한다", detail=detail)
    return feasible, [{"요청 ID": r["id"], "상태": r["status"]} for r in req["requests"] if r["status"] in HOLDS]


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
    moving = carried_rows(req["requests"], deferred_ids(folder, n), cancel_links(folder, n))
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
    if put_block(next_plan, next_plan_path) and next_plan_path not in written:
        written.append(next_plan_path)
    written += write_views(nxt, to_path, next_plan, next_plan_path)
    detail["쓴 파일"] = written
    return (None, "보류 요청과 미룸 요청 %d건을 옮기고 반영한 요청 %d건(계획 행과의 짝 %d행)을 다음 차수 요청서에 적었다"
            % (len(moving), len({a["id"] for a in applied}), len(applied)),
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


def particle(word, closed, open_):
    """word 뒤 조사. 마지막 글자에 받침이 있으면 closed, 없으면 open_ 이다. 숫자는 한자어로 읽은 글자(구, 십)로 가르고, '으로'는 ㄹ 받침
    뒤에서도 open_ 이다."""
    last = word[-1] if word else ""
    if last.isdigit():
        last = "영일이삼사오육칠팔구"[int(last)]
    code = ord(last) - 0xAC00 if last else -1
    final = code % 28 if 0 <= code <= 0xD7A3 - 0xAC00 else 0
    return closed if final and not (closed == "으로" and final == 8) else open_


def object_particle(word):
    return particle(word, "을", "를")


class HoldMark(typing.NamedTuple):
    """해결 표기와 삭제 표기가 받은 번호를 가르는 법(작업목록 47-4). 번호마다의 까닭은 번호 하나일 때 내는 멈춤 글이다."""
    code: str                 # 호출 전체를 거절하는 멈춤 코드
    name: str                 # '해결 표기' · '삭제 표기'
    refused: str              # 여러 번호를 받은 호출 전체를 거절할 때의 글 머리
    verb: str                 # 호출 전체를 거절할 때의 동사('풀지' · '지우지')
    not_held: typing.Callable[[str], str]   # 보류가 아닌 요청의 까닭
    not_held_hint: str


DROP_HEAD, RESOLVE_HEAD = po.REFUSED_HEAD["DROP_REFUSED"], po.REFUSED_HEAD["RESOLVE_REFUSED"]   # 끝 검사가 표기를 가리는 머리
RESOLVE_MARK = HoldMark(RESOLVE_REFUSED, "해결 표기", RESOLVE_HEAD, "풀지",
                        lambda status: RESOLVE_HEAD + ". '%s' 요청은 해결 표기를 받지 않는다" % status,
                        "요청 상태를 보이고 그 상태가 받는 표기('--resolve <ID>', '--accept', '--reject')를 안내한다")
DROP_MARK = HoldMark(DROP_REFUSED, "삭제 표기", DROP_HEAD, "지우지", lambda status: DROP_HEAD,
                     "까닭 글이 대신 고를 번호를 적었으면 그 번호로 다시 부르게 안내하고, 수정 계획을 다시 세우라고 적었으면 다음 할 일에 "
                     "계획을 다시 세우는 일(note)을 둔다")
# 이미 지운 요청을 또 지우라는데 계획이 지금 요청서로 기록되지 않았을 때 까닭 글에 잇는 할 일(야간 대리 결정 24 리스크)
UNRECORDED_DROP = ". 다만 수정 계획이 지금 수정 요청서로 기록되지 않아 이대로는 계획대로 고칠 수 없다. 수정 계획을 다시 세워 달라고 요청한다"
MARK_FOR = {NEED_DOC: lambda mark: "'보류(문서 보강 필요)' 요청은 승인·거절 표기를 받지 않는다. 입력 문서를 바꾼 뒤 해결 표기만 준다"
                                   if mark else None,
            NEED_OK: lambda mark: None if mark else "승인이 필요한 보류 요청은 승인이나 거절 표기를 함께 받는다",
            NEED_REGEN: lambda mark: None if mark else "승인이 필요한 보류 요청은 승인이나 거절 표기를 함께 받는다"}


def hold_result(rid, result, row, reason=None):
    """실행 결과 hold_results[] 원소 하나. status 는 호출 뒤 요청 상태이고 요청서에 없는 번호면 null 이다."""
    return {"id": rid, "result": result, "status": row["status"] if row else None,
            "reason": " ".join(reason.splitlines()) if reason else None}


def plan_result(plan_no, result, reason=None):
    """실행 결과 plan_results[] 원소 하나(작업목록 47-4-3)."""
    return {"plan_no": plan_no, "result": result, "reason": " ".join(reason.splitlines()) if reason else None}


def number_key(key):
    """받은 번호의 차례. 요청 ID(정수)가 앞이고 계획 No.(글자)가 뒤다."""
    return (0, key) if isinstance(key, int) else (1, plan_key(key))


def named(key):
    return "요청 %d" % key if isinstance(key, int) else "계획 %s" % key


def in_order(keys, mark):
    """받은 번호를 차례로 정리한다. 겹친 번호가 있으면 호출 전체를 거절한다."""
    twice = sorted({k for k in keys if keys.count(k) > 1}, key=number_key)
    if twice:
        ids, nos = [k for k in twice if isinstance(k, int)], [k for k in twice if isinstance(k, str)]
        said = (["같은 요청 ID를 두 번 이상 받았다(%s)" % ids_text(ids)] if ids else []) + \
               (["같은 계획 번호를 두 번 이상 받았다(%s)" % ", ".join(nos)] if nos else [])
        raise Stop(mark.code, "%s를 받을 수 없다. %s" % (mark.name, ". ".join(said)),
                   hint="번호를 한 번씩만 주고 같은 명령을 다시 부르게 안내한다",
                   detail=dict({"겹친 요청 ID": ids} if ids else {}, **{"겹친 계획 No.": nos} if nos else {}))
    return sorted(keys, key=number_key)


def ensure_latest(req_path, n, mark, nos=()):
    """받은 요청서가 작업 폴더에서 가장 높은 차수가 아니면 표기를 거절하고 지금 차수 요청서를 알린다(작업목록 49-1). 보류 요청은 차수가
    오를 때 다음 차수 요청서로 옮겨지므로, 앞 차수에 표기하면 지금 차수의 보류는 그대로 남는다. 요청 ID 는 차수를 넘어 그대로지만 계획
    No.는 차수마다 1부터 다시 매기므로 nos(받은 계획 No.)가 있으면 같은 번호로 바로 다시 부르지 않게 안내한다."""
    folder = Folder(os.path.dirname(req_path), own_name(req_path, "요청")[0])
    high = folder.highest("수정 요청서")
    if high is None or n >= high:
        return
    latest, report = folder.get("수정 요청서", high), folder.get("설계 리포트", high)
    if mark is RESOLVE_MARK and report is None:
        hint = "%d차 생성이 끝나지 않아 그 차수 설계 리포트가 아직 없다. 생성을 마친 뒤 다시 풀게 안내한다" % high
    else:
        hint = "detail '맞아야 할 수정 요청서'%s로 같은 명령을 다시 부른다. 요청 ID는 차수가 올라도 그대로다" % (
            "와 '맞아야 할 설계 리포트'" if mark is RESOLVE_MARK else "")
    if nos:
        hint += (". 계획 No.는 차수마다 1부터 다시 매긴다. 받은 번호(%s)가 %d차 수정 계획서에서도 사람이 지우려는 계획인지 먼저 확인하고, "
                 "아니거나 알 수 없으면 다시 부르지 않고 %d차 계획의 번호로 다시 요청하게 안내한다" % (", ".join(nos), high, high))
    raise Stop(mark.code, "%s. 받은 수정 요청서는 %d차이고 지금 차수는 %d차라 하나도 %s 않았다" % (mark.refused, n, high, mark.verb),
               hint=hint, detail={"받은 수정 요청서": req_path, "맞아야 할 수정 요청서": latest, "맞아야 할 설계 리포트": report})


NOT_RUN = "틀린 번호가 섞여 호출 전체를 받지 않았다"


def wrong_requests(ids, rows, mark, why=None, also=lambda row: False):
    """틀린 요청 번호(요청서에 없거나 보류가 아닌 번호) {요청 ID: Stop}. why 는 보류가 아닌 요청의 까닭에 이어 적을 글이고, also 가 참인
    요청은 보류가 아니어도 받는다."""
    out = {}
    for rid in ids:
        row = rows.get(rid)
        if row is None:
            out[rid] = Stop(mark.code, "요청서에 그 ID의 요청이 없어 %s를 받지 않았다" % mark.name,
                            hint="요청서 보기의 요청 ID를 확인하게 안내한다", detail={"요청 ID": rid})
        elif row["status"] not in HOLDS and not also(row):
            text = mark.not_held(row["status"])
            out[rid] = Stop(mark.code, "%s. %s" % (text, why(row)) if why else text, hint=mark.not_held_hint,
                            detail={"요청 ID": rid, "상태": row["status"]})
    return out


def refuse_wrong(keys, out, mark):
    """틀린 번호 out({번호: Stop})이 하나라도 있으면 받은 번호 keys 전체를 거절한다(작업목록 47-4-2, 47-4-3). detail 「틀린 번호」에
    번호마다의 까닭을 담고, 번호마다의 결과 칸은 부르는 쪽(undone_results)이 이 까닭으로 만든다."""
    if not out:
        return
    wrong = sorted(out, key=number_key)
    stop = out[keys[0]] if len(keys) == 1 else Stop(
        mark.code, "%s. 틀린 번호가 섞여 받은 %s 하나도 %s 않았다. %s" % (
            mark.refused, "요청을" if all(isinstance(k, int) for k in keys) else "번호를", mark.verb, missed_text(out)),
        hint="틀린 번호(%s)를 빼고 같은 명령을 다시 부르게 안내한다. %s" % (", ".join(str(k) for k in wrong), missed_hints(out)))
    stop.detail = dict(stop.detail, **{"틀린 번호": {str(k): out[k].message for k in wrong}})
    stop.wrong = {k: out[k].reason for k in wrong}
    raise stop


def undone_results(stop, rows, keys):
    """호출 전체를 받지 않은 까닭 stop 을 받은 번호마다의 결과로 적는다. 요청은 보류 처리 결과의 「못 풂」, 계획은 계획 취소 결과의
    「못 지움」이다. 틀린 번호가 섞여 거절했으면 틀린 번호에는 그 번호의 까닭을, 나머지에는 NOT_RUN 을 적는다."""
    why = lambda key: stop.wrong.get(key, NOT_RUN) if stop.wrong else stop.reason
    return {HOLD_RESULTS: [hold_result(k, UNDONE, rows.get(k), why(k)) for k in keys if isinstance(k, int)],
            PLAN_RESULTS: [plan_result(k, PLAN_UNDONE, why(k)) for k in keys if isinstance(k, str)]}


def held_stop(stop, req, ids):
    """해결 표기가 멈추면 detail 에 받은 번호 목록과, 아직 없으면 번호마다 '못 풂'과 멈춘 까닭을 담은 보류 처리 결과를 더한다."""
    rows = {r["id"]: r for r in req["requests"]}
    stop.detail = dict(stop.detail, **{"요청 ID": ids})
    stop.detail.setdefault(HOLD_RESULTS, undone_results(stop, rows, ids)[HOLD_RESULTS])
    return stop


def missed_text(missed):
    return ", ".join("%s(%s)" % (named(k), missed[k].message) for k in sorted(missed, key=number_key))


def missed_hints(missed):
    return " ".join("%s의 안내는 이렇다. %s." % (named(k), (missed[k].hint or "멈춘 까닭을 사람에게 알린다").rstrip("."))
                    for k in sorted(missed, key=number_key))



def first_in_order(req, done):
    """다시 계획할 자리. 처리한 번호 가운데 요청서 requests[] 차례가 가장 앞인 번호다."""
    return next(r["id"] for r in req["requests"] if r["id"] in done)


def dotted(ids):
    return "·".join(str(i) for i in ids)


def done_lines(ids, missed, single, many, hint):
    """처리 결과 글과 안내. 번호 하나를 처리했으면 single 이고, 여럿이면 many 의 %s 자리에 풀지 못한 번호와 까닭을 넣는다."""
    if len(ids) == 1:
        return single, hint
    if not missed:
        return many % "", hint
    return (many % (" 풀지 못한 요청이 있다. %s." % missed_text(missed)),
            "%s. 못 한 요청(%s)은 결과 보고에 번호와 까닭을 모두 적는다. %s" % (hint, ids_text(sorted(missed)), missed_hints(missed)))


def check_doc_inputs(row, rep, folder_path, mapped, extra, guides):
    """'보류(문서 보강 필요)' 요청 하나의 입력 대조. 풀 수 있으면 지금 입력 묶음 해시를 돌려주고, 아니면 RESOLVE_REFUSED 로 멈춘다.
    스킬 기본 가이드의 글이 바뀐 것은 입력 변경으로 세지 않는다(guides, held_guide_values)."""
    status = row["status"]
    unrecorded = unrecorded_cells(row)
    if unrecorded:
        raise Stop(RESOLVE_REFUSED, RESOLVE_HEAD + ". 보류 때 입력 묶음이나 그 해시가 기록되지 않아 입력이 바뀌었는지 "
                   "알 수 없다",
                   hint="계획서 'record'를 통과하기 전이면 'record'를 통과시킨 뒤 다시 부르게 안내한다. 기록된 칸을 손으로 고친 "
                        "요청이면 '--note --drop <ID>'로 지운 뒤 '--note'로 다시 요청하게 안내한다",
                   detail={"요청 ID": row["id"], "상태": status, "기록되지 않은 칸": unrecorded})
    held_nos = row.get("hold_inputs") or []
    others = [mapped[no] for no in sorted(mapped, key=int) if no not in held_nos and mapped[no]]
    blocked = blocked_inputs(row, rep, folder_path, mapped)
    if blocked:      # 없거나 읽지 못하거나 실행 폴더 밖이거나 다른 작업 폴더 안인 입력으로는 입력이 바뀌었는지 가리지 않는다(결정 290 (바), 302)
        detail = {"요청 ID": row["id"], "상태": status, "실행 폴더": os.path.realpath(os.path.dirname(os.path.abspath(folder_path))),
                  "막힌 입력": blocked}
        if hold_key(row) == "hold_input_paths":
            spelled = [p for p in row["hold_input_paths"]
                       if resolve_path(folder_path, dri.clean(p)) in {b["경로"] for b in blocked}]
            raise Stop(RESOLVE_REFUSED, "옛 형식 보류 묶음의 경로 %s에 파일이 없거나, 읽지 못하거나, 지금 실행 폴더 밖이거나, 다른 "
                       "작업 폴더 안이다. 실행 폴더나 작업 폴더를 옮기거나 복사했으면 원래 자리에서 이어 가거나, 그 요청을 지운 뒤 "
                       "다시 요청한다" % ", ".join(spelled),
                       hint="실행 폴더나 작업 폴더를 옮기거나 복사했으면 원래 자리에서 이어 가거나, 'drop'으로 그 요청을 지우고 "
                            "'--note'로 다시 요청하게 안내한다", detail=detail)
        raise Stop(RESOLVE_REFUSED, RESOLVE_HEAD + ". 보류 때 입력(%s)이 3절에 없거나, 그 파일이 없거나, 읽지 "
                   "못하거나, 지금 실행 폴더 밖이거나, 다른 작업 폴더 안이라 입력이 바뀌었는지 알 수 없다"
                   % change_names([b["No."] for b in blocked]),
                   hint="실행 폴더나 작업 폴더를 옮기거나 복사했으면 바꿀 입력 대응표('--map')에 그 No.의 지금 경로를 적어 다시 부르게 안내한다. "
                        "사람이 그 입력을 일부러 뺐다고 하면 대응표에 {\"<No.>\": {\"뺌\": \"<옛 경로>\"}}를 적어 다시 부르게 "
                        "안내한다. 바꿀 입력을 잘못 적은 요청이면 '--note --drop <ID>'로 지운 뒤 '--note'로 다시 요청하게 안내한다",
                   detail=detail)
    if hold_key(row) == "hold_input_paths":
        counts = [bundle_sha12(folder_path, row["hold_input_paths"] + [p for p in mapped.values() if p] + extra, g) for g in guides]
    else:      # No.의 파일은 대응표, hold_new_inputs, --design-report 3절 차례로 찾는다(결정 254, 283 (가))
        new = dict(row.get("hold_new_inputs") or {})
        new.update({no: mapped[no] for no in held_nos if mapped.get(no)})
        dropped_nos = [no for no in held_nos if no in mapped and mapped[no] is None]
        counts = [no_bundle_sha12(rep, held_nos, folder_path, others + extra, new, dropped_nos, g) for g in guides]
        if has_change_inputs(row):
            change_check(row, rep, folder_path, new, dropped_nos,
                         others + [resolve_path(folder_path, dri.clean(p)) for p in extra], guides)
    if not has_change_inputs(row) and row["hold_input_sha12"] in counts:
        raise Stop(RESOLVE_REFUSED, RESOLVE_HEAD + ". 보류 때와 입력 문서가 같아 풀지 않았다",
                   hint="보류 이유대로 입력 문서를 바꾼 뒤 다시 부르게 안내한다", detail={"요청 ID": row["id"], "상태": status})
    return counts[0]


def cmd_resolve(args):
    req_path, n, folder_path, req = open_request(args.request_json)
    try:
        return resolve_holds(args, req_path, n, folder_path, req)
    except Stop as e:
        raise held_stop(e, req, sorted(set(args.id)))


def resolve_holds(args, req_path, n, folder_path, req):
    """해결 표기(작업목록 47-4, 47-4-2). 틀린 번호(없거나 보류가 아닌 번호)가 섞였거나 받은 요청의 보류 상태가 섞였으면 호출 전체를
    거절하고, 표기 하나를 모든 번호에 쓴다. 덜 고쳐진 '보류(문서 보강 필요)'만 '못 풂'으로 두고 나머지를 풀며, 하나도 풀지 못하면
    RESOLVE_REFUSED 로 멈추고 요청서를 쓰지 않는다. 다시 계획은 풀린 번호 가운데 가장 앞 자리부터 한 번이다."""
    ensure_latest(req_path, n, RESOLVE_MARK)
    ids = in_order(args.id, RESOLVE_MARK)
    if args.reason_file and not args.reject:
        raise Stop(RESOLVE_REFUSED, "거절 이유 파일은 거절 표기와 함께만 받는다", hint="'--reason-file'은 '--reject'와 함께 준다")
    name, _ = own_name(req_path, "요청")
    folder = Folder(folder_path, name)
    expected = folder.get("설계 리포트", n)
    if expected is None or not same_file(args.design_report, expected):
        raise Stop(RESOLVE_REFUSED, RESOLVE_HEAD + ". '--design-report'로 받은 설계 리포트가 요청서와 같은 "
                                    "작업 폴더의 %d차 설계 리포트가 아니다" % n,
                   reason=RESOLVE_HEAD + ". 받은 설계 리포트가 요청서와 같은 작업 폴더의 %d차 설계 리포트가 아니다" % n,
                   hint="요청서가 있는 작업 폴더의 %d차 설계 리포트 경로를 '--design-report'로 주고 같은 명령을 다시 부른다" % n,
                   detail={"받은 설계 리포트": os.path.abspath(args.design_report),
                           "맞아야 할 설계 리포트": expected or os.path.join(
                               folder_path, "%s-온톨로지-설계-리포트%s.md" % (name, "" if n == 1 else "-%d차" % n))})
    rep = read_design_report(expected)
    rows = {r["id"]: r for r in req["requests"]}
    refuse_wrong(ids, wrong_requests(ids, rows, RESOLVE_MARK), RESOLVE_MARK)
    held = [rows[rid] for rid in ids]
    states = sorted({r["status"] for r in held}, key=HOLDS.index)
    if len(states) > 1:
        raise Stop(RESOLVE_REFUSED, RESOLVE_HEAD + ". 받은 보류 요청의 상태가 섞였다(%s). 한 호출의 요청은 모두 "
                   "같은 보류 상태여야 한다" % ", ".join("요청 %d '%s'" % (r["id"], r["status"]) for r in held),
                   hint="상태별로 나눠 부르게 안내한다. '보류(문서 보강 필요)'는 '--resolve <ID> [<ID> ...]'만 주고, 승인 필요 두 "
                        "상태는 같은 상태끼리 '--accept'나 '--reject'를 붙인다",
                   detail={"앞 상태": None, "상태": {str(r["id"]): r["status"] for r in held}})
    state = states[0]
    mark = "accept" if args.accept else "reject" if args.reject else None
    refuse = MARK_FOR[state](mark)
    if refuse:
        raise Stop(RESOLVE_REFUSED, RESOLVE_HEAD + ". %s" % refuse, hint=RESOLVE_MARK.not_held_hint,
                   detail={"상태": state})
    reason = None
    if args.reason_file:
        try:
            reason = masked(read_raw(args.reason_file)).rstrip() or None
        except (OSError, UnicodeDecodeError) as e:
            raise Stop(PLAN_INPUT, "거절 이유 파일을 읽지 못했다", detail={"파일": args.reason_file, "까닭": str(e)})
    mapped, extra = {}, []
    if state == NEED_DOC:
        mapped = read_change_map(args.map, rep) if args.map else {}       # 바꿀 입력 대응표(결정 283 (가))
        extra = list(args.extra or [])
        missing = [p for p in extra if not os.path.isfile(resolve_path(folder_path, dri.clean(p)))]
        missing += [full for full in mapped.values() if full is not None and not os.path.isfile(full)]
        if missing:
            raise Stop(PLAN_INPUT, "더한 입력 파일이 없어 해결 표기를 받지 않았다",
                       hint="'--extra'와 '--map'으로 준 경로에 파일이 있는지 확인한 뒤 다시 부른다", detail={"없는 파일": missing})
    guides = held_guide_values(rep, folder) if state == NEED_DOC else []
    plan_round = plan_round_of(req, folder_path)
    records, missed = {}, {}
    for row in held:
        base = {"at": today(), "plan_round": plan_round}
        try:
            if state == NEED_DOC:
                base.update(decision=INPUT_CHANGED, reason=None, input_sha12=check_doc_inputs(row, rep, folder_path, mapped, extra, guides))
            else:
                base.update(decision=ACCEPTED if mark == "accept" else REJECTED, reason=reason if mark == "reject" else None,
                            input_sha12=None)
        except Stop as e:
            if e.code != RESOLVE_REFUSED:
                raise
            missed[row["id"]] = e
            continue
        records[row["id"]] = {"decision": base["decision"], "at": base["at"], "plan_round": plan_round, "reason": base["reason"],
                              "input_sha12": base["input_sha12"], "hold_reason": row["hold_reason"], "proposal": row["proposal"],
                              "plan_nos": plan_numbers(row["hold_reason"], row["proposal"])}
    undone = {rid: hold_result(rid, UNDONE, rows[rid], stop.reason) for rid, stop in missed.items()}
    if not records:
        if len(ids) == 1:
            raise missed[ids[0]]
        raise Stop(RESOLVE_REFUSED, "%s. 받은 요청을 하나도 풀지 못했다. %s" % (RESOLVE_MARK.refused, missed_text(missed)),
                   hint="번호마다 못 한 까닭을 사람에게 알린다. " + missed_hints(missed),
                   detail={"앞 상태": state, HOLD_RESULTS: [undone[rid] for rid in ids]})
    becomes, result = (NEED_REGEN, APPROVED_RESULT) if state == NEED_REGEN and mark == "accept" else (NORMAL, RESOLVED)
    again = []
    for rid, record in records.items():
        row = rows[rid]
        if becomes == NEED_REGEN and approved_regen(row):
            again.append(rid)
        else:
            row["resolutions"].append(record)
        row["status"] = becomes
        if becomes == NORMAL:
            clear_hold(row)
    written = [req_path] if write_json(req, req_path) else []
    written += write_views(req, req_path)
    replan = None if becomes == NEED_REGEN else first_in_order(req, records)
    detail = {HOLD_RESULTS: [undone.get(rid) or hold_result(rid, result, rows[rid]) for rid in ids],
              "요청 ID": ids, "앞 상태": state, "기록": {str(rid): rows[rid]["resolutions"][-1] for rid in records},
              "다시 계획할 자리": replan, "이미 승인함": again, "쓴 파일": written}
    done = sorted(records)
    if replan is None:
        message, hint = done_lines(ids, missed, "생성부터 다시 하기로 한 요청을 승인했다",
                                   "생성부터 다시 하기로 한 요청(%s)을 승인했다.%%s" % dotted(done),
                                   "계획서를 고치지 않고 'record'만 다시 수행한 뒤 '--create'로 같은 작업 폴더에서 생성부터 다시 하라고 알린다")
        return None, message, hint, detail, EXIT_PASS
    decision = records[done[0]]["decision"]
    message, hint = done_lines(ids, missed,
                               "요청의 보류를 풀고 '%s'%s 남겼다. 그 요청 자리부터 다시 계획한다" % (decision, object_particle(decision)),
                               "요청 %s의 보류를 풀고 '%s'%s 남겼다.%%s 요청 %d 자리부터 다시 계획한다"
                               % (dotted(done), decision, object_particle(decision), replan),
                               "요청 ID %d 자리부터 끝까지 요청 순서대로 계획을 다시 세우고 'record'를 수행한다. 풀린 요청은 detail '기록'의 "
                               "보류 이유·해결 제안·관련 계획 No.를 읽고 계획한다" % replan)
    return None, message, hint, detail, EXIT_PASS


# ── 삭제 표기 ─────────────────────────────────────────────────────────────────

# 이어진 계획과, 다시 본 뒤 그대로 둔 계획을 내는 detail 칸
REVIEW, LEFT_AS_IS = "다시 볼 계획", "지운 계획을 가리키는 계획"
CANCEL_SENTENCE = re.compile(r"\s*(?:P-[1-9]\d*(?:[\s,·]+P-[1-9]\d*)*\s*취소[\s,·.]*)+")


def cancel_sentence(text):
    """계획 번호와 「취소」만 적은 문장이 지우려는 계획 No. 목록. 보기 「P-9 취소」, 「P-9, P-12 취소」. 다른 말이 하나라도 섞이면 빈
    목록이고 그 문장은 요청으로 적는다(작업목록 47-4-3 물음 4)."""
    text = unicodedata.normalize("NFKC", text or "")
    return [m.group(0) for m in PLAN_NO.finditer(text)] if CANCEL_SENTENCE.fullmatch(text) else []


def cancelled_nos(plan):
    return {p["plan_no"] for p in plan["past_plans"] if p["ended"] == CANCELLED}


def review_rows(plan, gone, req):
    """지운 계획 gone 과 이어진 지금 계획. 모델이 이 행만 읽고 영향을 받는 것만 한 번 다시 세운다(작업목록 47-4-3 물음 2). 취소 요청만
    맡은 행은 뺀다. 이어진 까닭은 넷이다. 관계가 `이어 고침`, 글(바뀔 모습·충돌·판단 근거·연쇄 대상·「결정할 것」 물음)에 지운 계획 No.가 있음,
    지운 계획과 같은 설계 옵션 변경을 맡음, 지운 계획이 물음의 기준을 정하던 홉 수 물음. 뒤의 둘은 글에 계획 No.가 없어도 바탕이
    사라진 계획이라 요청으로 찾는다. 글이 지운 계획에 기대는지는 낱말로 가르지 않고 모두 낸다."""
    by_id = {r["id"]: r for r in req["requests"]}
    ended = [p for p in plan["past_plans"] if p["ended"] == CANCELLED and p["plan_no"] in gone]
    asks = {d["plan_no"]: d for d in plan["decisions"]}
    cancels = {i for _, by in plan_links(plan) for i in by}
    out = []
    for row in sorted(plan["plans"], key=lambda r: plan_key(r["plan_no"])):
        if set(row["request_ids"]) <= cancels:
            continue
        kind, to = RELATION.fullmatch(row["relation"]).groups()
        ask = asks.get(row["plan_no"], {})
        text = [row["after"], row["conflict"], row["grounds"], row.get("chained")]
        text.append(json.dumps({k: v for k, v in ask.items() if k != "plan_no"}, ensure_ascii=False))
        told = [no for no in plan_numbers(*text) if no in gone]
        hop = hop_target(ask) or hop_target(row.get("hop_pick"))
        why, nos = [], set(told)
        if kind == "이어 고침" and to in gone:
            why.append("앞 계획과의 관계가 '%s'이다" % row["relation"])
            nos.add(to)
        if told:
            why.append("글에서 %s%s 가리킨다" % ("·".join(told), object_particle(told[-1])))
        for p in ended:
            shared = set(p["request_ids"]) & set(row["request_ids"])
            options = [by_id[i] for i in p["request_ids"] if i in by_id and by_id[i]["source"] == opt.OPTION_SOURCE]
            hops = any((opt.parse_change(o["change"]) or ("",))[0] == "max_hops" for o in options)
            if any(o["id"] in shared for o in options):
                why.append("%s%s 같은 설계 옵션 변경을 맡았다" % (p["plan_no"], particle(p["plan_no"], "과", "와")))
            elif hop and (shared or hops):
                why.append("%s%s 정하던 홉 수를 물은 계획이다" % (p["plan_no"], particle(p["plan_no"], "이", "가")))
            else:
                continue
            nos.add(p["plan_no"])
        if why:
            out.append({"계획 No.": row["plan_no"], "요청 ID": list(row["request_ids"]), "지운 계획": sorted(nos, key=plan_key), "까닭": why})
    return out


def planned_where(row, case):
    """보류가 아닌 요청을 지우지 않는 까닭과 대신 고를 계획 번호. 고를 번호에는 그 요청의 계획('할 일 없음' 빼고) 가운데
    plan_refusals 가 거절하지 않는 계획만 넣는다. plan_refusals 는 거절한 계획이 남는다고 보고 나머지를 다시 보므로, 고를 번호만 골라
    지워도 다시 거절되지 않는다. 거절되는 계획은 번호마다 거절 까닭을 따로 적고, 고를 번호가 없으면 고르라는 문장 없이 그 까닭만 적는다
    (작업목록 47-4-3-4, 관문 48 결함 3, 관문 48 2차 결함 1). 맡은 계획이 모두 바뀐 문서를 반영해 지울 수 없는 계획이면 문서를
    되돌리라고 한 줄로 적는다."""
    plan = case.plan if case else None
    rid = row["id"]
    head = "요청 %d%s" % (rid, particle(str(rid), "은", "는"))
    if row["status"] == DROPPED:
        return "%s 이미 지운 요청이다" % head
    if is_generation(row):
        return "%s 생성 중에 이미 반영한 답이라 지울 것이 없다" % head
    if row["source"] in CHANGED_INPUT:
        doc = CHANGED_INPUT[row["source"]]
        return unrevertable(head, "%s가 바뀌어 생긴 요청이라" % doc, doc)
    if plan is None:
        return "%s 아직 세운 계획이 없다" % head
    now = sorted((r for r in plan["plans"] if rid in r["request_ids"]), key=lambda r: plan_key(r["plan_no"]))
    live = [r for r in now if r["feasibility"] != NOTHING]
    if live:
        nos = [r["plan_no"] for r in live]
        named, refused, bound = "·".join(nos), plan_refusals(nos, case), [changed_plan(r, case) for r in live]
        if all(bound):
            doc = one_doc(b[1] for b in bound)
            return unrevertable(head, "바뀐 %s를 반영하는 계획 %s%s 맡아" % (doc, named, particle(named, "이", "가")), doc)
        said = "%s 계획 %s%s 맡는다" % (head, named, particle(named, "이", "가"))
        if not refused:
            return said + ". 지우려면 그 계획 번호를 고른다"
        pick = [no for no in nos if no not in refused]
        if pick:
            said += ". 지우려면 %s%s 고른다" % ("·".join(pick), object_particle(pick[-1]))
        return ". ".join([said] + [refused[no] for no in nos if no in refused])
    if now:
        last = now[-1]["plan_no"]
        return "요청 %d의 계획 %s%s 고칠 것이 없는 계획이라 지울 것이 없다" % (
            rid, "·".join(r["plan_no"] for r in now), particle(last, "은", "는"))
    ended = [p for p in plan["past_plans"] if p["ended"] != REFLECTED and rid in p["request_ids"]]
    if ended:
        return "요청 %d의 계획은 이미 %s" % (rid, "지웠다" if any(p["ended"] == CANCELLED for p in ended) else "끝났다")
    return "%s %s" % (head, "바꿀 곳이 없어 계획 없이 끝냈다" if any(x["request_id"] == rid for x in plan["no_change"])
                      else "아직 계획을 세우지 않았다")


def past_where(no, case):
    """지금 계획에 없는 계획 No.를 지우지 않는 까닭과 대신 고를 계획 번호. 이어진 지금 계획이 거절되는 계획이면 그 번호를 고르라고 하지
    않고 그 계획의 거절 까닭을 적는다(관문 48 결함 3)."""
    plan = case.plan
    head = "%s%s" % (no, particle(no, "은", "는"))
    own = {p["plan_no"]: p for p in plan["past_plans"] if p["ended"] != REFLECTED}
    reflected = next((p for p in plan["past_plans"] if p["ended"] == REFLECTED and p["plan_no"] == no), None)
    if no not in own:
        if reflected is None:
            return "계획서에 그 번호의 계획이 없어 삭제 표기를 받지 않았다"
        return "%s %s차에 반영된 계획이라 지울 수 없다. 되돌리려면 새로 요청한다" % (
            head, APPLY_MARK.fullmatch(reflected["ended_by"]).group(1))
    if own[no]["ended"] == CANCELLED:
        return "%s 이미 지운 계획이다" % head
    last, seen = no, set()
    while last in own and own[last]["ended"] != CANCELLED and last not in seen:
        seen.add(last)
        last = own[last]["ended_by"]
    row = next((r for r in plan["plans"] if r["plan_no"] == last), None)
    changed = "%s %s%s 바뀌었" % (head, last, particle(last, "으로", "로"))
    if row is not None and row["feasibility"] != NOTHING:
        refused = plan_refusals([last], case).get(last)
        if refused:
            return "%s고 %s" % (changed, refused)
        return "%s다. 지우려면 %s%s 고른다" % (changed, last, object_particle(last))
    if row is not None:
        return "%s고 %s%s 고칠 것이 없는 계획이라 지울 것이 없다" % (changed, last, particle(last, "은", "는"))
    if last in own and own[last]["ended"] == CANCELLED:
        return "%s고 %s%s 이미 지운 계획이다" % (changed, last, particle(last, "은", "는"))
    return "%s 이미 끝난 계획이라 지울 것이 없다" % head


def one_doc(docs):
    """문서 이름들('CQ 문서'·'입력 문서')을 하나로 적는다. 모두 'CQ 문서'면 'CQ 문서', 아니면 '입력 문서'다."""
    docs = set(docs)
    return docs.pop() if len(docs) == 1 else CHANGED_INPUT[INPUT_SOURCE]


def report_input_nos(places):
    """설계 리포트 자리 칸에서 3절 자리('3절 입력 No.1', '3절 No.1~3')가 가리키는 입력 No. 글자들."""
    return {str(n) for item in places.split(" · ") if re.match(r"3절\s", item.strip())
            for a, b in INPUT_PLACE.findall(item) for n in range(int(a), int(b or a) + 1)}


def changed_plan(row, case):
    """지워도 바뀐 입력 문서가 그대로라 계획대로 고치기가 관문 1에서 멈추는 계획이면 (까닭 글, 문서 이름, 바뀐 문서 요청만 맡음), 아니면
    None. 바뀐 문서 요청(CHANGED_INPUT)을 하나라도 맡은 계획(①, 작업목록 47-4-3-1, 47-4-3-4 대리 결정 11), 계획서 base.new_inputs 의
    No.를 설계 리포트 3절에 옮기는 계획(②), 성격이 '입력 변경'이고 보류 때 바꿀 입력이 바뀌어 풀린 요청(마지막 해결 기록 '입력 바뀜')을
    맡은 계획(③)이다. ③은 ①·②로 잡히지 않는데 바뀐 입력 문서가 있는 계획이다. 보류(문서 보강 필요)인 요청을 풀려고 입력 문서를
    경로를 바꾸지 않고 제자리에서 고치면 바뀐 문서가 base.new_inputs 에 오지 않기 때문이다. 바뀐 입력 문서가 없는 '입력 변경'
    계획(설계 옵션 변경을 맡은 계획 등)은 지금처럼 지운다(47-4-3-4 대리 결정 12를 좁힌 야간 대리 결정 20, 관문 48)."""
    by_id = {r["id"]: r for r in case.req["requests"]}
    source = {rid: r["source"] for rid, r in by_id.items()}
    held = [source.get(rid) for rid in row["request_ids"]]
    changed = [s for s in held if s in CHANGED_INPUT]
    if changed:
        doc, only = one_doc(CHANGED_INPUT[s] for s in changed), len(changed) == len(held)
        return "%s가 바뀌어 생긴 요청%s 맡은 계획이라" % (doc, "만" if only else "을 다른 요청과 함께"), doc, only
    base = case.plan["base"]
    new = report_input_nos(row["report_places"]) & set(base.get("new_inputs") or {})
    if new:
        doc = one_doc("CQ 문서" if no in base["cq"] else "입력 문서" for no in new)
        return "바뀐 %s를 설계 리포트에 옮기는 계획이라" % doc, doc, False
    if row["nature"] == INPUT_NATURE and any((by_id.get(rid, {}).get("resolutions") or [{}])[-1].get("decision") == INPUT_CHANGED
                                             for rid in row["request_ids"]):
        return "바뀐 입력 문서를 설계 리포트에 옮기는 계획이라", "입력 문서", False
    return None


def unrevertable(head, why, doc):
    """계획을 지워도 바뀐 문서 doc 가 돌아오지 않아 지우지 않는 까닭(작업목록 47-4-3-1·47-4-3-2). 사람이 읽으므로 업무 말로만 적는다."""
    return "%s %s 지울 수 없다. 계획을 지워도 바뀐 %s는 돌아오지 않는다. 이 변경을 거두려면 %s를 되돌린 뒤 다시 요청한다" % (
        head, why, doc, doc)


def wrong_plans(nos, case):
    """틀린 계획 번호 {계획 No.: Stop}. 까닭 글은 plan_refusals 가 정한다."""
    return {no: Stop(DROP_REFUSED, text, hint=DROP_MARK.not_held_hint) for no, text in plan_refusals(nos, case).items()}


def plan_refusals(nos, case):
    """nos 를 한 호출에 지울 때 받지 않는 계획 번호 {계획 No.: 까닭 글}. 거절 글이 대신 고를 번호를 적을 때도 이 함수로 그 번호가 다시
    거절되지 않는지 본다(관문 48 결함 3). 지금 계획 가운데 '할 일 없음'이 아닌 행만 받는다. 바뀐 입력 문서를 반영하는 계획(changed_plan)도
    받지 않는다. 지워도 바뀐 문서는 그대로라 계획대로 고치기가 관문 1에서 멈추기 때문이다(작업목록 47-4-3-1, 47-4-3-4). 바뀐 문서
    요청만 맡은 계획은 홉 수를 보기 전에 거절하고, 나머지는 홉 수를 본 뒤에 거절해 홉 수 까닭 글이 먼저 나오게 한다. 홉 수 상한을
    바꾸는 계획을 남긴 채 그 때문에 물은 홉 수 계획만 지우는 번호도 받지 않는다. 남기면 물음도 답도 없는 질문이 생겨 계획서 검사에
    걸리기 때문이다. 'CQ 변경(CQ 번호)' 요청을 맡은 '가능' 계획이 남는데 그 질문의 홉 수 물음이나 답(hop_pick)만 지우는 번호도 같은
    까닭으로 받지 않는다(작업목록 47-4-3-2). 바뀐 통과 조건은 계획서에 없어 물음이 처음부터 빠졌는지는 가리지 못하고, 있던 물음을
    지우는 것만 막는다. 거절한 번호는 지워지지 않고 남으므로, 남은 번호만 지울 때 다시 거절되는 번호가 없어질 때까지 다시 본다. 그래서
    거절되지 않은 번호는 그 번호만 골라 지워도 받는다. 홉 수 계획을 함께 고르라고 할 때도 함께 고를 계획이 거절되면 고르라고 하지
    않고 그 계획의 거절 까닭을 잇는다(관문 48 2차 결함 1)."""
    def head(no):
        return "%s%s" % (no, particle(no, "은", "는"))
    if case is None:
        return {no: "아직 세운 수정 계획이 없어 삭제 표기를 받지 않았다" for no in nos}
    plan, out = case.plan, {}
    now = {r["plan_no"]: r for r in plan["plans"]}
    bound = {no: changed_plan(now[no], case) for no in nos if no in now}
    for no in nos:
        if no not in now:
            out[no] = past_where(no, case)
        elif now[no]["feasibility"] == NOTHING:
            out[no] = "%s 고칠 것이 없는 계획이라 지울 것이 없다" % head(no)
        elif bound[no] and bound[no][2]:
            out[no] = unrevertable(head(no), bound[no][0], bound[no][1])
    asks = {d["plan_no"]: d for d in plan["decisions"]}
    while True:
        going = set(nos) - set(out)
        after = dict(plan, plans=[r for r in plan["plans"] if r["plan_no"] not in going],
                     decisions=[d for d in plan["decisions"] if d["plan_no"] not in going])
        change, _, _, moved, missing = hop_state(after, case.req, case.rep)
        asked = {hop_target(d) for d in after["decisions"]} | {hop_target(r.get("hop_pick")) for r in after["plans"]
                                                               if r["feasibility"] == FEASIBLE}
        found = {}
        for no in sorted(going, key=plan_key):
            cq = hop_target(asks.get(no)) or hop_target(now[no].get("hop_pick"))
            if cq in missing:
                found[no] = hop_keep_text(head(no), no, change[2], nos, out, case)
            elif cq in moved and cq not in asked:
                doc = CHANGED_INPUT[CQ_NUMBER_SOURCE]
                found[no] = unrevertable(head(no), "%s에서 바뀐 %s의 홉 수를 물은 계획이라" % (doc, cq), doc)
            elif bound[no]:
                found[no] = unrevertable(head(no), bound[no][0], bound[no][1])
        if not found:
            return out
        out.update(found)


def hop_keep_text(head, no, keep, nos, out, case):
    """홉 수 상한을 바꾸는 계획 keep 을 남긴 채 그 때문에 물은 홉 수 계획 no 만 지우는 번호의 까닭. keep 을 함께 지울 수 있으면 함께
    고르라고 하고, keep 이 거절되는 계획이면 그 까닭을 잇는다. 이 호출에서 이미 거절한 keep 은 까닭이 같은 글에 함께 나간다."""
    named = "·".join(keep)
    said = "%s %s%s 바꾸는 홉 수 때문에 물은 계획이라" % (head, named, particle(named, "이", "가"))
    with_keep = "%s %s%s 함께 지워야 하는데" % (said, named, particle(named, "과", "와"))
    if set(keep) <= set(nos):
        refused = [k for k in keep if k in out]
        return "%s %s%s 지울 수 없다" % (with_keep, "·".join(refused), particle(refused[-1], "은", "는")) if refused else \
            "%s 혼자 지울 수 없다" % said
    together = plan_refusals(sorted(set(keep) | {no}, key=plan_key), case)
    if not together:
        return "%s 혼자 지울 수 없다. %s%s 함께 고른다" % (said, named, object_particle(named))
    refused = [k for k in keep if k in together]
    return "%s %s" % (with_keep, ". ".join(together[k] for k in refused)) if refused else together[no]


def cancel_request(row, edition, target):
    """지운 계획 하나의 취소 요청 행(번호는 뒤에 매긴다). 글에는 계획 번호만이 아니라 지운 계획의 바뀔 모습도 적는다. 차수가 오르면 계획
    번호가 새로 매겨져 번호만으로는 무엇을 지웠는지 알 수 없기 때문이다. 바뀔 모습의 「」는 “”로 옮긴다. 요청 글의 「」는 사람이 한 말만
    담기 때문이다(12절 원문 칸이 「」 안을 읽는다). 대상 키는 지운 계획이 고치려던 자리이고, 자리가 없으면 그 계획의 첫 요청 대상
    target 이다. 그 대상이 '홉 수:<CQ 번호>'이면 그 질문의 답으로 읽히므로 쓰지 않는다. 같은 계획에서 늘 같은 행이 나온다."""
    plan_no = row["plan_no"]
    places = next((x for x in (row["report_places"], row["definition_places"]) if x != NONE),
                  UNREAD_TARGET if hop_target({"target": target}) else target)
    made = {key: [] if key == "resolutions" else None for key in REQUEST_ROW if key not in ("hold_input_paths", "hold_new_inputs", "reply")}
    made.update(source=HUMAN, basis=edition, target_key=places, reason=ANSWER_REASON, status=NORMAL,
                change="%d차 수정 계획서의 계획 %s%s 지운다. 지운 계획이 바꾸려던 모습은 이렇다. %s"
                       % (edition, plan_no, object_particle(plan_no), row["after"].translate(str.maketrans("「」", "“”"))))
    return made


def cancel_plans(case, nos):
    """계획마다 취소 요청과 취소 행을 더하고, 그 계획을 지난 계획으로 옮기고, 「결정할 것」의 그 행을 뺀다. 계획 회차는 한 번만 올린다.
    {지운 계획 No.: (취소 요청 ID, 취소 행 계획 No.)}. 앞 호출이 요청서만 쓰고 끊겨 같은 취소 요청이 계획 없이 남아 있으면 새로
    만들지 않고 그 요청을 쓴다."""
    plan, req, out, fresh = case.plan, case.req, {}, []
    own = plan["plans"] + [p for p in plan["past_plans"] if p["ended"] != REFLECTED]
    planned = {i for r in own for i in r["request_ids"]}
    top, rid = max(int(r["plan_no"][2:]) for r in own), next_id(case.folder)
    targets = {r["id"]: r["target_key"] for r in req["requests"]}
    for k, no in enumerate(nos, top + 1):
        row, by = next(r for r in plan["plans"] if r["plan_no"] == no), "P-%d" % k
        made = cancel_request(row, case.n, targets.get(row["request_ids"][0], UNREAD_TARGET))
        left = next((r for r in req["requests"] if r["id"] not in planned and {k: v for k, v in r.items() if k != "id"} ==
                     {k: v for k, v in made.items() if k != "id"}), None)
        if left is None:
            left, rid = dict(made, id=rid), rid + 1
            req["requests"].append(left)
            fresh.append(left)
        plan["plans"].remove(row)
        plan["past_plans"].append({"plan_no": no, "request_ids": list(row["request_ids"]), "feasibility": row["feasibility"],
                                   "after": row["after"], "ended": CANCELLED, "ended_by": by})
        plan["plans"].append({"plan_no": by, "request_ids": [left["id"]], "feasibility": NOTHING, "nature": NONE, "report_places": NONE,
                              "definition_places": NONE, "after": "%s의 계획을 이번 차수에 반영하지 않는다" % no, "conflict": "없음",
                              "relation": "%s %s" % (CANCELLED, no), "answer": NONE, "rename": None, "chained": None, "hop_pick": None,
                              "grounds": "사용자가 %s%s 지우라고 했다(요청 %d)" % (no, object_particle(no), left["id"])})
        out[no] = (left["id"], by)
    plan["decisions"] = [d for d in plan["decisions"] if d["plan_no"] not in out]
    plan["plan_round"] += bool(nos)
    fill_basis(req, case.folder, fresh)
    return out


def cmd_drop(args):
    if args.sentence is not None and not cancel_sentence(args.sentence):
        return (None, "계획 번호와 「%s」만 적은 문장이 아니어서 지우지 않았다" % CANCELLED,
                "이 문장은 다른 요청 문장처럼 요청 행으로 적어 'add'로 더하고 계획을 세운다", {"요청으로 적을 문장": args.sentence}, EXIT_PASS)
    keys, rows = (args.id or []) + (args.plan or []) + (cancel_sentence(args.sentence) if args.sentence else []), {}
    try:
        req_path, n, folder_path, req = open_request(args.request_json)
        rows = {r["id"]: r for r in req["requests"]}
        ensure_latest(req_path, n, DROP_MARK, [k for k in keys if isinstance(k, str)])
        return drop_numbers(in_order(keys, DROP_MARK), req_path, n, folder_path, req)
    except Stop as e:
        keys = sorted(set(keys), key=number_key)
        e.detail = dict(e.detail, **undone_results(e, rows, keys),
                        **{"요청 ID": [k for k in keys if isinstance(k, int)], "계획 No.": [k for k in keys if isinstance(k, str)]})
        raise


def drop_numbers(keys, req_path, n, folder_path, req):
    """삭제 표기(작업목록 47-4, 47-4-2, 47-4-3). 보류 요청은 '삭제'로, 반영 전 계획은 '취소'로 끝낸다. 틀린 번호가 하나라도 섞이면 호출
    전체를 거절하고 아무것도 쓰지 않는다. 지운 계획과 이어진 계획이 없으면 record 까지 마치고, 있으면 계획 기준 확인 값을 비워
    apply_block 을 막힘으로 두고 모델이 그 행만 다시 본 뒤 record 를 돌리게 한다. 계획을 세우지 않은 요청이나 기록 뒤 바뀐 문서가 있을
    때도 모델이 이어서 할 일이 있으므로 기록을 마치지 않는다."""
    ids, nos = [k for k in keys if isinstance(k, int)], [k for k in keys if isinstance(k, str)]
    folder = Folder(folder_path, own_name(req_path, "요청")[0])
    plan_path = folder.get("수정 계획서", n)
    case = PlanCase(plan_path) if plan_path else None
    if case is not None:
        faults = case.pair_faults + prefixed(plan_shape_faults(case.plan, n), "수정 계획서")
        if faults:
            raise form_stop("수정 계획서의 형식이 맞지 않아 지우지 않았다", faults)
        req = case.req
    plan, rows = case.plan if case else None, {r["id"]: r for r in req["requests"]}
    basis = plan["basis_sha12"] if case else {}
    # 계획서가 기록한 요청서 해시가 지금 요청서와 다르면 계획이 지금 요청서로 기록되지 않았다. 기록 표가 빈 계획서(write_unrecorded)도
    # 기록되지 않은 것이다(관문 48 2차 결함 2). 요청서를 쓰는 호출은 모두 JSON 을 쓴 뒤 보기를 그리므로, 보기가 아직 기록된 요청서를
    # 그린 채면 앞 호출이 요청서만 쓰고 끊긴 것이다. 그 호출이 지운 보류 요청만 이미 한 일로 받는다(관문 48 결함 2, 야간 대리 결정 24)
    recorded = basis.get("수정 요청서")
    unrecorded = case is not None and recorded != sha12(req_path)
    broken = unrecorded and recorded is not None and view_stamp(req_path) == recorded
    this_round = lambda row: row["status"] == DROPPED and row["dropped"]["plan_round"] == plan["plan_round"]
    wrong = lambda why: dict(wrong_requests(ids, rows, DROP_MARK, why=why, also=lambda row: broken and this_round(row)),
                             **wrong_plans(nos, case))
    out = wrong(lambda row: planned_where(row, case))
    if unrecorded and len(out) == len(keys):
        # 받을 번호가 없으면 계획을 다시 세워야 기록이 맞는다. 받을 번호가 있으면 그 번호만 다시 지우는 호출이 기록까지 간다. 지운
        # 회차는 따지지 않는다. 계획을 함께 지운 호출은 계획 회차를 올리므로 그 호출이 남긴 삭제 기록은 앞 회차다(관문 48 2차 결함 2)
        out = wrong(lambda row: planned_where(row, case) + (UNRECORDED_DROP if row["status"] == DROPPED else ""))
    refuse_wrong(keys, out, DROP_MARK)
    states = {rows[rid]["status"] for rid in ids}
    plan_round = plan["plan_round"] if case else None
    for row in (rows[rid] for rid in ids if rows[rid]["status"] != DROPPED):
        row["status"] = DROPPED
        row["dropped"] = {"at": today(), "plan_round": plan_round, "hold_reason": row["hold_reason"], "proposal": row["proposal"]}
        clear_hold(row)
    moved = changed_since(case, basis) if basis else []
    made = cancel_plans(case, nos) if nos else {}
    review = review_rows(plan, set(nos) if basis else cancelled_nos(plan), req) if case else []
    unplanned = plan_condition_faults(plan, req)[1] if case else []
    detail = {HOLD_RESULTS: [hold_result(rid, DROPPED_RESULT, rows[rid]) for rid in ids],
              PLAN_RESULTS: [plan_result(no, PLAN_CANCELLED) for no in nos],
              "요청 ID": ids, "계획 No.": nos, "앞 상태": states.pop() if len(states) == 1 else None,
              "기록": {str(rid): rows[rid]["dropped"] for rid in ids},
              "취소 요청": {no: rid for no, (rid, _) in made.items()}, "취소 행": {no: by for no, (_, by) in made.items()},
              REVIEW: review, "같은 요청의 남은 계획": same_request_rows(plan, nos) if nos else [],
              "지운 계획을 적은 보류 요청": holds_naming(req, nos), "계획 없는 요청": unplanned, "기록 뒤 바뀐 문서": moved}
    said = []
    if ids:
        said.append("보류 요청을 지우고 삭제 기록을 남겼다" if keys == ids[:1] else
                    "요청 %s의 보류를 지우고 삭제 기록을 남겼다" % dotted(ids))
    if nos:
        said.append("계획 %s%s 지웠다" % ("·".join(nos), object_particle(nos[-1])))
    if case is not None and not (review or unplanned or moved):
        _, _, told, recorded, _ = record_case(case)
        detail.update(recorded)
        said.append("계획은 다시 세우지 않는다")
        hint = ("계획을 다시 세우지 않고 'record'도 다시 부르지 않는다. 기록과 두 보기까지 이 명령이 마쳤다. 모델이 쓴 글이 없으므로 두 "
                "보기의 문장 검사도 하지 않는다. " + told)
    elif case is None:
        detail["쓴 파일"] = ([req_path] if write_json(req, req_path) else []) + write_views(req, req_path)
        said.append("계획은 다시 세우지 않는다")
        hint = "수정 계획서가 없어 기록할 계획이 없다. 지운 요청과 삭제 기록을 결과 보고에 적는다"
    else:
        detail["쓴 파일"] = write_unrecorded(case, review, unplanned)
        todo = []
        if review:
            said.append("지운 계획과 이어진 계획(%s)을 확인한다" % ", ".join(r["계획 No."] for r in review))
            todo.append("'%s'의 행만 읽고 영향을 받는 것만 한 번 다시 세운다. 받지 않는 행은 그대로 둔다" % REVIEW)
        if unplanned:
            said.append("계획이 없는 요청(%s)의 계획을 세운다" % ids_text(unplanned))
            todo.append("'계획 없는 요청'의 계획을 세운다")
        if moved:
            said.append("계획을 세운 뒤 바뀐 문서(%s)를 요청으로 적는다" % ", ".join(moved))
            todo.append("'기록 뒤 바뀐 문서'를 바뀐 입력으로 요청에 적고 계획을 세운다")
        hint = ("%s. 이어서 'record'를 돌린다. 계획 회차는 %s" % (". ".join(todo), "이 명령이 올렸으므로 다시 올리지 않는다" if nos else
                                                  "계획을 고쳤을 때만 하나 올린다"))
    hint += (". '%s'는 실행 결과 hold_results 에, '%s'는 plan_results 에 그대로 옮기고, 쓴 뒤 'result-check <실행 결과 파일> %s'로 받은 "
             "번호가 모두 있는지 확인한다" % (HOLD_RESULTS, PLAN_RESULTS, " ".join("--%s %s" % ("id" if isinstance(k, int) else "plan", k) for k in keys)))
    return None, ". ".join(said), hint, detail, EXIT_PASS


def changed_since(case, basis):
    """계획을 기록한 뒤 바뀐 앞 차수 문서와 입력의 이름. 이 호출이 기록을 마치면 바뀐 문서가 계획에 반영된 것처럼 보이므로 따로 낸다."""
    return [k for k in case.moved_since(basis) if k not in ("계획서", "수정 요청서")]


def same_request_rows(plan, nos):
    """지운 계획과 같은 요청을 맡은 남은 계획 [{요청 ID, 지운 계획, 남은 계획}]. 계획 하나만 지워도 요청의 다른 계획은 그대로 남는다."""
    out = []
    for p in plan["past_plans"]:
        for rid in p["request_ids"] if p["plan_no"] in nos and p["ended"] == CANCELLED else ():
            left = [r["plan_no"] for r in plan["plans"] if rid in r["request_ids"]]
            if left:
                out.append({"요청 ID": rid, "지운 계획": p["plan_no"], "남은 계획": sorted(left, key=plan_key)})
    return out


def holds_naming(req, nos):
    """보류 이유나 해결 제안에 지운 계획 No.를 적은 보류 요청 [{요청 ID, 지운 계획}]. 상태는 바꾸지 않고 사람에게 알리기만 한다."""
    found = [(r["id"], [no for no in plan_numbers(r["hold_reason"], r["proposal"]) if no in nos]) for r in req["requests"]
             if r["status"] in HOLDS]
    return [{"요청 ID": rid, "지운 계획": told} for rid, told in found if told]


def write_unrecorded(case, review, unplanned):
    """모델이 이어서 할 일이 남은 계획서를 기록하지 않은 상태(계획 기준 확인 값 없음)로 쓴다. 그러면 apply_block 이 막힘이 되어, 모델이
    record 를 돌리기 전에 끊겨도 앞 호출의 「시작할 수 있음」이 남지 않는다. 다시 볼 행과 계획 없는 요청 때문에 생긴 어긋남은 두고, 다른
    어긋남이 있으면 아무것도 쓰지 않고 멈춘다."""
    plan, req, watched = case.plan, case.req, {r["계획 No."] for r in review}
    spots = {"수정 계획서 %s[%d]" % (key, i) for key in ("plans", "decisions") for i, r in enumerate(plan[key]) if r["plan_no"] in watched}
    faults = [f for f in case.form_faults(hold_hash=False)[0] if not (
        f["자리"].split(".")[0] in spots or ("(조건 4)" in f["까닭"] and f.get("요청 ID") in unplanned))]
    if faults:
        raise form_stop("수정 계획서의 형식이 맞지 않아 지우지 않았다", faults)
    unpicked = case.unpicked()
    written = [case.req_path] if write_json(req, case.req_path) else []
    plan["basis_sha12"] = {}
    if put_block(plan, case.plan_path, case):
        written.append(case.plan_path)
    return written + write_views(req, case.req_path, plan, case.plan_path, unpicked)


def archive_files(folder_path, name):
    """덮어쓰기 확인을 승인하면 보관 폴더로 옮길 작업 폴더 바로 아래 파일 경로(NFC 이름) 목록과, 입력 사본 폴더가 있으면 그
    폴더 경로(결정 232·272). 입력대응·되짚기 파일도 앞 산출물이다."""
    out = []
    for raw in listing(folder_path):
        text = nfc(raw)
        owner, archived = owner_name(text)
        if os.path.isfile(os.path.join(folder_path, raw)) and any(text.startswith(name + h) for h in ARCHIVE_HEADS) \
                and not text.startswith(name + OVERWRITE_HEAD) and owner in (None, name) and archived is not False:
            out.append(os.path.join(folder_path, text))     # 다른 이름의 파일과 남기는 꼬리의 파일은 뺀다(결정 303)
    copies = os.path.join(folder_path, idl.COPIES)
    if os.path.isdir(copies):
        out.append(copies)
    return out


def free_name(folder, base, is_dir):
    """보관 폴더 folder 에서 base 를 둘 빈 이름을 골라 먼저 잡는다(결정 312). 있으면 파일은 확장자 앞, 폴더는 끝에 -2, -3을 붙인다.
    빈 파일(O_EXCL)이나 빈 폴더를 만들어 잡고, 그 사이에 이름이 생겼으면(FileExistsError) 다음 번호로 다시 고른다."""
    stem, ext = (base, "") if is_dir else os.path.splitext(base)
    k = 1
    while True:
        path = os.path.join(folder, base if k == 1 else "%s-%d%s" % (stem, k, ext))
        k += 1
        if os.path.lexists(path):
            continue
        try:
            if is_dir:
                os.mkdir(path)
            else:
                os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except FileExistsError:
            continue
        return path


def archive_into(folder_path, files):
    """files 를 <작업 폴더>/보관/<날짜>/ 로 옮긴다(결정 312). 잡아 둔 빈 자리를 os.replace(파일)·os.rename(폴더)로 바꾼다. 옮기지
    못한 파일은 잡아 둔 자리를 지우고 까닭과 함께 돌려준다. (보관 폴더, 옮긴 파일, 옮기지 못한 파일)이다."""
    box = os.path.join(folder_path, "보관", today())
    moved, failed = [], []
    for src in files:
        is_dir = os.path.isdir(src) and not os.path.islink(src)
        dst = None
        try:
            os.makedirs(box, exist_ok=True)
            dst = free_name(box, os.path.basename(src), is_dir)
            (os.rename if is_dir else os.replace)(src, dst)
            moved.append({"파일": src, "옮긴 자리": dst})
        except OSError as e:
            if dst is not None:
                try:
                    (os.rmdir if is_dir else os.remove)(dst)
                except OSError:
                    pass
            failed.append({"파일": src, "까닭": "%s: %s" % (type(e).__name__, e.strerror or e)})
    return box, moved, failed


def no_regen(folder_path, names, detail, archive=False):
    """승인된 재생성 요청이 없을 때의 회신. 보관할 파일이 있으면 덮어쓰기 확인을 묻는다(결정 232). archive 면 그 파일을 보관 폴더로
    옮긴다(결정 312)."""
    files = archive_files(folder_path, names[0]) if names else []
    if archive:
        box, moved, failed = archive_into(folder_path, files)
        if failed:
            raise Stop(PLAN_INPUT, "앞 산출물을 보관 폴더로 옮기지 못했다",
                       hint="detail 「옮기지 못한 파일」의 까닭을 사람에게 알린다. 옮긴 파일은 목록에서 빠지므로 까닭을 풀고 같은 명령을 "
                            "다시 부르면 남은 파일만 옮긴다",
                       detail={"보관 폴더": box, "옮긴 파일": moved, "옮기지 못한 파일": failed})
        return (None, "앞 산출물 %d건을 보관 폴더로 옮겼다" % len(moved), "①부터 생성한다", {"보관 폴더": box, "옮긴 파일": moved},
                EXIT_PASS)
    detail.update({"보관할 파일": files, "덮어쓰기 확인": bool(files)})
    if files:
        return (None, "승인된 재생성 요청이 없고 앞 산출물 %d건이 있다" % len(files),
                "덮어쓰기 확인(overwrite)을 묻고, 승인하면 'regen --archive'로 detail 「보관할 파일」을 옮긴 뒤 ①부터 생성한다",
                detail, EXIT_PASS)
    return None, "승인된 재생성 요청이 없고 앞 산출물도 없다", "덮어쓰기 확인 없이 ①부터 생성한다", detail, EXIT_PASS


def cmd_regen(args):
    folder_path = os.path.abspath(args.folder)
    if not os.path.isdir(folder_path):
        raise Stop(PLAN_INPUT, "작업 폴더를 찾지 못했다", detail={"폴더": folder_path})
    if args.archive and args.start:
        raise Stop(PLAN_INPUT, "'--archive'와 '--start'는 함께 받지 않는다",
                   hint="덮어쓰기 확인을 승인했으면 '--archive'만, 승인된 재생성 요청을 이어 가면 '--start'만 붙여 다시 부른다",
                   detail={"폴더": folder_path})
    ensure_no_old(folder_path)
    names = sorted({REPORT_NAME.fullmatch(nfc(raw)).group(1) for raw in listing(folder_path) if REPORT_NAME.fullmatch(nfc(raw))})
    if len(names) > 1:
        raise Stop(PLAN_INPUT, "작업 폴더에 설계 리포트 이름 앞부분이 둘 이상이다", detail={"폴더": folder_path, "이름": names})
    detail = {"승인된 재생성 요청": [], "옮긴 요청": [], "요청서": None, "쓴 파일": [], "옵션 변경": [], "보관할 파일": [],
              "덮어쓰기 확인": False}
    if not names:   # 설계 리포트가 없으면 알려진 산출물 파일 이름 형식에서 이름을 읽는다(결정 303)
        left = sorted({owner_name(raw)[0] for raw in listing(folder_path)
                       if owner_name(raw)[0] and os.path.isfile(os.path.join(folder_path, raw))})
        if len(left) > 1:
            raise Stop(PLAN_INPUT, "작업 폴더에 산출물 이름 앞부분이 둘 이상이다", detail={"폴더": folder_path, "이름": left})
        return no_regen(folder_path, left, detail, args.archive)
    folder = Folder(folder_path, names[0])
    n = folder.highest("설계 리포트")
    req_path = folder.get("수정 요청서", n)
    if req_path is None:
        return no_regen(folder_path, names, detail, args.archive)
    req = load_request(req_path, n)
    approved = [r for r in req["requests"] if approved_regen(r)]
    detail.update({"승인된 재생성 요청": [r["id"] for r in approved], "요청서": req_path,
                   "옵션 변경": [{"요청 ID": r["id"], "바꿀 내용": r["change"]} for r in approved
                                 if r.get("source") == opt.OPTION_SOURCE]})
    if not approved:
        return no_regen(folder_path, names, detail, args.archive)
    if args.archive:
        raise Stop(PLAN_INPUT, "승인된 재생성 요청이 있어 보관하지 않았다",
                   hint="덮어쓰기 확인 없이 'regen --start'로 다음 차수 요청서를 쓴 뒤 ①부터 생성한다",
                   detail={"승인된 재생성 요청": detail["승인된 재생성 요청"], "요청서": req_path})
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


def view_unpicked(plan_path):
    """view 가 그리는 계획서 보기 7절의 고르지 않은 지적. record·check 와 같은 글을 그리려고 PlanCase 로 가린다. 짝 파일이 맞지
    않아 PlanCase 가 멈추면 check 도 같은 자리에서 멈추므로 지적 없이 그린다."""
    try:
        return PlanCase(plan_path).unpicked()
    except Stop:
        return ()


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
        written = [path] if put_block(plan, path) else []
        written += [view_path(path)] if write_text(view_path(path), render_plan(plan, req, path, view_unpicked(path))) else []
    return None, "보기를 다시 그렸다", "보기는 손으로 고치지 않는다", {"보기": view_path(path), "쓴 파일": written}, EXIT_PASS


# ── 실행 ──────────────────────────────────────────────────────────────────────

COMMANDS = {"add": cmd_add, "log": cmd_log, "record": cmd_record, "check": cmd_check, "carry": cmd_carry,
            "resolve": cmd_resolve, "drop": cmd_drop, "regen": cmd_regen, "view": cmd_view}


def plan_number(text):
    """계획 No. 인자. 형식이 다르면 인자 오류다."""
    if not PLAN_NO.fullmatch(text):
        raise argparse.ArgumentTypeError("계획 번호는 P-<숫자> 로 쓴다(받은 값 %s)" % text)
    return text


def parse_args(argv=None):
    p = argparse.ArgumentParser(prog="fix_plan.py", description="수정 요청서·수정 계획서 JSON 기록과 검사, 보기 그리기")
    sub = p.add_subparsers(dest="command", required=True)

    def command(name, help_text):
        c = sub.add_parser(name, help=help_text)
        c.add_argument("--json", action="store_true", help="결과를 JSON 하나로 낸다")
        return c
    c = command("add", "요청 행을 요청서에 더한다")
    c.add_argument("request_json", metavar="<요청서 JSON>")
    c.add_argument("--rows", metavar="<행 JSON 파일>")
    c.add_argument("--answers", metavar="<답 파일>")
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
    c.add_argument("--id", required=True, type=int, action="append", metavar="<ID>", help="요청 ID. 여럿이면 번호마다 거듭 쓴다(--id 14 --id 15)")
    c.add_argument("--design-report", required=True, metavar="<설계 리포트>")
    mark = c.add_mutually_exclusive_group()
    mark.add_argument("--accept", action="store_true")
    mark.add_argument("--reject", action="store_true")
    c.add_argument("--reason-file", metavar="<파일>")
    c.add_argument("--extra", nargs="+", metavar="<경로>")
    c.add_argument("--map", metavar="<바꿀 입력 대응표>")
    c = command("drop", "삭제 표기를 기록한다. 보류 요청은 --id, 반영 전 계획은 --plan 으로 준다")
    c.add_argument("request_json", metavar="<요청서 JSON>")
    c.add_argument("--id", type=int, action="append", metavar="<ID>", help="보류 요청 ID. 여럿이면 번호마다 거듭 쓴다(--id 14 --id 15)")
    c.add_argument("--plan", type=plan_number, action="append", metavar="<P-n>", help="계획 No. 여럿이면 번호마다 거듭 쓴다(--plan P-9 --plan P-12)")
    c.add_argument("--sentence", metavar="<요청 문장>", help="계획 번호와 「취소」만 적은 문장이면 그 계획을 지우고, 아니면 아무것도 하지 않는다")
    c = command("regen", "승인된 재생성 요청을 알리고 --start 면 다음 차수 요청서를 쓴다")
    c.add_argument("folder", metavar="<작업 폴더>")
    c.add_argument("--start", action="store_true")
    c.add_argument("--archive", action="store_true", help="승인된 재생성 요청이 없을 때 보관할 파일을 보관/<날짜>/ 로 옮긴다(결정 312)")
    command("view", "보기만 다시 그린다").add_argument("json_path", metavar="<JSON>")
    args, left = p.parse_known_args(argv)
    if left and args.command in ("resolve", "drop") and any(re.fullmatch(r"-?\d+", x) or PLAN_NO.fullmatch(x) for x in left):
        p.error("남는 인자 %s 를 받지 않았다. '--id' 와 '--plan' 은 번호마다 거듭 쓴다(--id 14 --id 15, --plan P-9 --plan P-12)" % " ".join(left))
    if not left and args.command == "drop" and (args.sentence is not None) == bool(args.id or args.plan):
        p.error("지울 번호를 '--id' 와 '--plan' 으로 주거나 '--sentence' 하나만 준다")
    if left:
        p.error("unrecognized arguments: %s" % " ".join(left))
    return args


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
