#!/usr/bin/env python3
"""설계 옵션 관문 검사 공용 모듈. 도구가 아니다. principle_gate.py 가 관문 1·4에서 불러 쓴다(17 설계 문서 3.6·4.4·
4.5·6.9·7.2·17·18장, 결정 146·150·151·153·154·161·163·164·165~173·178·187~191). 12절 대상 대조(names_target)와 원천 위치의 문서
이름 읽기(place_document)는 원천 대조 검사(source_match.py)와 증분(input_delta.py source_rows)도 같은 함수를 쓴다.

    import option_gate as og
    og.check(rep, res)                  # 2절 옵션 두 행과 출처 '요청 <ID>'·차수 사이 값·승인된 재생성 차수의 요청 값, 문서 정보 표
                                        # '원천 대조 보고서' 행, 5.1절 홉 수 상한·상한 처리, 6.5절 원천 참고 기록, 6.1절
                                        # 근거 CQ, 6.3절 요구 근거, 공백을 빼면 같은 이름. hop_limits 목록을 돌려준다
    og.requested_options(rep)           # 승인된 재생성 차수에서 승인 요청으로 정한 옵션 {key: (값, 요청 ID)}. ①에서 바꾸지 않는다
    og.check_requested_options(rep, res, opts)  # 그 옵션의 2절 값·출처 대조. 관문 1·4와 ① 멈춤 질문 파일 검사가 부른다
    og.find_marks(cell)                 # 칸 글의 12절 표기 [(Mark, No.)]
    og.mark_fault(rep, mark, no, key)   # 표기가 12절 행과 맞으면 None, 아니면 까닭. key 는 요소·CQ 열쇠
    og.names_target(row, key)           # 12절 행의 대상·연쇄 대상 조각 가운데 key 와 공백을 빼고 같은 것이 있는가(결정 165·187)
    og.place_document(place, names)     # 원천 위치 글의 (문서 이름, 나머지). 빈칸 든 문서 이름을 받는다(결정 167)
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


def find_marks(cell):
    return [(MARK_BY_NAME[m.group(1)], m.group(2)) for m in MARK_RE.finditer(dri.clean(cell or ""))]


# 12절 대상·연쇄 대상 칸을 조각으로 나누는 구분 글자. ' · '는 속성 열쇠 안에 쓰여 구분 글자가 아니다(결정 165)
TARGET_SPLIT = re.compile(r"\s*(?:[,;、]|<br\s*/?>)\s*")
KEY_FORM = re.compile(r"^(개념|속성|관계|연결 키|CQ)\s*:\s*")
FREE_HEAD = re.compile(r"^(?:\d+(?:\.\d+)*절\s*(?:No\.\s*\S+)?\s*)?(?:(?:개념|속성|관계|연결 키)\s+)?")


def cell_pieces(cell):
    """칸 글을 구분 글자(쉼표, 쌍반점, <br>)로 나눈 조각 목록. 빈 조각과 '해당 없음'은 뺀다. <br>은 dri.clean 이 빈칸으로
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
    if mark is DIRECT and no_words(dri.pick(row, "원문")):
        return "12절 No.%s 행의 원문 칸에 사람이 쓴 글이 없다" % no
    if not names_target(row, key, free_name):
        return "12절 No.%s 행의 대상과 연쇄 대상에 %s 없다('%s')" % (no, what, key)
    return None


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
    승인된 요청이어야 하고, 그 밖은 '삭제'가 아닌 요청이다(결정 168). 맞으면 None, 아니면 까닭."""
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
        return "수정 요청서 %d차에 이 옵션을 바꾸는 옵션 변경 요청(요청 %d)이 없다" % (n - 1, rid)
    if parsed[2] != value:
        return "수정 요청서 %d차 요청 %d의 바꾼 뒤 값은 %d인데 2절 값은 %d이다" % (n - 1, rid, parsed[2], value)
    prev = _prev_options(rep)       # 읽지 못하면 _check_prev_report 가 어긋남을 센다
    if prev is not None and parsed[1] != getattr(prev, key):
        return "수정 요청서 %d차 요청 %d의 바뀌기 전 값(%d)이 앞 차수 설계 리포트 2절 값(%d)과 다르다" % (
            n - 1, rid, parsed[1], getattr(prev, key))
    if opt.needs_regen(*parsed):
        if not fp.approved_regen(row):
            return "수정 요청서 %d차의 요청(요청 %d)은 생성부터 다시 하기로 승인된 요청이 아니다" % (n - 1, rid)
    elif row.get("status") != fp.NORMAL:     # 결정 168·202: 재생성 승인이 필요 없는 옵션 변경은 '일반'만
        return "수정 요청서 %d차 요청 %d의 상태('%s')가 '일반'이 아니다" % (n - 1, rid, row.get("status"))
    return None


def _check_request_origins(rep, res, opts):
    for key, row, value, origin in (("source_use", opt.SOURCE_ROW, opts.source_use, opts.source_origin),
                                    ("max_hops", opt.HOPS_ROW, opts.max_hops, opts.hops_origin)):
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


def _request_rows(rep, stem, n, key):
    """같은 작업 폴더 수정 요청서 <n>차의 key 칸(requests·applied) 목록. 읽지 못하면 None."""
    try:
        with open(os.path.join(rep.folder, "%s-온톨로지-수정-요청-%d차.json" % (stem, n)), encoding="utf-8") as f:
            rows = json.load(f).get(key) or []
    except (OSError, UnicodeDecodeError, ValueError, AttributeError):
        return None
    return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else None


def _regenerated(rep, n):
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
    """2차 이상 설계 리포트의 문서 정보 표 '앞 차수 설계 리포트' 행(결정 202·204). 경로가 없거나, 같은 폴더의 <N-1>차 설계
    리포트(1차는 차수 없는 이름)가 아니거나, 그 파일이나 2절 옵션 행을 읽지 못하면 어긋남이다. 그 행을 지우거나 비우거나
    다른 파일로 돌리면 차수 사이 대조(_check_round_values)를 비켜 갈 수 있기 때문이다."""
    n = rep.round_no() or 1
    if n < 2:
        return
    where = "문서 정보 표 '%s' 행" % PREV_REPORT
    path = rep.info_path(PREV_REPORT)
    if not path:
        res.mismatches.append({"자리": where, "까닭": "2차 이상 설계 리포트인데 앞 차수 설계 리포트 경로가 없다"})
        return
    want = os.path.join(rep.folder, dri.prev_report_name(rep.path, n))
    if dri.nfc(os.path.realpath(rep.resolve(path))) != dri.nfc(os.path.realpath(want)):
        res.mismatches.append({"자리": where, "까닭": "%d차 설계 리포트의 앞 차수 설계 리포트는 같은 폴더의 '%s'여야 하는데 "
                                                    "적힌 경로는 '%s'이다" % (n, os.path.basename(want), path)})
        return
    try:
        prev = dri.read_report(rep.resolve(path))
    except di.ReadError as e:     # dri.ReportError 도 이 갈래다
        res.mismatches.append({"자리": where, "까닭": "앞 차수 설계 리포트를 읽지 못했다: %s" % e})
        return
    try:
        opt.read_options(prev)
    except opt.OptionRowError as e:
        res.mismatches.append({"자리": where, "까닭": "앞 차수 설계 리포트 2절 '%s' 행을 읽지 못했다: %s" % (e.row, e.message)})


def _check_round_values(rep, res, opts):
    """2절 옵션 값과 출처를 차수와 대조한다(결정 190). 출처 '기본값'은 기본값과 같은 값만, 출처 '앞 차수'는 2차부터 받는다.
    2차 이상은 앞 차수 설계 리포트 2절 값과 견주어, 값이 다르면 출처가 '요청 <ID>'(그 요청은 _check_request_origins 가
    대조한다)여야 한다. 승인된 재생성으로 만든 차수는 생성이 받는 출처도 받는다. 앞 차수 2절을 읽지 못하면 견주지 않는다."""
    n = rep.round_no() or 1
    prev = _prev_options(rep) if n >= 2 else None
    regen = prev is not None and _regenerated(rep, n)
    for key, row, value, origin, default in (
            ("source_use", opt.SOURCE_ROW, opts.source_use, opts.source_origin, opt.DEFAULT_SOURCE_USE),
            ("max_hops", opt.HOPS_ROW, opts.max_hops, opts.hops_origin, opt.DEFAULT_MAX_HOPS)):
        where = "2절 '%s'" % row
        if origin == "기본값" and value != default:
            res.mismatches.append({"자리": where, "까닭": "출처가 '기본값'인데 값(%d)이 기본값(%d)과 다르다" % (value, default)})
        if origin == "앞 차수" and n < 2:
            res.mismatches.append({"자리": where, "까닭": "1차 설계 리포트라 앞 차수가 없는데 출처가 '앞 차수'이다"})
        if prev is None:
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
    if m is None or not _regenerated(rep, n):
        return {}
    try:
        return opt.approved_option_changes(os.path.join(rep.folder, "%s-온톨로지-수정-요청-%d차.json" % (m.group(1), n - 1)))
    except opt.OptionInput:
        return {}   # _regenerated 가 같은 요청서를 읽었으므로 오지 않는다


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


def _check_hops(rep, res, opts):
    """5.1절 행마다 홉 수 상한 칸을 4절 통과 조건과 2절 상한으로 다시 계산해 대조하고, 상한 처리 칸이 홉 수와 맞는지 본다.
    관문 4의 hop_limits[] 목록을 돌려준다."""
    rows = rep.rows("5.1")
    if not rows:
        return []
    have = [c for c in HOP_COLUMNS if af.norm(c) in rows[0][1]]
    res.missing += ["5.1절 CQ-구조 연결표의 '%s' 칸" % c for c in HOP_COLUMNS if c not in have]
    if len(have) < len(HOP_COLUMNS) or opts is None:
        return []
    conds, out = _conditions(rep), []
    for no, r in rows:
        cq = dri.cq_number(dri.pick(r, "CQ"))
        where = "5.1절 No.%s %s" % (no, cq or "(CQ 번호 없음)")
        limit, origin = opt.applied_limit(conds.get(cq, ""), opts.max_hops)
        want = opt.limit_cell(limit, origin)
        cell = dri.clean(dri.pick(r, "홉 수 상한")).replace("`", "")
        if _blank(cell):
            res.missing.append(where + " 홉 수 상한")
        elif cell != want:
            res.mismatches.append({"자리": where + " 홉 수 상한",
                                   "까닭": "4절 통과 조건과 2절 '%s' 값으로 다시 계산한 값은 '%s'인데 '%s'이다" % (opt.HOPS_ROW, want, cell)})
        path = dri.route(dri.pick(r, "응답 경로"))
        hops = dri.route_hops(path)
        written = dri.first_int(dri.pick(r, "홉 수"))
        if written is not None and hops is not None and written != hops:
            res.mismatches.append({"자리": where + " 홉 수", "까닭": "응답 경로의 관계 수는 %d인데 %d이다" % (hops, written)})
        handling = dri.clean(dri.pick(r, "상한 처리"))
        marks = [(m, n) for m, n in find_marks(handling) if m in HOP_MARKS]
        _check_handling(rep, res, where, cq, hops, limit, handling, marks)
        out.append({"cq": cq, "hops": hops, "limit": limit, "origin": origin, "handling": handling})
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
FILE_TOKEN = re.compile(r"^\S*\.(?:md|markdown|txt|csv|tsv|xlsx?|docx?|pdf|json|ya?ml|hwpx?)%s?(?:\s|$)" % PARTICLE, re.I)
PLACE_REST = re.compile(r"^(.+?)\s+(\d+)줄$")    # 원천 위치에서 문서 이름 뒤 '<테이블 또는 문서 종류 이름> <n>줄'


def place_document(place, names):
    """원천 위치 글이 names(원천 역할 문서 파일 이름) 가운데 어느 문서로 시작하는지 (그 파일 이름, 나머지 글). 없으면 None.
    문서 이름에 빈칸이 들 수 있으므로 첫 빈칸까지를 이름으로 읽지 않는다. 확장자를 붙인 이름과 뗀 이름 가운데 글이 그 이름과
    빈칸으로 시작하는 가장 긴 것을 고른다(결정 167). 확장자를 붙인 이름은 바로 뒤에 조사가 붙고 그 뒤가 빈칸이어도 받고
    조사는 나머지 글에서 뗀다(결정 242)."""
    text, best = dri.nfc(place or ""), None
    for name in names:
        for spelled in (name, os.path.splitext(name)[0]):
            if not (spelled and text.startswith(spelled)):
                continue
            tail = re.match(r"%s?(?=\s)" % PARTICLE if spelled == name else r"(?=\s)", text[len(spelled):])
            if tail is None:
                continue
            if spelled != name and FILE_TOKEN.match(text[len(spelled):].strip()):
                continue    # 확장자를 뗀 이름 뒤에 파일 이름 토막이 이어지면 조사가 붙어도 이름이 더 긴 다른 문서다('원천 구조 2.md')
            if best is None or len(spelled) > len(best[1]):
                best = (name, spelled, tail.end())
    return (best[0], text[len(best[1]) + best[2]:].strip()) if best else None


def source_mentioned(text, names):
    """글이 원천 역할 문서(names)를 가리키는가. 파일 이름(확장자 포함)이 글 어디에 있거나, 낱말 첫머리에서 시작하는 자리
    가운데 place_document 가 원천 위치로 읽는 자리(확장자를 뗀 이름 바로 뒤에 빈칸)가 있으면 가리킨다(결정 167·189)."""
    text = dri.nfc(text or "")
    if any(name in text for name in names):
        return True
    for name in names:
        stem = os.path.splitext(name)[0]
        at = text.find(stem) if stem else -1
        while at >= 0:
            if (at == 0 or not text[at - 1].isalnum()) and place_document(text[at:], names) is not None:
                return True
            at = text.find(stem, at + 1)
    return False


def place_fault(place, names):
    """원천 위치 글이 '<원천 문서 이름> <테이블 또는 문서 종류 이름> <n>줄' 형식이고 문서 이름이 names 가운데 하나면 None,
    아니면 까닭."""
    found = place_document(place, names)
    if found is None:
        return "원천 위치가 받은 원천 역할 문서(%s) 이름과 빈칸으로 시작하지 않는다" % ", ".join(names)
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


def _check_record(rep, res, opts, spec_cqs):
    if opts is None:
        return
    where0 = "%s절 원천 참고 기록" % RECORD_SECTION
    text = rep.section_text(RECORD_SECTION)
    if text is None:
        res.missing.append(where0)
        return
    rule = opt.SOURCE_USE[opts.source_use]     # 값마다의 동작은 값 표 칸으로 읽는다(결정 145·169)
    if not rule.reads_source:
        want = "해당 없음(원천 참고 범위 %d)" % opts.source_use
        body = [ln.strip().lstrip("-* ").strip() for ln in text.splitlines() if ln.strip()]
        if body != [want]:
            res.mismatches.append({"자리": where0, "까닭": "원천 참고 범위 %d에서는 '%s' 한 줄이어야 한다" % (opts.source_use, want)})
        return
    rows = rep.rows(RECORD_SECTION, "원천 판정")
    if not rows:
        if rule.asks_missing or not _says_none(text):
            res.missing.append(where0 + " 표")
        return
    lost = [c for c in RECORD_COLUMNS if af.norm(c) not in rows[0][1]]
    if lost:
        res.missing += ["%s 표의 '%s' 칸" % (where0, c) for c in lost]
        return
    design, sources = _design_elements(rep), source_documents(rep)
    excluded = {p for _, r in rep.rows("9.1") for p in cell_pieces(dri.pick(r, "항목"))}   # 조각으로 견준다(결정 188)
    seen = set()
    for no, r in rows:
        _check_record_row(rep, res, opts, no, r, spec_cqs, design, sources, excluded, seen)
    if rule.asks_missing:
        for kind, name in sorted(design - seen):
            res.missing.append("%s의 '%s %s' 행(원천 참고 범위 4는 모든 요소를 판정한다)" % (where0, kind, name))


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

def _check_identifiers(rep, res):
    """6.1절 식별 속성 칸(결정 198). 속성이 없으면 「없음(<까닭>)」으로 까닭을 적는다. 까닭이 없는 값은 어긋남이다."""
    for no, r in rep.rows("6.1"):
        cell = dri.clean(dri.pick(r, "식별 속성"))
        if dri.is_none(cell) or (dri.REASONED_NONE.match(cell) and not dri.reasoned_none(cell)):
            res.mismatches.append({"자리": "6.1절 No.%s '%s' 식별 속성" % (no, dri.clean(dri.pick(r, "개념"))),
                                   "까닭": "식별 속성이 없으면 '없음(<까닭>)'으로 까닭을 적는다(적힌 값 '%s')" % cell})


def check(rep, res):
    """관문 1·4 공통. hop_limits 목록을 돌려준다."""
    _check_round_cell(rep, res)
    _check_prev_report(rep, res)
    _check_identifiers(rep, res)
    opts = _options(rep, res)
    if opts is not None:
        _check_request_origins(rep, res, opts)
        _check_round_values(rep, res, opts)
        check_requested_options(rep, res, opts)
    _check_report_row(rep, res, opts)
    try:
        spec_cqs = list(dict.fromkeys(r.no for r in dri.read_cq_spec(rep) if r.no))
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        spec_cqs = []
    for kind, names in dri.spaced_name_clashes(rep):     # 관문 4가 공백을 빼고 견주므로 가를 수 없는 이름(결정 171)
        res.mismatches.append({"자리": "%s 이름 %s" % (kind, ", ".join("'%s'" % n for n in names)),
                               "까닭": "공백을 빼면 같은 이름이다. 정의 문서 등록 이름은 공백을 쓰지 않아 둘을 가를 수 없으므로 "
                                       "한쪽 이름을 바꾼다"})
    _check_name_separators(rep, res)
    _check_concept_cqs(rep, res, spec_cqs)
    _check_added_props(rep, res, source_documents(rep))
    _check_link_props(rep, res)
    _check_record(rep, res, opts, spec_cqs)
    return _check_hops(rep, res, opts)


def _check_link_props(rep, res):
    """7절 연결 속성 칸의 속성(양쪽)이 5.1절 사용 속성, 6.1절 식별 속성·대표 표시 속성, 6.3절 가운데 한 곳에 있는지 본다
    (결정 248). 어디에도 없으면 연결에만 쓰는 속성을 6.3절에 적지 않은 것이다."""
    own = {(dri.squeeze_name(c), dri.squeeze_name(p)) for c, p in rep.props(include_links=False)}   # 공백을 빼고 견준다(결정 171)
    for no, rel, pairs in rep.link_pairs():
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
    conds, out = _conditions(rep), []
    for _, r in rep.rows("5.1"):
        cq = dri.cq_number(dri.pick(r, "CQ"))
        hops = dri.route_hops(dri.route(dri.pick(r, "응답 경로")))
        limit, _ = opt.applied_limit(conds.get(cq, ""), opts.max_hops)
        if cq and hops is not None and hops > limit and dri.clean(dri.pick(r, "상한 처리")) == dri.NONE:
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
UNLISTED_CHOICES = ("CQ 아님", "명세에 더함", "이번 범위에서 제외된 CQ")   # ① 명세에 없는 물음(결정 192·246)
PATHLESS_CHOICES = ("경로 없음으로 둠", "고쳐서 경로를 만듦")      # ⑥ 경로 없는 필수 CQ(결정 194)
FIXED_CHOICES = {"원천 확인": ((SOURCE_CHOICES,), "뺌"), "홉 수 상한": (HOP_CHOICES, HOP_DEFAULT),
                 "명세에 없는 물음": ((UNLISTED_CHOICES,), "CQ 아님"), "경로 없는 필수 CQ": ((PATHLESS_CHOICES,), "경로 없음으로 둠")}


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


def choice_fault(item):
    """단계 끝 멈춤 항목의 선택지 이름 차례와 기본값이 정한 것과 맞지 않으면 까닭, 맞으면 None."""
    return labels_fault(item, "홉 수 상한" if str(item.get("key", "")).startswith("CQ:") else "원천 확인")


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
    joins = {}
    for _, r in rep.rows("7"):
        name = dri.clean(dri.pick(r, "관계"))
        src, dst = dri.clean(r.get("출발", "")), dri.clean(r.get("도착", ""))
        cell = dri.clean(dri.pick(r, "연결 속성"))
        sides = [x.strip() for x in re.split(r"\s*(?:=|↔|⇔)\s*", cell, 1)] if not dri.is_none(cell) else []
        pairs = {(src, sides[0]), (dst, sides[0])} if len(sides) == 1 else {(src, sides[0]), (dst, sides[1])} if sides else set()
        joins[name] = {(c, p) for c, p in pairs if c and p}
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
        value = opt.read_options(rep).source_use
    except opt.OptionRowError:
        value = None
    design = _design_elements(rep)
    required = dri.required_cqs(rep)
    for _, r, kind, name in record_rows(rep):
        marks = [(m, n) for m, n in find_marks(dri.pick(r, "처리")) if m in SOURCE_MARKS]
        shown = _element_text(kind, name)
        for mark, n in marks:       # 경로를 잃은 CQ 는 설계에서 빠진 요소에만 적는다(결정 178)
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
    conds = _conditions(rep)
    max_hops = opt.read_options(rep).max_hops if value is not None else opt.DEFAULT_MAX_HOPS
    for _, r in rep.rows("5.1"):
        for mark, n in find_marks(dri.pick(r, "상한 처리")):
            if mark not in HOP_MARKS:
                continue
            cq = dri.cq_number(dri.pick(r, "CQ"))
            limit, origin = opt.applied_limit(conds.get(cq, ""), max_hops)
            over.append("    %s: 경로 %s, 홉 수 %s, 상한 %s, %s" % (cq, route_text(dri.pick(r, "응답 경로")),
                                                            dri.clean(dri.pick(r, "홉 수")), opt.limit_cell(limit, origin),
                                                            _chosen(rep, n)))
    out = [("원천에 없어 고른 요소", picked), ("홉 수 상한을 넘은 질문", over)]
    if value is not None and opt.SOURCE_USE[value].reads_source:
        out.append(("원천을 참고한 요소", referred))
    return out
