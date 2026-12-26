#!/usr/bin/env python3
"""케이스 스터디 최종본(.md)의 형식 문제를 자동으로 센다.

사용법: python3 evals/check.py 문서.md [--brief 입력.md]
태그·빈칸 문장·안내 문구형 소제목이 있으면 종료 코드 1.
입력에 없는 숫자는 계산값·예시일 수 있어 목록만 보여 준다. 판단은 사람이 한다.
"""
import argparse
import re
import sys

CHECKS = {
    "검토용 태그": r"\[(?:가정|추가 입력 필요|확인 필요)[^\]]*\]|\{\{",
    "빈칸을 대신한 문장": r"정리하지 (?:못했|않았)|추후 작성|목표 수치 미정|정하지 않았",
    "해당 없음": r"해당 없음",
    "안내 문구형 소제목": r"^#{2,4} .*(?:있으면|있을 때|썼을 때|←).*$",
}


def numbers(text):
    return {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("doc")
    ap.add_argument("--brief")
    a = ap.parse_args()
    text = open(a.doc, encoding="utf-8").read()
    failed = False
    print(f"{a.doc}: {len(text)}자")
    for name, pattern in CHECKS.items():
        hits = re.findall(pattern, text, flags=re.M)
        failed |= bool(hits)
        print(f"  {name}: {len(hits)}")
    if a.brief:
        body = re.sub(r"^\s*(?:#+ .*?\d+\.|\d+\.)", "", text, flags=re.M)
        extra = numbers(body) - numbers(open(a.brief, encoding="utf-8").read())
        print("  입력에 없는 숫자(사람이 확인):", ", ".join(sorted(extra)) or "없음")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
