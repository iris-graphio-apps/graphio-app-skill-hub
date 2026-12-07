#!/usr/bin/env python3
"""걸음마다 진행 표지 줄을 내고 진행 상태 파일을 쓴다. 진행 상태 파일은 이 스크립트와, 이 스크립트의
함수로 기다리는 멈춤을 적는 멈춤 질문 파일 검사(check_design_report.py --stage 멈춤)만 쓴다.

    python3 scripts/progress.py <진행 상태 파일> start <걸음 식별자> [--n <수>] [--count <건수 이름>=<수> …] [--new-round] [--json]
    python3 scripts/progress.py <진행 상태 파일> wait <멈춤 질문 파일> [--json]
    python3 scripts/progress.py <진행 상태 파일> finish [--count <건수 이름>=<수> …] [--json]

진행 상태 파일은 <작업 폴더>/<이름>-진행.json 이다(작업 폴더와 출력 폴더는 17 설계 문서 21장).

걸음 표: 스크립트 폴더 기준 ../references/dialog-output.md 에서 「## 4. 진행 표지 줄」 절의 첫 표를 실행 때 읽는다.
행은 definition_index.split_row 로 나누고 칸 글자는 백틱을 걷어 읽는다. 머리 칸이 (원문자, 걸음 식별자, 쓰는 차수·모드,
done[] 비움, 문구)와 다르거나, 원문자가 ①~⑧ 밖이거나, 걸음 식별자가 겹치거나, 「done[] 비움」 칸이 「늘」·「아님」·
「--new-round를 받을 때」 밖이면 종료 3 SKILL_VERSION_MISMATCH 이고 파일을 쓰지 않는다. 표 차례가 걸음 차례다.
load_steps(path=None) 는 표 행 목록을 돌려준다. 행마다 원문자·걸음 식별자·비움·문구이고, path 를 주지 않으면 위
문서를 읽는다(다른 도구가 같은 표를 읽을 때 씀).

진행 상태 파일 칸: stage(원문자 한 글자), stage_key(걸음 식별자), step(문구. <n>건 자리는 --n 값으로 채운 글),
started_at(스크립트가 지금 시각을 초까지, 지역 시간대를 붙인 ISO 8601), done(행마다 {stage, stage_key, counts},
counts 는 {이름: 0 이상 정수}), waiting_stop, waiting_file. 걸음 없이 wait 가 새로 만든 파일은 stage·stage_key·step·
started_at 이 null 이다. JSON 은 ensure_ascii 거짓, 들여쓰기 2, 끝에 줄 바꿈 하나로 쓴다.
멈춤 질문 파일 검사는 round_copy_file·answered_file 칸도 적는다(check_design_report.py). done[]를 비우는 start 는 두 칸이
있으면 null 로 비우고(지난 흐름의 회차 사본과 답 파일을 새 흐름에 남기지 않는다, 결정 283), 그 밖에는 두 칸을 그대로 둔다.

start: 걸음 식별자가 표에 없거나, 문구에 <n>건 자리가 있는데 --n 이 없거나 없는데 --n 을 받았거나, --n·--count 값이
0 이상 정수 글자가 아니거나(--count 는 <비지 않은 건수 이름>=<수>), --new-round 를 「done[] 비움」 칸이 「--new-round를
받을 때」가 아닌 걸음에 받았으면 거절한다. 진행 상태 파일이 없으면 done 이 빈 새 파일로 시작하고, 있으면 읽는다(읽지
못하거나 JSON 객체가 아니면 거절). 지금 걸음이 이미 done 에 있는 파일(finish 로 끝난 파일)이면 「done[] 비움」이 「늘」인
걸음이나 --new-round 를 받은 start 만 받는다. 새 걸음의 「done[] 비움」이 「늘」이거나 --new-round 를 받았으면 done 을
비운다(앞 걸음을 옮기지 않고 받은 --count 는 쓰지 않음). 아니면 지금 걸음이 있고 done 에 아직 없으면 {stage, stage_key,
counts}(counts 는 --count 로 받은 건수, 없으면 빈 객체)로 done 끝에 옮긴 뒤, done 에서 새 걸음보다 표 차례가 같거나 뒤인
행을 지운다. stage·stage_key·step·started_at 을 새 걸음 값으로 쓰고 waiting_stop·waiting_file 을 null 로 둔다. 표준
출력에 「[진행 <원문자>/⑧] <step>」 한 줄을 낸다(--json 이면 그 줄을 detail 「진행 표지 줄」에 담음).

wait: 진행 상태 파일이 없으면 done 이 비고 stage·stage_key·step·started_at 이 null 인 새 파일로 시작하고, 있으면
읽는다(읽지 못하거나 JSON 객체가 아니면 거절). 지금 걸음이 없어도 거절하지 않는다. 실행 첫머리의 되묻기
(overwrite)는 start roles 앞에 서기 때문이다. 멈춤 질문 파일을 읽어(읽지 못하거나 JSON 객체가 아니거나 stop 이
s1·s3·s4·s5·s6·overwrite·unreadable 밖이면 거절) waiting_stop 에 stop 값을, waiting_file 에 그 파일 이름(경로를 뺀
이름)을 적는다. done·stage·stage_key·step·started_at 은 그대로다(같은 작업 폴더에 남은 앞 실행의 done 을 묻기 전에
지우지 않음). 표준 출력에는 내지 않는다.

finish: 진행 상태 파일이 없거나 지금 걸음이 없으면 거절한다. 지금 걸음과 관계없이, 이미 done 에 있어도 먼저
publish_outputs.check_record 로 작업 폴더(진행 상태 파일의 폴더)의 출력 기록 파일 <이름>-출력-기록.json 이 마지막 차수와
맞는지 보고, 이어서 같은 작업 폴더에서 출력 기록 파일이 있는 다른 이름도 publish_outputs.check_other_records 로 본다.
하나라도 맞지 않으면 파일을 바꾸지 않고 종료 1 OUTPUT_NOT_COPIED 이고 어긋남에 그 이름을 붙인다(결정 221·238·259). 그 밖에
지금 걸음이 이미 done 에 있으면 파일을 바꾸지 않고 종료 0이다. 지금 걸음이 verify 가 아니면 파일을 바꾸지 않고
거절한다(결정 356). 진행 상태 파일 이름이 <이름>-진행.json 이 아니면 거절한다. 아니면 지금 걸음을 --count
건수와 함께 done 끝에 옮기고 waiting_stop·waiting_file 을 null 로 둔다(stage·stage_key·step 은 그대로). 표준 출력에는
내지 않는다.

쓰기: 같은 폴더의 임시 파일에 쓴 뒤 os.replace 로 바꿔 넣는다. 거절·멈춤에서는 파일을 바꾸지 않는다.

종료 코드: 0 통과, 1 출력 사본이 마지막 차수와 맞지 않음(OUTPUT_NOT_COPIED), 2 거절(PROGRESS_INPUT), 3 처리하지 못한 예외(SKILL_UNEXPECTED)와 걸음 표가 다름
(SKILL_VERSION_MISMATCH), 4 출력 쓰기 실패(OUTPUT_WRITE_FAILED). 거절·멈춤은 표준 오류에 사람용 한 줄을 내고, --json 이면
표준 출력에 JSON 하나(칸 code·message_ko·model_hint·detail, 통과하면 code null, detail 에 「종료 코드」와 진행 상태 파일
경로)를 낸다.
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys
import tempfile
import unicodedata

import definition_index as di

TABLE_DOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "references", "dialog-output.md")
TABLE_SECTION = "## 4. 진행 표지 줄"
TABLE_HEAD = ("원문자", "걸음 식별자", "쓰는 차수·모드", "done[] 비움", "문구")
MARKS = "①②③④⑤⑥⑦⑧"
ALWAYS, NEVER, ON_NEW_ROUND = "늘", "아님", "--new-round를 받을 때"  # 'done[] 비움' 칸 값
COUNT_SLOT = "<n>건"   # 진행 표지 문구의 건수 자리(references/dialog-output.md 4장 표의 `<n>건`. 칸을 읽을 때 백틱은 뗀다)
PROGRESS_SUFFIX = "-진행.json"
STOP_MARKS = ("s1", "s3", "s4", "s5", "s6", "overwrite", "unreadable")
NUMBER = re.compile(r"[0-9]+")

Step = collections.namedtuple("Step", "mark key clear phrase")


class Stop(Exception):
    """파일을 쓰지 않고 멈춘다. 갈래마다 종료 코드·멈춤 코드·model_hint 가 정해져 있다."""

    exit, code, hint = 2, "PROGRESS_INPUT", "인자를 고쳐 같은 하위 명령을 다시 부른다"


class TableMismatch(Stop):
    exit, code = 3, "SKILL_VERSION_MISMATCH"
    hint = "스킬 문서와 스크립트의 판본이 맞지 않는 문제라 인자로 풀리지 않는다. 스크립트를 고치지 말고 사용자에게 알린다"


class WriteFail(Stop):
    exit, code = 4, "OUTPUT_WRITE_FAILED"
    hint = "작업 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 하위 명령을 다시 부른다"


class NotCopied(Stop):
    exit, code = 1, "OUTPUT_NOT_COPIED"
    hint = "'publish_outputs.py copy <작업 폴더> <출력 폴더> --name <이름>'을 부른 뒤 'finish'를 다시 부른다"


class Parser(argparse.ArgumentParser):
    def error(self, message):  # 인자 오류도 거절 형식(종료 2, --json 이면 JSON 하나)으로 낸다
        raise Stop("인자를 읽지 못했다: %s" % message)


def load_steps(path=None):
    """진행 표지 표 행 목록(Step: 원문자·걸음 식별자·비움·문구). 표 차례가 걸음 차례다. 표가 정한 것과 다르면 TableMismatch."""
    path = path or TABLE_DOC
    try:
        lines = di.read_text(path).splitlines()
    except di.ReadError as e:
        raise TableMismatch("진행 표지 표 문서를 읽지 못했다: %s" % e)
    at = next((i for i, ln in enumerate(lines) if ln.strip() == TABLE_SECTION), None)
    if at is None:
        raise TableMismatch("진행 표지 표 문서에 「%s」 절이 없다: %s" % (TABLE_SECTION[3:], path))
    rows = []
    for ln in lines[at + 1:]:
        if ln.startswith("## ") or (rows and not ln.lstrip().startswith("|")):
            break
        if ln.lstrip().startswith("|"):
            rows.append(tuple(c.replace("`", "").strip() for c in di.split_row(ln)))
    if not rows or rows[0] != TABLE_HEAD:
        raise TableMismatch("진행 표지 표 머리 칸이 정한 것과 다르다: %s" % " / ".join(rows[0] if rows else ("표 없음",)))
    steps, seen = [], set()
    for cells in rows[2:]:
        if len(cells) != len(TABLE_HEAD):
            raise TableMismatch("진행 표지 표 행의 칸 수가 머리와 다르다: %s" % " / ".join(cells))
        mark, key, _, clear, phrase = cells
        if len(mark) != 1 or mark not in MARKS:
            raise TableMismatch("진행 표지 표 원문자가 ①~⑧ 밖이다: %s" % mark)
        if not key or key in seen:
            raise TableMismatch("진행 표지 표 걸음 식별자가 비었거나 겹친다: %s" % (key or "빈칸"))
        if clear not in (ALWAYS, NEVER, ON_NEW_ROUND):
            raise TableMismatch("진행 표지 표 'done[] 비움' 칸 값이 정한 셋 밖이다: %s" % clear)
        seen.add(key)
        steps.append(Step(mark, key, clear, phrase))
    return steps


def new_state():
    return {"stage": None, "stage_key": None, "step": None, "started_at": None, "done": [],
            "waiting_stop": None, "waiting_file": None}


def read_json(path, what):
    try:
        data = json.loads(di.read_text(path))
    except di.ReadError as e:
        raise Stop("%s 읽지 못했다: %s" % (what, e))
    except ValueError as e:
        raise Stop("%s 읽지 못했다: %s: %s" % (what, path, e))
    if not isinstance(data, dict):
        raise Stop("%s 읽지 못했다: %s: JSON 객체가 아니다" % (what, path))
    return data


def read_state(path, must=False):
    """진행 상태 파일. 없으면 새 파일 값이고, must 가 참이면 거절한다."""
    if not os.path.exists(path):
        if must:
            raise Stop("진행 상태 파일이 없다: %s" % path)
        return new_state()
    data = read_json(path, "진행 상태 파일을")
    done = data.get("done", [])
    if not isinstance(done, list) or not all(isinstance(r, dict) for r in done):
        raise Stop("진행 상태 파일 'done' 칸이 객체 목록이 아니다: %s" % path)
    state = new_state()
    state.update(data)
    state["done"] = list(done)
    return state


def finished(state):
    """지금 걸음이 이미 done 에 있는가(finish 로 끝난 파일)."""
    key = state["stage_key"]
    return key is not None and any(r.get("stage_key") == key for r in state["done"])


def parse_counts(items):
    counts = {}
    for item in items or ():
        name, eq, value = item.partition("=")
        if not eq or not name.strip() or not NUMBER.fullmatch(value):
            raise Stop("'--count' 값이 '<비지 않은 건수 이름>=<0 이상 정수>'가 아니다: %s" % item)
        counts[name.strip()] = int(value)
    return counts


def start(state, steps, args):
    """새 걸음을 연다. 돌려주는 값은 진행 표지 줄이다."""
    order = {s.key: i for i, s in enumerate(steps)}
    if args.key not in order:
        raise Stop("걸음 식별자가 진행 표지 표에 없다: %s" % args.key)
    step = steps[order[args.key]]
    wants_n = COUNT_SLOT in step.phrase
    if wants_n and args.n is None:
        raise Stop("문구에 <n>건 자리가 있는 걸음인데 '--n'이 없다: %s" % step.key)
    if not wants_n and args.n is not None:
        raise Stop("문구에 <n>건 자리가 없는 걸음인데 '--n'을 받았다: %s" % step.key)
    if args.n is not None and not NUMBER.fullmatch(args.n):
        raise Stop("'--n' 값이 0 이상 정수가 아니다: %s" % args.n)
    counts = parse_counts(args.count)
    if args.new_round and step.clear != ON_NEW_ROUND:
        raise Stop("'--new-round'를 받지 않는 걸음이다: %s" % step.key)
    fresh = step.clear == ALWAYS or args.new_round
    if finished(state) and not fresh:
        raise Stop("'finish'로 끝난 진행 상태 파일에 '늘'이 아닌 걸음을 '--new-round' 없이 열었다: %s" % step.key)
    if fresh:
        state["done"] = []
        for key in ("answered_file", "round_copy_file"):
            if key in state:
                state[key] = None
    else:
        if state["stage_key"] is not None and not finished(state):
            state["done"].append({"stage": state["stage"], "stage_key": state["stage_key"], "counts": counts})
        here = order[step.key]
        state["done"] = [r for r in state["done"] if order.get(r.get("stage_key"), -1) < here]
    text = step.phrase.replace(COUNT_SLOT, "%d건" % int(args.n), 1) if wants_n else step.phrase
    state.update(stage=step.mark, stage_key=step.key, step=text,
                 started_at=datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                 waiting_stop=None, waiting_file=None)
    return "[진행 %s/⑧] %s" % (step.mark, text)


def wait(state, stop_path):
    data = read_json(stop_path, "멈춤 질문 파일을")
    if data.get("stop") not in STOP_MARKS:
        raise Stop("멈춤 질문 파일 'stop' 값이 정한 표지(%s) 밖이다: %s" % (" / ".join(STOP_MARKS), data.get("stop")))
    state.update(waiting_stop=data["stop"], waiting_file=os.path.basename(stop_path))


def finish(state, args, path=None):
    """지금 걸음을 done 끝에 옮긴다. 이미 옮겼으면 False(파일을 바꾸지 않음). path 를 받았으면 걸음과 관계없이, 이미
    옮겼어도 먼저 출력 기록 파일을 확인한다(결정 238·259). 1차를 끝낸 뒤 어느 걸음을 열고 2차를 만들어도 복사를 빠뜨린 채
    완료로 끝나지 못한다."""
    if state["stage_key"] is None:
        raise Stop("지금 걸음 없이 'finish'를 불렀다")
    counts = parse_counts(args.count)
    if path is not None:
        check_copied(path)
    if finished(state):
        return False
    if state["stage_key"] != "verify":
        raise Stop("'finish'는 ⑧ verify 걸음을 닫는다. 지금 걸음이 '%s'이다. 'start verify'를 먼저 부른다" % state["stage_key"])
    state["done"].append({"stage": state["stage"], "stage_key": state["stage_key"], "counts": counts})
    state.update(waiting_stop=None, waiting_file=None)
    return True


def check_copied(path):
    """진행 상태 파일 폴더(작업 폴더)의 출력 기록 파일이 마지막 차수와 맞는지 보고, 같은 작업 폴더에서 출력 기록 파일이 있는
    다른 이름도 본다(결정 259). 하나라도 맞지 않으면 어긋남을 모아 NotCopied."""
    import publish_outputs as po
    base = unicodedata.normalize("NFC", os.path.basename(path))
    if not base.endswith(PROGRESS_SUFFIX) or base == PROGRESS_SUFFIX:
        raise Stop("진행 상태 파일 이름이 '<이름>%s' 형식이 아니라 출력 기록 파일을 찾지 못했다" % PROGRESS_SUFFIX)
    work, name = os.path.dirname(os.path.abspath(path)), base[:-len(PROGRESS_SUFFIX)]
    faults, hints = [], []
    for check in (lambda: po.check_record(work, name), lambda: po.check_other_records(work, name)):
        try:
            check()
        except po.Stop as e:
            detail = e.detail.get("어긋남") or [v for k, v in sorted(e.detail.items())]
            faults.append("%s(%s)" % (e, "; ".join(str(x) for x in detail)))
            hints.append(e.hint if isinstance(e, po.NotCopied) and e.hint != po.NotCopied.hint else NotCopied.hint)
    if faults:
        err = NotCopied("; ".join(faults))
        err.hint = ". ".join(dict.fromkeys(hints))
        raise err


def write_state(path, state):
    """같은 폴더의 임시 파일에 쓴 뒤 바꿔 넣는다. 쓰다 실패하면 임시 파일을 남기지 않는다."""
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".progress-", suffix=".json", dir=os.path.dirname(os.path.abspath(path)))
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(state, ensure_ascii=False, indent=2) + "\n")
        os.replace(tmp, path)
    except OSError as e:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)
        raise WriteFail("진행 상태 파일을 쓰지 못했다: %s (%s)" % (path, e.strerror or e))


def build_parser():
    ap = Parser(prog="progress.py", description="진행 표지 줄을 내고 진행 상태 파일을 쓴다")
    ap.add_argument("progress", metavar="<진행 상태 파일>")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start", help="걸음을 연다")
    s.add_argument("key", metavar="<걸음 식별자>")
    s.add_argument("--n", default=None, metavar="<수>", help="문구의 <n>건 자리를 채울 수")
    s.add_argument("--count", action="append", metavar="<건수 이름>=<수>", help="앞 걸음에서 센 건수")
    s.add_argument("--new-round", action="store_true", help="'done[]'를 비우고 연다(그 칸이 '--new-round를 받을 때'인 걸음)")
    w = sub.add_parser("wait", help="기다리는 멈춤을 적는다")
    w.add_argument("stop_file", metavar="<멈춤 질문 파일>")
    f = sub.add_parser("finish", help="지금 걸음을 'done[]' 끝에 옮긴다")
    f.add_argument("--count", action="append", metavar="<건수 이름>=<수>", help="지금 걸음에서 센 건수")
    for p in (s, w, f):
        p.add_argument("--json", action="store_true", help="표준 출력에 JSON 하나를 낸다")
    return ap


def emit(as_json, path, exit_code, code, message, hint, line=None):
    if not as_json:
        if line:
            print(line)
        return
    detail = {"종료 코드": exit_code, "진행 상태 파일": path}
    if line:
        detail["진행 표지 줄"] = line
    print(json.dumps({"code": code, "message_ko": message, "model_hint": hint, "detail": detail}, ensure_ascii=False))


def main(argv):
    as_json, path = "--json" in argv, (argv[0] if argv else None)
    try:
        args = build_parser().parse_args(argv)
        as_json, path, line = args.json, args.progress, None
        if args.cmd == "start":
            steps = load_steps()
            state = read_state(path)
            line = start(state, steps, args)
            write_state(path, state)
            message = "걸음을 열고 진행 상태 파일을 썼다"
        elif args.cmd == "wait":
            state = read_state(path)
            wait(state, args.stop_file)
            write_state(path, state)
            message = "기다리는 멈춤을 진행 상태 파일에 적었다"
        else:
            state = read_state(path, must=True)
            if finish(state, args, path):
                write_state(path, state)
                message = "지금 걸음을 'done' 끝에 옮겼다"
            else:
                message = "지금 걸음이 이미 'done'에 있어 진행 상태 파일을 바꾸지 않았다"
    except Stop as e:
        print("진행 상태 파일을 쓰지 않았다: %s" % e, file=sys.stderr)
        emit(as_json, path, e.exit, e.code, str(e), e.hint)
        return e.exit
    except Exception as e:  # 처리하지 못한 예외
        message = "진행 스크립트가 예상하지 못한 오류로 멈췄다(%s: %s)" % (type(e).__name__, e)
        print("진행 상태 파일을 쓰지 않았다: %s" % message, file=sys.stderr)
        emit(as_json, path, 3, "SKILL_UNEXPECTED", message, "스크립트를 고치지 말고 사용자에게 알린다")
        return 3
    emit(as_json, path, 0, None, message, None, line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
