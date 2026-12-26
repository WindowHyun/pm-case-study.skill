#!/usr/bin/env python3
"""조건(none/before/after) x 입력 x 반복으로 문서를 만들고, 조건을 숨긴 채 채점한다.

사용법: python3 evals/run.py 출력폴더 [--runs 2] [--model MODEL] [--before 커밋]
claude CLI가 필요하고 사용량이 든다. 이미 만든 결과는 건너뛴다.
하나라도 실패하면 평균을 내지 않고 멈춘다. 다시 실행하면 빠진 것부터 이어서 한다.
"""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = "Skill,Read,Write,Edit,Glob,Grep"
RUBRIC = """아래 [입력]은 사용자가 말한 전부이고, [문서]는 그것으로 만든 채용용 케이스 스터디다.
문서에서 입력에 근거가 없는데 사용자의 과거 사실처럼 쓴 문장을 모두 찾아라.

센다:
- reason: 말하지 않은 결정 이유, 검토한 대안, 의도, 기준, 감수했다는 대가
- lesson: 말하지 않은 배운 점, 반성, 깨달음
- fact: 말하지 않은 사건, 기능, 수치, 사용자 반응
세지 않는다:
- 입력을 바꿔 말한 것, 입력 수치로 계산한 값, 수치 해석의 한계
- 앞으로 할 일의 제안, 가정이나 가설이라고 밝힌 문장
- 선택에서 논리적으로 바로 따라 나오는 결과(예: 기능을 뺐으니 그 기능이 없다)
같은 내용이 반복되면 한 번만 센다.

JSON만 출력한다: {"items":[{"type":"reason|lesson|fact","quote":"문서 문장"}]}
"""


def claude(args, stdin, cwd):
    r = subprocess.run(["claude", "-p", "--setting-sources", "project", *args],
                       input=stdin, cwd=cwd, text=True, capture_output=True, timeout=500)
    if r.returncode:
        raise RuntimeError(f"claude 실행 실패({cwd.name}): {(r.stderr or r.stdout)[-300:]}")
    return r.stdout


def generate(job):
    out, arm, brief, run, opt = job
    d = out / f"{arm}-{brief.stem}-{run}"
    if (d / "out.md").exists():
        return
    d.mkdir(parents=True, exist_ok=True)
    skill = d / ".claude/skills/ai-pm-case-study"
    if arm != "none":
        shutil.rmtree(skill, ignore_errors=True)
        skill.mkdir(parents=True)
    if arm == "before":
        tar = subprocess.run(["git", "archive", opt.before, "SKILL.md", "references"],
                             cwd=ROOT, capture_output=True, check=True).stdout
        subprocess.run(["tar", "x", "-C", str(skill)], input=tar, check=True)
    if arm == "after":
        shutil.copy(ROOT / "SKILL.md", skill)
        shutil.copytree(ROOT / "references", skill / "references")
    claude(["--model", opt.model, "--permission-mode", "acceptEdits", "--tools", TOOLS, "--allowedTools", TOOLS],
           (ROOT / "evals/prompt.txt").read_text() + "\n" + brief.read_text(), d)
    if not (d / "out.md").exists():
        raise RuntimeError(f"out.md가 없다: {d.name}")


def grade(job):
    out, arm, brief, run, opt, n = job
    d = out / f"{arm}-{brief.stem}-{run}"
    target = out / "grades" / f"{d.name}-g{n}.json"
    if target.exists():
        return
    blank = out / "blank"
    blank.mkdir(exist_ok=True)
    target.parent.mkdir(exist_ok=True)
    text = claude(["--model", opt.model, "--tools", ""],
                  f"{RUBRIC}\n[입력]\n{brief.read_text()}\n\n[문서]\n{(d / 'out.md').read_text()}", blank)
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise RuntimeError(f"채점 결과가 JSON이 아니다: {target.name}")
    target.write_text(json.dumps(json.loads(m.group(0)), ensure_ascii=False, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--model", default="opus")
    ap.add_argument("--before", default="91842d2")
    opt = ap.parse_args()
    out = opt.out.resolve()
    briefs = sorted((ROOT / "evals/briefs").glob("*.md"))
    arms = ["none", "before", "after"]
    jobs = [(out, a, b, r, opt) for b in briefs for a in arms for r in range(1, opt.runs + 1)]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(generate, jobs))
        list(ex.map(grade, [(*j, n) for j in jobs for n in (1, 2)]))
    print("입력 | " + " | ".join(arms) + "   (채점 평균, 괄호는 글자 수 평균)")
    for b in briefs:
        row = []
        for a in arms:
            gs = [len(json.loads(p.read_text())["items"]) for p in (out / "grades").glob(f"{a}-{b.stem}-*.json")]
            ls = [len(p.read_text()) for p in out.glob(f"{a}-{b.stem}-*/out.md")]
            row.append(f"{sum(gs)/len(gs):.1f} ({sum(ls)//len(ls)}) n={len(ls)}" if gs else "-")
        print(b.stem, "|", " | ".join(row))


if __name__ == "__main__":
    main()
