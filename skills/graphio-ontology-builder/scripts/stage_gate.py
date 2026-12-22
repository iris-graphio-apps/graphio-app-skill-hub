#!/usr/bin/env python3
"""출구 관문. 생성 걸음 하나를 마친 설계 리포트가 그 걸음까지 지켜야 할 검사를 지나는지 판정만 한다.

    python3 scripts/stage_gate.py check <설계 리포트> --upto <걸음> [--furthest <걸음>] [--stop-file <파일>]
        [--definition <파일>] [--findings <파일>] [--last-confirmed <파일>] [--external] [--allow-input-change] [--json]
    python3 scripts/stage_gate.py list --md

check 는 첫 유효 걸음이 --upto 걸음과 같거나 앞이고 마지막 유효 걸음이 --upto 걸음과 같거나 뒤인 검사를 CHECKS 표
차례로 모두 돌린다. 파일은 하나도 쓰지 않는다. X-분석은 검증 분석 스크립트의 출력을 작업 폴더 밖 임시 폴더로 보내고
판정만 받은 뒤 그 폴더를 지운다. --furthest 는 지금까지 연 가장 뒤 걸음이고(기본은 --upto 걸음), 그보다 뒤 걸음이
소유한 칸(references/stage-contract.md 2.1절)에 뼈대 글이 아닌 글이 있으면 미리 채움으로 기록한다. 미리 채움은
판정을 바꾸지 않는다. 그 밖의 인자는 관문 1·2·4와 같은 뜻이다.

list --md 는 CHECKS 표를 정본(references/stage-contract.md) 3절의 Markdown 표로 낸다. 정본 3절은 이 출력을
stage_contract.py render 가 옮겨 적은 자동 생성 구역이다.

judge(report, upto, furthest=None, rep=None, res=None, args=None) 는 판정 결과 Verdict 를 돌려준다. 칸은 step(판정한
걸음), next(생성 차례에서 step 바로 다음 걸음, step 이 마지막이면 None), passed, checks(돈 검사 ID 차례 목록),
failed(걸린 검사마다 Failure(check, items). items 는 {"갈래": 빠짐·어긋남·멈춤·CQ 바뀜, "내용": 관문 결과 한 건}),
prefilled(미리 채운 칸마다 {"절", "칸", "행", "줄", "걸음"})다. rep·res 를 주면 그 리포트와 관문 결과에 더해
판정한다(관문 1이 이렇게 부른다).

pause_file(report, gate, after, nxt, work, name) 은 progress.py start 가 출구 관문을 지난 경계에서 멈출 때 부른다. 경계 멈춤
파일 <이름>-멈춤-bd-<seq>.json 을 작업 폴더에 쓴다. 칸은 지금 멈춤 질문 파일 칸에 boundary({after, next}), gate(관문 결과),
inputs_sha12(설계 리포트 입력 확인 값 묶음에서 출처가 「스킬 기본」인 가이드 행을 뺀 것)를 더한 것이고, 물을 항목은 없다
(18 설계 문서 5.4절).

종료 코드: 0 통과, 1 걸림, 2 인자·입력 잘못(설계 리포트를 읽지 못함 등, GATE_INPUT. 멈춤에 코드가 따로 있으면 그 코드),
3 단계 계약 표나 구조 패턴 문서·관계 설정 가이드의 표가 맞지 않음(SKILL_VERSION_MISMATCH), 그 밖의 스킬 쪽 실패.
"""
import sys

sys.dont_write_bytecode = True  # 판정만 하는 관문이라 스크립트 폴더에도 바이트코드를 남기지 않는다
if __name__ == "__main__":  # check_design_report 가 이 모듈을 부르므로, 스크립트로 돌 때 두 번 읽히지 않게 한다
    sys.modules.setdefault("stage_gate", sys.modules[__name__])

import argparse
import collections
import json
import os
import re
import shutil
import subprocess
import tempfile
import types

import stage_contract as sc
if __name__ == "__main__":
    sc.stop_if_broken(sys.argv[1:])  # check_design_report 가 불러올 때 단계 계약 표를 읽으므로 표가 깨졌으면 그 앞에서 종료 3
import check_design_report as cdr
import design_report_index as dri
import definition_index as di
import option_gate as og
import principle_gate as pg

HERE = os.path.dirname(os.path.abspath(__file__))
SKELETON = os.path.join(HERE, "..", "assets", "design-report-skeleton.md")
CONVERTER = os.path.join(HERE, "..", "..", "graphio-ontology-converter")
TYPE_MARKS_EXTRA = ("대상 하나의 값", "맞는 패턴 없음")   # 구조 패턴 이름 밖의 CQ 유형 표지(뼈대 5.2절 글머리)
USES = ("조건", "답")
KINDS = ("대상", "값", "잇는 값")
QUOTE = re.compile(r"「([^」]*)」")
BUNDLE_PAIR = re.compile(r"^(.+?)\s*↔\s*(.+)$")
BUNDLE_OUT = re.compile(r"^제외\(9\.1절 No\.\s*(\d+)\)$")
PROP_FORM = re.compile(r"^(.+?)\s+·\s+(.+)$")
LINK_PIECE = re.compile(r"^관계:\s*(.+)$")
PATH_SPLIT = re.compile(r"\s+→\s+")
NO_PATH = re.compile(r"^%s\(사유:\s*.+\)$" % re.escape(dri.NO_PATH))
SECTION_LEVEL = ("모든 칸", "모든 행", "행", "표")

Check = collections.namedtuple("Check", "first last id looks rule run")
Failure = collections.namedtuple("Failure", "check items")
Verdict = collections.namedtuple("Verdict", "step next passed checks failed prefilled")


class StageInputError(Exception):
    """인자가 잘못되었다(종료 코드 2)."""


# ── 검사 몸통 ──────────────────────────────────────────────────────────────────
# 검사 함수는 (rep, res, args) 를 받는다. 기존 관문의 판정 함수를 그대로 부르고, 새 검사만 여기서 쓴다.

def _spec_rows(rep):
    try:
        return dri.read_cq_spec(rep)
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return None


def _items(rep, res, count=False):
    """5.4절 항목 분해표의 행. 표가 없으면 None 이고, count 이면 빠짐 한 건을 센다(V-CQ행만 센다)."""
    try:
        return rep.item_rows()
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        if count:
            res.missing.append(e.detail)
        return None


def _squeeze(text):
    return re.sub(r"\s+", "", text or "")


def _cq_texts(rep):
    """4절 CQ 번호마다 [(질문 원문, 답 요소)]."""
    out = {}
    for _, row in rep.rows("4"):
        no = dri.cq_number(dri.pick(row, "CQ 번호"))
        if no:
            out.setdefault(no, []).append((dri.pick(row, "질문 원문"), dri.pick(row, "답 요소")))
    return out


def _quoted_in(word, texts):
    return any(_squeeze(word) in _squeeze(t) for t in texts)


def r_info(rep, res, args):
    cdr.check_info_rows(rep, res)
    og.check_round_rows(rep, res)


def r_cq_spec(rep, res, args):
    if cdr.check_cq_spec(rep, res):
        cdr.check_cq_quotes(rep, res)


def v_cq_rows(rep, res, args):
    cdr.check_row_numbers(rep, res, "5.1", "5.4")
    spec = _spec_rows(rep)
    items = _items(rep, res, count=True)
    if spec is None or items is None:
        return
    excluded = {dri.cq_number(dri.pick(r, "항목")) for _, r in dri.excluded_cq_rows(rep)} - {None}
    have = {"5.1": rep.cq_keys("5.1"), "5.4": {row.cq for row in items}}
    for no in sorted({r.no for r in spec if r.no} - excluded):
        for sec in ("5.1", "5.4"):
            if no not in have[sec]:
                res.missing.append("%s절 %s 행(4절 CQ 명세의 CQ)" % (sec, no))


def v_item_cells(rep, res, args):
    items = _items(rep, res)
    if items is None:
        return
    answered = set()
    for row in items:
        for col, allowed in (("쓰임", USES), ("요소 종류", KINDS)):
            if row.cells[col] not in allowed:
                res.mismatch("5.4절 No.%s %s" % (row.no, col), row.cells[col], " / ".join(allowed))
        if row.cells["쓰임"] == "답":
            answered.add(row.cq)
    for cq in sorted({row.cq for row in items if row.cq} - answered):
        res.missing.append("5.4절 %s 의 '답' 항목" % cq)


def v_relation_words(rep, res, args):
    items = _items(rep, res)
    if items is None:
        return
    texts = _cq_texts(rep)
    for row in items:
        cell = row.cells["관계 표현"]
        words = QUOTE.findall(cell)
        if not words:
            if cell != "없음":
                res.mismatch("5.4절 No.%s 관계 표현" % row.no, cell, "「<낱말>」 / 없음")
            continue
        for word in words:
            if not _quoted_in(word, [q for q, _ in texts.get(row.cq, [])]):
                res.mismatches.append({"자리": "5.4절 No.%s 관계 표현" % row.no,
                                       "까닭": "「%s」가 %s 의 4절 질문 원문에 없다" % (word, row.cq)})


def v_type_marks(rep, res, args):
    marks = set(pg.pattern_names()) | set(TYPE_MARKS_EXTRA)
    texts = _cq_texts(rep)
    for no, row in rep.rows("5.2"):
        cell = dri.clean(dri.pick(row, "CQ 유형 표지"))
        cq = dri.cq_number(dri.pick(row, "CQ"))
        mark = re.split(r"[(（]", cell, 1)[0].strip()
        if mark not in marks:
            res.mismatch("5.2절 No.%s CQ 유형 표지" % no, mark, " / ".join(sorted(marks)))
        for word in QUOTE.findall(dri.bare(dri.pick(row, "CQ 유형 표지"))):
            if not _quoted_in(word, [t for pair in texts.get(cq, []) for t in pair]):
                res.mismatches.append({"자리": "5.2절 No.%s CQ 유형 표지" % no,
                                       "까닭": "근거 낱말 「%s」가 %s 의 4절 질문 원문이나 답 요소에 없다" % (word, cq)})


def c_bundles(rep, res, args):
    items = _items(rep, res)
    if items is None:
        return
    concepts = {dri.squeeze_name(c) for c in rep.col("6.1", "개념")}
    excluded = {str(no) for no, _ in rep.rows("9.1")}
    for row in items:
        cell, real = row.cells["묶은 개념"], row.cells["실현"]
        where = "5.4절 No.%s 묶은 개념" % row.no
        out, pair = BUNDLE_OUT.match(cell), BUNDLE_PAIR.match(cell)
        if out:
            if out.group(1) not in excluded:
                res.mismatches.append({"자리": where, "까닭": "9.1절 No.%s 행이 없다" % out.group(1)})
            if not dri.is_none(real):
                res.mismatch("5.4절 No.%s 실현" % row.no, real, dri.NONE)
            continue
        names = pair.groups() if pair else (cell,)
        lost = [n for n in names if dri.squeeze_name(dri.clean(n)) not in concepts]
        if lost:
            res.mismatches.append({"자리": where, "까닭": "6.1절에 없는 개념이다: %s" % ", ".join(lost)})
        if row.cells["요소 종류"] == "대상" and dri.squeeze_name(dri.clean(real)) != dri.squeeze_name(dri.clean(cell)):
            res.mismatch("5.4절 No.%s 실현" % row.no, real, cell)


def _conditions(rep, res):
    try:
        return dri.conditions(rep)
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return None     # 5.4절을 읽지 못한 것은 V-CQ행이 센다


BIND_RULE = ("조건이 다른 개념의 개체 하나를 부르면 그 조건 값을 그 개념에 묶고, 답이 그 개념 밖에 있으면 그 개념과 답 개념을 "
             "잇는 값 항목을 둔다(SKILL.md ③, 관계 설정 가이드 1장)")


def c_condition_binding(rep, res, args):
    conds = _conditions(rep, res)
    if conds is None:
        return
    marked = {}
    for c in conds:
        if c.unsure:
            marked.setdefault(dri.word_key(c.word), c.row.no)
    for c in conds:
        bound = dri.clean(c.row.cells["묶은 개념"])
        if c.unsure:
            if c.how == "이름":
                res.mismatches.append({"자리": "5.4절 No.%s 항목" % c.row.no,
                                       "까닭": "조건 낱말 「%s」가 6.1절 개념 %s 의 이름이다. 이름이 같은 조건 낱말은 묻지 않고 그 "
                                               "개념에 묶으므로 '%s' 표시를 지우고 묶은 개념을 %s 로 둔다. %s"
                                               % (c.word, c.named, dri.CONDITION_UNSURE, c.named, BIND_RULE)})
            elif c.how == "식별":     # 작업목록 33-19: 식별 신호로 알아보는 낱말도 묻지 않는다
                res.mismatches.append({"자리": "5.4절 No.%s 항목" % c.row.no,
                                       "까닭": "조건 낱말 「%s」는 조건 항목 No.%s 에서 개념 %s 의 식별 속성으로 실현했다. 단계 끝 검사가 그 "
                                               "개념을 부른 것으로 알아보므로 묻지 않고 '%s' 표시를 지우고 묶은 개념을 %s 로 둔다. %s"
                                               % (c.word, c.by, c.named, dri.CONDITION_UNSURE, c.named, BIND_RULE)})
            continue
        if dri.word_key(c.word) in marked:
            res.mismatches.append({"자리": "5.4절 No.%s 항목" % c.row.no,
                                   "까닭": "같은 조건 낱말 「%s」의 조건 항목 No.%s 에 '%s' 표시가 있다. 같은 낱말은 ⑥ 개별 확인 항목 "
                                           "'%s:%s' 하나로 묻으므로 이 행 항목 칸 끝에도 표시를 단다"
                                           % (c.word, marked[dri.word_key(c.word)], dri.CONDITION_UNSURE,
                                              dri.CONDITION_HEAD, c.word)})
            continue
        if c.named is None or dri.word_key(bound) == dri.word_key(c.named):
            continue
        why = ("6.1절 개념 %s 의 이름이다" % c.named if c.how == "이름"
               else "조건 항목 No.%s 에서 개념 %s 의 식별 속성으로 묶은 낱말이다" % (c.by, c.named))
        res.mismatches.append({"자리": "5.4절 No.%s 묶은 개념" % c.row.no,
                               "까닭": "조건 낱말 「%s」는 %s. 이 행은 그 조건 값을 %s 에 묶었다. %s. 같은 조건 낱말이 어느 개념의 "
                                       "개체인지 정하지 못하면 그 낱말의 조건 항목 모두에 '%s' 표시를 달아 ⑥에서 묻는다"
                                       % (c.word, why, bound, BIND_RULE, dri.CONDITION_UNSURE)})


def c_concept_cqs(rep, res, args):
    cdr.check_row_numbers(rep, res, "6.1")
    if cdr.has_cq_spec(rep):
        cdr.check_cq_refs(rep, res, sections=("6.1",))
    og.check_concept_cqs(rep, res)


def c_unlisted(rep, res, args):
    if cdr.has_cq_spec(rep):
        cdr.check_unlisted_rows(rep, res)


def p_realized(rep, res, args):
    items = _items(rep, res)
    if items is None:
        return
    try:
        rows = {dri.squeeze_name_key(r.key) for r in rep.constraint_rows()}
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        rows = None   # 6.4절을 읽지 못한 것은 P-속성제약이 센다
    for row in items:
        if row.cells["요소 종류"] != "값" or BUNDLE_OUT.match(row.cells["묶은 개념"]):
            continue
        m = PROP_FORM.match(row.cells["실현"])
        if not m:
            res.mismatch("5.4절 No.%s 실현" % row.no, row.cells["실현"], "<개념> · <속성>")
        elif rows is not None and dri.squeeze_name_key((m.group(1), m.group(2))) not in rows:
            res.mismatches.append({"자리": "5.4절 No.%s 실현" % row.no,
                                   "까닭": "6.4절에 '%s › %s' 행이 없다" % (m.group(1), m.group(2))})


def p_naming(rep, res, args):
    have = {dri.squeeze_name(dri.clean(dri.pick(r, "개념"))) for _, r in rep.rows("6.2")}
    for name in rep.col("6.1", "개념"):
        if dri.squeeze_name(name) not in have:
            res.missing.append("6.2절 '%s' 행" % name)


def l_realized(rep, res, args):
    items = _items(rep, res)
    if items is None:
        return
    rels = {dri.squeeze_name(dri.clean(dri.pick(r, "관계"))) for _, r in rep.rows("7")}
    for row in items:
        if row.cells["요소 종류"] != "잇는 값" or BUNDLE_OUT.match(row.cells["묶은 개념"]):
            continue
        real = row.cells["실현"]
        if NO_PATH.match(real):
            continue
        pieces = [LINK_PIECE.match(p) for p in PATH_SPLIT.split(real)]
        if not all(pieces):
            res.mismatch("5.4절 No.%s 실현" % row.no, real,
                         "관계:<관계 이름> / 관계:<A> → 관계:<B> / %s(사유: <미응답 사유>)" % dri.NO_PATH)
            continue
        lost = [m.group(1) for m in pieces if dri.squeeze_name(m.group(1)) not in rels]
        if lost:
            res.mismatches.append({"자리": "5.4절 No.%s 실현" % row.no,
                                   "까닭": "7절에 없는 관계다: %s" % ", ".join(lost)})


def _reach(start, edges):
    """edges(대조 글자 짝)를 따라 start 에서 닿는 개념 대조 글자 집합."""
    seen, todo = {start}, [start]
    while todo:
        here = todo.pop()
        for a, b in edges:
            for x, y in ((a, b), (b, a)):
                if x == here and y not in seen:
                    seen.add(y)
                    todo.append(y)
    return seen


def l_condition_paths(rep, res, args):
    conds, items = _conditions(rep, res), _items(rep, res)
    if conds is None or items is None:
        return
    key = dri.word_key
    pathless = {dri.cq_number(dri.pick(r, "CQ")) for _, r in rep.rows("5.1")
                if dri.clean(dri.pick(r, "응답 경로")).startswith(dri.NO_PATH)}
    ends = {key(dri.clean(dri.pick(r, "관계"))): (key(dri.clean(r.get("출발", ""))), key(dri.clean(r.get("도착", ""))))
            for _, r in rep.rows("7")}
    by_cq = {}
    for row in items:
        by_cq.setdefault(row.cq, []).append(row)
    for c in conds:
        bound = dri.clean(c.row.cells["묶은 개념"])
        if not (c.unsure or c.named) or c.row.cq in pathless:
            continue
        if not c.unsure and key(bound) != key(c.named):
            continue    # 다른 개념에 접은 조건은 C-조건묶음이 짚는다
        edges, answers = [], {}
        for row in by_cq.get(c.row.cq, []):
            cell = dri.clean(row.cells["묶은 개념"])
            if not cell or cell.startswith(dri.BOUND_OUT):
                continue
            if row.cells["요소 종류"] == "잇는 값":
                pair = BUNDLE_PAIR.match(cell)
                if pair:
                    edges.append((key(pair.group(1)), key(pair.group(2))))
                for piece in PATH_SPLIT.split(row.cells["실현"]):
                    m = LINK_PIECE.match(piece.strip())
                    if m and key(m.group(1)) in ends:
                        edges.append(ends[key(m.group(1))])
            elif row.cells["쓰임"] == "답":
                answers.setdefault(key(cell), cell)
        lost = [name for k, name in answers.items() if k not in _reach(key(bound), edges)]
        if lost:
            res.mismatches.append({"자리": "5.4절 No.%s(%s 조건 항목)" % (c.row.no, c.row.cq),
                                   "까닭": "조건 낱말 「%s」를 묶은 %s 와 답 개념 %s 를 잇는 값 항목이 %s 에 없다. 그 CQ에 '%s ↔ <답 개념>' "
                                           "잇는 값 항목을 두고 관계 설정 가이드 1장대로 관계를 만들거나 실현 칸과 5.1절 응답 경로에 "
                                           "'%s(사유: <미응답 사유>)'를 적는다. %s"
                                           % (c.word, bound, ", ".join(lost), c.row.cq, bound, dri.NO_PATH, BIND_RULE)})


def l_relations(rep, res, args):
    cdr.check_row_numbers(rep, res, "7")
    pg.check_relation_types(rep, res)
    if cdr.has_cq_spec(rep):
        cdr.check_cq_refs(rep, res, sections=("7",))


def p_properties(rep, res, args):
    cdr.check_row_numbers(rep, res, "6.4")
    pg.check_property_rows(rep, res)


def l_record(rep, res, args):
    cdr.check_row_numbers(rep, res, "6.5")
    og.check_record(rep, res, ("관계", "연결 키"), shape=False)


def l_link_props(rep, res, args):
    og.check_link_props(rep, res)
    pg.check_link_property_rows(rep, res)


def l_hops(rep, res, args):
    limits = og.check_hops(rep, res)
    if hasattr(res, "hop_limits"):
        res.hop_limits = limits


def w_cq_values(rep, res, args):
    if not dri.has_cq_hash(rep):
        return
    for no, kind, kept, now in dri.cq_hash_diff(rep):
        res.cq_changes.append({"cq": no, "갈래": kind})
        res.mismatch("4절 CQ %s 확인 값" % no, kept, now)


def w_exit(rep, res, args):
    cdr.check_confirm_result(rep, res, args)
    cdr.check_confirm_log(rep, res)
    cdr.check_guide_answers(rep, res)
    pg.check_human_approvals(rep, res)


def _definition(rep, args):
    if getattr(args, "definition", None):
        return args.definition
    own = rep.info_path("정의 문서")
    return rep.resolve(own) if own else None


def d_document(rep, res, args):
    path = _definition(rep, args)
    if not path or not os.path.exists(path):
        res.missing.append("정의 문서(문서 정보 표 '정의 문서' 행의 파일)")
        return
    run = subprocess.run([sys.executable, "-B", os.path.join(HERE, "check_design_doc.py"), path, "--skill-made"],
                         capture_output=True, text=True)
    if run.returncode:
        res.mismatches.append({"자리": "정의 문서 %s" % path,
                               "까닭": "정의 문서 검사기(check_design_doc.py --skill-made)의 종료 코드가 %d이다\n%s"
                                       % (run.returncode, run.stdout + run.stderr)})


def d_match(rep, res, args):
    path = _definition(rep, args)
    if not path or not os.path.exists(path):
        return   # 없는 정의 문서는 D-정의문서가 센다
    idx = di.DefinitionIndex(di.read_text(path).splitlines())
    for row in dri.design_diff(rep, idx):
        res.mismatches.append({"자리": "%s %s" % (row["종류"], row["대상 키"]),
                               "까닭": "설계 리포트와 정의 문서가 다르다(%s)" % row["갈래"]})
    cdr.check_title_marks(rep, res, idx)
    pg.check_definition_rows(rep, res, idx)


def d_sentences(rep, res, args):
    path = _definition(rep, args)
    if not path or not os.path.exists(path):
        return   # 없는 정의 문서는 D-정의문서가 센다
    idx = di.DefinitionIndex(di.read_text(path).splitlines())
    for f in pg.sentence_faults(rep, idx):
        side, other = ("정방향", "역방향") if f.direct == dri.REPORT_DIRECTS[0] else ("역방향", "정방향")
        hidden = "".join(" 첫 문장에서 표지 '%s' 글자는 %s 틀 표지 '%s' 안에만 있다." % (m, other, o)
                         for m, o in dict.fromkeys(f.hidden))
        lack = "가운데 표지로 센 것이 없다." + hidden + " 다른 방향 표지 구간 안의 글자는 표지로 세지 않았다." if hidden \
            else "가운데 하나가 없다."
        res.mismatches.append({"자리": "%s 설명 첫 문장" % f.relation.location(),
                               "까닭": "첫 문장('%s')에 관계유형 '%s'의 %s 틀 표지(%s) %s 첫 문장을 그 관계유형의 "
                                       "%s 틀로 쓴다. 정방향 관계는 정방향 틀의 A에 출발 개념, B에 도착 개념을 넣은 문장이고, 역방향 "
                                       "관계는 '{도착 개념}에서 {역방향 틀}을(를) 찾는다.'다. 관계 이름에 역할 말을 썼으면 그 자리에 역할 "
                                       "말을 넣는다(관계 설정 가이드 3.2 표·6장)"
                                       % (f.sentence, f.kind, side, ", ".join("'%s'" % m for m in f.marks), lack, side)})


def d_filled(rep, res, args):
    for _, row in rep.rows("6.1"):
        cell = dri.clean(dri.pick(row, "대표 표시 속성"))
        if cell.startswith(dri.PENDING):
            res.mismatches.append({"자리": "6.1절 %s 대표 표시 속성" % dri.clean(dri.pick(row, "개념")),
                                   "까닭": "'%s'가 남았다" % dri.PENDING})
    span = dri.section_span(rep, "10")
    if span and any(dri.PENDING in ln for ln in rep.lines[span[0]:span[1]]):
        res.mismatches.append({"자리": "10절", "까닭": "'%s'가 남았다" % dri.PENDING})


def _gate_args(rep, args):
    """관문 4 인자. check 명령이 받지 않은 인자는 관문 4의 기본값이다."""
    base = dict(definition=_definition(rep, args), findings=None, last_confirmed=None, external=False,
                allow_input_change=False, envelope=None, stop_file=None, diff=None)
    base.update({k: v for k, v in vars(args).items() if v is not None} if args is not None else {})
    base["definition"] = _definition(rep, args)
    return types.SimpleNamespace(**base)


def x_after_verify(rep, res, args):
    gate = _gate_args(rep, args)
    if not gate.definition:
        raise cdr.InputStop("검증 분석 앞 단계 끝 검사에 대조할 정의 문서가 없다", detail="--definition")
    cdr.check_after_verify(rep, res, gate)
    cdr.check_summary_vs_log(rep, res, carry=True)
    cdr.check_pattern_basis(rep, res, "검증뒤")
    cdr.check_personal_data(rep, res)


def x_analysis(rep, res, args):
    definition, verify = _definition(rep, args), rep.info_path("검증 리포트")
    if not definition or not verify:
        res.missing.append("문서 정보 표 '정의 문서'·'검증 리포트' 행의 파일")
        return
    argv = [sys.executable, "-B", os.path.join(HERE, "analyze_findings.py"), definition, rep.resolve(verify),
            "--converter", os.path.normpath(CONVERTER), "--manual-checked", "--design-report", rep.path, "--json"]
    cqs = [rep.resolve(p) for p in rep.info_paths("CQ 문서")]
    if cqs:
        argv += ["--cq"] + cqs
    for line in dri.spec_lines(rep, dri.BASIS_HEAD):
        for grade in dri.basis_grades(line):
            argv += ["--required-grade", grade]
    out = tempfile.mkdtemp(prefix="stage-gate-")
    try:
        run = subprocess.run(argv + ["-o", os.path.join(out, "검증-분석-결과.md")], capture_output=True, text=True)
    finally:
        shutil.rmtree(out, ignore_errors=True)
    if run.returncode:
        res.mismatches.append({"자리": "검증 분석 결과 다시 계산하기",
                               "까닭": "검증 분석 스크립트(analyze_findings.py)의 종료 코드가 %d이다\n%s"
                                       % (run.returncode, run.stdout + run.stderr)})


def _plain(fn):
    return lambda rep, res, args: fn(rep, res)


def _cdr(name):
    """check_design_report 의 판정 함수. 그 모듈이 이 모듈을 부르는 도중이라 이름은 부를 때 찾는다."""
    return lambda rep, res, args: getattr(cdr, name)(rep, res)


# ── 검사 목록(정본 3절). 표 차례가 실행 차례다 ─────────────────────────────────

CHECKS = (
    Check("roles", "verify", "R-문서정보", "문서 정보 표의 행, 차수 칸과 앞 차수 설계 리포트 행",
          "행마다 값이 있다. 옛 '자료 등급' 행은 읽지 않는다. 차수 칸이 파일 이름의 차수와 같다", r_info),
    Check("roles", "describe", "R-설계단계", "문서 정보 표 `리포트 판`", "'설계 단계'다", _cdr("check_report_stage")),
    Check("roles", "review", "R-정의없음", "정의 문서", "아직 없다", _cdr("check_definition_absent")),
    Check("roles", "verify", "R-개인정보", "리포트의 모든 줄", "개인정보 패턴이 없다", _cdr("check_personal_data")),
    Check("roles", "verify", "R-새입력", "`<N-1>차` 수정 계획서의 새 입력과 3절 행",
          "새 입력 No.마다 3절 행이 같은 파일을 가리킨다", _cdr("check_new_inputs")),
    Check("roles", "verify", "R-12절정한쪽", "12절 이번 차수 행", "'확인 대기'가 아닌 행의 정한 쪽이 정해진 값이다",
          _cdr("check_decided_by")),
    Check("roles", "verify", "R-미기재", "'정의 문서 작성 뒤 기재'가 있는 자리",
          "10절, 13절, 6.1절 대표 표시 속성 칸 밖에 없다", _cdr("check_pending_places")),
    Check("roles", "verify", "R-CQ명세", "4절 칸, 질문 원문 인용, 건수 줄",
          "칸이 모두 차고, 인용이 CQ 문서에 글자 그대로 있고, 건수 줄이 센 수와 같다", r_cq_spec),
    Check("roles", "verify", "R-기준줄", "4절 필수 CQ 기준 줄", "줄이 하나이고 정한 표기를 따른다",
          lambda rep, res, args: cdr.check_basis_line(rep, res, gate=True)),
    Check("roles", "verify", "R-옵션행", "2절 옵션 두 행과 출처, 문서 정보 표 '원천 대조 보고서' 행",
          "`design_options` 규칙과 같다", _plain(og.check_option_rows)),
    Check("roles", "verify", "R-입력해시", "입력 확인 값 묶음, 문서 정보 표 경로 행과 3절 입력 행의 경로",
          "묶음이 있으면 3절 입력 No.마다 지금 파일 해시와 같다. 출처가 「스킬 기본」인 가이드 행은 빼고 견준다. "
          "상대 경로는 작업 폴더 기준으로 열린다",
          lambda rep, res, args: cdr.check_input_hashes(rep, res, skip=cdr.skill_default_labels(rep))),
    Check("values", "verify", "V-CQ행", "4절 CQ마다 5.1절 행과 5.4절 행",
          "9.1절 '이번 범위에서 제외된 CQ' 밖의 4절 CQ가 5.1절과 5.4절에 빠짐없이 있다. 두 절의 No.가 표 차례대로 1부터 빈 번호 "
          "없이 이어진다", v_cq_rows),
    Check("values", "verify", "V-분해칸", "5.4절 쓰임·요소 종류",
          "쓰임은 `조건`·`답`, 요소 종류는 `대상`·`값`·`잇는 값` 가운데 하나다. CQ마다 `답` 항목이 하나 이상 있다. "
          "값 하나를 답으로 내는 항목은 `답`·`값` 이다", v_item_cells),
    Check("values", "verify", "V-관계표현", "5.4절 관계 표현",
          "`「<낱말>」` 이면 그 낱말이 그 CQ의 4절 질문 원문 안에 있다. 아니면 `없음` 이다", v_relation_words),
    Check("values", "verify", "V-유형표지", "5.2절 CQ 유형 표지와 근거 낱말",
          "표지가 구조 패턴 이름, '대상 하나의 값', '맞는 패턴 없음' 가운데 하나이고, 근거 낱말이 그 CQ의 질문 원문이나 "
          "답 요소 안에 있다", v_type_marks),
    Check("concepts", "verify", "C-묶음보존", "5.4절 묶은 개념, 대상·뺀 항목의 실현",
          "모든 행이 6.1절 개념 이름, `<개념> ↔ <개념>`, `제외(9.1절 No.<n>)` 가운데 하나이고 가리키는 대상이 있다. "
          "대상 항목의 실현은 묶은 개념과 같고 뺀 항목의 실현은 '해당 없음'이다", c_bundles),
    Check("concepts", "verify", "C-조건묶음", "5.4절 `조건` 항목의 조건 낱말(항목 칸 첫 괄호 앞 글)과 묶은 개념, 끝 표시 "
          "`가리키는 개념 확인 필요`",
          "조건 낱말이나 그 끝 낱말들이 6.1절 개념 이름이면, 또는 같은 조건 낱말의 다른 조건 항목을 한 개념의 식별 속성으로 "
          "실현했으면 묶은 개념이 그 개념이다. 표시한 행의 조건 낱말은 개념 이름도 아니고 한 개념의 식별 속성으로 실현한 "
          "낱말도 아니며, 같은 조건 낱말의 조건 항목은 모두 표시를 달거나 모두 달지 않는다", c_condition_binding),
    Check("concepts", "verify", "C-근거CQ", "6.1절 근거 CQ와 No.",
          "4절 번호를 가리킨다. No.가 표 차례대로 1부터 빈 번호 없이 이어진다", c_concept_cqs),
    Check("concepts", "verify", "C-정의근거", "6.1절 정의 근거", "칸이 차고 정한 표기를 따른다",
          _plain(pg.check_concept_basis)),
    Check("concepts", "verify", "C-원천기록", "6.5절 원천 참고 기록의 절 모양과 개념 행",
          "`_check_record` 가운데 절·표 모양, 정해진 값 밖 요소 종류의 행, 개념 행을 보는 부분과 같다. 속성 행은 "
          "`P-원천기록`, 관계·연결 키 행은 `L-원천기록` 이 본다", lambda rep, res, args: og.check_record(rep, res, ("개념",))),
    Check("concepts", "verify", "C-명세밖행", "12절 명세 밖 물음 행, 4절 비고, 9.1절 제외 CQ 행", "서로 하나씩 가리킨다",
          c_unlisted),
    Check("concepts", "verify", "C-이름", "6.1절 개념 이름, 속성 이름, 7절 관계 이름",
          "공백을 빼면 같은 이름이 없고, 12절 대상 구분 글자가 들지 않았다", _plain(og.check_names)),
    Check("properties", "verify", "P-실현", "5.4절 `값` 항목의 실현", "`<개념> · <속성>` 이고 6.4절에 그 행이 있다",
          p_realized),
    Check("properties", "verify", "P-속성제약", "6.4절 칸과 닫힌 값, 밝힌 속성마다 6.4절 행",
          "5.1 사용 속성, 6.1 식별 속성, 6.3절이 밝힌 속성까지 본다. 연결 속성은 `L-연결속성` 이 본다. 6.4절 No.가 표 차례대로 "
          "1부터 빈 번호 없이 이어진다", p_properties),
    Check("properties", "verify", "P-식별속성", "6.1절 식별 속성", "`_check_identifiers` 와 같다",
          _plain(og.check_identifiers)),
    Check("properties", "verify", "P-추가속성", "6.3절 요구 근거", "원천 역할 문서가 아니다", _plain(og.check_added_props)),
    Check("properties", "verify", "P-명명근거", "6.2절", "6.1절 개념마다 6.2절 행이 있다", p_naming),
    Check("properties", "verify", "P-원천기록", "6.5절 속성 행", "`_check_record` 가운데 속성 행을 보는 부분과 같다",
          lambda rep, res, args: og.check_record(rep, res, ("속성",), shape=False)),
    Check("relations", "verify", "L-실현", "5.4절 `잇는 값` 항목의 실현",
          "`관계:<이름>` 이나 `→` 로 이은 `관계:<A> → 관계:<B>` 이고 각 관계가 7절에 있거나, "
          "`경로 없음(사유: …)` 이다. 관계의 차례가 5.1절 응답 경로와 같은지는 보지 않는다", l_realized),
    Check("relations", "verify", "L-조건경로", "5.4절에서 개념을 부른 `조건` 항목과 표시한 `조건` 항목, 같은 CQ의 `잇는 값` "
          "항목과 그 실현 관계",
          "묶은 개념에서 그 CQ의 답 개념(`답` 항목 가운데 대상·값의 묶은 개념)까지 `잇는 값` 항목의 두 개념과 실현 관계의 "
          "출발·도착으로 이어진다. 5.1절 응답 경로가 `경로 없음`인 CQ는 보지 않는다", l_condition_paths),
    Check("relations", "verify", "L-관계", "7절 No.·관계유형·뜻 근거·근거 CQ",
          "`_check_relations` 와 같고, 7절 근거 CQ가 4절 번호를 가리킨다. No.가 표 차례대로 1부터 빈 번호 없이 이어진다",
          l_relations),
    Check("relations", "verify", "L-방향", "7절 방향과 5.1절 응답 경로", "`_check_directions` 와 같다",
          _plain(pg.check_directions)),
    Check("relations", "verify", "L-짝", "7절에서 같은 연결(두 개념과 두 연결 속성)을 잇는 관계(짝 관계)",
          "정방향 관계와 역방향 관계가 하나씩까지이고 둘의 출발·도착 자리와 관계유형이 같다. 출발과 도착을 맞바꿔 같은 연결을 "
          "잇는 관계도 같은 연결로 센다. `_check_pairs` 와 같다", _plain(pg.check_pairs)),
    Check("relations", "verify", "L-이름", "7절 관계 이름",
          "글자까지 겹치는 이름이 없다. 방향이 `UNIDIRECTIONAL` 이면 공백을 뺀 이름이 `<출발 개념>_`, `REVERSE_DIRECTIONAL` 이면 "
          "`<도착 개념>_` 으로 시작하고 뒤에 글자가 있다. 방향 근거가 12절과 맞는 사람 표기인 관계와 방향이 두 값 밖인 관계는 "
          "이름 틀을 보지 않는다", _plain(og.check_relation_names)),
    Check("relations", "verify", "L-연결속성", "7절 연결 속성 칸, 연결 속성의 6.4절 행",
          "`_check_link_props` 와 `P-속성제약` 의 연결 속성 부분이다", l_link_props),
    Check("relations", "verify", "L-홉수", "5.1절 홉 수 상한·상한 처리", "`_check_hops` 와 같다", l_hops),
    Check("relations", "verify", "L-연결근거", "7절 연결 키의 근거", "`check_join_sources` 와 같다",
          _cdr("check_join_sources")),
    Check("relations", "verify", "L-원천기록", "6.5절 관계·연결 키 행, 6.5절 No.",
          "`_check_record` 가운데 관계·연결 키 행을 보는 부분과 같다. No.가 표 차례대로 1부터 빈 번호 없이 이어진다", l_record),
    Check("review", "verify", "W-건수", "2절 건수 행", "센 수와 같다", _cdr("check_summary_counts")),
    Check("review", "verify", "W-CQ확인값", "4절 CQ 확인 값 묶음",
          "쓰지 않고 다시 계산해 묶음과 견준다. 묶음이 없으면 견주지 않는다", w_cq_values),
    Check("review", "verify", "W-출구", "2절 설계안 확인, 12절 설계안 확인 행과 일괄 승인 행, 9.3절 행마다 `가이드:` 요청, "
          "확인할 문제가 있는 사람 관계마다 `사람 관계:` 승인 행",
          "⑦ 정의 문서 쓰기 앞 단계 끝 검사와 같은 판정이다. `입력-사본/` 은 지우지 않는다", w_exit),
    Check("describe", "verify", "D-정의문서", "정의 문서",
          "파일이 있고 `check_design_doc.py --skill-made` 를 `--stats` 없이 돌린 종료 코드가 0이다", d_document),
    Check("describe", "verify", "D-대조", "설계 리포트와 정의 문서의 이름, PK, Title, 방향, `[제약]`",
          "다른 곳이 0건이다. '검증 뒤'와 검증 리포트는 요구하지 않는다", d_match),
    Check("describe", "verify", "D-관계문장", "정의 문서 관계 설명의 첫 문장",
          "7절에서 공백을 뺀 이름이 같은 행의 관계유형·방향으로 고른 틀 표지(관계 설정 가이드 3.2 표) 가운데 하나가 첫 문장(첫 마침 "
          "부호까지)에 있다. 빈칸 차이는 무시한다. 같은 관계유형의 다른 방향 표지가 낱말 끝까지 나온 글자 구간 안에 든 표지는 "
          "세지 않고, 걸린 까닭에 그 사실을 적는다. 다른 방향 표지 바로 뒤 글자가 낱말을 이루는 글자면(「구현한 다른 물품」처럼) 그 "
          "구간으로 보지 않는다. 7절에 없는 관계, 관계유형이 쓰는 유형 밖이거나 방향이 두 값 밖인 관계, 12절에 "
          "`관계유형:<관계 이름>` 「직접 입력」 답 행이 있는 관계는 보지 않는다. 표지는 형식만 본다", d_sentences),
    Check("describe", "verify", "D-채움", "6.1절 대표 표시 속성, 10절", "'정의 문서 작성 뒤 기재'가 남지 않았다", d_filled),
    Check("verify", "verify", "X-검증뒤", "검증 분석 앞 단계 끝 검사 전체", "검증 분석 앞 단계 끝 검사와 같은 판정이다", x_after_verify),
    Check("verify", "verify", "X-분석", "검증 분석 결과 다시 계산하기",
          "`analyze_findings.py` 의 출력을 작업 폴더 밖 임시 폴더로 보내 판정만 받는다", x_analysis),
)
BY_ID = {c.id: c for c in CHECKS}
LAST_DESIGN_STEP = "relations"      # 관문 1(⑥ 앞)이 부르는 걸음
DESIGN_GATE_EXTRA = ("W-건수",)     # 관문 1은 ⑥ 안에서 2절 건수를 쓴 뒤 돈다


# ── 판정 ───────────────────────────────────────────────────────────────────────

def generation_steps(contract=None):
    """생성 걸음(출구 관문이 있는 걸음) 식별자의 차례 목록. CHECKS 가 이 밖의 걸음을 적었으면 sc.TableMismatch."""
    steps = [s.key for s in (contract or sc.load()).steps if s.gate]
    lost = sorted({k for c in CHECKS for k in (c.first, c.last)} - set(steps))
    if lost:
        raise sc.TableMismatch("단계 끝 검사 목록의 걸음이 단계 계약 표의 생성 걸음에 없다: %s" % ", ".join(lost))
    return steps


def _counts(res):
    return [list(res.missing), list(res.mismatches), list(res.blocks), list(res.cq_changes)]


def _new_items(before, res):
    out = []
    for kind, old, now in zip(("빠짐", "어긋남", "멈춤", "CQ 바뀜"), before, _counts(res)):
        out += [{"갈래": kind, "내용": item} for item in now[len(old):]]
    return out


def run_checks(ids, rep, res, args):
    """검사 ID 차례대로 돌리고 걸린 검사마다 Failure 목록을 돌려준다."""
    failed = []
    for cid in ids:
        before = _counts(res)
        BY_ID[cid].run(rep, res, args)
        items = _new_items(before, res)
        if items:
            failed.append(Failure(cid, items))
    return failed


def judge(report, upto, furthest=None, rep=None, res=None, args=None):
    contract = sc.load()
    steps = generation_steps(contract)
    if upto not in steps or (furthest or upto) not in steps:
        raise StageInputError("생성 걸음이 아니다: %s. 받는 걸음: %s" % (upto if upto not in steps else furthest,
                                                                     ", ".join(steps)))
    furthest = furthest or upto
    k = steps.index(upto)
    rep = rep or cdr.read_report(report, "설계 리포트를")
    res = res if res is not None else cdr.Result("설계")
    ids = [c.id for c in CHECKS if steps.index(c.first) <= k <= steps.index(c.last)]
    failed = run_checks(ids, rep, res, args)
    nxt = steps[k + 1] if k + 1 < len(steps) else None
    return Verdict(upto, nxt, not failed, ids, failed, prefilled(rep, contract, furthest))


# ── 경계 멈춤 파일 ─────────────────────────────────────────────────────────────

def pause_file(report, gate, after, nxt, work, name):
    """경계 멈춤 파일 <이름>-멈춤-bd-<seq>.json 을 작업 폴더에 쓰고 (경로, 내용)을 돌려준다. progress.py start 가 출구 관문을
    지난 바로 그때 부른다. seq 는 같은 이름의 bd 파일 가운데 가장 큰 seq 에 1을 더한 값이다. 멈춤 질문 파일 검사와 같은 칸
    검사를 지나야 쓰고, accept[] 와 text_md 도 그 검사와 같은 함수로 채운다. 칸 검사에 걸리면 스킬 쪽 결함이라 RuntimeError."""
    rep = cdr.read_report(report, "설계 리포트를")
    seqs = [int(m.group(3)) for m in (cdr.STOP_NAME.match(dri.nfc(f)) for f in os.listdir(work))
            if m and m.group(1) == name and m.group(2) == cdr.BOUNDARY]
    seq = max(seqs, default=0) + 1
    path = os.path.join(work, "%s-멈춤-%s-%d.json" % (name, cdr.BOUNDARY, seq))
    data = {"stop": cdr.BOUNDARY, "seq": seq, "design_report": {"path": os.path.basename(report), "sha12": gate["report_sha12"]},
            "boundary": {"after": after, "next": nxt}, "gate": gate, "inputs_sha12": cdr.kept_inputs(rep),
            "upper": [], "remaining": [], "count": 0, "on_no_answer": "wait"}
    res = cdr.Result("멈춤")
    cdr.check_cells(res, data)
    cdr.check_boundary(res, data)
    if res.blocked():
        raise RuntimeError("단계 사이 멈춤 파일 칸이 멈춤 질문 파일 검사를 지나지 못했다: %s" % json.dumps(
            {"빠짐": res.missing, "어긋남": res.mismatches}, ensure_ascii=False))
    cdr.fill_accept(rep, data)
    data["text_md"] = cdr.render_stage6(rep, data)
    fd, tmp = tempfile.mkstemp(prefix=".bd-", suffix=".json", dir=work)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(cdr.json_text(data))
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return path, data


# ── 미리 채움 ──────────────────────────────────────────────────────────────────

class Skeleton:
    """설계 리포트 뼈대. 절마다 뼈대 줄(앞뒤 빈칸을 뗀 글)과 표 행을 읽어 둔다."""

    def __init__(self):
        self.rep = dri.read_report(SKELETON)

    def lines(self, sec):
        span = dri.section_span(self.rep, sec)
        return {ln.strip() for ln in self.rep.lines[span[0]:span[1]]} if span else set()

    def cells(self, sec, column):
        span = dri.section_span(self.rep, sec)
        out = set()
        for head, rows in dri._tables(self.rep.lines, span) if span else ():
            for row in rows:
                if column is None:
                    out.update(row.cells)
                elif column in row:
                    out.add(row[column])
        return out

    def row_value(self, sec, name):
        for head, rows in dri._tables(self.rep.lines, dri.section_span(self.rep, sec) or (0, 0)):
            for row in rows:
                if row.cells and dri.clean(row.cells[0]) == name:
                    return row.cells[1] if len(row.cells) > 1 else ""
        return None


def _skeletal(text, skeleton_cells=()):
    """칸 글이 뼈대 글과 같은가. 빈 칸, '정의 문서 작성 뒤 기재', `<…>` 자리 표시가 든 글, 뼈대 칸 글이나 그 글의
    ' / ' 갈래 가운데 하나와 같은 글이다."""
    s = dri.bare(text).strip()
    if not s or s.startswith(dri.PENDING) or re.search(r"<[^<>]+>", s):
        return True
    for cell in skeleton_cells:
        if s == dri.bare(cell).strip() or s in [p.strip() for p in dri.bare(cell).split(" / ")]:
            return True
    return False


def _row_label(row):
    return dri.clean(row.cells[0]) if row.cells else ""


def _item_label(row):
    """5.4절 행의 실현 소유 갈래(정본 2.1절 5.4절 실현 행의 괄호 안 이름)."""
    if BUNDLE_OUT.match(row.cells["묶은 개념"]):
        return "뺀 항목"
    return "%s 항목" % row.cells["요소 종류"]


def prefilled(rep, contract, furthest):
    order = {s.key: i for i, s in enumerate(contract.steps)}
    late = lambda step: step in order and order[step] > order[furthest]
    skel, out = Skeleton(), []

    def note(sec, column, row, line, step):
        out.append({"절": sec, "칸": column, "행": row, "줄": line + 1, "걸음": step})

    for cell in contract.cells:
        if cell.section == "13":
            _rows13(rep, skel, contract, late, note)
            continue
        if not any(late(k) for k, _ in cell.owners) or not cell.section[:1].isdigit():
            continue
        for sec in cell.section.split("·"):
            span = dri.section_span(rep, sec)
            if span is None:
                continue
            tables = dri._tables(rep.lines, span)
            if sec == "2":
                _rows2(rep, skel, cell, tables, late, note)
            elif sec == "5.4" and cell.column == "실현":
                _realized(rep, cell, late, note)
            elif cell.column.endswith(" 행") and cell.column not in SECTION_LEVEL:
                _kind_rows(skel, sec, cell, tables, late, note)
            elif cell.column in SECTION_LEVEL:
                _section(rep, skel, sec, span, tables, cell.owners[0][0], note)
            else:
                _columns(skel, sec, cell, contract, tables, note)
    return out


def _section(rep, skel, sec, span, tables, step, note):
    """「모든 칸」 소유 절. 표가 있으면 뼈대 행이 아닌 행마다, 표 밖에는 뼈대에 없는 줄마다 기록한다."""
    seen = set()
    skeleton_cells = skel.cells(sec, None)
    for head, rows in tables:
        for row in rows:
            seen.add(row.line)
            if not all(_skeletal(c, skeleton_cells) for c in row.cells[1:] or row.cells):
                note(sec, "행", _row_label(row), row.line, step)
    kept = skel.lines(sec)
    for i in range(span[0], span[1]):
        s = rep.lines[i].strip()
        if i in seen or not s or s.startswith("|") or s.startswith("#") or s in kept or _skeletal(s):
            continue
        note(sec, "줄", s, i, step)


def _columns(skel, sec, cell, contract, tables, note):
    """칸 단위 소유. 「나머지 칸」은 같은 절의 다른 행이 적지 않은 칸 모두다."""
    if cell.column == "나머지 칸":
        named = {c.strip() for other in contract.cells if other.section == cell.section and other is not cell
                 for c in other.column.split(",")}
        pick = lambda head: [h for h in head if h and h not in {dri.af.norm(n) for n in named}]
    else:
        wanted = [dri.af.norm(c.strip()) for c in cell.column.split(",")]
        pick = lambda head: [h for h in head if h in wanted]
    step = cell.owners[0][0]
    for head, rows in tables:
        for col in pick(head):
            skeleton_cells = skel.cells(sec, col)
            for row in rows:
                if not _skeletal(row.get(col, ""), skeleton_cells):
                    note(sec, col, _row_label(row), row.line, step)


def _rows2(rep, skel, cell, tables, late, note):
    """2절 행 소유. 칸 글이 행 이름이고 「건수 행」은 2절 건수 행 모두다."""
    names = []
    for piece in (p.strip() for p in cell.column.split(",")):
        names += [n for n, _ in cdr.COUNT_SECTIONS] if piece == "건수 행" else [piece]
    step = cell.owners[0][0]
    if not late(step):
        return
    for head, rows in tables:
        for row in rows:
            name = _row_label(row)
            if name in names and len(row.cells) > 1:
                base = skel.row_value("2", name)
                if not _skeletal(row.cells[1], [base] if base is not None else []):
                    note("2", name, name, row.line, step)


def _kind_rows(skel, sec, cell, tables, late, note):
    """요소 종류마다 소유가 다른 행(6.5절 「개념 행」 등)과, 종류 칸 없이 행 모두를 소유하는 칸(8절 「설계 중 생긴 행」)."""
    step = cell.owners[0][0]
    if not late(step):
        return
    kinds = cell.column[:-2].split("·")
    skeleton_cells = skel.cells(sec, None)
    for head, rows in tables:
        has_kind = dri.af.norm("요소 종류") in head
        for row in rows:
            if has_kind and dri.clean(dri.pick(row, "요소 종류")) not in kinds:
                continue
            if not all(_skeletal(c, skeleton_cells) for c in row.cells[1:]):
                note(sec, "행", _row_label(row), row.line, step)


def _realized(rep, cell, late, note):
    owner = {label: step for step, label in cell.owners}
    try:
        rows = rep.item_rows()
    except dri.ReportError as e:
        if e.problem != dri.NO_PART:
            raise
        return
    for row in rows:
        step = owner.get(_item_label(row))
        if step and late(step) and not _skeletal(row.cells["실현"]):
            note("5.4", "실현", str(row.no), row.line, step)


def rows13_owners(skel, contract):
    """13절 행 이름마다 소유 걸음. 뼈대 13절 표의 i번째 행이 i번째 생성 걸음의 행이다(정본 2.1절 13절 행)."""
    base = dri.section_span(skel.rep, "13")
    if base is None:
        return {}
    steps = [s.key for s in contract.steps if s.gate]
    return {_row_label(row): step for _, rows in dri._tables(skel.rep.lines, base) for row, step in zip(rows, steps)}


def _rows13(rep, skel, contract, late, note):
    span, owners = dri.section_span(rep, "13"), rows13_owners(skel, contract)
    if span is None:
        return
    skeleton_cells = skel.cells("13", None)
    for head, rows in dri._tables(rep.lines, span):
        for row in rows:
            step = owners.get(_row_label(row))
            if step and late(step) and not all(_skeletal(c, skeleton_cells) for c in row.cells[1:]):
                note("13", "행", _row_label(row), row.line, step)


# ── 명령 ───────────────────────────────────────────────────────────────────────

LIST_HEAD = ("첫 유효 걸음", "마지막 유효 걸음", "검사 ID", "보는 것", "판정 기준")


def list_lines():
    generation_steps()
    out = ["| %s |" % " | ".join(LIST_HEAD), "|" + "---|" * len(LIST_HEAD)]
    for c in CHECKS:
        out.append("| `%s` | `%s` | `%s` | %s | %s |" % (c.first, c.last, c.id, c.looks, c.rule))
    return out


def verdict_json(v):
    return {"step": v.step, "next": v.next, "passed": v.passed, "checks": v.checks,
            "failed": [{"check": f.check, "items": f.items} for f in v.failed], "prefilled": v.prefilled}


def print_human(v):
    print("단계 끝 검사 %s: %s. 다음 걸음 %s" % (v.step, "통과" if v.passed else "걸림", v.next or "없음"))
    print("돈 검사 %d개: %s" % (len(v.checks), ", ".join(v.checks)))
    for f in v.failed:
        print("걸린 검사 %s" % f.check)
        for item in f.items:
            print("  %s: %s" % (item["갈래"], json.dumps(item["내용"], ensure_ascii=False)))
    for p in v.prefilled:
        print("미리 채움: %s절 %s 칸 '%s' 행(%d줄), 소유 걸음 %s" % (p["절"], p["칸"], p["행"], p["줄"], p["걸음"]))


def fail_out(as_json, code, name, message):
    if as_json:
        print(json.dumps({"code": name, "message_ko": message}, ensure_ascii=False))
    else:
        print("%s: %s" % (name, message), file=sys.stderr)
    return code


def parse_args(argv):
    ap = argparse.ArgumentParser(description="단계 끝 검사")
    sub = ap.add_subparsers(dest="cmd", required=True)
    ck = sub.add_parser("check")
    ck.add_argument("report")
    ck.add_argument("--upto", required=True)
    ck.add_argument("--furthest")
    ck.add_argument("--stop-file")
    ck.add_argument("--definition")
    ck.add_argument("--findings")
    ck.add_argument("--last-confirmed")
    ck.add_argument("--external", action="store_true", default=None)
    ck.add_argument("--allow-input-change", action="store_true", default=None)
    ck.add_argument("--json", action="store_true")
    ls = sub.add_parser("list")
    ls.add_argument("--md", action="store_true", required=True)
    return ap.parse_args(argv)


def main(argv):
    try:
        args = parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    as_json = getattr(args, "json", False)
    try:
        if args.cmd == "list":
            print("\n".join(list_lines()))
            return 0
        gate = argparse.Namespace(**{k: v for k, v in vars(args).items()
                                     if k not in ("cmd", "report", "upto", "furthest", "json")})
        v = judge(args.report, args.upto, args.furthest, args=gate)
    except (sc.TableMismatch, pg.GuideTableError) as e:
        return fail_out(as_json, 3, "SKILL_VERSION_MISMATCH", str(e))
    except (StageInputError, *cdr.INPUT_ERRORS) as e:
        return fail_out(as_json, 2, getattr(e, "code", None) or "GATE_INPUT",
                        getattr(e, "message", None) or str(e))
    if as_json:
        print(json.dumps(verdict_json(v), ensure_ascii=False))
    else:
        print_human(v)
    return 0 if v.passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
