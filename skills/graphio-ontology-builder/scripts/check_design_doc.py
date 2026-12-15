#!/usr/bin/env python3
"""온톨로지 정의 문서에서 변환 스크립트가 오류 없이 빠뜨리거나 잘못 옮기는 줄을 찾는다.

변환 스크립트는 서식 오류를 잡는다. 이 스크립트는 서식은 맞는데 변환 스크립트가 오류 없이 정의 파일에
옮기지 않거나 다른 칸에 옮기는 줄을 잡는다. 변환 스크립트와 규격 검사기가 오류를 내지 않으므로
이 검사가 없으면 드러나지 않는 것들이다.

    python3 check_design_doc.py <온톨로지-정의.md>

경고 기호와 별칭 표지가 가이드마다 다르므로 필요하면 지정한다(기본은 ⚠ 와 [별칭]).

    python3 check_design_doc.py <문서.md> --warn-mark ※ --alias-mark [다른 이름]

스킬이 1차·수정 차수에서 쓴 정의 문서(관문 3)는 표기를 붙여 범위 밖 절·줄을 Error로 센다.

    python3 check_design_doc.py <문서.md> --skill-made

연결 덩어리 수와 어느 관계에도 이어지지 않은 개념을 Markdown 표 두 행으로만 낸다. 검증 리포트 3절이 --stats 표 아래에 붙인다.
정의 문서 규모 표와 --stats·--json 통계 칸은 앱이 읽으므로 이 두 값을 넣지 않고 따로 낸다. --stats·--json·--skill-made 와 함께 받지 않는다.

    python3 check_design_doc.py <문서.md> --links

지적마다 규칙 번호(DOC-01~07, DOC-11, DOC-18~23)를 붙인다. 규칙의 이름과 등급은 references/rule-catalog.md 에 있다.
'확인 필요' 표기(DOC-10)는 지적으로 내지 않는다. 건수는 --stats 통계로, 자리마다의 목록은 --json 의 '확인 필요 자리'로 낸다.
지적은 규칙 번호, 줄 번호, 발췌 차례로 낸다. 같은 입력이면 늘 같은 출력이다.

--stats 표의 첫 행과 --json 통계의 첫 칸 '차수'는 차수 표지다. 검사한 파일 이름이 '-<N>차.md'로 끝나면 N, 그 밖은 1이다.
round_mark 가 정의 문서 규모 표에서 그 행을 읽고, publish_outputs.py where·copy 와 check_design_report.py 관문 4가
그 함수를 부른다(결정 278).

--json 이면 지적마다 아래 칸을 낸다. 수집 스크립트가 읽는다(검증 분석 스크립트는 수집 스크립트를 거쳐 쓴다).

    규칙      DOC-01~07, DOC-11, DOC-18~23
    경우      한 규칙 안에서 문제 설명·조치가 갈리는 경우. DOC-04 는 '0건'·'2건 이상',
              DOC-05 는 ''(설명 줄 없음)·'읽히지 않는 설명', DOC-11 은 '둘째 표'·'소제목 뒤 표',
              DOC-18 은 '[SQL] 줄'·'원천 괄호', DOC-20 은 양쪽 연결 속성이 모두 식별 속성이 아닌 관계에서 대표 표시
              속성인 쪽 '출발 쪽'·'도착 쪽'·'양쪽'(수집 스크립트가 이 값으로 SPC-02 와의 겹침을 가른다), 나머지는 ''
    위치      요소 이름과 줄 번호로 적은 위치. 형식은 definition_index.py 의 FORMS
    줄        위치에 적은 줄 번호. 요소의 제목 줄이고(DOC-19·20 은 관계 표 행 줄, DOC-21·22 는 개념 설명 줄),
              줄 단위 규칙(DOC-01~03, DOC-11, DOC-18)과 DOC-05 '읽히지 않는 설명'은 문제가 된 줄 자체다
    발췌      문제가 된 줄 전체. 발생 경로로 쓴다. 글자를 자르지 않는다. 표 행도 줄 전체이고,
              DOC-04 는 2건 이상이면 표시한 속성 이름을 ' · '로 이은 것이다. 발췌 줄은 그 발췌가 있는 줄이다
    낱말·상대 개념   DOC-21·22·23 만. 겹친 낱말(공백을 지우고 NFC 로 맞춘 것, DOC-23 은 같은 식별 속성 이름을 그렇게 맞춰
              이름 차례로 ' · '로 이은 것)과 짝이 되는 다른 개념 이름
    상대 발췌·상대 발췌 줄   DOC-22·23 만. DOC-22 는 상대 개념의 설명 줄 전체와 그 줄이다. 서로를 가리키는 경고문이 두 줄에 함께
              있다. DOC-23 은 상대 개념의 식별 속성 행 전체와 그 줄이다(같은 식별 속성 가운데 이름 차례로 첫 이름의 행)
    등급·자리·무엇·어떻게·종류   앞 판의 칸. 앞 판과 맞추려고 한동안 둔다. 등급 값도 앞 판의 오류·경고·확인이다.
              스킬 스크립트는 이 칸들을 읽지 않는다. 등급은 규칙 번호로 references/rule-catalog.md 에서 찾는다

문서를 읽지 못하면 --json 은 {"읽힘": false, "까닭", "문서", "경로", "문제"} 를 낸다.
문서는 '정의 문서', 문제는 '파일 없음'·'UTF-8로 읽을 수 없음'·'읽기 실패'·'개념 없음'
가운데 하나다. 읽지 못하거나 개념을 찾지 못한 경우에는 멈춤 목록(references/stop-catalog.md) 칸 code(DOC_INPUT)·
message_ko·model_hint 가 더 붙는다.

--json 의 '확인 필요 자리'는 '확인 필요' 표기마다 {위치, 줄, 발췌(표기가 시작한 줄 전체)} 이고 통계 '확인 필요 표기' 건수와
수가 같다. 수집 스크립트가 검증 분석 결과 4절 DOC-10 행으로 넘긴다.

--json 의 '별칭 표지 찾음'은 개념 설명 줄 가운데 별칭 표지가 든 줄이 하나라도 있는지(참·거짓)다. 거짓이면 DOC-21·22 가
견줄 별칭이 없었던 것이라, 수집 스크립트가 검증 리포트 4.1절 No.1 지적 내용에 그 사실을 적는다.

검사를 마친 --json({"읽힘": true, "통계", "걸린 것", "확인 필요 자리", "별칭 표지 찾음"})에도 멈춤 목록의 세 칸이 더 붙는다. Error 가 있으면 code 는
DOC_ERRORS, message_ko 는 '정의 문서 검사에서 Error n건', model_hint 는 '⑧ 걸음 3에서 Error를 고친 뒤 다시 검사'다.
Error 가 없으면 code·model_hint 는 null 이고 message_ko 는 '정의 문서 검사에서 Error가 없다'이다.
검사기가 예상하지 못한 오류로 멈추면 --json 은 {"읽힘": false} 에 code(SKILL_UNEXPECTED)·message_ko·model_hint 를
붙여 낸다. 인자를 해석하기 전에 난 오류면 JSON 을 내지 않는다.

종료 코드(멈춤 목록 3장과 같은 뜻): 0 Error 없음, 1 Error 있음(검사를 마침, 오류 아님), 2 문서를 읽지 못함(입력 쪽 멈춤, 개념을 찾지 못한 경우 포함), 3 검사기가 예상하지 못한 오류(스킬 쪽 실패), 4 출력 쓰기 실패(`--json` 표준 출력).
"""
import argparse
import json
import os
import re
import sys
import unicodedata

import definition_index as di

# 설명 줄이 잘렸는지 알아보는 표지. 대괄호로 시작하는 줄은 대개
# [SQL]·[별칭]·[출처]·[제약] 같은 구획 표지라 설명 줄에 붙어 있어야 한다.
STRANDED = re.compile(r"^(\[|FK\s*JOIN|SQL\s*:)")
# 표에서 "그렇다"로 읽는 값. 가이드마다 표기가 달라 흔한 것을 모아 둔다.
TRUE_VALS = ("O", "예", "Y", "YES", "TRUE", "V", "✓", "✔", "○", "●")
JOSA = re.compile(r"[가-힣]\s*(이\(가\)|은\(는\)|을\(를\)|과\(와\)|와\(과\))")
# 서식 두 절의 제목과 범위 밖 두 절의 제목. 제목은 공백·하이픈·밑줄·가운뎃점·마침표를 지우고 소문자로 맞춰 읽는다.
TWO_SECTIONS = {"objecttype", "오브젝트타입", "linktype", "링크타입"}  # 이 스킬이 쓰는 두 절
OUT_OF_SCOPE = {"metatype", "메타타입", "objectmapping", "오브젝트매핑"}  # 이 스킬 범위 밖 두 절. 무시하고 --skill-made 표기가 있을 때만 Error로 셈
# 경고문에서 상대 개념을 뽑는 패턴: "A 가 아니라 B 를 써야 한다"
PAIR = re.compile(r"아니라\s*(\S+?)\s*(?:을|를)\s*(?:써야|사용)")
ALIAS_MARK = "[별칭]"   # 기본 스타일 가이드의 별칭 표지(DOC-21·22). 가이드마다 다르면 --alias-mark 로 받는다
# DOC-10 '확인 필요' 표기. 통계의 건수와 --json '확인 필요 자리'가 같은 패턴으로 센다
PENDING_MARK = re.compile(r"확인\s*필요")
# DOC-18 원천 괄호. 두 절 안의 '테이블.컬럼' 형식 괄호(앞에 스키마가 붙어도 됨)
SOURCE_PAREN = re.compile(r"[(（]\s*[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*){1,2}\s*[)）]")
EXIT_ENV = 4    # 출력 쓰기 실패(`--json` 표준 출력)
JSON_OUT = False    # --json 여부. 인자 해석 뒤 main() 이 정하고, 예상하지 못한 오류 처리가 읽는다


def read_blocks(lines):
    """Object Type 절의 개념 블록을 모은다."""
    blocks, cur, in_ot = [], None, False
    for i, raw in enumerate(lines):
        line = raw.rstrip("\n")
        m = re.match(r"^##\s+(?!#)(.+?)\s*$", line)
        if m:
            key = re.sub(r"[\s_.\-·]", "", m.group(1)).lower()
            in_ot = key in ("objecttype", "오브젝트타입")
            if cur:
                blocks.append(cur)
                cur = None
            continue
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m and in_ot:
            if cur:
                blocks.append(cur)
            cur = {"name": m.group(1).strip(), "line": i + 1,
                   "desc": None, "desc_line": None, "after": [], "rows": []}
            continue
        if cur is None:
            continue
        s = line.strip()
        if s.startswith("|"):
            cur["rows"].append((i + 1, s))
        elif re.match(r"^[-*]\s*(설명|description|desc)\s*[:：]", s, re.I):
            cur["desc"] = re.sub(r"^[-*]\s*[^:：]+[:：]\s*", "", s)
            cur["desc_line"] = i + 1
        elif s and cur["desc"] is not None and not s.startswith("#"):
            cur["after"].append((i + 1, s))
    if cur:
        blocks.append(cur)
    return blocks


def section_items(lines, names):
    """절 안의 ### 제목과 표 데이터 행을 센다. (제목 목록, 표 행 수) 를 돌려준다."""
    titles, rows, inside = [], 0, False
    for raw in lines:
        line = raw.rstrip()
        m = re.match(r"^##\s+(?!#)(.+?)\s*$", line)
        if m:
            inside = re.sub(r"[\s_.\-·]", "", m.group(1)).lower() in names
            continue
        if not inside:
            continue
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m:
            titles.append(m.group(1).strip())
            continue
        s = line.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c or "-") for c in cells):
                continue
            head = cells[0].lower() if cells else ""
            if head in ("관계 이름", "이름", "관계", "name", "object type 속성", "개념 속성",
                        "objecttypepropertyname", "속성", "컬럼", "속성명", "컬럼명"):
                continue
            if any(cells):
                rows += 1
    return titles, rows


def tables_of(rows):
    """블록의 표 줄 [(줄번호, 원문)] 을 이어진 묶음(표 하나)마다 나눈다."""
    out = []
    for ln, row in rows:
        if out and out[-1][-1][0] == ln - 1:
            out[-1].append((ln, row))
        else:
            out.append([(ln, row)])
    return out


def two_section_lines(lines):
    """서식 두 절(Object Type·Link Type) 안의 줄 [(줄 번호, 원문)]. 규모 표나 범위 밖 절은 뺀다."""
    out, inside = [], False
    for n, raw in enumerate(lines, 1):
        m = re.match(r"^##\s+(?!#)(.+?)\s*$", raw)
        if m:
            inside = re.sub(r"[\s_.\-·]", "", m.group(1)).lower() in TWO_SECTIONS
            continue
        if inside:
            out.append((n, raw))
    return out


def pending_marks(lines, idx):
    """DOC-10 '확인 필요' 표기 자리마다 {위치, 줄, 발췌}. 통계 '확인 필요 표기'와 같은 글(두 절 안의 줄을 이은 것)에서
    같은 차례로 찾으므로 자리 수가 그 통계와 같다. 발췌는 표기가 시작한 줄 전체다."""
    picked = two_section_lines(lines)
    out, pos, k = [], 0, 0
    starts = []
    for _, raw in picked:
        starts.append(pos)
        pos += len(raw) + 1
    for m in PENDING_MARK.finditer("\n".join(raw for _, raw in picked)):
        while k + 1 < len(starts) and starts[k + 1] <= m.start():
            k += 1
        n = picked[k][0]
        out.append({"위치": idx.locate_line(n), "줄": n, "발췌": lines[n - 1].strip()})
    return out


def word_key(text):
    """별칭·개념 이름을 견주는 열쇠. 공백을 모두 지우고 NFC 로 맞춘다. 띄어쓰기 변형(휴가 신청·휴가신청)을 같은 말로 본다."""
    return unicodedata.normalize("NFC", re.sub(r"\s+", "", text))


def alias_words(desc, alias_mark, warn_mark):
    """설명 줄의 별칭 낱말 열쇠 집합. 별칭 표지 뒤부터 다음 대괄호 표지나 경고 기호 앞까지를 쉼표로 나눈다."""
    words, pos = set(), (desc or "").find(alias_mark)
    while pos >= 0:
        start = pos + len(alias_mark)
        ends = [i for i in (desc.find("[", start), desc.find(warn_mark, start)) if i >= 0]
        end = min(ends) if ends else len(desc)
        words |= {word_key(w) for w in desc[start:end].split(",")} - {""}
        pos = desc.find(alias_mark, end)
    return words


def section_key(line):
    """## 제목 줄이면 제목을 공백·하이픈·밑줄·가운뎃점·마침표를 지우고 소문자로 맞춘 문자열. 제목 줄이 아니면 None."""
    m = re.match(r"^##\s+(?!#)(.+?)\s*$", line)
    return re.sub(r"[\s_.\-·]", "", m.group(1)).lower() if m else None


def collect_stats(lines, blocks):
    """사람이 한눈에 볼 통계를 모은다."""
    _, link_rows = section_items(lines, {"linktype", "링크타입"})

    props, types, pk_ok, title_bad = 0, {}, 0, 0
    for b in blocks:
        if not b["rows"]:
            continue
        header = [c.strip().lower() for c in b["rows"][0][1].strip("|").split("|")]
        ti = next((i for i, h in enumerate(header)
                   if h in ("title", "title key", "대표", "대표 표시")), None)
        pi = next((i for i, h in enumerate(header)
                   if h in ("pk", "primary key", "식별", "식별 속성")), None)
        di = next((i for i, h in enumerate(header)
                   if h in ("데이터 타입", "타입", "datatype", "type")), None)
        n_title, n_pk = 0, 0
        for _, row in b["rows"][1:]:
            cells = [c.strip() for c in row.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c or "-") for c in cells) or not any(cells):
                continue
            props += 1
            if di is not None and di < len(cells) and cells[di]:
                types[cells[di].upper()] = types.get(cells[di].upper(), 0) + 1
            if ti is not None and ti < len(cells) and cells[ti].upper() in TRUE_VALS:
                n_title += 1
            if pi is not None and pi < len(cells) and cells[pi].upper() in TRUE_VALS:
                n_pk += 1
        if n_pk:
            pk_ok += 1
        if n_title != 1:
            title_bad += 1

    return {
        "개념": len(blocks),
        "속성": props,
        "관계": link_rows,
        "식별 속성이 있는 개념": "%d / %d" % (pk_ok, len(blocks)),
        "대표 표시 속성이 1건이 아닌 개념": title_bad,
        # 두 절 안만 센다. 규모 표나 서식 밖 절이 "확인 필요"를 말해도 남은 표기가 아니다.
        "확인 필요 표기": len(PENDING_MARK.findall("\n".join(raw for _, raw in two_section_lines(lines)))),
        "자료형": " · ".join("%s %d" % (k, v) for k, v in sorted(types.items(), key=lambda x: -x[1])),
    }


def report_value(key, value):
    """통계 값을 리포트 표기로 바꾼다. JSON 으로 내는 값은 숫자 그대로 둔다."""
    if isinstance(value, int):
        return "%d건" % value
    m = re.fullmatch(r"(\d+) / (\d+)", str(value))
    if m:
        return "%s건 중 %s건" % (m.group(2), m.group(1))
    if key == "자료형":
        return re.sub(r"(\S+) (\d+)", r"\1 \2건", str(value)) or "해당 없음"
    return value


SCALE_HEAD = "## 규모"
ROUND_FILE = re.compile(r"-([1-9]\d*)차\.md$")
ROUND_CELL = re.compile(r"([1-9]\d*)차")


def file_round(path):
    """--stats 가 차수 표지로 그리는 차수. 파일 이름(NFC)이 '-<N>차.md'로 끝나면 N, 그 밖은 1이다(결정 278)."""
    m = ROUND_FILE.search(unicodedata.normalize("NFC", os.path.basename(path)))
    return int(m.group(1)) if m else 1


def round_mark(lines):
    """정의 문서 규모 표의 차수 표지(결정 278). 첫 '## 규모' 절의 첫 표에서 첫 칸이 '차수'인 행을 찾는다. 행이 없으면 None,
    있으면 (차수, 둘째 칸 글)이다. 둘째 칸이 '<N>차'(N은 1 이상 정수)가 아니면 차수 자리가 None 이다."""
    inside, table = False, None
    for line in lines:
        if line.startswith("## "):
            if inside:
                return None
            inside = line.rstrip() == SCALE_HEAD
            continue
        if not inside:
            continue
        if line.lstrip().startswith("|"):
            table = True
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[0] == "차수":
                text = cells[1] if len(cells) > 1 else ""
                m = ROUND_CELL.fullmatch(text)
                return (int(m.group(1)) if m else None, text)
        elif table:
            return None
    return None


def print_stats(st, as_markdown):
    keys = (["차수"] if "차수" in st else []) + [
        "개념", "속성", "관계",
        "식별 속성이 있는 개념", "대표 표시 속성이 1건이 아닌 개념",
        "확인 필요 표기", "자료형"]
    if as_markdown:
        # 리포트에 그대로 붙는 표다. 리포트 작성 규칙대로 단위는 '건', 비율은 'n건 중 n건' 형식으로 낸다.
        # 첫 행 '차수'는 차수 표지다. 사람이 옮기거나 복사해도 파일에 남아 바탕 차수를 알려 준다(결정 278)
        print("| 항목 | 값 |")
        print("|---|---|")
        for k in keys:
            print("| %s | %s |" % (k, "%d차" % st[k] if k == "차수" else report_value(k, st[k])))
    else:
        for k in keys:
            print("  %-22s %s" % (k, st[k]))


def link_groups(idx):
    """--links 의 두 값 (연결 덩어리 수, 어느 관계에도 이어지지 않은 개념 이름 목록). 개념은 이름으로 세어 같은 이름은 하나이고
    목록은 문서 차례다. 관계는 변환 스크립트가 옮기는 관계(json 이 있음)만 본다. 덩어리는 관계를 따라 서로 이어진 개념의 모임이고
    홀로 있는 개념도 덩어리 하나다. 이어지지 않은 개념은 어느 관계의 출발이나 도착에도 오지 않는 개념이라, 자기 자신을 잇는
    관계가 있으면 이어진 것이다. 정의 문서에 없는 개념을 가리키는 관계는 덩어리를 잇지 않는다."""
    names = list(dict.fromkeys(c.name for c in idx.concepts))
    parent = {n: n for n in names}

    def root(n):
        while parent[n] != n:
            n = parent[n]
        return n

    ends = set()
    for r in idx.relations:
        if r.json is None:
            continue
        ends |= {r.source, r.target}
        if r.source in parent and r.target in parent:
            parent[root(r.source)] = root(r.target)
    return len({root(n) for n in names}), [n for n in names if n not in ends]


def print_links(count, alone):
    """--links 표. 검증 리포트 3절이 --stats 표 아래에 그대로 붙인다. 개념 이름은 모두 적고 자르지 않는다."""
    print("| 항목 | 값 |")
    print("|---|---|")
    print("| 연결 덩어리 | %d건 |" % count)
    print("| 관계에 이어지지 않은 개념 | %d건%s |" % (len(alone), "(%s)" % ", ".join(alone) if alone else ""))


PAIR_DIRECTS = {"UNIDIRECTIONAL", "REVERSE_DIRECTIONAL"}


def pair_only(same):
    """DOC-19 묶음이 짝 관계 둘뿐인가(관계 설정 가이드 4.3절, 작업목록 29). 출발·도착이 같고(맞바꾸지 않음) 방향이
    UNIDIRECTIONAL 하나와 REVERSE_DIRECTIONAL 하나다. 짝 관계는 같은 연결을 두 쪽으로 따라가려고 일부러 둔 두 관계라 알리지
    않는다."""
    return (len(same) == 2 and (same[0].source, same[0].target) == (same[1].source, same[1].target)
            and {di.read_direct(r.direct) for r in same} == PAIR_DIRECTS)


def check(lines, blocks, idx, mark, alias_mark=ALIAS_MARK):
    """지적을 모은다.

    위치는 색인으로 적는다. line 은 위치에 쓸 줄, at 은 발췌한 줄이다. extra 는 규칙에만 있는 칸이다(DOC-21·22).
    """
    findings = []

    def add(rule, kind, where, what, how, line, excerpt, at, case="", tag="", **extra):
        # tag 는 앞 판의 '종류' 칸이다. 앞 판과 맞추려고 한동안 둔다.
        findings.append(dict({"등급": kind, "자리": where, "무엇": what, "어떻게": how, "종류": tag,
                              "규칙": rule, "경우": case, "위치": idx.locate_line(line), "줄": line,
                              "발췌": excerpt, "발췌 줄": at}, **extra))

    # DOC-01 설명 줄에서 떨어진 줄. 변환 스크립트가 오류 없이 버린다(누락)
    for b in blocks:
        for ln, s in b["after"]:
            if STRANDED.match(s):
                add("DOC-01", "오류", "%d줄" % ln,
                    "설명 줄에서 분리된 줄: %s. 변환 시 누락된다" % s,
                    "앞 '- 설명:' 줄 끝에 이어 붙인다", ln, s, ln)

    # DOC-02 템플릿의 조사 괄호가 그대로 남았다
    for i, line in enumerate(lines):
        m = JOSA.search(line)
        if m:
            add("DOC-02", "오류", "%d줄" % (i + 1),
                "조사 괄호 잔존: %s" % m.group(0),
                "앞말 받침 유무에 맞는 조사 하나만 남긴다(받침 있음: 이/은/을/과, 없음: 가/는/를/와)",
                i + 1, line.strip(), i + 1)

    # DOC-03 표 칸 안에 세로줄이 들어가 칸 수가 머리글과 어긋났다
    #      표마다 그 표의 머리글과 대조해 본다. 블록 안 둘째 표는 DOC-11 이 따로 잡는다.
    #      칸은 변환 스크립트처럼 나눈다(di.split_row). 양끝 세로줄은 하나씩만 떼므로 빈 끝 칸(||)도 칸이다.
    for b in blocks:
        for table in tables_of(b["rows"]):
            ncol = len(di.split_row(table[0][1]))
            for ln, row in table[1:]:
                if len(di.split_row(row)) != ncol:
                    add("DOC-03", "오류", "%d줄" % ln,
                        "표의 칸 수가 머리글과 다르다. 설명 안의 세로줄이 칸을 분할한다",
                        "설명 안 세로줄을 쉼표나 가운뎃점으로 변경한다", ln, row, ln)

    # DOC-04 대표 표시 속성이 정확히 1개가 아니다
    #      통계로만 세면 아무도 보지 않는다. 0개면 무엇으로 보여 줄지 정해지지 않고,
    #      2개 이상이면 반입이 막힌다. 둘 다 문서가 만들어진 뒤에 드러난다.
    #      2건 이상이면 표시한 속성 이름을, 0건이면 머리글을 발췌한다.
    #      변환 스크립트처럼 첫 표만 보고 머리글 별칭과 참 값을 가린다(색인의 title_rows). 규격 검사기의
    #      GOS61006·61007 과 같은 결함으로 합치므로(rule-catalog.md 4절) 두 쪽이 같게 세어야 한다.
    for b in blocks:
        c = idx.element_at(b["line"])
        marked = idx.title_rows(c) if c is not None and c.kind == "개념" else None
        if marked is None or len(marked) == 1:
            continue
        if marked:
            excerpt, at = " · ".join(p.name for p in marked), marked[0].line
        else:
            at, excerpt = c.header_line, lines[c.header_line - 1].strip()
        add("DOC-04", "오류", "%d줄(%s)" % (b["line"], b["name"]),
            "대표 표시 속성이 %d건이다. 개념마다 1건이어야 하며 0건이면 표시값이 정해지지 않고, 2건 이상이면 반입할 수 없다"
            % len(marked),
            "서식 가이드의 대표 표시 속성 규칙에 따라 1건만 지정한다", b["line"], excerpt, at,
            case="2건 이상" if marked else "0건", tag="대표 표시 속성")

    # DOC-05 설명이 아예 없는 개념, 또는 설명 줄은 있으나 변환 스크립트가 설명을 읽지 않는 개념
    #      변환 스크립트는 제목 아래부터 첫 표·제목 줄(#) 앞까지만, 머리가 '설명'·'description' 인 줄만
    #      설명으로 읽는다(색인의 desc). 표나 소제목 뒤의 설명 줄과 '- desc:' 줄은 오류 없이 정의 파일에 옮기지 않아
    #      변환된 개념에 설명이 없다. 이때는 이 검사기가 설명으로 본 줄(여럿이면 마지막 줄)로 짚는다.
    #      다만 DOC-11 소제목 뒤 표가 있는 블록에서 그 소제목을 지우면 설명도 읽히면 DOC-11 행만 낸다
    #      (rule-catalog.md 4절). 한 결함(소제목)을 두 건으로 세지 않기 위해서다.
    unread = idx.unread_tables()
    headed = {id(el) for _, case, el in unread if case == "소제목 뒤 표" and el is not None}
    for b in blocks:
        if not b["desc"]:
            add("DOC-05", "경고", "%d줄(%s)" % (b["line"], b["name"]),
                "설명이 없다. 설명은 임베딩되어 검색에 사용된다", "가이드 형식에 따라 설명을 작성한다",
                b["line"], lines[b["line"] - 1].strip(), b["line"])
            continue
        c = idx.element_at(b["line"])
        if c is not None and c.kind == "개념" and not c.desc:
            if id(c) in headed and idx.desc_without_headings(c)[0]:
                continue
            ln = b["desc_line"]
            add("DOC-05", "경고", "%d줄(%s)" % (ln, b["name"]),
                "설명 줄이 첫 표나 소제목 뒤에 있거나 '- desc:' 형식이라 변환 시 누락된다. 설명은 임베딩되어 검색에 사용된다",
                "설명 줄을 '- 설명:' 형식으로 개념 제목 바로 아래에 둔다", ln, lines[ln - 1].strip(), ln,
                case="읽히지 않는 설명")

    # DOC-06·07 경고문이 한쪽에만 있거나 가리키는 개념을 알 수 없다
    #    경고문의 핵심은 "A 가 아니라 B 를 써야 한다" 이므로 그 자리에서 상대를 뽑는다.
    #    본문에 스쳐 지나간 다른 개념 이름까지 상대로 보면 없는 짝을 만들어 낸다.
    #    이름은 (길이 역순, 이름) 차례로 맞춰 본다. 같은 입력이면 늘 같은 상대가 나온다.
    #    같은 이름의 개념이 여럿이면 블록마다 따로 본다.
    names = sorted({b["name"] for b in blocks}, key=lambda n: (-len(n), n))
    warned = []         # (블록, 경고문 시작, {상대 이름: 경고문 안의 자리}) — 문서 차례
    for b in blocks:
        d = b["desc"] or ""
        base = d.find(mark)
        if base < 0:
            continue
        found = {}
        for m in PAIR.finditer(d, base):
            n = next((n for n in names if n != b["name"] and
                      (m.group(1) == n or m.group(1).startswith(n) or n in m.group(1))), None)
            if n:
                found.setdefault(n, m.start())
        warned.append((b, base, found))
    points_to = {b["line"]: set(found) for b, _, found in warned}

    for b, base, found in warned:
        d = b["desc"]
        for tgt in sorted(found):
            for t in (x for x in blocks if x["name"] == tgt):
                if b["name"] in points_to.get(t["line"], set()):
                    continue
                add("DOC-06", "경고", "개념 '%s'" % tgt,
                    "경고문 단방향: %s → %s 경고는 있으나 %s → %s 경고는 없다. 반대 방향 질의에서 오답이 발생한다"
                    % (b["name"], tgt, tgt, b["name"]),
                    "%s 설명에 경고를 추가하거나, 추가하지 않는 근거를 설계 리포트에 기재한다" % tgt, t["line"],
                    lines[b["desc_line"] - 1].strip(), b["desc_line"])
        if not found:
            add("DOC-07", "경고", "개념 '%s'" % b["name"],
                "경고 기호는 있으나 가리키는 개념을 식별할 수 없다. 가이드 경고문 형식과 다르게 작성된 경우일 수 있다",
                "경고문에 상대 개념 이름이 포함되어 있는지 확인한다", b["line"], lines[b["desc_line"] - 1].strip(),
                b["desc_line"])

    # DOC-21·22 두 개념에 겹친 별칭. 두 개념의 별칭에 같은 낱말이 있거나 한 개념의 별칭이 다른 개념 이름과 같다.
    #      두 개념과 낱말 하나의 짝마다 한 건이고, 서로를 가리키는 경고문(DOC-06 의 points_to)이 있으면 DOC-22 로만 낸다.
    #      별칭이 상대 이름과 같으면 그 별칭을 가진 쪽을, 아니면 문서에서 뒤에 나오는 쪽을 설명 줄로 짚는다.
    #      별칭에 자기 이름을 넣는 것은 스타일 가이드가 권하는 형식이라 겹침이 아니다.
    aliases = [(b, alias_words(b["desc"], alias_mark, mark), word_key(b["name"])) for b in blocks]
    for i, (a, a_words, a_key) in enumerate(aliases):
        for b, b_words, b_key in aliases[i + 1:]:
            mutual = (b["name"] in points_to.get(a["line"], set()) and a["name"] in points_to.get(b["line"], set()))
            for word in sorted((a_words & b_words) | (a_words & {b_key}) | (b_words & {a_key})):
                a_has_b, b_has_a = word == b_key and word in a_words, word == a_key and word in b_words
                if a_has_b != b_has_a:
                    holder, other = (a, b) if a_has_b else (b, a)
                else:
                    holder, other = (b, a) if word in b_words else (a, b)
                line = holder["desc_line"]
                if mutual:
                    add("DOC-22", "확인", "개념 '%s'" % holder["name"],
                        "경고문으로 가른 별칭 겹침(낱말 '%s', 상대 개념 '%s'). 서로를 가리키는 경고문이 있어도 이 낱말로 "
                        "질의하면 두 개념이 함께 후보가 된다" % (word, other["name"]),
                        "두 개념이 다른 대상이면 그대로 둔다", line, lines[line - 1].strip(), line,
                        낱말=word, **{"상대 개념": other["name"], "상대 발췌": lines[other["desc_line"] - 1].strip(),
                                    "상대 발췌 줄": other["desc_line"]})
                else:
                    add("DOC-21", "경고", "개념 '%s'" % holder["name"],
                        "별칭 겹침(낱말 '%s', 상대 개념 '%s'). 이 낱말로 질의하면 두 개념이 함께 후보가 되어 라우팅이 틀릴 수 있다"
                        % (word, other["name"]),
                        "같은 대상이면 별칭을 한 개념에만 남기고, 다른 대상이면 서로를 가리키는 경고문을 넣는다",
                        line, lines[line - 1].strip(), line, 낱말=word, **{"상대 개념": other["name"]})

    # DOC-18 이 스킬 범위 밖 표기가 두 절(Object Type·Link Type) 안에 남은 줄. 셀 수 있는 패턴 둘만 잡고 지우지 않는다.
    #      '[SQL] 줄'은 [SQL] 표지로 시작하는 줄, '원천 괄호'는 '테이블.컬럼' 형식 괄호(SOURCE_PAREN)가 든 줄이다.
    #      범위 밖 절(Meta Type·Object Mapping) 제목은 세지 않는다. 검증만 모드는 수집이 그 절을 떼어 낸 사본으로
    #      검사하고, 스킬이 만든 정의 문서의 범위 밖 절은 --skill-made 표기가 Error 로 센다.
    #      글로 풀어 쓴 원천 언급은 잡지 못한다. 같은 줄을 DOC-01 이 이미 잡았으면 내지 않는다.
    stranded = {f["줄"] for f in findings if f["규칙"] == "DOC-01"}
    inside = False
    for i, line in enumerate(lines):
        key = section_key(line)
        if key is not None:
            inside = key in TWO_SECTIONS
            continue
        ln = i + 1
        if not inside or ln in stranded:
            continue
        if re.match(r"^\s*(?:[-*]\s*)?\[SQL\]", line, re.I):
            case = "[SQL] 줄"
        elif SOURCE_PAREN.search(line):
            case = "원천 괄호"
        else:
            continue
        add("DOC-18", "경고", "%d줄" % ln, "이 스킬 범위 밖 표기가 남아 있다(%s). 지우지 않고 알린다" % case,
            "범위 밖 표기를 지운다. 이 스킬이 만든 정의 문서는 정의 문서 검사기가 되돌려 스킬이 다시 쓰므로 이 지적은 "
            "사람이 준 정의 문서(검증만 모드)에서만 남는다", ln, line.strip(), ln, case=case)

    # DOC-19 같은 두 개념을 같은 두 연결 속성으로 잇는데 이름이 다른 관계. 출발·도착을 맞바꾼 관계도 같은 연결로 본다.
    #      같은 연결을 두 쪽으로 거치면 짝 관계 둘(출발·도착이 같고 방향이 UNIDIRECTIONAL 하나와 REVERSE_DIRECTIONAL 하나)로
    #      두므로(관계 설정 가이드 4.3절, 작업목록 29) 짝 관계 둘뿐인 묶음은 알리지 않는다. 규격 검사기의 GOS61105(관계 완전
    #      중복)는 이름까지 같아야 잡으므로 이름만 다른 관계는 여기서 후보로 알린다. 짝을 가를 때 말고는 방향 칸을 보지 않는다.
    #      관계는 색인이 변환 스크립트처럼 읽은 Link Type 첫 표의 행 가운데 변환 스크립트가 옮기는 행(json 이 있음)이다.
    #      칸이 비었거나 방향을 읽지 못해 옮기지 않는 행은 CNV-01 이 잡으므로 뺀다. 이름이 둘 이상인 묶음의 관계마다 한 건을 낸다.
    groups = {}
    for r in idx.relations:
        if r.json is not None:
            groups.setdefault(frozenset({(r.source, r.source_prop), (r.target, r.target_prop)}), []).append(r)
    for same in groups.values():
        names = sorted({r.name for r in same})
        if len(names) < 2 or pair_only(same):
            continue
        for r in same:
            others = ", ".join("'%s'" % n for n in names if n != r.name)
            swapped = any((o.source, o.target) != (r.source, r.target) for o in same if o.name != r.name)
            add("DOC-19", "확인", "%d줄(%s)" % (r.line, r.name),
                "이름만 다른 중복 관계 후보다. 이 관계와 관계 %s의 두 개념과 연결 속성이 같다(이 관계의 출발(%s.%s)·도착(%s.%s))%s"
                % (others, r.source, r.source_prop, r.target, r.target_prop,
                   ". 출발과 도착을 맞바꾼 관계도 같은 연결로 본다" if swapped else ""),
                "같은 연결이면 관계 하나로 합치고, 거치는 쪽이 둘이면 출발·도착을 같게 둔 정방향 관계와 역방향 관계 하나씩의 짝 "
                "관계로 나눈다. 일부러 나눈 관계면 그대로 둔다",
                r.line, lines[r.line - 1].strip(), r.line)

    # DOC-20 대표 표시 속성(이름)으로 잇는 관계. 양쪽 연결 속성이 모두 그 개념의 식별 속성이 아니고 그 가운데 대표 표시
    #      속성인 쪽이 있으면 관계마다 한 건으로 알린다. 한쪽이 식별 속성이면 다른 쪽은 식별 값을 옮긴 참조 값이라 알리지
    #      않는다(결정 251). 경우 칸은 대표 표시 속성인 쪽이다. 두 표시는 변환 스크립트처럼 첫 표에서 가린다(색인의
    #      title_rows·pk_rows). 도착 쪽이 걸리면 규격 검사기도 코드 없는 경고(SPC-02)를 내므로 수집 스크립트가 경우 칸으로
    #      겹침을 가른다.
    def marked(concept, prop, rows_of):
        return any(p.name == prop for c in idx.find_concepts(concept) for p in rows_of(c) or [])

    for r in idx.relations:
        if r.json is None:
            continue
        if marked(r.source, r.source_prop, idx.pk_rows) or marked(r.target, r.target_prop, idx.pk_rows):
            continue
        src, tgt = marked(r.source, r.source_prop, idx.title_rows), marked(r.target, r.target_prop, idx.title_rows)
        if not (src or tgt):
            continue
        if src and tgt:
            side = "양쪽"
        elif tgt:
            side = "도착 쪽"
        else:
            side = "출발 쪽"
        add("DOC-20", "경고", "%d줄(%s)" % (r.line, r.name),
            "대표 표시 속성으로 잇는 관계다(%s). 연결 속성이 식별 속성이 아니라 이름이 바뀌거나 겹치면 관계가 다른 개체로 "
            "이어지거나 끊긴다" % side,
            "식별 값이 있으면 식별 속성으로 잇고, 없으면 이름으로 이은 까닭을 설계 리포트 7절 연결 근거 칸에 적는다",
            r.line, lines[r.line - 1].strip(), r.line, case=side)

    # DOC-23 이름이 같은 식별 속성을 하나 이상 함께 가졌는데 둘을 잇는 관계가 없는 서로 다른 두 개념. CQ 가 두 개념 사이를 거치지
    #      않으면 관계를 만들지 않으므로(작업목록 33-16 사용자 결정 4) 고칠 결함이 아니라 같은 식별 값으로 두 개념의 개체를 맞출 수
    #      있다는 것을 알린다. 식별 속성은 색인의 pk_rows(변환 스크립트처럼 첫 표), 이름은 word_key 로 견준다. 관계는 변환 스크립트가
    #      옮기는 관계 가운데 두 개념을 출발·도착으로 잇는 것이면 방향과 연결 속성을 보지 않는다. 쌍마다 한 건이고 DOC-21·22 처럼
    #      문서에서 뒤에 나오는 개념의 제목 줄로 짚는다. 발췌는 두 개념의 식별 속성 행이고, 같은 이름이 여럿이면 이름 차례로 첫 이름의 행이다
    linked = {frozenset((r.source, r.target)) for r in idx.relations if r.json is not None}
    keyed = []
    for c in idx.concepts:
        keys = {}
        for p in idx.pk_rows(c) or []:
            keys.setdefault(word_key(p.name), p)
        keyed.append((c, keys))
    for i, (a, a_keys) in enumerate(keyed):
        for b, b_keys in keyed[i + 1:]:
            shared = sorted(set(a_keys) & set(b_keys))
            if not shared or a.name == b.name or frozenset((a.name, b.name)) in linked:
                continue
            word, mine, theirs = " · ".join(shared), b_keys[shared[0]], a_keys[shared[0]]
            add("DOC-23", "확인", "개념 '%s'" % b.name,
                "관계 없이 같은 식별 속성(식별 속성 '%s', 상대 개념 '%s'). 두 개념을 잇는 관계가 없어 같은 식별 값으로 두 개념의 "
                "개체를 맞추는 일이 관계로 드러나지 않는다" % (word, a.name),
                "두 개념 사이를 거치는 CQ가 없으면 그대로 둔다", b.line, lines[mine.line - 1].strip(), mine.line,
                낱말=word, **{"상대 개념": a.name, "상대 발췌": lines[theirs.line - 1].strip(), "상대 발췌 줄": theirs.line})

    # DOC-11 변환되지 않는 표 — 변환 스크립트는 블록마다 첫 표만 읽고(Link Type 은 첫 절의 첫 표만)
    #      첫 표 앞에서 제목 줄(#)을 만나면 그 블록의 표를 하나도 읽지 않는다.
    #      둘째 표는 표마다 머리글 줄로, 소제목 뒤 표는 블록마다 표 읽기를 멈춘 제목 줄로 짚는다.
    #      소제목 뒤 표 때문에 개념 블록에서 나는 변환 오류(속성 표 없음)는 수집 스크립트가 이 행에 합친다.
    for ln, case, _ in unread:
        heading = case == "소제목 뒤 표"
        add("DOC-11", "오류", "%d줄" % ln,
            "블록 제목과 첫 표 사이의 소제목이다. 변환 스크립트가 여기서 표 읽기를 멈춰 블록의 표 전체가 누락된다"
            if heading else "블록 안 둘째 표다. 변환 스크립트가 첫 표만 읽어 표 전체가 누락된다",
            "블록 제목과 첫 표 사이의 소제목 줄을 지운다" if heading
            else "표 내용을 블록의 첫 표나 설명 줄로 옮기고 둘째 표를 지운다",
            ln, lines[ln - 1].strip(), ln, case="소제목 뒤 표" if heading else "둘째 표")

    findings.sort(key=lambda f: (f["규칙"], f["줄"], f["발췌"], f["무엇"]))
    return findings


def skill_made_reason(lines, findings):
    """--skill-made(관문 3, 스킬이 만든 정의 문서)의 사유 줄. 범위 밖 절(## 제목이 OUT_OF_SCOPE 에 드는 절)과
    범위 밖 줄(DOC-18 지적)을 Error 로 센다. 둘 다 0개면 None."""
    sections = sum(1 for line in lines if section_key(line) in OUT_OF_SCOPE)
    rows = sum(1 for f in findings if f["규칙"] == "DOC-18")
    if not (sections or rows):
        return None
    return "스킬이 만든 정의 문서에 범위 밖 절 %d건, 범위 밖 줄 %d건" % (sections, rows)


def skill_made_findings(path):
    """정의 문서의 지적 가운데 --skill-made 검사를 막는 것(Error 와 범위 밖 줄 DOC-18). 범위 밖 절은 지적 행이 없어 들지 않는다.
    ⑦ 출구 관문(D-정의문서)이 이 검사를 돌리므로 fix_plan.py 가 --apply 앞에 고르지 않은 지적을 이 목록으로 찾는다(작업목록 33-13).
    읽지 못하면 di.ReadError, 개념이 없으면 빈 목록이다."""
    lines = di.read_text(path).splitlines()
    blocks = read_blocks(lines)
    if not blocks:
        return []
    findings = check(lines, blocks, di.DefinitionIndex(lines), "⚠")
    return [f for f in findings if f["등급"] == "오류" or f["규칙"] == "DOC-18"]


def write_json(body):
    """--json 결과를 표준 출력에 하나 쓴다. 읽는 쪽이 먼저 닫힌 파이프 같은 쓰기 실패면 표준 오류 한 줄을 내고 False.
    표준 출력을 os.devnull 로 돌려 해석기가 끝날 때 버퍼를 다시 비우다 실패하지 않게 한다."""
    try:
        json.dump(body, sys.stdout, ensure_ascii=False)
        print()
        sys.stdout.flush()
    except OSError as err:      # 읽는 쪽이 먼저 닫힌 파이프 → 종료 코드 4
        print("정의 문서 검사 결과를 내지 못했다: %s" % (err.strerror or err), file=sys.stderr)
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return False
    return True


def unreadable(args, doc, path, problem, detail=""):
    """문서를 읽지 못해 멈춘다. --json 이면 수집 스크립트가 알아볼 형식으로 낸다.
    기존 다섯 칸(읽힘·까닭·문서·경로·문제)은 수집 스크립트가 읽으므로 그대로 두고, 멈춤 목록의 세 칸
    (code·message_ko·model_hint)을 더한다. model_hint 는 읽지 못한 문서 이름을 넣어 그 문서를 고치라고 안내한다."""
    if args.json:
        why = "%s를 읽지 못했다: %s (%s)" % (doc, path, problem)
        if not write_json({"읽힘": False, "까닭": why, "문서": doc, "경로": path, "문제": problem,
                           "code": "DOC_INPUT", "message_ko": why,
                           "model_hint": "%s 경로나 인코딩을 고친 뒤 다시 수행한다" % doc}):
            return EXIT_ENV
    else:
        print("%s를 읽지 못했다: %s (%s)" % (doc, path, problem + (": " + detail if detail else "")),
              file=sys.stderr)
    return 2


def main():
    ap = argparse.ArgumentParser(description="온톨로지 정의 문서에서 변환 스크립트가 오류 없이 빠뜨리거나 잘못 옮기는 줄을 찾는다.")
    ap.add_argument("path")
    ap.add_argument("--warn-mark", default="⚠", help="가이드가 정한 경고 기호 (기본 ⚠)")
    ap.add_argument("--alias-mark", default=ALIAS_MARK,
                    help="가이드가 정한 별칭 표지 (기본 %s). DOC-21·22 가 설명 줄에서 별칭을 읽는다" % ALIAS_MARK)
    ap.add_argument("--skill-made", action="store_true",
                    help="스킬이 1차·수정 차수에서 쓴 정의 문서. 범위 밖 절·줄을 Error로 센다")
    ap.add_argument("--stats", action="store_true",
                    help="통계를 Markdown 표로만 출력한다. 문서에 그대로 붙여 넣는다")
    ap.add_argument("--json", action="store_true",
                    help="검사 결과와 통계를 JSON으로 낸다. 수집 스크립트가 읽는다")
    ap.add_argument("--links", action="store_true",
                    help="연결 덩어리 수와 관계에 이어지지 않은 개념을 Markdown 표로만 출력한다. 검증 리포트 3절에 붙인다")
    args = ap.parse_args()
    if not args.alias_mark:
        ap.error("'--alias-mark'가 비었다")
    if args.links and (args.stats or args.json or args.skill_made):
        ap.error("'--links'는 --stats·--json·--skill-made 와 함께 받지 않는다")
    global JSON_OUT
    JSON_OUT = args.json

    try:
        text = di.read_text(args.path)
    except di.ReadError as e:
        return unreadable(args, "정의 문서", e.path, e.problem, e.detail)
    lines = text.splitlines()
    blocks = read_blocks(lines)

    if not blocks:
        if args.json:  # 기존 다섯 칸은 그대로 두고 읽기 실패 JSON 과 같은 멈춤 목록의 세 칸을 더한다
            why = "Object Type 절에서 개념을 찾지 못했다"
            if not write_json({"읽힘": False, "까닭": why, "문서": "정의 문서", "경로": args.path, "문제": "개념 없음",
                               "code": "DOC_INPUT", "message_ko": why,
                               "model_hint": "정의 문서에 개념 블록이 있는지 확인한 뒤 다시 수행한다"}):
                return EXIT_ENV
        else:
            print("Object Type 절에서 개념을 찾지 못했다. 절 제목을 확인한다.")
        return 2

    if args.links:
        print_links(*link_groups(di.DefinitionIndex(lines)))
        return 0

    st = dict({"차수": file_round(args.path)}, **collect_stats(lines, blocks))
    if args.stats and not args.skill_made:
        print_stats(st, as_markdown=True)
        return 0

    idx = di.DefinitionIndex(lines)
    findings = check(lines, blocks, idx, args.warn_mark, args.alias_mark)
    made = skill_made_reason(lines, findings) if args.skill_made else None
    if args.stats:  # --skill-made 와 함께 받으면 통계 표를 낸 뒤 사유 줄을 표준 오류에 낸다
        print_stats(st, as_markdown=True)
        if made:
            print(made, file=sys.stderr)
        return 1 if made else 0

    # ---- 보고
    errors = [f for f in findings if f["등급"] == "오류"]
    warns = [f for f in findings if f["등급"] == "경고"]
    notes = [f for f in findings if f["등급"] == "확인"]
    failed = bool(errors) or made is not None     # --skill-made 의 범위 밖 절·줄도 Error 로 센다

    if args.json:  # 기존 세 칸(읽힘·통계·걸린 것)과 DOC-10 자리 목록을 두고 멈춤 목록의 세 칸을 더한다
        why = (["정의 문서 검사에서 Error %d건" % len(errors)] if errors else []) + ([made] if made else [])
        if not write_json({"읽힘": True, "통계": st, "걸린 것": findings, "확인 필요 자리": pending_marks(lines, idx),
                           "별칭 표지 찾음": any(args.alias_mark in (b["desc"] or "") for b in blocks),
                           "code": "DOC_ERRORS" if failed else None,
                           "message_ko": ". ".join(why) if why else "정의 문서 검사에서 Error가 없다",
                           "model_hint": "⑧ 걸음 3에서 Error를 고친 뒤 다시 검사한다" if failed else None}):
            return EXIT_ENV
        return 1 if failed else 0

    print("검사 대상: %s   (경고 기호 %s)\n" % (args.path, args.warn_mark))
    print_stats(st, as_markdown=False)
    print()
    if made:
        print("%s\n" % made)

    # 묶음 이름은 규칙 목록의 등급 이름이다. JSON 의 옛 '등급' 칸 값(오류·경고·확인)은 앞 판과 맞추려고 그대로 둔다.
    for kind, group in (("Error", errors), ("Warning", warns), ("Info", notes)):
        if not group:
            continue
        print("%s %d건" % (kind, len(group)))
        for f in group:
            print("  %s  %s  %s" % (f["규칙"], f["위치"], f["무엇"]))
            print("      → %s" % f["어떻게"])
        print()

    if not findings and not made:
        print("변환 때 누락되거나 다른 칸으로 옮겨지는 결함을 찾지 못했다.")
        print("내용이 맞는지는 사람이 본다. 질문이 쓰지 않는 개념, 근거 없이 채운 값 같은 것이다.")
        return 0

    print("Error는 고치고 다시 돌린다. Warning은 확인하고 근거를 리포트에 적는다.")
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:      # 처리하지 못한 예외가 종료 코드 1(Error 있음)로 읽히지 않게 3 으로 끝낸다
        why = "검사하지 않았다: 정의 문서 검사기가 예상하지 못한 오류로 멈췄다(%s: %s)" % (type(e).__name__, e)
        print(why, file=sys.stderr)
        if JSON_OUT:    # 인자 해석이 끝난 뒤의 오류만. 옵션 오류는 argparse 가 2로 끝내고, 인자 해석 전의 예외는 JSON 없이 3
            write_json({"읽힘": False, "code": "SKILL_UNEXPECTED", "message_ko": why,
                        "model_hint": "입력이나 옵션으로 풀리지 않는다. 스크립트를 고치지 말고 사용자에게 알린다"})
        sys.exit(3)
