# 결과 보고 서식

1차 생성, 수정 단계(`--fix`), 검증만 모드(`--verify`)가 끝날 때 내는 결과 보고와 실행 결과 파일의 형식을 정한다. 실행 중에 쓰는 진행 상태 파일의 칸과 걸음 규칙은 4장에, 앱에 내는 파일에서 사람용 글을 만드는 곳은 5장에 둔다. **성공해도 실패해도 실행 결과 파일을 쓴다.** 사람의 답을 기다리는 멈춤으로 끝날 때는 대화·앱 실행이 실행 결과 파일을 쓰지 않고, 물을 수 없는 실행(평가·일괄)만 `status` '멈춤 대기'로 쓴다([`../SKILL.md`](../SKILL.md) 「1) 작업 순서」).

---

## 1. 결과 보고 차례

| 차례 | 내용 |
|---|---|
| 1 | 산출물 표. 이번 차수 산출물 경로를 이번 실행에서 실제로 파일을 쓴 차례대로 적고(보기: 생성·수정 차수는 설계 리포트 → 정의 문서 → 검증 리포트 → 검증 분석 결과, 검증만 모드는 정의 문서 사본이 먼저), 그 뒤에 수정 요청서(있을 때만)와 누적 이름 대응표를 적음 |
| 2 | 검증 분석 결과 요약(등급별 건수, 미수행 검사, 앞 검증 분석 결과 대비) |
| 3 | 사람이 정할 일 |
| 4 | 다음 할 일(2장 행동 코드) |
| 5 | 경고(경고마다 한 줄) |

- 경고가 없으면 차례 5에 '경고 없음' 한 줄을 적는다. 차례 5를 빼면 적지 않은 것인지 경고가 없는 것인지 가릴 수 없다.
- 결과 보고는 대화 출력의 줄 나누기 규칙([`dialog-output.md`](dialog-output.md) 3장)을 따른다. 줄 수와 목록 건수에 상한을 두지 않고, 글을 자르거나 목록을 건수로 접지 않는다.

## 2. 행동 코드

- 다음 할 일은 아래 닫힌 목록에서만 고른다.

| 코드 | 뜻 |
|---|---|
| fix | 받는 쪽이 검증 분석 결과에서 고른 지적과 수정 요청서에 모은 항목을 반영해 설계를 고쳐 결과를 다시 냄(`--fix`) |
| verify | 사람이 정비에 해당하는 것만 고친 정의 문서를 검사·보고만 다시 함(`--verify`) |
| answer_request | 멈춤 질문에 답함 |
| queue_add | 사람 요청을 수정 요청서에 적어 두기만 함 |
| regenerate | 검증 분석 전의 1차 실행을 ①부터 다시 함. 검증 분석 뒤에는 쓰지 않고 restart_new_folder를 씀 |
| convert | 정의 문서를 graphio JSON으로 옮김(graphio-ontology-converter) |
| explain | 설계 판단을 설명함 |
| add_input | 입력 문서를 더함 |
| correct_input_list | 부르는 쪽이 입력 목록 파일(`inputs.json`)을 고친 뒤 같은 답 데이터로 스킬을 다시 부름. 사람에게 다시 묻지 않음 |
| retry | 실패한 단계를 다시 함 |
| handover | 다음 처리를 사람에게 넘김 |
| restart_new_folder | 새 폴더에서 산출물을 처음부터 다시 생성함 |
| stop | 끝냄 |

## 3. 실행 결과 파일

- 파일 이름은 `<이름>-실행결과-<N>차.json`이다(`<이름>`은 산출물 이름 앞부분이다). 1차에도 `-1차`를 붙인다(`<이름>-실행결과-1차.json`). 스킬은 이 파일을 출력 폴더에 쓴다.

| 칸 | 적을 것 |
|---|---|
| mode | 1차·`--fix`·`--verify` 가운데 하나 |
| reached | 마친 마지막 단계. 본보기는 표 아래 |
| status | 완료·멈춤 대기·입력 필요·실패(스킬 쪽)·실패(환경)·중단 |
| stop_reason | code([`stop-catalog.md`](stop-catalog.md) 1장 표의 코드), message_ko(사람용 한 줄), detail(표준 오류 원문·예외 이름) |
| ignored_sections | 검증만 모드가 입력 정의 문서에서 무시한 범위 밖 절의 이름 목록. 원소 하나가 절 이름 하나다(`["Meta Type", "Object Mapping"]`처럼 적는다). 없으면 빈 목록 |
| outputs | 설계 리포트·정의 문서·검증 리포트·검증 분석 결과·수정 요청서·누적 이름 대응표 경로. 본보기는 표 아래 |
| counts | error, warning, no_human_check('사람 확인 없음' 건수) |
| next[] | action(행동 코드), label(사람에게 보일 한 줄), condition(이 행동을 고를 조건 한 줄. 없으면 빈 글자), args(행동에 넘길 인자 객체. 없으면 `{}`) |
| leftovers[] | 남은 산출물의 역할(`role`)·경로(`path`)·버전(`edition`, 본보기의 '1차'처럼 적음)·쓸 수 있는지(`usable`). 본보기는 표 아래 |
| resume_from | 다시 시작할 곳 |
| self_repairs[] | 스킬이 스스로 고쳐 다시 한 일의 기록 |
| elapsed | 걸린 시간. 초 단위 정수 |

- mode와 status는 표에 적힌 값 가운데 하나를 글자 그대로 쓴다. mode 값은 '1차'·`--fix`·`--verify`이고 status 값은 '완료'·'멈춤 대기'·'입력 필요'·'실패(스킬 쪽)'·'실패(환경)'·'중단'이다. 부르는 쪽(앱)이 이 글자로 실행 종류와 끝난 상태를 가르므로 다른 말로 바꿔 쓰지 않는다.
- 아래는 1차 생성이 완료로 끝난 실행 결과 파일에서 `reached`·`outputs`·`leftovers[]` 세 칸을 옮긴 본보기다. 경로 앞부분은 `<출력 폴더>`로 줄였고, `leftovers[]`는 행 하나만 옮겼다.

```json
{
  "reached": "⑧",
  "outputs": {
    "설계 리포트": "<출력 폴더>/<이름>-온톨로지-설계-리포트.md",
    "정의 문서": "<출력 폴더>/<이름>-온톨로지-정의.md",
    "검증 리포트": "<출력 폴더>/<이름>-온톨로지-검증-리포트.md",
    "검증 분석 결과": "<출력 폴더>/<이름>-온톨로지-검증-분석-결과.md",
    "수정 요청서": null,
    "누적 이름 대응표": "<출력 폴더>/<이름>-이름-대응표-1차.json"
  },
  "leftovers": [
    {"role": "정의 문서", "path": "<출력 폴더>/<이름>-온톨로지-정의.md", "edition": "1차", "usable": true}
  ]
}
```

- 같은 실행 결과 파일의 `mode`·`status`·`ignored_sections`·`next[]`·`elapsed` 다섯 칸은 아래처럼 적는다. `next[]`는 행 하나만 옮겼다.

```json
{
  "mode": "1차",
  "status": "완료",
  "ignored_sections": [],
  "next": [
    {"action": "convert", "label": "정의 문서를 graphio JSON으로 옮긴다", "condition": "", "args": {}}
  ],
  "elapsed": 1830
}
```

- 종료 코드는 [`stop-catalog.md`](stop-catalog.md) 3장 표를 따른다.

## 4. 진행 상태 파일

- 진행 상태 파일 `<이름>-진행.json`은 출력 폴더에 둔다. 이 파일에 쓰는 것은 `scripts/progress.py`와 멈춤 질문 파일 검사(`scripts/check_design_report.py --stage 멈춤`)뿐이다.
- 멈춤 질문 파일 검사는 `--answers` 없이 통과할 때 `progress.py wait`와 같은 함수로 waiting_stop·waiting_file을 적는다. ⑥ 큰 답 멈춤 질문 파일(`upper[]`가 0건인 파일)이면 회차 사본(그 회차에 보인 설계 리포트의 사본)을 남긴 뒤 round_copy_file(마지막 회차 사본을 남긴 멈춤 질문 파일 이름)도 적는다. `--answers`로 받은 답 데이터 대조를 통과하면 answered_file(답 데이터 대조를 마지막으로 통과한 멈춤 질문 파일 이름)만 적고, waiting_stop·waiting_file은 그대로 둔다. 관문 1(`scripts/check_design_report.py --stage 설계`)은 round_copy_file과 answered_file 두 칸을 보고, 지금 설계 리포트가 사람이 답하기 전에 고친 버전인지 가린다([`design-report-review.md`](design-report-review.md) 4.6).
- round_copy_file·answered_file은 멈춤 질문 파일 검사만 적고 `scripts/progress.py`는 그대로 둔다. `scripts/progress.py`가 쓰는 칸은 stage(원문자 한 글자), stage_key(걸음 식별자, [`dialog-output.md`](dialog-output.md) 4장 표), step(진행 표지 줄에서 접두어를 뺀 글), started_at(스크립트가 지금 시각을 초까지 적고 지역 시간대를 붙인 ISO 8601), done[{stage, stage_key, counts}](counts 값은 0 이상 정수), waiting_stop, waiting_file(기다리는 멈춤 질문 파일 이름)이다. `waiting_stop`은 기다리는 멈춤의 표지다. 값은 ① 멈춤 `s1`, ⑥ 멈춤 `s6`, 고르는 되묻기 넷인 덮어쓰기 확인 `overwrite`·⑥부터 이어 가기 `resume`·요청 해석 `request`·해석하지 못한 말 `unreadable` 가운데 하나다.
- 새 걸음을 열면 앞 걸음을 done 끝에 옮긴 뒤, done에서 진행 표지 표([`dialog-output.md`](dialog-output.md) 4장)의 행 차례가 새 걸음과 같거나 새 걸음보다 뒤인 행을 지운다.
- 진행 표지 표의 `done[] 비움` 칸이 '늘'인 걸음(roles·fix_design·fix_upkeep)과, 검증만 모드를 따로 불러 `--new-round`로 여는 verify 걸음은 앞 걸음을 옮기지 않고 done을 비운다.
- 실행이 완료로 끝날 때만 실행 결과 파일을 쓰기 전에 `finish`가 마지막 걸음을 done에 옮긴다. 완료가 아닌 상태('멈춤 대기'·'입력 필요'·'실패'·'중단')로 끝나면 지금 걸음은 done에 들지 않는다. `finish`로 끝난 파일에는 '늘'인 걸음이나 `--new-round`를 받은 걸음만 열 수 있다.
- 실행 첫머리의 되묻기(`overwrite`·`resume`)는 걸음을 열기 전에 물으므로 waiting_stop·waiting_file만 바뀌고 다른 칸은 앞 실행 값 그대로다. 이 되묻기를 적을 때 진행 상태 파일이 없었으면 stage·stage_key·step·started_at은 null, done은 빈 목록이다.
- 실행이 끝났는지와 어떻게 끝났는지는 진행 상태 파일이 아니라 실행 결과 파일로 가린다.

## 5. 앱에 내는 파일과 사람용 글

- 스킬이 앱에 내는 것(멈춤 질문 파일·되짚기 블록·진행 상태 파일·실행 결과 파일)은 모두 출력 폴더 아래 파일로 두고, 사람용 글은 이 파일들의 칸에서 만든다. 멈춤 질문 글은 멈춤 질문 파일 검사(`scripts/check_design_report.py --stage 멈춤`)가 그 파일의 칸에서 만들어 `text_md` 칸에 넣는다. 되짚기 글은 모델이 되짚기 파일 칸(rows, unresolved, reask_reason)에서 만들어 대화 글로 내고, 앱은 모델의 마지막 글을 보인다. 진행 표지 줄은 `scripts/progress.py`가 만들고, 접두어를 뺀 글을 진행 상태 파일 step 칸에 넣는다. 오류 글은 앱이 실행 결과 파일의 `stop_reason.message_ko`·`next[]`로 만들고, 따로 새로 쓰지 않는다([`../SKILL.md`](../SKILL.md) 2.7).
