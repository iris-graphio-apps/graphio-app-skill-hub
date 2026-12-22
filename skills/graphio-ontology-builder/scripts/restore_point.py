#!/usr/bin/env python3
"""되돌림 지점(18a 설계 문서 3장, 작업목록 42). 걸음 도중에 끊긴 생성을 그 걸음 처음이나 걸음 안의 마지막 멈춤부터 다시 열 수
있게, 새 대화가 다시 시작할 수 있는 작업 폴더의 상태를 파일로 남긴다. 이 모듈은 스크립트로 부르지 않는다. progress.py start 와
멈춤 질문 파일 검사(check_design_report.py --stage 멈춤)가 지점을 남길 때 부른다.

지점 두 가지:
- 걸음 열기 지점은 progress.py start 가 걸음을 열기 바로 앞의 상태다. 경계 멈춤 파일을 쓰고 멈추는 start 와 거절·관문 실패로
  끝난 start 는 남기지 않는다. 되돌아가는 start 와 done[] 를 비우는 start 도 남긴다(18a 3.1절).
- 멈춤 지점은 멈춤 질문 파일 검사가 답 데이터 없이 지나 사람에게 묻는 멈춤(STOP_POINTS)을 진행 상태 파일에 적은 바로 뒤의
  상태다. 끝나지 않은 걸음이 열려 있을 때만 남긴다. 경계 멈춤(bd)과 덮어쓰기 확인(overwrite)은 남기지 않는다.

자리: <작업 폴더>/되돌림-지점/<이름>/<번호>/. 번호는 1부터 늘어나는 정수다. 지점 폴더에는 실행 산출물 묶음을 작업 폴더 기준 같은
이름으로 복사한 파일/ 과 point.json 을 둔다. 실행 산출물 묶음은 덮어쓰기 확인을 승인했을 때 보관하는 목록
(fix_plan.archive_files)과 같다. 입력 사본 폴더는 폴더째 복사한다. 진행 상태 파일은 묶음에 들지 않고 point.json 의
state_target·state_after 칸에 담는다. point.json 은 마지막에 임시 파일로 쓴 뒤 바꿔 넣고, 그 뒤 같은 이름의 앞 번호 폴더를
지운다. 그래서 이름마다 마지막 지점 하나만 남는다. point.json 이 없거나 읽히지 않는 번호 폴더는 쓰다 만 지점으로 보고 무시한다.

point.json 칸: kind(「걸음 열기」·「멈춤」), step(걸음 열기 지점은 열려던 걸음, 멈춤 지점은 그때 열린 걸음), stop_file(멈춤 지점의
멈춤 질문 파일 이름, 아니면 null), answered(걸음 열기 지점에서 진행 상태 파일 answered_file 값, 멈춤 지점은 null),
start_args(걸음 열기 지점의 start 인자 목록, 멈춤 지점은 null), state_target(되돌린 뒤의 진행 상태 파일. 디스크에 있던 JSON
그대로이고, 파일이 없었으면 null), state_after(지점을 남긴 직후의 진행 상태 파일. 걸음 열기 지점은 start 가 쓸 내용, 멈춤 지점은
state_target 과 같음), files({작업 폴더 기준 이름: sha256}. 입력 사본 폴더 안 파일은 「입력-사본/<폴더 기준 이름>」), created_at.
절대 경로는 적지 않는다(단계 사본을 다른 곳으로 옮겨도 쓸 수 있게 한다).

answer.json: 걸음 열기 지점으로 처음 되돌린 restore 가 받은 답 파일의 rows 를 {"rows": [...]} 로 남긴다. 진행 상태 파일을
state_target 으로 쓰기 앞에 쓰고, 이미 있으면 다시 쓰지 않는다. state_target 의 waiting_file 에는 그 걸음 앞에 답한 멈춤이 남아
부르는 쪽이 그 멈춤을 다시 보이므로, 진행 상태 파일이 이미 그 지점의 상태일 때 받은 답의 rows 가 이 파일과 다르면 되돌리지 않고
「그대로」를 내 답 대조로 보낸다(18a 3.7절, 작업목록 33-5). 이 파일이 없으면(start 가 지점만 남기고 진행 상태 파일을 쓰지
못했다) 견주지 않고 걸음 앞으로 되돌린다. 이 경우 가운데 다시 보인 멈춤에 온 「중단」은 멈춤 질문 파일 검사가 설계 리포트와
견주지 않고 받는다(reshown).

지점을 남기지 못하면 progress.WriteFail(종료 4 OUTPUT_WRITE_FAILED)이다. 앞 번호 폴더를 지우지 못한 것은 실패로 보지 않는다. 새
지점이 이미 다 쓰였고 마지막 지점은 번호가 가장 큰 것이기 때문이다.

fix_plan 은 check_design_report 를 불러오고 check_design_report 는 이 모듈을 불러오므로, fix_plan 은 함수 안에서 불러온다.
"""
import collections
import datetime
import hashlib
import json
import os
import shutil
import tempfile
import unicodedata

import progress as pg

POINTS = "되돌림-지점"   # 작업 폴더 아래 지점 폴더
FILES = "파일"
POINT_FILE = "point.json"
ANSWER_FILE = "answer.json"   # 걸음 열기 지점으로 처음 되돌린 restore 가 받은 답의 rows(18a 3.7절)
START, STOP = "걸음 열기", "멈춤"
STOP_POINTS = ("s1", "s3", "s4", "s5", "s6", "unreadable")   # 멈춤 지점을 남기는 멈춤 표지(18a 3.1절)


def nfc(text):
    return unicodedata.normalize("NFC", text)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def bundle(work, name):
    """실행 산출물 묶음의 파일. {작업 폴더 기준 이름: 경로}. 입력 사본 폴더는 그 안의 파일마다 한 행이다."""
    import fix_plan as fp
    out = {}
    for path in fp.archive_files(work, name):
        if not os.path.isdir(path):
            out[nfc(os.path.basename(path))] = path
            continue
        for folder, _, files in os.walk(path):
            for f in files:
                p = os.path.join(folder, f)
                out[nfc(os.path.relpath(p, work)).replace(os.sep, "/")] = p
    return out


def points_dir(work, name):
    return os.path.join(work, POINTS, nfc(name))


def numbered(base):
    """지점 폴더 아래 번호 폴더의 번호 목록(작은 것부터)."""
    if not os.path.isdir(base):
        return []
    return sorted(int(d) for d in os.listdir(base) if pg.NUMBER.fullmatch(d) and os.path.isdir(os.path.join(base, d)))


def write_json(path, data):
    fd, tmp = tempfile.mkstemp(prefix=".point-", suffix=".json", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        os.replace(tmp, path)
    except OSError:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def save(progress_path, point):
    """지점 하나를 남기고 그 폴더 경로를 돌려준다. point 는 files·created_at 를 뺀 칸이다."""
    work, name = pg.name_of(progress_path)
    base = points_dir(work, name)
    try:
        os.makedirs(base, exist_ok=True)
        older = numbered(base)
        here = os.path.join(base, str((older[-1] if older else 0) + 1))
        os.mkdir(here)
        files = {}
        for rel, src in sorted(bundle(work, name).items()):
            dst = os.path.join(here, FILES, *rel.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            files[rel] = sha256(dst)
        point = dict(point, files=files,
                     created_at=datetime.datetime.now().astimezone().isoformat(timespec="seconds"))
        write_json(os.path.join(here, POINT_FILE), point)
    except OSError as e:
        raise pg.WriteFail("되돌림 지점을 남기지 못했다: %s (%s)" % (base, e.strerror or e))
    for n in older:
        shutil.rmtree(os.path.join(base, str(n)), ignore_errors=True)
    return here


def frozen(state):
    return None if state is None else json.loads(json.dumps(state, ensure_ascii=False))


def start_point(progress_path, start_args, before, after):
    """걸음 열기 지점. before 는 start 앞 디스크의 진행 상태 파일 JSON(없었으면 None), after 는 start 가 쓸 상태다."""
    return save(progress_path, {"kind": START, "step": after["stage_key"], "stop_file": None,
                                "answered": (before or {}).get("answered_file"), "start_args": list(start_args),
                                "state_target": frozen(before), "state_after": frozen(after)})


def stop_point(progress_path, stop_name):
    """멈춤 지점. 멈춤 질문 파일 검사가 앞 쓰기(멈춤 글, 진행 상태 파일, 회차 사본)를 마친 뒤 부른다. 지금 디스크의 진행 상태
    파일이 되돌릴 상태다."""
    state = pg.read_json(progress_path, "진행 상태 파일을")
    return save(progress_path, {"kind": STOP, "step": state.get("stage_key"), "stop_file": nfc(stop_name), "answered": None,
                                "start_args": None, "state_target": state, "state_after": state})


def wants_stop_point(stop, state):
    """멈춤 질문 파일 검사가 이 멈춤에서 멈춤 지점을 남기는가. 사람에게 묻는 멈춤이고 끝나지 않은 걸음이 열려 있을 때다."""
    return stop in STOP_POINTS and state.get("stage_key") is not None and not pg.finished(state)


# ── 되돌리기(18a 3.4~3.7절) ───────────────────────────────────────────────────

STAY, TO_STOP, TO_START = "그대로", "멈춤으로 되돌림", "걸음 앞으로 되돌림"
ACTION = {START: TO_START, STOP: TO_STOP}
SIX = ("stage_key", "started_at", "done", "furthest", "waiting_stop", "waiting_file")   # 지점 뒤에 바뀌면 지점이 낡은 칸(18a 3.7절 2번)
Verdict = collections.namedtuple("Verdict", "action reason point_dir point")


def is_finished(state):
    return any(isinstance(r, dict) and r.get("stage_key") == state.get("stage_key") for r in state.get("done") or [])


def answered_here(state):
    return pg.same_name(state.get("answered_file"), state.get("waiting_file"))


# 진행 상태 파일만 보고 끊김을 가르는 표(18a 3.4절). 위에서부터 처음 맞는 행을 쓴다. 까닭이 None 인 행은 되돌림 후보다
CASES = (
    (lambda s: s is None or s.get("stage_key") is None, "걸음을 연 적이 없다"),
    (is_finished, "지금 걸음 '%(stage_key)s'은 finish 로 끝났다"),
    (lambda s: s.get("waiting_file") and not answered_here(s), "멈춤 '%(waiting_file)s'이 답을 기다린다"),
    (lambda s: s.get("waiting_stop") == pg.BOUNDARY and answered_here(s),
     "단계 사이 멈춤 '%(waiting_file)s'의 답을 대조한 뒤 끊겼다. 단계 사이 멈춤은 되돌림 지점을 남기지 않으므로 같은 답으로 대조하고 start 를 부른다"),
    (lambda s: s.get("waiting_file"), None),   # 답을 대조한 뒤 끊겼다
    (lambda s: True, None),                    # 걸음을 연 뒤 끊겼다
)


def read_state(path):
    """디스크의 진행 상태 파일 JSON. 없으면 None. 읽지 못하면 progress.Stop(종료 2)."""
    return pg.read_json(path, "진행 상태 파일을") if os.path.exists(path) else None


def last(work, name):
    """point.json 을 읽을 수 있는 가장 큰 번호의 지점 (폴더, point). 없으면 (None, None)."""
    base = points_dir(work, name)
    for n in reversed(numbered(base)):
        here = os.path.join(base, str(n))
        try:
            with open(os.path.join(here, POINT_FILE), encoding="utf-8") as f:
                point = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(point, dict) and point.get("kind") in ACTION and isinstance(point.get("files"), dict):
            return here, point
    return None, None


def stop_key(data):
    report = data.get("design_report") if isinstance(data.get("design_report"), dict) else {}
    return data.get("stop"), data.get("seq"), report.get("sha12")


def answer_key(path):
    """답 파일의 (stop, seq, design_report_sha12). 읽지 못하면 progress.Stop(종료 2)."""
    return answer_parts(path)[0]


def answer_parts(path):
    """답 파일의 ((stop, seq, design_report_sha12), rows). rows 칸이 없으면 빈 목록이다. 읽지 못하면 progress.Stop(종료 2)."""
    data = pg.read_json(path, "답 파일을")
    return (data.get("stop"), data.get("seq"), data.get("design_report_sha12")), data.get("rows", [])


def kept_rows(here):
    """걸음 열기 지점으로 처음 되돌린 restore 가 받은 답의 rows. 없거나 읽지 못하면 None."""
    try:
        with open(os.path.join(here, ANSWER_FILE), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    return data.get("rows") if isinstance(data, dict) else None


def point_fault(work, here, point):
    if point is None:
        return "되돌림 지점이 없다(이 기능 앞 판이 만든 작업 폴더이거나 지점을 남기기 전에 끊겼다)"
    files = os.path.join(here, FILES)
    kept = {nfc(os.path.relpath(os.path.join(d, f), files)).replace(os.sep, "/"): sha256(os.path.join(d, f))
            for d, _, fs in os.walk(files) for f in fs}
    if kept != point["files"]:
        return "되돌림 지점 '%s'의 파일이 point.json 의 기록과 다르다" % os.path.relpath(here, work)
    return None


def state_fault(state, point):
    changed = [k for k in SIX if (state or {}).get(k) != (point.get("state_after") or {}).get(k)]
    if changed:
        return "되돌림 지점 뒤에 진행 상태 파일의 %s 칸이 바뀌었다(다른 호출이 걸음을 열거나 멈춤을 적었다)" % ", ".join(changed)
    return None


def answer_fault(work, here, point, key):
    name = point.get("stop_file") or point.get("answered")
    if not name:
        return "되돌림 지점에 답한 멈춤이 없다"
    kept = os.path.join(here, FILES, name)
    try:
        data = pg.read_json(kept if os.path.exists(kept) else os.path.join(work, name), "되돌림 지점의 멈춤 질문 파일을")
    except pg.Stop as e:
        return str(e)
    if tuple(key) != stop_key(data):
        return "답 파일의 stop·seq·design_report_sha12 가 되돌림 지점의 멈춤 '%s'과 다르다" % name
    return None


def at_start_point(work, state, here, point, key):
    """진행 상태 파일이 이미 마지막 걸음 열기 지점의 state_target 이고 지점 파일과 답한 멈춤이 맞는가(되돌린 뒤 start 를 부르기
    전에 끊겼거나 start 가 진행 상태 파일을 쓰지 못했다)."""
    return point is not None and point["kind"] == START and state is not None and state == point.get("state_target") \
        and not point_fault(work, here, point) and not answer_fault(work, here, point, key)


def other_answer(here, rows):
    """받은 답의 rows 가 그 걸음 열기 지점으로 처음 되돌린 restore 가 받은 답과 다른가. 받은 답이 없으면(answer.json 없음) 아니다."""
    kept = kept_rows(here) if rows is not None else None
    return kept is not None and kept != rows


def judge(progress_path, key, rows=None):
    """되돌릴지 판정한다. 파일을 쓰지 않는다. key 는 답 파일(또는 멈춤 질문 파일)의 (stop, seq, sha12)이고, rows 는 답 파일의
    rows 다(None 이면 견주지 않는다)."""
    work, name = pg.name_of(progress_path)
    state = read_state(progress_path)
    here, point = last(work, name)
    if at_start_point(work, state, here, point, key):
        if other_answer(here, rows):   # 이 상태는 waiting_file 에 답한 멈춤이 남아 부르는 쪽이 그 멈춤을 다시 보인다
            return Verdict(STAY, "진행 상태 파일이 이미 이 지점의 상태이지만, 받은 답이 이 지점으로 되돌릴 때 받은 멈춤 '%s'의 답과 "
                                 "다르다. 다른 답은 되돌리지 않고 답 대조로 받는다" % point.get("answered"), here, point)
        return Verdict(TO_START, "진행 상태 파일이 이미 이 지점의 상태다(되돌린 뒤 start 를 부르기 전에 끊겼거나 start 가 진행 상태 "
                                 "파일을 쓰지 못했다)", here, point)
    reason = next(r for test, r in CASES if test(state))
    if reason is not None:
        return Verdict(STAY, reason % (state or {}), here, point)
    for fault in (lambda: point_fault(work, here, point), lambda: state_fault(state, point),
                  lambda: answer_fault(work, here, point, key)):
        reason = fault()
        if reason:
            return Verdict(STAY, reason, here, point)
    if point["kind"] == START:
        return Verdict(TO_START, "'%s' 걸음을 연 뒤 끝나지 않고 끊겼고 마지막 되돌림 지점과 맞는다" % point["step"], here, point)
    return Verdict(TO_STOP, "멈춤 '%s'의 답을 대조한 뒤 끝나지 않고 끊겼고 마지막 되돌림 지점과 맞는다" % point["stop_file"],
                   here, point)


def reshown(progress_path, key, rows):
    """걸음 열기 지점으로 되돌린 뒤 start 전에 다시 끊겨 부르는 쪽이 다시 보인 멈춤(진행 상태 파일 waiting_file 이 그 지점에 답한
    멈춤)에, 그 지점으로 처음 되돌릴 때 받은 답과 다른 답이 왔는가. judge 가 이 까닭으로 「그대로」를 내는 경우다(18a 3.7절,
    작업목록 33-5). 이 상태의 설계 리포트는 그 멈춤의 앞 답을 반영한 뒤라 멈춤 질문 파일 검사가 「중단」만 리포트와 견주지 않고
    받는다. 파일을 쓰지 않는다. 진행 상태 파일을 읽지 못하면 progress.Stop(종료 2)."""
    work, name = pg.name_of(progress_path)
    state = read_state(progress_path)
    here, point = last(work, name)
    return at_start_point(work, state, here, point, key) and other_answer(here, rows) \
        and pg.same_name(state.get("waiting_file"), point.get("answered"))


def copy_in(src, dst):
    """임시 파일(폴더)에 복사한 뒤 바꿔 넣는다."""
    if os.path.isdir(src):
        tmp = tempfile.mkdtemp(prefix=".restore-", dir=os.path.dirname(dst))
        try:
            shutil.copytree(src, os.path.join(tmp, "x"))
            os.rename(os.path.join(tmp, "x"), dst)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        return
    fd, tmp = tempfile.mkstemp(prefix=".restore-", dir=os.path.dirname(dst))
    os.close(fd)
    try:
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
    except OSError:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def put_back(work, name, here, point):
    """실행 산출물 묶음을 지점과 같게 만든다(18a 3.6절 2·3번). 지점에 없거나 내용이 다른 파일은 보관 폴더로 옮기고, 지점에 있는데
    없는 파일은 복사해 넣는다. 입력 사본 폴더는 폴더째 견주고 옮긴다. (보관 폴더, 옮긴 파일)."""
    import fix_plan as fp
    copies = fp.idl.COPIES
    want, src = point["files"], os.path.join(here, FILES)
    now = {rel: sha256(p) for rel, p in bundle(work, name).items()}

    def inside(files):
        return {rel: h for rel, h in files.items() if rel.startswith(copies + "/")}

    stale = [os.path.join(work, rel) for rel, h in now.items() if "/" not in rel and want.get(rel) != h]
    folder = os.path.join(work, copies)
    if os.path.isdir(folder) and (inside(now) != inside(want) or not os.path.isdir(os.path.join(src, copies))):
        stale.append(folder)
    box, moved, failed = fp.archive_into(work, stale)
    if failed:
        raise pg.WriteFail("되돌릴 때 밀려나는 파일을 보관 폴더로 옮기지 못했다: %s"
                           % "; ".join("%s(%s)" % (f["파일"], f["까닭"]) for f in failed))
    try:
        for rel in sorted(want):
            if "/" not in rel and not os.path.exists(os.path.join(work, rel)):
                copy_in(os.path.join(src, rel), os.path.join(work, rel))
        if os.path.isdir(os.path.join(src, copies)) and not os.path.isdir(folder):
            copy_in(os.path.join(src, copies), folder)
    except OSError as e:
        raise pg.WriteFail("되돌림 지점의 파일을 작업 폴더에 복사하지 못했다: %s (%s)" % (work, e.strerror or e))
    return box, moved


def restore(progress_path, key, rows=None):
    """판정하고 되돌린다(18a 3.6절). 진행 상태 파일은 마지막에 state_target 으로 쓴다. 같은 명령을 다시 불러도, 도중에 끊긴 뒤
    다시 불러도 같은 상태로 끝난다. 걸음 열기 지점으로 되돌릴 때 그 지점에 받은 답이 없으면 rows 를 남긴다. (판정, 보관 폴더 또는
    None, 옮긴 파일)."""
    verdict = judge(progress_path, key, rows)
    if verdict.action == STAY:
        return verdict, None, []
    if verdict.action == TO_START and rows is not None and kept_rows(verdict.point_dir) is None:
        try:
            write_json(os.path.join(verdict.point_dir, ANSWER_FILE), {"rows": rows})
        except OSError as e:
            raise pg.WriteFail("되돌림 지점에 받은 답을 남기지 못했다: %s (%s)" % (verdict.point_dir, e.strerror or e))
    work, name = pg.name_of(progress_path)
    box, moved = put_back(work, name, verdict.point_dir, verdict.point)
    target = pg.state_text(verdict.point["state_target"])
    with open(progress_path, encoding="utf-8") as f:
        same = f.read() == target
    if not same:
        pg.write_state(progress_path, verdict.point["state_target"])
    return verdict, (box if moved else None), moved
