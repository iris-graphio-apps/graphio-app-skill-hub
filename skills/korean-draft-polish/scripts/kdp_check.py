#!/usr/bin/env python3
r"""형태가 정해진 규범 오류와 뜻이 맞지 않는 낱말을 rules.tsv로 찾는다.

걸린 곳은 바로 고칠 곳이 아니라 점검이 문맥을 보고 판단할 곳이다.
코드, 인용 줄, 따옴표와 「」 안은 말을 들어 보인 곳으로 보고 건너뛴다.
걸린 곳이 있으면 1, 없으면 0, 인자가 없거나 파일을 읽지 못하면 2로 끝난다.
걸린 곳마다 `경로:줄\t걸린 글자\tid\t바꿔 쓸 말\t근거` 한 줄을 낸다. 줄 번호는 편집기와 grep -n처럼 \n으로 센다.
칸 안의 탭과 줄을 끊는 글자(\f, U+2028 등)는 \t, \x0c, \u2028처럼 적어 한 줄 다섯 칸을 지킨다.

    python3 kdp_check.py 문서.md [문서2.md ...]
"""
import re
import sys
import unicodedata
from pathlib import Path

RULES = Path(__file__).with_name("rules.tsv")
USAGE = "사용법: python3 kdp_check.py 문서.md [문서2.md ...]"
QUOTE = 0
SPACES = re.compile(" *")
ITEM = re.compile(r"(?:[-+*]|(\d{1,9})[.)])( +|$)")
LEAF = re.compile(r"(?P<heading>#{1,6}(?: |$))|(?P<fence>`{3,}(?!.*?`)|~{3,}(?![~^]))|(?P<under>(?:=+|-+) *$)")
CLOSE = re.compile(r" {0,3}(`{3,}|~{3,}) *")
TICKS = re.compile(r"(?<!\\)(\\*)(`+)")
ATOM = re.compile(r"\\.|\[\^?\]?(?:\\.|[^\]])*\]|[()|]")
NUMBERED = re.compile(r"^#{1,6}[ ]+([1-9]\d?(?:\.[1-9]\d?)*)(\.?)[ ]+(\S.*?)[ ]*$")
QUOTES = (("“", "”"), ("‘", "’"), ('"', '"'), ("'", "'"))
ZONES = (re.compile("「[^「」\n]*」"),
         *(re.compile(rf"(?<![A-Za-z0-9]){o}(?P<body>[^{o}{c}\n]*){c}(?![A-Za-z0-9])") for o, c in QUOTES))
MASK = "\ue000"
FINALS = {"ㄹ받침": {8}, "ㅅ받침": {19}, "받침없음": {0}, "받침없음ㄴ받침": {0, 4}, "ㄴ밖받침": set(range(28)) - {0, 4},
          "받침있음": set(range(1, 28)), "ㄱㄷㅂ받침": {1, 2, 3, 7, 9, 14, 17, 18, 19, 20, 22, 23, 24, 25, 26}}
SLOT = re.compile(r"\{([ㄱ-ㅎ가-힣]\w*)\}")
ESCAPES = {ord(c): repr(c)[1:-1] for c in "\t\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029"}


def word(form):
    """낱말 행의 패턴. 용언은 활용형까지 잡되, 받침 없는 두 글자 이하 어간은 그 뒤에 받침 글자가 붙은 다른 낱말(무인, 게시판)과 겹쳐 사전 형태만 잡는다.
    그 밖의 낱말은 닫힌 꼬리(끝, 세 글자부터 긴끝)로 끝나는 데까지만 잡는다. 오른쪽 경계를 열어 두지 않는다."""
    if form.endswith("하다"):
        return re.escape(form[:-2]) + "{하다}"
    if form.endswith("다"):
        return re.escape(form[:-1]) + ("{어미}" if (ord(form[-2]) - 0xAC00) % 28 or len(form) > 3 else "다(?![가-힣])")
    return re.escape(form) + ("{긴끝}" if len(form) > 2 else "{끝}")


def branches(pattern):
    """예외 칸을 맨 바깥 |에서 갈라 갈래마다 따로 컴파일한다. 그래야 갈래를 더해도 다른 갈래의 맞음이 사라지지 않는다."""
    cuts, depth = [-1], 0
    for m in ATOM.finditer(pattern):
        depth += (m.group() == "(") - (m.group() == ")")
        cuts += [m.start()] if m.group() == "|" and not depth else []
    return [re.compile(pattern[a + 1:b]) for a, b in zip(cuts, cuts[1:] + [len(pattern)]) if pattern[a + 1:b]]


def literal(compiled):
    """패턴이 맞은 글에 반드시 들어 있는 한글 글자열 가운데 가장 긴 것. 없으면 빈 글자열이다.
    패턴 맨 바깥(묶음, 글자 모음, \\로 시작하는 것의 밖)에 그대로 적혔고 뒤에 ?*+{가 붙지 않은 한글만 센다. 맨 바깥에 |가 있으면 세지 않는다."""
    pattern, depth, at, top = compiled.pattern, 0, 0, []
    for m in ATOM.finditer(pattern):
        if m.group() == "|" and not depth or compiled.flags & re.VERBOSE:
            return ""
        top += [pattern[at:m.start()]] if not depth else []
        depth += (m.group() == "(") - (m.group() == ")")
        at = m.end()
    return max(re.findall(r"[가-힣]+(?![?*+{])", "\n".join(top + [pattern[at:]])), key=len, default="")


def load_rules(path=RULES):
    """자리 행은 뒤 행들이 패턴과 예외 칸에 {이름}으로 끼워 쓰는 조각이고, 꼬리 행은 패턴 맨 끝에 {이름}으로 적어 걸린 곳 바로 뒤가 그 형태로 닫혔는지 보는 정규식이다.
    낱말·정규식·문단 행이 규칙이다. 문단 행은 괄호 짝처럼 문단을 단위로 하는 규범이라, 줄에서 맞은 자리가 그 줄이 든 문단 글에서도 맞아야 걸린다.
    자리와 꼬리는 쓰기 전에 적혀 있어야 한다."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    slots = {name: "[" + "".join(chr(0xAC00 + i) for i in range(11172) if i % 28 in finals) + "]" for name, finals in FINALS.items()}
    tails, rules, fill = {}, [], lambda m: f"(?:{slots[m.group(1)]})"
    for line in lines:
        rule = dict(zip(head.split("\t"), line.split("\t")))
        pattern = rf"(?<![가-힣]){word(rule['패턴'])}" if rule["종류"] == "낱말" else rule["패턴"]
        name = pattern[pattern.rfind("{") + 1:-1] if pattern.endswith("}") else ""
        rule["tail"] = tails.get(name)
        pattern = SLOT.sub(fill, pattern[:-len(name) - 2] if rule["tail"] else pattern)
        if rule["종류"] == "자리":
            slots[rule["id"]] = pattern
        elif rule["종류"] == "꼬리":
            tails[rule["id"]] = re.compile(pattern)
        else:
            rule["re"] = re.compile(pattern)
            rule["must"] = literal(rule["re"])
            rule["except"] = branches(SLOT.sub(fill, rule["예외"]))
            rules.append(rule)
    return rules


def split_lines(text):
    r"""편집기와 grep -n이 세는 줄로 나눈다. \n에서만 끊고 \r\n의 \r은 뗀다.
    str.splitlines()는 폼 피드, U+2028, 홀로 쓴 \r에서도 끊어 줄 번호가 편집기보다 커진다."""
    lines = unicodedata.normalize("NFC", text).replace("\r\n", "\n").split("\n")
    return lines[:-1] if lines[-1] == "" else lines


def mask(m):
    """구역 글자를 같은 수의 가림 글자로 바꾼다. 따옴표 구역은 따옴표와 그 옆 공백을 남긴다(B30, B31이 그 공백을 본다)."""
    if "body" not in m.re.groupindex:
        return MASK * len(m.group())
    body = m.group("body")
    core = body.strip(" ")
    start = m.start("body") - m.start() + len(body) - len(body.lstrip(" "))
    return m.group()[:start] + MASK * len(core) + m.group()[start + len(core):]


def code_spans(text):
    """문단 글에서 코드 구간(CommonMark 6.1)의 자리. 백틱 열은 그 뒤에서 처음 나오는 같은 길이의 백틱 열에서 닫히고, 그런 열이 없으면 글자로 남는다.
    역슬래시 바로 뒤 백틱은 여는 열에 들지 않는다. 열마다 길이별 목록에 한 번 들고 한 번 빠지므로 글 길이에 비례한 시간에 끝난다."""
    runs = [(m.start(2), m.end(), len(m.group(1)) % 2) for m in TICKS.finditer(text)]
    later = {}
    for k in range(len(runs) - 1, -1, -1):
        later.setdefault(runs[k][1] - runs[k][0], []).append(k)
    k = 0
    while k < len(runs):
        start, end, escaped = runs[k]
        same = later.get(end - start - escaped, [])
        while same and same[-1] <= k:
            same.pop()
        if same:
            k = same.pop()
            yield start + escaped, runs[k][1]
        k += 1


def masked(text):
    """문단 글에서 말을 들어 보인 구역을 가린다. 코드 구간은 문단의 줄을 넘을 수 있고, 「」와 따옴표 짝은 한 줄 안에서만 짝을 짓는다. 줄바꿈과 글자 수는 그대로다."""
    at, parts = 0, []
    for start, end in code_spans(text):
        parts += text[at:start], re.sub("[^\n]", MASK, text[start:end])
        at = end
    text = "".join(parts) + text[at:]
    for zone in ZONES:
        text = zone.sub(mask, text)
    return text


def paragraphs(text):
    """문서의 산문 블록을 (첫 줄 번호, 가린 글)로 낸다. 블록은 문단이거나 # 제목 한 줄이고, 글은 그 블록의 줄을 줄바꿈으로 이은 것이다.
    블록의 줄은 줄 번호가 이어지므로 k번째 줄의 번호는 첫 줄 번호 + k다. 여기에 들지 않은 줄(빈 줄, 코드, 인용, 가로줄, 제목 밑줄)은 산문이 아니다.
    블록 구조는 CommonMark 0.31의 블록 단계를 따른다. stack은 열려 있는 묶음 블록으로, 인용은 QUOTE, 목록 항목은 이어지는 줄이 들여 써야 하는 칸 수다.
    para는 열려 있는 문단의 줄들, fence는 열려 있는 울타리를 연 글자열, bare는 아직 내용이 없는 항목의 stack 자리다."""
    blocks, stack, para, fence, bare = [], [], None, None, None
    for no, line in enumerate(split_lines(text), 1):
        flat = line.expandtabs(4) if line.strip() else ""
        end = len(flat)
        col = depth = 0
        for width in stack:
            at = SPACES.match(flat, col).end()
            if width == QUOTE:
                if at - col > 3 or not flat.startswith(">", at):
                    break
                col = at + 1 + flat.startswith(" ", at + 1)
            elif at == end:
                if depth == bare:
                    break
            elif at - col >= width:
                col += width
            else:
                break
            depth += 1
        bare = None
        if fence:
            close = depth == len(stack) and CLOSE.fullmatch(flat, col)
            if depth == len(stack):
                fence = None if close and close.group(1).startswith(fence) else fence
                continue
            fence = None
        mark = flat.rstrip(" ")[-1:]
        rule = len(flat.rstrip(mark + " ")) if mark and mark in "-_*" else end
        here = para is not None and depth == len(stack)
        while True:
            at = SPACES.match(flat, col).end()
            kind = leaf = None
            if at == end or at - col > 3:
                break
            leaf = LEAF.match(flat, at)
            kind = "rule" if at >= rule and flat.count(mark, at) > 2 else leaf.lastgroup if leaf else None
            if kind == "under":
                kind = "rule" if here else None
            item = ITEM.match(flat, at)
            if kind:
                break
            if flat[at] == ">":
                width = QUOTE
                col = at + 1 + flat.startswith(" ", at + 1)
            elif item and not (here and (item.end() == end or int(item.group(1) or 1) != 1)):
                gap = item.end() - item.start(2)
                width = item.start(2) - col + (gap if 0 < gap < 5 and item.end() < end else 1)
                col += width
                bare = depth if item.end() == end else None
            else:
                break
            del stack[depth:]
            stack.append(width)
            depth, para, here = depth + 1, None, False
        if para is not None and at < end and not kind:
            para.append(line)
            continue
        del stack[depth:]
        para = None
        if kind == "fence":
            fence = leaf.group()
        elif kind == "heading" or not kind and at < end and at - col < 4:
            block = [line]
            para = None if kind else block
            if QUOTE not in stack:
                blocks.append((no, block))
    return [(no, masked("\n".join(lines))) for no, lines in blocks]


def outline(lines):
    """번호 제목 가운데 번호 체계에 든 줄. 1부터 이어진 번호(1.1 → 1.2)가 둘 이상이거나, 그렇게 이어진 번호 바로 아래 첫 번호(2 → 2.1)면 든다.
    번호 뒤에 마침표를 찍은 제목(## 5. 제목)은 그 형태만으로 번호 체계에 들고, 번호 체계에 든 장 안에서는 번호 하나가 빠져도 잇는다(4.1 → 4.3).
    날짜(5.18 민주화 운동), 버전(3.11 이상), 수량(3 단계 설치)을 적은 제목은 이렇게 이어지지 않아 들지 않는다.
    번호만 다르고 제목이 같은 형제 제목(## 1 분기 실적, ## 2 분기 실적)은 번호가 차수·분기·버전 같은 이름의 일부라서 번호 체계에 넣지 않는다.
    제목은 가리기 전 글로 견준다. 가린 글로 견주면 길이만 같은 코드 이름(## 2.1 `a.py`, ## 2.2 `b.py`)이 같은 제목이 된다."""
    heads = [(no, tuple(map(int, m.group(1).split("."))), m.group(2), m.group(3)) for no, line in lines if (m := NUMBERED.match(line))]
    names = {}
    for _, key, _, title in heads:
        names.setdefault((key[:-1], title), set()).add(key)
    seen, run, found = {}, set(), set()
    for no, key, dot, title in heads:
        if len(names[key[:-1], title]) > 1:
            continue
        before, skip, parent = key[:-1] + (key[-1] - 1,), key[:-1] + (key[-1] - 2,), key[:-1]
        if dot or key[-1] == 1 or before in run or (skip in run and parent in run):
            run.add(key)
        for near in (before, skip if parent in run else None, parent if key[-1] == 1 else None):
            found.update([*seen[near], no] if near in run else ())
        seen.setdefault(key, []).append(no)
    return found


def matches(text, rules):
    """규칙의 패턴이 맞은 곳 가운데 꼬리가 닫히고, 번호 제목이면 번호 체계에 들고, 문단 행이면 문단 글에서도 맞고, 예외와 겹치지 않는 곳을 낸다.
    예외는 규칙과 줄마다 한 번, 갈래마다 따로 줄의 모든 자리에서 맞는 글자를 덮어 두고 걸린 곳과 겹치는지만 본다."""
    blocks = paragraphs(text)
    plain = split_lines(text)
    numbered = outline([(no, plain[no - 1]) for first, para in blocks for no in range(first, first + para.count("\n") + 1)])
    for first, para in blocks:
        live = [rule for rule in rules if rule["must"] in para]
        offset = 0
        for no, line in enumerate(para.split("\n"), first):
            for rule in live:
                cover = None
                for m in rule["re"].finditer(line):
                    start, end = m.span("hit") if "hit" in m.re.groupindex else m.span()
                    if (rule["tail"] and not rule["tail"].match(line, m.end())) or ("outline" in m.re.groupindex and no not in numbered):
                        continue
                    if rule["종류"] == "문단" and not rule["re"].match(para, offset + m.start()):
                        continue
                    if cover is None:
                        cover = bytearray(len(line))
                        for branch in rule["except"]:
                            at = 0
                            while e := branch.search(line, at):
                                cover[e.start():e.end()] = b"\1" * (e.end() - e.start())
                                at = e.start() + 1
                    if not any(cover[start:end]):
                        yield no, start, end, rule
            offset += len(line) + 1


def scan(text, rules):
    lines = split_lines(text)
    return [(no, lines[no - 1][start:end], rule) for no, start, end, rule in matches(text, rules)]


def main(paths):
    if not paths:
        print(USAGE, file=sys.stderr)
        return 2
    texts = []
    for path in paths:
        try:
            texts.append((path, Path(path).read_bytes().decode("utf-8-sig")))
        except (OSError, UnicodeDecodeError) as err:
            print(f"{path}: 읽지 못함({err})\n{USAGE}", file=sys.stderr)
            return 2
    rules = load_rules()
    found = 0
    for path, text in texts:
        for no, hit, rule in scan(text, rules):
            cells = (f"{path}:{no}", hit, rule["id"], rule["바꿔 쓸 말"], rule["근거"])
            print("\t".join(cell.translate(ESCAPES) for cell in cells))
            found += 1
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
