#!/usr/bin/env python3
"""온톨로지 정의 서식(.md)을 graphio JSON 으로 옮긴다.

표준 라이브러리만 쓴다. 판단하지 않는다. 서식이 적은 것만 옮기고, 문서가 적지 않은
칸은 만들지 않는다. 규격이 요구하는데 문서에 없는 칸은 정해진 규칙으로 채우고 그 사실을
알린다. 규격을 어기는 곳은 고치지 않고 줄 번호와 함께 알린다. 스크립트가 읽지 않은 곳(서식이
받지 않는 표 칸과 '- 키:' 줄, 읽지 않는 표, 네 절이 아닌 ## 절, 첫 ## 앞의 글, 그 밖에 읽지 않는
줄)은 줄 번호와 원문을 함께 알린다. 옮긴 개념·관계·Meta Type·Object Mapping 은 문서 위치와 함께
낸다. 문서 오류로 파일을 쓰지 않을 때 -o 경로에 앞 실행이 쓴 graphio JSON(최상위가 네 키
objectTypes·linkTypes·metaTypes·objectMapping 만 가진 객체이고 네 값이 모두 배열인 JSON)이 있으면
그 폴더의 보관/<날짜>/ 로 옮기고 알린다. 그 밖의 파일은 옮기지 않는다. -o 가 정의 문서와 같은 파일이면
아무 파일도 쓰거나 옮기지 않고 멈춘다.

    python3 build_graphio_json.py 정의.md -o 산출물.json
    python3 build_graphio_json.py 정의.md -o 산출물.json --json   # 결과를 JSON 으로

종료 코드: 0 문서 오류 없음, 1 문서 오류 있음, 2 파일을 읽지 못함 또는 -o 가 정의 문서와 같은 파일임.
"""

import argparse
import colorsys
import datetime
import io
import json
import os
import re
import sys

TOP_KEYS = ("objectTypes", "linkTypes", "metaTypes", "objectMapping")
DATA_TYPES = ("INTEGER", "TEXT", "DATETIME", "FLOAT8", "BOOLEAN", "VECTOR", "UNKNOWN")
DIRECTS = ("UNIDIRECTIONAL", "REVERSE_DIRECTIONAL", "BIDIRECTIONAL")
# 방향 칸에 규격 이름 대신 적어도 되는 표기. 뜻을 정해 주는 것이 아니라
# 문서가 이미 적은 방향을 규격 이름으로 옮기는 것뿐이다.
DIRECT_ALIASES = {
    "→": "UNIDIRECTIONAL", "->": "UNIDIRECTIONAL", "-->": "UNIDIRECTIONAL",
    "=>": "UNIDIRECTIONAL", "⇒": "UNIDIRECTIONAL",
    "단방향": "UNIDIRECTIONAL", "정방향": "UNIDIRECTIONAL", "순방향": "UNIDIRECTIONAL",
    "←": "REVERSE_DIRECTIONAL", "<-": "REVERSE_DIRECTIONAL", "<--": "REVERSE_DIRECTIONAL",
    "<=": "REVERSE_DIRECTIONAL", "⇐": "REVERSE_DIRECTIONAL",
    "역방향": "REVERSE_DIRECTIONAL", "반대방향": "REVERSE_DIRECTIONAL",
    "↔": "BIDIRECTIONAL", "<->": "BIDIRECTIONAL", "<-->": "BIDIRECTIONAL",
    "<=>": "BIDIRECTIONAL", "⇔": "BIDIRECTIONAL",
    "양방향": "BIDIRECTIONAL", "쌍방향": "BIDIRECTIONAL",
}
META_KINDS = ("CUSTOM", "PARSING", "DOC_TYPE")

NAME_RE = re.compile(r"^[a-zA-Z가-힣][a-zA-Z0-9가-힣_]{0,49}$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
ARROW_RE = re.compile(r"\s*(?:←|<-{1,2}|<=)\s*")

# 규격이 colorCode 를 필수로 요구하지만 문서가 적지 않을 수 있다. 문서에 나온 순서대로
# 준다. 색에는 뜻이 없고, 서로 겹치지 않는다.
#
# 앞 12개는 색상환을 30도 안팎으로 고르게 나눈 값이다. 처음 둘은 규격서 예시 값과 같다.
# 13번째부터는 황금각(137.508도)으로 색상을 돌리고 밝기를 번갈아 주어 만든다. 이미 쓴 색과
# 같은 값이 나오면 다음 각도로 넘어가므로 몇 개가 되어도 겹치지 않는다.
PALETTE_HEAD = [
    "#4A90D9", "#F5A623", "#36A186", "#B855CE",
    "#6FA136", "#E25A6F", "#746CD0", "#358D41",
    "#CF59A8", "#D85B31", "#2B8DA1", "#7B4EBC",
]
BASE_HUE = 211.0
GOLDEN_ANGLE = 137.508


def hex_of(hue, sat, light):
    r, g, b = colorsys.hls_to_rgb(hue / 360.0, light / 100.0, sat / 100.0)
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def next_color(index, used):
    """문서에 나온 순서대로 색 하나를 돌려준다. used 에 있는 색은 주지 않는다."""
    if index < len(PALETTE_HEAD) and PALETTE_HEAD[index] not in used:
        return PALETTE_HEAD[index]
    step = max(index - len(PALETTE_HEAD), 0)
    for _ in range(1000):
        hue = (BASE_HUE + GOLDEN_ANGLE * (step + 1)) % 360
        sat, light = (58, 46) if step % 2 == 0 else (52, 62)
        candidate = hex_of(hue, sat, light)
        if candidate not in used:
            return candidate
        step += 1
    return "#4A90D9"

TRUE_CELLS = {"o", "y", "yes", "true", "v", "✓", "✔", "예", "○", "●"}
FALSE_CELLS = {"", "-", "n", "no", "false", "아니오", "아니요", "아님", "부",
               "x", "×", "✕", "✗"}
# 숫자 0 은 영문 O 의 오타일 수도 있고 "없음"의 뜻일 수도 있다. 문서가 정할 일이라 알린다.
AMBIGUOUS_CELLS = {"0"}

SECTIONS = {
    "objecttype": "objectTypes", "오브젝트타입": "objectTypes",
    "linktype": "linkTypes", "링크타입": "linkTypes",
    "metatype": "metaTypes", "메타타입": "metaTypes",
    "objectmapping": "objectMapping", "오브젝트매핑": "objectMapping",
}

# 표 머리글 별칭. 서식이 한글로 적히지만 영문 머리글도 받는다.
COL = {
    "prop_name": ("속성", "속성명", "property", "name", "이름"),
    "prop_type": ("데이터타입", "타입", "datatype", "type"),
    "prop_desc": ("설명", "description", "desc"),
    "prop_pk": ("pk", "primarykey", "식별", "식별속성"),
    "prop_title": ("title", "titlekey", "대표", "대표표시"),
    "lt_name": ("관계이름", "이름", "name", "관계"),
    "lt_src": ("source", "소스", "시작"),
    "lt_srcp": ("source속성", "소스속성", "sourceproperty", "시작속성"),
    "lt_tgt": ("target", "타깃", "타겟", "도착"),
    "lt_tgtp": ("target속성", "타깃속성", "타겟속성", "targetproperty", "도착속성"),
    "lt_direct": ("방향", "direct"),
    "lt_desc": ("설명", "description"),
    "mt_name": ("컬럼", "컬럼명", "column", "name", "이름"),
    "mt_type": ("데이터타입", "타입", "datatype", "type"),
    "mt_raw": ("원천컬럼명", "원천컬럼", "rawdatapropertyname", "raw"),
    "mt_desc": ("설명", "description"),
    "om_otp": ("objecttype속성", "개념속성", "objecttypepropertyname"),
    "om_mtp": ("metatype컬럼", "데이터컬럼", "metatypepropertyname"),
}

BULLET = {
    "desc": ("설명", "description"),
    "color": ("색", "색상", "colorcode", "color"),
    "public": ("공개", "공개여부", "ispublic"),
    "kind": ("종류", "metatypekind", "kind"),
}

# 읽지 않은 표를 알리는 글. 문서 오류가 아니므로 파일은 쓴다.
BLOCK_TABLE_UNREAD = ("### %s 항목의 이 표를 읽지 않았다. 항목마다 제목 아래 다른 제목 줄보다 앞에 놓인 첫 표 하나만 읽는다. "
                      "이 표의 내용은 파일에 담기지 않는다.")
LINK_TABLE_UNREAD = ("Link Type 절의 이 표를 읽지 않았다. 첫 Link Type 절에서 제목 아래 다른 제목 줄보다 앞에 놓인 첫 표 하나만 읽는다. "
                     "이 표의 관계는 파일에 담기지 않는다.")
# 읽은 줄과 이미 알린 줄을 뺀 나머지 글 줄을 알리는 글. 문서 오류가 아니므로 파일은 쓴다.
BEFORE_FIRST_UNREAD = "첫 ## 제목 앞의 글이라 읽지 않았다. 이 글은 파일에 담기지 않는다."
OTHER_SECTION_UNREAD = ("네 절(Object Type·Link Type·Meta Type·Object Mapping)의 제목이 아닌 ## 절이라 읽지 않았다. "
                        "이 절의 내용은 파일에 담기지 않는다.")
AFTER_TABLE_UNREAD = ("### %s 항목에서 표 뒤에 적은 줄이라 읽지 않았다. 표 뒤에 적은 '- 키:' 줄도 읽지 않는다. "
                      "이 줄의 내용은 파일에 담기지 않는다.")
NOT_FORMAT_UNREAD = "### %s 항목에서 '- 키: 값' 줄도 표도 아닌 줄이라 읽지 않았다. 이 줄의 내용은 파일에 담기지 않는다."
AFTER_HEADING_UNREAD = ("### %s 항목에서 다른 제목 줄(#으로 시작하는 줄)과 그 뒤에 적은 줄이라 읽지 않았다. "
                        "다른 제목 줄 뒤에 적은 '- 키:' 줄도 읽지 않는다. 이 줄의 내용은 파일에 담기지 않는다.")
PREAMBLE_UNREAD = "## %s 절에서 첫 ### 항목 앞에 적은 줄이라 읽지 않았다. 이 줄의 내용은 파일에 담기지 않는다."
LINK_OTHER_UNREAD = "Link Type 절에서 읽는 첫 표가 아닌 줄이라 읽지 않았다. 이 줄의 내용은 파일에 담기지 않는다."

BREAK_RE = re.compile(r"^\s*([-*_])(?:\s*\1){2,}\s*$")


def norm(text):
    return re.sub(r"[\s\-_·.]", "", (text or "")).lower()


def is_text(line):
    """글이 있는 줄인지 본다. 빈 줄과 구분선(---, ***, ___)은 글이 없다."""
    return bool(line.strip()) and not BREAK_RE.match(line)


def span(first, last):
    return "%d줄" % first if first == last else "%d~%d줄" % (first, last)


class Findings:
    def __init__(self, lines):
        self.lines = lines
        self.items = []
        # 문서에 있지만 스크립트가 읽지 않아 파일에 담기지 않는 것. 리포트 6절 재료라 items(5절·4절 재료)와 따로 둔다.
        self.unread_items = []
        # 스크립트가 읽었거나 이미 알린 줄의 번호(1부터 센다). 남은 글 줄은 note_unread_lines() 가 알린다.
        self.seen = set()

    def error(self, where, message, fix=None):
        self.items.append({"level": "error", "where": where, "message": message, "fix": fix})

    def filled(self, where, message):
        self.items.append({"level": "filled", "where": where, "message": message, "fix": None})

    def unread(self, where, message, numbers):
        """읽지 않은 곳을 알린다. numbers 는 그 곳의 줄 번호이고, 빈 줄을 뺀 원문을 함께 담는다."""
        numbers = sorted(set(numbers))
        self.seen.update(numbers)
        self.unread_items.append({"where": where, "message": message,
                                  "lines": [{"line": n, "text": self.lines[n - 1].rstrip()}
                                            for n in numbers if self.lines[n - 1].strip()]})

    def mark(self, numbers):
        self.seen.update(numbers)

    def count(self, level):
        return sum(1 for f in self.items if f["level"] == level)


# ------------------------------------------------------------------ 표 읽기

def is_separator(row):
    return bool(row) and all(re.fullmatch(r":?-{1,}:?", c.strip() or "-") for c in row)


def split_row(line):
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip() for c in body.split("|")]


def read_table(lines, start):
    """start 줄부터 표 하나를 읽는다. (머리글, 머리글 줄번호, 데이터행, 다음 줄번호) 를 돌려준다."""
    i = start
    while i < len(lines) and not lines[i].strip().startswith("|"):
        if lines[i].strip().startswith("#"):
            return None, None, [], i
        i += 1
    if i >= len(lines):
        return None, None, [], i
    header, header_line = split_row(lines[i]), i + 1
    i += 1
    if i < len(lines) and lines[i].strip().startswith("|") and is_separator(split_row(lines[i])):
        i += 1
    rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        cells = split_row(lines[i])
        if not is_separator(cells) and any(c for c in cells):
            rows.append((i + 1, cells))
        i += 1
    return header, header_line, rows, i


def table_starts(lines, start, end):
    """start~end 사이에서 표가 시작하는 줄의 번호(0부터 셈)를 모두 돌려준다."""
    return [i for i in range(start, min(end, len(lines)))
            if lines[i].strip().startswith("|") and (i == 0 or not lines[i - 1].strip().startswith("|"))]


def note_unread_tables(lines, start, end, read_line, message, find):
    """읽은 표(머리글 줄 read_line) 밖의 표를 줄 번호로 알린다."""
    for i in table_starts(lines, start, end):
        if i + 1 != read_line:
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            find.unread("%d줄" % (i + 1), message, range(i + 1, j + 1))


def mark_table(header, header_line, table_end, find):
    """읽은 표의 줄(머리글 줄부터 table_end 줄까지)을 읽은 줄로 적는다."""
    if header is not None:
        find.mark(range(header_line, table_end + 1))


def note_unread_cells(header, header_line, rows, ci, label, find):
    """읽은 표에서 옮기지 않는 칸을 알린다. ci 는 COL 키 -> 칸 번호다."""
    used = {idx for idx in ci.values() if idx is not None}
    for idx, name in enumerate(header):
        if idx in used:
            continue
        numbers = [header_line] + [lineno for lineno, cells in rows if cell(cells, idx)]
        same = [k for k in ci if norm(name) in {norm(a) for a in COL[k]}]
        if name and same:
            find.unread("%d줄" % header_line, "%s 표의 '%s' 칸은 앞의 '%s' 칸과 뜻이 같아 읽지 않았다. 이 칸의 값은 파일에 담기지 않는다."
                        % (label, name, header[ci[same[0]]]), numbers)
        elif name:
            find.unread("%d줄" % header_line, "%s 표의 '%s' 칸은 머리글 별칭에 없어 읽지 않았다. 이 칸의 값은 파일에 담기지 않는다."
                        % (label, name), numbers)
        elif len(numbers) > 1:
            find.unread("%d줄" % header_line, "%s 표의 %d번째 칸은 머리글이 비어 있어 읽지 않았다. 이 칸의 값은 파일에 담기지 않는다."
                        % (label, idx + 1), numbers)
    for lineno, cells in rows:
        for idx in range(len(header), len(cells)):
            if cells[idx]:
                find.unread("%d줄" % lineno, "%s 표의 이 행은 머리글보다 칸이 많아 %d번째 칸의 값 '%s' 을 읽지 않았다."
                            % (label, idx + 1, cells[idx]), [lineno])


def column_index(header, keys):
    """머리글에서 별칭에 맞는 칸 번호를 찾는다. 없으면 None."""
    wanted = {norm(k) for k in keys}
    for idx, cell in enumerate(header or []):
        if norm(cell) in wanted:
            return idx
    return None


def cell(cells, idx):
    if idx is None or idx >= len(cells):
        return ""
    return cells[idx].strip()


def read_flag(value, where, column, find):
    v = norm(value)
    if v in TRUE_CELLS:
        return True
    if v in FALSE_CELLS:
        return False
    if v in AMBIGUOUS_CELLS:
        find.error(where, "%s 칸의 값 %r 이 영문 O 인지 숫자 0 인지 가릴 수 없다." % (column, value),
                   "표시하려면 O, 비우려면 빈칸으로 둔다.")
        return False
    find.error(where, "%s 칸의 값 %r 을 참·거짓으로 읽을 수 없다." % (column, value),
               "표시하려면 O, 비우려면 빈칸으로 둔다.")
    return False


def read_direct(value):
    """방향 칸을 규격의 direct 값으로 옮긴다. 읽을 수 없으면 None 을 준다."""
    raw = (value or "").strip()
    long_name = raw.upper().replace("-", "_")
    if long_name in DIRECTS:
        return long_name
    return DIRECT_ALIASES.get(re.sub(r"\s", "", raw))


def read_bullets(lines, start, find=None, title=None, accepted=tuple(BULLET)):
    """### 제목 아래의 '- 키: 값' 줄을 모은다.

    find 를 주면 accepted 에 없는 키의 줄과, 같은 키가 뒤에 다시 나와 값을 읽지 않은 앞 줄을 알리고,
    읽은 줄을 읽은 줄로 적는다.
    """
    out, seen, i = {}, {}, start
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("#") or s.startswith("|"):
            break
        m = re.match(r"^[-*]\s*([^:：]+)[:：]\s*(.*)$", s)
        if m:
            raw, value = m.group(1).strip(), m.group(2).strip()
            canon = next((c for c, aliases in BULLET.items() if norm(raw) in {norm(a) for a in aliases}), None)
            if canon is None or canon not in accepted:
                if find:
                    find.unread("%d줄" % (i + 1), "### %s 의 '- %s:' 줄은 이 절에서 받는 키가 아니어서 읽지 않았다. "
                                "이 줄의 값은 파일에 담기지 않는다." % (title, raw), [i + 1])
            else:
                if find and canon in seen:
                    find.unread("%d줄" % seen[canon][0], "### %s 의 '- %s:' 줄은 %d줄에 같은 뜻의 줄이 다시 나와 읽지 않았다. "
                                "뒤에 적은 줄의 값을 쓴다." % (title, seen[canon][1], i + 1), [seen[canon][0]])
                if find:
                    find.mark([i + 1])
                out[canon] = value
                seen[canon] = (i + 1, raw)
        i += 1
    return out


# --------------------------------------------------------------- 문서 나누기

def split_sections(lines, find):
    """## 절과 그 안의 ### 항목으로 나눈다. 네 절의 ## 제목과 그 안의 ### 제목은 읽은 줄로 적는다.

    Link Type 절의 ### 제목은 항목으로 읽지 않으므로 읽은 줄로 적지 않는다.
    """
    sections, current = {}, None
    for i, line in enumerate(lines):
        m = re.match(r"^##\s+(?!#)(.+?)\s*$", line)
        if m:
            key = SECTIONS.get(norm(m.group(1)))
            current = key
            if key:
                find.mark([i + 1])
                sections.setdefault(key, [])
            continue
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m and current:
            sections[current].append({"title": m.group(1).strip(), "line": i + 1, "start": i + 1})
            if current != "linkTypes":
                find.mark([i + 1])
    return sections


def note_unread_lines(lines, sections, find):
    """읽은 줄과 이미 알린 줄을 뺀 나머지 글 줄을 알린다.

    첫 ## 앞의 글과 네 절이 아닌 ## 절은 통째로 한 건씩 알린다. 네 절 안에서 남은 줄은 같은 ### 항목이나
    같은 절 머리에서 빈 줄·구분선만 사이에 둔 줄 가운데 알림 까닭(메시지)이 같은 줄끼리 묶어 알린다.
    """
    heads = [i for i, line in enumerate(lines) if section_title(line) is not None]
    bounds = list(zip([0] + heads, heads + [len(lines)]))
    entries = {e["line"]: e for key, es in sections.items() if key != "linkTypes" for e in es}
    for start, end in bounds:
        title = section_title(lines[start]) if start in heads else None
        key = SECTIONS.get(norm(title)) if title is not None else None
        if key is None:
            texts = [n for n in range(start + 1, end + 1) if is_text(lines[n - 1])]
            if not texts:
                continue
            numbers = range(start + 1 if title is not None else texts[0], texts[-1] + 1)
            if title is None:
                find.unread(span(texts[0], texts[-1]), BEFORE_FIRST_UNREAD, numbers)
            else:
                find.unread("%s (## %s)" % (span(start + 1, texts[-1]), title), OTHER_SECTION_UNREAD, numbers)
            continue
        group, entry, heading = None, None, None
        for n in range(start + 2, end + 1):
            if n in entries:
                entry, group, heading = entries[n], _flush(group, find), None
                continue
            # '- 키:' 줄과 표는 항목 제목 뒤 첫 '#' 줄 앞에서만 읽힌다(read_bullets·read_table)
            if entry is not None and heading is None and lines[n - 1].strip().startswith("#"):
                heading = n
            if not is_text(lines[n - 1]):
                continue
            if n in find.seen:
                group = _flush(group, find)
                continue
            if entry is not None:
                if entry.get("table_end") is not None and n > entry["table_end"]:
                    message = AFTER_TABLE_UNREAD % entry["title"]
                elif heading is not None:
                    message = AFTER_HEADING_UNREAD % entry["title"]
                else:
                    message = NOT_FORMAT_UNREAD % entry["title"]
            elif key == "linkTypes":
                message = LINK_OTHER_UNREAD
            else:
                message = PREAMBLE_UNREAD % title
            if group is not None and group[0] == message:
                group[1].append(n)
            else:
                _flush(group, find)
                group = (message, [n])
        _flush(group, find)


def _flush(group, find):
    """note_unread_lines() 가 모은 줄 묶음 하나를 알리고 빈 묶음을 돌려준다."""
    if group is not None:
        message, numbers = group
        find.unread(span(numbers[0], numbers[-1]), message, numbers)
    return None


def section_title(line):
    """'## 제목' 줄이면 제목을, 아니면 None 을 돌려준다."""
    m = re.match(r"^##\s+(?!#)(.+?)\s*$", line)
    return m.group(1) if m else None


def section_bounds(lines, start):
    """### 항목 하나가 끝나는 줄을 찾는다."""
    i = start
    while i < len(lines) and not re.match(r"^#{2,3}\s+(?!#)", lines[i]):
        i += 1
    return i


# ------------------------------------------------------------------- 옮기기

def element_of_object_type(ot, entry):
    props = ot["properties"]
    return {"name": ot["name"], "line": entry["line"],
            "titleKeys": [p["name"] for p in props if p.get("isTitleKey")],
            "primaryKeys": [p["name"] for p in props if p.get("isPrimaryKey")],
            "properties": [p["name"] for p in props]}


def build_object_types(lines, entries, find):
    """개념을 옮긴다. (Object Type 목록, 같은 차례의 문서 위치 목록) 을 돌려준다."""
    out, elements = [], []
    # 색이 같은지는 대소문자를 가리지 않고 본다. 스크립트가 주는 색은 대문자다.
    used_colors = {c.upper() for c in (read_bullets(lines, e["start"]).get("color", "") for e in entries)
                   if COLOR_RE.match(c or "")}
    for entry in entries:
        name, where = entry["title"], "%d줄 (### %s)" % (entry["line"], entry["title"])
        end = section_bounds(lines, entry["start"])
        body = lines[:end]
        bullets = read_bullets(lines, entry["start"], find, name, ("desc", "color", "public"))
        header, header_line, rows, table_end = read_table(body, entry["start"])
        mark_table(header, header_line, table_end, find)
        entry["table_end"] = table_end if header is not None else None
        note_unread_tables(lines, entry["start"], end, header_line, BLOCK_TABLE_UNREAD % name, find)

        if not NAME_RE.match(name):
            find.error(where, "Object Type 이름 %r 이 규격 형식을 어긴다." % name,
                       "영문·한글로 시작하고 영문·숫자·한글·밑줄만, 50자까지. 문서에서 고친다.")

        ot = {"name": name}
        if bullets.get("desc"):
            ot["description"] = bullets["desc"]

        color = bullets.get("color", "")
        if color:
            if COLOR_RE.match(color):
                ot["colorCode"] = color
            else:
                find.error(where, "색 %r 이 #RRGGBB 형식이 아니다." % color, "문서에서 고친다.")
                ot["colorCode"] = next_color(len(out), used_colors)
                used_colors.add(ot["colorCode"])
        else:
            ot["colorCode"] = next_color(len(out), used_colors)
            used_colors.add(ot["colorCode"])
            find.filled(where, "문서에 색이 없어 규격 필수값을 채웠다 (%s). 뜻은 없고 다른 색과 겹치지 않는다."
                        % ot["colorCode"])

        if bullets.get("public"):
            ot["isPublic"] = read_flag(bullets["public"], where, "공개", find)

        if not rows:
            find.error(where, "속성 표가 없다. 규격이 속성을 1건 이상 요구한다.",
                       "속성 표를 문서에 적는다.")
            ot["properties"] = []
            out.append(ot)
            elements.append(element_of_object_type(ot, entry))
            continue

        ci = {k: column_index(header, COL[k]) for k in
              ("prop_name", "prop_type", "prop_desc", "prop_pk", "prop_title")}
        if ci["prop_name"] is None or ci["prop_type"] is None:
            find.error(where, "속성 표에 '속성' 또는 '데이터 타입' 머리글이 없다.",
                       "서식의 표 머리글을 그대로 쓴다.")
        note_unread_cells(header, header_line, rows, ci, "### %s 속성" % name, find)

        props = []
        for lineno, cells in rows:
            rwhere = "%d줄" % lineno
            pname = cell(cells, ci["prop_name"])
            if not pname:
                find.error(rwhere, "속성 이름이 비어 있다.", "문서에서 채운다.")
                continue
            dtype = cell(cells, ci["prop_type"]).upper()
            if dtype not in DATA_TYPES:
                find.error(rwhere, "%s 의 데이터 타입 %r 이 7종에 없다." % (pname, dtype or ""),
                           "INTEGER·TEXT·DATETIME·FLOAT8·BOOLEAN·VECTOR·UNKNOWN 중에서 문서에 적는다.")
                dtype = None
            # 키 순서를 규격서 예시와 맞춘다 — 반출물과 나란히 놓고 볼 수 있게.
            prop = {"name": pname}
            if dtype:
                prop["dataType"] = dtype
            prop["orderNo"] = len(props) + 1
            pdesc = cell(cells, ci["prop_desc"])
            if pdesc:
                prop["description"] = pdesc
            prop["isTitleKey"] = read_flag(cell(cells, ci["prop_title"]), rwhere, "Title", find) \
                if ci["prop_title"] is not None else False
            prop["isPrimaryKey"] = read_flag(cell(cells, ci["prop_pk"]), rwhere, "PK", find) \
                if ci["prop_pk"] is not None else False
            props.append(prop)

        ot["properties"] = props
        out.append(ot)
        elements.append(element_of_object_type(ot, entry))
    return out, elements


def build_link_types(lines, sections, find):
    """첫 Link Type 절의 첫 표 하나를 읽는다. 그 밖의 Link Type 절에 있는 표는 줄 번호로 알린다.

    (Link Type 목록, 같은 차례의 문서 위치 목록) 을 돌려준다.
    """
    out, elements = [], []
    heads = [i for i, line in enumerate(lines) if SECTIONS.get(norm(section_title(line))) == "linkTypes"]
    if not heads:
        return out, elements
    header, header_line, rows, table_end = read_table(lines, heads[0] + 1)
    mark_table(header, header_line, table_end, find)
    for h in heads:
        end = next((i for i in range(h + 1, len(lines)) if section_title(lines[i]) is not None), len(lines))
        note_unread_tables(lines, h + 1, end, header_line, LINK_TABLE_UNREAD, find)
    if not rows:
        return out, elements

    ci = {k: column_index(header, COL[k]) for k in
          ("lt_name", "lt_src", "lt_srcp", "lt_tgt", "lt_tgtp", "lt_direct", "lt_desc")}
    note_unread_cells(header, header_line, rows, ci, "Link Type", find)
    for lineno, cells in rows:
        where = "%d줄" % lineno
        name = cell(cells, ci["lt_name"])
        src, srcp = cell(cells, ci["lt_src"]), cell(cells, ci["lt_srcp"])
        tgt, tgtp = cell(cells, ci["lt_tgt"]), cell(cells, ci["lt_tgtp"])
        direct_raw = cell(cells, ci["lt_direct"])

        missing = [label for label, value in
                   (("관계 이름", name), ("source", src), ("source 속성", srcp),
                    ("target", tgt), ("target 속성", tgtp), ("방향", direct_raw)) if not value]
        if missing:
            find.error(where, "%s 칸이 비어 있어 이 관계를 만들 수 없다." % ", ".join(missing),
                       "문서에서 채운다. 규격이 관계에 양쪽 조인 속성과 방향을 요구한다.")
            continue
        direct = read_direct(direct_raw)
        if direct is None:
            find.error(where, "방향 %r 을 3종 중 하나로 읽을 수 없다." % direct_raw,
                       "UNIDIRECTIONAL(→·단방향) · REVERSE_DIRECTIONAL(←·역방향) · "
                       "BIDIRECTIONAL(↔·양방향) 중에서 문서에 적는다.")
            continue

        lt = {"name": name, "sourceObjectTypeName": src, "sourcePropertyName": srcp,
              "targetObjectTypeName": tgt, "targetPropertyName": tgtp, "direct": direct}
        desc = cell(cells, ci["lt_desc"])
        if desc:
            lt["description"] = desc
        out.append(lt)
        elements.append({"name": name, "line": lineno, "source": src, "target": tgt, "direct": direct})
    return out, elements


def build_meta_types(lines, entries, find):
    """데이터 구조를 옮긴다. (Meta Type 목록, 같은 차례의 문서 위치 목록) 을 돌려준다."""
    out, elements = [], []
    for entry in entries:
        name, where = entry["title"], "%d줄 (### %s)" % (entry["line"], entry["title"])
        end = section_bounds(lines, entry["start"])
        bullets = read_bullets(lines, entry["start"], find, name, ("desc", "kind"))
        header, header_line, rows, table_end = read_table(lines[:end], entry["start"])
        mark_table(header, header_line, table_end, find)
        entry["table_end"] = table_end if header is not None else None
        note_unread_tables(lines, entry["start"], end, header_line, BLOCK_TABLE_UNREAD % name, find)

        mt = {"name": name}
        if bullets.get("desc"):
            mt["description"] = bullets["desc"]
        kind = (bullets.get("kind") or "").upper()
        if kind:
            if kind in META_KINDS:
                mt["metaTypeKind"] = kind
            else:
                find.error(where, "종류 %r 이 3종에 없다." % kind,
                           "CUSTOM·PARSING·DOC_TYPE 중에서 문서에 적는다.")

        props = []
        if rows:
            ci = {k: column_index(header, COL[k]) for k in
                  ("mt_name", "mt_type", "mt_raw", "mt_desc")}
            note_unread_cells(header, header_line, rows, ci, "### %s 컬럼" % name, find)
            for lineno, cells in rows:
                cname = cell(cells, ci["mt_name"])
                if not cname:
                    find.error("%d줄" % lineno, "컬럼 이름이 비어 있다.", "문서에서 채운다.")
                    continue
                ctype = cell(cells, ci["mt_type"]).upper()
                if ctype not in DATA_TYPES:
                    find.error("%d줄" % lineno,
                               "%s 의 데이터 타입 %r 이 7종에 없다." % (cname, ctype or ""),
                               "7종 중에서 문서에 적는다.")
                    continue
                prop = {"name": cname, "dataType": ctype}
                raw = cell(cells, ci["mt_raw"])
                if raw:
                    prop["rawDataPropertyName"] = raw
                cdesc = cell(cells, ci["mt_desc"])
                if cdesc:
                    prop["description"] = cdesc
                props.append(prop)
        if props:
            mt["properties"] = props
        out.append(mt)
        elements.append({"name": name, "line": entry["line"], "columns": [p["name"] for p in props]})
    return out, elements


def build_object_mapping(lines, entries, find):
    """데이터 연결을 옮긴다. (Object Mapping 목록, 같은 차례의 문서 위치 목록) 을 돌려준다."""
    out, elements = [], []
    for entry in entries:
        title, where = entry["title"], "%d줄 (### %s)" % (entry["line"], entry["title"])
        end = section_bounds(lines, entry["start"])
        parts = ARROW_RE.split(title)
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            find.error(where, "제목이 'Object Type 이름 ← Meta Type 이름' 형식이 아니다.",
                       "서식대로 화살표로 두 이름을 잇는다.")
            # 이 항목은 통째로 만들지 않고 이 오류가 알리므로, 안의 줄을 읽지 않은 곳으로 따로 알리지 않는다.
            find.mark(range(entry["line"], end + 1))
            continue
        ot_name, mt_name = parts[0].strip(), parts[1].strip()
        read_bullets(lines, entry["start"], find, title, ())
        header, header_line, rows, table_end = read_table(lines[:end], entry["start"])
        mark_table(header, header_line, table_end, find)
        entry["table_end"] = table_end if header is not None else None
        note_unread_tables(lines, entry["start"], end, header_line, BLOCK_TABLE_UNREAD % title, find)
        if not rows:
            find.error(where, "속성 매핑 표가 없어 이 연결을 만들 수 없다.",
                       "규격이 속성 매핑을 1건 이상 요구한다. 문서에 표를 적는다.")
            continue

        ci = {k: column_index(header, COL[k]) for k in ("om_otp", "om_mtp")}
        if ci["om_otp"] is None or ci["om_mtp"] is None:
            find.error(where, "속성 매핑 표에 'Object Type 속성' 또는 'Meta Type 컬럼' 머리글이 없어 이 연결을 만들 수 없다.",
                       "서식의 표 머리글을 그대로 쓴다.")
            continue
        note_unread_cells(header, header_line, rows, ci, "### %s 속성 매핑" % title, find)
        pms = []
        for lineno, cells in rows:
            a, b = cell(cells, ci["om_otp"]), cell(cells, ci["om_mtp"])
            if not a or not b:
                find.error("%d줄" % lineno, "속성 매핑의 한쪽이 비어 있다.", "문서에서 채운다.")
                continue
            pms.append({"objectTypePropertyName": a, "metaTypePropertyName": b})
        if pms:
            out.append({"objectTypeName": ot_name, "metaTypeName": mt_name,
                        "propertyMappings": pms})
            elements.append({"objectTypeName": ot_name, "metaTypeName": mt_name, "line": entry["line"],
                             "pairs": [{"property": p["objectTypePropertyName"], "column": p["metaTypePropertyName"]}
                                       for p in pms]})
    return out, elements


# --------------------------------------------------------------------- 출력

def render_elements(elements):
    """옮긴 개념·관계·Meta Type·Object Mapping 을 리포트 1·2·3절에 옮겨 적을 수 있게 하나씩 낸다."""
    joined = lambda names: ", ".join(names) if names else "없음"
    out = []
    blocks = (("objectTypes", "옮긴 개념", "리포트 1절"), ("linkTypes", "옮긴 관계", "리포트 2절"),
              ("metaTypes", "옮긴 Meta Type", "리포트 3절"), ("objectMapping", "옮긴 Object Mapping", "리포트 3절"))
    for key, label, section in blocks:
        items = elements[key]
        if not items:
            out += ["%s 0개 (%s에 「없음」을 적는다)" % (label, section), ""]
            continue
        out.append("%s %d개 (%s에 적는다)" % (label, len(items), section))
        for i, e in enumerate(items):
            path = "%s[%d]" % (key, i)
            if key == "objectTypes":
                out += ["  %s  %d줄 (### %s)" % (path, e["line"], e["name"]),
                        "      대표 표시 속성: %s" % joined(e["titleKeys"]),
                        "      식별 속성: %s" % joined(e["primaryKeys"]),
                        "      속성: %s" % joined(e["properties"])]
            elif key == "linkTypes":
                out += ["  %s  %d줄  %s" % (path, e["line"], e["name"]),
                        "      source: %s · target: %s · 방향: %s" % (e["source"], e["target"], e["direct"])]
            elif key == "metaTypes":
                out += ["  %s  %d줄 (### %s)" % (path, e["line"], e["name"]),
                        "      컬럼: %s" % joined(e["columns"])]
            else:
                out += ["  %s  %d줄" % (path, e["line"]),
                        "      개념 ← Meta Type: %s ← %s" % (e["objectTypeName"], e["metaTypeName"]),
                        "      속성 ← 컬럼: %s" % joined(["%s ← %s" % (p["property"], p["column"]) for p in e["pairs"]])]
        out.append("")
    return out


def render(doc, elements, find, md_path, out_path, archived):
    lines = ["온톨로지 정의 서식 옮기기 — %s" % md_path, ""]
    lines.append("  Object Type %d개 · Link Type %d개 · Meta Type %d개 · Object Mapping %d개"
                 % (len(doc["objectTypes"]), len(doc["linkTypes"]),
                    len(doc["metaTypes"]), len(doc["objectMapping"])))
    lines.append("")

    errors = [f for f in find.items if f["level"] == "error"]
    filled = [f for f in find.items if f["level"] == "filled"]
    unread = find.unread_items

    if errors:
        lines.append("문서 오류 %d건 (문서를 고쳐야 한다. 리포트 5절에 적는다)" % len(errors))
        for f in errors:
            lines.append("  %s  %s" % (f["where"], f["message"]))
            if f["fix"]:
                lines.append("      → %s" % f["fix"])
        lines.append("")
    if filled and not errors:
        lines.append("규격 필수값을 채운 곳 %d건 (리포트 4절에 적는다)" % len(filled))
        for f in filled:
            lines.append("  %s  %s" % (f["where"], f["message"]))
        lines.append("")
    if unread:
        lines.append("스크립트가 읽지 않은 곳 %d건 (문서 오류가 아니다. 리포트 6절에 적는다)" % len(unread))
        for f in unread:
            lines.append("  %s  %s" % (f["where"], f["message"]))
            for ln in f["lines"]:
                lines.append("      원문 %d줄  %s" % (ln["line"], ln["text"]))
        lines.append("")
    if errors:
        lines.append("문서 오류가 있어 JSON 파일을 쓰지 않으므로 옮긴 개념·관계·데이터 구조와 채운 규격 필수값은 없다. "
                     "리포트 1·2·3·4절에 「없음」을 적는다.")
        lines.append("")
    else:
        lines += render_elements(elements)

    if archived:
        lines.append("앞 실행이 쓴 JSON 을 옮겼다: %s → %s (이번 문서로 만든 파일이 아니어서 그 경로에 두지 않는다)"
                     % (archived["from"], archived["to"]))
    if out_path:
        lines.append("파일을 썼다: %s" % out_path)
    if errors:
        lines.append("결과: 문서 오류 %d건. 문서를 고친 뒤 다시 돌린다." % len(errors))
    else:
        lines.append("결과: 문서 오류 없음. 이어서 validate_graphio_json.py 로 규격을 확인한다.")
    return "\n".join(lines)


def written_by_converter(path):
    """path 가 이 스크립트가 쓰는 모양의 graphio JSON 인지 본다. 최상위가 네 키만 가진 객체이고 네 값이 모두 배열이면 그렇다."""
    try:
        with io.open(path, encoding="utf-8") as fp:
            data = json.load(fp)
    except (OSError, ValueError):
        return False
    return (isinstance(data, dict) and sorted(data) == sorted(TOP_KEYS)
            and all(isinstance(v, list) for v in data.values()))


def archive(path):
    """앞 실행이 쓴 파일을 그 폴더의 보관/<날짜>/ 로 옮기고 옮긴 경로를 돌려준다. 같은 이름이 있으면 -2, -3 을 붙인다."""
    folder = os.path.join(os.path.dirname(path), "보관", datetime.date.today().isoformat())
    stem, ext = os.path.splitext(os.path.basename(path))
    target, n = os.path.join(folder, stem + ext), 2
    while os.path.exists(target):
        target, n = os.path.join(folder, "%s-%d%s" % (stem, n, ext)), n + 1
    os.makedirs(folder, exist_ok=True)
    os.replace(path, target)
    return target


def main():
    ap = argparse.ArgumentParser(description="온톨로지 정의 서식(.md)을 graphio JSON 으로 옮긴다.")
    ap.add_argument("md", help="온톨로지 정의 서식 파일 (.md)")
    ap.add_argument("-o", "--out", help="쓸 graphio JSON 경로")
    ap.add_argument("--json", action="store_true", dest="as_json", help="결과를 JSON 으로 낸다")
    args = ap.parse_args()

    try:
        text = io.open(args.md, encoding="utf-8").read()
    except FileNotFoundError:
        print("파일을 찾을 수 없다: %s" % args.md, file=sys.stderr)
        return 2
    if args.out and os.path.exists(args.out) and os.path.samefile(args.md, args.out):
        print("-o 가 정의 문서와 같은 파일이라 멈췄다: %s (아무 파일도 쓰거나 옮기지 않았다. -o 에는 쓸 graphio JSON 경로를 준다)"
              % args.out, file=sys.stderr)
        return 2
    lines = text.splitlines()

    find = Findings(lines)
    sections = split_sections(lines, find)
    if "objectTypes" not in sections:
        find.error("문서 전체", "'## Object Type' 절이 없다. 서식이 아닌 문서로 보인다.",
                   "assets 의 서식을 받아 문서를 그 형식으로 적는다.")

    built = {
        "objectTypes": build_object_types(lines, sections.get("objectTypes", []), find),
        "linkTypes": build_link_types(lines, sections, find),
        "metaTypes": build_meta_types(lines, sections.get("metaTypes", []), find),
        "objectMapping": build_object_mapping(lines, sections.get("objectMapping", []), find),
    }
    doc = {k: v[0] for k, v in built.items()}
    elements = {k: v[1] for k, v in built.items()}
    note_unread_lines(lines, sections, find)
    find.unread_items.sort(key=lambda f: int(re.match(r"\d+", f["where"]).group()))

    out_path, archived = args.out, None
    if out_path and not find.count("error"):
        d = os.path.dirname(os.path.abspath(out_path))
        if d and not os.path.isdir(d):
            os.makedirs(d)
        io.open(out_path, "w", encoding="utf-8").write(
            json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    elif out_path:
        # 반쯤 옮긴 파일을 쓰지 않는 까닭과 같다. 앞 실행의 파일이 그 경로에 남으면 이번 문서의 결과로 읽힌다.
        # 그 밖의 파일은 결과로 읽히지 않는 사람의 파일이라 옮기지 않는다.
        if os.path.isfile(out_path) and written_by_converter(out_path):
            archived = {"from": out_path, "to": archive(out_path)}
        out_path = None

    if args.as_json:
        print(json.dumps({"source": args.md, "out": out_path,
                          "counts": {k: len(v) for k, v in doc.items()},
                          "findings": find.items, "unread": find.unread_items,
                          "elements": elements, "archived": archived, "document": doc},
                         ensure_ascii=False, indent=2))
    else:
        print(render(doc, elements, find, args.md, out_path, archived))

    return 1 if find.count("error") else 0


if __name__ == "__main__":
    sys.exit(main())
