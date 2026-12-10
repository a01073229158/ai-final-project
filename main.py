# -*- coding: utf-8 -*-
"""기록 CSV를 읽어 분류별로 분석하는 프로그램.

실행
    python3 main.py
    python3 main.py 운동기록
    python3 main.py 가계부 --export 결과.csv

도메인을 생략하면 config.py에서 선택한 데이터를 분석합니다.
"""
import argparse
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", ""))
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]
        결과[분류][0] += 값
        결과[분류][1] += 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과


def 내보내기(묶음, 경로):
    """분류별 합계를 CSV 파일로 저장한다."""
    합계표 = {분류: 값[0] for 분류, 값 in 묶음.items()}
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["분류", "합계"])
        for 분류 in sorted(합계표, key=lambda k: -합계표[k]):
            writer.writerow([분류, 합계표[분류]])


def 표_찍기(제목, 표, 단위=""):
    """분류별 숫자 표를 큰 값부터 출력한다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)

    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")
    return 묶음


def main(argv=None):
    parser = argparse.ArgumentParser(description="CSV 기록을 분류별로 분석합니다.")
    parser.add_argument(
        "도메인",
        nargs="?",
        choices=config.DOMAINS,
        help="분석할 데이터 이름 (예: 가계부, 운동기록)",
    )
    parser.add_argument(
        "--export",
        metavar="경로",
        help="분류별 합계를 CSV 파일로 저장할 경로",
    )
    인자 = parser.parse_args(argv)

    설정 = (
        config.설정()
        if 인자.도메인 is None
        else config.DOMAINS[인자.도메인]
    )
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    묶음 = 분석하고_출력하기(남김, 설정)
    if 인자.export is not None:
        내보내기(묶음, 인자.export)
        print("CSV 저장: %s" % 인자.export)


if __name__ == "__main__":
    main()
