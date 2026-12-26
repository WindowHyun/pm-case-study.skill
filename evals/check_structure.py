#!/usr/bin/env python3
"""6단계형 소제목이 원본(stage-templates.md)과 HTML 템플릿, 예시 문서에서 같은지 확인한다."""
import difflib
import html
import pathlib
import re
import sys

REF = pathlib.Path(__file__).resolve().parent.parent / "references"


def read(name):
    return (REF / name).read_text(encoding="utf-8")


six = read("stage-templates.md").split("## 채용용 압축형")[0]
blocks = re.findall(r"^```\n(.*?)^```$", six, re.S | re.M)
source = [re.sub(r"\s*←.*", "", h) for b in blocks for h in re.findall(r"^### (.+)$", b, re.M)]
targets = {
    "html-template.html": [html.unescape(h) for h in re.findall(r"<h3>(.*?)</h3>", read("html-template.html"))],
    "example-case-study.md": re.findall(r"^### (.+)$", read("example-case-study.md"), re.M),
}
failed = not source
for name, heads in targets.items():
    diff = [d for d in difflib.ndiff(source, heads) if d[0] in "+-"]
    print(f"{name}: {'일치' if not diff else '불일치'} ({len(heads)}개)")
    print("\n".join(diff), end="\n" if diff else "")
    failed |= bool(diff)
sys.exit(int(failed))
