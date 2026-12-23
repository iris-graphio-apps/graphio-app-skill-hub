# 단계 계약 표

생성 ①~⑧의 걸음마다 무엇을 읽고 무엇을 쓰는지, 걸음 사이의 경계가 어디인지, 설계 리포트의 칸을 어느 걸음이 채우는지를 이 문서 한 곳에 정한다. `scripts/stage_contract.py`가 이 문서의 표를 실행할 때 읽는다. `scripts/progress.py`는 1.1절 표에서 걸음 차례와 진행 표지 문구를 얻고, `scripts/progress.py`와 멈춤 질문 파일 검사(`scripts/check_design_report.py --stage 멈춤`)는 1.3절 표에서 멈춤 표지를 얻는다. 표의 머리 칸이나 닫힌 값을 이 문서가 정한 것과 다르게 바꾸면 이 표를 읽는 스크립트가 판본이 맞지 않음(`SKILL_VERSION_MISMATCH`)으로 멈춘다.

같은 표가 다른 문서에 두 곳 더 있다. [`dialog-output.md`](dialog-output.md) 4장의 진행 표지 표는 1.1절 표의 앞 다섯 칸이고, [`design-report-format.md`](design-report-format.md) 「문서 정보 표의 리포트 판」의 표는 2.2절 표다. 이 문서 3절의 검사 목록은 단계 끝 검사 스크립트(`scripts/stage_gate.py`)의 검사 목록을 옮긴 것이다. 세 곳은 `scripts/stage_contract.py render`가 다시 그리는 자동 생성 구역이므로 손으로 고치지 않는다. 표를 바꿀 때는 이 문서나 단계 끝 검사 스크립트의 검사 목록을 고친 뒤 `render`를 부른다. `render --check`는 앞의 두 구역이 이 문서의 표와, 3절 구역이 `scripts/stage_gate.py list --md` 출력과 글자까지 같은지 보고, 다르면 종료 코드 1로 알린다.

이 문서에서 「값 3·4」와 「값 4」는 설계 리포트 2절 원천 참고 범위 칸의 값이다.

## 1. 걸음 표

### 1.1 걸음

걸음마다 한 행이고, 표 차례가 걸음 차례다. 앞 다섯 칸은 진행 표지 줄을 만드는 칸이고, 그 뜻은 [`dialog-output.md`](dialog-output.md) 4장에 있다. 뒤 다섯 칸은 걸음의 계약이다.

| 원문자 | 걸음 식별자 | 쓰는 차수·모드 | done[] 비움 | 문구 | 읽는 것 | 쓰는 것 | 단계 끝 검사 | 단계 사이 멈춤 | 이어 갈 때 다시 읽는 것 |
|---|---|---|---|---|---|---|---|---|---|
| ① | `roles` | `--create`(「처음부터」, ①부터 다시, 생성부터 다시 하는 재생성 포함) | 늘 | 참고 문서 역할 가리기·CQ 명세 쓰기 시작 | CQ 문서, 참고 문서, `inputs.json`, 두 가이드 | 설계 리포트 문서 정보 표·1·2(옵션 두 행)·3·4·11절, 가이드 위반 후보를 알아차리면 9.3절, `s1` 멈춤 질문 파일. ① 답 뒤 입력 확인 값 묶음과 `입력-사본/`(스크립트가 씀) | `stage_gate roles` | 받지 않음 | 설계 리포트 문서 정보 표·2·3·4절, 입력 확인 값 묶음, 수정 요청서 |
| ② | `values` | `--create` | 아님 | 질문에서 항목 모으기 시작 | 설계 리포트 4절, 원천 역할 문서(값 3·4) | 설계 리포트 5.1절 No.·CQ·출처·홉 수 상한, 5.2절 No.·CQ·CQ 유형 표지, 5.3절, 5.4절 No.·CQ·항목·쓰임·요소 종류·관계 표현 | `stage_gate values` | 받음 | 설계 리포트 4·5.1·5.2·5.4절 |
| ③ | `concepts` | `--create` | 아님 | 개념 정하기 시작(필수 CQ `<n>건` 기준) | 설계 리포트 4·5.1·5.2·5.4절, 용어 자료, 원천 역할 문서(값 3·4) | 설계 리포트 5.2절 나머지 칸, 5.4절 묶은 개념(대상 항목은 실현도), 6.1절 개념·근거 CQ·개념 설정 근거·정의 근거, 6.5절 개념 행, 9.1·9.2절. 값 4이면 `s3` 멈춤 질문 파일 | `stage_gate concepts` | 받음 | 설계 리포트 4·5.1·5.2·5.4·6.1·9절 |
| ④ | `properties` | `--create` | 아님 | 속성 정하기 시작 | 설계 리포트 4·5.1·5.2·5.4·6.1절, 용어 사전·업무 이해서, 원천 역할 문서(값 3·4) | 설계 리포트 5.1절 사용 속성, 5.4절 실현(값 항목), 6.1절 식별 속성·속성 수, 6.2·6.3·6.4절, 6.5절 속성 행, 8절. 값 4이면 `s4` 멈춤 질문 파일 | `stage_gate properties` | 받음 | 설계 리포트 4·5·6절 |
| ⑤ | `relations` | `--create` | 아님 | 관계 정하기 시작 | 설계 리포트 4·5.1·5.2·5.4·6.1·6.4절, 용어 사전(업무 키), 원천 역할 문서(값 3·4) | 설계 리포트 5.1절 응답 경로·홉 수·상한 처리, 5.4절 실현(잇는 값 항목), 6.5절 관계·연결 키 행, 7절. 값 4이거나 홉 수 상한을 넘으면 `s5` 멈춤 질문 파일 | `stage_gate relations` | 받음 | 설계 리포트 4~9절 |
| ⑤ | `fix_design` | `--apply` 차례 2~3(설계 리포트 고치기) | 늘 | 설계 수정 반영 시작(고칠 항목 `<n>건`) | 수정 계획서, 설계 리포트 | 수정 계획서가 정한 설계 리포트 절. 이름을 바꾸면 5.4절 묶은 개념과 실현도 함께 고친다 | 없음 | 받지 않음 | 해당 없음 |
| ⑥ | `review` | `--create` | 아님 | 설계안 확인 시작 | 설계 리포트 전체, 답 데이터, 회차 사본, 수정 요청서, 진행 상태 파일 | 설계 리포트 2절 건수 행·설계안 확인, 13절 설계안 확인 행, 수정 요청서, `s6` 멈춤 질문 파일. 12절과 회차 사본은 스크립트가 씀 | `stage_gate review` | 받음 | `리포트 판`이 '설계 단계'인 설계 리포트, 12절, 수정 요청서 |
| ⑦ | `describe` | `--create`·`--apply` | 아님 | 설명 쓰고 서식으로 옮기기 시작 | '설계 단계' 설계 리포트와 12절, 수정 요청서, 용어 자료, 두 가이드 | 정의 문서, 설계 리포트 6.1절 대표 표시 속성, 8절 저장값·단위 행, 10절, 13절 설명 쓰기·서식 옮기기 행 | `stage_gate describe` | 받음 | 설계 리포트, 정의 문서 |
| ⑧ | `verify` | `--create`·`--apply`·`--verify` | `--new-round`를 받을 때 | 검사하고 검증 리포트와 검증 분석 결과 쓰기 시작 | 정의 문서, 설계 리포트, CQ 문서, 두 가이드 | 검증 리포트, 검증 분석 결과, 원천 대조 보고서(값 2~4), 설계 리포트 문서 정보 표 `리포트 판` '검증 뒤', 실행 결과 파일 | `stage_gate verify` | 받음 | 해당 없음(끝) |

- 「원문자」는 ①~⑧ 가운데 한 글자다. 「걸음 식별자」는 비지 않고 겹치지 않는다. 「done[] 비움」은 '늘', '아님', '`--new-round`를 받을 때' 가운데 하나다.
- 「읽는 것」, 「쓰는 것」, 「이어 갈 때 다시 읽는 것」은 모델이 읽는 글이고 스크립트는 풀어 읽지 않는다. 「쓰는 것」 가운데 설계 리포트 칸은 2.1절 표에서 그 걸음을 소유 걸음으로 적은 행을 걸음으로 묶은 것이다.
- 「단계 끝 검사」는 `없음`이거나 `stage_gate <그 행의 걸음 식별자>`다. 단계 끝 검사는 그 걸음을 마친 설계 리포트를 판정하는 검사 묶음이고, 3절 검사 가운데 그 걸음까지 유효한 검사를 모두 묶는다. 그래서 `stage_gate relations`는 ①~⑤의 검사를 함께 묶는다. `stage_gate verify`는 다음 걸음이 없으므로 실행 밖에서 판정할 때만 쓴다.
- 단계 끝 검사가 있는 걸음이 생성 걸음이다. 생성 걸음의 원문자는 ①~⑧이 차례대로 하나씩이어야 한다. `fix_design`은 `--apply`의 걸음이라 생성 걸음이 아니다.
- 「단계 사이 멈춤」은 '받음'이나 '받지 않음'이다. 그 걸음을 열기 직전의 경계, 곧 그 걸음 앞 경계에서 멈출 수 있는지를 적는다. 첫 생성 걸음과 생성 걸음이 아닌 걸음은 '받지 않음'이고, 나머지 생성 걸음은 '받음'이다.
- 「이어 갈 때 다시 읽는 것」은 그 걸음을 마친 뒤 경계, 곧 그 걸음 뒤 경계에서 멈췄다가 새 대화가 다음 걸음을 열기 전에 읽는 파일이다. 그래서 한 행의 「단계 사이 멈춤」 칸과 이 칸은 서로 다른 경계를 가리킨다.

### 1.2 경계

경계는 생성 걸음 여덟 가운데 이웃한 두 걸음 사이이고 일곱 곳이다. 이름은 `①→②`처럼 적는다. 경계마다 앞 걸음의 단계 끝 검사가 그 경계의 단계 끝 검사이고, 경계를 가리킬 때는 뒤 걸음 식별자를 쓴다. `scripts/stage_contract.py`는 경계를 따로 적어 두지 않고 1.1절 표에서 센다. 그래서 1.1절 표를 고치면 경계도 함께 바뀐다.

### 1.3 멈춤 표지

멈춤 질문 파일의 `stop` 칸이 받는 표지다. 이 표에 없는 표지를 적은 멈춤 질문 파일은 `scripts/progress.py wait`와 멈춤 질문 파일 검사가 거절한다. 멈춤 질문 파일의 칸과 받을 수 있는 답은 [`design-report-review.md`](design-report-review.md) 3.3에 있다.

| 표지 | 뜻 |
|---|---|
| `s1` | ① 멈춤. 문서 역할 판정과 CQ 명세를 사람에게 확인받는다 |
| `s3` | ③ 끝 멈춤. 값 4일 때 6.5절 원천 판정이 '없음'·'확인 필요'인 개념을 묻는다 |
| `s4` | ④ 끝 멈춤. 값 4일 때 6.5절 원천 판정이 '없음'·'확인 필요'인 속성을 묻는다 |
| `s5` | ⑤ 끝 멈춤. 값 4일 때 6.5절 원천 판정이 '없음'·'확인 필요'인 관계와 연결 키를 묻고, 홉 수 상한을 넘는 질문을 묻는다 |
| `s6` | ⑥ 멈춤. 설계안을 사람에게 확인받는다 |
| `bd` | 단계 사이 멈춤. `--pause` 정책에 든 경계에서 앞 걸음의 단계 끝 검사를 지난 뒤 다음 걸음을 열기 전에 멈춘다. 이 멈춤 질문 파일은 모델이 아니라 `scripts/progress.py start`가 쓴다 |
| `overwrite` | 덮어쓰기 확인 되묻기. `start roles` 앞에서 묻는다 |
| `unreadable` | 해석하지 못한 말 되묻기. 어느 자리에서든 묻는다 |

### 1.4 걸음마다 읽을 참고 문서

걸음을 열 때와 멈춤의 답을 처리할 때 읽을 참고 문서와 절이다. 「걸음·멈춤」은 1.1절 걸음 식별자이거나 1.3절 멈춤 표지이고, 멈춤 표지 행은 그 멈춤의 답을 처리할 때 읽는다. `scripts/progress.py <진행 상태 파일> reads [<걸음 식별자 또는 멈춤 표지>]`가 이 표에서 그 행들을 골라 문서마다 줄 범위와 글자 수를 내고, 이 걸음에서 처음 도는 단계 끝 검사도 함께 낸다(작업목록 33-21). 모델은 이 범위만 읽고, 「읽는 때」가 '늘'이 아닌 행은 그 조건일 때만 읽는다. 1.1절 「읽는 것」 칸의 입력 문서와 설계 리포트는 이 표와 따로 읽는다.

- 「문서」는 `SKILL.md`나 `references/<이름>.md`이다. 「절」은 그 문서의 머리글 글자 그대로(백틱은 떼고 견준다)이고, 머리글 다음 단계가 같거나 높은 다음 머리글 앞까지를 읽는다. 「절」이 '전체'면 문서 전체이고, 머리글 뒤에 `(하위 절 앞까지)`를 붙이면 그 머리글 아래 첫 하위 머리글 앞까지다.
- 머리글을 문서에서 하나로 찾지 못하면 `reads`가 판본이 맞지 않음(`SKILL_VERSION_MISMATCH`)으로 멈춘다. 참고 문서의 머리글을 바꾸면 이 표도 함께 고친다.
- 표는 SKILL.md 각 걸음 절이 가리키는 참고 문서, 그 걸음이 쓰는 설계 리포트 칸(2.1절)을 적는 법, 그 걸음의 단계 끝 검사(3절)가 보는 칸을 견주어 정했다.

| 걸음·멈춤 | 문서 | 절 | 읽는 때 |
|---|---|---|---|
| `roles` | `references/dialog-output.md` | 전체 | 늘 |
| `roles` | `references/reading-input-documents.md` | 전체 | 늘 |
| `roles` | `references/report-conventions.md` | 전체 | 늘 |
| `roles` | `references/design-report-format.md` | 뼈대 | 늘 |
| `roles` | `references/design-report-format.md` | 모든 절에 지킬 것(이 리포트만 보고 알 수 있게 적는다) | 늘 |
| `roles` | `references/design-report-format.md` | 문서 정보 표의 차수와 스킬 판본 | 늘 |
| `roles` | `references/design-report-format.md` | 문서 정보 표의 입력 행과 입력 해시 | 늘 |
| `roles` | `references/design-report-format.md` | 문서 정보 표의 원천 대조 보고서 행 | 늘 |
| `roles` | `references/design-report-format.md` | 문서 정보 표의 리포트 판 | 늘 |
| `roles` | `references/design-report-format.md` | 2절의 설계 옵션 두 행 | 늘 |
| `roles` | `references/design-report-format.md` | 3. 입력 문서 역할 판정(무엇을 보고 갈랐는지 적는다) | 늘 |
| `roles` | `references/design-report-format.md` | 4. CQ 명세(뒤 단계가 읽는 질문의 고정 계약) | 늘 |
| `roles` | `references/design-report-format.md` | 9.3 가이드 위반 후보(알아차린 그때 적는다) | 늘 |
| `roles` | `references/design-report-format.md` | 11. 입력 문서 간 불일치 | 늘 |
| `roles` | `references/design-report-format.md` | 13. 설계 과정과 의도(단계마다 무엇을 정했고 왜 그랬는지 적는다) | 늘 |
| `roles` | `references/design-report-review.md` | 3.1 두 묶음(개별 확인 항목과 일괄 확인 항목) | 늘 |
| `roles` | `references/design-report-review.md` | 3.2 개별 확인 항목 쓰는 법 | 늘 |
| `roles` | `references/design-report-review.md` | 3.3 멈춤 질문 파일 | 늘 |
| `s1` | `references/design-report-review.md` | 4. 답과 처리(하위 절 앞까지) | 늘 |
| `s1` | `references/design-report-review.md` | 4.1 받는 답 | 늘 |
| `s1` | `references/design-report-review.md` | 4.2 답 해석 | 늘 |
| `s1` | `references/design-report-review.md` | 4.3 답 데이터와 답 파일 | 늘 |
| `s1` | `references/design-report-review.md` | 4.5 답 '나' 입력 문서 추가·수정 | 답 '나'를 받았을 때 |
| `s1` | `references/design-report-review.md` | 7. 이어 가기 | 늘 |
| `s1` | `references/fix-procedure.md` | 5.1 수정 요청서(JSON 원본과 보기) | `fix_plan.py add`가 행으로 만들지 못한 답이 있을 때 |
| `values` | `references/design-report-format.md` | 모든 절에 지킬 것(이 리포트만 보고 알 수 있게 적는다) | 늘 |
| `values` | `references/design-report-format.md` | 4. CQ 명세(뒤 단계가 읽는 질문의 고정 계약) | 늘 |
| `values` | `references/design-report-format.md` | 5. CQ-구조 연결표와 구조 패턴 적용 | 늘 |
| `values` | `references/design-report-format.md` | 5.1 CQ-구조 연결표(설계 내내 기준이 되는 표) | 늘 |
| `values` | `references/design-report-format.md` | 5.2 구조 패턴 적용표(CQ 조각마다 고른 패턴을 적는다) | 늘 |
| `values` | `references/design-report-format.md` | 5.3 구조 패턴 선택 근거(패턴마다 그 패턴을 고른 판단과 까닭을 적는다) | 늘 |
| `values` | `references/design-report-format.md` | 5.4 항목 분해표(질문에서 뽑은 항목이 무엇이 되었는지 적는다) | 늘 |
| `values` | `references/design-report-format.md` | 13. 설계 과정과 의도(단계마다 무엇을 정했고 왜 그랬는지 적는다) | 늘 |
| `values` | `references/reading-input-documents.md` | 2. CQ에서 뽑는 것 | 늘 |
| `values` | `references/structure-patterns.md` | 2. 패턴을 고르는 차례 | 늘 |
| `values` | `references/structure-patterns.md` | 6. 리포트에 적는 법 | 늘 |
| `values` | `references/reading-input-documents.md` | 4. 정형 원천 역할 문서는 설계 재료로 쓰지 않는다 | 원천 참고 범위 3·4 |
| `values` | `references/reading-input-documents.md` | 5. 비정형 원천 역할 문서는 설계 재료로 쓰지 않는다 | 원천 참고 범위 3·4 |
| `concepts` | `references/design-report-format.md` | 모든 절에 지킬 것(이 리포트만 보고 알 수 있게 적는다) | 늘 |
| `concepts` | `references/design-report-format.md` | 5.2 구조 패턴 적용표(CQ 조각마다 고른 패턴을 적는다) | 늘 |
| `concepts` | `references/design-report-format.md` | 5.3 구조 패턴 선택 근거(패턴마다 그 패턴을 고른 판단과 까닭을 적는다) | 늘 |
| `concepts` | `references/design-report-format.md` | 5.4 항목 분해표(질문에서 뽑은 항목이 무엇이 되었는지 적는다) | 늘 |
| `concepts` | `references/design-report-format.md` | 6. 개념 설계 | 늘 |
| `concepts` | `references/design-report-format.md` | 6.1 개념 목록 | 늘 |
| `concepts` | `references/design-report-format.md` | 9. 제외 항목 | 늘 |
| `concepts` | `references/design-report-format.md` | 9.1 일반 항목 | 늘 |
| `concepts` | `references/design-report-format.md` | 9.2 미적용 중간 개념(비워 넘기지 않는다) | 늘 |
| `concepts` | `references/design-report-format.md` | 13. 설계 과정과 의도(단계마다 무엇을 정했고 왜 그랬는지 적는다) | 늘 |
| `concepts` | `references/reading-input-documents.md` | 3. 용어 자료에서 뽑는 것 | 늘 |
| `concepts` | `references/structure-patterns.md` | 3. 구조 패턴 목록 | 늘 |
| `concepts` | `references/structure-patterns.md` | 5. 오류 없이 의도와 어긋나는 구조 | 늘 |
| `concepts` | `references/intermediate-concepts.md` | 1. 개념을 더 둘지 가르는 네 축 | 늘 |
| `concepts` | `references/intermediate-concepts.md` | 2. 다대다 | 늘 |
| `concepts` | `references/intermediate-concepts.md` | 5. 뭉친 값을 분해할 때 | 늘 |
| `concepts` | `references/intermediate-concepts.md` | 6. 개념을 더 두지 않는 경우 | 늘 |
| `concepts` | `references/rule-catalog.md` | 6. 설계 원칙 | 늘 |
| `concepts` | `references/reading-input-documents.md` | 4. 정형 원천 역할 문서는 설계 재료로 쓰지 않는다 | 원천 참고 범위 3·4 |
| `concepts` | `references/reading-input-documents.md` | 5. 비정형 원천 역할 문서는 설계 재료로 쓰지 않는다 | 원천 참고 범위 3·4 |
| `concepts` | `references/design-report-format.md` | 6.5 원천 참고 기록 | 원천 참고 범위 3·4 |
| `concepts` | `references/source-match.md` | 2. 판정 규칙 | 원천 참고 범위 3·4 |
| `concepts` | `references/design-report-review.md` | 3.3 멈춤 질문 파일 | 원천 참고 범위 4 |
| `concepts` | `references/design-report-review.md` | 3.5 단계 끝 멈춤(원천 확인, 홉 수 상한) | 원천 참고 범위 4 |
| `s3` | `references/design-report-review.md` | 3.5 단계 끝 멈춤(원천 확인, 홉 수 상한) | 늘 |
| `s3` | `references/design-report-review.md` | 4. 답과 처리(하위 절 앞까지) | 늘 |
| `s3` | `references/design-report-review.md` | 4.2 답 해석 | 늘 |
| `s3` | `references/design-report-review.md` | 4.3 답 데이터와 답 파일 | 늘 |
| `s3` | `references/design-report-review.md` | 4.4 답 '가' 이상 없음 | 늘 |
| `s3` | `references/design-report-review.md` | 7. 이어 가기 | 늘 |
| `s3` | `references/fix-procedure.md` | 5.1 수정 요청서(JSON 원본과 보기) | `fix_plan.py add`가 행으로 만들지 못한 답이 있을 때 |
| `properties` | `references/design-report-format.md` | 모든 절에 지킬 것(이 리포트만 보고 알 수 있게 적는다) | 늘 |
| `properties` | `references/design-report-format.md` | 5.1 CQ-구조 연결표(설계 내내 기준이 되는 표) | 늘 |
| `properties` | `references/design-report-format.md` | 5.4 항목 분해표(질문에서 뽑은 항목이 무엇이 되었는지 적는다) | 늘 |
| `properties` | `references/design-report-format.md` | 6.1 개념 목록 | 늘 |
| `properties` | `references/design-report-format.md` | 6.2 명명 근거 | 늘 |
| `properties` | `references/design-report-format.md` | 6.3 CQ 외 추가 속성 | 늘 |
| `properties` | `references/design-report-format.md` | 6.4 속성과 제약 | 늘 |
| `properties` | `references/design-report-format.md` | 8. 확인 필요 사항 | 늘 |
| `properties` | `references/design-report-format.md` | 13. 설계 과정과 의도(단계마다 무엇을 정했고 왜 그랬는지 적는다) | 늘 |
| `properties` | `references/choosing-concept-names.md` | 전체 | 늘 |
| `properties` | `references/reading-input-documents.md` | 3. 용어 자료에서 뽑는 것 | 늘 |
| `properties` | `references/rule-catalog.md` | 6. 설계 원칙 | 늘 |
| `properties` | `references/reading-input-documents.md` | 4. 정형 원천 역할 문서는 설계 재료로 쓰지 않는다 | 원천 참고 범위 3·4 |
| `properties` | `references/reading-input-documents.md` | 5. 비정형 원천 역할 문서는 설계 재료로 쓰지 않는다 | 원천 참고 범위 3·4 |
| `properties` | `references/design-report-format.md` | 6.5 원천 참고 기록 | 원천 참고 범위 3·4 |
| `properties` | `references/source-match.md` | 2. 판정 규칙 | 원천 참고 범위 3·4 |
| `properties` | `references/design-report-review.md` | 3.3 멈춤 질문 파일 | 원천 참고 범위 4 |
| `properties` | `references/design-report-review.md` | 3.5 단계 끝 멈춤(원천 확인, 홉 수 상한) | 원천 참고 범위 4 |
| `s4` | `references/design-report-review.md` | 3.5 단계 끝 멈춤(원천 확인, 홉 수 상한) | 늘 |
| `s4` | `references/design-report-review.md` | 4. 답과 처리(하위 절 앞까지) | 늘 |
| `s4` | `references/design-report-review.md` | 4.2 답 해석 | 늘 |
| `s4` | `references/design-report-review.md` | 4.3 답 데이터와 답 파일 | 늘 |
| `s4` | `references/design-report-review.md` | 4.4 답 '가' 이상 없음 | 늘 |
| `s4` | `references/design-report-review.md` | 7. 이어 가기 | 늘 |
| `s4` | `references/fix-procedure.md` | 5.1 수정 요청서(JSON 원본과 보기) | `fix_plan.py add`가 행으로 만들지 못한 답이 있을 때 |
| `relations` | `references/relation-setting-guide.md` | 전체 | 늘 |
| `relations` | `references/intermediate-concepts.md` | 전체 | 늘 |
| `relations` | `references/design-report-format.md` | 모든 절에 지킬 것(이 리포트만 보고 알 수 있게 적는다) | 늘 |
| `relations` | `references/design-report-format.md` | 5.1 CQ-구조 연결표(설계 내내 기준이 되는 표) | 늘 |
| `relations` | `references/design-report-format.md` | 5.2 구조 패턴 적용표(CQ 조각마다 고른 패턴을 적는다) | 늘 |
| `relations` | `references/design-report-format.md` | 5.3 구조 패턴 선택 근거(패턴마다 그 패턴을 고른 판단과 까닭을 적는다) | 늘 |
| `relations` | `references/design-report-format.md` | 5.4 항목 분해표(질문에서 뽑은 항목이 무엇이 되었는지 적는다) | 늘 |
| `relations` | `references/design-report-format.md` | 6.4 속성과 제약 | 늘 |
| `relations` | `references/design-report-format.md` | 7. 관계 설계 | 늘 |
| `relations` | `references/design-report-format.md` | 9.1 일반 항목 | 늘 |
| `relations` | `references/design-report-format.md` | 9.2 미적용 중간 개념(비워 넘기지 않는다) | 늘 |
| `relations` | `references/design-report-format.md` | 13. 설계 과정과 의도(단계마다 무엇을 정했고 왜 그랬는지 적는다) | 늘 |
| `relations` | `references/structure-patterns.md` | 3. 구조 패턴 목록 | 늘 |
| `relations` | `references/rule-catalog.md` | 6. 설계 원칙 | 늘 |
| `relations` | `references/reading-input-documents.md` | 4. 정형 원천 역할 문서는 설계 재료로 쓰지 않는다 | 원천 참고 범위 3·4 |
| `relations` | `references/reading-input-documents.md` | 5. 비정형 원천 역할 문서는 설계 재료로 쓰지 않는다 | 원천 참고 범위 3·4 |
| `relations` | `references/design-report-format.md` | 6.5 원천 참고 기록 | 원천 참고 범위 3·4 |
| `relations` | `references/source-match.md` | 2. 판정 규칙 | 원천 참고 범위 3·4 |
| `relations` | `references/design-report-review.md` | 3.3 멈춤 질문 파일 | 원천 참고 범위 4이거나 홉 수 상한을 넘는 질문이 있을 때 |
| `relations` | `references/design-report-review.md` | 3.5 단계 끝 멈춤(원천 확인, 홉 수 상한) | 원천 참고 범위 4이거나 홉 수 상한을 넘는 질문이 있을 때 |
| `s5` | `references/design-report-review.md` | 3.5 단계 끝 멈춤(원천 확인, 홉 수 상한) | 늘 |
| `s5` | `references/design-report-review.md` | 4. 답과 처리(하위 절 앞까지) | 늘 |
| `s5` | `references/design-report-review.md` | 4.2 답 해석 | 늘 |
| `s5` | `references/design-report-review.md` | 4.3 답 데이터와 답 파일 | 늘 |
| `s5` | `references/design-report-review.md` | 4.4 답 '가' 이상 없음 | 늘 |
| `s5` | `references/design-report-review.md` | 7. 이어 가기 | 늘 |
| `s5` | `references/fix-procedure.md` | 5.1 수정 요청서(JSON 원본과 보기) | `fix_plan.py add`가 행으로 만들지 못한 답이 있을 때 |
| `fix_design` | `references/fix-procedure.md` | 2.1 수정 단계 처리 요약 | 늘 |
| `fix_design` | `references/fix-procedure.md` | 3. 지적의 수정 갈래와 성격 | 늘 |
| `fix_design` | `references/fix-procedure.md` | 5.2 수정 계획서(JSON 원본과 보기) | 늘 |
| `fix_design` | `references/fix-procedure.md` | 7.2 수정 계획대로 고치기 처리 차례 | 늘 |
| `fix_design` | `references/fix-procedure.md` | 7.3 함께 적용하는 것 | 늘 |
| `fix_design` | `references/design-report-format.md` | 12. 결정 기록(멈춤에서 받은 답을 항목마다 적는다) | 늘 |
| `fix_design` | `references/relation-setting-guide.md` | 전체 | 관계를 고치는 계획 행이 있을 때 |
| `review` | `references/design-report-review.md` | 1. 이 절차를 쓰는 멈춤과 그 차례 | 늘 |
| `review` | `references/design-report-review.md` | 2. 설계 단계 판 쓰기 | 늘 |
| `review` | `references/design-report-review.md` | 3.1 두 묶음(개별 확인 항목과 일괄 확인 항목) | 늘 |
| `review` | `references/design-report-review.md` | 3.2 개별 확인 항목 쓰는 법 | 늘 |
| `review` | `references/design-report-review.md` | 3.3 멈춤 질문 파일 | 늘 |
| `review` | `references/design-report-review.md` | 3.4 증분 반영 뒤 다시 보인 ⑥ | 증분 반영 뒤 ⑥을 다시 보일 때 |
| `review` | `references/design-report-review.md` | 5. 단계 끝 검사와 결과 보고 | 늘 |
| `review` | `references/design-report-review.md` | 6. 끝나는 조건과 답이 없을 때 | 늘 |
| `review` | `references/design-report-format.md` | 문서 정보 표의 리포트 판 | 늘 |
| `review` | `references/design-report-format.md` | 2절의 '설계안 확인' | 늘 |
| `review` | `references/design-report-format.md` | 2절의 건수 | 늘 |
| `review` | `references/design-report-format.md` | 12. 결정 기록(멈춤에서 받은 답을 항목마다 적는다) | 늘 |
| `review` | `references/design-report-format.md` | 13. 설계 과정과 의도(단계마다 무엇을 정했고 왜 그랬는지 적는다) | 늘 |
| `review` | `references/relation-setting-guide.md` | 4.5 사람이 남긴 관계의 확인과 승인 | 늘 |
| `s6` | `references/design-report-review.md` | 4. 답과 처리(하위 절 앞까지) | 늘 |
| `s6` | `references/design-report-review.md` | 4.1 받는 답 | 늘 |
| `s6` | `references/design-report-review.md` | 4.2 답 해석 | 늘 |
| `s6` | `references/design-report-review.md` | 4.3 답 데이터와 답 파일 | 늘 |
| `s6` | `references/design-report-review.md` | 4.4 답 '가' 이상 없음 | 늘 |
| `s6` | `references/design-report-review.md` | 4.5 답 '나' 입력 문서 추가·수정 | 답 '나'를 받았을 때 |
| `s6` | `references/design-report-review.md` | 4.6 답 '다' 대화 수정 | 답 '다'를 받았을 때 |
| `s6` | `references/design-report-review.md` | 4.7 방침과 어긋나는 사람 수정 | 답 '다'를 받았을 때 |
| `s6` | `references/design-report-review.md` | 4.8 증분 반영 | 답 '나'로 CQ 문서가 바뀌었을 때 |
| `s6` | `references/design-report-review.md` | 4.10 생성 중 ⑥의 입력 문서 변경 | 답 '나'를 받았을 때 |
| `s6` | `references/fix-procedure.md` | 3. 지적의 수정 갈래와 성격 | 답 '다'를 받았을 때 |
| `s6` | `references/design-report-review.md` | 7. 이어 가기 | 늘 |
| `s6` | `references/fix-procedure.md` | 5.1 수정 요청서(JSON 원본과 보기) | `fix_plan.py add`가 행으로 만들지 못한 답이 있을 때 |
| `describe` | `references/filling-document-format.md` | 전체 | 늘 |
| `describe` | `references/choosing-concept-names.md` | 1. 후보를 모은다 | 늘 |
| `describe` | `references/relation-setting-guide.md` | 6. 관계 설명 첫 문장 | 늘 |
| `describe` | `references/design-report-format.md` | 6.1 개념 목록 | 늘 |
| `describe` | `references/design-report-format.md` | 8. 확인 필요 사항 | 늘 |
| `describe` | `references/design-report-format.md` | 10. 서식 미반영 항목 | 늘 |
| `describe` | `references/design-report-format.md` | 13. 설계 과정과 의도(단계마다 무엇을 정했고 왜 그랬는지 적는다) | 늘 |
| `describe` | `references/design-report-format.md` | 2절의 '설계안 확인' | ⑦에서 설계를 바꿀 때 |
| `verify` | `references/verification-procedure.md` | 1. ⑧의 여섯 걸음 | 늘 |
| `verify` | `references/verification-procedure.md` | 2. 스크립트 검사 둘 | 늘 |
| `verify` | `references/verification-procedure.md` | 3. 검증 분석 | 늘 |
| `verify` | `references/verification-procedure.md` | 4. 지적이 있을 때 안내하는 다음 할 일 둘 | 늘 |
| `verify` | `references/verification-procedure.md` | 5. 검증만 모드 | `--verify`일 때 |
| `verify` | `references/verification-report-format.md` | 전체 | 늘 |
| `verify` | `references/findings-analysis-format.md` | 전체 | 늘 |
| `verify` | `references/report-conventions.md` | 전체 | 늘 |
| `verify` | `references/run-result-format.md` | 전체 | 늘 |
| `verify` | `references/rule-catalog.md` | 1. 규칙 번호 체계 | 늘 |
| `verify` | `references/rule-catalog.md` | 2. 규칙 목록 | 늘 |
| `verify` | `references/rule-catalog.md` | 3. 규칙 설명 | 늘 |
| `verify` | `references/rule-catalog.md` | 4. 규칙끼리 겹칠 때 | 늘 |
| `verify` | `references/rule-catalog.md` | 6. 설계 원칙 | 늘 |
| `verify` | `references/source-match.md` | 전체 | 원천 참고 범위 2~4 |
| `verify` | `references/design-report-review.md` | 2.2 검증 뒤 판으로 바꿀 때 | 늘 |
| `verify` | `references/design-report-format.md` | 2절의 건수 | 늘 |
| `bd` | `references/design-report-review.md` | 3.6 단계 사이 멈춤 | 늘 |
| `bd` | `references/design-report-review.md` | 7. 이어 가기 | 늘 |
| `overwrite` | `references/design-report-review.md` | 4.1 받는 답 | 늘 |
| `overwrite` | `references/design-report-review.md` | 7. 이어 가기 | 늘 |
| `unreadable` | `references/design-report-review.md` | 4.2 답 해석 | 늘 |

## 2. 칸 소유 표

### 2.1 칸마다 소유 걸음

설계 리포트의 칸마다 처음 채우는 걸음(소유 걸음)을 적는다. 뒤 걸음도 행을 더하거나 고치는 칸은 비고에 그 걸음을 적는다. 뒤 걸음이 앞 걸음 칸을 고치는 일(⑤에서 중간 개념을 더하는 일, ⑥ 답 '다', ⑦·⑧의 설계 변경)은 막지 않는다. 「소유 걸음」 칸은 1.1절의 걸음 식별자 하나이거나, 행의 갈래마다 소유 걸음이 다른 칸을 `` `<걸음 식별자>`(<갈래>, <갈래>) ``처럼 쉼표로 이어 적은 글이거나, 한 걸음이 소유하지 않는 칸을 설명하는 글이다. 걸음 식별자 모양(영문 소문자와 밑줄)인데 1.1절 표에 없는 값이면 이 표를 읽는 스크립트가 판본이 맞지 않음으로 멈춘다.

| 절 | 칸 | 소유 걸음 | 비고 |
|---|---|---|---|
| 문서 정보 표 | 모든 행 | `roles` | `리포트 판` 칸의 값 '검증 뒤'는 `verify`가 적는다 |
| 1 | 모든 칸 | `roles` | 뼈대 그대로 둔다 |
| 2 | 원천 참고 범위, 경로 홉 수 상한 | `roles` | |
| 2 | 건수 행, 설계안 확인 | `review` | '설계안 확인 후 변경'은 `describe`·`verify`도 적는다 |
| 3 | 모든 칸 | `roles` | |
| 4 | 모든 칸, 건수 줄, 필수 CQ 기준 줄 | `roles` | CQ 확인 값 묶음은 ⑥ 설계안 확인 앞 단계 끝 검사가 쓴다 |
| 5.1 | No., CQ, 출처, 홉 수 상한 | `values` | |
| 5.1 | 사용 속성 | `properties` | |
| 5.1 | 응답 경로, 홉 수, 상한 처리 | `relations` | |
| 5.2 | No., CQ, CQ 유형 표지 | `values` | |
| 5.2 | 나머지 칸 | `concepts` | `properties`·`relations`도 행을 더한다 |
| 5.3 | 모든 칸 | `values` | 패턴을 고르는 걸음마다 행을 더한다 |
| 5.4 | No., CQ, 항목, 쓰임, 요소 종류, 관계 표현 | `values` | `concepts`가 조건 항목 칸 끝에 `가리키는 개념 확인 필요`를 단다(SKILL.md ③) |
| 5.4 | 묶은 개념 | `concepts` | |
| 5.4 | 실현 | `concepts`(대상 항목, 뺀 항목), `properties`(값 항목), `relations`(잇는 값 항목) | 행의 요소 종류와 묶은 개념에 따라 소유 걸음이 다르다. 뺀 항목은 묶은 개념이 `제외(9.1절 No.<n>)`인 행이다 |
| 6.1 | 개념, 근거 CQ, 개념 설정 근거, 정의 근거 | `concepts` | `properties`가 이름을 고칠 수 있다 |
| 6.1 | 식별 속성, 속성 수 | `properties` | |
| 6.1 | 대표 표시 속성 | `describe` | |
| 6.2 | 모든 칸 | `properties` | |
| 6.3 | 모든 칸 | `properties` | `relations`도 행을 더한다 |
| 6.4 | 모든 칸 | `properties` | `relations`가 연결 속성 행을 더한다 |
| 6.5 | 개념 행 | `concepts` | 값 3·4일 때만 있다 |
| 6.5 | 속성 행 | `properties` | 값 3·4일 때만 있다 |
| 6.5 | 관계·연결 키 행 | `relations` | 값 3·4일 때만 있다 |
| 7 | 모든 칸 | `relations` | |
| 8 | 설계 중 생긴 행 | `properties` | 저장값·단위 행은 `describe`가 적는다 |
| 9.1·9.2 | 모든 칸 | `concepts` | `properties`·`relations`도 행을 더한다 |
| 9.3 | 모든 칸 | `roles` | ①~⑤ 어느 걸음이든 가이드 위반 후보를 알아차린 그때 행을 더한다 |
| 10 | 모든 칸 | `describe` | |
| 11 | 행 | `roles` | ①~⑤ 어느 걸음이든 입력 문서 사이의 불일치를 찾은 그때 행을 더한다. ⑦·⑧도 행을 더한다 |
| 12 | 표 | 스크립트(`fix_plan.py log`) | 걸음이 소유하지 않는다 |
| 13 | 걸음마다 그 걸음 행 | 그 행의 걸음 | 뼈대 13절 표의 i번째 행이 i번째 생성 걸음의 행이다. ⑥ 행은 ⑥ 답 뒤에, ⑦ 행은 ⑦ 끝에 적는다 |

### 2.2 절마다 채우는 단계

설계 리포트의 절마다 '설계 단계' 판과 '검증 뒤' 판에 무엇을 적는지와 그 절을 채우는 단계를 적는다. 두 판의 뜻은 [`design-report-format.md`](design-report-format.md) 「문서 정보 표의 리포트 판」에 있다. 2.1절 표와 이 표는 같은 절을 같은 차례로 적는다. 두 표의 절이 다르면 이 표를 읽는 스크립트가 판본이 맞지 않음으로 멈춘다.

| 절 | 설계 단계 판(⑥에서 보임) | 채우는 단계 | 검증 뒤 판에서 하는 일 |
|---|---|---|---|
| 문서 정보 표 | 모든 행. 정의 문서·검증 리포트 행은 쓸 경로. 리포트 판 '설계 단계' | ① 출력 앞 초안, 답 뒤 확정 | 리포트 판 '검증 뒤', 작성일 갱신 |
| 1. 개요 | 뼈대 그대로 | ① | 그대로 |
| 2. 설계 결과 요약 | 그때 있는 절의 행 수. 설계안 확인 '확인 대기', ⑥ 답 뒤 결과. 원천 참고 범위·경로 홉 수 상한 두 행 | 두 옵션 행은 ① 출력 앞 초안, 답 뒤 확정. 나머지는 ⑥ 앞·⑥ 답 뒤. ⑦·⑧에서 설계를 바꾸면 그때 '설계안 확인 후 변경'과 ※ 변경 | 건수를 정의 문서 규모 표(`--stats`)로 셈 |
| 3. 입력 문서 역할 판정 | 완성 | ① 출력 앞 초안, 답 뒤 확정 | 그대로 |
| 4. CQ 명세 | 완성 | ① 출력 앞 초안, 답 뒤 확정 | 그대로 |
| 5.1 CQ-구조 연결표 | 완성 | ②·④·⑤. ⑦·⑧에서 설계를 바꾸면 정의 문서보다 먼저 고침 | 그대로. 정의 문서와 같은지 확인 |
| 5.2 구조 패턴 적용표 | 완성 | ②·③~⑤. ⑦·⑧에서 설계를 바꾸면 먼저 고침 | 그대로. 7절과 패턴 이름이 같은지 확인 |
| 5.3 구조 패턴 선택 근거 | 완성 | ②·③~⑤에서 패턴을 고를 때마다. ⑦·⑧에서 설계를 바꾸면 먼저 고침 | 그대로 |
| 5.4 항목 분해표 | 완성 | ②가 항목 칸, ③이 묶은 개념, ③·④·⑤가 실현. ⑦·⑧에서 이름이나 설계를 바꾸면 먼저 고침 | 그대로 |
| 6.1 개념 목록 | 대표 표시 속성 칸 빼고 완성(정의 근거 칸 포함) | ③·④. 대표 표시 속성은 ⑦에서 이 칸에 먼저 적고 정의 문서에 옮김. 속성 수는 ⑦·⑧에서 설계를 바꾸면 먼저 고침 | 그대로. 정의 문서와 같은지 확인 |
| 6.2 명명 근거 | 완성 | ④. ⑦·⑧에서 이름을 바꾸면 먼저 고침 | 그대로 |
| 6.3 CQ 외 추가 속성 | 완성 | ④·⑤. ⑦·⑧에서 설계를 바꾸면 먼저 고침 | 그대로 |
| 6.4 속성과 제약 | 완성('정의 문서 작성 뒤 기재' 없음) | ④. ⑤에서 연결 속성을 더하면 그때 행을 더함. ⑦·⑧에서 설계를 바꾸면 먼저 고침 | 그대로. 정의 문서 속성 설명의 `[제약]` 구간과 같은지 확인 |
| 6.5 원천 참고 기록 | 완성. 원천 참고 범위 1·2는 '해당 없음(원천 참고 범위 <값>)' 한 줄 | ③·④·⑤에서 원천을 보고 요소를 정한 그때. 단계 끝 원천 확인 답은 그 답을 받은 뒤 | 그대로 |
| 7. 관계 설계 | 완성(방향, 방향 근거, 연결 근거, 구조 패턴, 관계유형, 뜻 근거 칸) | ⑤. ⑦·⑧에서 설계를 바꾸면 먼저 고침 | 그대로. 정의 문서와 같은지 확인 |
| 8. 확인 필요 사항 | 설계 중 생긴 행 | ④. ⑦의 저장값·단위 행은 그때 더함 | 그대로 |
| 9.1·9.2 제외 항목 | 완성 | ③~⑤. ⑦·⑧에서 설계를 바꾸면 먼저 고침 | 그대로 |
| 9.3 가이드 위반 후보 | 알아차린 후보 행. 없으면 '해당 없음' 한 줄 | ①~⑤에서 후보를 알아차린 그때 | 그대로 |
| 10. 서식 미반영 항목 | '정의 문서 작성 뒤 기재' | ⑦. 이 절에 먼저 적고 정의 문서에 옮김 | 그대로 |
| 11. 입력 문서 간 불일치 | ①~⑤에서 생긴 행 | ①~⑤. ⑦·⑧에서 생긴 행은 그때 더함 | 그대로 |
| 12. 결정 기록 | ⑥ 답 뒤 '설계안 확인'·'사람 수정' 행 | `scripts/fix_plan.py log`가 수정 요청서·수정 계획서에서 그림(⑥ 답을 수정 요청서에 적은 뒤, `--apply` 차례 3). ⑦·⑧에서 대상이 사라지면 수정 요청서의 그 요청 `applied_state`를 '적용 안 됨(대상이 사라짐)'으로 고친 뒤 다시 그림 | 그대로 |
| 13. 설계 과정과 의도 | ①~⑤ 행 완성. 설계안 확인(⑥)·설명 쓰기·서식 옮기기(⑦) 행은 '정의 문서 작성 뒤 기재' | 단계가 끝날 때마다 그 단계 행 | 그대로 |

## 3. 단계 끝 검사 목록

단계 끝 검사가 돌리는 검사의 목록이다. 검사마다 첫 유효 걸음과 마지막 유효 걸음을 적고, 단계 끝 검사 `stage_gate <걸음>`은 그 걸음이 두 유효 걸음 사이에 드는 검사를 표 차례로 모두 돌린다. 이 절의 표는 손으로 쓰지 않고 `scripts/stage_gate.py`의 검사 목록에서 `scripts/stage_contract.py render`가 그린다.

`scripts/stage_gate.py`가 하는 단계 끝 검사는 판정만 하고 설계 리포트와 입력 사본을 바꾸지 않는다. ⑥ 설계안 확인 앞 단계 끝 검사(`scripts/check_design_report.py --stage 설계`)는 설계 리포트에 CQ 확인 값 묶음을 쓰고(검사에 걸려 종료 코드 1로 끝나도 쓴다), ⑦ 정의 문서 쓰기 앞 단계 끝 검사(`--stage 확인`)는 통과하면 `입력-사본/` 폴더를 지운다. 걸린 검사가 있거나 걸음을 건너뛰면 다음 걸음으로 넘어가지 않는다. 지금까지 연 가장 뒤 걸음보다 뒤 걸음이 소유한 칸(2.1절)에 뼈대 글이 아닌 글이 있으면 미리 채움으로 기록하고 판정은 바꾸지 않는다.

<!-- 자동 생성 구역 시작(단계 끝 검사 목록). scripts/stage_gate.py 의 검사 목록에서 scripts/stage_contract.py render 가 그린다. 손으로 고치지 않는다 -->
| 첫 유효 걸음 | 마지막 유효 걸음 | 검사 ID | 보는 것 | 판정 기준 |
|---|---|---|---|---|
| `roles` | `verify` | `R-문서정보` | 문서 정보 표의 행, 차수 칸과 앞 차수 설계 리포트 행 | 행마다 값이 있다. 옛 '자료 등급' 행은 읽지 않는다. 차수 칸이 파일 이름의 차수와 같다 |
| `roles` | `describe` | `R-설계단계` | 문서 정보 표 `리포트 판` | '설계 단계'다 |
| `roles` | `review` | `R-정의없음` | 정의 문서 | 아직 없다 |
| `roles` | `verify` | `R-개인정보` | 리포트의 모든 줄 | 개인정보 패턴이 없다 |
| `roles` | `verify` | `R-새입력` | `<N-1>차` 수정 계획서의 새 입력과 3절 행 | 새 입력 No.마다 3절 행이 같은 파일을 가리킨다 |
| `roles` | `verify` | `R-12절정한쪽` | 12절 이번 차수 행 | '확인 대기'가 아닌 행의 정한 쪽이 정해진 값이다 |
| `roles` | `verify` | `R-미기재` | '정의 문서 작성 뒤 기재'가 있는 자리 | 10절, 13절, 6.1절 대표 표시 속성 칸 밖에 없다 |
| `roles` | `verify` | `R-CQ명세` | 4절 칸, 질문 원문 인용, 건수 줄 | 칸이 모두 차고, 인용이 CQ 문서에 글자 그대로 있고, 건수 줄이 센 수와 같다 |
| `roles` | `verify` | `R-기준줄` | 4절 필수 CQ 기준 줄 | 줄이 하나이고 정한 표기를 따른다 |
| `roles` | `verify` | `R-옵션행` | 2절 옵션 두 행과 출처, 문서 정보 표 '원천 대조 보고서' 행 | `design_options` 규칙과 같다 |
| `roles` | `verify` | `R-입력해시` | 입력 확인 값 묶음, 문서 정보 표 경로 행과 3절 입력 행의 경로 | 묶음이 있으면 3절 입력 No.마다 지금 파일 해시와 같다. 출처가 「스킬 기본」인 가이드 행은 빼고 견준다. 상대 경로는 작업 폴더 기준으로 열린다 |
| `values` | `verify` | `V-CQ행` | 4절 CQ마다 5.1절 행과 5.4절 행 | 9.1절 '이번 범위에서 제외된 CQ' 밖의 4절 CQ가 5.1절과 5.4절에 빠짐없이 있다. 두 절의 No.가 표 차례대로 1부터 빈 번호 없이 이어진다 |
| `values` | `verify` | `V-분해칸` | 5.4절 쓰임·요소 종류 | 쓰임은 `조건`·`답`, 요소 종류는 `대상`·`값`·`잇는 값` 가운데 하나다. CQ마다 `답` 항목이 하나 이상 있다. 값 하나를 답으로 내는 항목은 `답`·`값` 이다 |
| `values` | `verify` | `V-관계표현` | 5.4절 관계 표현 | `「<낱말>」` 이면 그 낱말이 그 CQ의 4절 질문 원문 안에 있다. 아니면 `없음` 이다 |
| `values` | `verify` | `V-유형표지` | 5.2절 CQ 유형 표지와 근거 낱말 | 표지가 구조 패턴 이름, '대상 하나의 값', '맞는 패턴 없음' 가운데 하나이고, 근거 낱말이 그 CQ의 질문 원문이나 답 요소 안에 있다 |
| `concepts` | `verify` | `C-묶음보존` | 5.4절 묶은 개념, 대상·뺀 항목의 실현 | 모든 행이 6.1절 개념 이름, `<개념> ↔ <개념>`, `제외(9.1절 No.<n>)` 가운데 하나이고 가리키는 대상이 있다. 대상 항목의 실현은 묶은 개념과 같고 뺀 항목의 실현은 '해당 없음'이다 |
| `concepts` | `verify` | `C-조건묶음` | 5.4절 `조건` 항목의 조건 낱말(항목 칸 첫 괄호 앞 글)과 묶은 개념, 끝 표시 `가리키는 개념 확인 필요` | 조건 낱말이나 그 끝 낱말들이 6.1절 개념 이름이면, 또는 같은 조건 낱말의 다른 조건 항목을 한 개념의 식별 속성으로 실현했으면 묶은 개념이 그 개념이다. 표시한 행의 조건 낱말은 개념 이름도 아니고 한 개념의 식별 속성으로 실현한 낱말도 아니며, 같은 조건 낱말의 조건 항목은 모두 표시를 달거나 모두 달지 않는다 |
| `concepts` | `verify` | `C-근거CQ` | 6.1절 근거 CQ와 No. | 4절 번호를 가리킨다. No.가 표 차례대로 1부터 빈 번호 없이 이어진다 |
| `concepts` | `verify` | `C-정의근거` | 6.1절 정의 근거 | 칸이 차고 정한 표기를 따른다 |
| `concepts` | `verify` | `C-원천기록` | 6.5절 원천 참고 기록의 절 모양과 개념 행 | `_check_record` 가운데 절·표 모양, 정해진 값 밖 요소 종류의 행, 개념 행을 보는 부분과 같다. 속성 행은 `P-원천기록`, 관계·연결 키 행은 `L-원천기록` 이 본다 |
| `concepts` | `verify` | `C-명세밖행` | 12절 명세 밖 물음 행, 4절 비고, 9.1절 제외 CQ 행 | 서로 하나씩 가리킨다 |
| `concepts` | `verify` | `C-이름` | 6.1절 개념 이름, 속성 이름, 7절 관계 이름 | 공백을 빼면 같은 이름이 없고, 12절 대상 구분 글자가 들지 않았다 |
| `properties` | `verify` | `P-실현` | 5.4절 `값` 항목의 실현 | `<개념> · <속성>` 이고 6.4절에 그 행이 있다 |
| `properties` | `verify` | `P-속성제약` | 6.4절 칸과 닫힌 값, 밝힌 속성마다 6.4절 행 | 5.1 사용 속성, 6.1 식별 속성, 6.3절이 밝힌 속성까지 본다. 연결 속성은 `L-연결속성` 이 본다. 6.4절 No.가 표 차례대로 1부터 빈 번호 없이 이어진다 |
| `properties` | `verify` | `P-식별속성` | 6.1절 식별 속성 | `_check_identifiers` 와 같다 |
| `properties` | `verify` | `P-추가속성` | 6.3절 요구 근거 | 원천 역할 문서가 아니다 |
| `properties` | `verify` | `P-명명근거` | 6.2절 | 6.1절 개념마다 6.2절 행이 있다 |
| `properties` | `verify` | `P-원천기록` | 6.5절 속성 행 | `_check_record` 가운데 속성 행을 보는 부분과 같다 |
| `relations` | `verify` | `L-실현` | 5.4절 `잇는 값` 항목의 실현 | `관계:<이름>` 이나 `→` 로 이은 `관계:<A> → 관계:<B>` 이고 각 관계가 7절에 있거나, `경로 없음(사유: …)` 이다. 관계의 차례가 5.1절 응답 경로와 같은지는 보지 않는다 |
| `relations` | `verify` | `L-조건경로` | 5.4절에서 개념을 부른 `조건` 항목과 표시한 `조건` 항목, 같은 CQ의 `잇는 값` 항목과 그 실현 관계 | 묶은 개념에서 그 CQ의 답 개념(`답` 항목 가운데 대상·값의 묶은 개념)까지 `잇는 값` 항목의 두 개념과 실현 관계의 출발·도착으로 이어진다. 5.1절 응답 경로가 `경로 없음`인 CQ는 보지 않는다 |
| `relations` | `verify` | `L-관계` | 7절 No.·관계유형·뜻 근거·근거 CQ | `_check_relations` 와 같고, 7절 근거 CQ가 4절 번호를 가리킨다. No.가 표 차례대로 1부터 빈 번호 없이 이어진다 |
| `relations` | `verify` | `L-방향` | 7절 방향과 5.1절 응답 경로 | `_check_directions` 와 같다 |
| `relations` | `verify` | `L-짝` | 7절에서 같은 연결(두 개념과 두 연결 속성)을 잇는 관계(짝 관계) | 정방향 관계와 역방향 관계가 하나씩까지이고 둘의 출발·도착 자리와 관계유형이 같다. 출발과 도착을 맞바꿔 같은 연결을 잇는 관계도 같은 연결로 센다. `_check_pairs` 와 같다 |
| `relations` | `verify` | `L-이름` | 7절 관계 이름 | 글자까지 겹치는 이름이 없다. 방향이 `UNIDIRECTIONAL` 이면 공백을 뺀 이름이 `<출발 개념>_`, `REVERSE_DIRECTIONAL` 이면 `<도착 개념>_` 으로 시작하고 뒤에 글자가 있다. 방향 근거가 12절과 맞는 사람 표기인 관계와 방향이 두 값 밖인 관계는 이름 틀을 보지 않는다 |
| `relations` | `verify` | `L-연결속성` | 7절 연결 속성 칸, 연결 속성의 6.4절 행 | `_check_link_props` 와 `P-속성제약` 의 연결 속성 부분이다 |
| `relations` | `verify` | `L-홉수` | 5.1절 홉 수 상한·상한 처리 | `_check_hops` 와 같다 |
| `relations` | `verify` | `L-연결근거` | 7절 연결 키의 근거 | `check_join_sources` 와 같다 |
| `relations` | `verify` | `L-원천기록` | 6.5절 관계·연결 키 행, 6.5절 No. | `_check_record` 가운데 관계·연결 키 행을 보는 부분과 같다. No.가 표 차례대로 1부터 빈 번호 없이 이어진다 |
| `review` | `verify` | `W-건수` | 2절 건수 행 | 센 수와 같다 |
| `review` | `verify` | `W-CQ확인값` | 4절 CQ 확인 값 묶음 | 쓰지 않고 다시 계산해 묶음과 견준다. 묶음이 없으면 견주지 않는다 |
| `review` | `verify` | `W-출구` | 2절 설계안 확인, 12절 설계안 확인 행과 일괄 승인 행, 9.3절 행마다 `가이드:` 요청, 확인할 문제가 있는 사람 관계마다 `사람 관계:` 승인 행 | ⑦ 정의 문서 쓰기 앞 단계 끝 검사와 같은 판정이다. `입력-사본/` 은 지우지 않는다 |
| `describe` | `verify` | `D-정의문서` | 정의 문서 | 파일이 있고 `check_design_doc.py --skill-made` 를 `--stats` 없이 돌린 종료 코드가 0이다 |
| `describe` | `verify` | `D-대조` | 설계 리포트와 정의 문서의 이름, PK, Title, 방향, `[제약]` | 다른 곳이 0건이다. '검증 뒤'와 검증 리포트는 요구하지 않는다 |
| `describe` | `verify` | `D-관계문장` | 정의 문서 관계 설명의 첫 문장 | 7절에서 공백을 뺀 이름이 같은 행의 관계유형·방향으로 고른 틀 표지(관계 설정 가이드 3.2 표) 가운데 하나가 첫 문장(첫 마침 부호까지)에 있다. 빈칸 차이는 무시한다. 같은 관계유형의 다른 방향 표지가 낱말 끝까지 나온 글자 구간 안에 든 표지는 세지 않고, 걸린 까닭에 그 사실을 적는다. 다른 방향 표지 바로 뒤 글자가 낱말을 이루는 글자면(「구현한 다른 물품」처럼) 그 구간으로 보지 않는다. 7절에 없는 관계, 관계유형이 쓰는 유형 밖이거나 방향이 두 값 밖인 관계, 12절에 `관계유형:<관계 이름>` 「직접 입력」 답 행이 있는 관계는 보지 않는다. 표지는 형식만 본다 |
| `describe` | `verify` | `D-채움` | 6.1절 대표 표시 속성, 10절 | '정의 문서 작성 뒤 기재'가 남지 않았다 |
| `verify` | `verify` | `X-검증뒤` | 검증 분석 앞 단계 끝 검사 전체 | 검증 분석 앞 단계 끝 검사와 같은 판정이다 |
| `verify` | `verify` | `X-분석` | 검증 분석 결과 다시 계산하기 | `analyze_findings.py` 의 출력을 작업 폴더 밖 임시 폴더로 보내 판정만 받는다 |
<!-- 자동 생성 구역 끝(단계 끝 검사 목록) -->
