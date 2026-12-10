# 결과 보고 서식

명령 넷(생성 `--create`, 요청 적기와 계획 세우기 `--note`, 계획대로 고치기 `--apply`, 검증만 다시 하기 `--verify`)이 끝날 때와, 명령을 하나로 정하지 못했거나 명령에 필요한 입력이 모자라 안내만 하고 끝날 때 내는 결과 보고와 실행 결과 파일의 형식을 정한다. 실행 중에 쓰는 진행 상태 파일의 칸과 걸음 규칙은 4장에, 앱에 내는 파일에서 사람용 글을 만드는 곳은 5장에 둔다. **성공해도 실패해도 실행 결과 파일을 쓴다.** 사람의 답을 기다리는 멈춤에서는 실행이 끝난다. 대화 실행과 물을 수 없는 실행(평가·일괄)은 `status` '멈춤 대기'로 실행 결과 파일을 쓰고, 앱 실행은 실행 결과 파일을 쓰지 않고 멈춤 질문 파일과 진행 상태 파일의 `waiting_file`로 알린다. 답을 받아 이어 가는 일은 부르는 쪽이 `--create --answers <답 파일>`로 다시 불러 한다([`../SKILL.md`](../SKILL.md) 「1) 작업 순서」).

---

## 1. 결과 보고 차례

| 차례 | 내용 |
|---|---|
| 1 | 산출물 표. 이번 차수 산출물 경로를 이번 실행에서 실제로 파일을 쓴 차례대로 적고(보기: `--create`·`--apply`는 설계 리포트 → 정의 문서 → 검증 리포트 → 검증 분석 결과, `--verify`는 정의 문서 사본이 먼저), 그 뒤에 수정 요청서·수정 계획서와 두 보기(있을 때만)와 누적 이름 대응표를 적음. 이 경로는 작업 폴더의 원본임. 완료로 끝났으면 이어서 출력 폴더에 복사한 사본 경로와 작업 폴더·출력 폴더 경로를 적음. `--note`는 수정 요청서·수정 계획서와 두 보기만 적음 |
| 2 | 검증 분석 결과 요약(등급별 건수, 미수행 검사, 앞 검증 분석 결과 대비) |
| 3 | 사람이 정할 일 |
| 4 | 다음 할 일(2장 행동 코드) |
| 5 | 경고(경고마다 한 줄). 출력 폴더에서 `사람-수정/<날짜>/`로 옮긴 파일(옮긴 자리와 반영 방법)과 다시 변환할 converter 산출물도 여기 적음([`../SKILL.md`](../SKILL.md) 2.8) |

- 경고가 없으면 차례 5에 '경고 없음' 한 줄을 적는다. 차례 5를 빼면 적지 않은 것인지 경고가 없는 것인지 가릴 수 없다.
- `--note`는 검증을 하지 않으므로 차례 2 자리에 계획 알리기(이번에 적은 요청, 해결하거나 지운 요청, 지금 계획 전부, 결정할 것, 보류 요청, `--apply` 시작 가능 여부)를 둔다. 항목은 [`fix-procedure.md`](fix-procedure.md) 8.1 `--note` 결과 보고에 있다.
- 명령을 하나로 정하지 못했거나 명령에 필요한 입력이 모자라 안내만 하고 끝난 호출(안내 호출)은 결과 보고 대신 명령마다 받는 표기를 적은 안내를 낸다. 실행 결과 파일은 3장 안내 호출 본보기대로 쓴다.
- 결과 보고는 대화 출력의 줄 나누기 규칙([`dialog-output.md`](dialog-output.md) 3장)을 따른다. 줄 수와 목록 건수에 상한을 두지 않고, 글을 자르거나 목록을 건수로 접지 않는다.

## 2. 행동 코드

- 다음 할 일은 아래 닫힌 목록에서만 고른다.

| 코드 | 뜻 |
|---|---|
| note | 요청을 수정 요청서에 적고 수정 계획서를 세워 알림(`--note`). 고른 지적, 사람 요청, CQ 변경, 입력 변경, 결정 필요의 답, 보류 요청의 해결(`--note --resolve <ID>`)과 삭제(`--note --drop <ID>`)가 모두 이 호출로 들어옴. 설계 리포트와 정의 문서는 고치지 않음 |
| apply | 수정 계획서대로 설계 리포트 → 정의 문서 → 검증을 사람 확인 없이 끝까지 해 `<N+1>차` 산출물을 냄(`--apply`). 계획서에 시작을 막는 행이 없고 '가능' 행이 있을 때만 고름 |
| verify | 사람이 정비에 해당하는 것만 고친 정의 문서를 검사·보고만 다시 함(`--verify`) |
| answer_request | 멈춤 질문에 답함. 부르는 쪽이 사람에게 물어 답 파일을 쓴 뒤, 첫 호출과 같은 출력 폴더와 작업 폴더(`--out`·`--work`, 또는 `--inputs`)를 함께 넘겨 `--create --answers <답 파일>`로 다시 부름 |
| create | `--create`로 생성함. 안내 호출의 `next[]`에서는 새로 생성하는 길이고, `PLAN_REGENERATE` 뒤에는 생성부터 다시 하기로 승인한 요청이 있는 같은 작업 폴더에서 ①부터 다시 생성해 `<N+1>차`를 내는 길임 |
| regenerate | 검증 분석 전의 생성 실행(`--create`)을 ①부터 다시 함. 검증 분석 뒤에는 쓰지 않음. 검증 분석 뒤 입력 문서가 바뀌면 note(입력 변경 요청)를, 생성부터 다시 하기로 승인했으면 create를 씀 |
| convert | 정의 문서를 graphio JSON으로 옮김(graphio-ontology-converter) |
| explain | 설계 판단을 설명함 |
| add_input | 입력 문서를 더함 |
| correct_input_list | 부르는 쪽이 입력 목록 파일(`inputs.json`)을 고친 뒤 같은 답 데이터로 스킬을 다시 부름. 사람에게 다시 묻지 않음 |
| retry | 실패한 단계를 다시 함 |
| handover | 다음 처리를 사람에게 넘김 |
| restart_new_folder | 새 폴더에서 산출물을 처음부터 다시 생성함. 0.5.5보다 앞 판본의 산출물(`OLD_OUTPUT_REGENERATE`)과 'CQ 문서 없음' 폴더에만 씀. 검증 분석 뒤 입력 문서가 바뀐 것은 새 폴더 재생성으로 돌리지 않음 |
| stop | 끝냄 |

## 3. 실행 결과 파일

- 파일 이름은 `<이름>-실행결과-<N>차.json`이다(`<이름>`은 산출물 이름 앞부분이다). 1차에도 `-1차`를 붙인다(`<이름>-실행결과-1차.json`). 스킬은 이 파일을 작업 폴더에 쓴다. `<N>`은 `--create`·`--apply`·`--verify`가 낸 산출물의 차수이고, `--note`는 읽은 검증 분석 결과의 차수다. 산출물을 내기 전에 끝난 `--apply`·`--verify`의 `<N>`은 그 명령이 내려던 차수다. `--apply`는 계획서 차수에 1을 더한 값이고 `--verify`는 작업 폴더의 마지막 차수에 1을 더한 값이다(결정 291). 같은 이름의 파일이 있으면 덮어쓰므로 이 파일은 그 작업 폴더에서 마지막으로 끝난 실행의 결과다. 작업 폴더와 출력 폴더는 명령 첫머리에 `scripts/publish_outputs.py where`가 정한다([`../SKILL.md`](../SKILL.md) 2.8).
- 안내 호출도 같은 이름으로 쓴다. 작업 폴더·`<이름>`·`<N>`은 받은 표기와 폴더 찾기 규칙으로 정한다. 작업 폴더를 정하지 못하면 스킬을 부른 폴더에, `<이름>`을 정하지 못하면 `<이름>-`을 빼고 `실행결과-<N>차.json`으로, `<N>`을 정하지 못하면 1차로 쓴다.
- `where`가 `FOLDER_INPUT`으로 거절한 실행은 작업 폴더를 믿을 수 없으므로 스킬을 부른 폴더에 쓰고 `elapsed`는 0이다. `<이름>`·`<N>`은 안내 호출과 같이 정한다. `EXTERNAL_DESIGN_CHANGE`로 멈춘 실행은 `where`가 결과 JSON에 담은 작업 폴더에 쓰고 `elapsed`는 `started_at`부터 잰다(결정 283·290).

| 칸 | 적을 것 |
|---|---|
| mode | `--create`·`--note`·`--apply`·`--verify` 가운데 하나. 안내 호출은 빈 글자 |
| reached | 마친 마지막 단계. 본보기는 표 아래. `--note`와 안내 호출은 걸음을 열지 않으므로 빈 글자다 |
| status | 완료·멈춤 대기·입력 필요·실패(스킬 쪽)·실패(환경)·중단 |
| stop_reason | code([`stop-catalog.md`](stop-catalog.md) 1장 표의 코드), message_ko(사람용 한 줄), detail(표준 오류 원문·예외 이름). `status`가 '멈춤 대기'이면 code는 `ANSWER_WAIT`이고 detail은 기다리는 멈춤 질문 파일 이름이다. `status`가 '완료'이면 code는 null, detail은 빈 글자이고, message_ko는 명령마다 정한 한 줄이다(`--create` 「생성을 마쳤다」, `--note` 「수정 계획을 세웠다」, `--apply` 「수정 계획대로 고쳐 다음 차수를 냈다」, `--verify` 「고친 정의 문서를 다시 검증했다」). 멈춤 목록의 코드는 멈춘 까닭이라 완료에는 두지 않는다 |
| ignored_sections | 검증만 모드가 입력 정의 문서에서 무시한 범위 밖 절의 이름 목록. 원소 하나가 절 이름 하나다(`["Meta Type", "Object Mapping"]`처럼 적는다). 없으면 빈 목록 |
| outputs | 출력 폴더의 사본 다섯(정의 문서·설계 리포트·검증 리포트·검증 분석 결과·원천 대조 보고서) 경로. 실행이 끝났을 때 출력 폴더에 있는 사본을 적고, 없는 역할은 null이다. 완료로 끝나면 `publish_outputs.py copy`가, 그 밖의 끝(멈춤 대기·입력 필요·실패·중단과 `--note`)은 `publish_outputs.py where`가 낸 JSON의 `outputs`를 그대로 옮긴다. 사본은 차수 없는 이름이다. 안내 호출은 빈 객체(`{}`) |
| work_outputs | 작업 폴더의 원본 경로. 열쇠는 설계 리포트·정의 문서·검증 리포트·검증 분석 결과·원천 대조 보고서(원천 참고 범위 2~4)·수정 요청서(JSON 원본)·수정 요청서 보기(Markdown)·수정 계획서(JSON 원본)·수정 계획서 보기(Markdown)·누적 이름 대응표 열이다. 해당하는 문서가 없으면 null. 차수가 붙은 이름이라 부르는 쪽은 차수를 이 칸에서 읽는다. 안내 호출은 빈 객체(`{}`). 본보기는 표 아래 |
| output_record | 작업 폴더의 출력 기록 파일 `<이름>-출력-기록.json` 경로. 아직 출력 폴더에 복사한 적이 없으면 null. `publish_outputs.py`가 낸 JSON의 `output_record`를 옮긴다 |
| moved[] | 이번 실행의 `copy`가 사람이 고친 출력 파일을 `사람-수정/<날짜>/`로 옮긴 기록. 완료로 끝나면 `copy` 결과의 `moved[]`를 옮기고, 그 밖의 끝은 빈 목록이다. 원소 칸은 `role`·`output`·`to`(출력 폴더 기준 옮긴 자리)·`sha256`·`recorded_sha256`·`round`·`base_round`·`how`다([`../SKILL.md`](../SKILL.md) 2.8). 안내 호출은 빈 목록 |
| counts | error, warning, no_human_check('사람 확인 없음' 건수) |
| next[] | action(행동 코드), label(사람에게 보일 한 줄), condition(이 행동을 고를 조건 한 줄. 없으면 빈 글자), args(행동에 넘길 인자 객체. 없으면 `{}`) |
| leftovers[] | 남은 산출물의 역할(`role`)·작업 폴더 경로(`path`)·버전(`edition`, 본보기의 '1차'처럼 적음)·쓸 수 있는지(`usable`). 본보기는 표 아래. 실패하거나 멈춘 `--verify`가 작업 폴더에 남긴 `<N+1>차` 파일(정의 문서 사본, 설계 리포트, 검증 리포트)도 `usable` false로 적고, 결과 보고에 다음 `--apply`나 `--verify` 전에 그 파일을 `<작업 폴더>/보관/<날짜>/`로 옮기라고 적는다. 같은 이름이 이미 있으면 덮어쓰지 않고 확장자 앞에 -2, -3을 붙인다. 옮기지 않으면 `--apply`가 `APPLY_OUTPUT_EXISTS`로 멈춘다 |
| resume_from | 다시 시작할 곳. 글자이고, 다음에 열 걸음 식별자(`properties` 같은 것)이거나 멈춤 표지와 회차를 이은 것(`s6-2` 같은 것)이다. 경계 멈춤(`bd`)으로 끝난 실행은 `stop_reason.code` `ANSWER_WAIT`, `detail`에 경계 멈춤 파일 이름, 이 칸에 `boundary.next`를 적는다. 다시 시작할 곳이 없으면 null |
| self_repairs[] | 스킬이 스스로 고쳐 다시 한 일의 기록 |
| elapsed | 걸린 시간. 초 단위 정수. 명령 첫머리 `publish_outputs.py where`가 낸 `started_at`부터 이 파일을 쓰는 때까지 잰다. `where`를 부르지 못했거나 `where`가 `FOLDER_INPUT`으로 거절해 `started_at`이 없으면 0이다. `EXTERNAL_DESIGN_CHANGE`로 멈춘 실행은 `where`가 낸 `started_at`부터 잰다 |

- mode와 status는 표에 적힌 값 가운데 하나를 글자 그대로 쓴다. mode 값은 `--create`·`--note`·`--apply`·`--verify`와 빈 글자(안내 호출)이고 status 값은 '완료'·'멈춤 대기'·'입력 필요'·'실패(스킬 쪽)'·'실패(환경)'·'중단'이다. 부르는 쪽(앱)이 이 글자로 실행 종류와 끝난 상태를 가르므로 다른 말로 바꿔 쓰지 않는다. 생성인지 수정인지는 mode로 가르고, 차수는 `leftovers[].edition`으로 안다. 생성부터 다시 한 `--create`도 mode는 `--create`이고 차수는 `<N+1>차`다.
- 아래는 `--create`가 ⑥에서 받은 답을 수정 요청서 1차에 적고 완료로 끝난 실행 결과 파일에서 `reached`·`outputs`·`work_outputs`·`output_record`·`moved[]`·`leftovers[]` 여섯 칸을 옮긴 본보기다. 경로 앞부분은 `<작업 폴더>`·`<출력 폴더>`로 줄였고, `leftovers[]`는 행 하나만 옮겼다. 원천 참고 범위가 1인 실행이라 원천 대조 보고서는 null이다.

```json
{
  "reached": "⑧",
  "outputs": {
    "정의 문서": "<출력 폴더>/<이름>-온톨로지-정의.md",
    "설계 리포트": "<출력 폴더>/<이름>-온톨로지-설계-리포트.md",
    "검증 리포트": "<출력 폴더>/<이름>-온톨로지-검증-리포트.md",
    "검증 분석 결과": "<출력 폴더>/<이름>-온톨로지-검증-분석-결과.md",
    "원천 대조 보고서": null
  },
  "output_record": "<작업 폴더>/<이름>-출력-기록.json",
  "moved": [],
  "work_outputs": {
    "설계 리포트": "<작업 폴더>/<이름>-온톨로지-설계-리포트.md",
    "정의 문서": "<작업 폴더>/<이름>-온톨로지-정의.md",
    "검증 리포트": "<작업 폴더>/<이름>-온톨로지-검증-리포트.md",
    "검증 분석 결과": "<작업 폴더>/<이름>-온톨로지-검증-분석-결과.md",
    "원천 대조 보고서": null,
    "수정 요청서": "<작업 폴더>/<이름>-온톨로지-수정-요청-1차.json",
    "수정 요청서 보기": "<작업 폴더>/<이름>-온톨로지-수정-요청-1차.md",
    "수정 계획서": null,
    "수정 계획서 보기": null,
    "누적 이름 대응표": "<작업 폴더>/<이름>-이름-대응표-1차.json"
  },
  "leftovers": [
    {"role": "정의 문서", "path": "<작업 폴더>/<이름>-온톨로지-정의.md", "edition": "1차", "usable": true}
  ]
}
```

- 같은 실행 결과 파일의 `mode`·`status`·`ignored_sections`·`next[]`·`elapsed` 다섯 칸은 아래처럼 적는다. `next[]`는 행 하나만 옮겼다.

```json
{
  "mode": "--create",
  "status": "완료",
  "ignored_sections": [],
  "next": [
    {"action": "convert", "label": "정의 문서를 graphio JSON으로 옮긴다", "condition": "", "args": {}}
  ],
  "elapsed": 1830
}
```

- 2차부터 `outputs`의 이름은 그대로이고 `work_outputs`의 이름 끝에 `-<N>차`가 붙는다(보기: `"정의 문서": "<작업 폴더>/<이름>-온톨로지-정의-2차.md"`).
- 아래는 명령 없이 부른 안내 호출의 실행 결과 파일에서 `mode`·`status`·`stop_reason`·`outputs`·`next[]` 다섯 칸을 옮긴 본보기다. `work_outputs`도 빈 객체이고 `output_record`는 null이다. `next[]`에는 명령 넷을 모두 적는다(결정 103). `detail`의 글은 보기다.

```json
{
  "mode": "",
  "status": "입력 필요",
  "stop_reason": {"code": "COMMAND_GUIDE", "message_ko": "명령이 없거나 둘 이상이거나 모르는 표기가 섞였거나 명령에 필요한 입력이 모자라 아무것도 하지 않았다.", "detail": "명령 표기가 없다"},
  "outputs": {},
  "next": [
    {"action": "create", "label": "--create --cq <CQ 파일>로 온톨로지를 생성한다", "condition": "산출물이 없는 폴더에서 생성할 때", "args": {}},
    {"action": "note", "label": "--note <요청 문장>으로 요청을 적고 수정 계획을 세운다", "condition": "검증 분석 결과를 받은 뒤 고칠 것이 있을 때", "args": {}},
    {"action": "apply", "label": "--apply로 수정 계획서대로 고친다", "condition": "수정 계획서에 시작을 막는 행이 없을 때", "args": {}},
    {"action": "verify", "label": "--verify <정의 문서>로 정비만 고친 정의 문서를 다시 검증한다", "condition": "사람이 정비만 고친 정의 문서가 있을 때", "args": {}}
  ]
}
```

- 종료 코드는 [`stop-catalog.md`](stop-catalog.md) 3장 표를 따른다.

## 4. 진행 상태 파일

- 진행 상태 파일 `<이름>-진행.json`은 작업 폴더에 둔다. 이 파일에 쓰는 것은 `scripts/progress.py`와 멈춤 질문 파일 검사(`scripts/check_design_report.py --stage 멈춤`)뿐이다.
- 멈춤 질문 파일 검사는 `--answers` 없이 통과할 때 `progress.py wait`와 같은 함수로 waiting_stop·waiting_file을 적는다. ⑥ 큰 답 멈춤 질문 파일(`upper[]`가 0건인 파일)이면 회차 사본(그 회차에 보인 설계 리포트의 사본)을 남긴 뒤 round_copy_file(마지막 회차 사본을 남긴 멈춤 질문 파일 이름)도 적는다. `--answers`로 받은 답 데이터 대조를 통과하면 answered_file(답 데이터 대조를 마지막으로 통과한 멈춤 질문 파일 이름)만 적고, waiting_stop·waiting_file은 그대로 둔다. 관문 1(`scripts/check_design_report.py --stage 설계`)은 round_copy_file과 answered_file 두 칸을 보고, 지금 설계 리포트가 사람이 답하기 전에 고친 버전인지 가린다([`design-report-review.md`](design-report-review.md) 4.6).
- round_copy_file·answered_file은 멈춤 질문 파일 검사만 적는다. 다만 done[]를 비우는 `scripts/progress.py start`(「done[] 비움」 칸이 「늘」인 걸음이나 `--new-round`를 받은 걸음)는 두 칸을 null로 비운다. `scripts/progress.py`가 쓰는 칸은 stage(원문자 한 글자), stage_key(걸음 식별자, [`dialog-output.md`](dialog-output.md) 4장 표), step(진행 표지 줄에서 접두어를 뺀 글), started_at(스크립트가 지금 시각을 초까지 적고 지역 시간대를 붙인 ISO 8601), done[{stage, stage_key, counts, gate}](counts 값은 0 이상 정수. gate는 출구 관문을 지나 옮긴 행에만 있음), waiting_stop, waiting_file(기다리는 멈춤 질문 파일 이름), pause(경계 멈춤을 둘 뒤 걸음 식별자 목록), furthest(이번 흐름에서 연 걸음 가운데 걸음 표 차례가 가장 뒤인 걸음), waiting_counts(경계 멈춤으로 멈춘 `start`가 받은 `--count` 건수. 값은 {이름: 0 이상 정수}이고 경계 멈춤이 처음 적으며, 그 뒤 waiting_stop·waiting_file을 null로 두는 `start`와 `finish`가 null로 비운다. 경계 멈춤으로 멈춘 적이 없는 파일에는 이 칸이 없다)이다. `waiting_stop`은 기다리는 멈춤의 표지다. 값은 ① 멈춤 `s1`, ③~⑤ 끝 멈춤 `s3`·`s4`·`s5`, ⑥ 멈춤 `s6`, 경계 멈춤 `bd`, 고르는 되묻기 둘인 덮어쓰기 확인 `overwrite`·해석하지 못한 말 `unreadable` 가운데 하나다.
- `gate`는 {step, passed, checks, report_sha12, prefilled}이고 `scripts/progress.py start`가 걸음 경계에서 돌린 출구 관문(`scripts/stage_gate.py`) 결과를 옮긴 것이다. prefilled는 뒤 걸음이 맡는 칸에 미리 쓴 글의 기록이고 판정을 바꾸지 않는다(결정 361). 경계 멈춤에서 이어 간 걸음의 행에는 이어 가는 `start`가 지금 설계 리포트로 다시 돌린 출구 관문 결과를 옮긴다.
- `pause`는 `scripts/progress.py <진행 상태 파일> pause <all | none | 걸음 식별자[,걸음 식별자…]>`가 적는다. all은 [`stage-contract.md`](stage-contract.md) 1.1 「경계 멈춤」 칸이 '받음'인 걸음 모두를 표 차례로, none은 빈 목록으로 적고, '받지 않음'인 걸음(`roles`·`fix_design`)이나 표에 없는 값은 종료 코드 2 `PROGRESS_INPUT`으로 거절한다. 진행 상태 파일이 없으면 걸음 없는 새 파일을 만든다. 「done[] 비움」이 '늘'이거나 `--new-round`를 받은 `start`는 furthest를 그 걸음으로 되돌리고, 그 걸음이 `roles`가 아니면 pause도 비운다.
- 걸음 경계의 `start`는 지금 걸음과 새 걸음이 모두 생성 걸음이고 새 걸음이 생성 차례의 바로 다음 걸음일 때 출구 관문을 돌린다. 걸리면 종료 코드 1 `STAGE_CONTRACT`로 파일을 쓰지 않는다. 지나고 새 걸음이 pause에 있으며 furthest보다 차례가 뒤이면 경계 멈춤 파일을 쓰고 waiting_stop `bd`·waiting_file을 적은 뒤 새 걸음을 열지 않는다. 이때 stage·stage_key·step·started_at·done은 그대로다. waiting_stop이 `bd`인 파일에 「done[] 비움」 칸이 「늘」이 아니고 `--new-round`도 받지 않은 `start`를 부르면 answered_file이 waiting_file과 같고 새 걸음이 그 파일의 `boundary.next`일 때만 앞 걸음의 출구 관문을 다시 돌리고, 지나면 연다. 답 대조 뒤에 설계 리포트나 입력 파일이 바뀌어 관문에 걸리면 멈추지 않는 경계와 같은 종료 코드로 파일을 쓰지 않는다. 열 때 앞 걸음 done 행의 counts는 그 `start`가 받은 `--count`이고, `--count`가 없으면 waiting_counts다. 생성 차례를 건너뛴 `start`는 종료 코드 2 `STEP_SKIPPED`로 거절한다. 처리 차례 전체는 `scripts/progress.py` 머리 설명에 있다.
- 새 걸음을 열면 앞 걸음을 done 끝에 옮긴 뒤, done에서 진행 표지 표([`dialog-output.md`](dialog-output.md) 4장)의 행 차례가 새 걸음과 같거나 새 걸음보다 뒤인 행을 지운다.
- 진행 표지 표의 `done[] 비움` 칸이 '늘'인 걸음(roles·fix_design)과, 검증만 모드를 따로 불러 `--new-round`로 여는 verify 걸음은 앞 걸음을 옮기지 않고 done을 비운다.
- 실행이 완료로 끝날 때만 실행 결과 파일을 쓰기 전에 `finish`가 마지막 걸음을 done에 옮긴다. 마지막 걸음은 ⑧ `verify`이고, 지금 걸음이 `verify`가 아니면 `finish`가 거절한다(결정 356). `finish`는 걸음과 관계없이 옮기기 전에 작업 폴더의 출력 기록 파일이 마지막 차수와 맞는지 보고, 같은 작업 폴더에서 출력 기록 파일이 있는 다른 이름도 본다. 하나라도 맞지 않으면 종료 코드 1, `OUTPUT_NOT_COPIED`로 막고 어긋남에 그 이름을 적는다. 그래서 `scripts/publish_outputs.py copy`를 먼저 부른다([`../SKILL.md`](../SKILL.md) 2.8). 완료가 아닌 상태('멈춤 대기'·'입력 필요'·'실패'·'중단')로 끝나면 지금 걸음은 done에 들지 않는다. `finish`로 끝난 파일에는 '늘'인 걸음이나 `--new-round`를 받은 걸음만 열 수 있다.
- 실행 첫머리의 되묻기(`overwrite`)는 걸음을 열기 전에 물으므로 waiting_stop·waiting_file만 바뀌고 다른 칸은 앞 실행 값 그대로다. 이 되묻기를 적을 때 진행 상태 파일이 없었으면 stage·stage_key·step·started_at·furthest는 null, done·pause는 빈 목록이다.
- 실행이 끝났는지와 어떻게 끝났는지는 진행 상태 파일이 아니라 실행 결과 파일로 가린다.

## 5. 앱에 내는 파일과 사람용 글

- 스킬이 앱에 내는 것(멈춤 질문 파일·되짚기 블록·진행 상태 파일·실행 결과 파일·출력 기록 파일)은 모두 작업 폴더 아래 파일로 두고, 사용자에게 주는 문서 다섯은 출력 폴더에 사본으로 둔다([`../SKILL.md`](../SKILL.md) 2.8). 사람용 글은 이 파일들의 칸에서 만든다. 멈춤 질문 글은 멈춤 질문 파일 검사(`scripts/check_design_report.py --stage 멈춤`)가 그 파일의 칸에서 만들어 `text_md` 칸에 넣는다. 되짚기 글은 모델이 되짚기 파일 칸(rows, unresolved, reask_reason)에서 만들어 대화 글로 내고, 앱은 모델의 마지막 글을 보인다. 진행 표지 줄은 `scripts/progress.py`가 만들고, 접두어를 뺀 글을 진행 상태 파일 step 칸에 넣는다. 오류 글은 앱이 실행 결과 파일의 `stop_reason.message_ko`·`next[]`로 만들고, 따로 새로 쓰지 않는다([`../SKILL.md`](../SKILL.md) 2.7).
