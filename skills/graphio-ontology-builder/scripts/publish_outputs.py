#!/usr/bin/env python3
"""작업 폴더와 출력 폴더를 정하고, 명령이 완료로 끝날 때 마지막 차수의 사용자용 문서를 출력 폴더에 복사한다
(17 설계 문서 21장, 결정 218~227).

    python3 scripts/publish_outputs.py where [--inputs <inputs.json>] [--out <출력 폴더>] [--work <작업 폴더>]
                                             [--from <받은 파일>] [--name <이름>]
    python3 scripts/publish_outputs.py copy <작업 폴더> <출력 폴더> --name <이름>
    python3 scripts/publish_outputs.py check <작업 폴더> --name <이름>

작업 폴더는 모든 차수의 문서와 작업 파일(회차 사본, 멈춤 질문 파일, 진행 상태 파일, 수정 요청서·계획서, 실행 결과
파일, 입력 사본, 이름 대응표, 출력 기록 파일)을 담는 원본이다. 출력 폴더는 작업 폴더와 같은 위 폴더 아래에 있고,
마지막 완료 차수의 다섯 문서(정의 문서, 설계 리포트, 검증 리포트, 검증 분석 결과, 원천 대조 보고서)를 차수 없는
이름(<이름>-온톨로지-정의.md 등)으로 담는다.

where: 두 폴더를 정한다(21.5절 표, 22.3·22.6·22.9절). --inputs 를 받으면 inputs.json 폴더 기준 output_dir(필수)과
work_dir(없으면 <output_dir>-작업)이다. 두 칸은 비지 않은 상대 경로이고 '..'을 받지 않으며 '.'(inputs.json 폴더 자신)도
받지 않는다. 함께 받은 --out·--work 가 그 값과 다르면 거절한다. --inputs 가 없으면 --work·--out 을 쓴다. --work 만 받으면
출력 폴더는 작업 폴더 출력 기록 파일의 output_dir(이름은 --name, 없으면 --from 파일 이름의 <이름>. 이름이 없고 기록이
여럿이면 그 output_dir 이 하나로 모일 때만 쓴다), 기록이 없으면 작업 폴더 이름 끝의 '-작업'을 뗀 옆 폴더다. --out 만
받으면 작업 폴더는 출력 폴더의 짝 작업 폴더다. 같은 위 폴더 아래에서 출력 기록 파일의 output_dir 이 그 출력 폴더를
가리키는 폴더가 하나면 그 폴더, 없으면 <출력 폴더 이름>-작업, 둘 이상이면 거절한다. --from 을 받고 --work 가 없으면
그 파일의 폴더에 출력 기록 파일(*-출력-기록.json)이나 진행 상태 파일(*-진행.json)이 있거나 그 파일 이름이 스킬이 쓰는
차수 이름(ROUND_NAME)일 때 그 폴더가 작업 폴더다. 아니면 --out 을 받았으면 --out 만 받은 때와 같고, 그 파일의 폴더가
<출력 폴더>/사람-수정/<YYYY-MM-DD> 이면 그 <출력 폴더>가, 아니면 그 파일의 폴더가 출력 폴더다. 아무것도 없으면 명령을
돌리는 폴더에 inputs.json 이 있으면 그것을, 그 폴더가 작업 폴더이면 그 폴더를 쓴다. 두 폴더가 같거나, 위 폴더가
다르거나, 출력 폴더에 출력 기록 파일이나 진행 상태 파일이 있거나, 위 폴더의 inputs.json 이 이 작업 폴더의 출력 폴더를
달리 정하면 거절한다. 폴더 경로와 이름은 NFC 로 맞춰 견준다. 폴더는 만들지 않는다. 결과의 outputs 는 출력 기록 파일이
적은 출력 사본 가운데 지금 출력 폴더에 있는 것이고, started_at 은 where 를 부른 시각이다(실행 결과 elapsed 의 시작).

copy: 작업 폴더에서 검증 분석 결과가 있는 가장 높은 차수 N을 고르고, N차 정의 문서·설계 리포트·검증 리포트·
검증 분석 결과와, N차 설계 리포트 2절 원천 참고 범위가 2~4이면 N차 원천 대조 보고서를 출력 폴더에 바이트 그대로
복사한다. 출력 폴더의 다섯 이름마다, 지금 파일이 이번 원본과 바이트가 같으면 그대로 두고, 앞 출력 기록의 해시와
같으면 덮어쓰거나(이번 결과에 없는 역할이면 지우고), 기록과 다르거나 기록이 없으면 출력 폴더 안 사람-수정/<YYYY-MM-DD>/
로 옮긴 뒤 복사한다(옮길 자리에 같은 이름이 있으면 확장자 앞에 -2, -3). 정의 문서는 맨 앞 '## 규모' 절을 빼고 견주어
이번 원본과 같으면 옮기지 않고 덮어쓴다(검증만 모드가 사본에서 고치는 곳은 규모 표뿐이다). 다섯 이름 밖 파일은 건드리지
않는다. 정의 문서 사본이 바뀌었는데 출력 폴더에 converter 산출물(<정의 문서 이름>-ontology.json, -ontology-report.md)이
있으면 지우지 않고 converter_outputs 에 적는다. 출력 폴더가 없으면 만든다. 사본은 원본과 같은 권한으로, 출력 기록 파일은
umask 를 따른 권한으로 쓴다. 마지막에 작업 폴더 <이름>-출력-기록.json 을 쓴다(칸 name, round, copied_at, output_dir,
files[], removed[], moved[], converter_outputs[]). 앞 기록의 차수가 이번과 같거나 앞 기록이 incomplete 이면 앞 기록의
removed·moved·converter_outputs 를 이어 적는다. 옮기거나 지우거나 쓴 뒤 다른 파일 쓰기가 실패하면 앞 기록에 이번에 쓴
사본과 옮기고 지운 파일을 더하고 incomplete 를 참으로 둔 기록을 쓴 뒤 멈춘다(아무것도 바꾸지 못했으면 앞 기록 그대로). 앞 출력 기록 파일의 형식이 맞지 않으면 거절하고
그 파일을 보관 폴더로 옮기라고 안내한다.

check: 출력 기록 파일이 없거나 읽지 못하거나 형식이 맞지 않거나 incomplete 이거나, 기록 차수가 copy 가 지금 고를
차수와 다르거나, 복사할 역할·원본이 다르거나, 출력 이름이 역할마다 정한 이름이 아니거나, 기록의 출력 폴더가 작업
폴더와 같은 위 폴더 아래 다른 폴더가 아니거나 위 폴더의 inputs.json 이 정한 출력 폴더와 다르거나, 작업 폴더 원본이나
출력 사본의 해시가 기록과 다르면 맞지 않다고 본다. progress.py finish 가 verify 걸음을 닫기 전에 check_record 를 부른다.

출력: 표준 출력에 JSON 하나. 통과하면 code null, message_ko 와 결과 칸이고, 거절·멈춤이면 code·message_ko·
model_hint·detail 이다. 거절·멈춤은 표준 오류에도 사람용 한 줄을 낸다. 글을 자르거나 목록을 접지 않는다.

종료 코드: 0 통과, 1 출력 사본이 마지막 차수와 맞지 않음(OUTPUT_NOT_COPIED), 2 두 폴더를 정하지 못함(FOLDER_INPUT),
3 처리하지 못한 예외(SKILL_UNEXPECTED), 4 출력 쓰기 실패(OUTPUT_WRITE_FAILED).
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import unicodedata

RECORD_SUFFIX = "-출력-기록.json"
PROGRESS_SUFFIX = "-진행.json"
WORK_SUFFIX = "-작업"
HUMAN_DIR = "사람-수정"
# (역할, 파일 이름 조각). 앞 넷은 늘 복사하고, 원천 대조 보고서는 원천 참고 범위 2~4일 때만 복사한다(결정 219)
ROLES = (("정의 문서", "정의"), ("설계 리포트", "설계-리포트"), ("검증 리포트", "검증-리포트"),
         ("검증 분석 결과", "검증-분석-결과"), ("원천 대조 보고서", "원천-대조-보고서"))
ALWAYS = tuple(role for role, _ in ROLES[:4])
SOURCE_REPORT = ROLES[4][0]
CONVERTER_TAILS = ("-ontology.json", "-ontology-report.md")
DEFINITION_HOW = "정비만 고쳤으면 '--verify <옮긴 파일>'로, 설계를 바꿨으면 '--note'로 요청한다"
BROKEN_HINT = ("출력 기록 파일을 작업 폴더 안 보관/<YYYY-MM-DD>/ 로 옮긴 뒤 같은 하위 명령을 다시 부른다. 기록이 없으면 copy 는 "
               "출력 폴더의 다섯 이름 파일을 사람이 고친 파일로 보고 사람-수정/<YYYY-MM-DD>/ 로 옮긴 뒤 복사한다")
SCALE_HEAD = "## 규모"
DATE_DIR = re.compile(r"\d{4}-\d{2}-\d{2}")
REPORT_HOW = "스킬은 이 문서를 다시 읽지 않으므로 고친 뜻을 '--note'로 요청한다"


class Stop(Exception):
    """거절·멈춤. 갈래마다 종료 코드·멈춤 코드·model_hint 가 정해져 있다."""

    exit, code = 2, "FOLDER_INPUT"
    hint = "작업 폴더와 출력 폴더를 같은 위 폴더 아래 서로 다른 폴더로 주고(앱은 inputs.json work_dir) 다시 부른다"

    def __init__(self, message, detail=None, hint=None):
        super().__init__(message)
        self.detail = detail or {}
        if hint:
            self.hint = hint


class NotCopied(Stop):
    exit, code = 1, "OUTPUT_NOT_COPIED"
    hint = ("작업 폴더의 마지막 차수 문서를 갖춘 뒤 'publish_outputs.py copy'를 부르고 'progress.py finish'를 다시 "
            "부른다. 문서를 갖출 수 없으면 실패(스킬 쪽)로 끝낸다")


class WriteFail(Stop):
    exit, code = 4, "OUTPUT_WRITE_FAILED"
    hint = "출력 폴더와 작업 폴더의 쓰기 권한과 남은 공간을 확인한 뒤 같은 하위 명령을 다시 부른다"


class Parser(argparse.ArgumentParser):
    def error(self, message):  # 인자 오류도 거절 형식(종료 2, JSON 하나)으로 낸다
        raise Stop("인자를 읽지 못했다: %s" % message)


def nfc(text):
    return unicodedata.normalize("NFC", text)


def same(a, b):
    """두 경로가 같은 폴더·파일인가. 심볼릭 링크를 풀고 NFC 로 맞춰 견준다(결정 239)."""
    return nfc(os.path.realpath(a)) == nfc(os.path.realpath(b))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def names(folder):
    """폴더의 {NFC 이름: 실제 이름}. 폴더가 없으면 빈 사전."""
    try:
        return {nfc(raw): raw for raw in sorted(os.listdir(folder))}
    except FileNotFoundError:
        return {}
    except OSError as e:
        raise Stop("폴더를 읽지 못했다", {"폴더": folder, "까닭": e.strerror or str(e)})


def is_work(folder):
    """출력 기록 파일이나 진행 상태 파일이 있으면 작업 폴더다."""
    return any(n.endswith(RECORD_SUFFIX) or n.endswith(PROGRESS_SUFFIX) for n in names(folder))


#: 스킬이 쓰는 차수 이름(차수 파일, 회차 사본, 외부 수정 사본, 수정 요청서·계획서, 이름 대응표, 실행 결과). 출력 폴더에는
#: 차수 없는 이름만 두므로(결정 220) 받은 파일 이름이 이 모양이면 그 파일의 폴더는 작업 폴더다. 「인사-CQ-1차.md」처럼
#: 차수로 끝나는 입력 문서 이름은 이 모양이 아니다(결정 237)
DOC_PARTS = r"온톨로지-(?:정의|설계-리포트|검증-리포트|검증-분석-결과|원천-대조-보고서|수정-요청|수정-계획)"
ROUND_NAME = re.compile(r"-%s-[1-9]\d*차(?:-r[1-9]\d*|-외부수정)?\.(?:md|json)$|-(?:이름-대응표|실행결과)-[1-9]\d*차\.json$"
                        % DOC_PARTS)
#: 받은 파일 이름에서 <이름>을 읽는다(결정 234). 사람-수정으로 옮기며 붙은 '-2' 같은 꼬리도 받는다
NAMED = re.compile(r"(.+?)-(?:%s|이름-대응표|실행결과)(?:-[1-9]\d*차)?(?:-r[1-9]\d*|-외부수정)?(?:-[1-9]\d*)?\.(?:md|json)" % DOC_PARTS)


def record_path(work, name):
    return os.path.join(work, "%s%s" % (name, RECORD_SUFFIX))


def output_name(name, part):
    return "%s-온톨로지-%s.md" % (name, part)


# ── where ─────────────────────────────────────────────────────────────────────

def _relative(base, value, key):
    if not isinstance(value, str) or not value.strip():
        raise Stop("inputs.json '%s' 칸이 비지 않은 글자가 아니다" % key, {"칸": key, "값": value})
    parts = value.replace("\\", "/").split("/")
    if os.path.isabs(value) or ".." in parts:
        raise Stop("inputs.json '%s' 칸은 inputs.json 폴더 기준 상대 경로여야 하고 '..'을 받지 않는다" % key,
                   {"칸": key, "값": value})
    if os.path.normpath(value.replace("\\", "/")) == ".":
        raise Stop("inputs.json '%s' 칸이 inputs.json 폴더 자신을 가리킨다. 그 폴더 아래 하위 폴더 이름을 준다" % key,
                   {"칸": key, "값": value})
    return os.path.normpath(os.path.join(base, value))


def _from_inputs(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise Stop("inputs.json 을 읽지 못했다", {"파일": path, "까닭": str(e)})
    if not isinstance(data, dict):
        raise Stop("inputs.json 이 JSON 객체가 아니다", {"파일": path})
    base = os.path.dirname(os.path.abspath(path))
    out = _relative(base, data.get("output_dir"), "output_dir")
    work = data.get("work_dir")
    work = _relative(base, work, "work_dir") if work is not None else out + WORK_SUFFIX
    return work, out


def expected_out(work):
    """작업 폴더의 정해진 출력 폴더(결정 233). 위 폴더들 가운데 inputs.json 이 있고 그 work_dir 이 이 작업 폴더이면 그
    output_dir 이다. 그런 inputs.json 이 없으면 None(대화 실행은 where 가 받은 값과 출력 기록을 따른다)."""
    folder = os.path.dirname(os.path.abspath(work))
    while True:
        path = os.path.join(folder, "inputs.json")
        if os.path.isfile(path):
            try:
                got_work, got_out = _from_inputs(path)
            except Stop:
                got_work = None
            if got_work is not None and same(got_work, work):
                return got_out
        parent = os.path.dirname(folder)
        if parent == folder:
            return None
        folder = parent


def record_faults(rec):
    """출력 기록 파일 칸의 형식 어긋남 목록(결정 233)."""
    faults = []
    if not isinstance(rec.get("name"), str) or not rec["name"]:
        faults.append("name 칸이 비지 않은 글자가 아니다")
    r = rec.get("round")
    if not isinstance(r, int) or isinstance(r, bool) or r < 1:
        faults.append("round 칸이 1 이상 정수가 아니다")
    od = rec.get("output_dir")
    if not isinstance(od, str) or not od.strip() or os.path.isabs(od) or os.path.normpath(od) == ".":
        faults.append("output_dir 칸이 작업 폴더 기준 비지 않은 상대 경로가 아니거나 작업 폴더 자신('.')이다")
    if not isinstance(rec.get("files"), list):
        faults.append("files 칸이 목록이 아니다")
    for key in ("removed", "moved", "converter_outputs"):   # 이력 칸은 없으면 빈 목록으로 본다
        if key in rec and not isinstance(rec[key], list):
            faults.append("%s 칸이 목록이 아니다" % key)
    for i, f in enumerate(rec["files"] if isinstance(rec.get("files"), list) else []):
        if not isinstance(f, dict) or not all(isinstance(f.get(k), str) for k in ("role", "output", "source", "sha256")):
            faults.append("files[%d] 가 role·output·source·sha256 글자 칸을 가진 객체가 아니다" % i)
    if "incomplete" in rec and not isinstance(rec["incomplete"], bool):
        faults.append("incomplete 칸이 참·거짓이 아니다")
    return faults


def read_record(path, broken=Stop):
    """출력 기록 파일 사전. 파일이 없으면 None. 읽지 못하거나 형식이 맞지 않으면 broken(Stop 또는 NotCopied)."""
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError) as e:
        raise broken("출력 기록 파일을 읽지 못했다", {"출력 기록 파일": path, "까닭": str(e)}, hint=BROKEN_HINT)
    faults = ["JSON 객체가 아니다"] if not isinstance(rec, dict) else record_faults(rec)
    if faults:
        raise broken("출력 기록 파일의 형식이 맞지 않는다", {"출력 기록 파일": path, "어긋남": faults}, hint=BROKEN_HINT)
    return rec


def _record_files(work, name=None):
    """작업 폴더의 (이름, 출력 기록 파일 경로) 목록. name 을 받으면 그 이름의 기록만."""
    return [(n[:-len(RECORD_SUFFIX)], os.path.join(work, raw)) for n, raw in names(work).items()
            if n.endswith(RECORD_SUFFIX) and (name is None or n == nfc(name) + RECORD_SUFFIX)]


def _out_of_work(work, name=None):
    """작업 폴더만 받았을 때의 출력 폴더. 그 이름(없으면 모든 이름)의 출력 기록 파일 output_dir 이 하나로 모이면 그 폴더,
    갈리면 거절, 기록이 없으면 이름 끝 '-작업'을 뗀 옆 폴더(결정 234)."""
    outs = {}
    for _, path in _record_files(work, name):
        rec = read_record(path)
        out = os.path.normpath(os.path.join(work, rec["output_dir"]))
        outs.setdefault(nfc(os.path.realpath(out)), out)
    if len(outs) == 1:
        return next(iter(outs.values()))
    if len(outs) > 1:
        raise Stop("작업 폴더에 출력 기록 파일이 여럿이고 적힌 출력 폴더가 서로 다르다. '--name'으로 이름을 준다",
                   {"작업 폴더": work, "출력 폴더 후보": sorted(outs.values())})
    base = nfc(os.path.basename(work))
    if base.endswith(WORK_SUFFIX) and len(base) > len(WORK_SUFFIX):
        return os.path.join(os.path.dirname(work), base[:-len(WORK_SUFFIX)])
    raise Stop("작업 폴더에 출력 기록 파일이 없고 이름이 '-작업'으로 끝나지 않아 출력 폴더를 정하지 못했다. "
               "'--work <그 폴더>'와 '--out <새 출력 폴더>'를 함께 주거나, '--from'과 '--out'을 함께 준다", {"작업 폴더": work})


def _paired_work(out, name=None):
    """출력 폴더만 알 때의 작업 폴더(결정 231). 같은 위 폴더 아래에서 출력 기록 파일의 output_dir 이 이 출력 폴더를
    가리키는 폴더가 하나면 그 폴더, 없으면 <출력 폴더 이름>-작업, 둘 이상이면 거절."""
    parent, found = os.path.dirname(out), []
    try:
        siblings = sorted(os.listdir(parent))
    except OSError:
        siblings = []
    for raw in siblings:
        cand = os.path.join(parent, raw)
        if not os.path.isdir(cand) or same(cand, out):
            continue
        try:
            entries = os.listdir(cand)
        except OSError:
            continue
        for entry in sorted(entries):
            n = nfc(entry)
            if not n.endswith(RECORD_SUFFIX) or (name and n != nfc(name) + RECORD_SUFFIX):
                continue
            rec = _load(os.path.join(cand, entry))
            od = rec.get("output_dir") if rec else None
            if isinstance(od, str) and od.strip() and same(os.path.join(cand, od), out):
                found.append(cand)
                break
    if len(found) > 1:
        raise Stop("출력 폴더를 가리키는 출력 기록 파일이 있는 작업 폴더가 여럿이다. '--work'로 작업 폴더를 준다",
                   {"출력 폴더": out, "작업 폴더 후보": found})
    return found[0] if found else os.path.join(parent, os.path.basename(out) + WORK_SUFFIX)


def _human_parent(folder):
    """폴더가 <출력 폴더>/사람-수정/<YYYY-MM-DD> 이면 그 <출력 폴더>, 아니면 None(결정 231)."""
    up = os.path.dirname(folder)
    if DATE_DIR.fullmatch(nfc(os.path.basename(folder))) and nfc(os.path.basename(up)) == HUMAN_DIR:
        return os.path.dirname(up)
    return None


def name_of(received):
    """받은 파일 이름에서 읽은 <이름>. 스킬이 쓰는 이름이 아니면 None."""
    m = NAMED.fullmatch(nfc(os.path.basename(received))) if received else None
    return m.group(1) if m else None


def check_pair(work, out):
    """두 폴더가 같은 위 폴더 아래 서로 다른 폴더이고 출력 폴더가 작업 폴더가 아닌지 본다. NFC 로 맞춰 견주고, 출력 폴더
    경로는 작업 폴더의 위 폴더 글자로 다시 짓는다."""
    work, out = os.path.abspath(work), os.path.abspath(out)
    detail = {"작업 폴더": work, "출력 폴더": out}
    if same(work, out):
        raise Stop("작업 폴더와 출력 폴더가 같다", detail)
    if not same(os.path.dirname(work), os.path.dirname(out)):
        raise Stop("작업 폴더와 출력 폴더의 위 폴더가 다르다. 두 폴더는 같은 위 폴더 아래 나란히 둔다", detail)
    out = os.path.join(os.path.dirname(work), os.path.basename(out))
    if is_work(out):
        raise Stop("출력 폴더에 출력 기록 파일이나 진행 상태 파일이 있다. 작업 폴더를 출력 폴더로 준 것이면 "
                   "'--work'로 주고, 나누기 전 판본이 쓴 폴더이면 '--out'에 새 폴더를 준다", detail)
    return work, out


def check_expected(work, out):
    """위 폴더의 inputs.json 이 이 작업 폴더의 출력 폴더를 정했으면 out 이 그 폴더인지 본다(결정 233)."""
    exp = expected_out(work)
    if exp is not None and not same(exp, out):
        raise Stop("출력 폴더가 inputs.json 이 정한 출력 폴더와 다르다", {"작업 폴더": work, "출력 폴더": out,
                                                                 "inputs.json 의 출력 폴더": exp})


def where(inputs=None, out=None, work=None, received=None, cwd=None, name=None):
    """(작업 폴더, 출력 폴더) 절대 경로."""
    cwd = cwd or os.getcwd()
    name = name or name_of(received)
    if inputs is None and out is None and work is None and received is None:
        if os.path.isfile(os.path.join(cwd, "inputs.json")):
            inputs = os.path.join(cwd, "inputs.json")
        elif is_work(cwd):
            work = cwd
        else:
            raise Stop("작업 폴더와 출력 폴더를 정할 입력이 없다. '--out'이나 '--work'를 준다", {"명령을 돌리는 폴더": cwd})
    if inputs is not None:
        got_work, got_out = _from_inputs(inputs)
        for given, got, flag in ((work, got_work, "--work"), (out, got_out, "--out")):
            if given is not None and not same(given, got):
                raise Stop("'%s' 값이 inputs.json 값과 다르다" % flag, {flag: os.path.abspath(given), "inputs.json": got})
        work, out = got_work, got_out
    elif work is None and received is not None:
        folder = os.path.dirname(os.path.abspath(received))
        if is_work(folder) or ROUND_NAME.search(nfc(os.path.basename(received))):
            work = folder
        elif out is None:
            out = _human_parent(folder) or folder
    if work is not None and out is None:
        out = _out_of_work(os.path.abspath(work), name)
    elif out is not None and work is None:
        out = os.path.abspath(out)
        work = _paired_work(out, name)
    work, out = check_pair(work, out)
    check_expected(work, out)
    return work, out


# ── 복사할 묶음 ─────────────────────────────────────────────────────────────────

def round_files(work, name):
    """역할마다 {차수: 경로}. 1차는 차수 없는 이름이고, '-1차' 이름이 함께 있으면 차수 없는 이름을 쓴다(결정 239).
    회차 사본·외부수정 파일은 이름이 달라 들지 않는다."""
    found = {role: {} for role, _ in ROLES}
    pats = {role: re.compile(r"%s-온톨로지-%s(?:-([1-9]\d*)차)?\.md" % (re.escape(nfc(name)), part)) for role, part in ROLES}
    for n, raw in names(work).items():
        for role, pat in pats.items():
            m = pat.fullmatch(n)
            if not m:
                continue
            path = os.path.join(work, raw)
            if m.group(1) is None:
                found[role][1] = path
            else:
                found[role].setdefault(int(m.group(1)), path)
    return found


def wanted(work, name):
    """(차수 N, {역할: 작업 폴더 원본 경로}). 마지막 차수의 문서를 갖추지 못하면 NotCopied."""
    files = round_files(work, name)
    analyses = files["검증 분석 결과"]
    if not analyses:
        raise NotCopied("작업 폴더에 '%s'의 검증 분석 결과가 없다" % name, {"작업 폴더": work})
    n = max(analyses)
    missing = [role for role in ALWAYS if n not in files[role]]
    if missing:
        raise NotCopied("작업 폴더에 %d차 문서가 모두 있지 않다" % n, {"작업 폴더": work, "없는 문서": missing})
    pick = {role: files[role][n] for role in ALWAYS}
    if _match_report(pick["설계 리포트"], n):
        if n not in files[SOURCE_REPORT]:
            raise NotCopied("%d차 설계 리포트 2절 원천 참고 범위가 2~4인데 작업 폴더에 %d차 원천 대조 보고서가 없다" % (n, n),
                            {"작업 폴더": work})
        pick[SOURCE_REPORT] = files[SOURCE_REPORT][n]
    return n, pick


def _match_report(report, n):
    """설계 리포트 2절 원천 참고 범위가 원천 대조 보고서를 내는 값(2~4)인가."""
    import design_options as opt
    import design_report_index as dri
    try:
        opts = opt.read_options(dri.read_report(report))
    except (dri.ReportError, opt.OptionRowError) as e:
        raise NotCopied("%d차 설계 리포트 2절 원천 참고 범위를 읽지 못했다" % n, {"설계 리포트": report, "까닭": str(e)})
    return opt.SOURCE_USE[opts.source_use].match_report


# ── 출력 기록 파일 ───────────────────────────────────────────────────────────────

def _load(path):
    """JSON 객체. 없거나 읽지 못하거나 객체가 아니면 None."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _umask_mode():
    """보통 파일 권한(0o666)에서 umask 를 뺀 값(결정 239)."""
    mask = os.umask(0)
    os.umask(mask)
    return 0o666 & ~mask


def _write_atomic(path, write, mode):
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".publish-", dir=os.path.dirname(path))
        with os.fdopen(fd, "wb") as f:
            write(f)
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    except OSError as e:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)
        raise WriteFail("파일을 쓰지 못했다", {"파일": path, "까닭": e.strerror or str(e)})


def _copy_file(src, dst):
    def write(f):
        with open(src, "rb") as s:
            shutil.copyfileobj(s, f)
    _write_atomic(dst, write, stat.S_IMODE(os.stat(src).st_mode))


def _write_record(rec_file, record):
    _write_atomic(rec_file, lambda f: f.write((json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")),
                  _umask_mode())


def _move_aside(out, dst, today):
    folder = os.path.join(out, HUMAN_DIR, today)
    stem, ext = os.path.splitext(os.path.basename(dst))
    try:
        os.makedirs(folder, exist_ok=True)
        to, k = os.path.join(folder, stem + ext), 2
        while os.path.exists(to):
            to, k = os.path.join(folder, "%s-%d%s" % (stem, k, ext)), k + 1
        os.replace(dst, to)
    except OSError as e:
        raise WriteFail("사람이 고친 출력 파일을 옮기지 못했다", {"파일": dst, "까닭": e.strerror or str(e)})
    return to


def _without_scale(path):
    """정의 문서 글에서 맨 앞 '## ' 절이 '## 규모'이면 그 절(다음 '## ' 제목 앞까지)을 뺀 글. 읽지 못하면 None."""
    try:
        with open(path, encoding="utf-8", newline="") as f:
            lines = f.read().splitlines(keepends=True)
    except (OSError, UnicodeDecodeError):
        return None
    for i, line in enumerate(lines):
        if not line.startswith("## "):
            continue
        if line.rstrip() != SCALE_HEAD:
            break
        j = i + 1
        while j < len(lines) and not lines[j].startswith("## "):
            j += 1
        return "".join(lines[:i] + lines[j:])
    return "".join(lines)


def _same_but_scale(a, b):
    """두 정의 문서가 맨 앞 규모 절만 다른가(결정 236)."""
    x = _without_scale(a)
    return x is not None and x == _without_scale(b)


def copy(work, out, name, today=None):
    """출력 폴더를 채우고 출력 기록 파일을 쓴 뒤 결과 사전을 돌려준다."""
    name = nfc(name)
    work, out = check_pair(work, out)
    check_expected(work, out)
    if not os.path.isdir(work):
        raise Stop("작업 폴더가 없다", {"작업 폴더": work})
    n, pick = wanted(work, name)
    rec_file = record_path(work, name)
    prev = read_record(rec_file)
    recorded = {f["output"]: f["sha256"] for f in (prev or {}).get("files", [])}
    today = today or datetime.date.today().isoformat()
    try:
        os.makedirs(out, exist_ok=True)
    except OSError as e:
        raise WriteFail("출력 폴더를 만들지 못했다", {"출력 폴더": out, "까닭": e.strerror or str(e)})
    carry = bool(prev) and (prev.get("round") == n or prev.get("incomplete") is True)
    files, removed, moved, definition_changed = [], [], [], False
    try:
        for role, part in ROLES:
            oname = output_name(name, part)
            dst, src = os.path.join(out, oname), pick.get(role)
            new = sha256(src) if src else None
            cur = sha256(dst) if os.path.isfile(dst) else None
            if cur is not None and cur != new and cur != recorded.get(oname) \
                    and not (role == ALWAYS[0] and src and _same_but_scale(dst, src)):
                to = _move_aside(out, dst, today)
                moved.append({"role": role, "output": oname, "to": os.path.relpath(to, out), "sha256": cur,
                              "recorded_sha256": recorded.get(oname),
                              "how": DEFINITION_HOW if role == ALWAYS[0] else REPORT_HOW})
                cur = None
            if src is None:
                if cur is not None:
                    try:
                        os.unlink(dst)
                    except OSError as e:
                        raise WriteFail("이번 결과에 없는 출력 파일을 지우지 못했다", {"파일": dst, "까닭": e.strerror or str(e)})
                    removed.append(oname)
                continue
            if cur != new:
                _copy_file(src, dst)
                definition_changed = definition_changed or role == ALWAYS[0]
            files.append({"role": role, "output": oname, "source": os.path.basename(src), "sha256": new})
    except WriteFail:
        if files or removed or moved:    # 아무것도 바꾸지 못했으면 앞 기록을 그대로 둔다
            _write_interim(rec_file, prev, name, n, os.path.relpath(out, work), files, removed, moved)
        raise
    stem = output_name(name, ROLES[0][1])[:-len(".md")]
    converter = [stem + tail for tail in CONVERTER_TAILS if os.path.isfile(os.path.join(out, stem + tail))] \
        if definition_changed else []
    if carry:      # 같은 차수를 다시 복사하거나 앞 복사가 끝나지 못함. 앞 복사의 옮김·지움을 잃지 않는다
        removed = _merged(prev.get("removed"), removed)
        moved = _merged(prev.get("moved"), moved)
        converter = _merged(prev.get("converter_outputs"), converter)
    record = {"name": name, "round": n, "copied_at": _now(), "output_dir": os.path.relpath(out, work), "files": files,
              "removed": removed, "moved": moved, "converter_outputs": converter}
    _write_record(rec_file, record)
    return result(work, out, name, record)


def _write_interim(rec_file, prev, name, n, output_dir, files, removed, moved):
    """쓰기 실패로 멈추기 전에 쓰는 끝나지 않은 기록(결정 235). 앞 기록의 파일 해시에 이번에 쓴 사본을 덮고, 옮기고
    지운 파일을 더하며 incomplete 를 참으로 둔다. 기록마저 쓰지 못하면 그대로 둔다(처음 실패를 알린다)."""
    kept = {f["output"]: f for f in (prev or {}).get("files", [])}
    kept.update({f["output"]: f for f in files})
    before = prev or {}
    record = {"name": name, "round": before.get("round", n), "copied_at": _now(), "output_dir": output_dir,
              "files": list(kept.values()),
              "removed": _merged(before.get("removed"), removed) if prev else removed,
              "moved": _merged(before.get("moved"), moved) if prev else moved,
              "converter_outputs": before.get("converter_outputs", []), "incomplete": True}
    try:
        _write_record(rec_file, record)
    except WriteFail:
        pass


def _now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _merged(before, now):
    items = [x for x in (before or []) if x not in now] if isinstance(before, list) else []
    return items + now


def result(work, out, name, record):
    """where·copy 결과 칸. outputs 는 기록이 적은 출력 사본 가운데 지금 있는 것이다."""
    by_role = {f["role"]: f for f in (record or {}).get("files", [])}
    outputs, work_outputs = {}, {}
    for role, _ in ROLES:
        f = by_role.get(role)
        path = os.path.join(out, f["output"]) if f else None
        outputs[role] = path if path and os.path.isfile(path) else None
        work_outputs[role] = os.path.join(work, f["source"]) if f else None
    rec_file = record_path(work, name) if name else None
    return {"code": None, "work_dir": work, "output_dir": out, "round": (record or {}).get("round"),
            "outputs": outputs, "work_outputs": work_outputs,
            "output_record": rec_file if rec_file and os.path.isfile(rec_file) else None,
            "removed": (record or {}).get("removed", []), "moved": (record or {}).get("moved", []),
            "converter_outputs": (record or {}).get("converter_outputs", [])}


# ── check ─────────────────────────────────────────────────────────────────────

def check_record(work, name):
    """출력 기록 파일이 작업 폴더의 마지막 차수와 맞으면 기록 사전. 아니면 NotCopied."""
    work, name = os.path.abspath(work), nfc(name)
    rec_file = record_path(work, name)
    rec = read_record(rec_file, broken=NotCopied)
    if rec is None:
        raise NotCopied("출력 기록 파일이 없다. 출력 폴더에 복사하지 않았다", {"출력 기록 파일": rec_file})
    n, pick = wanted(work, name)
    faults = []
    if rec.get("incomplete") is True:
        faults.append("앞 copy 가 쓰기 실패로 끝나지 못해 기록이 incomplete 이다")
    if nfc(rec["name"]) != name:
        faults.append("기록 이름 %r 가 %r 와 다르다" % (rec["name"], name))
    if rec["round"] != n:
        faults.append("기록 차수 %r 가 작업 폴더의 마지막 차수 %d와 다르다" % (rec["round"], n))
    files = {f["role"]: f for f in rec["files"]}
    if set(files) != set(pick):
        faults.append("기록한 역할 %s 가 복사할 역할 %s와 다르다" % (sorted(files), sorted(pick)))
    out = os.path.normpath(os.path.join(work, rec["output_dir"]))
    try:
        work, out = check_pair(work, out)
        check_expected(work, out)
    except Stop as e:
        faults.append("기록의 출력 폴더 %s: %s" % (out, e))
    parts = dict(ROLES)
    for role, src in sorted(pick.items()):
        f = files.get(role)
        if f is None:
            continue
        if nfc(f["output"]) != output_name(name, parts[role]):
            faults.append("%s 출력 이름 %s 가 정한 이름 %s 가 아니다" % (role, f["output"], output_name(name, parts[role])))
            continue
        if f["source"] != os.path.basename(src):
            faults.append("%s 원본이 기록(%s)과 다르다(%s)" % (role, f["source"], os.path.basename(src)))
        elif sha256(src) != f["sha256"]:
            faults.append("%s 원본 %s 가 복사한 뒤 바뀌었다" % (role, os.path.basename(src)))
        dst = os.path.join(out, f["output"])
        if not os.path.isfile(dst):
            faults.append("%s 출력 사본 %s 가 없다" % (role, dst))
        elif sha256(dst) != f["sha256"]:
            faults.append("%s 출력 사본 %s 가 기록한 해시와 다르다" % (role, dst))
    if faults:
        raise NotCopied("출력 기록 파일이 작업 폴더의 마지막 차수와 맞지 않는다", {"출력 기록 파일": rec_file, "어긋남": faults})
    return rec


# ── 명령줄 ─────────────────────────────────────────────────────────────────────

def build_parser():
    ap = Parser(prog="publish_outputs.py", description="작업 폴더와 출력 폴더를 정하고 마지막 차수 문서를 출력 폴더에 복사한다")
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("where", help="작업 폴더와 출력 폴더를 정한다")
    w.add_argument("--inputs", metavar="<inputs.json>")
    w.add_argument("--out", metavar="<출력 폴더>")
    w.add_argument("--work", metavar="<작업 폴더>")
    w.add_argument("--from", dest="received", metavar="<받은 파일>", help="--create 첫 CQ 문서, --verify 정의 문서, --apply 계획서")
    w.add_argument("--name", metavar="<이름>")
    c = sub.add_parser("copy", help="마지막 차수의 다섯 문서를 출력 폴더에 복사한다")
    c.add_argument("work", metavar="<작업 폴더>")
    c.add_argument("out", metavar="<출력 폴더>")
    c.add_argument("--name", required=True, metavar="<이름>")
    k = sub.add_parser("check", help="출력 기록 파일이 마지막 차수와 맞는지 본다")
    k.add_argument("work", metavar="<작업 폴더>")
    k.add_argument("--name", required=True, metavar="<이름>")
    return ap


def _record_name(work, name):
    """결과에 쓸 이름. 받은 이름, 없으면 작업 폴더의 출력 기록 파일이 하나일 때 그 이름."""
    if name:
        return nfc(name)
    found = [n for n, _ in _record_files(work)]
    return found[0] if len(found) == 1 else None


def run(argv):
    args = build_parser().parse_args(argv)
    if args.cmd == "where":
        started = _now()
        name = nfc(args.name) if args.name else name_of(args.received)
        work, out = where(args.inputs, args.out, args.work, args.received, name=name)
        name = _record_name(work, name)
        res = result(work, out, name, read_record(record_path(work, name)) if name else None)
        res["started_at"] = started
        res["message_ko"] = "작업 폴더와 출력 폴더를 정했다"
        return res
    if args.cmd == "copy":
        res = copy(args.work, args.out, args.name)
        res["message_ko"] = "%d차 문서를 출력 폴더에 복사하고 출력 기록 파일을 썼다" % res["round"]
        return res
    work = os.path.abspath(args.work)
    rec = check_record(work, args.name)
    out = os.path.join(os.path.dirname(work), os.path.basename(os.path.normpath(os.path.join(work, rec["output_dir"]))))
    res = result(work, out, nfc(args.name), rec)
    res["message_ko"] = "출력 기록 파일이 작업 폴더의 마지막 차수와 맞다"
    return res


def main(argv):
    try:
        res = run(argv)
    except Stop as e:
        print("%s: %s" % (e.code, e), file=sys.stderr)
        detail = dict(e.detail, **{"종료 코드": e.exit})
        print(json.dumps({"code": e.code, "message_ko": str(e), "model_hint": e.hint, "detail": detail}, ensure_ascii=False))
        return e.exit
    except Exception as e:  # 처리하지 못한 예외
        message = "출력 복사 스크립트가 예상하지 못한 오류로 멈췄다(%s: %s)" % (type(e).__name__, e)
        print(message, file=sys.stderr)
        print(json.dumps({"code": "SKILL_UNEXPECTED", "message_ko": message, "model_hint": "스크립트를 고치지 말고 사용자에게 알린다",
                          "detail": {"종료 코드": 3}}, ensure_ascii=False))
        return 3
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
