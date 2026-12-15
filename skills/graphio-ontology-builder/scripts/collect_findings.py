#!/usr/bin/env python3
"""검사 항목 No.1(정의 문서 검사)·No.2(서식 변환 검사)를 스크립트 셋으로 수행하고 결과를 검증 리포트 행으로 바꾼다.

정의 문서 검사기(check_design_doc.py)와 converter 스킬의 변환 스크립트·규격 검사기를 수행해
지적마다 규칙 번호, 외부 코드, 위치, 문제 설명, 발생 경로, 해결 방안, 참고 자료를 채운다.
위치는 definition_index.py 로 정의 문서의 줄에 되돌리고, 문제 설명은 이 파일의 변환표로 정한다.
해결 방안은 references/rule-catalog.md 3절 해결 방안 목록의 방안 번호이고, 참고 자료는 3절의 기본값이다.

    python3 collect_findings.py <온톨로지-정의.md> --converter <converter 스킬 폴더>
    python3 collect_findings.py <온톨로지-정의.md> --spec-skipped     # converter 스킬이 없을 때
    ... [--cq <CQ 문서> ...] [--warn-mark ※] [--alias-mark <별칭 표지>] [--json]

검증 리포트 4.1 표의 No.1·No.2 행, 4.1 표 아래 자동 채움 주석, 4.2 지적 목록 표와 그 아래
수집 조건 주석을 낸다. 붙일 내용은 [ ] 머리말 아래에 있고 머리말 줄은 붙이지 않는다.
스크립트 지적이 없으면 4.2 표 대신 '해당 없음' 한 줄을 낸다.

--json 이면 검증 분석 스크립트가 읽는 형식으로 낸다. 검증 분석 스크립트는 collect() 를 모듈로 불러도 같은 dict 를 받는다.

    검사 결과      4.1 표의 No.1·No.2 행 [{No., 검사 항목, 검사 대상, 결과, 지적 내용}]. 정의 문서 설명 줄 어디에도 별칭
                   표지가 없으면 No.1 지적 내용 끝에 별칭 표지를 찾지 못해 DOC-21·22 를 검사하지 못했다는 문장(NO_ALIAS)을 붙인다
    자동 채움 주석  4.1 표 아래 '※ No.2 자동 채움:' 줄 목록. 변환이 실패하면 비어 있다
    지적 목록      4.2 행 [{No., 규칙, 외부 코드, 위치, 문제 설명, 발생 경로, 해결 방안, 참고 자료, 줄}].
                   값은 세로줄을 막지 않은 원문이고, 줄은 위치에 적은 줄 번호다
    수집 조건      {줄, 정의 문서, CQ 문서, 경고 기호, 별칭 표지, 규격 검사, converter, 빌더}. 줄은 parse_condition() 으로
                   되푼다. CQ 문서는 --cq 로 준 파일의 바이트 해시이고 주지 않았으면 None(줄에는 'CQ 문서 없음')이다.
                   별칭 표지는 기본값([별칭])이면 None 이고 줄에도 적지 않는다. 기본값이 아닐 때만 줄에 칸이 생긴다
    범위 밖 절     떼어 낸 Meta Type·Object Mapping 절의 제목 목록. 그 절의 줄을 빈 줄로 바꾼 사본으로 수집한다
    통계           정의 문서 검사기의 통계('확인 필요 표기' 등)
    확인 필요 자리  DOC-10 '확인 필요' 표기 자리마다 지적 목록과 같은 칸의 행. 검증 리포트 4.2절에는 적지 않고
                   검증 분석 스크립트가 검증 분석 결과 4절에 자리마다 한 행으로 쓴다. 수는 통계 '확인 필요 표기'와 같다
    건수           정의 문서 검사 등급별 건수, 서식 변환 검사 결과와 나누기 뒤·겹침 처리 전 건수, 겹쳐서 DOC 행으로 적은 건수
멈추면 {"수집됨": false, "까닭": …, "스킬 판본 문제": …, "code": …, "message_ko": …, "model_hint": …} 를 낸다.
하위 스크립트가 실패해 멈추면 그 표준 오류 전문을 줄이지 않고 detail 「하위 스크립트 표준 오류」에 더 담는다(사람용 출력이면
표준 오류에 이어 낸다). 대화에는 내지 않는다(references/dialog-output.md 2장).

지적은 규칙 번호 차례(rule-catalog.md 2절 표 차례), 줄 번호, 발생 경로 차례로 둔다. 같은 입력이면
늘 같은 출력이다. 같은 결함을 두 검사가 함께 잡으면 rule-catalog.md 4절대로 DOC 행만 남긴다.

아래 경우에는 표 행을 내지 않고 멈춘다(입력 쪽 멈춤은 종료 코드 2, 아래 MismatchError 로 가르는 스킬 판본 문제는 3).
규칙 목록 문서 확인에 걸림, 정의 문서를 읽지
못함, 하위 스크립트가 예외로 끝나거나 JSON 을 내지 못함, converter 폴더에 두 스크립트가 없음,
--converter 와 --spec-skipped 를 함께 주거나 둘 다 주지 않음, CQ 문서가 없거나 읽지 못함,
변환표에 없는 코드·메시지 형식, 색인과 변환 스크립트가 정의 문서를 다르게 읽음, 정의 문서 위치로
되돌릴 수 없는 경로.

멈춤 가운데 스킬 스크립트·규칙 목록 문서·converter 쪽에서 생긴 것은 MismatchError 로 가른다. 변환표에
없는 코드·메시지 형식, 색인과 변환 스크립트가 정의 문서를 다르게 읽음, 하위 스크립트 출력에 칸이 없음,
규격 검사기가 짚은 대상을 되돌리지 못함, 규칙 목록 문서 확인에 걸림, 하위 스크립트가 예외로 끝나거나
JSON 을 내지 못함이 그렇다. 입력이나 옵션으로 풀리지 않으므로 스크립트를 고치지 말고 사용자에게 알린다.

종료 코드: 0 수집함(지적이 있어도 0), 2 입력 쪽 멈춤, 3 스킬 쪽 실패(예상 밖 예외, 스킬 판본 문제), 4 출력 쓰기 실패.
"""
import argparse
import ast
import collections
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

import definition_index as di
import rule_catalog as rc

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "check_design_doc.py")
# 빌더 판본 해시를 만드는 파일. 수집 결과를 바꾸는 파일만 둔다.
BUILDER_FILES = (os.path.abspath(__file__), CHECKER, os.path.join(HERE, "definition_index.py"),
                 os.path.join(HERE, "rule_catalog.py"), rc.DEFAULT_PATH)
CONVERTER_FILES = ("build_graphio_json.py", "validate_graphio_json.py")
TIMEOUT = 300       # 하위 스크립트 하나에 주는 시간(초)
MARK = "⚠"          # 정의 문서 검사기의 기본 경고 기호
ALIAS_MARK = "[별칭]"  # 정의 문서 검사기의 기본 별칭 표지(DOC-21·22). 기본값이면 수집 조건 줄에 적지 않아 지난 줄과 같다
# 받은 스타일 가이드에 별칭 표지가 없으면 DOC-21·22 가 아무것도 찾지 못하므로 검사하지 못한 것을 No.1 지적 내용에 밝힌다
NO_ALIAS = "별칭 표지('%s')를 찾지 못해 DOC-21·22를 검사하지 못했다."
NONE = "해당 없음"
NO_CQ = "없음"              # 수집 조건 줄의 'CQ 문서 없음'. --cq 없이 수집했다(이 스킬 흐름 밖에서 불렀거나 CQ를 파일로만 받기 전의 옛 폴더)
COLUMNS = ("No.", "규칙", "외부 코드", "위치", "문제 설명", "발생 경로", "해결 방안", "참고 자료")
DEFERRED = "deferred"       # 규격 검사기의 보류 단계. 요소마다 SPC-03 행으로 적고 4.1 No.2 결과에 보류 건수도 센다
SPEC_RULE = {"error": "SPC-01", "warning": "SPC-02", DEFERRED: "SPC-03"}
# DOC-10('확인 필요' 표기) 자리의 문제 설명. 검증 분석 결과 4절에 자리마다 한 행으로 오르고 검증 리포트 4.2절에는 적지 않는다
PENDING_TEXT = "'확인 필요' 표기가 남아 있다. 모르는 값을 지어내지 않고 비워 둔 자리라 고칠 항목이 아니다."

# ── 변환표 ───────────────────────────────────────────────────────────────────
# 하위 스크립트의 지적을 리포트 문체의 문제 설명과 해결 방안 번호로 바꾼다. 뜻은 rule-catalog.md 3절 해결 방안 목록과
# 맞춘다. 메시지에 든 이름·건수는 위치와 발생 경로로 옮기고 문구에는 넣지 않는다. 같은 규칙·같은 조치인
# 지적이 검증 분석 결과에서 한 묶음이 되도록 문제 설명에 요소 이름을 적지 않는다.
# 메시지 형식은 converter 스크립트의 % 서식 문자열 그대로다. 지적한 내용은 발생 경로 끝 괄호에 붙는 말이고
# (rule-catalog.md 3절 CNV-01 발생 경로 표기의 '변환 스크립트가 지적한 내용'), {0}·{1} 은 서식의 값 자리 차례,
# {title} 은 변환 스크립트가 지적한 ### 제목이다.
# converter 가 코드나 메시지를 바꾸면 여기서 찾지 못해 수집이 멈춘다. 그때 이 표를 함께 고친다.
# 해결 방안 번호는 검증 리포트 4.2절 해결 방안 칸에 적는 글자 그대로이고 여럿이면 ', ' 로 잇는다.

# 정의 문서 검사기. (규칙, 경우) → (문제 설명, 해결 방안 번호)
DOC_TEXT = {
    ("DOC-01", ""): ("개념 설명에서 떨어진 줄이 있다. 변환 스크립트가 오류 없이 이 줄을 정의 파일에 옮기지 않아 설명 내용이 누락된다.",
                     "1"),
    ("DOC-02", ""): ("조사 괄호가 남아 있다. 읽히지 않는 문장이 설명으로 반입되어 검색에 쓰인다.", "1"),
    ("DOC-03", ""): ("표 행의 칸 수가 머리글과 다르다. 설명 안의 세로줄이 칸을 나눠 값이 다른 칸으로 밀린다.", "1"),
    ("DOC-04", "0건"): ("대표 표시 속성이 없다. 개체를 화면에 보일 값이 정해지지 않아 반입할 수 없다.", "1"),
    ("DOC-04", "2건 이상"): ("대표 표시 속성이 2건 이상이다. 개념마다 1건만 허용되어 반입할 수 없다.", "1"),
    ("DOC-05", ""): ("개념 설명 줄이 없다. 설명이 검색에 쓰이므로 질의가 이 개념을 찾지 못할 수 있다.", "1"),
    ("DOC-05", "읽히지 않는 설명"): (
        "개념 설명 줄이 변환할 때 읽히지 않는다(첫 표나 소제목 뒤에 있거나 '- desc:' 형식이다). 변환된 개념에 설명이 "
        "없어 질의가 이 개념을 찾지 못할 수 있다.", "2"),
    ("DOC-06", ""): ("헷갈리지 말라는 경고문이 상대 개념에만 있다. 반대 방향 질의에서 개념을 잘못 고를 수 있다.", "1, 2"),
    ("DOC-07", ""): ("경고 기호는 있으나 가리키는 상대 개념을 알 수 없다. 헷갈리는 상대가 검색에 전달되지 않을 수 있다.", "1"),
    ("DOC-11", "둘째 표"): (
        "블록 안의 둘째 표다. 변환 스크립트가 블록마다 첫 표만 읽어(Link Type은 첫 절의 첫 표만) 이 표의 내용이 "
        "오류 없이 정의 파일에서 누락된다.", "1"),
    ("DOC-11", "소제목 뒤 표"): (
        "블록 제목과 첫 표 사이에 소제목이 있다. 변환 스크립트가 소제목에서 표 읽기를 멈춰 이 블록의 표 내용이 "
        "모두 누락된다.", "2"),
    ("DOC-18", "[SQL] 줄"): ("이 스킬 범위 밖 표기가 남아 있다([SQL] 줄). 지우지 않고 알린다.", "1"),
    ("DOC-18", "원천 괄호"): ("이 스킬 범위 밖 표기가 남아 있다(원천 괄호). 지우지 않고 알린다.", "1"),
    # DOC-19 는 Info 라 해결 방안이 '해당 없음'이다. 짝이 되는 관계는 이름이 달라 문제 설명에 적지 않고 같은 문제 설명의 행끼리 본다
    ("DOC-19", ""): ("같은 두 개념을 같은 연결 속성으로 잇고(출발·도착을 맞바꾼 관계 포함) 이름만 다른 관계가 있다. 같은 연결을 두 이름으로 둔 것일 수 있다.", NONE),
    # DOC-20 의 경우는 대표 표시 속성으로 잇는 쪽이다. 문제 설명에 어느 쪽인지 적는다(rule-catalog.md 3절)
    ("DOC-20", "출발 쪽"): (
        "출발 쪽 연결 속성이 대표 표시 속성이고 식별 속성이 아니다. 이름이 바뀌거나 겹치면 관계가 다른 개체로 이어지거나 "
        "끊겨 질의 결과가 틀릴 수 있다.", "1, 2"),
    ("DOC-20", "도착 쪽"): (
        "도착 쪽 연결 속성이 대표 표시 속성이고 식별 속성이 아니다. 이름이 바뀌거나 겹치면 관계가 다른 개체로 이어지거나 "
        "끊겨 질의 결과가 틀릴 수 있다.", "1, 2"),
    ("DOC-20", "양쪽"): (
        "양쪽 연결 속성이 모두 대표 표시 속성이고 식별 속성이 아니다. 이름이 바뀌거나 겹치면 관계가 다른 개체로 이어지거나 "
        "끊겨 질의 결과가 틀릴 수 있다.", "1, 2"),
    # DOC-21·22 는 위치가 두 개념 가운데 한쪽만 가리키므로 겹친 낱말과 상대 개념을 문제 설명에 채운다(rule-catalog.md 3절).
    # {낱말}·{상대 개념} 은 정의 문서 검사기 출력의 같은 이름 칸이다
    ("DOC-21", ""): (
        "두 개념의 별칭에 같은 낱말이 있거나 별칭이 다른 개념 이름과 같다(낱말 '{낱말}', 상대 개념 '{상대 개념}'). "
        "겹친 낱말로 질의하면 두 개념이 함께 후보가 되어 라우팅이 틀릴 수 있다.", "1, 2, 3"),
    ("DOC-22", ""): (
        "서로를 가리키는 경고문으로 가른 두 개념의 별칭이 겹친다(낱말 '{낱말}', 상대 개념 '{상대 개념}'). "
        "경고문이 있어도 겹친 낱말로 질의하면 두 개념이 함께 후보가 되어 라우팅이 틀릴 가능성이 남는다.", NONE),
    # DOC-23 도 위치가 두 개념 가운데 한쪽만 가리키므로 같은 식별 속성 이름({낱말})과 상대 개념을 문제 설명에 채운다. Info 라 해결 방안이
    # '해당 없음'이다
    ("DOC-23", ""): (
        "두 개념이 이름이 같은 식별 속성을 가졌는데 두 개념을 잇는 관계가 없다(식별 속성 '{낱말}', 상대 개념 '{상대 개념}'). "
        "같은 식별 값으로 두 개념의 개체를 맞출 수 있으나 그 일이 관계로 드러나지 않는다.", NONE),
}

# 변환 스크립트 오류. 메시지 형식 → (문제 설명, 해결 방안 번호, 지적한 내용). 문제 설명이 None 이면 멈춘다.
CONVERT_TEXT = {
    "%s 칸의 값 %r 을 참·거짓으로 읽을 수 없다.": (
        "참·거짓 칸의 값을 읽을 수 없어 변환이 실패했다.", "1", "{0} 칸 값 {1}"),
    "%s 칸의 값 %r 이 영문 O 인지 숫자 0 인지 가릴 수 없다.": (
        "참·거짓 칸의 값이 영문 O인지 숫자 0인지 가릴 수 없어 변환이 실패했다.", "1", "{0} 칸 값 {1}"),
    # '문서 전체' 를 짚는다. 개념이 없는 문서라 정의 문서 검사기가 먼저 멈추므로 나오면 멈춘다
    "'## Object Type' 절이 없다. 서식이 아닌 문서로 보인다.": (None, None, None),
    "Object Type 이름 %r 이 규격 형식을 어긴다.": (
        "개념 이름이 규격 형식을 어겨 변환이 실패했다. 영문·한글로 시작하고 영문·숫자·한글·밑줄만 50자까지 쓸 수 있다.",
        "1", "이름 {0}"),
    "색 %r 이 #RRGGBB 형식이 아니다.": ("화면 색이 #RRGGBB 형식이 아니어서 변환이 실패했다.", "1", "색 {0}"),
    "속성 표가 없다. 규격이 속성을 1건 이상 요구한다.": (
        "속성 표가 없어 변환이 실패했다. 규격이 속성을 1건 이상 요구한다.", "1", "속성 표 없음"),
    "속성 표에 '속성' 또는 '데이터 타입' 머리글이 없다.": (
        "속성 표에 '속성' 또는 '데이터 타입' 머리글이 없어 변환이 실패했다.", "1", "머리글 없음"),
    "속성 이름이 비어 있다.": ("속성 이름 칸이 비어 있어 변환이 실패했다.", "1", "속성 이름 빈칸"),
    "%s 의 데이터 타입 %r 이 7종에 없다.": ("데이터 타입이 7종에 없어 변환이 실패했다.", "1", "데이터 타입 {1}"),
    "%s 칸이 비어 있어 이 관계를 만들 수 없다.": (
        "관계 행에 빈 칸이 있어 변환이 실패했다. 규격이 관계 이름, 양끝 개념과 연결 속성, 방향을 요구한다.", "1", "빈 칸 {0}"),
    "방향 %r 을 3종 중 하나로 읽을 수 없다.": ("관계 방향을 3종 가운데 하나로 읽을 수 없어 변환이 실패했다.", "1", "방향 {0}"),
    "종류 %r 이 3종에 없다.": (
        "데이터 구조 종류가 3종(CUSTOM·PARSING·DOC_TYPE)에 없어 변환이 실패했다.", "1", "종류 {0}"),
    "컬럼 이름이 비어 있다.": ("컬럼 이름 칸이 비어 있어 변환이 실패했다.", "1", "컬럼 이름 빈칸"),
    "제목이 'Object Type 이름 ← Meta Type 이름' 형식이 아니다.": (
        "매핑 제목이 '개념 이름 ← 데이터 구조 이름' 형식이 아니어서 변환이 실패했다.", "1", "제목 {title}"),
    "속성 매핑 표가 없어 이 연결을 만들 수 없다.": (
        "속성 매핑 표가 없어 변환이 실패했다. 규격이 속성 매핑을 1건 이상 요구한다.", "1", "속성 매핑 표 없음"),
    "속성 매핑 표에 'Object Type 속성' 또는 'Meta Type 컬럼' 머리글이 없어 이 연결을 만들 수 없다.": (
        "속성 매핑 표에 'Object Type 속성' 또는 'Meta Type 컬럼' 머리글이 없어 변환이 실패했다.", "1", "머리글 없음"),
    "속성 매핑의 한쪽이 비어 있다.": ("속성 매핑 행의 한쪽 칸이 비어 있어 변환이 실패했다.", "1", "한쪽 칸 빈칸"),
}

# 소제목 뒤 표(DOC-11) 때문에 개념·매핑 블록에서 나는 변환 오류. 같은 블록의 DOC-11 행에 합친다(rule-catalog.md 4절)
NO_TABLE = ("속성 표가 없다. 규격이 속성을 1건 이상 요구한다.", "속성 매핑 표가 없어 이 연결을 만들 수 없다.")

# 변환 스크립트 자동 채움. 메시지 형식 → (설명, 지적한 내용). 4.1 표 아래 '※ No.2 자동 채움' 주석이 된다.
FILLED_TEXT = {
    "문서에 색이 없어 규격 필수값을 채웠다 (%s). 뜻은 없고 다른 색과 겹치지 않는다.": (
        "문서에 색이 없어 규격 필수값인 화면 색을 채웠다. 색에는 뜻이 없고 다른 색과 겹치지 않는다", "`{0}`"),
}

# 규격 검사기. (등급, 코드, 메시지 형식) → (문제 설명, 해결 방안 번호, 지적한 내용). 코드가 '-' 면 코드 없는 지적이다.
# 경고(SPC-02)는 의도한 것일 수 있는 지적만 방안 2(확인 결과를 검증 리포트에 적음)를 함께 둔다.
SPEC_TEXT = {
    # 정의 파일의 형식. 변환 스크립트가 만든 파일에서는 나오지 않는다
    ("error", "GOS50001", "최상위가 객체가 아니다."): ("정의 파일의 최상위가 객체가 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "허용되지 않는 최상위 키다. 이 키가 있으면 반입 자체가 거부된다."): (
        "정의 파일에 허용되지 않는 최상위 키가 있다. 반입 자체가 거부된다.", "1", None),
    ("error", "GOS50001", "필수 배열이 없거나 배열이 아니다."): (
        "정의 파일에 필수 배열이 없거나 배열이 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "배열이 아니다."): ("배열이어야 하는 값이 배열이 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "Object Type 항목이 객체가 아니다."): ("개념 항목이 객체가 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "속성 항목이 객체가 아니다."): ("속성 항목이 객체가 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "Link Type 항목이 객체가 아니다."): ("관계 항목이 객체가 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "Meta Type 항목이 객체가 아니다."): ("데이터 구조 항목이 객체가 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "컬럼 항목이 객체가 아니다."): ("컬럼 항목이 객체가 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "Object Mapping 항목이 객체가 아니다."): ("매핑 항목이 객체가 아니다. 반입할 수 없다.", "1", None),
    ("error", "GOS50001", "속성 매핑 항목이 객체가 아니다."): ("속성 매핑 항목이 객체가 아니다. 반입할 수 없다.", "1", None),
    ("warning", "GOS61337", "내부 마커 키다. 반입 과정에서 제거된다."): (
        "정의 파일에 내부 표시용 키가 있다. 반입 과정에서 제거된다.", "1", None),
    ("error", "GOS61203", "objectTypes 와 linkTypes 가 모두 0건이다. 반입은 되지만 적용이 거부된다."): (
        "개념과 관계가 모두 0건이다. 반입은 되나 적용이 거부된다.", "1", None),
    ("warning", "-", "시스템 값이다. 파일에 넣어도 반입 과정에서 제거된다."): (
        "시스템이 정하는 키가 들어 있다. 반입 과정에서 제거된다.", "1", None),
    ("warning", "-", "반입이 읽어 주는 별칭이지만 규격 키가 아니다."): (
        "규격 키가 아닌 별칭 키를 쓴다. 반입은 읽어 주나 규격과 다르다.", "1", None),
    # 개념과 속성
    ("error", "GOS61002", "이름이 없다."): ("개념 이름이 없다. 반입할 수 없다.", "1", None),
    ("error", "GOS61002", "이름 형식 위반: %r. 영문·한글로 시작하고 영문·숫자·한글·밑줄만, 50자까지."): (
        "개념 이름이 규격 형식을 어긴다. 영문·한글로 시작하고 영문·숫자·한글·밑줄만 50자까지 쓸 수 있다.", "1", None),
    ("error", "GOS61003", "설명이 %d자다. 5000자를 넘을 수 없다."): (
        "개념 설명이 5000자를 넘는다. 반입할 수 없다.", "1", "설명 {0}자"),
    ("error", "GOS61004", "화면 색상이 없다."): ("화면 색이 없다. 반입할 수 없다.", "1", None),
    ("warning", "-", "색상이 #RRGGBB 형식이 아니다: %r"): ("화면 색이 #RRGGBB 형식이 아니다.", "1", "색 {0}"),
    ("error", "GOS61005", "속성이 0건이다. 1건 이상 있어야 한다."): (
        "속성이 0건이다. 개념마다 속성이 1건 이상 있어야 한다.", "1", None),
    ("error", "-", "속성 이름이 없다."): ("속성 이름이 없다. 반입할 수 없다.", "1", None),
    ("error", "-", "데이터 타입이 %r 이다. 7종 중 하나여야 한다."): (
        "속성의 데이터 타입이 7종에 없다. 반입할 수 없다.", "1", "데이터 타입 {0}"),
    ("error", "-", "표시 순서가 %r 이다. 1 이상의 정수여야 한다."): (
        "속성의 표시 순서가 1 이상의 정수가 아니다. 반입할 수 없다.", "1", "표시 순서 {0}"),
    ("warning", "-", "설명이 %d자다. 저장 한계인 5000자를 넘는다."): (
        "설명이 저장 한계인 5000자를 넘는다. 넘는 부분이 저장되지 않을 수 있다.", "1", "설명 {0}자"),
    ("error", "GOS61010", "속성 이름이 %d번 나온다. 한 Object Type 안에서 유일해야 한다."): (
        "같은 이름의 속성이 둘 이상 있다. 속성 이름은 개념 안에서 유일해야 한다.", "1", "같은 이름 {0}건"),
    ("error", "-", "표시 순서가 겹친다: %s. 저장 단계의 유일 제약을 어긴다."): (
        "속성의 표시 순서가 겹친다. 저장 단계에서 거부된다.", "1", "표시 순서 {0}"),
    ("warning", "-", "표시 순서가 1부터 연속이 아니다: %s"): ("속성의 표시 순서가 1부터 연속이 아니다.", "1", "표시 순서 {0}"),
    ("error", "GOS61006", "대표 표시 속성(isTitleKey)이 없다. 정확히 1개 있어야 한다."): (
        "대표 표시 속성이 없다. 개념마다 1건이 있어야 한다.", "1", None),
    ("error", "GOS61007", "대표 표시 속성이 %d개다(%s). 정확히 1개여야 한다."): (
        "대표 표시 속성이 2건 이상이다. 개념마다 1건만 허용된다.", "1", "대표 표시 속성 {0}건: {1}"),
    ("error", "GOS61008", "식별 속성(isPrimaryKey)이 %d개다(%s). 1개까지만 쓸 수 있다."): (
        "식별 속성이 2건 이상이다. 개념마다 1건까지만 쓸 수 있다.", "1", "식별 속성 {0}건: {1}"),
    ("error", "GOS61011", "Object Type 이름이 %d번 나온다. 파일 안에서 유일해야 한다."): (
        "같은 이름의 개념이 둘 이상 있다. 개념 이름은 정의 문서 안에서 유일해야 한다.", "1", "같은 이름 {0}건"),
    # 관계
    ("error", "GOS61102", "관계 이름이 없다."): ("관계 이름이 없다. 반입할 수 없다.", "1", None),
    ("warning", "-", "연결 속성의 데이터 타입이 다르다(%s.%s=%s, %s.%s=%s). 값이 맞지 않아 관계가 비어 있을 수 있다."): (
        "양쪽 연결 속성의 데이터 타입이 다르다. 값이 맞지 않아 관계가 비어 있을 수 있다.", "1, 2",
        "{0}.{1} {2}, {3}.{4} {5}"),
    ("error", "GOS61103", "관계 방향이 없다."): ("관계 방향이 없다. 반입할 수 없다.", "1", None),
    ("error", "GOS61103", "관계 방향이 %r 이다."): ("관계 방향이 규격의 3종에 없다. 반입할 수 없다.", "1", "방향 {0}"),
    ("error", "GOS61107", "%s Object Type 이 비어 있다."): (
        "관계의 양끝 개념 가운데 한쪽이 비어 있다. 관계를 풀 수 없다.", "1", "{0} 쪽"),
    ("error", "GOS61107", "%r 은 이 파일의 objectTypes 에 없다. 관계는 파일 안의 Object Type 으로만 풀린다."): (
        "관계의 양끝 개념 가운데 정의 문서에 없는 개념이 있다. 관계를 풀 수 없다.", "1", "개념 {0}"),
    ("error", "GOS61106", "자기 참조 관계다(%s → %s). 규격이 막는다."): (
        "출발과 도착이 같은 개념인 자기 참조 관계다. 규격이 막는다.", "1", None),
    ("error", "GOS61108", "%s 쪽 연결 속성이 없다. 관계 이름만으로는 링크가 성립하지 않는다."): (
        "관계의 연결 속성이 없다. 관계 이름만으로는 링크가 성립하지 않는다.", "1", "{0} 쪽"),
    ("error", "GOS61110", "%s 쪽 연결 속성이 없다. 관계 이름만으로는 링크가 성립하지 않는다."): (
        "관계의 연결 속성이 없다. 관계 이름만으로는 링크가 성립하지 않는다.", "1", "{0} 쪽"),
    ("error", "GOS61109", "%r 은 %s 의 속성이 아니다."): (
        "연결 속성이 양끝 개념의 속성에 없다. 관계가 이어지지 않는다.", "1", "연결 속성 {0}"),
    ("error", "GOS61111", "%r 은 %s 의 속성이 아니다."): (
        "연결 속성이 양끝 개념의 속성에 없다. 관계가 이어지지 않는다.", "1", "연결 속성 {0}"),
    ("warning", "-", "%s 에 식별 속성이 없어 %r 값이 유일한지 알 수 없다. 값이 반복되면 관계가 의도한 한 건을 넘어 퍼진다."): (
        "도착 개념에 식별 속성이 없어 연결 값이 유일한지 알 수 없다. 값이 반복되면 관계가 의도보다 넓게 이어진다.", "1, 2",
        "연결 속성 {1}"),
    ("warning", "-", "%r 은 %s 의 식별 속성(%s)이 아니다. 값이 반복되면 관계가 의도한 한 건을 넘어 퍼진다."): (
        "도착 쪽 연결 속성이 식별 속성이 아니다. 값이 반복되면 관계가 의도보다 넓게 이어진다.", "1, 2",
        "연결 속성 {0}, 식별 속성 '{2}'"),
    ("error", "GOS61105", "이름·양끝·연결 속성·방향이 모두 같은 Link Type 이 %d건이다."): (
        "이름·양끝·연결 속성·방향이 모두 같은 관계가 둘 이상 있다.", "1", "같은 관계 {0}건"),
    ("warning", "GOS61330", "같은 이름으로 양끝이 다른 관계가 %d건이다. 허용되지만 화면에서 구분되지 않는다."): (
        "같은 이름으로 양끝이 다른 관계가 있다. 허용되나 화면에서 구분되지 않는다.", "1, 2",
        None),     # 건수는 양끝 조합 수라 행 수와 달라 적지 않는다
    # 데이터 구조와 컬럼
    ("error", "-", "Meta Type 이름이 없다."): ("데이터 구조 이름이 없다. 반입할 수 없다.", "1", None),
    ("error", "-", "종류가 %r 이다."): (
        "데이터 구조 종류가 3종(CUSTOM·PARSING·DOC_TYPE)에 없다. 반입할 수 없다.", "1", "종류 {0}"),
    ("error", "-", "컬럼 이름이 없다."): ("컬럼 이름이 없다. 반입할 수 없다.", "1", None),
    ("error", "-", "데이터 타입이 %r 이다."): ("컬럼의 데이터 타입이 7종에 없다. 반입할 수 없다.", "1", "데이터 타입 {0}"),
    ("warning", "-", "설명이 %d자다. Meta Type 컬럼 설명은 1000자까지다."): (
        "컬럼 설명이 1000자를 넘는다. 넘는 부분이 저장되지 않을 수 있다.", "1", "설명 {0}자"),
    ("error", "-", "컬럼 이름이 %d번 나온다."): (
        "같은 이름의 컬럼이 둘 이상 있다. 컬럼 이름은 데이터 구조 안에서 유일해야 한다.", "1", "같은 이름 {0}건"),
    ("error", "GOS61018", "Meta Type 이름이 %d번 나온다. 파일 안에서 유일해야 한다."): (
        "같은 이름의 데이터 구조가 둘 이상 있다. 데이터 구조 이름은 정의 문서 안에서 유일해야 한다.", "1", "같은 이름 {0}건"),
    # 매핑
    ("warning", "GOS61337", "연결할 Object Type 이름이 없다. 반입 과정에서 이 항목은 제거된다."): (
        "매핑할 개념 이름이 없다. 반입 과정에서 이 매핑이 제거된다.", "1", None),
    ("warning", "GOS61337", "%r 은 이 파일의 objectTypes 에 없다. 반입 과정에서 이 항목은 제거된다."): (
        "매핑한 개념이 정의 문서에 없다. 반입 과정에서 이 매핑이 제거된다.", "1", None),
    ("error", "-", "연결할 Meta Type 이름이 없다."): ("매핑할 데이터 구조 이름이 없다. 반입할 수 없다.", "1", None),
    ("error", "-", "%r 이 metaTypes 블록에 없다. 파일 안에서 대조할 수 없다."): (
        "매핑한 데이터 구조가 Meta Type 절에 없다. 컬럼을 대조할 수 없다.", "1", None),
    ("error", "GOS61016", "속성 매핑이 0건이다. 반입은 되지만 적용이 막힌다."): (
        "속성 매핑이 0건이다. 반입은 되나 적용이 막힌다.", "1", None),
    ("error", "-", "Object Type 속성 이름이 없다."): ("속성 매핑 행의 개념 속성 이름이 없다. 반입할 수 없다.", "1", None),
    ("error", "GOS61022", "%r 은 %s 의 속성이 아니다."): ("매핑한 속성이 개념의 속성에 없다. 반입할 수 없다.", "1", None),
    ("error", "-", "Meta Type 컬럼 이름이 없다."): ("속성 매핑 행의 컬럼 이름이 없다. 반입할 수 없다.", "1", None),
    ("error", "GOS61015", "%r 은 %s 의 컬럼이 아니다."): (
        "매핑한 컬럼이 데이터 구조의 컬럼에 없다. 반입할 수 없다.", "1", "컬럼 {0}"),
    ("warning", "-", "타입이 다르다(%s.%s=%s, %s.%s=%s)."): (
        "속성과 매핑한 컬럼의 데이터 타입이 다르다.", "1, 2", "{0}.{1} {2}, {3}.{4} {5}"),
    ("error", "GOS61020", "%r 이 %d번 연결됐다. 한 Object Mapping 안에서 유일해야 한다."): (
        "한 매핑 안에서 같은 속성을 둘 이상 매핑한다. 속성은 매핑마다 한 번만 쓸 수 있다.", "1", "같은 속성 {1}건"),
    ("error", "GOS61019", "같은 (Object Type, Meta Type) 쌍이 %d건이다."): (
        "같은 개념과 데이터 구조를 잇는 매핑이 둘 이상 있다.", "1", "같은 매핑 {0}건"),
    ("warning", "GOS61337", "objectMapping 에서 참조되지 않는다. 반입 과정에서 제거된다."): (
        "어느 매핑도 쓰지 않는 데이터 구조다. 반입 과정에서 제거된다.", "1", None),
    # 보류. SPC-03(Info) 행으로 적고 4.1 No.2 결과에 보류 건수도 센다(이 스킬 범위 밖이라 조치 대상 외 항목)
    ("deferred", "GOS61017", "데이터 연결이 없는 Object Type %d건: %s"): (
        "데이터가 연결되지 않은 개념이다. 적용하려면 대상 환경에서 데이터 구조를 연결해야 한다.", NONE, None),
    ("deferred", "GOS61014", "이 Meta Type 은 반입으로 만들어지지 않는다. 같은 이름·같은 컬럼 이름으로 대상 환경에 먼저 있어야 한다."): (
        "반입으로 만들어지지 않는 데이터 구조다. 같은 이름·같은 컬럼 이름으로 대상 환경에 먼저 있어야 한다.", NONE, None),
}
# DOC-20 이 도착 쪽을 지적한 관계에서 내지 않는 SPC-02 코드 없는 경고 두 가지(rule-catalog.md 4절). 위 표의 키를 그대로 적어
# converter 메시지가 바뀌어 표를 고치면 여기서 KeyError 로 드러난다. 행에는 메시지가 없어 문제 설명으로 가린다
TARGET_PK_TEXTS = frozenset(SPEC_TEXT[k][0] for k in (
    ("warning", "-", "%s 에 식별 속성이 없어 %r 값이 유일한지 알 수 없다. 값이 반복되면 관계가 의도한 한 건을 넘어 퍼진다."),
    ("warning", "-", "%r 은 %s 의 식별 속성(%s)이 아니다. 값이 반복되면 관계가 의도한 한 건을 넘어 퍼진다.")))
DOC20_TARGET = ("도착 쪽", "양쪽")     # 정의 문서 검사기 DOC-20 의 경우 가운데 도착 쪽 연결 속성을 지적한 값

# %r 로 적힌 값: 따옴표로 싼 문자열, 또는 None·숫자 같은 한 낱말
REPR = r"('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"|[^\s'\"]+)"
PARTS = {"%r": REPR, "%s": r"(.+?)", "%d": r"(-?\d+)"}


class CollectError(Exception):
    """수집하지 않고 멈출 까닭. 입력이나 옵션을 고치면 풀린다."""


class MismatchError(CollectError):
    """스킬 스크립트·규칙 목록 문서·converter 쪽 문제로 멈출 까닭. 입력이나 옵션으로 풀리지 않는다.

    stderr 는 실패한 하위 스크립트의 표준 오류 전문이다. 줄이지 않고 --json 의 detail 에 담는다(대화 출력 규칙 2장).
    """

    def __init__(self, message, stderr=""):
        super().__init__(message)
        self.stderr = stderr


# MismatchError 로 멈췄을 때 할 일. 수집·검증 분석 스크립트가 함께 쓴다.
MISMATCH_HINT = "스킬 스크립트·규칙 목록 문서·converter 쪽 문제라 입력이나 옵션으로 풀리지 않는다. 스크립트를 고치지 말고 사용자에게 알린다"
# 멈춤 JSON 의 code. stop-catalog.md 1장 표의 코드 이름이다
STOP_CODE = {2: "COLLECT_INPUT", 3: "SKILL_VERSION_MISMATCH"}


def _compile(fmt):
    """% 서식 문자열을 메시지 전체와 대조하는 정규식과 값 자리의 종류로 바꾼다."""
    out, kinds, i = [], [], 0
    for m in re.finditer(r"%[rsd]", fmt):
        out.append(re.escape(fmt[i:m.start()]))
        out.append(PARTS[m.group(0)])
        kinds.append(m.group(0)[1])
        i = m.end()
    out.append(re.escape(fmt[i:]))
    return re.compile("".join(out)), kinds


def _index(table, key_of):
    out = {}
    for key, texts in table.items():
        fmt = key[-1] if isinstance(key, tuple) else key
        pat, kinds = _compile(fmt)
        out.setdefault(key_of(key), []).append((pat, kinds, texts))
    return out


_CONVERT = _index(CONVERT_TEXT, lambda k: None)
_FILLED = _index(FILLED_TEXT, lambda k: None)
_SPEC = _index(SPEC_TEXT, lambda k: k[:2])


def _show(value, kind):
    """메시지 속 값을 리포트에 적을 형식으로. %r 로 적힌 문자열은 작은따옴표로 감싼다."""
    if kind == "r" and value[:1] in ("'", '"'):
        try:
            return "'%s'" % ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return value
    return value


def lookup(table, key, message):
    """변환표에서 메시지 형식이 맞는 항목. (문구, 값 목록). 없으면 (None, None)."""
    for pat, kinds, texts in table.get(key, ()):
        m = pat.fullmatch(message or "")
        if m:
            return texts, [_show(v, k) for v, k in zip(m.groups(), kinds)]
    return None, None


# ── 표기 ─────────────────────────────────────────────────────────────────────

# 검증 리포트와 검증 분석 결과의 표는 이 세 함수로 쓰고 읽는다. 검증 분석 스크립트도 이것을 쓴다.

def esc(value):
    """표 칸에 넣을 값. 역슬래시와 세로줄을 막는다. split_row() 가 그대로 되돌린다.

    세로줄만 막으면 원문의 '\\|' 와 막은 세로줄이 같아져 되돌릴 수 없으므로 역슬래시부터 막는다.
    """
    return str(value).replace("\\", "\\\\").replace("|", "\\|")


def split_row(line):
    """리포트 표 한 줄을 칸으로 나눈다. 막은 역슬래시·세로줄은 풀어서 칸 안에 둔다. esc() 의 반대다."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    cells, cur, i, closed = [], "", 0, False
    while i < len(body):
        ch = body[i]
        if ch == "\\" and body[i + 1:i + 2] in ("\\", "|"):
            cur, i, closed = cur + body[i + 1], i + 2, False
            continue
        if ch == "|":
            cells.append(cur)
            cur, closed = "", True
        else:
            cur, closed = cur + ch, False
        i += 1
    if not closed:
        cells.append(cur)
    return [c.strip() for c in cells]


def numbered(prefix, numbers):
    """[1, 2, 3, 7] → 'prefix No.1~3, No.7'. 비었으면 None."""
    groups = []
    for n in sorted(set(numbers)):
        if groups and n == groups[-1][1] + 1:
            groups[-1][1] = n
        else:
            groups.append([n, n])
    if not groups:
        return None
    return prefix + ", ".join("No.%d" % a if a == b else "No.%d~%d" % (a, b) for a, b in groups)


def row_numbers(numbers):
    """[1, 2, 3, 7] → '4.2절 No.1~3, No.7'. 비었으면 None."""
    return numbered("4.2절 ", numbers)


def shown_path(path):
    """리포트에 적을 경로. 명령을 돌리는 폴더 아래면 그 폴더 기준 상대 경로로 적어 사용자 폴더 이름이 남지 않게 한다."""
    try:
        rel = os.path.relpath(os.path.abspath(path), os.getcwd())
    except ValueError:          # 다른 드라이브
        return path
    return path if rel == os.pardir or rel.startswith(os.pardir + os.sep) else rel


def file_hash(path):
    """파일 내용의 해시 앞 12자. 경로는 넣지 않는다."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:12]


def version_hash(paths):
    """여러 파일의 내용을 차례대로 묶은 판본 해시 앞 12자."""
    h = hashlib.sha256()
    for p in paths:
        with open(p, "rb") as f:
            h.update(hashlib.sha256(f.read()).hexdigest().encode("ascii"))
    return h.hexdigest()[:12]


def cq_hash(paths):
    """CQ 문서의 바이트 해시 앞 12자. 텍스트로 읽지 않으므로 CQ 문서 형식 때문에 멈추지 않는다.

    한 건이면 file_hash() 와 같다. 여러 건이면 파일마다의 해시를 정렬해 묶으므로 준 차례와 경로에 매이지 않는다.
    주지 않았으면 None. 없거나 읽지 못하면 CollectError.
    """
    hashes = []
    for p in paths:
        try:
            with open(p, "rb") as f:
                hashes.append(hashlib.sha256(f.read()).hexdigest())
        except FileNotFoundError:
            raise CollectError("CQ 문서가 없다: %s" % p)
        except OSError as e:
            raise CollectError("CQ 문서를 읽지 못했다: %s (%s)" % (p, e.strerror or e))
    if not hashes:
        return None
    if len(hashes) == 1:
        return hashes[0][:12]
    return hashlib.sha256("".join(sorted(hashes)).encode("ascii")).hexdigest()[:12]


CONDITION_MARK = "<!-- 수집 조건:"       # 4.2절 표 아래 수집 조건 주석의 시작. 해시가 들어 렌더링한 문서에 보이지 않게 둔다


def condition_line(cond):
    """수집 조건 한 줄. 4.2 표 아래 첫 주석이 된다. parse_condition() 이 되푼다.

    별칭 표지는 기본값과 다를 때만 경고 기호 칸 뒤에 적는다. 기본값이면 0.5.3 전의 줄과 글자가 같다.
    """
    spec = "수행(converter %s)" % cond["converter"] if cond["규격 검사"] == "수행" else "미수행"
    alias = cond.get("별칭 표지")
    mark = cond["경고 기호"] + (", 별칭 표지 %s" % alias if alias and alias != ALIAS_MARK else "")
    return ("%s 정의 문서 %s, CQ 문서 %s, 경고 기호 %s, 규격 검사 %s, 빌더 %s -->"
            % (CONDITION_MARK, cond["정의 문서"], cond["CQ 문서"] or NO_CQ, mark, spec, cond["빌더"]))


CONDITION_RE = re.compile(
    re.escape(CONDITION_MARK) +
    r" 정의 문서 (?P<doc>[0-9a-f]{12}), CQ 문서 (?P<cq>[0-9a-f]{12}|%s), 경고 기호 (?P<mark>.+?), "
    r"(?:별칭 표지 (?P<alias>.+?), )?"
    r"규격 검사 (?:수행\(converter (?P<conv>[0-9a-f]{12})\)|(?P<skip>미수행)), "
    r"빌더 (?P<builder>[0-9a-f]{12}) -->" % re.escape(NO_CQ))


def parse_condition(line):
    """수집 조건 줄을 칸별 값으로 푼다. condition_line() 의 반대. 형식이 다르면 None.

    'CQ 문서 없음' 이면 CQ 문서 값은 None 이다. 별칭 표지 칸이 없으면(기본값으로 수집) 별칭 표지 값은 None 이다.
    """
    m = CONDITION_RE.fullmatch((line or "").strip())
    if not m:
        return None
    cq = m.group("cq")
    return {"정의 문서": m.group("doc"), "CQ 문서": None if cq == NO_CQ else cq,
            "경고 기호": m.group("mark"), "별칭 표지": m.group("alias"),
            "규격 검사": "미수행" if m.group("skip") else "수행", "converter": m.group("conv"),
            "빌더": m.group("builder")}


# ── 하위 스크립트 ─────────────────────────────────────────────────────────────

def run_json(args, who, codes=(0, 1)):
    """하위 스크립트를 수행해 표준 출력의 JSON 을 읽는다. 출력은 UTF-8 로 읽는다."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        p = subprocess.run([sys.executable] + args, capture_output=True, text=True,
                           encoding="utf-8", timeout=TIMEOUT, env=env)
    except subprocess.TimeoutExpired:
        raise MismatchError("%s가 %d초 안에 끝나지 않았다" % (who, TIMEOUT))
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError) as e:
        raise MismatchError("%s를 수행하지 못했다: %s" % (who, e))
    if p.returncode not in codes:
        raise MismatchError("%s가 종료 코드 %d로 끝났다" % (who, p.returncode), stderr=p.stderr or "")
    try:
        data = json.loads(p.stdout)
    except ValueError:
        data = None
    if not isinstance(data, dict):
        raise MismatchError("%s가 JSON을 내지 못했다(종료 코드 %d)" % (who, p.returncode), stderr=p.stderr or "")
    return data, p.returncode


def converter_scripts(folder):
    """converter 스킬 폴더의 두 스크립트. 없으면 멈춘다. 경로를 잘못 준 것이 미수행으로 넘어가지 않게 한다."""
    paths = [os.path.join(folder, "scripts", n) for n in CONVERTER_FILES]
    missing = [p for p in paths if not os.path.isfile(p)]
    if missing:
        raise CollectError("'--converter' 폴더에 스크립트가 없다: %s" % ", ".join(missing))
    return paths


# ── 행 만들기 ─────────────────────────────────────────────────────────────────

def make_row(rules, rule, code, where, line, problem, route, fix):
    r = rules.get(rule)
    return {"규칙": rule, "외부 코드": code, "위치": where, "문제 설명": problem, "발생 경로": route,
            "해결 방안": fix, "참고 자료": r["기본 참고 자료"], "줄": line}


def doc_rows(rules, checked):
    """정의 문서 검사기 지적을 DOC 행으로 바꾼다. 건수는 규칙 목록의 등급으로 센다.

    검사기 JSON 의 옛 '등급' 칸(오류·경고·확인)은 읽지 않는다. 등급을 두는 곳은 규칙 목록 한 곳이다.
    """
    rows, counts = [], {g: 0 for g in rc.GRADES}
    found = checked.get("걸린 것")
    if not isinstance(found, list):
        raise MismatchError("정의 문서 검사기 출력에 '걸린 것' 칸이 없다")
    for f in found:
        try:
            rule, case = f["규칙"], f["경우"]
            where, line, excerpt, at = f["위치"], f["줄"], f["발췌"], f["발췌 줄"]
        except (KeyError, TypeError):
            raise MismatchError("정의 문서 검사기 출력에 규칙·위치·발췌 칸이 없다. 검사기 판본을 확인한다")
        texts = DOC_TEXT.get((rule, case))
        if texts is None:
            raise MismatchError("변환표에 없는 정의 문서 검사 지적: %s %s" % (rule, case or "(경우 없음)"))
        if rule not in rules or rule not in rc.COLLECTED:
            raise MismatchError("정의 문서 검사기가 낸 규칙이 규칙 목록에 없다: %s" % rule)
        try:
            problem = texts[0].format_map(f)
            route = "정의 문서 %d줄: %s" % (at, excerpt)
            if "상대 발췌 줄" in f:       # DOC-22 는 서로를 가리키는 경고문이 든 두 설명 줄을, DOC-23 은 두 식별 속성 행을 함께 보인다
                route += " ↔ 정의 문서 %d줄: %s" % (f["상대 발췌 줄"], f["상대 발췌"])
        except (KeyError, ValueError, TypeError) as e:
            raise MismatchError("정의 문서 검사기 출력에 %s 행을 채울 칸이 없다: %s. 검사기 판본을 확인한다" % (rule, e))
        counts[rules.get(rule)["등급"]] += 1
        rows.append(dict(make_row(rules, rule, NONE, where, line, problem, route, texts[1]), 경우=case))
    return rows, counts


def pending_rows(rules, checked):
    """정의 문서 검사기의 '확인 필요 자리'를 DOC-10 행으로 바꾼다. 검증 리포트 4.2절에는 적지 않고 검증 분석 스크립트가
    검증 분석 결과 4절에 자리마다 한 행으로 쓴다. 수는 통계 '확인 필요 표기'와 같다."""
    found = checked.get("확인 필요 자리")
    if not isinstance(found, list):
        raise MismatchError("정의 문서 검사기 출력에 '확인 필요 자리' 칸이 없다. 검사기 판본을 확인한다")
    try:
        return [make_row(rules, "DOC-10", NONE, p["위치"], p["줄"], PENDING_TEXT,
                         "정의 문서 %d줄: %s" % (p["줄"], p["발췌"]), NONE) for p in found]
    except (KeyError, TypeError):
        raise MismatchError("정의 문서 검사기 출력의 '확인 필요 자리'에 위치·줄·발췌 칸이 없다. 검사기 판본을 확인한다")


def converter_where(idx, where):
    """변환 스크립트가 짚은 'n줄 (### 이름)'·'n줄' 을 (위치, 줄, 제목) 으로. 색인과 다르면 멈춘다."""
    m = re.fullmatch(r"(\d+)줄 \(### (.*)\)", where or "")
    if m:
        n, title = int(m.group(1)), m.group(2)
        el = idx.element_at(n) if 1 <= n <= len(idx.lines) else None
        if (el is None or el.line != n or el.kind not in ("개념", "데이터 구조", "매핑")
                or not re.fullmatch(r"###\s+%s\s*" % re.escape(title), idx.lines[n - 1])):
            raise MismatchError("변환 스크립트가 짚은 제목 줄을 색인이 찾지 못했다: %s" % where)
        return idx.locate_line(n), n, "'%s'" % title
    m = re.fullmatch(r"(\d+)줄", where or "")
    if m:
        n = int(m.group(1))
        el = idx.element_at(n) if 1 <= n <= len(idx.lines) else None
        if el is None or el.line != n or el.kind not in ("속성", "관계", "컬럼", "매핑 속성"):
            raise MismatchError("변환 스크립트가 짚은 표 행을 색인이 찾지 못했다: %s" % where)
        return idx.locate_line(n), n, ""
    if where == "문서 전체":
        raise CollectError("변환 스크립트가 문서 전체를 짚었다. 서식 네 절을 갖춘 정의 문서인지 확인한다")
    raise MismatchError("변환 스크립트의 위치 형식을 읽지 못했다: %s" % where)


def convert_rows(rules, idx, built):
    """변환 스크립트의 오류를 CNV 행으로, 자동 채움을 주석 재료로 바꾼다."""
    rows, filled = [], {}
    for f in built.get("findings", []):
        level, message = f.get("level"), f.get("message")
        if level not in ("error", "filled"):
            raise MismatchError("변환 스크립트 지적의 단계가 정해진 값이 아니다: %r" % (level,))
        table = _CONVERT if level == "error" else _FILLED
        texts, values = lookup(table, None, message)
        if texts is None:
            raise MismatchError("변환표에 없는 변환 스크립트 메시지: %s" % message)
        if texts[0] is None:
            raise CollectError("변환 스크립트가 서식이 아닌 문서로 봤다: %s" % message)
        where, line, title = converter_where(idx, f.get("where"))
        if level == "error":
            rows.append(dict(make_row(rules, "CNV-01", NONE, where, line, texts[0],
                                      "정의 문서 %d줄 → 변환 실패(%s)" % (line, texts[2].format(*values, title=title)),
                                      texts[1]), 메시지=message))
        else:
            filled.setdefault(texts[0], []).append((line, where, texts[1].format(*values, title=title)))
    return rows, filled


def duplicated_links(elements, document):
    """이름이 같은 관계 가운데 이름·양끝·연결 속성·방향이 모두 겹치는 것만 남긴다(GOS61105)."""
    links = (document or {}).get("linkTypes") or []
    keys = ("name", "sourceObjectTypeName", "sourcePropertyName",
            "targetObjectTypeName", "targetPropertyName", "direct")
    sig = {e.line: tuple(links[e.json].get(k) for k in keys) for e in elements
           if e.json is not None and e.json < len(links) and isinstance(links[e.json], dict)}
    counts = collections.Counter(sig.values())
    return [e for e in elements if counts.get(sig.get(e.line), 0) > 1]


# 규격 검사기가 하위 행을 늘 이름으로 적는 코드. 숫자만으로 된 이름을 첨자로 읽지 않게 한다.
NAME_PATH_CODES = ("GOS61020",)


def split_check(code, values, names):
    """배열 전체를 짚은 GOS61017 을 나눌 대상이 규격 검사기가 센 대상과 같은지 본다. 다르면 멈춘다.

    values 는 메시지의 값(건수, 이름 목록), names 는 색인이 고른 요소의 이름이다. 규격 검사기는 같은 이름을
    한 번만 센다. 다르면 converter 가 대상을 고르는 규칙이 바뀐 것이라 행을 나누지 않는다.
    """
    unique = sorted(set(names))
    if int(values[0]) != len(unique) or values[1] != ", ".join(unique):
        raise MismatchError("규격 검사기가 짚은 대상이 색인과 다르다: %s(규격 검사기 %s건, 색인 %d건%s)"
                            % (code, values[0], len(unique), ": " + ", ".join(unique) if unique else ""))


def spec_elements(idx, document, code, path, values=()):
    """규격 검사기 경로를 정의 문서 요소로 되돌린다. [(요소, JSON 경로)]. 되돌릴 수 없으면 멈춘다.

    배열 전체를 짚는 GOS61017 은 데이터가 붙지 않은 개념마다 나눠 SPC-03 행을 만든다. 나눈 요소의 JSON 경로는
    요소 자신의 첨자 경로다. 나누기 전에 규격 검사기가 센 대상과 대조해 본다.
    이름 경로(GOS61014 의 metaTypes[name=이름] 등)는 같은 이름의 요소마다 나누고 규격 검사기 경로를 그대로 적는다.
    GOS61105 는 이름만 같은 관계를 빼고 모든 값이 겹치는 관계만 남긴다.
    """
    if code == "GOS61017" and path == "objectMapping":
        found = idx.unmapped_concepts()
        split_check(code, values, [e.name for e in found])
        els = [(e, "objectTypes[%d]" % e.json) for e in found]
    elif path in di.TOP_KEYS:
        raise MismatchError("배열 전체를 짚은 규격 검사기 지적이라 요소로 나눌 수 없다: %s %s" % (code, path))
    else:
        try:
            found = idx.resolve(path, row_names=code in NAME_PATH_CODES)
        except di.PathError as e:
            raise MismatchError("규격 검사기 경로를 정의 문서 위치로 되돌리지 못했다: %s" % e)
        if code == "GOS61105":
            found = duplicated_links(found, document)
        els = [(e, path) for e in found]
    if not els:
        raise MismatchError("규격 검사기가 짚은 요소를 정의 문서에서 찾지 못했다: %s %s" % (code, path))
    return els


def spec_rows(rules, idx, document, checked):
    """규격 검사기 지적을 SPC 행으로 바꾼다. 여러 요소를 짚은 지적은 요소마다 한 행이다. 행 목록을 돌려준다.

    보류 단계(DEFERRED)는 SPC-03 행이다. 배열 전체를 짚은 보류는 spec_elements() 가 나눈 요소마다 한 행이다.
    """
    rows = []
    for f in checked.get("findings", []):
        grade, code, path, message = f.get("grade"), f.get("code"), f.get("path"), f.get("message")
        rule = SPEC_RULE.get(grade)
        texts, values = lookup(_SPEC, (grade, code), message)
        if rule is None or texts is None:
            raise MismatchError("변환표에 없는 규격 검사기 지적: %s %s %s" % (grade, code, message))
        detail = texts[2].format(*values, title="") if texts[2] else ""
        for el, jpath in spec_elements(idx, document, code, path, values):
            route = "정의 문서 %d줄 → 변환 → `%s` → %s" % (el.line, jpath, code if code != "-" else "코드 없음")
            if detail:
                route += "(%s)" % detail
            rows.append(make_row(rules, rule, code if code != "-" else NONE, el.location(), el.line,
                                 texts[0], route, texts[1]))
    return rows


def overlap(idx, doc, cnv, spc):
    """rule-catalog.md 4절. 같은 결함을 두 검사가 잡으면 DOC 행만 남긴다.

    남는 CNV·SPC 행, 뺀 건수, 뺀 것을 받은 DOC 행을 돌려준다. 받은 GOS 코드는 DOC 행의 외부 코드가 된다.
    DOC-03 은 같은 줄의 CNV-01 을, DOC-11 소제목 뒤 표는 같은 블록의 표 없음 CNV-01(NO_TABLE)을 받는다.
    CNV-01 행의 줄은 표 행 줄이거나 블록 제목 줄이다. 도착 쪽을 지적한 DOC-20 은 같은 관계의 SPC-02 코드 없는 경고
    (TARGET_PK_TEXTS)를 받는다. 두 행의 위치는 모두 관계 표 행 줄의 관계 위치다.
    """
    by_where = {}
    for r in doc:
        if r["규칙"] != "DOC-20" or r["경우"] in DOC20_TARGET:
            by_where.setdefault((r["규칙"], r["위치"]), []).append(r)
    kept, dropped, taken, codes = [], {"DOC-03": 0, "DOC-04": 0, "DOC-11": 0, "DOC-20": 0}, [], {}
    for r in spc:
        keeper = {"GOS61006": "DOC-04", "GOS61007": "DOC-04"}.get(r["외부 코드"])
        if r["규칙"] == "SPC-02" and r["문제 설명"] in TARGET_PK_TEXTS:
            keeper = "DOC-20"
        hosts = by_where.get((keeper, r["위치"]), []) if keeper else []
        if not hosts:
            kept.append(r)
            continue
        dropped[keeper] += 1
        for h in hosts:
            codes.setdefault(id(h), set()).add(r["외부 코드"])
            taken.append(h)
    lines, heads = {}, {}
    for r in doc:
        if r["규칙"] == "DOC-03":
            lines.setdefault(r["줄"], []).append(r)
        elif r["규칙"] == "DOC-11" and r["경우"] == "소제목 뒤 표":
            block = idx.element_at(r["줄"])
            if block is not None:       # Link Type 절은 블록이 없고 표 없음 오류도 나지 않는다
                heads.setdefault(block.line, []).append(r)
    for r in cnv:
        keeper, hosts = "DOC-03", lines.get(r["줄"], [])
        if not hosts and r["메시지"] in NO_TABLE:
            keeper, hosts = "DOC-11", heads.get(r["줄"], [])
        if not hosts:
            kept.append(r)
            continue
        dropped[keeper] += 1
        taken.extend(hosts)
    for r in doc:
        if id(r) in codes:
            r["외부 코드"] = "·".join(sorted(codes[id(r)]))
    return kept, dropped, taken


# ── 수집 ─────────────────────────────────────────────────────────────────────

def condition(definition, converter=None, spec_skipped=False, warn_mark=None, cq=(), alias_mark=None):
    """하위 스크립트를 수행하지 않고 수집 조건을 만든다. 옵션이 맞지 않거나 파일을 읽지 못하면 CollectError.

    cq 는 CQ 문서 파일이다. 문장으로 받은 CQ는 부르는 쪽이 파일로 옮겨 준다.
    alias_mark 가 None 이면 기본 별칭 표지(ALIAS_MARK)로 수집하고, 수집 조건의 별칭 표지 값은 기본값이면 None 이다.

    검증 분석 스크립트가 다시 수집하기 전에 검증 리포트의 수집 조건 줄과 대조해 본다. 수집 뒤 정의 문서가 바뀌어
    다시 수집이 실패해도 '정의 문서가 바뀜' 으로 알리기 위해서다.
    """
    if converter and spec_skipped:
        raise CollectError("'--converter'와 '--spec-skipped'를 함께 줬다. 둘 가운데 하나만 준다")
    if not converter and not spec_skipped:
        raise CollectError("'--converter'와 '--spec-skipped' 가운데 하나를 주지 않았다")
    mark = MARK if warn_mark is None else warn_mark
    if not mark:
        raise CollectError("'--warn-mark'가 비었다")
    alias = ALIAS_MARK if alias_mark is None else alias_mark
    if not alias:
        raise CollectError("'--alias-mark'가 비었다")
    scripts = converter_scripts(converter) if converter else None
    try:
        di.read_text(definition)
    except di.ReadError as e:
        raise CollectError("정의 문서를 읽지 못했다: %s (%s)" % (e.path, e.problem))
    cond = {"정의 문서": file_hash(definition), "CQ 문서": cq_hash(cq), "경고 기호": mark,
            "별칭 표지": None if alias == ALIAS_MARK else alias,
            "규격 검사": "수행" if scripts else "미수행",
            "converter": version_hash(scripts) if scripts else None,
            "빌더": version_hash(BUILDER_FILES)}
    return dict(cond, 줄=condition_line(cond))


def collect(definition, converter=None, spec_skipped=False, warn_mark=None, cq=(), alias_mark=None):
    """스크립트 검사를 수행해 수집 결과를 만든다. 멈출 까닭이 있으면 CollectError(또는 MismatchError).

    검증 분석 스크립트가 모듈로 불러 다시 수행할 때도 쓴다. 결과는 main() 의 --json 출력과 같은 dict 다.
    """
    cond = condition(definition, converter, spec_skipped, warn_mark, cq, alias_mark)
    try:
        rules = rc.load()
    except rc.RuleError as e:
        raise MismatchError("규칙 목록 문서 확인에 걸렸다: %s" % e)
    scripts = converter_scripts(converter) if converter else None
    mark = cond["경고 기호"]
    text = di.read_text(definition)
    # 이 스킬 범위 밖 절(Meta Type·Object Mapping)은 멈추지 않고 떼어 낸다. 그 절의 줄을 빈 줄로 바꾼 같은 줄 수의
    # 사본을 수집 임시 폴더에 두고 정의 문서 검사기·색인·변환 스크립트가 사본을 읽는다. 줄을 지우지 않고 비우므로
    # 위치의 줄 번호가 입력 파일과 같다. 입력 파일은 고쳐 쓰지 않고, 수집 조건의 정의 문서 해시는 입력 파일로 센다.
    outside = di.out_of_scope(text.splitlines())
    lines = text.splitlines(keepends=True)
    for _, start, end in outside:
        for n in range(start - 1, end):
            lines[n] = lines[n][len(lines[n].splitlines()[0]):]        # 줄바꿈 글자만 남긴다
    text = "".join(lines)

    cnv, spc, filled, no2 = [], [], {}, {"결과": "미수행", "변환 Error": 0, "규격 Error": 0, "Warning": 0, "보류": 0}
    with tempfile.TemporaryDirectory() as tmp:
        target = os.path.abspath(definition)
        if outside:
            target = os.path.join(tmp, "definition.md")
            with open(target, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        # 하위 스크립트에는 절대 경로를 주고 '--' 뒤에 둔다. '-' 로 시작하는 파일 이름을 옵션으로 읽지 않게 한다.
        args = [CHECKER, "--json", "--warn-mark=" + mark, "--alias-mark=" + (cond["별칭 표지"] or ALIAS_MARK)]
        checked, _ = run_json(args + ["--", target], "정의 문서 검사기", codes=(0, 1, 2))
        if not checked.get("읽힘"):
            raise CollectError("정의 문서 검사기가 정의 문서를 읽지 못했다: %s" % checked.get("까닭", "까닭 없음"))
        idx = di.DefinitionIndex(text.splitlines())
        doc, no1 = doc_rows(rules, checked)
        alias_seen = checked.get("별칭 표지 찾음")
        if not isinstance(alias_seen, bool):
            raise MismatchError("정의 문서 검사기 출력에 '별칭 표지 찾음' 칸이 없다. 검사기 판본을 확인한다")

        if scripts:
            out = os.path.join(tmp, "definition.json")
            built, _ = run_json([scripts[0], "-o", out, "--json", "--", target], "변환 스크립트")
            if not isinstance(built.get("findings"), list) or not isinstance(built.get("document"), dict):
                raise MismatchError("변환 스크립트 출력에 'findings'·'document'가 없다")
            gaps = idx.mismatches(built["document"])
            if gaps:
                raise MismatchError("색인과 변환 스크립트가 정의 문서를 다르게 읽었다: %s" % "; ".join(gaps))
            cnv, filled = convert_rows(rules, idx, built)
            if cnv:
                no2.update({"결과": "실패", "변환 Error": len(cnv)})
                filled = {}     # 정의 파일이 만들어지지 않았으므로 채운 값도 남지 않는다
            else:
                if not os.path.isfile(out):
                    raise MismatchError("변환 스크립트가 오류 없이 끝났으나 정의 파일을 쓰지 않았다")
                checked_spec, _ = run_json([scripts[1], "--json", "--", out], "규격 검사기")
                if not isinstance(checked_spec.get("findings"), list):
                    raise MismatchError("규격 검사기 출력에 'findings'가 없다")
                spc = spec_rows(rules, idx, built["document"], checked_spec)
                no2.update({"결과": "성공",
                            "규격 Error": sum(r["규칙"] == "SPC-01" for r in spc),
                            "Warning": sum(r["규칙"] == "SPC-02" for r in spc),
                            "보류": sum(r["규칙"] == "SPC-03" for r in spc)})

    kept, dropped, taken = overlap(idx, doc, cnv, spc)
    ordered = sorted(doc + kept, key=lambda r: (rules.order(r["규칙"]), r["줄"], r["발생 경로"],
                                                r["문제 설명"], r["해결 방안"], r["위치"]))
    for n, r in enumerate(ordered, 1):
        r["No."] = n
    rows = [dict([(k, r[k]) for k in COLUMNS] + [("줄", r["줄"])]) for r in ordered]

    first = row_numbers([r["No."] for r in doc])
    no1_text = first or NONE
    if not alias_seen:
        no1_text += ". " + NO_ALIAS % (cond["별칭 표지"] or ALIAS_MARK)

    if no2["결과"] == "미수행":
        no2_value, no2_text = "미수행", "converter 스킬 없음"
    else:
        if no2["결과"] == "실패":
            moved = ", ".join("%d건은 %s 행으로" % (dropped[k], k) for k in ("DOC-03", "DOC-11") if dropped[k])
            no2_value = "변환 실패(Error %d건%s), 규격 검사 미수행" % (
                no2["변환 Error"], ", %s 적음" % moved if moved else "")
        else:
            no2_value = "변환 성공, 규격 Error %d건%s, Warning %d건%s, 보류 %d건(이 스킬 범위 밖)" % (
                no2["규격 Error"], "(%d건은 DOC-04 행으로 적음)" % dropped["DOC-04"] if dropped["DOC-04"] else "",
                no2["Warning"], "(%d건은 DOC-20 행으로 적음)" % dropped["DOC-20"] if dropped["DOC-20"] else "",
                no2["보류"])
        no2_text = row_numbers({r["No."] for r in kept + taken}) or NONE

    notes = []
    for desc, items in filled.items():
        items.sort()
        notes.append("※ No.2 자동 채움: %s. 대상 %d건: %s"
                     % (desc, len(items), ", ".join("%s %s" % (w, d) for _, w, d in items)))

    return {
        "수집됨": True,
        "정의 문서": definition,
        "검사 결과": [
            {"No.": 1, "검사 항목": "정의 문서 검사", "검사 대상": "정의 문서",
             "결과": ", ".join("%s %d건" % (g, no1[g]) for g in rc.GRADES),
             "지적 내용": no1_text},
            {"No.": 2, "검사 항목": "서식 변환 검사", "검사 대상": "정의 문서",
             "결과": no2_value, "지적 내용": no2_text}],
        "자동 채움 주석": notes,
        "지적 목록": rows,
        "수집 조건": cond,
        "범위 밖 절": [title for title, _, _ in outside],
        "통계": checked.get("통계", {}),
        "확인 필요 자리": pending_rows(rules, checked),
        "건수": {"정의 문서 검사": no1,
                 "서식 변환 검사": dict(no2, **{"DOC 행으로 적음": dropped}),
                 "지적 목록": len(rows)},
    }


# ── 출력 ─────────────────────────────────────────────────────────────────────

def result_lines(result):
    """4.1 표의 No.1·No.2 행."""
    keys = ("No.", "검사 항목", "검사 대상", "결과", "지적 내용")
    return ["| %s |" % " | ".join(esc(r[k]) for k in keys) for r in result["검사 결과"]]


def table_lines(result):
    """4.2 지적 목록 표. 행이 없으면 '해당 없음' 한 줄."""
    rows = result["지적 목록"]
    if not rows:
        return [NONE]
    out = ["| %s |" % " | ".join(COLUMNS), "|%s|" % "|".join(["---"] * len(COLUMNS))]
    out += ["| %s |" % " | ".join(esc(r[k]) for k in COLUMNS) for r in rows]
    return out


def render(result):
    cond = result["수집 조건"]
    p = ["수집 대상: %s   (경고 기호 %s%s, 규격 검사 %s)"
         % (result["정의 문서"], cond["경고 기호"],
            ", 별칭 표지 %s" % cond["별칭 표지"] if cond.get("별칭 표지") else "", cond["규격 검사"])]
    if result["범위 밖 절"]:
        p.append("  범위 밖 절 %d건 무시함(%s). 그 절의 줄을 빈 줄로 바꾼 사본으로 수집했다. 입력 파일은 고쳐 쓰지 않았다"
                 % (len(result["범위 밖 절"]), ", ".join(result["범위 밖 절"])))
    p += ["", "[4.1 검사 항목별 결과] 표의 No.1·No.2 행을 아래 두 줄로 바꾼다"]
    p += result_lines(result)
    if result["자동 채움 주석"]:
        p += ["", "[4.1 표 아래 주석] 표 아래에 붙인다"] + result["자동 채움 주석"]
    if result["지적 목록"]:
        p += ["", "[4.2 지적 목록] 표와 수집 조건 주석을 그대로 붙인다. 스킬 행은 표 끝에 이어 붙이고 번호를 이어 매긴다"]
    else:
        p += ["", "[4.2 지적 목록] 스크립트 지적이 없다. 스킬 행도 없으면 아래를 그대로 붙인다. "
                  "스킬 행이 있으면 '해당 없음' 대신 지적 목록 표를 만들어 No.1부터 적는다"]
    p += table_lines(result) + ["", cond["줄"]]
    return "\n".join(p)


def main():
    ap = argparse.ArgumentParser(
        description="검사 항목 No.1(정의 문서 검사)·No.2(서식 변환 검사)를 스크립트 셋으로 수행하고 "
                    "결과를 검증 리포트 4.1·4.2절에 붙일 행으로 바꾼다.")
    ap.add_argument("definition", help="온톨로지 정의 문서")
    ap.add_argument("--converter", metavar="폴더",
                    help="converter 스킬 폴더. scripts/ 에 변환 스크립트와 규격 검사기가 있어야 한다")
    ap.add_argument("--spec-skipped", action="store_true",
                    help="converter 스킬이 없어 서식 변환 검사를 수행하지 못했다. '--converter'와 함께 주지 않는다")
    ap.add_argument("--warn-mark", default=None, metavar="기호",
                    help="가이드가 정한 경고 기호 (기본 %s). 정의 문서 검사기에 넘긴다" % MARK)
    ap.add_argument("--alias-mark", default=None, metavar="표지",
                    help="가이드가 정한 별칭 표지 (기본 %s). 정의 문서 검사기에 넘기고, 기본값이 아니면 수집 조건 줄에 남긴다"
                    % ALIAS_MARK)
    ap.add_argument("--cq", nargs="+", default=[], metavar="파일",
                    help="CQ 문서. 주면 수집 조건 줄에 바이트 해시를 남긴다. 문장으로 받은 CQ는 부르는 쪽이 파일로 옮겨 준다")
    ap.add_argument("--json", action="store_true", help="검증 분석 스크립트가 읽는 JSON으로 낸다")
    args = ap.parse_args()

    try:
        result = collect(args.definition, converter=args.converter, spec_skipped=args.spec_skipped,
                         warn_mark=args.warn_mark, cq=args.cq, alias_mark=args.alias_mark)
    except Exception as e:      # 입력이나 옵션 문제는 종료 코드 2, 스킬 판본 문제와 예상하지 못한 오류는 3, 출력 쓰기 실패는 4 로 멈춘다. 1 은 쓰지 않는 값이다
        mismatch = isinstance(e, MismatchError) or not isinstance(e, CollectError)
        why = str(e) if isinstance(e, CollectError) else "수집 스크립트가 예상하지 못한 오류로 멈췄다(%s: %s)" % (
            type(e).__name__, e)
        stderr = getattr(e, "stderr", "")
        if args.json:
            body = {"수집됨": False, "까닭": why, "스킬 판본 문제": mismatch,
                    "code": STOP_CODE[3] if isinstance(e, MismatchError) else ("SKILL_UNEXPECTED" if mismatch else STOP_CODE[2]),
                    "message_ko": why,
                    "model_hint": "스크립트를 고치지 말고 사용자에게 알린다" if mismatch else "입력이나 옵션을 고친 뒤 다시 수행한다"}
            if stderr:
                body["detail"] = {"하위 스크립트 표준 오류": stderr}
            try:
                json.dump(body, sys.stdout, ensure_ascii=False)
                print()
                sys.stdout.flush()
            except OSError as err:
                print("수집 결과를 내지 못했다: %s" % (err.strerror or err), file=sys.stderr)
                os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
                return 4
        else:
            print("수집하지 않았다: %s" % why, file=sys.stderr)
            if stderr:
                print("하위 스크립트 표준 오류:\n%s" % stderr.rstrip("\n"), file=sys.stderr)
            if mismatch:
                print("스킬 스크립트·규칙 목록 문서·converter 쪽 문제라 입력이나 옵션으로 풀리지 않는다. "
                      "스크립트를 고치지 말고 사용자에게 알린다. 지적 목록 행은 내지 않았다.", file=sys.stderr)
            else:
                print("입력이나 옵션을 고친 뒤 다시 수행한다. 지적 목록 행은 내지 않았다.", file=sys.stderr)
        return 3 if mismatch else 2
    try:
        if args.json:
            json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
            print()
        else:
            print(render(result))
        sys.stdout.flush()
    except OSError as e:
        print("수집 결과를 내지 못했다: %s" % (e.strerror or e), file=sys.stderr)
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
