#!/usr/bin/env python3
"""원천 대조 보고서 검사(17 설계 문서 5.5절, 결정 155). 원천 참고 범위(설계 리포트 2절)가 2~4인 생성에서 ⑧ 걸음 4 끝,
곧 관문 4를 통과한 뒤 쓴 원천 대조 보고서를 정의 문서·설계 리포트·원천 역할 문서와 대조한다. 규칙 번호를 내지 않는다.

    python3 source_match.py <원천 대조 보고서> --design-report <설계 리포트> --definition <정의 문서>
                            [--source <원천 역할 문서> ...] [--json]

검사
    1 정의 문서의 개념·속성·관계·연결 키마다 3절 대조표에 한 행이 있고, 정의 문서에 없는 요소의 행이 없다
    2 판정 칸이 '있음'·'없음'·'확인 필요' 가운데 하나다
    3 '있음' 행의 원천 위치가 '<원천 문서 이름> <테이블 또는 문서 종류 이름> <n>줄' 형식이고, 문서 이름이 받은 원천 역할 문서의
      파일 이름이며, 테이블·문서 종류 이름이 그 문서에 같은 글자로 있고, 줄 번호가 그 문서 안에 있다
    4 '없음' 행의 요소와 이름이 같은 칸이 원천 문서 표의 칸 이름 칸에 있으면 알린다(notices[], 막지 않음)
    5 원천 참고 범위 4에서 '없음'·'확인 필요' 행의 요소에 설계 리포트 12절 '원천 확인(…)' 행(고른 값 '남김', 적용)이 있다.
      다만 설계 리포트 6.5절 판정이 '있음'이고 이 보고서 4절에 그 요소가 있는 행은 받는다(결정 352)
    6 원천 참고 범위 3·4에서 3절 판정과 설계 리포트 6.5절 판정이 다르면 4절에 그 요소가 있다
    7 문서 정보 표의 원천 참고 범위가 설계 리포트 2절 값과 같다. 2절이 1이면 이 검사를 부르지 않는다(어긋남)
    8 보고서 모든 줄에 개인정보 패턴(전화번호, 주민등록번호, 이메일)이 없다
    9 --source 로 받은 원천 역할 문서, 문서 정보 표 '원천 역할 문서' 행의 경로, 설계 리포트 3절에서 역할이 원천(참고)·정형 원천·
      비정형 원천인 행의 경로가 같은 파일 묶음이다. 경로는 publish_outputs.path_key 로 견준다(결정 331)

3절 요소는 정의 문서 이름 그대로 적지만, 설계 리포트(6.5절·12절)는 사람용 이름을 쓰므로 요소 이름은 어디서나 공백을 뺀
글자로 견준다(dri.squeeze_name, 결정 171·187). 3절에 띄어 쓴 이름을 적어도 같은 요소로 읽는다.

--source 를 하나도 주지 않으면 보고서는 「원천 역할 문서가 없어 대조하지 않았다」 줄과 문서 정보 표만 두어야 하고, 검사
1~6을 하지 않는다. 검사를 마치면 보고서 문서 정보 표 아래 입력 확인 값 묶음(HTML 주석)에 원천 역할 문서와 정의 문서의
'열쇠 해시앞12자' 줄을 다시 쓴다(설계 리포트의 입력 확인 값 묶음과 같은 형식). 원천 역할 문서 줄의 열쇠는 그 문서의 설계 리포트
3절 입력 No.이고(3절에 없으면 보고서 폴더 기준 경로), 정의 문서 줄의 열쇠는 '정의 문서'다(결정 254).

종료 코드: 0 통과, 1 SOURCE_MATCH_FAILED(어긋남. 보고서를 고쳐 다시 검사), 2 SOURCE_MATCH_INPUT(입력을 읽지 못함),
3 처리하지 못한 예외와 단계 계약 표가 정한 것과 다름(SKILL_VERSION_MISMATCH, 명령을 읽기 전에 멈춤.
stage_contract.stop_if_broken), 4 출력(보고서 묶음·표준 출력)을 쓰지 못함.
"""
import argparse
import json
import os
import sys

import stage_contract as sc
if __name__ == "__main__":
    sc.stop_if_broken(sys.argv[1:])  # check_design_report 가 불러올 때 단계 계약 표를 읽으므로 표가 깨졌으면 그 앞에서 종료 3
import check_design_report as cdr
import definition_index as di
import design_options as opt
import design_report_index as dri
import option_gate as og
import publish_outputs as po

EXIT_PASS, EXIT_BLOCKED, EXIT_INPUT, EXIT_SKILL, EXIT_ENV = 0, 1, 2, 3, 4
STOP_CODE = {EXIT_BLOCKED: "SOURCE_MATCH_FAILED", EXIT_INPUT: "SOURCE_MATCH_INPUT", EXIT_SKILL: "SKILL_UNEXPECTED",
             EXIT_ENV: "OUTPUT_WRITE_FAILED"}
HINT = {EXIT_PASS: "원천 대조 보고서를 산출물로 낸다", EXIT_BLOCKED: "'mismatches'의 자리를 고친 뒤 이 검사를 다시 한다",
        EXIT_INPUT: "보고서·설계 리포트·정의 문서·원천 역할 문서 경로를 확인한다",
        EXIT_SKILL: "스크립트를 고치지 말고 사용자에게 알린다", EXIT_ENV: "작업 폴더의 쓰기 권한을 확인한 뒤 다시 한다"}
TABLE = "3"
DIFF_SECTION = "4"
VERDICTS = og.VERDICTS
NO_SOURCE_LINE = "원천 역할 문서가 없어 대조하지 않았다"
SUFFIX_WORDS = (" 테이블", " 문서", " 표")   # 테이블·문서 종류 이름 뒤에 붙여 쓰는 말. 원천 글자와 대조할 때 뗀다


class InputStop(Exception):
    def __init__(self, message, detail=""):
        super().__init__(message)
        self.message, self.detail = message, detail


def read_text(path, what):
    try:
        return di.read_text(path)
    except di.ReadError as e:
        raise InputStop("%s 읽지 못했다" % what, str(e))


def definition_elements(idx):
    """정의 문서 요소 {(요소 종류, 요소 글)}."""
    out = set()
    for c in idx.concepts:
        if c.name:
            out.add(("개념", c.name))
            out |= {("속성", "%s · %s" % (c.name, p.name)) for p in c.children if p.name}
    for r in idx.relations:
        if r.name:
            out |= {("관계", r.name), ("연결 키", "%s의 연결 키" % r.name)}
    return out


NAME_HEADS = ("칸", "열", "칸이름", "열이름")                       # 칸 이름을 적는 칸의 머리글(검사 4, 결정 213)
NAME_HEAD_PARTS = ("컬럼", "칼럼", "필드", "column", "field")


def name_column(head):
    """표 머리글 칸이 칸 이름을 적는 칸인가. 공백을 빼고 대소문자를 가리지 않는다."""
    h = dri.squeeze_name(dri.clean(head)).lower()
    return h in NAME_HEADS or any(part in h for part in NAME_HEAD_PARTS)


def source_cells(texts):
    """원천 문서 표 가운데 머리글이 칸 이름을 적는 칸의 글자 집합(검사 4). 공백을 뺀 글자로 둔다. 다른 칸(뜻·비고·없는 값
    목록 등)은 원천에 있는 칸의 이름이 아니라 보지 않는다(결정 213)."""
    out = set()
    for text in texts.values():
        cols = None     # 지금 표에서 칸 이름을 적는 칸 자리. 표 밖이면 None
        for ln in text.splitlines():
            if not ln.strip().startswith("|"):
                cols = None
                continue
            cells = di.split_row(ln)
            if all(dri.SEPARATOR.fullmatch(c.strip() or "-") for c in cells):
                continue
            if cols is None:
                cols = [k for k, c in enumerate(cells) if name_column(c)]
                continue
            out |= {dri.squeeze_name(dri.clean(cells[k])) for k in cols if k < len(cells)}
    return out


def name_key(kind, name):
    """요소 (종류, 이름)의 대조 열쇠. 이름은 공백을 뺀다(결정 187)."""
    return kind, dri.squeeze_name(name)


def check(report, rep, idx, sources):
    """(어긋남, 알림)."""
    bad, notices = [], []
    try:
        opts = opt.read_options(rep)
    except opt.OptionRowError as e:
        raise InputStop("설계 리포트 2절 '%s' 행을 읽지 못했다" % e.row, e.message)
    rule = opt.SOURCE_USE[opts.source_use]      # 값마다의 동작은 값 표 칸으로 읽는다(결정 145·169)
    if not rule.match_report:
        bad.append({"자리": "설계 리포트 2절 원천 참고 범위", "까닭": "원천 참고 범위 1에서는 원천 대조를 하지 않는다"})
        return bad, notices
    written = dri.clean(report.info.get(opt.SOURCE_ROW, "")).replace("`", "")
    want = opt.source_text(opts.source_use, opts.source_origin)
    if written != want:      # 검사 7
        bad.append({"자리": "문서 정보 표 '%s'" % opt.SOURCE_ROW, "까닭": "설계 리포트 2절 값('%s')과 다르다(적힌 값 '%s')" % (want, written)})
    bad += cdr.personal_data(report.lines, "원천 대조 보고서")      # 검사 8
    bad += source_set(report, rep, sources)      # 검사 9
    if not sources:
        if not any(NO_SOURCE_LINE in ln for ln in report.lines):
            bad.append({"자리": "원천 대조 보고서", "까닭": "원천 역할 문서가 없으면 '%s' 줄을 둔다" % NO_SOURCE_LINE})
        return bad, notices
    texts = {dri.nfc(os.path.basename(p)): read_text(p, "원천 역할 문서를") for p in sources}
    rows = report.rows(TABLE, "판정")
    if not rows:
        bad.append({"자리": "3절 대조표", "까닭": "'판정' 칸이 있는 표가 없다"})
        return bad, notices
    defined = {name_key(k, n): (k, n) for k, n in definition_elements(idx)}
    seen = {}
    record = {name_key(k, n): dri.clean(dri.pick(r, "원천 판정")) for _, r, k, n in og.record_rows(rep)}
    diff_text = dri.squeeze_name(rep_text(report, DIFF_SECTION))
    cells = source_cells(texts)
    for no, r in rows:
        kind, name = dri.clean(dri.pick(r, "요소 종류")), dri.clean(dri.pick(r, "요소")).replace("`", "")
        where = "3절 No.%s '%s'" % (no, name)
        verdict, key = dri.clean(dri.pick(r, "판정")), name_key(kind, name)
        if key in seen:
            bad.append({"자리": where, "까닭": "3절 No.%s와 같은 요소의 행이다" % seen[key]})
        seen.setdefault(key, no)
        if key not in defined:      # 검사 1
            bad.append({"자리": where, "까닭": "정의 문서에 없는 요소다(요소 종류 '%s')" % kind})
        if verdict not in VERDICTS:          # 검사 2
            bad.append({"자리": where + " 판정", "까닭": "적힌 값('%s')은 %s 가운데 하나가 아니다"
                                                     % (verdict, ", ".join("'%s'" % v for v in VERDICTS))})
        elif verdict == "있음":               # 검사 3
            why = place_fault(dri.nfc(dri.clean(dri.pick(r, "원천 위치")).replace("`", "")), texts)
            if why:
                bad.append({"자리": where + " 원천 위치", "까닭": why})
        else:
            short = name.split(" · ")[-1]
            if verdict == "없음" and dri.squeeze_name(short) in cells:     # 검사 4. 문서대로 '없음' 행만(결정 213)
                notices.append({"자리": where, "까닭": "판정이 '%s'인데 원천 문서 표에 이름이 같은 칸('%s')이 있다" % (verdict, short)})
            downgraded = record.get(key) == "있음" and dri.squeeze_name(name) in diff_text
            if rule.asks_missing and not kept(rep, kind, name) and not downgraded:     # 검사 5
                bad.append({"자리": where, "까닭": "원천 참고 범위 4에서 '%s'인 요소인데 설계 리포트 12절에 '남김'으로 정한 "
                                                 "원천 확인 행이 없다. 「직접 입력」으로 남겼으면 고른 값 '직접 입력' 행이 "
                                                 "있어야 한다" % verdict})
        if rule.reads_source and key in record and record[key] != verdict \
                and dri.squeeze_name(name) not in diff_text:      # 검사 6
            bad.append({"자리": where, "까닭": "설계 리포트 6.5절 판정('%s')과 다른데 4절에 그 요소가 없다" % record[key]})
    for kind, name in sorted(v for k, v in defined.items() if k not in seen):
        bad.append({"자리": "3절 대조표", "까닭": "정의 문서의 %s '%s' 행이 없다" % (kind, name)})
    return bad, notices


ORIGIN_ROLES = ("원천(참고)", "정형 원천", "비정형 원천")   # option_gate.source_documents 와 같은 역할 기준
SOURCE_INFO_ROW = "원천 역할 문서"


def source_set(report, rep, sources):
    """검사 9(결정 331). --source, 문서 정보 표 '원천 역할 문서' 행, 설계 리포트 3절 원천 역할 행이 같은 파일 묶음인가.
    경로는 publish_outputs.path_key 로 견준다(결정 254·302, 결정 기록 172번)."""
    bad = []
    got = {po.path_key(os.path.abspath(p)): p for p in sources}
    listed = {report.file_key(p): p for p in report.info_paths(SOURCE_INFO_ROW)}
    roles = {rep.file_key(raw): (no, raw) for no, raw, role in rep.input_rows() if any(s in role for s in ORIGIN_ROLES)}
    where_info = "문서 정보 표 '%s'" % SOURCE_INFO_ROW
    for key, path in got.items():
        if key not in listed:
            bad.append({"자리": where_info, "까닭": "--source 로 받은 원천 역할 문서 %s 가 이 행에 없다" % path})
        if key not in roles:
            bad.append({"자리": "--source 인자", "까닭": "%s 는 설계 리포트 3절의 원천 역할 행에 없다" % path})
    for key, path in listed.items():
        if key not in got:
            bad.append({"자리": where_info, "까닭": "이 행에 적은 %s 를 --source 로 받지 않았다" % path})
    for key, (no, raw) in roles.items():
        if key not in got:
            bad.append({"자리": "--source 인자", "까닭": "설계 리포트 3절 No.%s 원천 역할 문서 %s 를 --source 로 받지 않았다" % (no, raw)})
    return bad


def rep_text(report, no):
    return report.section_text(no) or ""


def kept(rep, kind, name):
    """값 4에서 원천에 없는 요소를 사람이 남긴 12절 원천 확인 행이 있는가. 대상·연쇄 대상 조각이 그 요소의 열쇠와 같은 행만
    받는다(관문과 같은 option_gate.names_target, 결정 165·166). 3절 정의 문서 이름과 12절 설계 리포트 이름은 공백을 빼고
    견준다(결정 187)."""
    key = og.element_key(kind, name)
    for _, r in rep.rows("12"):
        chosen = dri.clean(dri.pick(r, "고른 값"))      # 사람이 「직접 입력」으로 남긴 요소도 받는다(결정 164)
        if (dri.clean(dri.pick(r, "멈춤")) in og.SOURCE_STOPS and (chosen.startswith(og.KEEP.chosen) or chosen == og.DIRECT.chosen)
                and og.names_target(r, key) and dri.clean(dri.pick(r, "적용 상태")) == og.APPLIED_STATE):
            return True
    return False


def place_fault(place, texts):
    """검사 3. 문서 이름은 받은 원천 역할 문서 이름 가운데 원천 위치 글이 그 이름과 빈칸으로 시작하는 가장 긴 것이다(결정 167)."""
    found = og.place_document(place, sorted(texts))
    if found is None:
        return ("원천 위치를 받은 원천 역할 문서(%s) 이름으로 읽지 못했다. 파일 이름을 확장자까지 그대로 적고 바로 뒤에 빈칸을 "
                "둔다(적힌 값 '%s')" % (", ".join(sorted(texts)), place))
    doc, rest = found
    m = og.PLACE_REST.match(rest)
    if not m:
        return "'<원천 문서 이름> <테이블 또는 문서 종류 이름> <n>줄' 형식이 아니다(적힌 값 '%s')" % place
    thing, line, text = m.group(1), int(m.group(2)), texts[doc]
    for word in SUFFIX_WORDS:
        if thing.endswith(word) and thing[:-len(word)].strip():
            thing = thing[:-len(word)].strip()
            break
    if thing not in text:
        return "적힌 글자('%s')가 원천 문서 '%s'에 같은 글자로 없다" % (thing, doc)
    count = len(text.splitlines())
    if not 1 <= line <= count:
        return "줄 번호(%d)가 원천 문서 '%s'(%d줄) 밖이다" % (line, doc, count)
    return None


DEFINITION_KEY = "정의 문서"   # 원천 대조 보고서 입력 확인 값 묶음의 정의 문서 줄 열쇠(결정 254)


def write_hashes(report, rep, sources, definition):
    items = [(rep.input_no_of(os.path.abspath(p)) or os.path.relpath(p, report.folder), dri.sha12_file(p)) for p in sources]
    items.append((DEFINITION_KEY, dri.sha12_file(definition)))
    lines = list(report.lines)
    span = (0, next((i for i, ln in enumerate(lines) if ln.startswith("## ")), len(lines)))
    info_end = max((i for i in range(span[0], span[1]) if lines[i].strip().startswith("|")), default=0)
    dri.INPUT_BLOCK.write(lines, span, info_end, items)
    text = "\n".join(lines) + "\n"
    if text == report.text:
        return False
    try:
        with open(report.path, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError as e:
        raise OSError("원천 대조 보고서에 입력 확인 값을 쓰지 못했다: %s" % e)
    return True


def main(args):
    for path, what in ((args.report, "원천 대조 보고서를"), (args.design_report, "설계 리포트를"), (args.definition, "정의 문서를")):
        read_text(path, what)
    report = dri.read_report(args.report)
    rep = dri.read_report(args.design_report)
    idx = di.load(args.definition)
    bad, notices = check(report, rep, idx, args.source or [])
    wrote = write_hashes(report, rep, args.source or [], args.definition)
    code = EXIT_BLOCKED if bad else EXIT_PASS
    message = ("원천 대조 보고서 검사 통과" if not bad else "원천 대조 보고서에서 어긋난 자리 %d건이 나왔다" % len(bad))
    return emit(args, code, message, {"mismatches": bad, "notices": notices}, {"입력 확인 값을 씀": wrote})


def emit(args, code, message, data, detail):
    if args.json:
        body = {"code": STOP_CODE.get(code), "passed": code == EXIT_PASS, "message_ko": message, "model_hint": HINT[code],
                "detail": dict({"종료 코드": code}, **detail)}
        body.update(data)
        try:
            json.dump(body, sys.stdout, ensure_ascii=False)
            print()
            sys.stdout.flush()
        except OSError as err:
            print("원천 대조 결과를 내지 못했다: %s" % (err.strerror or err), file=sys.stderr)
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
            return EXIT_ENV
        return code
    try:
        print(message)
        for m in data.get("mismatches", []):
            print("- 어긋남: %s: %s" % (m["자리"], m["까닭"]))
        for m in data.get("notices", []):
            print("- 알림: %s: %s" % (m["자리"], m["까닭"]))
        sys.stdout.flush()
    except OSError:
        return EXIT_ENV
    return code


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="원천 대조 보고서 검사")
    p.add_argument("report")
    p.add_argument("--design-report", required=True)
    p.add_argument("--definition", required=True)
    p.add_argument("--source", nargs="*", default=[])
    p.add_argument("--json", action="store_true")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    try:
        sys.exit(main(args))
    except (InputStop, di.ReadError) as e:
        msg = e.message if isinstance(e, InputStop) else "입력을 읽지 못했다"
        sys.exit(emit(args, EXIT_INPUT, msg, {}, {"까닭": getattr(e, "detail", "") or str(e)}))
    except OSError as e:
        sys.exit(emit(args, EXIT_ENV, str(e), {}, {}))
    except Exception as e:  # 처리하지 못한 예외
        sys.exit(emit(args, EXIT_SKILL, "원천 대조 검사가 끝나지 못했다", {}, {"까닭": repr(e)}))
