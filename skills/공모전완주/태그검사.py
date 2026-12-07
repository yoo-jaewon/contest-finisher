#!/usr/bin/env python3
"""SKILL.md 의 규칙 꼬리표와 지시장부.md, README 의 개수가 서로 맞는지 본다.

터지는 경우 (종료코드 1):
  1. SKILL.md 에 정의된 규칙이 지시장부 어느 줄에도 안 붙어 있다 (근거 없는 규칙)
  2. 지시장부가 가리키는 규칙이 SKILL.md 에 없다 (사라진 규칙)
  3. 지시장부의 줄에 반영 규칙이 하나도 없다 (반영 안 된 지시)
  4. 같은 규칙 번호가 SKILL.md 에 두 번 정의됐다
  5. 지시·경험 번호가 겹치거나 빠졌다
  6. README 에 적힌 개수(지시 N건, 겪은 일 N건, 규칙 N개)가 실제와 다르다
  7. 줄표·물결표·겹꺾쇠가 문서에 들어갔다
"""
import pathlib
import re
import sys

여기 = pathlib.Path(__file__).resolve().parent
루트 = 여기.parent.parent
꼬리표 = re.compile(r"\[((?:시작|찾기|고르기|만들기|내기|기록|결과|보고|금지)-\d+)\]")
금지기호 = {"—": "줄표", "–": "짧은 줄표", "~": "물결표", "〜": "물결표", "«": "겹꺾쇠", "»": "겹꺾쇠"}


def 정의된_규칙(본문):
    정의 = []
    for 줄 in 본문.splitlines():
        m = re.match(r"^- \[((?:시작|찾기|고르기|만들기|내기|기록|결과|보고|금지)-\d+)\]", 줄)
        if m:
            정의.append(m.group(1))
    return 정의


def 장부_줄(본문):
    줄들 = {}
    for 줄 in 본문.splitlines():
        m = re.match(r"^\| ((?:지시|경험)-\d+) \|", 줄)
        if m:
            번호 = m.group(1)
            if 번호 in 줄들:
                줄들[번호 + "#중복"] = []
            줄들[번호] = 꼬리표.findall(줄.rsplit("|", 2)[-2])
    return 줄들


def 검사(스킬, 장부, 읽어보기):
    문제 = []
    정의 = 정의된_규칙(스킬)
    for 규칙 in sorted(set(r for r in 정의 if 정의.count(r) > 1)):
        문제.append(f"규칙 {규칙} 이 SKILL.md 에 두 번 정의됨")
    줄들 = 장부_줄(장부)
    for 번호 in [k for k in 줄들 if k.endswith("#중복")]:
        문제.append(f"장부 번호 {번호[:-3]} 가 두 번 나옴")
    줄들 = {k: v for k, v in 줄들.items() if not k.endswith("#중복")}
    for 갈래 in ("지시", "경험"):
        번호들 = sorted(int(k.split("-")[1]) for k in 줄들 if k.startswith(갈래))
        if 번호들 != list(range(1, len(번호들) + 1)):
            문제.append(f"{갈래} 번호가 1부터 빈틈없이 이어지지 않음: {번호들}")
    인용 = set()
    for 번호, 규칙들 in 줄들.items():
        if not 규칙들:
            문제.append(f"{번호} 에 반영 규칙이 없음")
        for 규칙 in 규칙들:
            인용.add(규칙)
            if 규칙 not in 정의:
                문제.append(f"{번호} 가 가리키는 [{규칙}] 이 SKILL.md 에 없음")
    for 규칙 in 정의:
        if 규칙 not in 인용:
            문제.append(f"[{규칙}] 이 장부 어느 줄에도 안 붙음 (근거 없는 규칙)")
    지시수 = sum(1 for k in 줄들 if k.startswith("지시"))
    경험수 = sum(1 for k in 줄들 if k.startswith("경험"))
    규칙수 = len(set(정의))
    for 이름, 실제, 꼴 in (("지시", 지시수, r"지시 (\d+)건"), ("겪은 일", 경험수, r"겪은 일 (\d+)건"), ("규칙", 규칙수, r"규칙 (\d+)개")):
        적힌 = re.findall(꼴, 읽어보기)
        if not 적힌:
            문제.append(f"README 에 '{이름} N' 개수 줄이 없음")
        for n in 적힌:
            if int(n) != 실제:
                문제.append(f"README 의 {이름} 개수 {n} 이 실제 {실제} 와 다름")
    for 파일이름, 글 in (("SKILL.md", 스킬), ("지시장부.md", 장부), ("README.md", 읽어보기)):
        for 기호, 이름 in 금지기호.items():
            if 기호 in 글:
                문제.append(f"{파일이름} 에 {이름}({기호!r}) 이 있음")
    return 문제, (지시수, 경험수, 규칙수)


def main():
    스킬 = (여기 / "SKILL.md").read_text(encoding="utf-8")
    장부 = (여기 / "지시장부.md").read_text(encoding="utf-8")
    읽어보기 = (루트 / "README.md").read_text(encoding="utf-8")
    문제, (지시수, 경험수, 규칙수) = 검사(스킬, 장부, 읽어보기)
    if 문제:
        for 줄 in 문제:
            print("문제:", 줄)
        sys.exit(1)
    print(f"통과: 지시 {지시수}건, 겪은 일 {경험수}건, 규칙 {규칙수}개 모두 서로 맞음")


if __name__ == "__main__":
    main()
