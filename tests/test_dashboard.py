from data_pilot.ui.dashboard import (
    _format_brl,
    _format_integer,
    _format_month_label,
)


def test_format_brl_uses_brazilian_format():
    assert _format_brl(13221498.11) == "R$ 13.221.498,11"


def test_format_integer_uses_brazilian_format():
    assert _format_integer(96478) == "96.478"


def test_format_integer_handles_zero():
    assert _format_integer(0) == "0"


def test_format_month_label_uses_portuguese_abbreviation():
    assert _format_month_label("2016-09") == "set/2016"
    assert _format_month_label("2017-01") == "jan/2017"


def test_format_month_label_handles_december():
    assert _format_month_label("2018-12") == "dez/2018"
