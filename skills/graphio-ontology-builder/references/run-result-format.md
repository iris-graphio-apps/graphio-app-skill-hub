# 결과 보고 서식

1차 생성·수정 단계(`--fix`)·검증만 모드(`--verify`)가 끝날 때 내는 결과 보고와 실행 결과 파일의 형식을 정한다. **성공해도 실패해도 실행 결과 파일을 쓴다.**

---

## 1. 결과 보고 차례

| 차례 | 내용 |
|---|---|
| 1 | 산출물 표. 이번 차수 산출물 경로를 이번 실행에서 실제로 파일을 쓴 차례대로(보기: 생성·수정 차수는 설계 리포트 → 정의 문서 → 검증 리포트 → 검증 분석 결과, 검증만 모드는 정의 문서 사본이 먼저), 있으면 수정 요청서, 누적 이름 대응표 |
| 2 | 검증 분석 결과 요약 세 줄(등급별 건수, 미수행 검사, 앞 결과 대비) |
| 3 | 사람이 정할 일 |
| 4 | 다음 할 일(2장 행동 코드) |
| 5 | 경고 한 줄 |

- 대화 출력 상한([`dialog-output.md`](dialog-output.md))을 따른다

## 2. 행동 코드

- 다음 할 일은 아래 닫힌 목록에서만 고른다

| 코드 | 뜻 |
|---|---|
| fix | 받는 쪽이 고른 지적과 대기열을 반영해 설계를 고쳐 결과를 다시 냄(`--fix`) |
| verify | 사람이 정비만 고친 정의 문서를 검사·보고만 다시 함(`--verify`) |
| answer_request | 멈춤 질문에 답함 |
| queue_add | 사람 요청을 수정 요청서에 적어 두기만 함 |
| regenerate | 판정 전 1차 실행을 ①부터 다시 함. 판정 뒤에는 쓰지 않고 restart_new_folder를 씀 |
| convert | 정의 문서를 graphio JSON으로 옮김(graphio-ontology-converter) |
| explain | 설계 판단을 설명함 |
| add_input | 입력 문서를 더함 |
| correct_input_list | 부르는 쪽이 입력 목록 파일(`inputs.json`)을 고친 뒤 같은 답 데이터로 다시 부름. 사람에게 다시 묻지 않음 |
| retry | 실패한 단계를 다시 함 |
| handover | 사람에게 넘김 |
| restart_new_folder | 새 폴더에서 처음부터 다시 만듦 |
| stop | 끝냄 |

## 3. 실행 결과 파일

- 이름은 `<이름>-실행결과-N차.json`이다. 1차에도 `-1차`를 붙인다(`<이름>-실행결과-1차.json`). 출력 폴더에 쓴다

| 칸 | 적을 것 |
|---|---|
| mode | 1차·`--fix`·`--verify` 가운데 하나 |
| reached | 마친 마지막 단계. 본보기는 표 아래 |
| status | 완료·멈춤 대기·입력 필요·실패(스킬 쪽)·실패(환경)·중단 |
| stop_reason | code, message_ko(사람용 한 줄), detail(표준 오류 원문·예외 이름) |
| ignored_sections | 검증만 모드가 입력 정의 문서에서 무시한 범위 밖 절. '범위 밖 절 n개 무시함(절 이름)'. 없으면 빈 목록 |
| outputs | 설계 리포트·정의 문서·검증 리포트·검증 분석 결과·수정 요청서·누적 이름 대응표 경로. 본보기는 표 아래 |
| counts | error, warning, no_human_check('사람 확인 없음' 건수) |
| next[] | action(행동 코드), label, condition, args |
| leftovers[] | 남은 산출물의 역할·경로·판·쓸 수 있는지. 본보기는 표 아래 |
| resume_from | 다시 시작할 자리 |
| self_repairs[] | 스스로 고쳐 다시 한 기록 |
| elapsed | 걸린 시간 |

- 아래는 1차 생성이 완료로 끝난 실행 결과 파일에서 `reached`·`outputs`·`leftovers[]` 세 칸을 옮긴 본보기다. 경로 앞부분은 `<출력 폴더>`로 줄였고, `leftovers[]`는 행 하나만 옮겼다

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

- 종료 코드는 [`stop-catalog.md`](stop-catalog.md) 표를 따른다
- 진행 상태 파일 `<이름>-진행.json`은 출력 폴더에 두고 `scripts/progress.py`와 멈춤 질문 파일 검사(`scripts/check_design_report.py --stage 멈춤`)만 쓴다. 멈춤 질문 파일 검사는 `--answers` 없이 지날 때 `progress.py wait`와 같은 함수로 waiting_stop·waiting_file을 적고, ⑥ 큰 답 멈춤 질문 파일이면 회차 사본을 남긴 뒤 round_copy_file(마지막 회차 사본을 남긴 멈춤 질문 파일 이름)도 적는다. `--answers` 대조가 지나면 answered_file(답 데이터 대조가 마지막으로 지난 멈춤 질문 파일 이름)만 적는다. 이 두 칸은 관문 1이 사람이 답하기 전에 고친 판인지 가리는 데 쓴다([`design-report-review.md`](design-report-review.md) 4.6). 칸은 stage(원문자 한 글자), stage_key(걸음 식별자, [`dialog-output.md`](dialog-output.md) 4장 표), step(진행 표지 줄에서 접두어를 뺀 글), started_at, done[{stage, stage_key, counts}](counts 값은 0 이상 정수), waiting_stop, waiting_file(기다리는 멈춤 질문 파일 이름)이다. `waiting_stop`은 기다리는 멈춤의 표지(`s1`·`s6`과 고르는 되묻기 넷 `overwrite`·`resume`·`request`·`unreadable`)다. 새 걸음을 열면 앞 걸음을 done에 옮기고, 새 걸음보다 표 차례가 같거나 뒤인 done 행을 지운다. 표의 「done[] 비움」 칸이 「늘」인 걸음(roles·fix_design·fix_upkeep)과 따로 부른 검증만 모드의 verify(`--new-round`)는 앞 걸음을 옮기지 않고 done을 비운다. 실행이 완료로 끝날 때만 실행 결과 파일을 쓰기 전에 `finish`가 마지막 걸음을 done에 옮긴다. 그 밖의 끝에서는 지금 걸음이 done에 들지 않는다. `finish`로 끝난 파일에는 「늘」인 걸음이나 `--new-round`를 받은 걸음만 열 수 있다. 실행 첫머리의 되묻기(`overwrite`·`resume`)는 걸음을 열기 전에 물으므로 waiting_stop·waiting_file만 바뀌고 다른 칸은 앞 실행 값 그대로다. 진행 상태 파일이 없었으면 stage·stage_key·step·started_at은 null, done은 빈 목록이다. 실행이 끝났는지와 어떻게 끝났는지는 실행 결과 파일로 가린다
- 스킬이 앱에 내는 것(멈춤 질문 파일·되짚기 블록·진행 상태 파일·실행 결과 파일)은 모두 출력 폴더 아래 파일로 두고, 사람용 글은 이 파일에서 만든다
