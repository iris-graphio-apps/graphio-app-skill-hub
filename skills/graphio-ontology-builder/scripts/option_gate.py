#!/usr/bin/env python3
"""설계 옵션 관문 검사 공용 모듈. 도구가 아니다. principle_gate.py 가 관문 1·4에서 불러 쓴다(17 설계 문서 3.6·4.4·
4.5·6.9·7.2·17·18장, 결정 146·150·151·153·154·161·163·164·165~173·178·187~191). 12절 대상 대조(names_target)와 원천 위치의 문서
이름 읽기(place_document)는 원천 대조 검사(source_match.py)와 증분(input_delta.py source_rows)도 같은 함수를 쓴다.

    import option_gate as og
    og.check(rep, res)                  # 2절 옵션 두 행과 출처 '요청 <ID>'·차수 사이 값·승인된 재생성 차수의 요청 값, 문서 정보 표
                                        # '원천 대조 보고서' 행, 5.1절 홉 수 상한·상한 처리, 6.5절 원천 참고 기록, 6.1절
                                        # 근거 CQ, 6.3절 요구 근거, 공백을 빼면 같은 이름. hop_limits 목록을 돌려준다
    og.check_round_rows(rep, res)       # og.check 를 나눈 하위 검사. 출구 관문(stage_gate.py)이 검사 하나씩 부른다.
    og.check_option_rows(rep, res)      # check_round_rows, check_identifiers, check_option_rows(읽은 옵션을 돌려줌),
    og.check_names(rep, res)            # check_names, check_concept_cqs, check_added_props, check_link_props,
    og.check_record(rep, res) ...       # check_record, check_hops(hop_limits 를 돌려줌). og.check 는 이것들을 이 차례로 부른다
    og.check_record(rep, res, kinds, shape=False)  # 6.5절 가운데 kinds 요소 종류의 행만. 출구 관문이 걸음마다 나눠 부른다
    og.check_relation_names(rep, res)   # 출구 관문 L-이름(관계 이름 틀과 겹침). og.check 에는 없다
    og.relation_name_faults(rep)        # L-이름에 걸리는 7절 행 [NameFault]. 관계 검사 도구도 이것을 읽는다
    og.human_mark(rep, cell, name)      # 7절 칸의 사람 수정·직접 입력 표기와 12절 대조(결정 130·163·164)
    og.requested_options(rep)           # 승인된 재생성 차수에서 승인 요청으로 정한 옵션 {key: (값, 요청 ID)}. ①에서 바꾸지 않는다
    og.regenerated(rep, n)              # n차가 같은 작업 폴더의 승인된 재생성으로 만든 차수인가(결정 204·262·263)
    og.check_requested_options(rep, res, opts)  # 그 옵션의 2절 값·출처 대조. 관문 1·4와 ① 멈춤 질문 파일 검사가 부른다
    og.find_marks(cell)                 # 칸 글의 12절 표기 [(Mark, No.)]
    og.mark_fault(rep, mark, no, key)   # 표기가 12절 행과 맞으면 None, 아니면 까닭. key 는 요소·CQ 열쇠
    og.names_target(row, key)           # 12절 행의 대상·연쇄 대상 조각 가운데 key 와 공백을 빼고 같은 것이 있는가(결정 165·187)
    og.place_document(place, names)     # 원천 위치 글의 (문서 이름, 나머지). 빈칸 든 문서 이름을 받고 가장 긴 표기 하나만 본다(결정 167·268)
    og.source_mentioned(text, names)    # 글이 원천 역할 문서를 가리키는가. 확장자를 뗀 이름의 원천 위치도 본다(결정 189)

res 는 principle_gate 와 같은 관문 결과(missing 문자열 목록, mismatches {"자리", "까닭"} 목록)이고 여기서는 더하기만 한다.
설계 리포트의 절·칸이 없는 것은 예외가 아니라 빠짐으로 센다.
"""
import json
import os
import re
from collections import namedtuple

import analyze_findings as af
import definition_index as di
import design_options as opt
import design_report_index as dri

# ── 12절 표기(결정 130·150·161·163) ───────────────────────────────────────────
LOG_SECTION = "12"
APPLIED_STATE = "적용"
# 12절 적용 상태 닫힌 값. 수정 요청서(fix_plan.REQUEST_ROW)와 관문이 이 목록 하나를 읽는다(결정 264)
APPLIED_STATES = (APPLIED_STATE, "적용 안 됨(대상이 사라짐)", "적용 안 됨(입력 변경 필요)")
UNLISTED_STOP = "참고 문서 역할 가리기(①)"     # ① 명세에 없는 물음 행과 ① 홉 수 행의 멈춤 이름(결정 192·264·275)
SOURCE_STOPS = ("원천 확인(③)", "원천 확인(④)", "원천 확인(⑤)")
HOP_STOP = "홉 수 상한(⑤)"
FROM_STOP = ("사람", "기본값(사람 확인 없음)")    # 새 멈춤 답의 정한 쪽 앞머리
# stops·chosen 이 None 이면 그 칸을 보지 않는다. '사람 수정'은 ⑥ 답 '다'와 --note 요청이라 멈춤과 고른 값이 정해져 있지 않다
Mark = namedtuple("Mark", "name stops chosen decided")
MARKS = (
    Mark("사람 수정", None, None, ("사람 수정",)),
    Mark("원천에 없음 · 남김", SOURCE_STOPS, "남김", FROM_STOP),
    Mark("원천에 없음 · 뺌", SOURCE_STOPS, "뺌", FROM_STOP),
    # 고른 값은 선택지 이름 그대로다. 표기 이름은 알려 준 위치로 다시 판정해 '있음'이 된 결과라 '정정'이다(결정 172)
    Mark("원천 위치 정정", SOURCE_STOPS, "원천 위치 알려 줌", FROM_STOP),
    Mark("상한 예외", (HOP_STOP,), "상한 예외로 둠", FROM_STOP),
    Mark("지름길 관계", (HOP_STOP,), "지름길 관계 더함", FROM_STOP),
    # 단계 끝 멈춤의 「직접 입력」 답. 사람이 쓴 글은 12절 원문 칸에 있고 사전 지시는 기본값만 쓰므로 정한 쪽은 '사람'뿐이다
    Mark("직접 입력", SOURCE_STOPS + (HOP_STOP,), "직접 입력", ("사람",)),
    # ⑥ 경로 없는 필수 CQ 항목에서 「고쳐서 경로를 만듦」을 받아 고친 요소(결정 206). 고친 요소 열쇠는 그 행의 연쇄 대상에 있다
    Mark("경로 만듦", ("설계안 확인",), "고쳐서 경로를 만듦", ("사람",)),
)
MARK_BY_NAME = {m.name: m for m in MARKS}
MARK_RE = re.compile(r"(%s)\(12절 No\.\s*([^)\s][^)]*?)\s*\)" % "|".join(re.escape(m.name) for m in MARKS))
KEEP, DROP, FIXED, EXCEPT, SHORTCUT, DIRECT = (MARK_BY_NAME[n] for n in ("원천에 없음 · 남김", "원천에 없음 · 뺌", "원천 위치 정정",
                                                                         "상한 예외", "지름길 관계", "직접 입력"))
SOURCE_MARKS, HOP_MARKS = (KEEP, DROP, FIXED, DIRECT), (EXCEPT, SHORTCUT, DIRECT)
# ① 홉 수 답으로 정한 5.1절 홉 수 상한 칸의 표기(결정 275). 칸 형식이 다르므로 MARKS(MARK_RE)에 넣지 않고 mark_fault 로만 대조한다
OPTION_PICK = Mark(opt.HOP_PICK_OPTION, (UNLISTED_STOP,), opt.HOP_PICK_OPTION, ("사람",))
DIRECT_PICK = Mark(opt.HOP_PICK_DIRECT, (UNLISTED_STOP,), opt.HOP_PICK_DIRECT, ("사람",))


def find_marks(cell):
    return [(MARK_BY_NAME[m.group(1)], m.group(2)) for m in MARK_RE.finditer(dri.clean(cell or ""))]


# 12절 대상·연쇄 대상 칸을 조각으로 나누는 구분 글자(결정 165). 쉼표·쌍반점·<br>과, 뒤에 절 번호('<n>절')나 열쇠 머리말
# ('<종류>:')이 오는 ' · '다. --apply 행의 대상은 계획 행의 report_places 를 ' · '로 이은 것이다. 속성 열쇠
# '속성:<개념> · <속성>' 안의 ' · ' 뒤에는 속성 이름이 오므로 나누지 않는다
TARGET_SPLIT = re.compile(r"\s*(?:[,;、]|<br\s*/?>)\s*|\s+·\s+(?=[`*「]*(?:\d+(?:\.\d+)*\s*절|(?:%s)\s*:))"
                          % "|".join(map(re.escape, dri.KEY_HEADS)))
KEY_FORM = re.compile(r"^(개념|속성|관계|연결 키|CQ|홉 수)\s*:\s*")
FREE_HEAD = re.compile(r"^(?:\d+(?:\.\d+)*절\s*(?:No\.\s*\S+)?\s*)?(?:(?:개념|속성|관계|연결 키)\s+)?")


def cell_pieces(cell):
    """칸 글을 구분 글자(TARGET_SPLIT)로 나눈 조각 목록. 빈 조각과 '해당 없음'은 뺀다. <br>은 dri.clean 이 빈칸으로
    바꾸므로 서식 표지를 걷기 전에 나눈다(결정 165)."""
    out = []
    for piece in TARGET_SPLIT.split(cell or ""):
        piece = dri.clean(piece)
        if piece and not dri.is_none(piece):
            out.append(piece)
    return out


def target_pieces(row):
    """12절 행의 대상·연쇄 대상 칸 조각 목록. 열쇠 앞머리 '<종류>:' 뒤 빈칸은 뗀다."""
    return [KEY_FORM.sub(lambda m: m.group(1) + ":", piece) for col in ("대상", "연쇄 대상")
            for piece in cell_pieces(dri.pick(row, col))]


def names_target(row, key, free_name=None):
    """12절 행의 대상이나 연쇄 대상 조각 하나가 key(요소 열쇠나 'CQ:<번호>')와 같은가(결정 165). 12절 대상은 설계 리포트
    이름으로도 정의 문서 등록 이름으로도 적히므로 공백을 빼고 견준다(결정 187). free_name 을 주면 열쇠 형식이 아닌
    조각(⑥ 답 '다'·--note 의 '7절 No.1 <관계 이름>' 등)도 앞머리 절 번호·No.·요소 종류 낱말과 따옴표를 뗀 글자가
    free_name 과 같을 때 받는다('사람 수정' 표기만 쓴다)."""
    for piece in target_pieces(row):
        if dri.same_name(piece, key):
            return True
        if free_name is not None and not KEY_FORM.match(piece) \
                and dri.same_name(FREE_HEAD.sub("", piece).strip("'\"‘’“”「」 "), free_name):
            return True
    return False


def mark_fault(rep, mark, no, key, what="이 요소의 열쇠가", free_name=None):
    """표기가 12절 행과 맞으면 None, 아니면 까닭. 맞는 행은 No.가 그 번호이고, 멈춤 칸과 고른 값이 표기에 맞으며, 정한 쪽이
    표기가 받는 말로 시작하고, 적용 상태가 '적용'이며, 대상이나 연쇄 대상 조각 하나가 key 와 같은 행이다(names_target).
    '직접 입력'은 원문 칸에 사람이 쓴 글이 있어야 한다."""
    row = next((r for n, r in rep.rows(LOG_SECTION) if str(n) == no), None)
    if row is None:
        return "12절에 No.%s 행이 없다" % no
    stop, chosen = dri.clean(dri.pick(row, "멈춤")), dri.clean(dri.pick(row, "고른 값"))
    decided, state = dri.clean(dri.pick(row, "정한 쪽")), dri.clean(dri.pick(row, "적용 상태"))
    if mark.stops is not None and stop not in mark.stops:
        return "12절 No.%s 행의 멈춤이 %s 가운데 하나가 아니다(적힌 값 '%s')" % (no, _quoted(mark.stops), stop)
    if mark.chosen is not None and not chosen.startswith(mark.chosen):
        return "12절 No.%s 행의 고른 값이 표기가 받는 값('%s')과 다르다(적힌 값 '%s')" % (no, mark.chosen, chosen)
    if not decided.startswith(mark.decided):
        return "12절 No.%s 행의 정한 쪽이 %s(으)로 시작하지 않는다(적힌 값 '%s')" % (no, _quoted(mark.decided), decided)
    if state != APPLIED_STATE:
        return "12절 No.%s 행의 적용 상태가 '%s'이 아니다(적힌 값 '%s')" % (no, APPLIED_STATE, state)
    if mark in (DIRECT, DIRECT_PICK) and no_words(dri.pick(row, "원문")):
        return "12절 No.%s 행의 원문 칸에 사람이 쓴 글이 없다" % no
    if not names_target(row, key, free_name):
        return "12절 No.%s 행의 대상과 연쇄 대상에 %s 없다('%s')" % (no, what, key)
    return None


HUMAN = MARK_BY_NAME["사람 수정"]     # ⑥ 답 '다'와 --note 요청으로 사람이 남긴 관계의 표기(결정 130·161)
HUMAN_MARKS = (HUMAN, DIRECT)        # 단계 끝 멈춤의 「직접 입력」 답으로 남긴 관계도 같은 방식으로 받는다(결정 163·164)


def human_mark(rep, cell, name):
    """칸의 `사람 수정(12절 No.<번호>)`이나 `직접 입력(12절 No.<번호>)`. 표기가 없으면 None, 있으면 (12절에 맞는 행이
    있는지, 없으면 그 까닭, 표기). 맞는 행은 No.가 그 번호이고 대상이나 연쇄 대상에 관계 이름이 들며 적용 상태가 '적용'이고,
    '사람 수정'이면 정한 쪽이 '사람 수정'으로, '직접 입력'이면 멈춤이 단계 끝 멈춤이고 고른 값이 '직접 입력'이며 정한 쪽이
    '사람'으로 시작하고 원문이 있는 행이다(mark_fault). ⑥ 답 '다'와 `--note` 요청, 단계 끝 멈춤의 「직접 입력」 답으로 사람이
    남긴 관계는 5.1절 경로와 대조하지 않고(결정 130·164) 관계 이름 틀도 보지 않는다(관계 설정 가이드 8.1절)."""
    found = [(mark, no) for mark, no in find_marks(cell) if mark in HUMAN_MARKS]
    if not found:
        return None
    mark, no = found[0]
    why = mark_fault(rep, mark, no, element_key("관계", name), "이 관계의 이름이", name if mark is HUMAN else None)
    return (why is None, why, mark)


def no_words(cell):
    """12절 원문 칸에 사람이 쓴 글이 없는가. 칸 글 전체가 빈 값·'-'·'없음'·'해당 없음'·'해당 없음(…)'일 때만이다. '해당
    없음으로 두고 …'처럼 그 말로 시작하는 사람 글은 글로 본다(결정 191)."""
    text = dri.clean(cell)
    return text in ("", "-", "없음", dri.NONE) or re.fullmatch(r"%s\s*\(.*\)" % re.escape(dri.NONE), text) is not None


def _quoted(values):
    return ", ".join("'%s'" % v for v in values)


def _blank(text):
    return dri.clean(text or "") in ("", "-")


# ── 2절 옵션 행과 문서 정보 표(결정 146) ─────────────────────────────────────
REPORT_ROW = "원천 대조 보고서"
REPORT_NONE = "해당 없음(원천 참고 범위 1)"
REPORT_NAME = re.compile(r"-온톨로지-원천-대조-보고서(?:-([1-9]\d*)차)?\.md$")


def _options(rep, res):
    try:
        return opt.read_options(rep)
    except opt.OptionRowError as e:
        if e.missing:
            res.missing.append("2절 '%s' 행" % e.row)
        else:
            res.mismatches.append({"자리": "2절 '%s'" % e.row, "까닭": e.message})
        return None


REPORT_STEM = re.compile(r"^(.+)-온톨로지-설계-리포트(?:-[1-9]\d*차)?(?:-r[1-9]\d*)?\.md$")


def request_origin_fault(rep, key, value, rid):
    """2절 출처 '요청 <ID>'가 같은 작업 폴더 수정 요청서 <N-1>차의 옵션 변경 요청(같은 옵션, 바꾼 뒤 값이 value)인지. 바뀌기
    전 값은 같은 폴더 <N-1>차 설계 리포트 2절 값과 같아야 한다(결정 240). 원천 참고 범위 3·4가 걸리면 생성부터 다시 하기로
    승인된 요청이어야 하고 이번 차수도 같은 폴더의 승인된 재생성으로 만든 차수여야 한다(결정 262). 그 밖은 상태가 '일반'인
    요청이다(결정 168). 맞으면 None, 아니면 까닭."""
    import fix_plan as fp      # fix_plan 이 관문 모듈을 불러 쓰므로 여기서 읽는다
    n = rep.round_no() or 1
    m = REPORT_STEM.match(dri.nfc(os.path.basename(rep.path)))
    if n < 2 or m is None:
        return "출처(요청 %d)는 앞 차수 수정 요청서의 옵션 변경 요청을 가리키는데 이 설계 리포트는 1차다" % rid
    path = os.path.join(rep.folder, "%s-온톨로지-수정-요청-%d차.json" % (m.group(1), n - 1))
    try:
        with open(path, encoding="utf-8") as f:
            rows = json.load(f).get("requests") or []
    except (OSError, UnicodeDecodeError, ValueError, AttributeError):
        return "출처(요청 %d)를 대조할 수정 요청서 %d차(%s)를 읽지 못했다" % (rid, n - 1, os.path.basename(path))
    row = next((r for r in rows if isinstance(r, dict) and r.get("id") == rid), None)
    parsed = opt.parse_change(row.get("change")) if row and row.get("source") == opt.OPTION_SOURCE else None
    if parsed is None or parsed[0] != key:
        regen = (". 승인된 재생성 차수는 `resolve --mode create`가 낸 rows를 적는다(앞 차수 값이면 '앞 차수')"
                 if regenerated(rep, n) else "")     # 결정 284: 앞 차수 행을 출처째 옮긴 재생성 차수
        return "수정 요청서 %d차에 이 옵션을 바꾸는 옵션 변경 요청(요청 %d)이 없다%s" % (n - 1, rid, regen)
    if parsed[2] != value:
        return "수정 요청서 %d차 요청 %d의 바꾼 뒤 값은 %d인데 2절 값은 %d이다" % (n - 1, rid, parsed[2], value)
    prev = _prev_options(rep)       # 읽지 못하면 _check_prev_report 가 어긋남을 센다
    if prev is not None and parsed[1] != getattr(prev, key):
        return "수정 요청서 %d차 요청 %d의 바뀌기 전 값(%d)이 앞 차수 설계 리포트 2절 값(%d)과 다르다" % (
            n - 1, rid, parsed[1], getattr(prev, key))
    if opt.needs_regen(*parsed):
        if not fp.approved_regen(row):
            return "수정 요청서 %d차의 요청(요청 %d)은 생성부터 다시 하기로 승인된 요청이 아니다" % (n - 1, rid)
        if not regenerated(rep, n):     # 결정 262: --apply 차수나 재생성 표지 없는 차수가 승인 값을 쓰면 ②~⑤를 새 전제로 다시 보지 않는다
            keep = "" if prev is None else " 2절 행을 앞 차수 값('%s') 그대로 둔다" % opt.source_text(prev.source_use, prev.source_origin)
            return ("수정 요청서 %d차 요청 %d은 원천 참고 범위 3·4가 걸려 생성부터 다시 하는 차수에서만 쓰는데, 이 차수는 같은 작업 "
                    "폴더의 승인된 재생성으로 만든 차수가 아니다(수정 요청서 %d차 applied[]에 %d차에서 승인된 재생성 요청을 가리키는 "
                    "'재생성' 행이 없다).%s" % (n - 1, rid, n, n - 1, keep))
    elif row.get("status") != fp.NORMAL:     # 결정 168·202: 재생성 승인이 필요 없는 옵션 변경은 '일반'만
        return "수정 요청서 %d차 요청 %d의 상태('%s')가 '일반'이 아니다" % (n - 1, rid, row.get("status"))
    return None


def _check_request_origins(rep, res, opts, carried=()):
    for key, row, value, origin in (("source_use", opt.SOURCE_ROW, opts.source_use, opts.source_origin),
                                    ("max_hops", opt.HOPS_ROW, opts.max_hops, opts.hops_origin)):
        if key in carried:
            continue
        m = re.fullmatch(r"요청 ([1-9]\d*)", origin)
        why = request_origin_fault(rep, key, value, int(m.group(1))) if m else None
        if why:
            res.mismatches.append({"자리": "2절 '%s'" % row, "까닭": why})


PREV_REPORT = "앞 차수 설계 리포트"
CREATE_ORIGINS = ("명령 인자", "inputs.json", "① 정정")    # 승인된 재생성 차수는 ①부터 다시 생성하므로 받는 출처(9.1절)


def _prev_options(rep):
    """앞 차수 설계 리포트의 2절 옵션. 문서 정보 표 행이 아니라 같은 폴더의 <N-1>차 설계 리포트를 읽는다(결정 204). 그
    파일이나 2절을 읽지 못하면 None 이고, 그때는 _check_prev_report 가 어긋남을 센다."""
    path = os.path.join(rep.folder, dri.prev_report_name(rep.path, rep.round_no() or 1))
    if not os.path.isfile(path):
        return None
    try:
        return opt.read_options(dri.read_report(path))
    except (opt.OptionRowError, dri.ReportError):
        return None


def _request_rows(rep, stem, n, key, doc="요청"):
    """같은 작업 폴더 수정 요청서(doc '계획'이면 수정 계획서) <n>차의 key 칸(requests·applied·plans) 목록. 읽지 못하거나, 최상위가
    객체가 아니거나, key 칸이 객체의 목록이 아니면 None(결정 309·322)."""
    try:
        with open(os.path.join(rep.folder, "%s-온톨로지-수정-%s-%d차.json" % (stem, doc, n)), encoding="utf-8") as f:
            doc_json = json.load(f)
    except (OSError, UnicodeDecodeError, ValueError):
        return None
    rows = doc_json.get(key) if isinstance(doc_json, dict) else None
    return rows if isinstance(rows, list) and all(isinstance(r, dict) for r in rows) else None


def unread_clause(doc, k):
    """읽지 못한 문서 R1·R2 까닭 글의 앞 절(결정 322). 수정 계획서·수정 요청서는 칸 모양까지, 설계 리포트는 읽기만 적는다."""
    field = {"수정 계획서": "plans", "수정 요청서": "requests"}.get(doc)
    if field is None:
        return "%s %d차가 없거나 UTF-8 로 읽지 못해," % (doc, k)
    return "%s %d차가 없거나, UTF-8 JSON 으로 읽지 못했거나, `%s` 칸을 객체의 목록으로 읽지 못해" % (doc, k, field)


def regenerated(rep, n):
    """이 차수(n)가 같은 작업 폴더의 승인된 재생성으로 만든 차수인가. 수정 요청서 <n>차 applied[]에 계획 No. '재생성'이고
    applied_edition 이 n 인 행이 있고(fix_plan.py regen --start 가 쓴다), 그 행의 요청 ID가 수정 요청서 <n-1>차에서 생성부터
    다시 하기로 승인된 요청이어야 한다(결정 204). <n>차 행만 믿으면 그 행을 지어 적어 재생성 승인을 비켜 갈 수 있다."""
    import fix_plan as fp      # fix_plan 이 관문 모듈을 불러 쓰므로 여기서 읽는다
    m = REPORT_STEM.match(dri.nfc(os.path.basename(rep.path)))
    if m is None or n < 2:
        return False
    applied = _request_rows(rep, m.group(1), n, "applied") or []
    ids = {a.get("id") for a in applied if a.get("plan_no") == fp.REGEN_PLAN_NO and a.get("applied_edition") == n}
    if not ids:
        return False
    approved = {r.get("id") for r in _request_rows(rep, m.group(1), n - 1, "requests") or [] if fp.approved_regen(r)}
    return bool(ids & approved)


CONFIRM_ROW = "설계안 확인"
ROUND_CREATE, ROUND_APPLY, ROUND_VERIFY = "생성", "--apply", "검증만"     # 차수 모양(결정 284·298)


def round_mode(rep, prev_rep=None):
    """차수 모양(결정 284·298). 1차와 승인된 재생성 차수는 '생성', 2절 '설계안 확인'이 같은 폴더 <N-1>차와 다르면 '--apply',
    그 밖의 2차 이상은 '검증만'이다. 앞 차수 설계 리포트를 읽지 못하면 None 이다(_check_prev_report 가 어긋남을 센다)."""
    n = rep.round_no() or 1
    if n < 2 or regenerated(rep, n):
        return ROUND_CREATE
    if prev_rep is None:
        try:
            prev_rep = dri.read_report(os.path.join(rep.folder, dri.prev_report_name(rep.path, n)))
        except di.ReadError:
            return None
    same = dri.clean(rep.summary_value(CONFIRM_ROW) or "") == dri.clean(prev_rep.summary_value(CONFIRM_ROW) or "")
    return ROUND_VERIFY if same else ROUND_APPLY


def applied_option_requests(rep, n):
    """--apply 차수 n 이 반영한 옵션 변경 요청 {key: (요청 행, 계획 No.)}(결정 284). 같은 작업 폴더 수정 계획서 <n-1>차의
    '가능' 계획 행이 맡은 요청 가운데 수정 요청서 <n-1>차의 출처 '옵션 변경' 요청('삭제' 아님)을 옵션마다 ID가 가장 큰 것 하나만
    둔다. (그 사전, None)을 돌려주고, 계획서나 요청서를 읽지 못하면 (None, 읽지 못한 문서 이름)이다(결정 309)."""
    import fix_plan as fp      # fix_plan 이 관문 모듈을 불러 쓰므로 여기서 읽는다
    m = REPORT_STEM.match(dri.nfc(os.path.basename(rep.path)))
    plans = _request_rows(rep, m.group(1), n - 1, "plans", doc="계획") if m else None
    rows = _request_rows(rep, m.group(1), n - 1, "requests") if m else None
    if plans is None:
        return None, "수정 계획서"
    if rows is None:
        return None, "수정 요청서"
    by_id = {r.get("id"): r for r in rows if r.get("status") != fp.DROPPED}
    out = {}
    for p in plans:
        ids = p.get("request_ids") if p.get("feasibility") == fp.FEASIBLE else None
        for rid in ids if isinstance(ids, list) else ():
            row = by_id.get(rid) if isinstance(rid, int) else None
            parsed = opt.parse_change(row.get("change")) if row and row.get("source") == opt.OPTION_SOURCE else None
            if parsed and (parsed[0] not in out or rid > out[parsed[0]][0]["id"]):
                out[parsed[0]] = (row, p.get("plan_no"))
    return out, None


def carried_options(rep, res, opts):
    """이어 가는 차수(승인된 재생성 차수가 아닌 2차 이상)의 2절 옵션 행 대조(결정 284). 2절 '설계안 확인'이 <N-1>차와 다르면
    --apply 차수이고, 그 차수가 반영한 그 옵션의 변경 요청이 있으면 2절 행은 '<뒤 값>(요청 <ID>)'이어야 한다. 반영한 요청이
    없으면 2절 행은 <N-1>차 행과 값·출처가 같아야 하고, 같으면 처음 바꾼 차수의 관문이 대조한 값이라 요청서 대조(결정 168·
    240·262)를 하지 않는다. 그 대조를 건너뛸 옵션 key 집합을 돌려준다. 앞 차수 리포트나 2절을 읽지 못하면 빈 집합이다."""
    n = rep.round_no() or 1
    if n < 2 or regenerated(rep, n):
        return set()
    try:
        prev_rep = dri.read_report(os.path.join(rep.folder, dri.prev_report_name(rep.path, n)))
        prev = opt.read_options(prev_rep)
    except (opt.OptionRowError, di.ReadError):     # _check_prev_report 가 어긋남을 센다
        return set()
    applied, lost = applied_option_requests(rep, n) if round_mode(rep, prev_rep) == ROUND_APPLY else ({}, None)
    if lost:        # 25.16절 규칙 1. 옵션마다 앞 차수 값을 요구하지 않는다
        res.mismatches.append({"자리": "2절 옵션 행", "까닭": "이 차수는 `--apply` 차수인데 %s 이 차수가 반영한 옵션 변경 요청을 알 수 "
                                                         "없다. 2절 행을 고치지 않는다. 그 파일을 읽을 수 있게 되돌린 뒤 관문을 다시 "
                                                         "돌린다" % unread_clause(lost, n - 1)})
        hints = getattr(res, "hints", None)
        if hints is not None and HOP_PLAN_HINT not in hints:
            hints.append(HOP_PLAN_HINT)
        return {"source_use", "max_hops"}
    carried = set()
    for key, origin_key, text in (("source_use", "source_origin", opt.source_text), ("max_hops", "hops_origin", opt.hops_text)):
        here, before = (getattr(opts, key), getattr(opts, origin_key)), (getattr(prev, key), getattr(prev, origin_key))
        where = "2절 '%s'" % opt.OPTION_KEYS[key]
        got = applied.get(key)
        if got is None:
            carried.add(key)
            if here != before:
                res.mismatches.append({"자리": where, "까닭": "이 차수는 이 옵션을 바꾸는 요청을 반영하지 않았다. 2절 행을 앞 차수 "
                                                           "행 '%s' 그대로 적는다" % text(*before)})
            continue
        row, plan_no = got
        want = (opt.parse_change(row["change"])[2], "요청 %d" % row["id"])
        if here != want:
            carried.add(key)
            res.mismatches.append({"자리": where, "까닭": "수정 계획서 %d차 %s이 반영한 옵션 변경 요청 %d(%s)가 2절에 없다. 2절 행을 "
                                                       "'%s'로 적는다" % (n - 1, plan_no, row["id"], row["change"], text(*want))})
    return carried


NAME_SEPARATORS = re.compile(r"[,;、]")


def _check_name_separators(rep, res):
    """6.1절 개념 이름과 7절 관계 이름에 12절 대상 구분 글자(TARGET_SPLIT 의 쉼표·쌍반점)가 들면 어긋남이다(결정 214 바).
    12절 대상 칸은 이 글자로 열쇠를 나누므로 이름에 들면 그 요소를 가리키는 어떤 대조도 그 요소를 찾지 못한다."""
    for sec, col in (("6.1", "개념"), ("7", "관계")):
        for no, r in rep.rows(sec):
            name = dri.clean(dri.pick(r, col)).replace("`", "")
            if not dri.is_none(name) and NAME_SEPARATORS.search(name):
                res.mismatches.append({"자리": "%s절 No.%s %s 이름" % (sec, no, col),
                                       "까닭": "이름('%s')에 12절 대상 구분 글자(쉼표 , 、 쌍반점 ;)가 들어 있다. 12절 대상 칸이 "
                                               "이 글자로 열쇠를 나누므로 이름에서 뺀다" % name})


def _check_round_cell(rep, res):
    """문서 정보 표 「차수」 칸과 파일 이름의 차수(결정 204). 차수는 파일 이름으로 정하므로 칸이 다르면 어긋남이다. 이름이
    정해진 형식 밖인데 칸이 2차 이상이면 차수를 이름에서 가릴 수 없어 어긋남이다."""
    named, written = dri.report_round_of_name(rep.path), rep.info_round()
    where = "문서 정보 표 '차수' 행"
    if named is not None and written is not None and named != written:
        res.mismatches.append({"자리": where, "까닭": "적힌 차수(%d차)가 파일 이름의 차수(%d차)와 다르다. 차수는 파일 이름으로 "
                                                    "정한다" % (written, named)})
    elif named is None and written is not None and written >= 2:
        res.mismatches.append({"자리": where, "까닭": "2차 이상 설계 리포트인데 파일 이름이 '<이름>-온톨로지-설계-리포트-%d차.md' "
                                                    "형식이 아니라 차수를 이름에서 가릴 수 없다" % written})


def _check_prev_report(rep, res):
    """2차 이상 설계 리포트의 문서 정보 표 '앞 차수 설계 리포트' 행(결정 202·204·304). 행이 없거나, 적힌 글의 파일 이름이 같은
    폴더의 <N-1>차 설계 리포트(1차는 차수 없는 이름)가 아니거나, 같은 폴더의 그 파일이나 2절 옵션 행을 읽지 못하면 어긋남이다.
    그 행을 지우거나 비우거나 다른 파일로 돌리면 차수 사이 대조(_check_round_values)를 비켜 갈 수 있기 때문이다. 폴더 부분은
    보지 않으므로 작업 폴더를 복사하거나 옮겨도 이어 간다."""
    n = rep.round_no() or 1
    if n < 2:
        return
    where = "문서 정보 표 '%s' 행" % PREV_REPORT
    path = rep.info_path(PREV_REPORT)
    if not path:
        res.mismatches.append({"자리": where, "까닭": "2차 이상 설계 리포트인데 앞 차수 설계 리포트 경로가 없다"})
        return
    want = dri.prev_report_name(rep.path, n)
    written = os.path.basename(dri.clean(path).rstrip("/"))
    if dri.nfc(written) != dri.nfc(want):
        res.mismatches.append({"자리": where, "까닭": "%d차 설계 리포트의 앞 차수 설계 리포트는 같은 폴더의 '%s'이다. 행에는 그 "
                                                    "파일 이름만 적는데 적힌 파일 이름은 '%s'이다" % (n, want, written)})
        return
    try:
        prev = dri.read_report(dri.prev_report_path(rep))
    except di.ReadError as e:     # dri.ReportError 도 이 갈래다
        res.mismatches.append({"자리": where, "까닭": "앞 차수 설계 리포트를 읽지 못했다: %s" % e})
        return
    try:
        opt.read_options(prev)
    except opt.OptionRowError as e:
        res.mismatches.append({"자리": where, "까닭": "앞 차수 설계 리포트 2절 '%s' 행을 읽지 못했다: %s" % (e.row, e.message)})


def _check_round_values(rep, res, opts, carried=()):
    """2절 옵션 값과 출처를 차수와 대조한다(결정 190). 출처 '기본값'은 기본값과 같은 값만, 출처 '앞 차수'는 2차부터 받는다.
    2차 이상은 앞 차수 설계 리포트 2절 값과 견주어, 값이 다르면 출처가 '요청 <ID>'(그 요청은 _check_request_origins 가
    대조한다)여야 한다. 승인된 재생성으로 만든 차수는 생성이 받는 출처도 받는다. 앞 차수 2절을 읽지 못하면 견주지 않는다.
    carried 의 옵션은 carried_options 가 앞 차수 행과 견주었으므로 값을 다시 견주지 않는다(결정 284)."""
    n = rep.round_no() or 1
    prev = _prev_options(rep) if n >= 2 else None
    regen = prev is not None and regenerated(rep, n)
    for key, row, value, origin, default in (
            ("source_use", opt.SOURCE_ROW, opts.source_use, opts.source_origin, opt.DEFAULT_SOURCE_USE),
            ("max_hops", opt.HOPS_ROW, opts.max_hops, opts.hops_origin, opt.DEFAULT_MAX_HOPS)):
        where = "2절 '%s'" % row
        if origin == "기본값" and value != default:
            res.mismatches.append({"자리": where, "까닭": "출처가 '기본값'인데 값(%d)이 기본값(%d)과 다르다" % (value, default)})
        if origin == "앞 차수" and n < 2:
            res.mismatches.append({"자리": where, "까닭": "1차 설계 리포트라 앞 차수가 없는데 출처가 '앞 차수'이다"})
        if prev is None or key in carried:
            continue
        before = getattr(prev, key)
        if value == before or opt.REQUEST_ORIGIN.fullmatch(origin) or (regen and origin in CREATE_ORIGINS):
            continue
        res.mismatches.append({"자리": where, "까닭": "앞 차수 설계 리포트 2절 값(%d)과 다른데 출처가 '%s'이다. 차수 사이에 값을 "
                                                   "바꾸려면 옵션 변경 요청을 반영하고 출처를 '요청 <ID>'로 적는다"
                                                   % (before, origin)})


def requested_options(rep):
    """승인된 재생성으로 만든 차수면 수정 요청서 <N-1>차에서 생성부터 다시 하기로 승인한 옵션 변경 요청의 {key: (값, 요청 ID)},
    아니면 빈 사전. 요청은 값을 정하는 design_options.resolve 와 같은 함수로 읽는다(결정 250). 이 옵션은 관문 1·4가 2절 값과
    대조하고, ①에서 바꾸지 않는다(결정 252)."""
    n = rep.round_no() or 1
    m = REPORT_STEM.match(dri.nfc(os.path.basename(rep.path)))
    if m is None or not regenerated(rep, n):
        return {}
    try:
        return opt.approved_option_changes(os.path.join(rep.folder, "%s-온톨로지-수정-요청-%d차.json" % (m.group(1), n - 1)))
    except opt.OptionInput:
        return {}   # regenerated 가 같은 요청서를 읽었으므로 오지 않는다


def check_requested_options(rep, res, opts):
    """requested_options 의 옵션은 2절 값이 그 요청 값이고 출처가 '요청 <ID>'여야 한다(결정 250). 관문 1·4와 ① 멈춤 질문 파일
    검사(결정 252)가 부른다. 모델이 넘어온 inputs.json 값을 2절에 그대로 적으면 승인한 옵션 변경이 알림 없이 빠지기 때문이다."""
    written = {"source_use": (opts.source_use, opts.source_origin), "max_hops": (opts.max_hops, opts.hops_origin)}
    text = {"source_use": opt.source_text, "max_hops": opt.hops_text}
    requested = requested_options(rep)
    for key in (k for k in ("source_use", "max_hops") if k in requested):
        value, rid = requested[key]
        want = (value, "요청 %d" % rid)
        if written[key] == want:
            continue
        res.mismatches.append({"자리": "2절 '%s'" % opt.OPTION_KEYS[key],
                               "까닭": "승인된 재생성 차수인데 2절 값('%s')이 수정 요청서 %d차에서 생성부터 다시 하기로 승인한 "
                                       "요청 %d의 값과 출처가 아니다. 2절 행을 '%s'로 고친다. 이 값은 'design_options.py resolve "
                                       "--mode create --requests <앞 차수 수정 요청서>'가 낸다"
                                       % (text[key](*written[key]), (rep.round_no() or 1) - 1, rid, text[key](*want))})


def _check_report_row(rep, res, opts):
    if REPORT_ROW not in rep.info:
        res.missing.append("문서 정보 표 '%s' 행" % REPORT_ROW)
        return
    value = dri.clean(rep.info[REPORT_ROW]).replace("`", "")
    if opts is None or _blank(value):
        return      # 빈 칸은 관문의 문서 정보 표 검사가 빠짐으로 센다
    where = "문서 정보 표 '%s'" % REPORT_ROW
    if not opt.SOURCE_USE[opts.source_use].match_report:
        if value != REPORT_NONE:
            res.mismatches.append({"자리": where, "까닭": "원천 참고 범위 1에서는 '%s'여야 하는데 '%s'이다" % (REPORT_NONE, value)})
        return
    m = REPORT_NAME.search(value)
    rnd = rep.round_no() or 1
    if m is None or int(m.group(1) or 1) != rnd or (rnd == 1 and m.group(1)):
        res.mismatches.append({"자리": where, "까닭": "원천 참고 범위 %d에서는 이 차수(%d차)의 원천 대조 보고서 경로"
                                                    "('<이름>-온톨로지-원천-대조-보고서%s.md')여야 하는데 '%s'이다"
                                                    % (opts.source_use, rnd, "" if rnd == 1 else "-%d차" % rnd, value)})


# ── 5.1절 홉 수 상한·상한 처리(결정 151) ──────────────────────────────────────
HOP_COLUMNS = ("홉 수 상한", "상한 처리")


def _conditions(rep):
    """{CQ 번호: 4절 통과 조건 칸}."""
    out = {}
    for _, r in rep.rows("4", "CQ 번호"):
        cq = dri.cq_number(dri.pick(r, "CQ 번호"))
        if cq:
            out[cq] = dri.pick(r, "통과 조건")
    return out


HOP_HEAD = "홉 수"     # ① 홉 수 항목 열쇠 머리말 '홉 수:<CQ 번호>'(결정 275)


def hop_picks(rep):
    """12절에서 멈춤이 ① 이름이고 대상 조각이 '홉 수:<CQ 번호>'이며 적용 상태가 '적용'인 행 가운데 질문마다 No.가 가장 큰
    행의 {CQ 번호: (고른 값, No.)}(결정 275)."""
    out = {}
    for no, row in rep.rows(LOG_SECTION):
        if dri.clean(dri.pick(row, "멈춤")) != UNLISTED_STOP or dri.clean(dri.pick(row, "적용 상태")) != APPLIED_STATE:
            continue
        for piece in target_pieces(row):
            got = dri.read_key(piece)
            if got and got[0] == HOP_HEAD and isinstance(no, int):     # 정수가 아닌 No.는 ① 홉 수 답으로 읽지 않는다(결정 305)
                if got[1] not in out or int(no) > int(out[got[1]][1]):
                    out[got[1]] = (dri.clean(dri.pick(row, "고른 값")), str(no))
    return out


def hops_root_origin(rep, opts):
    """2절 '경로 홉 수 상한' 값의 처음 출처(결정 275). 출처가 '앞 차수'이면 같은 작업 폴더 <N-1>차, <N-2>차 설계 리포트의
    2절을 거슬러 처음 나오는 '앞 차수'가 아닌 출처다. 앞 차수 리포트가 없거나, 읽지 못하거나, 값이 다르거나, 1차까지
    '앞 차수'이면 None 이다."""
    origin, here = opts.hops_origin, rep
    while origin == "앞 차수":
        n = here.round_no() or 1
        path = os.path.join(here.folder, dri.prev_report_name(here.path, n)) if n >= 2 else None
        if path is None or not os.path.isfile(path):
            return None
        try:
            here = dri.read_report(path)
            prev = opt.read_options(here)
        except (opt.OptionRowError, di.ReadError):
            return None
        if prev.max_hops != opts.max_hops:
            return None
        origin = prev.hops_origin
    return origin


def hop_differs(rep, max_hops):
    """4절 통과 조건에서 읽은 CQ 조건(design_options.cq_hop_limit)이 max_hops 와 다른 CQ 번호 목록(4절 차례, 결정 275)."""
    return [cq for cq, cond in _conditions(rep).items() if opt.cq_hop_limit(cond) not in (None, max_hops)]


def hop_pick_keys(rep):
    """① 홉 수 항목 열쇠 '홉 수:<CQ 번호>' 목록(4절 차례). 2절 홉 수의 처음 출처가 '기본값'이 아니면(None 포함) 4절 통과
    조건에서 읽은 CQ 조건이 2절 값과 다른 질문마다 하나다(결정 275). 2절을 읽지 못하면 빈 목록."""
    try:
        opts = opt.read_options(rep)
    except opt.OptionRowError:
        return []
    if hops_root_origin(rep, opts) == "기본값":
        return []
    return ["%s:%s" % (HOP_HEAD, cq) for cq in hop_differs(rep, opts.max_hops)]


HOP_WORD = re.compile(r"([1-9]\d*)\s*홉")     # 「직접 입력」 답 요청 글에서 홉 수를 읽는 표기(fix_plan 계획서 검사가 쓴다)
HOP_MARK = re.compile(r"P-([1-9]\d*)\s*([가나다])(?![가-힣])")   # 답 글의 「P-<n> <기호>」(결정 314). 기호 차례는 HOP_PICK_ANSWERS
HOP_PLAN_HINT = ("5.1절 홉 수 상한 칸이나 2절 옵션 행을 정하는 수정 계획서의 답이나 파일을 찾지 못하거나 읽지 못한 자리는 칸을 고쳐 "
                 "맞추지 않는다. 다시 돌려도 같은 까닭으로 막힌다. `--apply` 실행이면 실행 결과 파일 status 를 '입력 필요', "
                 "stop_reason.code 를 'PLAN_NOT_APPLICABLE'로 두고 멈춘다. 답이 없는 질문은 사람이 `--note`로 「결정할 것」 답을 주고, "
                 "읽지 못한 파일이나 hop_pick 은 사람이 그 계획서 파일을 되돌린다. 검증만 모드 실행이면 status 를 '입력 필요', "
                 "stop_reason.code 를 'GATE_FAILED', next[] 를 'note'로 두고 멈추며, `--note`로 이 질문의 홉 수 상한 「결정할 것」을 "
                 "받아 `--apply`로 반영하라고 안내한다")     # 25.6절 규칙 4
# 5.1절 홉 수 상한 칸을 정하는 답(결정 285·298). picks 는 {CQ 번호: (고른 값, 답 자리, 상한)}, plan_of 는 계획서 답으로 정한 질문의
# {CQ 번호: 계획서 차수}, lacks 는 답이 없거나 읽지 못해 막을 질문의 {CQ 번호: 까닭}, faults 는 문서 자리 어긋남 [(자리, 까닭)]이다.
# halted 이면 찾기가 문서 자리 어긋남으로 멈춘 것이라, 답을 받지 못한 차이 나는 질문은 칸을 대조하지 않는다
HopAnswers = namedtuple("HopAnswers", "picks plan_of lacks faults halted")


def _reflected(rep, stem, k, n, mode):
    """수정 계획서 k차가 반영된 계획서인가(결정 298). k가 <N-1>이면 이 차수가 --apply 차수이거나 2절 '설계안 확인'이 「수정
    계획대로(수정 계획서 k차)」인 것이고, 그보다 작으면 같은 폴더 설계 리포트 <k+1>차 2절 '설계안 확인'이 그 값인 것이다. 검증만
    모드가 차수를 올려 반영하지 않은 계획서의 hop_pick 은 쓰지 않는다. 설계 리포트 <k+1>차를 읽지 못하면 None 이다."""
    import fix_plan as fp      # fix_plan 이 관문 모듈을 불러 쓰므로 여기서 읽는다
    if k == n - 1 and mode == ROUND_APPLY:
        return True
    try:
        here = rep if k == n - 1 else dri.read_report(os.path.join(rep.folder, "%s-온톨로지-설계-리포트-%d차.md" % (stem, k + 1)))
    except di.ReadError:
        return None
    m = fp.APPLIED_ROUND.fullmatch(dri.clean(here.summary_value(CONFIRM_ROW) or ""))
    return bool(m) and int(m.group(1)) == k


def _newly_differ(rep, opts, differ):
    """이번 차수에 새로 2절 값과 달라진 질문의 {CQ 번호: 앞 조건 글}(결정 298). 4절 CQ 조건이 2절 값과 다른 질문 가운데 같은 폴더
    설계 리포트 <N-1>차 4절에 없었거나, 그 조건이 2절 값과 같았거나, 이번 조건과 다른 질문이다. 앞 차수를 읽지 못하면 빈 사전이다."""
    path = dri.prev_report_path(rep)
    try:
        prev = _conditions(dri.read_report(path)) if path else None
    except di.ReadError:
        prev = None
    if prev is None:
        return {}
    conds, out = _conditions(rep), {}
    for cq in differ:
        if cq not in prev:
            out[cq] = "없음(새 질문)"
            continue
        before = opt.cq_hop_limit(prev[cq])
        if before is None or before == opts.max_hops or before != opt.cq_hop_limit(conds.get(cq, "")):
            out[cq] = "%d홉" % before if before is not None else "홉 수 조건 없음"
    return out


def hop_answers(rep, opts):
    """5.1절 홉 수 상한 칸을 정하는 답(결정 285·298, 25.5절). 질문마다 그 질문의 가장 최근 결정이 정한다. 가장 최근에 ①을 돈
    차수 g(승인된 재생성 차수, 없으면 1차)를 정하고, 2절 홉 수 출처가 '요청 <R>'이면 요청 R을 맡은 '가능' 행이 있는 수정 계획서
    k_R을, 아니면 g를 하한 L로 둔다. 수정 계획서를 <N-1>차부터 L차까지 거슬러 반영된 계획서(_reflected)만 읽고, '가능' 행
    hop_pick 가운데 아직 답이 없는 차이 나는 질문의 것을 받는다. 그래도 답이 없으면 출처가 '요청 <R>'인 질문은 막고(M1), 아니면
    12절 ① 홉 수 답(hop_picks)이다. 옵션 변경 요청을 반영하지 않은 --apply 차수와 검증만 모드 차수는 새로 달라진 질문
    (_newly_differ)을 따로 가린다(M2). 2절을 읽지 못했으면(opts None) ① 답이다. 관문은 사람의 요청 글을 읽지 않는다. 반영된
    계획서·그 요청서·반영 판정에 쓰는 설계 리포트를 읽지 못하거나 hop_pick 대상을 읽지 못하면 그 문서 자리에 까닭을 적고 찾기를
    멈추며(halted), 그때까지 답이 없는 질문은 ① 답·M1·M2 와 칸 대조를 하지 않는다(결정 308·309)."""
    import fix_plan as fp      # fix_plan 이 관문 모듈을 불러 쓰므로 여기서 읽는다
    one = {cq: (chosen, "12절 No.%s" % no, None) for cq, (chosen, no) in hop_picks(rep).items()}
    if opts is None:
        return HopAnswers(one, {}, {}, [], False)
    n = rep.round_no() or 1
    m = REPORT_STEM.match(dri.nfc(os.path.basename(rep.path)))
    stem = m.group(1) if m else None
    mode = round_mode(rep)
    differ = hop_differs(rep, opts.max_hops)
    rid = int(opts.hops_origin.split()[1]) if opt.REQUEST_ORIGIN.fullmatch(opts.hops_origin or "") else None

    def holds_r(plans):
        return any(rid in (p.get("request_ids") if isinstance(p.get("request_ids"), list) else ())
                   for p in plans or [] if p.get("feasibility") == fp.FEASIBLE)

    def unreadable(doc, k):         # 25.16절 규칙 2(R2). 이 문서보다 앞선 답으로 칸을 대조하지 않는다
        faults.append(("%s %d차" % (doc, k), "%s 5.1절 홉 수 상한 칸을 정하는 「결정할 것」 답을 찾지 못했다. 이 문서보다 앞선 답으로 "
                                            "칸을 대조하지 않는다. 그 파일을 읽을 수 있게 되돌린 뒤 관문을 다시 돌린다"
                                            % unread_clause(doc, k)))

    low = next((k for k in range(n, 1, -1) if regenerated(rep, k)), 1) if rid is None else 1
    picks, plan_of, lacks, faults, halted, found_r = {}, {}, {}, [], False, rid is None
    for k in range(n - 1, low - 1, -1) if stem and differ else ():
        reflected = _reflected(rep, stem, k, n, mode)
        if reflected is None:
            unreadable("설계 리포트", k + 1)
            halted = True
            break
        if not reflected:
            if rid is not None and holds_r(_request_rows(rep, stem, k, "plans", doc="계획")):
                found_r, low = True, k
                break
            continue
        plans, reqs = _request_rows(rep, stem, k, "plans", doc="계획"), _request_rows(rep, stem, k, "requests")
        if plans is None or reqs is None:
            unreadable("수정 계획서" if plans is None else "수정 요청서", k)
            halted = True
            break
        targets = {r.get("id"): dri.read_key(dri.clean(str(r.get("target_key") or ""))) for r in reqs if r.get("status") != fp.DROPPED}
        for p in (p for p in plans if p.get("feasibility") == fp.FEASIBLE):
            if p.get("hop_pick") is None:
                continue
            pick = p["hop_pick"] if isinstance(p["hop_pick"], dict) else {}
            target = pick.get("target")
            key = dri.read_key(dri.clean(target)) if isinstance(target, str) else None
            if not key or key[0] != HOP_HEAD:       # 25.15절 규칙 4. 이 계획서 아래로 찾기를 멈춘다
                faults.append(("수정 계획서 %d차 %s hop_pick" % (k, p.get("plan_no")),
                               "이 행 hop_pick 의 대상(target %s)을 `%s:<CQ 번호>`로 읽지 못해, 이 계획서보다 앞선 답으로 칸을 대조하지 "
                               "않았다. `fix_plan.py check`로 계획서를 검사한다" % (json.dumps(target, ensure_ascii=False), HOP_HEAD)))
                halted = True
                continue
            if key[1] not in differ or key[1] in plan_of:
                continue
            raw, chosen, hops = p.get("request_ids"), pick.get("chosen"), pick.get("hops")
            ids = [i for i in raw if targets.get(i) == key] if isinstance(raw, list) and all(type(i) is int for i in raw) else []
            plan_of[key[1]] = k
            if chosen not in HOP_PICK_ANSWERS or type(hops) is not int or hops < (1 if chosen == opt.HOP_PICK_DIRECT else 0) or not ids:
                lacks[key[1]] = ("수정 계획서 %d차 %s의 이 질문 hop_pick 을 읽지 못했다(고른 값 %s, 답 요청 %s, 상한 %s). `fix_plan.py "
                                 "check`로 계획서를 검사한다" % (k, p.get("plan_no"), json.dumps(chosen, ensure_ascii=False),
                                                               json.dumps(raw, ensure_ascii=False), json.dumps(hops, ensure_ascii=False)))
                continue        # 25.15절 규칙 3. 이 질문은 더 앞 계획서로 내려가지 않는다
            picks[key[1]] = (chosen, "요청 %d" % max(ids), hops)
        if halted:
            break
        if rid is not None and holds_r(plans):
            found_r, low = True, k
            break
    if differ and stem and not found_r and not halted:
        why = ("2절 '%s' 행 출처의 요청을 맡은 '가능' 계획 행이 있는 수정 계획서를 같은 작업 폴더에서 찾지 못했다. 이 질문의 칸을 "
               "정하는 「결정할 것」 답을 읽을 수 없다" % opt.HOPS_ROW)
        return HopAnswers({}, {}, {cq: why for cq in differ}, faults, False)
    option_applied = mode == ROUND_APPLY and (applied_option_requests(rep, n)[0] or {}).get("max_hops") is not None
    if not halted and (mode == ROUND_VERIFY or (mode == ROUND_APPLY and not option_applied)):
        asked = set(hop_pick_keys(rep))
        for cq, before in _newly_differ(rep, opts, differ).items():
            if "%s:%s" % (HOP_HEAD, cq) in asked and (mode == ROUND_VERIFY or plan_of.get(cq) != n - 1):
                picks.pop(cq, None)
                plan_of.pop(cq, None)
                lacks[cq] = ("이번 차수에 이 질문의 4절 CQ 조건이 '%s'에서 '%s홉'으로 바뀌어 2절 '%s' 값(%d홉)과 다르다. 수정 계획서 %d차에 "
                             "이 질문의 「결정할 것」 답을 반영한 '가능' 계획 행(hop_pick)이 없다"
                             % (before, opt.cq_hop_limit(_conditions(rep).get(cq, "")), opt.HOPS_ROW, opts.max_hops, n - 1))
    for cq in differ:
        if rid is not None and not halted and cq not in plan_of and cq not in lacks:
            lacks[cq] = ("수정 계획서 %s%d차%s 이 질문의 「결정할 것」 답을 반영한 '가능' 계획 행(hop_pick)이 없다"
                         % ("" if low == n - 1 else "%d차부터 " % low, n - 1, "에" if low == n - 1 else "까지"))
    if rid is None:
        for cq, got in one.items():
            if cq not in plan_of and cq not in lacks and not (halted and cq in differ):
                picks[cq] = got
    return HopAnswers(picks, plan_of, lacks, faults, halted)


def row_limit(r, conds, max_hops, picks):
    """5.1절 행의 (적용 상한, 출처, CQ 조건). picks 는 hop_answers 의 답이다. ① 홉 수 답이 '직접 입력'이면 상한은 그 행 '홉 수
    상한' 칸의 수다(결정 275·285)."""
    cq = dri.cq_number(dri.pick(r, "CQ"))
    limit, origin = opt.applied_limit(conds.get(cq, ""), max_hops, picks.get(cq))
    if limit is None:
        limit = dri.first_int(dri.pick(r, "홉 수 상한"))
    return limit, origin, opt.cq_hop_limit(conds.get(cq, ""))


def _check_hops(rep, res, opts):
    """5.1절 행마다 홉 수 상한 칸을 4절 통과 조건, 2절 상한, 그 칸을 정하는 답(hop_answers)으로 다시 계산해 대조하고, 상한
    처리 칸이 홉 수와 맞는지 본다. ① 답의 '옵션 따름'·'직접 입력' 칸은 가리키는 12절 행을 mark_fault 로 대조한다(결정 275).
    ① '직접 입력'의 상한은 사람 글로 정한 값이라 다시 계산하지 않는다. 수정 계획서 hop_pick 으로 정한 질문은 칸 글 전체를
    대조한다(결정 285·298). 답을 찾지 못하거나 읽지 못한 질문은 그 까닭으로 막고 칸을 대조하지 않으며, model_hint 끝에
    HOP_PLAN_HINT 를 붙인다. 관문 4의 hop_limits[] 목록을 돌려준다."""
    rows = rep.rows("5.1")
    if not rows:
        return []
    have = [c for c in HOP_COLUMNS if af.norm(c) in rows[0][1]]
    res.missing += ["5.1절 CQ-구조 연결표의 '%s' 칸" % c for c in HOP_COLUMNS if c not in have]
    if len(have) < len(HOP_COLUMNS) or opts is None:
        return []
    answers = hop_answers(rep, opts)
    if (answers.lacks or answers.faults) and HOP_PLAN_HINT not in res.hints:
        res.hints.append(HOP_PLAN_HINT)
    res.mismatches += [{"자리": where, "까닭": why} for where, why in answers.faults]
    conds, out, differ = _conditions(rep), [], set(hop_differs(rep, opts.max_hops))
    for no, r in rows:
        cq = dri.cq_number(dri.pick(r, "CQ"))
        where = "5.1절 No.%s %s" % (no, cq or "(CQ 번호 없음)")
        lost = answers.lacks.get(cq)
        blind = bool(lost) or (answers.halted and cq in differ and cq not in answers.picks)
        if blind:       # 답을 읽지 못한 질문은 상한을 다시 계산하지 않는다(결정 308)
            limit, origin, cq_limit = None, None, opt.cq_hop_limit(conds.get(cq, ""))
        else:
            limit, origin, cq_limit = row_limit(r, conds, opts.max_hops, answers.picks)
            want = opt.limit_cell(limit, origin) if limit is not None else "<n>홉(%s)" % origin
        cell = dri.clean(dri.pick(r, "홉 수 상한")).replace("`", "")
        m = opt.HOP_CELL.match(cell)
        k = answers.plan_of.get(cq)
        basis = ("수정 계획서 %d차 「결정할 것」 답(hop_pick)" % k if k is not None
                 else "12절 ① 홉 수 답" if cq in answers.picks else None)     # None 이면 답이 칸을 정하지 않는 질문
        if _blank(cell):
            res.missing.append(where + " 홉 수 상한")
        elif lost:
            res.mismatches.append({"자리": where + " 홉 수 상한", "까닭": lost})
        elif blind:
            pass        # 앞선 답으로 칸을 대조하지 않는다. 문서 자리 어긋남 하나가 관문을 막는다(결정 308·309)
        elif m is not None and m.group(4) and k is None:
            res.mismatches.append({"자리": where + " 홉 수 상한", "까닭": "'(요청 <ID>)' 칸은 수정 계획서 「결정할 것」 답(hop_pick)으로 "
                                                                   "상한을 정한 질문에만 쓴다. 이 질문의 상한은 %s이 정하고, 다시 "
                                                                   "계산한 값은 '%s'이다" % (basis or "4절 통과 조건과 2절 값", want)})
        elif m is None or m.group(2) != origin or (limit is not None and int(m.group(1)) != limit):
            res.mismatches.append({"자리": where + " 홉 수 상한",
                                   "까닭": "4절 통과 조건과 2절 '%s' 값%s으로 다시 계산한 값은 '%s'인데 '%s'이다"
                                           % (opt.HOPS_ROW, ", " + basis if basis else "", want, cell)})
        elif m.group(3):
            why = mark_fault(rep, OPTION_PICK if origin.startswith(opt.HOP_PICK_OPTION) else DIRECT_PICK, m.group(3),
                             "%s:%s" % (HOP_HEAD, cq))
            if why:
                res.mismatches.append({"자리": where + " 홉 수 상한", "까닭": why})
        path = dri.route(dri.pick(r, "응답 경로"))
        hops = dri.route_hops(path)
        written = dri.first_int(dri.pick(r, "홉 수"))
        if written is not None and hops is not None and written != hops:
            res.mismatches.append({"자리": where + " 홉 수", "까닭": "응답 경로의 관계 수는 %d인데 %d이다" % (hops, written)})
        handling = dri.clean(dri.pick(r, "상한 처리"))
        marks = [(m, n) for m, n in find_marks(handling) if m in HOP_MARKS]
        if not blind:
            _check_handling(rep, res, where, cq, hops, limit, handling, marks)
        out.append({"cq": cq, "hops": hops, "limit": limit, "origin": origin, "cq_limit": cq_limit, "handling": handling})
    return out


def _check_handling(rep, res, where, cq, hops, limit, handling, marks):
    where += " 상한 처리"
    if _blank(handling):
        res.missing.append(where)
        return
    if not marks:
        if handling != dri.NONE:
            res.mismatches.append({"자리": where, "까닭": "'%s', '상한 예외(12절 No.<번호>)', '지름길 관계(12절 No.<번호>)', '직접 "
                                                       "입력(12절 No.<번호>)' 가운데 하나여야 한다(적힌 값 '%s')" % (dri.NONE, handling)})
        elif hops is not None and hops > limit:
            res.mismatches.append({"자리": where, "까닭": "홉 수(%d)가 상한(%d)을 넘는데 '상한 예외(12절 No.<번호>)'나 "
                                                       "'지름길 관계(12절 No.<번호>)'·'직접 입력(12절 No.<번호>)' 표기가 없다"
                                                       % (hops, limit)})
        return
    for mark, no in marks:
        why = mark_fault(rep, mark, no, "CQ:%s" % cq if cq else "", "이 CQ의 번호가")
        if why:
            res.mismatches.append({"자리": where, "까닭": "'%s' 표기가 12절과 맞지 않는다. %s" % (mark.name, why)})
    names = {m.name for m, _ in marks}
    if EXCEPT.name in names and (hops is None or hops <= limit):
        res.mismatches.append({"자리": where, "까닭": "홉 수가 상한(%d) 안인데 '상한 예외' 표기가 있다" % limit})
    if SHORTCUT.name in names and EXCEPT.name not in names and hops is not None and hops > limit:
        res.mismatches.append({"자리": where, "까닭": "지름길 관계로 줄인 경로의 홉 수(%d)가 아직 상한(%d)을 넘는다" % (hops, limit)})


# ── 6.5절 원천 참고 기록(결정 153) ────────────────────────────────────────────
RECORD_SECTION = "6.5"
RECORD_COLUMNS = ("요소 종류", "요소", "근거 CQ", "원천 판정", "원천 위치", "참고한 것", "처리")
KINDS = ("개념", "속성", "관계", "연결 키")
VERDICTS = ("있음", "없음", "확인 필요")
MADE = "만듦"
LINK_KEY = re.compile(r"^(.+)의 연결 키$")


def source_documents(rep):
    """3절에서 원천 역할(원천(참고)·정형 원천·비정형 원천)을 맡은 문서의 파일 이름 목록."""
    out = []
    for _, r in rep.rows("3", "문서"):
        role = dri.clean(dri.pick(r, "역할"))
        if not any(s in role for s in ("원천(참고)", "정형 원천", "비정형 원천")):
            continue
        cell = dri.pick(r, "문서")
        quoted = re.findall(r"`([^`]+)`", cell)
        raw = quoted[0] if quoted else re.split(r",\s|\s\(", dri.clean(cell))[0]
        if raw and not dri.is_none(raw):
            out.append(dri.nfc(os.path.basename(raw)))
    return out


PARTICLE = r"(?:의|에서|에|은|는|이|가|을|를|와|과|으로|로)"     # 확장자를 붙인 파일 이름 바로 뒤에 붙는 조사(결정 242)
FILE_PIECE = re.compile(r"[^\s.]*\.[A-Za-z]")    # 나머지 토막이 다른 파일 이름의 확장자 토막('2.sql의', 결정 268·289 (다))
LINE_PIECE = re.compile(r"\d+줄")                 # 원천 위치 끝의 '<n>줄' 토막
PLACE_REST = re.compile(r"^(.+?)\s+(\d+)줄$")    # 원천 위치에서 문서 이름 뒤 '<테이블 또는 문서 종류 이름> <n>줄'


def place_spelling(place, names):
    """원천 위치 글이 시작하는 문서 표기(파일 이름이나 확장자를 뗀 이름) 가운데 가장 긴 표기 하나만 보고 (표기, 그 표기를 가진
    문서 이름 집합, 나머지 글)을 돌려준다. 표기가 받은 문서의 파일 이름 그대로이면 집합은 그 문서 하나다. 확장자를 붙인 파일
    이름은 바로 뒤에 조사 하나와 빈칸을, 그 밖의 표기는 빈칸만 받고 조사는 나머지 글에서 뗀다(결정 167·242). 그 뒤가 맞지
    않거나, 확장자가 없는 표기 뒤 나머지의 '<n>줄' 앞 토막 가운데 하나라도 다른 파일 이름의 확장자 토막('2.sql의') 모양이면
    짧은 표기로 물러나지 않고 None 이다(결정 268·289 (다)). '<n>줄' 토막이 없는 글은 첫 토막만 본다."""
    text = dri.nfc(place or "")
    found = {}
    for name in names:
        for spelled in dict.fromkeys((name, os.path.splitext(name)[0])):
            if spelled and text.startswith(spelled):
                found.setdefault(spelled, set()).add(name)
    if not found:
        return None
    spelled = max(found, key=len)
    owners = {spelled} if spelled in found[spelled] else found[spelled]
    with_ext = spelled in owners and os.path.splitext(spelled)[1] != ""
    tail = re.match(r"%s?(?=\s)" % PARTICLE if with_ext else r"(?=\s)", text[len(spelled):])
    if tail is None:
        return None
    rest = text[len(spelled) + tail.end():].strip()
    pieces = rest.split()
    end = next((i for i, p in enumerate(pieces) if LINE_PIECE.match(p)), None)
    if not with_ext and any(FILE_PIECE.match(p) for p in (pieces[:end] if end is not None else pieces[:1])):
        return None
    return spelled, owners, rest


def place_document(place, names):
    """원천 위치 글이 names(원천 역할 문서 파일 이름) 가운데 어느 문서로 시작하는지 (그 파일 이름, 나머지 글). 없으면 None.
    문서 이름에 빈칸이 들 수 있으므로 첫 빈칸까지를 이름으로 읽지 않는다(결정 167). 표기는 place_spelling 이 가장 긴 것
    하나로 읽고, 그 표기를 가진 문서가 하나일 때만 그 문서다. 확장자를 뗀 이름이 같은 두 문서는 그 표기로 가리지 않는다
    (결정 268)."""
    got = place_spelling(place, names)
    if got is None or len(got[1]) != 1:
        return None
    return next(iter(got[1])), got[2]


def source_mentioned(text, names):
    """글이 원천 역할 문서(names)를 가리키는가. 파일 이름(확장자 포함)이 글 어디에 있거나, 낱말 첫머리에서 시작하는 자리
    가운데 place_spelling 이 원천 위치 표기로 읽는 자리(확장자를 뗀 이름 바로 뒤에 빈칸)가 있으면 가리킨다(결정 167·189·268).
    확장자를 뗀 이름이 같은 두 문서를 가리키는 표기도 원천을 가리킨 글이다."""
    text = dri.nfc(text or "")
    if any(name in text for name in names):
        return True
    for name in names:
        stem = os.path.splitext(name)[0]
        at = text.find(stem) if stem else -1
        while at >= 0:
            if (at == 0 or not text[at - 1].isalnum()) and place_spelling(text[at:], names) is not None:
                return True
            at = text.find(stem, at + 1)
    return False


def place_fault(place, names):
    """원천 위치 글이 '<원천 문서 이름> <테이블 또는 문서 종류 이름> <n>줄' 형식이고 문서 이름이 names 가운데 하나면 None,
    아니면 까닭."""
    found = place_document(place, names)
    if found is None:
        return "원천 위치를 받은 원천 역할 문서(%s) 이름으로 읽지 못했다. 파일 이름을 확장자까지 그대로 적고 바로 뒤에 빈칸을 둔다" \
            % ", ".join(names)
    if not PLACE_REST.match(found[1]):
        return "문서 이름 뒤가 '<테이블 또는 문서 종류 이름> <n>줄' 형식이 아니다"
    return None


def _design_elements(rep):
    """설계에 있는 요소 {(요소 종류, 요소 글)}."""
    out = {("개념", c) for c in rep.col("6.1", "개념") if not dri.is_none(c)}
    try:
        out |= {("속성", "%s · %s" % row.key) for row in rep.constraint_rows() if all(row.key)}
    except dri.ReportError:
        pass        # 6.4절이 없으면 principle_gate 가 빠짐으로 센다
    for name in rep.col("7", "관계"):
        if not dri.is_none(name):
            out |= {("관계", name), ("연결 키", "%s의 연결 키" % name)}
    return out


def _check_record(rep, res, opts, spec_cqs, kinds=KINDS, shape=True):
    """kinds 요소 종류의 6.5절 행과 설계 요소만 본다. 절·표 모양과 정해진 값 밖 요소 종류의 행은 shape 일 때만 센다."""
    if opts is None:
        return
    out = res if shape else _Discard()
    where0 = "%s절 원천 참고 기록" % RECORD_SECTION
    text = rep.section_text(RECORD_SECTION)
    if text is None:
        out.missing.append(where0)
        return
    rule = opt.SOURCE_USE[opts.source_use]     # 값마다의 동작은 값 표 칸으로 읽는다(결정 145·169)
    if not rule.reads_source:
        want = "해당 없음(원천 참고 범위 %d)" % opts.source_use
        body = [ln.strip().lstrip("-* ").strip() for ln in text.splitlines() if ln.strip()]
        if body != [want]:
            out.mismatches.append({"자리": where0, "까닭": "원천 참고 범위 %d에서는 '%s' 한 줄이어야 한다" % (opts.source_use, want)})
        return
    rows = rep.rows(RECORD_SECTION, "원천 판정")
    if not rows:
        if rule.asks_missing or not _says_none(text):
            out.missing.append(where0 + " 표")
        return
    lost = [c for c in RECORD_COLUMNS if af.norm(c) not in rows[0][1]]
    if lost:
        out.missing += ["%s 표의 '%s' 칸" % (where0, c) for c in lost]
        return
    design, sources = _design_elements(rep), source_documents(rep)
    excluded = {p for _, r in rep.rows("9.1") for p in cell_pieces(dri.pick(r, "항목"))}   # 조각으로 견준다(결정 188)
    seen = set()
    for no, r in rows:
        kind = dri.clean(dri.pick(r, "요소 종류"))
        if kind in KINDS and kind not in kinds:
            continue
        _check_record_row(rep, res if kind in KINDS else out, opts, no, r, spec_cqs, design, sources, excluded, seen)
    if rule.asks_missing:
        for kind, name in sorted(e for e in design - seen if e[0] in kinds):
            res.missing.append("%s의 '%s %s' 행(원천 참고 범위 4는 모든 요소를 판정한다)" % (where0, kind, name))


class _Discard:
    """세지 않는 관문 결과. 6.5절 모양은 ③ 검사가 세므로 ④·⑤ 검사는 모양이 틀리면 세지 않고 멈춘다."""
    def __init__(self):
        self.missing, self.mismatches = [], []


def _says_none(text):
    return any(dri.clean(ln.lstrip("-* ")) == dri.NONE for ln in text.splitlines() if ln.strip())


def _check_record_row(rep, res, opts, no, r, spec_cqs, design, sources, excluded, seen):
    kind, name = dri.clean(dri.pick(r, "요소 종류")), dri.clean(dri.pick(r, "요소")).replace("`", "")
    where = "%s절 No.%s '%s'" % (RECORD_SECTION, no, name)
    for col in RECORD_COLUMNS:
        if _blank(dri.pick(r, col)):
            res.missing.append("%s %s" % (where, col))
    if kind not in KINDS:
        res.mismatches.append({"자리": where + " 요소 종류", "까닭": "적힌 값('%s')은 %s 가운데 하나가 아니다" % (kind, _quoted(KINDS))})
        return
    seen.add((kind, name))
    cqs = dri.cq_list(dri.pick(r, "근거 CQ"))
    if not _blank(dri.pick(r, "근거 CQ")) and not any(c in spec_cqs for c in cqs):
        res.mismatches.append({"자리": where + " 근거 CQ", "까닭": "4절 CQ 명세의 CQ 번호가 없다"})
    verdict = dri.clean(dri.pick(r, "원천 판정"))
    if verdict not in VERDICTS:
        res.mismatches.append({"자리": where + " 원천 판정", "까닭": "적힌 값('%s')은 %s 가운데 하나가 아니다" % (verdict, _quoted(VERDICTS))})
    place = dri.nfc(dri.clean(dri.pick(r, "원천 위치")).replace("`", ""))
    if verdict == "있음":
        why = place_fault(place, sources)
        if why:
            res.mismatches.append({"자리": where + " 원천 위치", "까닭": "판정이 '있음'이면 '<원천 문서 이름> <테이블 또는 문서 종류 "
                                                                    "이름> <n>줄'로 적는다. %s" % why})
    elif verdict in VERDICTS and place != dri.NONE:
        res.mismatches.append({"자리": where + " 원천 위치", "까닭": "판정 값이 '%s'인 행은 원천 위치 칸에 '%s' 표기를 적는다" % (verdict, dri.NONE)})
    handling = dri.clean(dri.pick(r, "처리"))
    marks = [(m, n) for m, n in find_marks(handling) if m in SOURCE_MARKS]
    if handling != MADE and not marks:
        res.mismatches.append({"자리": where + " 처리", "까닭": "'%s', '원천에 없음 · 남김(12절 No.<번호>)', '원천에 없음 · 뺌(12절 "
                                                            "No.<번호>)', '원천 위치 정정(12절 No.<번호>)', '직접 입력(12절 "
                                                            "No.<번호>)' 가운데 하나가 아니다" % MADE})
    for mark, n in marks:
        why = mark_fault(rep, mark, n, element_key(kind, name))
        if why:
            res.mismatches.append({"자리": where + " 처리", "까닭": "'%s' 표기가 12절과 맞지 않는다. %s" % (mark.name, why)})
    dropped = any(m is DROP for m, _ in marks)
    if dropped:
        if (kind, name) in design:
            res.mismatches.append({"자리": where, "까닭": "'뺌'으로 처리한 요소가 설계에 남아 있다"})
        if name not in excluded:
            res.mismatches.append({"자리": where, "까닭": "'뺌'으로 처리한 요소가 9.1절 제외 항목에 없다"})
    elif (kind, name) not in design:
        if not any(m is DIRECT for m, _ in marks):
            res.mismatches.append({"자리": where, "까닭": "설계(6.1·6.4·7절)에 없는 요소다"})
        elif name not in excluded:      # 사람이 쓴 글대로 설계에서 뺀 요소도 '뺌'처럼 9.1절에 남긴다(결정 164)
            res.mismatches.append({"자리": where, "까닭": "'직접 입력'으로 설계에서 빠진 요소가 9.1절 제외 항목에 없다"})
    if opt.SOURCE_USE[opts.source_use].asks_missing and verdict in ("없음", "확인 필요") and handling == MADE:
        res.mismatches.append({"자리": where + " 처리", "까닭": "원천 참고 범위 4에서 원천 판정이 '%s'인 요소를 원천 확인 물음 없이 "
                                                            "만들었다" % verdict})
    if any(m is FIXED for m, _ in marks) and verdict != "있음":
        res.mismatches.append({"자리": where + " 원천 판정", "까닭": "원천 위치를 정정한 요소의 판정은 '있음'이다"})


# ── 「원천만 근거인 요소」(결정 154) ──────────────────────────────────────────
ALLOWED_NEED = ("규격", "서식 가이드", "스타일 가이드")


def _check_concept_cqs(rep, res, spec_cqs):
    for no, r in rep.rows("6.1"):
        name = dri.clean(dri.pick(r, "개념"))
        cell = dri.pick(r, "근거 CQ")
        if dri.is_none(name) or _blank(cell):
            continue        # 빈 칸은 관문 1의 다른 검사가 센다
        if not any(c in spec_cqs for c in dri.cq_list(cell)):
            res.mismatches.append({"자리": "6.1절 No.%s '%s' 근거 CQ" % (no, name),
                                   "까닭": "4절 CQ 명세의 CQ 번호(%s)가 하나도 없다. CQ가 요구하지 않는 개념은 만들지 않는다"
                                           % ", ".join(spec_cqs)})


def _check_added_props(rep, res, sources):
    for no, r in rep.rows("6.3"):
        cell = dri.nfc(dri.clean(dri.pick(r, "요구 근거")))
        where = "6.3절 No.%s '%s' 요구 근거" % (no, dri.clean(dri.pick(r, "개념·속성")))
        if _blank(cell):
            res.missing.append(where)
        elif any(s in cell or os.path.splitext(s)[0] in cell for s in sources):
            res.mismatches.append({"자리": where, "까닭": "원천 역할 문서를 요구 근거로 썼다. 원천에 있다는 것은 속성을 더할 까닭이 "
                                                       "되지 못한다"})
        elif not any(w in cell for w in ALLOWED_NEED):
            res.mismatches.append({"자리": where, "까닭": "규격, 서식 가이드, 스타일 가이드 가운데 하나를 가리켜야 한다(적힌 값 '%s')"
                                                       % cell})


def unexplained_rows(rep, rows):
    """6.4절 행 가운데 5.1절 사용 속성, 6.1절 식별 속성, 6.3절, 7절 연결 속성 어디에도 밝히지 않은 속성의 행. 6.1절에 없는
    개념의 행은 그 개념 어긋남으로 이미 세므로 넣지 않는다."""
    told, concepts = rep.props(include_title=False), set(rep.col("6.1", "개념"))
    return [row for row in rows if all(row.key) and row.key[0] in concepts and row.key not in told]


# ── 관문 ──────────────────────────────────────────────────────────────────────

QUOTE_MARKS = "'\"‘’“”＇＂「」『』"   # 6.1절 식별 속성 칸의 없음 표기를 싸는 따옴표와 낫표(결정 337)
QUOTED_NONE = re.compile(r"^[%s]*\s*(?:해당\s*)?없음\s*[%s]*\s*(?:[(（]|$)" % (QUOTE_MARKS, QUOTE_MARKS))


def _check_identifiers(rep, res):
    """6.1절 식별 속성 칸(결정 198). 속성이 없으면 「없음(<까닭>)」으로 까닭을 적는다. 까닭이 없는 값은 어긋남이다.
    따옴표나 낫표로 싼 없음 값과 붙여 쓴 '해당없음'도 까닭을 적은 표기가 아니면 어긋남이다(결정 337). 판정은 걷은 글로 하고,
    까닭 글의 적힌 값은 칸 원문에서 <br> 만 빈칸으로 바꾸고 앞뒤 빈칸을 뗀 글이다(결정 351)."""
    for no, r in rep.rows("6.1"):
        raw = dri.pick(r, "식별 속성")
        cell = dri.clean(raw)
        if dri.is_none(cell) or (QUOTED_NONE.match(cell) and not dri.reasoned_none(cell)):
            res.mismatches.append({"자리": "6.1절 No.%s '%s' 식별 속성" % (no, dri.clean(dri.pick(r, "개념"))),
                                   "까닭": "식별 속성이 없으면 '없음(<까닭>)'으로 까닭을 적는다(적힌 값 '%s')"
                                           % re.sub(r"<br\s*/?>", " ", raw or "").strip()})


def check(rep, res):
    """관문 1·4 공통. hop_limits 목록을 돌려준다."""
    check_round_rows(rep, res)
    check_identifiers(rep, res)
    opts = check_option_rows(rep, res)
    spec_cqs = spec_numbers(rep)
    check_names(rep, res)
    _check_concept_cqs(rep, res, spec_cqs)
    check_added_props(rep, res)
    check_link_props(rep, res)
    _check_record(rep, res, opts, spec_cqs)
    return _check_hops(rep, res, opts)


# 출구 관문(stage_gate.py)이 검사 하나씩 부르는 하위 검사. check 는 이것들을 위 차례로 함께 부른다.

def check_round_rows(rep, res):
    """문서 정보 표 '차수' 칸과 파일 이름의 차수, '앞 차수 설계 리포트' 행."""
    _check_round_cell(rep, res)
    _check_prev_report(rep, res)


def check_identifiers(rep, res):
    """6.1절 식별 속성 칸의 없음 표기."""
    _check_identifiers(rep, res)


def check_option_rows(rep, res):
    """2절 옵션 두 행과 출처, 문서 정보 표 '원천 대조 보고서' 행. 읽은 옵션을 돌려주고 읽지 못하면 None 이다."""
    opts = _options(rep, res)
    if opts is not None:
        carried = carried_options(rep, res, opts)
        _check_request_origins(rep, res, opts, carried)
        _check_round_values(rep, res, opts, carried)
        check_requested_options(rep, res, opts)
    _check_report_row(rep, res, opts)
    return opts


def options_or_none(rep):
    """2절 옵션. 읽지 못하면 세지 않고 None 이다(check_option_rows 가 센다)."""
    try:
        return opt.read_options(rep)
    except opt.OptionRowError:
        return None


def spec_numbers(rep):
    """4절 CQ 명세의 CQ 번호 목록. 표가 없으면 빈 목록이다."""
    try:
        return list(dict.fromkeys(r.no for r in dri.read_cq_spec(rep) if r.no))
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return []


def check_names(rep, res):
    """공백을 빼면 같은 개념·속성·관계 이름과, 6.1절 개념 이름·7절 관계 이름에 든 12절 대상 구분 글자."""
    for kind, names in dri.spaced_name_clashes(rep):     # 관문 4가 공백을 빼고 견주므로 가를 수 없는 이름(결정 171)
        res.mismatches.append({"자리": "%s 이름 %s" % (kind, ", ".join("'%s'" % n for n in names)),
                               "까닭": "공백을 빼면 같은 이름이다. 정의 문서 등록 이름은 공백을 쓰지 않아 둘을 가를 수 없으므로 "
                                       "한쪽 이름을 바꾼다"})
    _check_name_separators(rep, res)


# 관계 이름 틀(관계 설정 가이드 5.1절). 방향 값마다 이름이 시작할 개념 자리와 틀이다
NAME_FORMS = {"UNIDIRECTIONAL": ("출발", "<출발 개념>_<상대 역할>"),
              "REVERSE_DIRECTIONAL": ("도착", "<도착 개념>_<출발 역할>")}
NAME_JOIN = "_"
NameFault = namedtuple("NameFault", "no name kind first head shape")   # kind 는 '겹침'(first 가 앞 행 No.)이나 '틀'(head·shape)


def relation_name_faults(rep):
    """L-이름(관계 설정 가이드 5장)에 걸리는 7절 행 [NameFault]. 관계 이름이 글자까지 겹치면 뒤 행마다 '겹침'이다. 방향이
    UNIDIRECTIONAL 이면 공백을 뺀 이름이 공백을 뺀 출발 개념 이름과 밑줄로, REVERSE_DIRECTIONAL 이면 도착 개념 이름과 밑줄로
    시작하고 그 뒤에 글자가 있어야 하고, 아니면 '틀'이다. 방향 근거가 12절과 맞는 사람 표기(human_mark)인 관계와 방향이 두 값
    밖인 관계(L-방향이 센다)는 틀을 보지 않는다."""
    out, first = [], {}
    for no, r in rep.rows("7"):
        name = dri.clean(r.get("관계", ""))
        if dri.is_none(name):
            continue
        if name in first:
            out.append(NameFault(no, name, "겹침", first[name], None, None))
        first.setdefault(name, no)
        direct = dri.clean(r.get("방향", ""))
        human = human_mark(rep, dri.clean(dri.pick(r, "방향 근거")), name)
        if direct not in NAME_FORMS or (human is not None and human[0]):
            continue
        side, shape = NAME_FORMS[direct]
        head = dri.squeeze_name(dri.clean(r.get(side, ""))) + NAME_JOIN
        squeezed = dri.squeeze_name(name)
        if not (squeezed.startswith(head) and len(squeezed) > len(head)):
            out.append(NameFault(no, name, "틀", None, head, "%s 관계 이름 틀 '%s'" % (direct, shape)))
    return out


def check_relation_names(rep, res):
    """출구 관문 L-이름. relation_name_faults 한 건마다 어긋남이다. 관문 4의 check 에는 넣지 않고 출구 관문(관문 1이 부르는
    relations 걸음 포함)만 부른다."""
    for f in relation_name_faults(rep):
        where = "7절 No.%s '%s'" % (f.no, f.name)
        if f.kind == "겹침":
            why = ("7절 No.%s와 관계 이름이 같다. 관계 이름은 정의 문서 전체에서 유일하다. 같은 연결이면 관계 하나로 합치고, "
                   "다른 연결이면 역할 말로 이름을 가른다(관계 설정 가이드 5.2·5.3절)" % f.first)
        else:
            why = ("%s에 맞지 않는다. 공백을 뺀 이름이 '%s'로 시작하고 그 뒤에 역할 말이 와야 한다. 이름을 '%s<역할 말>'로 "
                   "고치고, 5.1절 응답 경로·5.4절 실현·6.5절·12절 대상처럼 이 이름을 적은 곳을 함께 고친다(관계 설정 가이드 "
                   "5.1·5.2절)" % (f.shape, f.head, f.head))
        res.mismatches.append({"자리": where, "까닭": why})


def check_concept_cqs(rep, res):
    """6.1절 근거 CQ가 4절 CQ 명세의 번호를 하나 이상 가리키는지."""
    _check_concept_cqs(rep, res, spec_numbers(rep))


def check_added_props(rep, res):
    """6.3절 요구 근거."""
    _check_added_props(rep, res, source_documents(rep))


def check_link_props(rep, res):
    """7절 연결 속성 칸(결정 248·267)."""
    _check_link_props(rep, res)


def check_record(rep, res, kinds=KINDS, shape=True):
    """6.5절 원천 참고 기록 가운데 kinds 요소 종류의 행. shape 이면 절·표 모양과 정해진 값 밖 요소 종류의 행도 센다.
    2절 옵션을 읽지 못하면 세지 않는다."""
    _check_record(rep, res, options_or_none(rep), spec_numbers(rep), kinds, shape)


def check_hops(rep, res):
    """5.1절 홉 수 상한·상한 처리. hop_limits 목록을 돌려준다."""
    return _check_hops(rep, res, options_or_none(rep))


def _check_link_props(rep, res):
    """7절 연결 속성 칸의 속성(양쪽)이 5.1절 사용 속성, 6.1절 식별 속성·대표 표시 속성, 6.3절 가운데 한 곳에 있는지 본다
    (결정 248). 어디에도 없으면 연결에만 쓰는 속성을 6.3절에 적지 않은 것이다. 칸이 한 짝 형식이 아니면 그 까닭 하나를 내고
    결정 248 대조는 하지 않는다(결정 267)."""
    own = {(dri.squeeze_name(c), dri.squeeze_name(p)) for c, p in rep.props(include_links=False)}   # 공백을 빼고 견준다(결정 171)
    for no, rel, pairs, why in rep.link_pairs():
        if why:
            res.mismatches.append({"자리": "7절 No.%s '%s' 연결 속성" % (no, rel), "까닭": why})
            continue
        lost = ["%s · %s" % cp for cp in sorted(pairs) if (dri.squeeze_name(cp[0]), dri.squeeze_name(cp[1])) not in own]
        if lost:
            res.mismatches.append({"자리": "7절 No.%s '%s' 연결 속성" % (no, rel),
                                   "까닭": "연결 속성 %s 속성이 5.1절 사용 속성, 6.1절 식별 속성·대표 표시 속성, 6.3절 어디에도 없다. "
                                           "연결에만 쓰는 속성은 6.3절에 추가 사유와 요구 근거를 적는다"
                                           % ", ".join("'%s'" % k for k in lost)})


# ── 단계 끝 멈춤 s3·s4·s5(결정 147·148·149) ───────────────────────────────────
STAGE_STOPS = {"s3": ("개념",), "s4": ("속성",), "s5": ("관계", "연결 키")}
SOURCE_CHOICES = ("뺌", "남김", "원천 위치 알려 줌")        # 끝에 「직접 입력」. 기본값 '가'(뺌)
HOP_CHOICES = (("지름길 관계 더함", "상한 예외로 둠"), ("상한 예외로 둠",))  # 지름길 후보가 있을 때와 없을 때
HOP_DEFAULT = "상한 예외로 둠"
NO_SOURCE_REASON = "원천 근거 없음"


def element_key(kind, name):
    """멈춤 질문 파일 key. 연결 키는 '<관계 이름>의 연결 키'에서 관계 이름만 쓴다."""
    m = LINK_KEY.match(name) if kind == "연결 키" else None
    return "%s:%s" % (kind, m.group(1) if m else name)


def record_rows(rep):
    rows = rep.rows(RECORD_SECTION, "원천 판정")
    return [(no, r, dri.clean(dri.pick(r, "요소 종류")), dri.clean(dri.pick(r, "요소")).replace("`", "")) for no, r in rows]


def pending_source(rep, kinds):
    """6.5절에서 원천 판정이 '없음'·'확인 필요'이고 처리가 아직 '만듦'인 kinds 요소의 key 목록(표 차례). 원천에 없는 요소를
    묻지 않는 값(값 표 asks_missing 이 거짓, 1~3)이면 빈 목록이다(결정 169). 속성은 ④가 만드는 속성(5.1절 사용 속성, 6.1절
    식별·대표 표시 속성, 6.3절)만 묻고, 7절 연결 속성으로만 쓰이는 속성은 그 관계의 s5 항목에 함께 보인다(결정 173)."""
    try:
        if not opt.SOURCE_USE[opt.read_options(rep).source_use].asks_missing:
            return []
    except opt.OptionRowError:
        return []       # 2절 행은 관문 1이 센다
    own = rep.props(include_links=False) if "속성" in kinds else set()
    out = []
    for _, r, kind, name in record_rows(rep):
        if kind not in kinds or dri.clean(dri.pick(r, "원천 판정")) not in ("없음", "확인 필요") \
                or dri.clean(dri.pick(r, "처리")) != MADE:
            continue
        if kind == "속성" and tuple(p.strip() for p in name.split(" · ", 1)) not in own:
            continue
        out.append(element_key(kind, name))
    return out


def pending_hops(rep):
    """5.1절에서 홉 수가 적용 상한보다 크고 상한 처리가 '해당 없음'인 행의 key 'CQ:<CQ 번호>' 목록."""
    try:
        opts = opt.read_options(rep)
    except opt.OptionRowError:
        return []
    conds, picks, out = _conditions(rep), hop_answers(rep, opts).picks, []
    for _, r in rep.rows("5.1"):
        cq = dri.cq_number(dri.pick(r, "CQ"))
        hops = dri.route_hops(dri.route(dri.pick(r, "응답 경로")))
        limit = row_limit(r, conds, opts.max_hops, picks)[0]      # 결정 275·285: 칸을 정하는 답으로 정한 상한
        if cq and hops is not None and limit is not None and hops > limit and dri.clean(dri.pick(r, "상한 처리")) == dri.NONE:
            out.append("CQ:%s" % cq)
    return out


def stage_keys(rep, mark):
    """단계 끝 멈춤 mark 에서 물어야 할 항목 key. s5 는 원천 확인 항목이 남았으면 그것만, 없으면 홉 수 상한 항목이다
    (원천 확인 답을 반영한 뒤 5.1절 경로를 다시 쓰고 그때도 상한을 넘는 질문만 묻는다)."""
    source = pending_source(rep, STAGE_STOPS[mark])
    if mark != "s5" or source:
        return source
    return pending_hops(rep)


# 선택지를 고정한 개별 확인 항목. 종류 → (선택지 이름 차례 후보, 기본값 이름). 끝 「직접 입력」은 따로 센다
UNLISTED_CHOICES = ("CQ 아님", "명세에 더함", dri.EXCLUDED_CQ)   # ① 명세에 없는 물음(결정 192·246)
UNLISTED_ANSWERS = UNLISTED_CHOICES + (DIRECT.chosen,)          # 그 행의 고른 값 닫힌 값. 선택지 이름 그대로다(결정 264)
PATHLESS_CHOICES = ("경로 없음으로 둠", "고쳐서 경로를 만듦")      # ⑥ 경로 없는 필수 CQ(결정 194)
COMPOSITE_CHOICES = ("합친 키로 잇는다", "관계를 뺀다")            # ⑥ 두 값을 합친 키로 잇는 관계(결정 267)
TYPE_CHECK_CHOICES = ("이 유형으로 둔다", "관계유형을 바꾼다")       # ⑥ 관계유형 확인이 필요한 관계(관계 설정 가이드 3.4절)
HUMAN_CHOICES = ("승인한다", "요청을 취소한다", "CQ 문서를 고친다")   # ⑥ 사람 관계 확인(관계 설정 가이드 4.5절). 기본값 '나'
HUMAN_NO_DEFAULT = "이 항목은 기본값으로 정하지 않습니다"          # 그 항목 질문 글에 적는 문장(설계 문서 19 15.4.1절)
SOURCE_USE_CHOICES = ("원천 참고 범위를 2로 낮춤", "그대로 진행")    # ① 원천 참고 범위 옵션 항목. 기본값 '가'(결정 274)
HOP_PICK_CHOICES = (opt.HOP_PICK_CQ, opt.HOP_PICK_OPTION)          # ① 홉 수 조건 차이 항목. 기본값 '가'(결정 275)
HOP_PICK_ANSWERS = HOP_PICK_CHOICES + (DIRECT.chosen,)              # 그 요청·12절 행의 고른 값 닫힌 값
FIXED_CHOICES = {"원천 확인": ((SOURCE_CHOICES,), "뺌"), "홉 수 상한": (HOP_CHOICES, HOP_DEFAULT),
                 "명세에 없는 물음": ((UNLISTED_CHOICES,), "CQ 아님"), "경로 없는 필수 CQ": ((PATHLESS_CHOICES,), "경로 없음으로 둠"),
                 "합친 키 관계": ((COMPOSITE_CHOICES,), "합친 키로 잇는다"),
                 "관계유형 확인": ((TYPE_CHECK_CHOICES,), "이 유형으로 둔다"),
                 "사람 관계 확인": ((HUMAN_CHOICES,), HUMAN_CHOICES[1]),
                 "원천 참고 범위 옵션": ((SOURCE_USE_CHOICES,), "원천 참고 범위를 2로 낮춤"),
                 "홉 수 조건 차이": ((HOP_PICK_CHOICES,), opt.HOP_PICK_CQ)}


def labels_fault(item, kind, check_default=True):
    """선택지를 고정한 항목(FIXED_CHOICES 의 kind)의 선택지 이름 차례와 기본값이 정한 것과 맞지 않으면 까닭, 맞으면 None.
    check_default 가 거짓이면(큰 답 파일 remaining[] 행) 이름 차례만 본다."""
    forms, default = FIXED_CHOICES[kind]
    labels = [str(c.get("label", "")) for c in item.get("choices") or [] if isinstance(c, dict)][:-1]
    for form in forms:
        if len(labels) == len(form) and all(lab.startswith(name) for lab, name in zip(labels, form)):
            want = "가나다"[form.index(default)]
            if check_default and item.get("default") != want:
                return "기본값은 '%s'(%s)이다" % (want, default)
            return None
    why = "%s 항목의 선택지는 %s 차례에 「직접 입력」을 붙인다" % (kind, " 또는 ".join("「%s」" % "·".join(f) for f in forms))
    want = "가나다"[forms[0].index(default)]
    if check_default and len(forms) == 1 and item.get("default") != want:  # 이름과 기본값이 함께 틀리면 함께 알린다(결정 214 마)
        why += ". 기본값은 '%s'(%s)이다" % (want, default)
    return why


# 고정 선택지 가운데 값이나 파일을 받는 것과 그 받는 값(takes). 나머지는 'none'(결정 287). 「관계유형을 바꾼다」가 받는 값은
# 관계 설정 가이드 3.2 표의 관계유형 이름 하나이고, 「CQ 문서를 고친다」가 받는 파일은 고친 CQ 문서다(큰 답 '나'와 같은 증분 반영)
TAKES = {("원천 확인", SOURCE_CHOICES[2]): "value", ("관계유형 확인", TYPE_CHECK_CHOICES[1]): "value",
         ("사람 관계 확인", HUMAN_CHOICES[2]): "file"}


def takes_fault(item, kind):
    """선택지를 고정한 항목(FIXED_CHOICES 의 kind)의 선택지마다 받는 값 takes(결정 287). 원천 확인 항목의 「원천 위치 알려 줌」과
    관계유형 확인 항목의 「관계유형을 바꾼다」는 'value', 사람 관계 확인 항목의 「CQ 문서를 고친다」는 'file'이고 나머지 고정
    선택지는 'none'이다(TAKES). 끝의 「직접 입력」은 choice_faults 가, value 선택지의 takes_hint 는 칸 검사가
    센다. takes 칸이 없는 선택지(큰 답 파일 remaining[] 행은 칸을 요구하지 않는다)와 이름 차례가 정한 것과 다른 항목은 세지
    않는다. 맞지 않으면 까닭, 맞으면 None. 수정 계획서 「결정할 것」 행에는 takes 칸이 없어 부르지 않는다."""
    forms, _ = FIXED_CHOICES[kind]
    choices = [c for c in item.get("choices") or [] if isinstance(c, dict)][:-1]
    labels = [str(c.get("label", "")) for c in choices]
    form = next((f for f in forms if len(labels) == len(f) and all(lab.startswith(name) for lab, name in zip(labels, f))), None)
    if form is None:
        return None
    want = {name: TAKES.get((kind, name), "none") for name in form}
    wrong = ["「%s」 '%s'" % (name, c.get("takes")) for c, name in zip(choices, form) if "takes" in c and c.get("takes") != want[name]]
    if not wrong:
        return None
    taking = ["「%s」 '%s'" % (n, want[n]) for n in form if want[n] != "none"]
    rule = "%s이고 나머지는 'none'" % "·".join(taking) if taking else "모두 'none'"
    return "%s 항목의 선택지 받는 값(takes)은 %s이다. 적힌 값은 %s이다" % (kind, rule, ", ".join(wrong))


def six_round_label(decided_by):
    """s6 요청과 12절 ⑥ 답 행의 멈춤 이름 짝을 정한 쪽 하나로 정한다(결정 269·288). 정한 쪽이 '일괄'로 끝나면 '설계안 확인',
    그 밖에 '사람 수정 · '으로 시작하면 '⑥(<N>차)', 나머지는 '설계안 확인'이다. '⑥(<N>차)'를 받으면 참이다. fix_plan.py 의 요청
    검사와 check_design_report.py 의 관문 2·12절 대조(six_row)가 함께 쓴다."""
    text = dri.clean(str(decided_by or ""))
    return not text.endswith("일괄") and text.startswith("사람 수정 · ")


def stage_kind(item):
    """단계 끝 멈춤 항목의 고정 선택지 종류. 'CQ:' 열쇠는 홉 수 상한, 그 밖은 원천 확인이다."""
    return "홉 수 상한" if str(item.get("key", "")).startswith("CQ:") else "원천 확인"


def choice_fault(item):
    """단계 끝 멈춤 항목의 선택지 이름 차례와 기본값이 정한 것과 맞지 않으면 까닭, 맞으면 None."""
    return labels_fault(item, stage_kind(item))


def required_losses(rep, stop=None):
    """빼면 필수 CQ가 답 요소나 경로를 잃는 요소의 열쇠 집합(결정 193). 필수 CQ의 5.1절 행이 응답 경로로 거치는 개념(`개념:`),
    사용 속성 칸이나 응답 경로에 든 속성(`속성:<개념> · <속성>`), 응답 경로가 거치는 관계(`관계:`·`연결 키:`)다. ③ 끝(stop 's3')
    에는 5.1절 응답 경로가 아직 비어 있으므로 6.1절 근거 CQ 칸에 필수 CQ가 있는 개념도 든다(결정 245)."""
    required = dri.required_cqs(rep)
    out = set()
    if stop == "s3":
        out |= {element_key("개념", dri.clean(dri.pick(r, "개념")).replace("`", "")) for _, r in rep.rows("6.1")
                if required & set(dri.cq_list(dri.pick(r, "근거 CQ"))) and dri.clean(dri.pick(r, "개념"))}
    for _, r in rep.rows("5.1"):
        if dri.cq_number(dri.pick(r, "CQ")) not in required:
            continue
        path = dri.route(dri.pick(r, "응답 경로"))
        out |= {element_key("개념", c) for c in path.concepts if c}
        out |= {element_key("속성", "%s · %s" % cp) for cp in path.props | set(dri.concept_props(dri.pick(r, "사용 속성")))}
        out |= {"%s:%s" % (kind, rel) for rel, _, _ in path.hops for kind in ("관계", "연결 키")}
    return {dri.squeeze_name(k) for k in out}


def loses_required(rep, key, losses=None, stop=None):
    """key 요소를 빼면 필수 CQ가 답 요소나 경로를 잃는가. 공백을 빼고 견준다(결정 187). stop 은 required_losses 에 넘긴다."""
    return dri.squeeze_name(str(key)) in (required_losses(rep, stop) if losses is None else losses)


def link_only_props(rep):
    """관계 이름 → 그 관계 하나의 연결 속성으로만 쓰이고 원천 확인을 기다리는 속성 열쇠 목록(결정 173·201). ④가 만드는 속성
    (5.1절 사용 속성, 6.1절 식별·대표 표시 속성, 6.3절)과 다른 관계의 연결 속성은 뺀다. 6.5절에서 원천 판정이 '없음'·'확인
    필요'이고 처리가 '만듦'인 속성만 든다."""
    own = rep.props(include_links=False)
    joins = {rel: pairs for _, rel, pairs, _ in rep.link_pairs()}     # 칸 읽기는 dri.link_join 하나(결정 267)
    pending = {name for _, r, kind, name in record_rows(rep) if kind == "속성"
               and dri.clean(dri.pick(r, "원천 판정")) in ("없음", "확인 필요") and dri.clean(dri.pick(r, "처리")) == MADE}
    out = {}
    for rel, pairs in joins.items():
        others = set().union(*(p for n, p in joins.items() if n != rel)) if len(joins) > 1 else set()
        keys = ["속성:%s · %s" % cp for cp in sorted(pairs - own - others) if "%s · %s" % cp in pending]
        if keys:
            out[rel] = keys
    return out


# ── ⑥ 요약 목록 셋(결정 159) ─────────────────────────────────────────────────

def _log_row(rep, no):
    return next((r for n, r in rep.rows(LOG_SECTION) if str(n) == no), None)


def _chosen(rep, no):
    row = _log_row(rep, no)
    if row is None:
        return "12절 No.%s 행 없음" % no
    chosen = dri.clean(dri.pick(row, "고른 값"))
    if chosen == DIRECT.chosen:      # 사람이 쓴 글을 ⑥에서 보고 반영 결과를 확인한다(결정 163)
        chosen += " 「%s」" % dri.clean(dri.pick(row, "원문"))
    return "%s, 정한 쪽 %s, 12절 No.%s" % (chosen, dri.clean(dri.pick(row, "정한 쪽")), no)


def route_text(cell):
    """응답 경로 칸 글. 백틱 토막이 둘 이상이면 토막마다 ' / '로 나눠 붙지 않게 그린다(결정 178)."""
    parts = re.findall(r"`([^`]+)`", cell or "")
    return " / ".join(p.strip() for p in parts) if parts else dri.clean(cell)


def _element_text(kind, name):
    """⑥ 요약에 적는 요소 글. 연결 키는 요소 이름이 '<관계 이름>의 연결 키'라 '연결 키 <관계 이름>'으로 적는다(결정 215 바)."""
    if kind == "연결 키" and name.endswith("의 연결 키"):
        return "연결 키 %s" % name[:-len("의 연결 키")]
    return "%s %s" % (kind, name)


def six_lists(rep):
    """⑥ 요약에 더하는 (제목, 줄 목록) 셋. 목록을 건수로 접지 않는다."""
    lost = {dri.cq_number(dri.pick(r, "CQ")) for _, r in rep.rows("5.1")
            if NO_SOURCE_REASON in dri.clean(dri.pick(r, "응답 경로"))} - {None}
    picked, referred = [], []
    try:
        opts = opt.read_options(rep)
    except opt.OptionRowError:
        opts = None
    value = opts.source_use if opts is not None else None
    design = _design_elements(rep)
    required = dri.required_cqs(rep)
    for _, r, kind, name in record_rows(rep):
        marks = [(m, n) for m, n in find_marks(dri.pick(r, "처리")) if m in SOURCE_MARKS]
        shown = _element_text(kind, name)
        for mark, n in marks:       # 경로를 잃은 CQ 는 설계에서 빠진 요소에만 적는다(결정 178)
            if mark is FIXED and dri.clean(dri.pick(r, "원천 판정")) == VERDICTS[0]:
                continue        # 결정 291 (다): 원천 위치를 정정해 다시 판정한 결과가 '있음'이면 원천에 없어 고른 요소가 아니다
            out_of_design = mark is DROP or (mark is DIRECT and (kind, name) not in design)
            basis = dri.cq_list(dri.pick(r, "근거 CQ")) if out_of_design else []
            gone = [c for c in basis if c in lost]
            short = [c for c in basis if c in required]   # 빠진 요소의 근거 CQ 가운데 필수 CQ(결정 212)
            picked.append("    %s: %s, 경로를 잃은 CQ %s, 답 요소를 잃은 필수 CQ %s"
                          % (shown, _chosen(rep, n), ", ".join(gone) or dri.NONE, ", ".join(short) or dri.NONE))
        if value is not None and opt.SOURCE_USE[value].reads_source:
            referred.append("    %s: 원천 판정 %s, 참고한 것 %s" % (shown, dri.clean(dri.pick(r, "원천 판정")),
                                                             dri.clean(dri.pick(r, "참고한 것"))))
    over = []
    conds, picks = _conditions(rep), hop_answers(rep, opts).picks
    max_hops = opts.max_hops if opts is not None else opt.DEFAULT_MAX_HOPS
    for _, r in rep.rows("5.1"):
        for mark, n in find_marks(dri.pick(r, "상한 처리")):
            if mark not in HOP_MARKS:
                continue
            cq = dri.cq_number(dri.pick(r, "CQ"))
            limit, origin, _ = row_limit(r, conds, max_hops, picks)     # 결정 275·285
            over.append("    %s: 경로 %s, 홉 수 %s, 상한 %s, %s" % (cq, route_text(dri.pick(r, "응답 경로")),
                                                            dri.clean(dri.pick(r, "홉 수")),
                                                            opt.limit_cell(limit, origin) if limit is not None else origin,
                                                            _chosen(rep, n)))
    out = [("원천에 없어 고른 요소", picked), ("홉 수 상한을 넘은 질문", over)]
    if value is not None and opt.SOURCE_USE[value].reads_source:
        out.append(("원천을 참고한 요소", referred))
    return out
