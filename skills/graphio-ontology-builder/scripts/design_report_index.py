#!/usr/bin/env python3
"""설계 리포트 읽기·비교·대조 공용 모듈. 도구가 아니다.
check_design_report.py, analyze_findings.py --design-report, compare_definitions.py, input_delta.py 가
불러 쓴다.

정의 문서 읽기 공용 모듈 definition_index.py 처럼 설계 리포트를 읽는 코드를 한 곳에 둔다. 표준 출력·출력 파일·
종료 코드가 없다. 읽지 못하거나 부르는 절·칸이 없으면 ReportError 를 올리고, 종료 코드는 부르는 쪽이 정한다.

    import design_report_index as dri          # 스크립트 폴더가 sys.path[0] 이라 그대로 읽힌다
    rep = dri.read_report("설계-리포트.md")      # 읽지 못하면 dri.ReportError
    dri.old_report(rep)                          # 스킬 판본이 재생성 경계보다 앞이면 참
    rep.info["리포트 판"]                         # 문서 정보 표 {항목: 내용}
    dri.section_span(rep, "5.2")                 # 절 범위 (시작 자리, 끝 자리). 없으면 None
    rep.rows("12")                               # 절 첫 표의 [(No., 행)]
    dri.verdict("있음(판정 정정: 확인 필요 → 있음)")   # '있음'
    dri.spec_hashes(rep)                         # {CQ 번호: '질문 원문 해시/값 뜻·단위 해시/등급'}
    rep.cq_values()                              # 4절 CQ 명세 표 아래 CQ 확인 값 묶음. 위와 같은 사전이고 묶음이 없으면 None
    rep.input_values()                           # 문서 정보 표 아래 입력 확인 값 묶음 {입력 No.: 해시 앞 12자}. 없으면 None
    rep.input_block_form()                       # 그 묶음의 열쇠 형식 'No.'·'경로'(옛 묶음)·'섞임'. 묶음이 없으면 None
    rep.input_files()                            # 3절 입력 {입력 No.: 연 경로}
    rep.constraint_rows()                        # 6.4절 「속성과 제약」 표 [ConstraintRow]. 표나 칸이 없으면 dri.ReportError
    rep.item_rows()                              # 5.4절 항목 분해표 [ItemRow]. 표나 칸이 없으면 dri.ReportError
    rep.item_names()                             # 5.4절 항목 분해표를 CQ로 모은 {CQ 번호: 항목 이름 집합}
    rep.guide_rows()                             # 9.3절 가이드 위반 후보 표 [GuideRow]. 표나 칸이 없으면 dri.ReportError
    dri.report_diff(prev, rep)                   # 두 리포트에서 더하거나 뺀 개념·관계와 바뀐 5.1절 행의 이름 목록
    dri.route("`부서 · 부서명 ←(사원의 부서) 사원`")  # 5.1절 응답 경로 칸. Route(props, hops, steps, concepts, hop_counts)
    dri.design_diff(rep, di.load("정의.md"))     # 설계 리포트와 정의 문서의 이름 차이
    dri.read_key("cq : Ｑ1(필수)")                # 멈춤 질문 파일 열쇠의 (머리말, 나머지) = ('CQ', 'Q1'). 읽지 못하면 None
    dri.stop_key("물음：질문목록.md 9줄")           # 맞춘 열쇠 글자 '물음:질문목록.md 9줄'

표 행은 칸 이름을 열쇠로 한 사전이다. 열쇠는 칸 이름의 norm 문자열(analyze_findings.norm: 공백·백틱을 지우고
소문자)이다. 예: '사용cq'·'판정'·'처리'·'cq'·'만들지않은패턴요소'·'정한쪽'·'고른값'·'근거cq'.
analyze_findings.py 가 이 모듈을 부르고 이 모듈도 analyze_findings.py 의 읽기 함수를 쓰므로, 두 파일 모두
상대 모듈의 함수를 모듈을 읽어 들이는 때가 아니라 부를 때만 쓴다.
"""
import collections
import hashlib
import os
import re
import unicodedata

import definition_index as di
import analyze_findings as af
import rule_catalog as rc
import publish_outputs as po   # 같은 파일 열쇠(path_key, 결정 282). 그 모듈은 맨 위에서 이 모듈을 불러오지 않는다

TABLE_SECTIONS = ("4", "5.1", "5.2", "5.4", "6.1", "6.4", "7", "9.3", "12", "13")

NONE = "해당 없음"
PENDING = "정의 문서 작성 뒤 기재"      # 설계 단계 판에서만 쓰는 닫힌 값
CQ_SECTION = "4"                       # CQ 명세 표와 CQ 확인 값 묶음이 있는 절
CONSTRAINT_SECTION = "6.4"             # 「속성과 제약」 표가 있는 절
# 「속성과 제약」 표에서 읽는 칸. 단위·허용값·필수 여부·다중성·참조는 정의 문서 [제약] 구간의 항목 이름과 같다
CONSTRAINT_COLUMNS = ("개념", "속성", "속성 유형", "데이터 타입", "단위", "허용값", "필수 여부", "다중성", "참조", "근거")
ITEM_SECTION = "5.4"                   # 항목 분해표가 있는 절
ITEM_COLUMNS = ("CQ", "항목", "쓰임", "요소 종류", "관계 표현", "묶은 개념", "실현")
GUIDE_SECTION = "9.3"                  # 가이드 위반 후보 표가 있는 절
GUIDE_COLUMNS = ("요소", "어긴 규칙", "알아차린 걸음", "근거")

BUILDER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERTER_DIR = os.path.join(os.path.dirname(BUILDER_DIR), "graphio-ontology-converter")
SKILL_DEFAULT = "스킬 기본"
# 가이드 역할마다 스킬이 쓰는 기본 문서. 이 판 스킬의 문서다(결정 316, 작업목록 47-5-5)
DEFAULT_GUIDES = {"서식 가이드": os.path.join(CONVERTER_DIR, "assets", "서식-작성-가이드.md"),
                  "스타일 가이드": os.path.join(BUILDER_DIR, "references", "naming-and-description-guide.md")}


def default_guide(role, written):
    """가이드 행에 경로 대신 적힌 「스킬 기본」이면 그 역할의 기본 문서 경로, 아니면 적힌 경로 그대로. 경로를 적은 옛 리포트도
    그대로 읽는다(작업목록 47-5-5, 결정 380)."""
    return DEFAULT_GUIDES[role] if written == SKILL_DEFAULT and role in DEFAULT_GUIDES else written


def in_guide_folder(role, written, full):
    """가이드 행에 적힌 경로 written(연 경로 full)이 스킬이 그 역할의 기본 문서를 두는 폴더(<스킬 이름>/references,
    <스킬 이름>/assets)의 파일인가. 옛 리포트는 다른 자리에 설치한 앞 스킬을 가리킬 수 있어 끝 두 폴더 이름으로 본다. 스킬 폴더
    기준 상대 경로(references/…)로 적어 작업 폴더에서 열리지 않는 것도 같다."""
    home = os.path.dirname(DEFAULT_GUIDES[role]).split(os.sep)[-2:]
    return (os.path.dirname(full).split(os.sep)[-2:] == home
            or os.path.dirname(written) == home[1] and not os.path.exists(full))


def skill_default_nos(rep):
    """3절에서 역할이 스타일 가이드나 서식 가이드이고, 문서 칸이나 판정 근거가 '스킬 기본'이며, 가리키는 파일이 스킬의 기본 문서
    폴더에 있는 행의 입력 No. 글자 집합(AI 결정 8). 이 가이드는 입력이 아니라 스킬의 일부라 입력이 바뀌었는지 가리는 해시 대조에서
    뺀다(작업목록 47-5-11-2). 사용자가 준 문서는 판정 근거에 '스킬 기본'이 잘못 남아 있어도 입력이다(작업목록 51-5)."""
    return {str(no) for no, raw, r in rep._input_table()
            for role in [clean(pick(r, "역할"))] if role in DEFAULT_GUIDES
            and any(clean(pick(r, col)).startswith(SKILL_DEFAULT) for col in ("문서", "판정 근거"))
            and in_guide_folder(role, raw, rep.resolve(raw))}


class ValueBlock:
    """표 아래 HTML 주석 묶음 한 종류. 스크립트만 쓰고 읽으며 렌더링한 문서에 보이지 않는다.
    여는 줄, 값 줄 여럿, 닫는 줄로 되어 있고 value 정규식이 값 줄을 (열쇠, 값)으로 가른다."""

    END = "-->"

    def __init__(self, name, value):
        self.mark, self.value = "<!-- " + name, value
        self.head = self.mark + "(스크립트가 채우고 읽는 값. 사람이 읽는 내용이 아님)"

    def find(self, lines, span):
        """span 안 묶음의 (여는 줄 자리, 끝 줄 자리). 없으면 None. 여는 줄 뒤 처음 나오는 닫는 줄(「-->」만 있거나
        「-->」로 끝나는 줄)까지가 묶음이라, 다시 쓸 때 그 사이의 형식이 맞지 않는 줄까지 통째로 바꾼다. 닫는 줄이
        없거나 그 앞에 표 줄·제목·다른 주석 여는 줄이 있으면 여는 줄 뒤에 이어진 값 줄까지만 묶음으로 보아 묶음 밖
        줄을 지우지 않는다."""
        start, end = span
        for i in range(start, end):
            if not lines[i].strip().startswith(self.mark):
                continue
            if self.END in lines[i]:
                return i, i
            close = self._close(lines, i, end)
            if close is not None:
                return i, close
            j = i
            while j + 1 < end and self.value.match(lines[j + 1].strip()):
                j += 1
            if j + 1 < end and lines[j + 1].strip() == self.END:
                j += 1
            return i, j
        return None

    def _close(self, lines, i, end):
        """여는 줄 i 뒤 처음 나오는 닫는 줄 자리. 그보다 먼저 표 줄·제목·다른 주석 여는 줄이 나오거나 없으면 None."""
        for k in range(i + 1, end):
            s = lines[k].strip()
            if s.startswith(("|", "#", "<!--")):
                return None
            if s.endswith(self.END):
                return k
        return None

    def read(self, lines, span):
        """span 안 묶음의 {열쇠: 값}. 묶음이 없으면 None. 값 줄 끝에 붙은 「-->」는 떼고 읽고, 형식이 맞지 않는 줄은
        읽지 않는다(다시 쓸 때 write 가 지운다). 한 열쇠가 또 나오면 앞 줄을 쓴다."""
        block = self.find(lines, span)
        if block is None:
            return None
        out = {}
        for ln in lines[block[0] + 1:block[1] + 1]:
            s = ln.strip()
            if s.endswith(self.END):
                s = s[:-len(self.END)].strip()
            m = self.value.match(s)
            if m:
                out.setdefault(m.group(1), m.group(2))
        return out

    def render(self, items):
        return [self.head] + ["%s %s" % kv for kv in items] + [self.END]

    def write(self, lines, span, after, items):
        """lines 에서 span 안 묶음을 items([(열쇠, 값)])로 바꾼다. 묶음이 없으면 after 줄 뒤에 빈 줄 하나를 두고 넣는다."""
        found = self.find(lines, span)
        if found:
            lines[found[0]:found[1] + 1] = self.render(items)
        else:
            lines[after + 1:after + 1] = [""] + self.render(items)


# 4절 CQ 명세 표 아래 묶음. 관문 1만 쓰고 관문 1·4·5가 읽는다. 값 줄 '번호 질문원문해시12/값뜻단위해시12/등급'. 겹친 번호의 열쇠 '번호(문서 이름)' 에는
# 공백이 들 수 있어 해시 앞에서 가른다
CQ_BLOCK = ValueBlock("CQ 확인 값", re.compile(r"^(.+?)\s+([0-9a-f]{12}/[0-9a-f]{12}/.*\S)\s*$"))
# 문서 정보 표 아래 묶음. input_delta.py snapshot 이 쓰고 관문 1·2·4와 증분 반영이 읽는다. 값 줄 '입력 No. 해시앞12자'이고
# 열쇠는 그 순간의 경로가 아니라 입력의 정체인 설계 리포트 3절 입력 No.다(결정 254). 옛 묶음의 열쇠는 절대 경로이고 공백이 들 수
# 있어 줄 끝의 해시로 가른다. 열쇠는 한 글자(한 자리 No.)부터 받는다. 원천 대조 보고서(열쇠 3절 No.·'정의 문서')와 검증 분석
# 결과(열쇠 '설계 리포트')도 같은 형식이다
INPUT_BLOCK = ValueBlock("입력 확인 값", re.compile(r"^(\S(?:.*\S)?)\s+([0-9a-f]{12})\s*$"))
NO_FORM, PATH_FORM, MIXED_FORM = "No.", "경로", "섞임"   # 입력 확인 값 묶음의 열쇠 형식(결정 254)
# 해시 앞 12자가 글자로 드러난 자리. 경로 안 폴더 이름(UUID 끝 토막 같은 것)은 치지 않는다
HASH12 = re.compile(r"(?<![\w./-])[0-9a-f]{12}(?![\w./-])")

# 5.1절 응답 경로의 관계 홉. 화살표 뒤 괄호가 관계 이름이다. '→'는 관계를 출발에서 도착 쪽으로, '←'는 도착에서 출발
# 쪽으로 거친다는 뜻이고, 경로는 조건에서 답 차례로 적는다
ARROW = re.compile(r"\s*(→|←)\(([^)]*)\)\s*")
NO_PATH = "경로 없음"
# 관계 방향(관계 설정 가이드 4장). 5.1절 응답 경로가 그 관계를 거친 화살표를 모아 7절 '방향'을 정한다. 한 관계는
# 한쪽 화살표만 받고, 두 쪽으로 거치는 연결은 짝 관계 둘(정방향 관계와 역방향 관계)로 둔다(작업목록 29, 대리 결정 16·17).
# 7절 방향 칸의 닫힌 값은 이 표의 값이다. 정의 문서 읽기(definition_index.DIRECTS)는 BIDIRECTIONAL 을 그대로 읽는다
DIRECT_BY_WAYS = {frozenset("→"): "UNIDIRECTIONAL", frozenset("←"): "REVERSE_DIRECTIONAL"}
REPORT_DIRECTS = tuple(DIRECT_BY_WAYS.values())
# CQ 번호 패턴. 영문자 뒤에 숫자가 붙은 낱말(Q1·CQ-01·N3)과, 번호 사이에 올 수 있는 글자
CQ_ID = re.compile(r"(?<![A-Za-z0-9_])([A-Za-z]+-?\d+)(?![A-Za-z0-9_])")
# 결정 133·244: 가운뎃점(· ㆍ ・ ･)과 물결(~ ～ ∼ 〜)의 변형도 구분 글자다. 「ㆍ」는 한글 낱자라 \w 에 들므로 숫자 앞 글자에서 뺀다
NUMERIC_CQ_ID = re.compile(r"(?<![^\Wㆍ])(?<!\.)(\d+)(?![\d.])")
MIDDOTS, WAVES = "·ㆍ・･", "~～∼〜"      # 결정 133·244·270: 구분 글자 변형의 닫힌 표. 받는 대조는 모두 이 표로 만든다
CQ_GAP = re.compile(r"(?:[\s,，%s/;、%s]|\([^)]*\)|（[^）]*）)*" % (MIDDOTS, WAVES))
SEPARATOR = re.compile(r":?-+:?")
DIGITS = re.compile(r"\d+")


class ReportError(di.ReadError):
    """설계 리포트나 CQ 문서를 읽지 못했거나 부르는 절·칸이 없다. di.ReadError 를 받는 쪽도 받는다.
    글자는 di.ReadError 형식 '<경로> (<까닭>)' 이라 경로가 한 번 들어 있다. 부르는 쪽은 경로를 다시 붙이지 않는다.
    절·칸이 없으면 problem 이 '절·칸 없음' 이고 detail 이 그 까닭 글자다."""


NO_PART = "절·칸 없음"     # 부르는 절·칸이 없을 때의 ReportError problem


class Row(dict):
    """표 행. 열쇠는 칸 이름의 norm 문자열이고, line 은 줄 자리(0부터), cells 는 칸 글자 차례다."""


# ── 글자 다듬기 ───────────────────────────────────────────────────────────────

def bare(text):
    """칸 글자에서 백틱·굵게·줄바꿈 표지를 걷는다. 낫표는 남긴다."""
    return re.sub(r"<br\s*/?>", " ", text or "").replace("`", "").replace("**", "").strip()


def clean(text):
    """칸 글자에서 서식 표지(백틱·굵게·낫표·줄바꿈 표지)를 걷는다."""
    return bare(text).strip("「」").strip()


def is_none(text):
    """빈 값·'-'·'해당 없음'(뒤에 괄호가 붙어도)·'없음'."""
    s = clean(text)
    return s in ("", "-", "없음") or s.startswith(NONE)


REASONED_NONE = re.compile(r"^없음\s*[(（]\s*(.*?)\s*[)）]$")    # 6.1절 식별 속성이 없는 개념의 표기 「없음(<까닭>)」(결정 198)


def reasoned_none(cell):
    """칸 글이 까닭을 적은 「없음(<까닭>)」이면 까닭, 아니면 None. 괄호 안이 비면 None 이다."""
    m = REASONED_NONE.match(clean(cell))
    reason = m.group(1) if m else ""
    return reason if reason and not is_none(reason) and reason not in ("-", "없음") else None   # 빈 값 표기는 까닭이 아니다(결정 214 라)


def identifier_props(cell):
    """6.1절 식별 속성 칸의 속성 이름 목록. 빈 값·'-'·'없음'·'해당 없음'과 「없음(<까닭>)」은 속성이 없다(결정 198).
    설계 리포트가 밝힌 속성 모음(props)과 성격 가르기의 식별 속성 정비가 이 함수 하나로 칸을 읽는다."""
    text = clean(cell)
    if is_none(text) or REASONED_NONE.match(text) or text.startswith(PENDING):
        return []
    return [p for p in split_items(text) if not is_none(p)]


def verdict(cell):
    """4.2절 판정 칸 값. 괄호 앞 낱말로 가른다. 「있음(판정 정정: 확인 필요 → 있음)」은 「있음」이다."""
    return re.split(r"[(（]", cell or "", 1)[0].strip()


def sha12_text(text):
    """글자의 SHA-256 앞 12자."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def sha12_file(path):
    """파일 바이트의 SHA-256 앞 12자. 텍스트로 읽지 않는다."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:12]


def cq_list(cell):
    """CQ 칸 글자 앞머리의 CQ 번호를 나온 차례로. 번호 사이에는 구분 글자(쉼표·가운뎃점·빗금)와 괄호 묶음만 올 수
    있고, 그 밖의 글자가 나오면 거기서 멈춘다. 'CQ-01 교육별 참석 사원' 처럼 번호 뒤에 짧은 내용이 붙은 칸에서
    내용 속 낱말을 번호로 읽지 않기 위함이다. 영문자가 붙은 번호가 없으면 숫자뿐인 번호를 같은 규칙으로 읽는다('1, 2'는 둘,
    '1 설비는 3대' 는 1 하나). 숫자 바로 뒤에 숫자나 마침표가 붙은 낱말('1.')은 번호가 아니다."""
    s = clean(cell)
    for pattern in (CQ_ID, NUMERIC_CQ_ID):
        found, pos = [], 0
        for m in pattern.finditer(s):
            if not CQ_GAP.fullmatch(s[pos:m.start()]):
                break
            found.append(m.group(1))
            pos = m.end()
        if found:
            return list(dict.fromkeys(found))
    return []


def cq_set(cell):
    """CQ 칸 글자(사용 CQ·근거 CQ·CQ 칸)에서 CQ 번호 집합."""
    return set(cq_list(cell))


def cq_number(cell):
    """CQ 칸(CQ 번호와 짧은 내용)의 첫 CQ 번호. 없으면 None."""
    found = cq_list(cell)
    return found[0] if found else None


# ── 멈춤 질문 파일 열쇠(결정 214 다·241·266) ──────────────────────────────────
KEY_HEADS = ("물음", "CQ", "개념", "속성", "관계", "연결 키", "옵션", "요소", "가이드", "역할", "합친 키", "관계유형",
             "홉 수", "사람 관계", "조건 낱말")   # 쌍점으로 끝나는 머리말
NUMBER_HEADS = ("CQ", "홉 수")      # 나머지를 CQ 번호로 읽는 머리말(결정 241·275)
SECTION_KEY = re.compile(r"^(5\.2절)\s*No\.\s*(\S.*)$")          # 번호 머리말 '5.2절 No.<n>'
SECTION_HEAD = "5.2절 No."
# 멈춤마다 받는 열쇠 머리말(결정 266). s3~s5 열쇠는 단계 끝 항목 목록과 글자 그대로 견주므로 이 표에 두지 않는다
STOP_KEY_HEADS = {"s1": ("물음", "옵션", "홉 수"),
                  "s6": ("CQ", SECTION_HEAD, "합친 키", "관계유형", "사람 관계", "조건 낱말", "요소", "가이드", "역할", "옵션")}


def _key_str(key):
    return str(key) if isinstance(key, (str, int)) and not isinstance(key, bool) else ""


def read_key(key):
    """멈춤 질문 파일 열쇠를 (머리말, 나머지)로 읽는다. NFKC 로 바꾸고 쌍점 앞뒤와 끝의 빈칸을 지우며, 머리말은 대소문자를
    가리지 않고 KEY_HEADS 의 글자로 둔다(결정 241). CQ 열쇠는 CQ 번호를 4절과 같은 방법(cq_number)으로 읽어 번호 뒤 괄호
    덧붙임을 떼고, 머리말 없이 CQ 번호만 적은 열쇠도 ('CQ', 번호)로 본다. '5.2절 No.<n>'은 (SECTION_HEAD, n)이다. 머리말이
    KEY_HEADS 밖이거나 쌍점 대신 다른 글자를 쓴 열쇠, 머리말이 없는 열쇠는 None 이다(결정 266)."""
    text = unicodedata.normalize("NFKC", _key_str(key)).strip()
    m = SECTION_KEY.match(text)
    if m:
        return SECTION_HEAD, m.group(2).strip()
    head, colon, rest = text.partition(":")
    if colon:
        canon = next((h for h in KEY_HEADS if h.casefold() == head.strip().casefold()), None)
        if canon is None:
            return None
        rest = rest.strip()
        return canon, (cq_number(rest) or rest) if canon in NUMBER_HEADS else rest
    if text and cq_number(text) == text:
        return "CQ", text
    return None


def stop_key(key):
    """멈춤 질문 파일 열쇠와 설계 리포트에서 만든 열쇠를 견줄 대조 글자(결정 214 다·241). read_key 로 읽은 열쇠는
    '<머리말>:<나머지>'('5.2절 No.<n>'), 읽지 못한 열쇠는 NFKC 로 바꾸고 앞뒤 빈칸을 뗀 글자다. 다른 번호 표기('Q01'과
    'Q1')는 같은 열쇠로 보지 않는다."""
    got = read_key(key)
    if got is None:
        return unicodedata.normalize("NFKC", _key_str(key)).strip()
    return ("%s%s" if got[0] == SECTION_HEAD else "%s:%s") % got


def shown_key(key):
    """까닭 글에 보일 열쇠. 보이지 않는 글자(유니코드 분류 Cf 와 U+0020 이 아닌 Zs)를 '\\uXXXX'로 드러낸다(결정 266)."""
    return "".join("\\u%04X" % ord(ch) if unicodedata.category(ch) == "Cf" or (unicodedata.category(ch) == "Zs" and ch != " ")
                   else ch for ch in _key_str(key))


def split_items(cell):
    """한 칸에 쉼표로 이어 적은 값을 나눈다. 괄호 안의 쉼표로는 나누지 않는다."""
    out, cur, depth = [], "", 0
    for ch in clean(cell):
        if ch in "(（":
            depth += 1
        elif ch in ")）":
            depth = max(0, depth - 1)
        if ch in ",，;" and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


JOIN_SIGN = re.compile(r"\s*(?:=|↔|⇔)\s*")
JOIN_LIST = re.compile(r"[,，;；、]")


class JoinCellError(ValueError):
    """7절 연결 속성 칸이 한 짝 형식이 아니다(결정 267). 글자는 사람용 까닭이다."""


def link_join(cell):
    """7절 연결 속성 칸 → (출발 속성, 도착 속성). 이름 하나면 양쪽이 그 이름이고 '없음' 류면 None 이다. 'a = b'(= 대신 ↔·⇔)
    한 짝이 아니면(짝 둘 이상, 빈 쪽, 한쪽에 쉼표·쌍반점·모점으로 이름 둘 이상) JoinCellError 다. Graphio 관계는 양쪽에 속성
    하나씩만 잇는다(결정 267)."""
    text = clean(cell)
    if is_none(text):
        return None
    sides = JOIN_SIGN.split(text)
    if len(sides) > 2 or not all(s.strip() for s in sides) or any(JOIN_LIST.search(s) for s in sides):
        raise JoinCellError("연결 속성 칸은 '<출발 속성> = <도착 속성>' 한 짝이나, 양쪽 이름이 같으면 이름 하나로 적는다. "
                            "Graphio 관계는 양쪽에 속성 하나씩만 잇는다(적힌 값 '%s')" % text)
    return sides[0].strip(), sides[-1].strip()


def concept_props(cell):
    """'개념 · 속성' 형식을 쉼표로 이은 칸에서 (개념, 속성) 짝. 개념이 빠진 조각은 앞 조각의 개념을 잇는다."""
    out, current = [], None
    for piece in split_items(cell):
        if " · " in piece:
            current, prop = [x.strip() for x in piece.split(" · ", 1)]
        else:
            prop = piece
        if current and prop and not is_none(prop):
            out.append((current, prop))
    return out


def pick(row, name):
    """행에서 칸 이름 name 의 글자. 같은 이름을 먼저, 없으면 이름이 든 칸을 찾는다. 없으면 ''."""
    key = af.norm(name)
    if key in row:
        return row[key]
    for k, v in row.items():
        if key and key in k:
            return v
    return ""


def nfc(text):
    """파일 이름 글자를 NFC 로 맞춘다. 운영체제가 한글 이름을 풀어쓴 형식(NFD)으로 돌려줄 때가 있다."""
    return unicodedata.normalize("NFC", text or "")


def first_int(text):
    m = DIGITS.search(text or "")
    return int(m.group(0)) if m else None


class Route:
    """5.1절 응답 경로. props 는 (개념, 속성), hops 는 화살표가 밝힌 (관계, 출발, 도착), concepts 는 거치는 개념이다.
    steps 는 홉마다 (관계, 먼저 지나는 개념, 다음 개념, 화살표)이고 경로에 적힌 차례다."""

    def __init__(self):
        self.props, self.hops, self.steps, self.concepts, self.hop_counts = set(), [], [], set(), []

    def elements(self):  # 개념 이름, (관계, 출발, 도착)
        return set(self.concepts) | set(self.hops)


def route(cell):
    """5.1절 응답 경로 칸을 읽는다. 경로가 여럿이면 백틱으로 가른 조각마다 읽어 합친다. '경로 없음'으로 시작하는 조각은
    거치는 것이 없다."""
    out = Route()
    text = cell or ""
    pieces = re.findall(r"`([^`]+)`", text) or [text]
    for piece in pieces:
        piece = clean(piece)
        if not piece or piece.startswith(NO_PATH):
            continue
        parts = ARROW.split(piece)
        nodes, links = parts[0::3], list(zip(parts[1::3], parts[2::3]))
        names = []
        for node in nodes:
            concept, _, props = node.partition(" · ")
            concept = concept.strip()
            names.append(concept)
            out.concepts.add(concept)
            out.props |= {(concept, p) for p in split_items(props) if not is_none(p)}
        for k, (arrow, rel) in enumerate(links):
            a, b, rel = names[k], names[k + 1], rel.strip()
            out.hops.append((rel, a, b) if arrow == "→" else (rel, b, a))
            out.steps.append((rel, a, b, arrow))
        out.hop_counts.append(len(links))
    return out


def route_hops(path):
    """Route 의 홉 수(경로 조각이 여럿이면 가장 긴 조각의 관계 수). 거치는 조각이 없으면 None. 5.1절 홉 수 칸과 대조하는
    관문 1·4(option_gate)와 증분 반영 조건 9(input_delta)가 같이 쓴다."""
    return max(path.hop_counts) if path.hop_counts else None


# ── 표 읽기 ──────────────────────────────────────────────────────────────────

def _tables(lines, span):
    """span(시작 자리, 끝 자리) 안의 표 [(머리글 norm 칸, [Row])]. 구분 줄은 건너뛰고 빈 행은 넣지 않는다."""
    out, head, rows = [], None, []
    start, end = span
    for i in range(start, end + 1):
        s = lines[i].strip() if i < end else ""
        if s.startswith("|"):
            cells = af.split_row(s)
            if all(SEPARATOR.fullmatch(c or "-") for c in cells):
                continue
            if head is None:
                head = [af.norm(c) for c in cells]
            elif any(cells):
                row = Row((k, cells[n] if n < len(cells) else "") for n, k in enumerate(head) if k)
                for k in head:      # '출발 → 도착' 처럼 화살표로 이은 칸은 양쪽 이름으로도 나눠 둔다
                    if "→" in k and row.get(k):
                        a, b = k.split("→", 1)
                        parts = [x.strip() for x in row[k].split("→", 1)]
                        if len(parts) == 2:
                            row.setdefault(a, parts[0])
                            row.setdefault(b, parts[1])
                row.line, row.cells = i, cells
                rows.append(row)
        elif head is not None:
            out.append((head, rows))
            head, rows = None, []
    return out


INPUT_NO = re.compile(r"[0-9]+")


def input_no_fault_text(faults):
    """input_no_faults 결과를 「No. 빈 칸, 1a, 4, 4」처럼 행 차례대로 적은 글(결정 281)."""
    return "No. " + ", ".join(f["No."] or "빈 칸" for f in faults)


def _row_number(row):
    """표 행 번호. No. 칸이 ASCII 숫자일 때만 정수로 읽는다. ①·²·전각 숫자는 isdigit() 이 참이어도 int() 가 읽지 못하므로 글로
    둔다(결정 305). 빈 칸은 줄 번호다."""
    text = clean(row.get("no.", ""))
    return int(text) if INPUT_NO.fullmatch(text) else (text or row.line + 1)


def section_span(rep, no):
    """no 절(예: '5.2'·'7'·'12')의 (시작 자리, 끝 자리). 시작은 제목 다음 줄 자리(0부터), 끝은 같거나 높은 단계의
    다음 제목 줄 자리다. 5.2절은 다음 ### 제목(5.3 구조 패턴 선택 근거 소절) 앞에서 끝나 그 소절 줄이 들지 않는다.
    절이 없으면 None."""
    pat = re.compile(r"^%s(?:\.(?!\d)|\s|$)" % re.escape(no))
    for title, start, end in rep.heads:
        if pat.match(title):
            return start, end
    return None


def _cq_table(rep):
    """CQ_SECTION 절에서 머리에 'CQ 번호' 칸이 있는 첫 표의 (머리글 norm 칸, [Row]). 없으면 (None, [])."""
    span = section_span(rep, CQ_SECTION)
    if span is None:
        return None, []
    for head, rows in _tables(rep.lines, span):
        if af.norm("CQ 번호") in head:
            return head, rows
    return None, []


def has_cq_hash(rep):
    """4절 CQ 명세 표 아래 CQ 확인 값 묶음이 있는가. 없으면 관문 1을 거치지 않은 설계 리포트다."""
    return rep.cq_values() is not None


# ── 설계 리포트 ──────────────────────────────────────────────────────────────

class Report:
    """설계 리포트 한 벌. lines 는 splitlines() 로 나눈 줄, info 는 문서 정보 표, heads 는 ##·### 제목이다."""

    def __init__(self, path, lines, info, heads, text=None):
        self.path, self.lines, self.info, self.heads = path, list(lines), info, heads
        self.text = text if text is not None else "\n".join(lines) + "\n"
        self.folder = os.path.dirname(os.path.abspath(path))

    # ── 절과 표
    def span(self, no):
        return section_span(self, no)

    def has_section(self, no):
        return section_span(self, no) is not None

    def rows(self, no, col=None):
        """no 절의 첫 표(col 을 주면 그 칸이 있는 첫 표)를 [(No., 행)] 으로. 절이나 표가 없으면 []."""
        span = section_span(self, no)
        if span is None:
            return []
        found = _tables(self.lines, span)
        if col is not None:
            found = [t for t in found if af.column(t[0], col) is not None]
        if not found:
            return []
        return [(_row_number(r), r) for r in found[0][1]]

    def count_rows(self, no):
        return len(self.rows(no))

    def section_text(self, no):
        span = section_span(self, no)
        return "\n".join(self.lines[span[0]:span[1]]).strip() if span else None

    def is_pending(self, no):
        """절 전체가 「정의 문서 작성 뒤 기재」 한 줄인가(표 대신 그 줄을 둔 절)."""
        span = section_span(self, no)
        if span is None:
            return False
        body = [ln.strip() for ln in self.lines[span[0]:span[1]] if ln.strip()]
        return any(clean(ln.lstrip("-* ")) == PENDING for ln in body if not ln.startswith("|"))

    def section_of(self, index):
        """줄 자리(0부터)가 든 가장 안쪽 절의 번호. 절 밖이면 None."""
        best = None
        for title, start, end in self.heads:
            if start - 1 <= index < end and (best is None or start > best[1]):
                best = (title, start)
        if best is None:
            return None
        m = re.match(r"^(\d+(?:\.\d+)*)", best[0])
        return m.group(1) if m else None

    # ── 2절 설계 결과 요약
    def summary(self):
        out = {}
        for _, r in self.rows("2"):
            if len(r.cells) >= 2:
                out[clean(r.cells[0])] = r.cells[1]
        return out

    def summary_value(self, name):
        return self.summary().get(name)

    def summary_has(self, name):
        return name in self.summary()

    def summary_count(self, name):
        """2절 값의 건수(첫 'n건'). '해당 없음'이면 0, 행이 없거나 셀 수 없으면 None."""
        value = self.summary_value(name)
        if value is None:
            return None
        if clean(value).startswith(NONE):
            return 0
        m = re.search(r"(\d+)\s*건", value)
        return int(m.group(1)) if m else None

    def summary_number(self, name):
        """2절 값에서 첫 숫자(회·건). 행이 없거나 숫자가 없으면 None."""
        value = self.summary_value(name)
        m = re.search(r"(\d+)\s*(?:회|건)", value or "")
        return int(m.group(1)) if m else None

    # ── 문서 정보 표
    def _info_span(self):
        """문서 정보 표가 있는 구간. 첫 ##·### 제목 앞까지다."""
        return 0, (self.heads[0][1] - 1 if self.heads else len(self.lines))

    def _joined(self, lines):
        """고친 줄들을 리포트 글자로 잇는다. 끝 줄바꿈은 읽어 들인 글자를 따른다."""
        text = "\n".join(lines)
        return text + "\n" if self.text.endswith("\n") else text

    def info_paths(self, key):
        """문서 정보 표 key 행에 적힌 경로들. 백틱 안 글자, 없으면 쉼표 앞 글자. 채우지 않은 뼈대 자리 표시(`<경로>`)는
        경로가 아니다(report-conventions.md 5장 부호 약속). 가이드 행의 「스킬 기본」은 default_guide 가 기본 문서 경로로 푼다."""
        value = self.info.get(key, "")
        if is_none(value):
            return []
        quoted = [q.strip() for q in re.findall(r"`([^`]+)`", value) if not q.strip().startswith("-")]
        if quoted:
            return [default_guide(key, q) for q in quoted if not re.fullmatch(r"<[^<>]+>", q)]
        head = value.split(",")[0].strip()
        return [] if is_none(head) else [default_guide(key, head)]

    def info_path(self, key):
        found = self.info_paths(key)
        return found[0] if found else None

    def resolve(self, path):
        """리포트에 적힌 경로를 연다. 절대 경로는 그대로, 상대 경로는 설계 리포트 폴더 기준을 먼저 보고,
        거기 없고 명령을 돌리는 폴더 기준으로 있으면 그것을 쓴다."""
        p = os.path.expanduser(clean(path or ""))
        if os.path.isabs(p):
            return p
        here = os.path.join(self.folder, p)
        if os.path.exists(here) or not os.path.exists(p):
            return here
        return os.path.abspath(p)

    def cwd_only(self, path):
        """리포트에 적힌 상대 경로가 설계 리포트 폴더 기준으로는 없고 명령을 돌리는 폴더 기준으로만 있으면(resolve 가 명령을
        돌리는 폴더로 물러서는 경우) 설계 리포트 폴더 기준으로 고쳐 적을 상대 경로를, 아니면 None 을 돌려준다."""
        p = os.path.expanduser(clean(path or ""))
        if not p or os.path.isabs(p) or os.path.exists(os.path.join(self.folder, p)) or not os.path.exists(p):
            return None
        return os.path.relpath(os.path.realpath(p), os.path.realpath(self.folder))

    def file_key(self, path):
        """입력 경로를 대조하는 열쇠. 표는 상대 경로, 묶음은 절대 경로로 적혀도 같은 파일이면 같다. 열쇠는 publish_outputs.path_key
        라서 대소문자만 다른 경로와 하드 링크도 같은 열쇠를 받는다(결정 316 보강, 결정 기록 172번)."""
        return po.path_key(self.resolve(path))

    def input_values(self):
        """문서 정보 표 아래 입력 확인 값 묶음 {열쇠: 해시 앞 12자}. 열쇠는 3절 입력 No.이고 옛 묶음은 절대 경로다.
        묶음이 없으면 None."""
        return INPUT_BLOCK.read(self.lines, self._info_span())

    def input_block_form(self):
        """입력 확인 값 묶음의 열쇠 형식. 모든 열쇠가 입력 No.면 NO_FORM, 모두 '/'로 시작하면 옛 묶음 PATH_FORM, 그 밖은
        MIXED_FORM 이다. 묶음이 없으면 None(결정 254)."""
        values = self.input_values()
        if values is None:
            return None
        if all(k.isdigit() for k in values):
            return NO_FORM
        return PATH_FORM if all(k.startswith("/") for k in values) else MIXED_FORM

    def _input_table(self):
        """3절 입력 표('문서' 칸이 있는 첫 표)에서 경로가 있는 행의 [(입력 No., 적힌 경로, 행)]. 경로는 문서 칸의 첫 백틱
        글자이고 백틱이 없으면 첫 토막이다. 가이드 행의 「스킬 기본」은 default_guide 가 기본 문서 경로로 푼다. 경로가 비었거나
        '해당 없음'인 행은 뺀다."""
        out = []
        for no, r in self.rows("3", "문서"):
            cell = pick(r, "문서")
            quoted = re.findall(r"`([^`]+)`", cell)
            raw = quoted[0] if quoted else re.split(r",\s|\s\(", clean(cell))[0]
            if raw and not is_none(raw):
                out.append((no, default_guide(clean(pick(r, "역할")), raw), r))
        return out

    def input_rows(self):
        """3절 입력 표의 [(입력 No., 적힌 경로, 역할)]. 경로가 비었거나 '해당 없음'인 행은 뺀다."""
        return [(no, raw, clean(pick(r, "역할"))) for no, raw, r in self._input_table()]

    def input_no_faults(self):
        """3절 입력 표에서 경로가 있는 행 가운데 No. 칸이 비었거나 1 이상 정수(ASCII 숫자)가 아니거나 다른 행과 같은 수인 행의
        [{"No.": No. 칸 글, "문서": 문서 칸 글}]. input_files 는 No.를 열쇠로 한 사전이라 겹친 행 하나를 잃으므로 사전에
        담기 전의 행으로 판정한다(결정 281)."""
        found = [(clean(r.get("no.", "")), r) for _, _, r in self._input_table()]
        nums = [int(t) if INPUT_NO.fullmatch(t) and int(t) >= 1 else None for t, _ in found]
        return [{"No.": t, "문서": clean(pick(r, "문서"))} for (t, r), v in zip(found, nums)
                if v is None or nums.count(v) > 1]

    def input_files(self):
        """3절 입력 {입력 No. 글자: 연 경로}."""
        return {str(no): self.resolve(raw) for no, raw, _ in self.input_rows()}

    def input_no_of(self, path):
        """이 리포트에 적힌 경로(문서 정보 표 입력 행 경로 등)나 절대 경로와 같은 파일인 3절 행의 입력 No. 글자. 없으면 None."""
        key = self.file_key(path)
        return next((str(no) for no, raw, _ in self.input_rows() if self.file_key(raw) == key), None)

    def input_hashes(self, labels):
        """입력 행 경로마다 [(행 이름, 경로, 입력 확인 값 묶음의 해시)]. 묶음이 입력 No. 형식이면 표 경로와 같은 파일인 3절 행의
        No.로 찾고, 옛 경로 형식이면 같은 파일인 묶음 경로로 찾는다(결정 254). 묶음이 없거나 섞였거나, 표 경로에 맞는 3절 행이나
        그 줄이 없으면 해시 자리가 None 이다."""
        values, form = self.input_values() or {}, self.input_block_form()
        if form == NO_FORM:
            def written(p):
                no = self.input_no_of(p)
                return values.get(no) if no is not None else None
        elif form == PATH_FORM:
            by_file = {self.file_key(p): h for p, h in values.items()}

            def written(p):
                return by_file.get(self.file_key(p))
        else:
            def written(p):
                return None
        return [(label, p, written(p)) for label in labels for p in self.info_paths(label)]

    def stray_input_values(self, labels):
        """입력 확인 값 묶음과 문서 정보 표 입력 행이 맞지 않는 자리의 설명 목록. 옛 경로 묶음은 묶음에만 있는 경로다. 입력 No.
        묶음은 3절에 없는 묶음 No.와, 문서 정보 표 입력 행에 없는 3절 행이다(표와 3절을 직접 대조한다, 결정 254). 표 경로에 맞는
        3절 행이 없는 것은 input_hashes 의 None 자리로 센다."""
        listed = {self.file_key(p) for label in labels for p in self.info_paths(label)}
        form = self.input_block_form()
        if form == PATH_FORM:
            return ["입력 확인 값 묶음에만 있음: %s" % p for p in self.input_values() if self.file_key(p) not in listed]
        if form != NO_FORM:
            return []
        rows = {str(no): raw for no, raw, _ in self.input_rows()}
        out = ["입력 확인 값 묶음의 입력 No.%s 가 설계 리포트 3절에 없음" % no for no in self.input_values() if no not in rows]
        out += ["설계 리포트 3절 입력 No.%s(%s)가 문서 정보 표 입력 행에 없음" % (no, raw) for no, raw in rows.items()
                if self.file_key(raw) not in listed]
        return out

    def has_info_table(self):
        """첫 제목 앞 구간에 표 줄이 있는가. with_input_values 는 이 구간의 표 뒤에 묶음을 쓴다."""
        start, end = self._info_span()
        return any(ln.strip().startswith("|") for ln in self.lines[start:end])

    def with_input_values(self, items):
        """문서 정보 표 아래 입력 확인 값 묶음을 items([(입력 No., 해시 앞 12자)])로 새로 쓴 리포트 글자.
        묶음이 있으면 그 자리에서 바꾸고 없으면 표 뒤에 빈 줄 하나를 두고 넣는다. 부르는 쪽이 문서 정보 표가 있는지 먼저 본다."""
        span = self._info_span()
        lines = list(self.lines)
        INPUT_BLOCK.write(lines, span, max(i for i in range(*span) if lines[i].strip().startswith("|")), items)
        return self._joined(lines)

    def input_paths(self, label):
        return [self.resolve(p) for p in self.info_paths(label)]

    def round_no(self):
        """이 리포트의 차수. 파일 이름으로 정하고(report_round_of_name), 이름이 정해진 형식 밖일 때만 문서 정보 표 「차수」를
        읽으며, 둘 다 없으면 1(결정 204). 「차수」 칸이 파일 이름과 다른지는 관문 1·4(option_gate)가 본다."""
        n = report_round_of_name(self.path)
        if n is not None:
            return n
        n = self.info_round()
        return n if n is not None else 1

    def info_round(self):
        """문서 정보 표 「차수」 칸의 차수. 읽지 못하면 None."""
        m = re.search(r"(\d+)\s*차", self.info.get("차수", ""))
        return int(m.group(1)) if m else None

    def _copy_base(self):  # 회차 사본 이름의 차수 앞부분 <이름>-온톨로지-설계-리포트
        return re.sub(r"(?:-\d+차)?(?:-r\d+)?$", "", nfc(os.path.splitext(os.path.basename(self.path))[0]))

    def round_copies(self):
        """같은 폴더의 이번 차수 회차 사본 <이름>-온톨로지-설계-리포트-N차-r<n>.md 목록."""
        pat = re.compile(r"^%s-%d차-r\d+\.md$" % (re.escape(self._copy_base()), self.round_no()))
        try:
            names = os.listdir(self.folder)
        except OSError:
            return []
        return sorted(os.path.join(self.folder, n) for n in names if pat.match(nfc(n)))

    def round_copy_path(self, n):
        """이번 차수 회차 사본 n 의 경로 <이름>-온톨로지-설계-리포트-N차-r<n>.md."""
        return os.path.join(self.folder, "%s-%d차-r%d.md" % (self._copy_base(), self.round_no(), n))

    # ── 닫힌 값 자리
    def marks(self, mark):
        """mark 가 표 칸 값이거나 줄 전체인 자리 [(줄 번호, 절 번호, 칸 이름, 행 첫 칸)].
        표 칸은 칸 글자가 mark 로 시작하면, 표 밖 줄은 글머리를 뗀 줄 전체가 mark 이면 친다.
        설명 문장 안에 든 같은 낱말은 치지 않는다."""
        out = []
        for i, ln in enumerate(self.lines):
            s = ln.strip()
            if s.startswith("|"):
                cells = af.split_row(s)
                if all(SEPARATOR.fullmatch(c or "-") for c in cells):
                    continue
                head = self._head_of(i)
                for n, c in enumerate(cells):
                    if clean(c).startswith(mark):
                        col = head[n] if head and n < len(head) else None
                        out.append((i + 1, self.section_of(i), col, clean(cells[0]) if cells else ""))
            elif clean(s.lstrip("-* ")) == mark:
                out.append((i + 1, self.section_of(i), None, ""))
        return out

    def _head_of(self, index):
        """index 줄이 든 표의 머리글 norm 칸."""
        i = index
        while i > 0 and self.lines[i - 1].strip().startswith("|"):
            i -= 1
        return [af.norm(c) for c in af.split_row(self.lines[i].strip())]

    def find_lines(self, mark):
        """mark 가 표 칸 값이거나 줄 전체인 줄 번호(1부터)."""
        return sorted({n for n, _, _, _ in self.marks(mark)})

    def pending_outside(self, mark, sections, allow=None, res=None):
        """mark 가 sections 밖에 남은 자리를 res.mismatches 에 더한다. allow 는 (절, 칸 이름) 예외 한 쌍이다."""
        bad = []
        for n, sec, col, first in self.marks(mark):
            if sec in sections:
                continue
            if allow and sec == allow[0] and col and col.startswith(af.norm(allow[1])):
                continue
            bad.append(n)
        where = "%s절 전체" % "·".join(sections)
        if allow:
            where += ", %s절 %s 칸" % (allow[0], {"대표표시": "대표 표시 속성"}.get(allow[1], allow[1]))
        if res is not None:
            res.mismatches += [{"자리": "설계 리포트 %d줄" % n,
                                "까닭": "'%s'는 %s에서만 쓴다" % (mark, where)} for n in bad]
        return bad

    def note_lines(self, prefix):
        return [ln.strip() for ln in self.lines if ln.strip().startswith(prefix)]

    # ── 이름 집합
    def col(self, no, name):
        return [clean(pick(r, name)) for _, r in self.rows(no) if clean(pick(r, name))]

    def names(self, no, name):
        """no 절 name 칸('개념 · 속성' 형식)의 (개념, 속성) 짝 집합."""
        return {pair for _, r in self.rows(no) for pair in concept_props(pick(r, name))}

    def props(self, include_title=True, include_links=True):
        """설계 리포트가 밝힌 (개념, 속성) 이름 집합. 5.1절 사용 속성, 6.3절 개념·속성, 6.1절 식별 속성
        (include_title 이면 대표 표시 속성도), 7절 연결 속성(include_links 이면. 출발·도착 개념의 속성)을 모은다."""
        out = self.names("5.1", "사용 속성") | self.names("6.3", "개념·속성")
        cols = ("식별 속성", "대표 표시 속성") if include_title else ("식별 속성",)
        for _, r in self.rows("6.1"):
            concept = clean(pick(r, "개념"))
            for c in cols:
                cell = pick(r, c)
                names = identifier_props(cell) if c == "식별 속성" else (
                    [] if is_none(cell) or clean(cell).startswith(PENDING) else split_items(cell))
                if concept:
                    out |= {(concept, p) for p in names if not is_none(p)}
        for _, _, pairs, _ in self.link_pairs() if include_links else ():
            out |= pairs
        return {(c, p) for c, p in out if c and p}

    def link_pairs(self):
        """7절 행마다 (No., 관계 이름, (개념, 속성) 짝 집합, 형식 까닭). 칸은 link_join 으로 읽어 (출발, a)·(도착, b)다. '없음'
        류면 빈 집합, 한 짝 형식이 아니면 빈 집합과 까닭이다(결정 267). 까닭은 관문 1·4가 어긋남으로 낸다."""
        out = []
        for no, r in self.rows("7"):
            src, dst = clean(r.get("출발", "")), clean(r.get("도착", ""))
            try:
                join, why = link_join(pick(r, "연결 속성")), None
            except JoinCellError as e:
                join, why = None, str(e)
            pairs = {(src, join[0]), (dst, join[1])} if join else set()
            out.append((no, clean(pick(r, "관계")), {(c, p) for c, p in pairs if c and p}, why))
        return out

    def constraint_rows(self):
        """CONSTRAINT_SECTION 절 「속성과 제약」 표의 행 [ConstraintRow]. 그 절이나 표('속성 유형' 칸이 있는 표),
        CONSTRAINT_COLUMNS 칸이 없으면 ReportError(problem 은 NO_PART). props() 는 이 표를 모으지 않는다."""
        span = section_span(self, CONSTRAINT_SECTION)
        found = [t for t in _tables(self.lines, span) if af.norm("속성 유형") in t[0]] if span else []
        if not found:
            raise ReportError(self.path, NO_PART, "%s절 「속성과 제약」 표('속성 유형' 칸이 있는 표)" % CONSTRAINT_SECTION)
        head, rows = found[0]
        lost = [c for c in CONSTRAINT_COLUMNS if af.norm(c) not in head]
        if lost:
            raise ReportError(self.path, NO_PART, "%s절 「속성과 제약」 표의 %s 칸"
                              % (CONSTRAINT_SECTION, "·".join("'%s'" % c for c in lost)))
        return [ConstraintRow(_row_number(r), r) for r in rows]

    def item_rows(self):
        """ITEM_SECTION 절 항목 분해표의 행 [ItemRow]. 그 절이나 표, ITEM_COLUMNS 칸이 없으면 ReportError(problem 은 NO_PART)."""
        return [ItemRow(_row_number(r), r) for r in self._fixed_table(ITEM_SECTION, ITEM_COLUMNS, "항목 분해표")]

    def item_names(self):
        """항목 분해표를 CQ로 모은 {CQ 번호: 항목 이름 집합}. 항목 칸은 split_items 로 나누고 '해당 없음' 류는 뺀다. CQ 칸에서
        번호를 읽지 못한 행은 뺀다."""
        out = {}
        for row in self.item_rows():
            names = {x for x in split_items(row.cells["항목"]) if not is_none(x)}
            if row.cq and names:
                out.setdefault(row.cq, set()).update(names)
        return out

    def guide_rows(self):
        """GUIDE_SECTION 절 가이드 위반 후보 표의 행 [GuideRow]. 표 대신 '해당 없음' 줄만 둔 절은 []. 그 절이 없거나 표도 그 줄도
        없거나 GUIDE_COLUMNS 칸이 없으면 ReportError(problem 은 NO_PART)."""
        span = section_span(self, GUIDE_SECTION)
        if span and not _tables(self.lines, span) and any(clean(x) == NONE for x in self.lines[span[0]:span[1]]):
            return []
        return [GuideRow(_row_number(r), r) for r in self._fixed_table(GUIDE_SECTION, GUIDE_COLUMNS, "가이드 위반 후보 표")]

    def _fixed_table(self, no, columns, what):
        span = section_span(self, no)
        found = _tables(self.lines, span) if span else []
        if not found:
            raise ReportError(self.path, NO_PART, "%s절 %s" % (no, what))
        head, rows = found[0]
        lost = [c for c in columns if af.norm(c) not in head]
        if lost:
            raise ReportError(self.path, NO_PART, "%s절 %s의 %s 칸" % (no, what, "·".join("'%s'" % c for c in lost)))
        return rows

    def rel_keys(self, no="7"):
        return [(clean(r.get("관계", "")), clean(r.get("출발", "")), clean(r.get("도착", "")))
                for _, r in self.rows(no)]

    def cq_keys(self, no="5.1"):
        return {cq_number(pick(r, "CQ")) for _, r in self.rows(no)} - {None}

    def cited_cqs(self, no, name):
        """no 절 name 칸(근거 CQ)에 적힌 CQ 번호 [(No., CQ 번호)]."""
        return [(n, cq) for n, r in self.rows(no) for cq in cq_list(pick(r, name))]

    @staticmethod
    def int_cell(row, name):
        return first_int(pick(row, name))

    # ── 4절 CQ 명세 표 아래 CQ 확인 값 묶음
    def cq_values(self):
        """4절 CQ 명세 표 아래 CQ 확인 값 묶음 {CQ 번호: '질문 원문 해시 앞 12자/값 뜻·단위 해시 앞 12자/등급'}.
        묶음이 없으면 None. 겹친 번호는 묶음에 적힌 '번호(문서 이름)' 열쇠 그대로다. 한 번호가 또 나오면 앞 줄을 쓴다."""
        span = section_span(self, CQ_SECTION)
        return CQ_BLOCK.read(self.lines, span) if span else None

    def cq_row_keys(self):
        """4절 CQ 명세 행의 열쇠(cq_key) 목록."""
        _, rows = _cq_table(self)
        seen, names = set(), cq_doc_names(self)
        return [k for k in (cq_key(r, seen, names) for r in rows) if k is not None]

    def with_cq_values(self, values):
        """values({CQ 번호: '질문 원문 해시/값 뜻·단위 해시/등급'}) 가운데 4절 CQ 명세 행에 있는 열쇠로 표 아래 CQ 확인 값
        묶음을 새로 쓴 리포트 글자. 묶음이 있으면 그 자리에서 바꾸고 없으면 표 뒤에 빈 줄 하나를 두고 넣는다.
        다른 줄과 칸은 그대로 둔다. 4절 CQ 명세 행이 없으면 글자를 바꾸지 않는다."""
        _, rows = _cq_table(self)
        if not rows:
            return self.text
        lines = list(self.lines)
        kept = {k: values[k] for k in self.cq_row_keys() if k in values}
        end = rows[-1].line
        while end + 1 < len(lines) and lines[end + 1].strip().startswith("|"):
            end += 1
        CQ_BLOCK.write(lines, section_span(self, CQ_SECTION), end, kept.items())
        return self._joined(lines)


class ConstraintRow:
    """6.4절 「속성과 제약」 표 한 행. cells 는 CONSTRAINT_COLUMNS 칸 이름을 열쇠로 한 clean 뒤 글자, no 는 No. 칸,
    line 은 설계 리포트 줄 자리(0부터)다."""
    __slots__ = ("no", "line", "cells")

    def __init__(self, no, row):
        self.no, self.line = no, row.line
        self.cells = {c: clean(row[af.norm(c)]) for c in CONSTRAINT_COLUMNS}

    @property
    def key(self):
        """(개념, 속성). props() 의 열쇠와 같은 모양이다."""
        return self.cells["개념"], self.cells["속성"]


class ItemRow:
    """5.4절 항목 분해표 한 행. cells 는 ITEM_COLUMNS 칸 이름을 열쇠로 한 bare 뒤 글자(관계 표현 「참석」의 낫표가 남는다),
    cq 는 CQ 칸의 첫 CQ 번호(없으면 None), no 는 No. 칸, line 은 설계 리포트 줄 자리(0부터)다."""
    __slots__ = ("no", "line", "cells", "cq")

    def __init__(self, no, row):
        self.no, self.line = no, row.line
        self.cells = {c: bare(row[af.norm(c)]) for c in ITEM_COLUMNS}
        self.cq = cq_number(self.cells["CQ"])


CONDITION_HEAD = "조건 낱말"              # ⑥ 개별 확인 항목 '조건 낱말:<조건 낱말>'의 머리말(SKILL.md ③, 작업목록 33-16)
CONDITION_UNSURE = "가리키는 개념 확인 필요"   # 5.4절 조건 항목 칸 끝 표시. 조건 낱말이 어느 개념의 개체인지 ⑥에서 묻는다
BOUND_OUT = "제외("                       # 5.4절 묶은 개념 칸의 뺀 항목 표기 '제외(9.1절 No.<n>)'의 머리


# 5.4절 조건 항목 하나. row 는 ItemRow, word 는 조건 낱말(항목 칸 끝 표시를 떼고 첫 괄호 앞 글), unsure 는 끝 표시가 있는가,
# named 는 조건 낱말이 부른 6.1절 개념(없으면 None), how 는 그 개념을 찾은 길('이름'·'식별'), by 는 '식별'이면 그 개념의
# 식별 속성으로 실현한 같은 조건 낱말의 5.4절 No. 다
Condition = collections.namedtuple("Condition", "row word unsure named how by", defaults=(None, None, None))


def word_key(text):
    """조건 낱말과 개념 이름의 대조 글자. NFKC 로 맞추고 공백을 뺀다."""
    return squeeze_name(unicodedata.normalize("NFKC", text or ""))


def condition_word(cell):
    """5.4절 조건 항목 칸에서 (조건 낱말, 끝 표시가 있는가). 조건 낱말은 끝 표시 CONDITION_UNSURE 를 뗀 글의 첫 괄호 앞 글이다."""
    text = bare(cell).rstrip(" .")
    unsure = text.endswith(CONDITION_UNSURE)
    if unsure:
        text = text[:-len(CONDITION_UNSURE)]
    return re.split(r"[(（]", text, 1)[0].strip(), unsure


def _name_hit(word, names):
    """조건 낱말이나 그 끝 낱말들(빈칸으로 나눈 뒤쪽 조각)이 개념 이름과 같으면 그 개념. 긴 조각부터 견준다. 한국어 이름
    묶음은 끝 낱말이 무엇인지를 정하므로 '신입 사원'은 개념 '사원'을 부른다."""
    tokens = word.split()
    for i in range(len(tokens)):
        hit = names.get(word_key(" ".join(tokens[i:])))
        if hit:
            return hit
    return None


def conditions(rep):
    """5.4절 조건 항목(쓰임 '조건', 묶은 개념이 '제외(…)'가 아님)마다 Condition. 조건 낱말이 6.1절 개념 이름이거나 그 끝
    낱말들이 개념 이름이면 그 개념을 부른 것이다('이름'). 아니면 같은 조건 낱말의 표시 없는 조건 항목 가운데 묶은 개념의
    6.1절 식별 속성으로 실현한 행들이 가리키는 개념이 하나뿐일 때 그 개념을 부른 것이다('식별'). 같은 낱말을 다른 CQ에서
    그 개념의 개체를 가리키는 값으로 썼기 때문이다. 끝 표시를 단 행도 이 신호를 세고 받는다. 모델이 표시를 달았어도 관문이
    그 낱말을 알아보므로 ⑥에서 묻지 않고 C-조건묶음이 표시를 지우게 한다(작업목록 33-19, 사용자 결정 2026-12-14). 다만 ⑥에서
    사람이 이미 답한 낱말(12절 대상 '조건 낱말:<낱말>')의 표시 행은 답대로 묶고 표시를 남기므로 이 신호를 세지 않는다.
    표나 칸이 없으면 ReportError(NO_PART)."""
    names = {word_key(c): c for c in rep.col("6.1", "개념")}
    ids = {word_key(clean(pick(r, "개념"))): {word_key(p) for p in identifier_props(pick(r, "식별 속성"))}
           for _, r in rep.rows("6.1")}
    rows = []
    for row in rep.item_rows():
        bound = clean(row.cells["묶은 개념"])
        if row.cells["쓰임"] == "조건" and bound and not bound.startswith(BOUND_OUT):
            rows.append((row, bound) + condition_word(row.cells["항목"]))
    by_id, answered = {}, answered_condition_words(rep)
    for row, bound, word, unsure in rows:
        real = concept_props(row.cells["실현"])
        if unsure and word_key(word) in answered:
            continue
        if real and word_key(real[0][0]) == word_key(bound) and word_key(real[0][1]) in ids.get(word_key(bound), ()):
            by_id.setdefault(word_key(word), {}).setdefault(names.get(word_key(bound), bound), row.no)
    out = []
    for row, bound, word, unsure in rows:
        hit = _name_hit(word, names)
        if hit:
            out.append(Condition(row, word, unsure, hit, "이름"))
            continue
        signal = by_id.get(word_key(word), {})
        if len(signal) == 1:
            (concept, no), = signal.items()
            out.append(Condition(row, word, unsure, concept, "식별", no))
        else:
            out.append(Condition(row, word, unsure))
    return out


def answered_condition_words(rep):
    """12절 대상 칸에 '조건 낱말:<낱말>' 열쇠가 있는 낱말의 대조 글자(word_key). ⑥에서 사람이 이미 답한 조건 낱말이다."""
    out = set()
    for _, r in rep.rows("12"):
        for piece in re.split(r"[,、;]| · ", clean(pick(r, "대상"))):
            got = read_key(piece.strip())
            if got and got[0] == CONDITION_HEAD:
                out.add(word_key(got[1]))
    return out


def unsure_condition_words(rep):
    """5.4절에서 끝 표시를 단 조건 항목의 조건 낱말 가운데 관문이 이름이나 식별 신호로 알아보지 못하는 것(conditions 의 named 가
    None). 5.4절 차례이고 대조 글자(word_key)가 같은 낱말은 처음 것 하나다. 관문이 알아보는 낱말은 C-조건묶음이 표시를
    지우게 하므로 ⑥에서 묻지 않는다(작업목록 33-19)."""
    out, seen = [], set()
    for c in conditions(rep):
        if c.unsure and c.named is None and word_key(c.word) not in seen:
            seen.add(word_key(c.word))
            out.append(c.word)
    return out


class GuideRow:
    """9.3절 가이드 위반 후보 표 한 행. cells 는 GUIDE_COLUMNS 칸 이름을 열쇠로 한 bare 뒤 글자(요소 「사원 정보」의 낫표가
    남는다)다."""
    __slots__ = ("no", "line", "cells")

    def __init__(self, no, row):
        self.no, self.line = no, row.line
        self.cells = {c: bare(row[af.norm(c)]) for c in GUIDE_COLUMNS}


def cq_doc_names(rep):
    """문서 정보 표 「CQ 문서」 행 경로들의 파일 이름."""
    return [nfc(os.path.basename(p)) for p in rep.info_paths("CQ 문서")]


def source_name(cell, names):
    """출처 칸 글자에 든 문서 이름. names 가운데 칸에 든 가장 긴 이름이고, 확장자까지 든 이름을 먼저 찾고 없으면
    확장자를 뗀 이름으로 찾는다. 짧은 이름이 다른 이름 안에 들어 있어도 긴 이름을 고른다. 없으면 None."""
    text = nfc(clean(cell))
    for part in (lambda n: n, lambda n: os.path.splitext(n)[0]):
        found = [n for n in names if part(n) and part(n) in text]
        if found:
            return max(found, key=lambda n: len(part(n)))
    return None


def cq_key(row, seen, names):
    """CQ 명세 행의 열쇠. 'CQ 번호' 칸의 번호이고, 앞 행에 같은 번호가 있으면 둘째 행부터 '번호(문서 이름)' 이다.
    문서 이름은 출처 칸에서 source_name 이 names(문서 정보 표 「CQ 문서」 행 파일 이름) 가운데 고른 것이고, 찾지
    못하면 번호만 쓴다. seen 은 앞 행에서 본 번호 집합이고 이 함수가 번호를 더한다. 번호가 없으면 None."""
    no = cq_number(pick(row, "CQ 번호"))
    if no is None:
        return None
    if no not in seen:
        seen.add(no)
        return no
    name = source_name(pick(row, "출처"), names)
    return "%s(%s)" % (no, name) if name else no


def round_of_name(path):
    """파일 이름의 차수. '-N차' 나 '-N차-r<n>' 형식이 아니면 None."""
    m = re.search(r"-(\d+)차(?:-r\d+)?\.md$", nfc(os.path.basename(path or "")))
    return int(m.group(1)) if m else None


REPORT_FILE = re.compile(r"^.+-온톨로지-설계-리포트(?:-r\d+)?\.md$")   # 차수를 붙이지 않은 설계 리포트 이름(1차)


def report_round_of_name(path):
    """설계 리포트 파일 이름의 차수(결정 204). '-N차'·'-N차-r<n>'이면 N, '<이름>-온톨로지-설계-리포트.md'이면 1, 그 밖은 None."""
    n = round_of_name(path)
    if n is not None:
        return n
    return 1 if REPORT_FILE.match(nfc(os.path.basename(path or ""))) else None


def prev_report_name(path, n):
    """n차 설계 리포트(파일 이름 path)의 앞 차수 설계 리포트 파일 이름. 이름 끝 '-N차'·'-r<n>'을 떼고, 1차면 차수를 붙이지
    않는다(결정 204)."""
    base = re.sub(r"(?:-\d+차)?(?:-r\d+)?\.md$", "", nfc(os.path.basename(path or "")))
    return "%s.md" % base if n - 1 <= 1 else "%s-%d차.md" % (base, n - 1)


def prev_report_path(rep):
    """설계 리포트 rep 의 문서 정보 표 '앞 차수 설계 리포트' 행이 가리키는 파일을 같은 폴더에서 연 경로(결정 304). 적힌 글의
    마지막 경로 토막만 쓰고 폴더 부분은 보지 않는다. 작업 폴더를 복사하거나 옮겨도 이어 가게 하려는 것이다(결정 254). 행이
    없거나 '해당 없음'이면 None 이다."""
    written = rep.info_path("앞 차수 설계 리포트")
    if not written:
        return None
    return os.path.join(rep.folder, os.path.basename(clean(written).rstrip("/")))


def old_report(rep):
    """문서 정보 표 '스킬 판본'이 재생성 경계(rc.REGENERATE_BEFORE)보다 앞인 설계 리포트인가. 읽는 쪽은 옛 형식을 읽지 않고
    재생성 멈춤으로 끝낸다. 행이 없거나 판본 형식이 아니면 거짓이다."""
    return rc.before_regenerate(clean(rep.info.get("스킬 판본", "")))


def read_report(path, cls=None):
    """설계 리포트를 읽는다. 읽지 못하면 ReportError. cls 를 주면 Report 를 이은 그 클래스로 돌려준다."""
    try:
        text = di.read_text(path)
    except ReportError:
        raise
    except di.ReadError as e:
        raise ReportError(e.path, e.problem, e.detail)
    lines = text.splitlines()
    return (cls or Report)(path, lines, af.info_table(lines), af.headings(lines), text)


# ── CQ 명세와 CQ 확인 값 ──────────────────────────────────────────────────────

SPEC_COLUMNS = ("CQ 번호", "질문 원문", "출처", "등급/필수 여부", "통과 조건", "값 뜻·단위")   # CQ 명세 표에서 읽는 칸(결정 332)
UNSURE = "확인 필요"
EXCLUDED_CQ = "이번 범위에서 제외된 CQ"     # ① 명세에 없는 물음의 셋째 선택지이자 9.1절 제외 사유 유형(결정 246·264)
EXCLUDED_CQ_REASON = "이번 범위에서 제외된 CQ(CQ 문서가 답할 수 없다고 밝힘)"   # 9.1절 그 행의 제외 사유 글자


def excluded_cq_rows(rep):
    """9.1절 행 가운데 제외 사유가 EXCLUDED_CQ 로 시작하는 [(No., 행)](결정 264). 관문 1·2와 검증 분석이 함께 센다."""
    return [(no, r) for no, r in rep.rows("9.1") if clean(pick(r, "제외 사유")).startswith(EXCLUDED_CQ)]


def excluded_cq_count(rep):
    """9.1절 '이번 범위에서 제외된 CQ' 행의 서로 다른 물음 수(결정 333). 항목 칸 글자의 <br> 과 빈칸을 빈칸 하나로 맞춰 견준다."""
    return len({re.sub(r"\s+", " ", re.sub(r"<br\s*/?>", " ", pick(r, "항목"))).strip() for _, r in excluded_cq_rows(rep)})


class SpecRow:
    """4절 CQ 명세 표 한 행. key 는 CQ 확인 값 묶음의 열쇠(cq_key), no 는 CQ 번호, text 는 질문 원문 칸 글자(막은
    세로줄만 푼 그대로), source·grade·value 는 출처·등급/필수 여부·값 뜻·단위 칸의 clean 뒤 글자, line 은 설계
    리포트 줄 자리(0부터)다. note 는 비고 칸의 clean 뒤 글자다(칸이 없으면 빈 글자, 결정 264). cond 는 통과 조건 칸의 clean 뒤
    글자다(결정 332)."""
    __slots__ = ("key", "no", "text", "source", "grade", "value", "cond", "note", "line")

    def __init__(self, key, row):
        self.key, self.no, self.text = key, cq_number(pick(row, "CQ 번호")), pick(row, "질문 원문")
        self.source, self.grade, self.value = (clean(pick(row, c)) for c in ("출처", "등급/필수 여부", "값 뜻·단위"))
        self.cond = clean(pick(row, "통과 조건"))
        self.note = clean(pick(row, "비고"))
        self.line = row.line


def read_cq_spec(rep):
    """CQ_SECTION 절 CQ 명세 표의 행 [SpecRow]. 그 절이나 표('CQ 번호' 칸이 있는 표), SPEC_COLUMNS 칸이 없으면
    ReportError(problem 은 NO_PART)."""
    head, rows = _cq_table(rep)
    if head is None:
        raise ReportError(rep.path, NO_PART, "%s절 CQ 명세 표('CQ 번호' 칸이 있는 표)" % CQ_SECTION)
    lost = [c for c in SPEC_COLUMNS if af.norm(c) not in head]
    if lost:
        raise ReportError(rep.path, NO_PART, "%s절 CQ 명세 표의 %s 칸" % (CQ_SECTION, "·".join("'%s'" % c for c in lost)))
    seen, names = set(), cq_doc_names(rep)
    return [SpecRow(cq_key(r, seen, names), r) for r in rows]


BASIS_HEAD, ORDER_HEAD = "- 필수 CQ 기준:", "- 필수 질문 차례 결과:"   # 4절 건수 줄 아래 두 줄의 앞머리
ALL_CQ = "전체 CQ(필수 등급 판별 불가)"
ORDER_KINDS = ("CQ 문서 등급 '", "CQ 문서 최고 등급 '")              # 스킬이 CQ 문서 차례로 낸 기준 표기의 앞머리
BASIS_KINDS = ORDER_KINDS + ("사람이 정한 등급 '",)                  # 기준 줄에는 사람이 ①에서 정한 갈래가 더 있음


def spec_lines(rep, head):
    """4절(CQ_SECTION) 안에서 head 로 시작하는 줄(앞뒤 공백을 걷은 글자)의 목록. 4절이 없으면 빈 목록."""
    span = section_span(rep, CQ_SECTION)
    return [ln.strip() for ln in rep.lines[span[0]:span[1]] if ln.strip().startswith(head)] if span else []


def basis_grades(text):
    """기준 표기 글자에서 작은따옴표 안 등급 말 튜플(적힌 차례, 앞뒤 공백을 걷음). 없으면 빈 튜플."""
    return tuple(w.strip() for w in re.findall(r"'([^']+)'", text or ""))


def read_basis(text, kinds):
    """기준 표기 글자 하나를 (표기, 등급 말 튜플)로. 「전체 CQ(필수 등급 판별 불가)」면 빈 튜플이다. 백틱이 있거나, 뼈대
    자리표시(「 / 」로 이은 갈래 목록이나 「<말>」)가 남았거나, kinds 앞머리로 시작하지 않거나, 등급 말이 없으면 None."""
    if "`" in text or " / " in text or "<말>" in text:  # 뼈대 자리표시 줄을 채우지 않고 둔 것도 읽지 않음
        return None
    if text == ALL_CQ:
        return text, ()
    words = basis_grades(text)
    return (text, words) if text.startswith(kinds) and words else None


def required_cq_basis(rep):
    """4절 「- 필수 CQ 기준: <기준 표기>. 필수 CQ n건(CQ 번호)」 줄의 (기준 표기, 등급 말 튜플). 빈 튜플은 모든 CQ를 필수로
    본다는 뜻이다. 줄이 없거나 둘 이상이거나, 「. 필수 CQ」가 없거나, 백틱이나 뼈대 자리표시가 남았거나, 표기가 네 갈래(CQ 문서
    등급·CQ 문서 최고 등급·사람이 정한 등급·전체 CQ) 밖이면 None. 「필수 질문은」 줄은 읽지 않는다. 증분·관문·검증 분석 스크립트가 이 함수 하나로
    기준 줄을 읽는다."""
    lines = spec_lines(rep, BASIS_HEAD)
    if len(lines) != 1 or ". 필수 CQ" not in lines[0]:
        return None
    return read_basis(lines[0][len(BASIS_HEAD):].split(". 필수 CQ")[0].strip(), BASIS_KINDS)


def required_cqs(rep):
    """필수 CQ 번호 집합. 4절 필수 CQ 기준 줄의 등급 말로 가리고, 그 줄을 읽지 못하거나 기준이 전체 CQ이면 모든 CQ, 등급이
    「확인 필요」인 CQ도 필수로 본다. ⑥ 개별 확인 항목(결정 182)과 빼면 필수 CQ가 답 요소를 잃는 원천 확인 항목(결정 193)이
    같은 기준을 쓴다."""
    basis = required_cq_basis(rep)
    words = basis[1] if basis else ()
    try:
        spec = read_cq_spec(rep)
    except ReportError:
        spec = []
    return {r.no for r in spec if r.no and (not words or r.grade in words or r.grade == UNSURE)}


def required_cq_order(rep):
    """4절 「- 필수 질문 차례 결과: <차례 표기>」 줄의 (값, 줄 수). 값은 줄이 하나이고 표기가 세 갈래(CQ 문서 등급·CQ 문서
    최고 등급·전체 CQ) 가운데 하나면 (표기, 등급 말 튜플)이고, 그 밖(줄 없음·둘 이상·백틱·「사람이 정한 등급」 포함)은 None.
    줄 수는 그 줄의 수다."""
    lines = spec_lines(rep, ORDER_HEAD)
    value = read_basis(lines[0][len(ORDER_HEAD):].strip(), ORDER_KINDS) if len(lines) == 1 else None
    return value, len(lines)


def spec_numbers(rep):
    """4절 CQ 명세의 CQ 번호 집합."""
    return {r.no for r in read_cq_spec(rep)} - {None}


def spec_grade(grade):
    """CQ 확인 값 셋째 토막. 관문 1 때 '등급/필수 여부' 칸 글자를 봉인한 값이고, 「확인 필요」 이거나 비면 '-' 다."""
    return "-" if not grade or grade.startswith(UNSURE) else grade


def spec_hashes(rep):
    """4절 CQ 명세에서 셈한 {열쇠: '질문 원문 해시 앞 12자/값 뜻·단위 해시 앞 12자/등급'}. 두 칸은 clean 뒤 글자로
    세고 셋째 토막은 spec_grade 다. 질문 원문이나 값 뜻·단위 칸이 빈 행은 값을 내지 않는다. 한 열쇠가 또 나오면
    앞 행을 쓴다."""
    out = {}
    for r in read_cq_spec(rep):
        text = clean(r.text)
        if r.key is not None and text and r.value:
            out.setdefault(r.key, "%s/%s/%s" % (sha12_text(text), sha12_text(r.value), spec_grade(r.grade)))
    return out


def cq_change(kept, now):
    """CQ 확인 값(kept)과 다시 셈한 값(now)의 갈래. 같으면 None.
    더함(CQ 명세에만 있음)·뺌(묶음에만 있음)·문장 바뀜·값 칸 바뀜·등급 바뀜 가운데 하나다."""
    if kept == now:
        return None
    if kept is None:
        return "더함"
    if now is None:
        return "뺌"
    old_q, old_v, old_grade = kept.split("/", 2)
    new_q, new_v, new_grade = now.split("/", 2)
    if old_q != new_q:
        return "문장 바뀜"
    if old_v != new_v:
        return "값 칸 바뀜"
    return "등급 바뀜" if old_grade.strip() != new_grade else None


def cq_hash_diff(rep):
    """CQ 명세를 다시 셈한 번호별 세 토막 값이 4절 CQ 명세 표 아래 CQ 확인 값 묶음과 다른 CQ마다 (번호, 갈래, 묶음
    값, 다시 셈한 값). 번호 차례다. 묶음이 없으면 빈 묶음과 대조한 것과 같으므로, 부르는 쪽이 has_cq_hash 로 먼저
    가른다."""
    kept = rep.cq_values() or {}
    now = spec_hashes(rep)
    out = []
    for no in sorted(set(now) | set(kept)):
        kind = cq_change(kept.get(no), now.get(no))
        if kind:
            out.append((no, kind, kept.get(no), now.get(no)))
    return out


# ── 이름 집합과 두 리포트 차이 ────────────────────────────────────────────────

def names(rep):
    """설계 리포트의 이름 집합. ('개념', 이름)·('속성', 개념, 속성)·('관계', 관계, 출발, 도착).
    대표 표시 속성 칸은 설계 단계 판에서 비워 두는 칸이라 넣지 않는다."""
    return ({("개념", n) for n in rep.col("6.1", "개념")}
            | {("속성", c, p) for c, p in rep.props(include_title=False)}
            | {("관계",) + k for k in rep.rel_keys("7")})


def key_text(key):
    """대상 키 글자. 개념 이름, '개념 › 속성', '관계(출발 → 도착)'."""
    kind, rest = key[0], key[1:]
    if kind == "속성":
        return "%s › %s" % rest
    if kind == "관계":
        return "%s(%s → %s)" % rest
    return rest[0] if len(rest) == 1 else " · ".join(rest)


def keys(rep):
    """두 리포트를 대조할 절별 열쇠. 5.1절 (출처, CQ 번호) → 행, 6.1절 개념 이름, 7절 (관계, 출발, 도착)."""
    q = {(clean(pick(r, "출처")), cq_number(pick(r, "CQ"))): r for _, r in rep.rows("5.1")}
    return q, set(rep.col("6.1", "개념")), set(rep.rel_keys("7"))


def report_diff(prev, rep):
    """앞 판(prev)과 지금 판(rep)의 차이. 건수로 접지 않고 바뀐 것을 모두 이름으로 낸다. 개념은 이름, 관계는
    '관계(출발 → 도착)', 5.1절 행은 'CQ 번호(출처)'이고 목록마다 글자 차례다. 5.1절은 더함·뺌·바뀐 행을 모두 바뀐 행으로 본다."""
    pq, pc, pr = keys(prev)
    q, c, r = keys(rep)

    def rels(found):
        return sorted(key_text(("관계",) + k) for k in found)

    def rows(found):
        return sorted("%s(%s)" % (number or "CQ 번호 없음", source) for source, number in found)

    return {"concepts_added": sorted(c - pc), "concepts_removed": sorted(pc - c),
            "rels_added": rels(r - pr), "rels_removed": rels(pr - r),
            "q_changed": rows(k for k in set(pq) | set(q) if pq.get(k) != q.get(k))}


# ── 정의 문서와 대조 ─────────────────────────────────────────────────────────

def diff_row(kind, key, branch, form=None):
    """설계 차이 한 건. 종류·대상 키·갈래와, 구조 패턴 갈래면 패턴 이름."""
    text = key_text((kind,) + (tuple(key) if isinstance(key, tuple) else (key,)))
    row = {"종류": kind, "대상 키": text, "갈래": branch}
    if form:
        row["패턴"] = form
    return row


def prop_keys(pairs):
    """names() 와 같은 속성 열쇠 (개념, 속성)."""
    return {(c, p) for c, p in pairs}


def squeeze_name(text):
    """이름 대조 글자. 설계 리포트는 사람용(띄어 쓴) 이름을, 정의 문서는 공백 없는 등록 이름을 쓰므로 공백을 뺀다(결정 171)."""
    return re.sub(r"\s+", "", text or "")


def squeeze_name_key(key):
    """이름이나 이름 짝(개념, 속성 등)의 공백을 뺀 대조 열쇠."""
    return tuple(squeeze_name(k or "") for k in key) if isinstance(key, tuple) else squeeze_name(key)


def same_name(a, b):
    """설계 리포트 이름(또는 12절 대상)과 정의 문서 등록 이름이 같은 요소를 가리키는가. 공백을 빼고 견준다(결정 171·187)."""
    return squeeze_name_key(a) == squeeze_name_key(b)


_sq = squeeze_name_key


def spaced_name_clashes(rep):
    """설계 리포트에서 공백을 빼면 같아지는 서로 다른 이름 [(종류, 이름들)]. 개념끼리, 한 개념 안 속성끼리, 관계끼리 센다.
    공백을 뺀 글자로 정의 문서와 견주므로(design_diff) 이런 두 이름은 정의 문서에서 가를 수 없다(결정 171)."""
    groups = {}
    for _, r in rep.rows("6.1"):
        name = clean(pick(r, "개념"))
        if name and not is_none(name):
            groups.setdefault(("개념", squeeze_name(name)), set()).add(name)
    for c, p in rep.props():
        groups.setdefault(("속성", squeeze_name(c), squeeze_name(p)), set()).add("%s · %s" % (c, p))
    for name, _, _ in rep.rel_keys("7"):
        if name and not is_none(name):
            groups.setdefault(("관계", squeeze_name(name)), set()).add(name)
    return [(key[0], sorted(names)) for key, names in sorted(groups.items()) if len(names) > 1]


def design_diff(rep, idx):
    """설계 리포트(6.1·속성·7절)와 정의 문서 색인(DefinitionIndex)의 이름 차이 [차이 한 건].
    이름은 공백을 뺀 글자로 견준다(결정 171). 차이 행에는 더함이면 정의 문서 이름, 그 밖은 설계 리포트 이름을 적는다.
    이름이 바뀌면 짝짓지 않고 뺌·더함 두 건으로 낸다. 갈래는 더함·뺌·관계 방향·연결 속성·속성 수·식별 속성·구조 패턴
    가운데 하나다. 식별 속성은 6.1절 식별 속성 칸과 정의 문서 PK 표시가 다른 개념이다(결정 273. 정의 문서 첫 표를 읽지
    못한 개념은 견주지 않는다). 관계 방향은 출발과 도착이 맞바뀐 관계와, 7절 '방향' 칸과 정의 문서 방향 칸이 다른 관계다(두 칸은
    di.read_direct 로 규격 이름에 맞춰 견주고, 어느 한쪽을 읽지 못하면 견주지 않는다)."""
    out = []
    want = {squeeze_name(clean(pick(r, "개념"))): (clean(pick(r, "개념")), r) for _, r in rep.rows("6.1") if clean(pick(r, "개념"))}
    have = {squeeze_name(c.name): c for c in idx.concepts if c.name}
    out += [diff_row("개념", have[n].name, "더함") for n in sorted(set(have) - set(want))]
    out += [diff_row("개념", want[n][0], "뺌") for n in sorted(set(want) - set(have))]
    p_want = {_sq(k): k for k in prop_keys(rep.props())}
    p_have = {_sq(k): k for k in prop_keys((c.name, p.name) for c in idx.concepts for p in c.children if c.name and p.name)}
    out += [diff_row("속성", p_have[k], "더함") for k in sorted(set(p_have) - set(p_want))]
    out += [diff_row("속성", p_want[k], "뺌") for k in sorted(set(p_want) - set(p_have))]
    for n in sorted(set(want) & set(have)):      # 보조 갈래
        written = rep.int_cell(want[n][1], "속성 수")
        if written is not None and written != len([p for p in have[n].children if p.name]):
            out.append(diff_row("개념", want[n][0], "속성 수"))
        keys = {squeeze_name(p) for p in identifier_props(pick(want[n][1], "식별 속성"))}
        marked = idx.pk_rows(have[n])                  # 첫 표를 읽지 않았으면 None
        if marked is not None and keys != {squeeze_name(p.name) for p in marked}:
            out.append(diff_row("개념", want[n][0], "식별 속성"))
    rels = {_sq(k): (k, r) for k, (_, r) in zip(rep.rel_keys("7"), rep.rows("7"))}
    got = {_sq((e.name, e.source, e.target)): e for e in idx.relations}
    for k in sorted(set(got) - set(rels)):
        e = got[k]
        out.append(diff_row("관계", (e.name, e.source, e.target), "관계 방향" if (k[0], k[2], k[1]) in rels else "더함"))
    for k in sorted(set(rels) - set(got)):
        if (k[0], k[2], k[1]) not in got:
            form = clean(pick(rels[k][1], "구조 패턴"))
            out.append(diff_row("관계", rels[k][0], "구조 패턴" if form and not is_none(form) else "뺌",
                                form if form and not is_none(form) else None))
    for k in sorted(set(rels) & set(got)):
        try:
            join = link_join(pick(rels[k][1], "연결 속성"))
        except JoinCellError:
            join = (clean(pick(rels[k][1], "연결 속성")),) * 2   # 한 짝 형식 밖 칸은 관문 1·4가 막는다. 차이로는 다른 값으로 본다
        if join and {squeeze_name(j) for j in join} != {squeeze_name(got[k].source_prop), squeeze_name(got[k].target_prop)}:
            out.append(diff_row("관계", rels[k][0], "연결 속성"))
        want_dir, have_dir = di.read_direct(clean(rels[k][1].get("방향", ""))), di.read_direct(got[k].direct)
        if want_dir and have_dir and want_dir != have_dir:
            out.append(diff_row("관계", rels[k][0], "관계 방향"))
    return out
