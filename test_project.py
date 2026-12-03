# -*- coding: utf-8 -*-
import pytest

import config
import main


설정 = config.설정()


def 행(금액, 항목="식비"):
    return {"날짜": "2026-01-01", "항목": 항목, "금액": 금액}


def test_정상_금액은_분석할_행으로_남는다():
    남김, 버림 = main.정제([행("1200")], 설정)

    assert 남김 == [("2026-01-01", "식비", 1200)]
    assert 버림 == {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}


def test_빈_금액은_제외된다():
    남김, 버림 = main.정제([행("")], 설정)

    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


def test_숫자가_아닌_금액은_제외된다():
    남김, 버림 = main.정제([행("문자")], 설정)

    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


@pytest.mark.parametrize(
    "금액, 유효",
    [("0", True), ("1", True), ("100000", True), ("-1", False), ("100001", False)],
)
def test_금액_범위의_경계값을_처리한다(금액, 유효):
    남김, 버림 = main.정제([행(금액)], 설정)

    assert (len(남김) == 1) is 유효
    assert 버림["범위 밖"] == (0 if 유효 else 1)


def test_천_단위_쉼표가_있는_금액을_변환한다():
    남김, 버림 = main.정제([행("35,366")], 설정)

    assert 남김 == [("2026-01-01", "식비", 35366)]
    assert sum(버림.values()) == 0


def test_같은_항목의_금액을_합산해_출력한다(capsys):
    남김, _ = main.정제([행("1200"), 행("800")], 설정)

    main.분석하고_출력하기(남김, 설정)
    출력 = capsys.readouterr().out

    assert "식비" in 출력
    assert "2,000" in 출력
