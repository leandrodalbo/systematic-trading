from data_analysis.systems.pir_dpo import pir_dpo_signals


def test_buy_in_bottom_quarter(daily):
    entries, _ = pir_dpo_signals(daily([10, 11, 12, 11, 10, 11, 12]), ma_window=2, pir_window=3)

    assert entries.tolist() == [False, False, False, True, True, False, False]


def test_sell_in_top_quarter(daily):
    _, exits = pir_dpo_signals(daily([10, 11, 12, 11, 10, 11, 12]), ma_window=2, pir_window=3)

    assert exits.tolist() == [False, False, False, False, False, True, True]


def test_middle_no_signal(daily):
    entries, exits = pir_dpo_signals(daily([11, 9, 11, 11]), ma_window=2, pir_window=3)

    assert entries.tolist() == [False, False, False, False]
    assert exits.tolist() == [False, False, False, False]


def test_on_the_level(daily):
    entries, exits = pir_dpo_signals(daily([10, 11, 12, 11, 10, 11, 12]), ma_window=2, pir_window=3, buy_below=0, sell_above=100)

    assert entries.tolist() == [False, False, False, False, False, False, False]
    assert exits.tolist() == [False, False, False, False, False, False, False]


def test_not_ready(daily):
    entries, exits = pir_dpo_signals(daily([12, 11, 10]), ma_window=2, pir_window=3)

    assert entries.tolist() == [False, False, False]
    assert exits.tolist() == [False, False, False]


def test_flat_no_signal(daily):
    entries, exits = pir_dpo_signals(daily([10, 10, 10, 10, 10]), ma_window=2, pir_window=3)

    assert entries.tolist() == [False, False, False, False, False]
    assert exits.tolist() == [False, False, False, False, False]


def test_defaults(daily):
    closes = daily([100 + (day * 7) % 11 for day in range(60)])

    entries, exits = pir_dpo_signals(closes)
    expected_entries, expected_exits = pir_dpo_signals(closes, ma_window=20, pir_window=20, buy_below=25, sell_above=75)

    assert entries.equals(expected_entries)
    assert exits.equals(expected_exits)
    assert (entries.sum(), exits.sum()) == (6, 6)


def test_keeps_dates(daily):
    closes = daily([10, 11, 12, 11])

    entries, exits = pir_dpo_signals(closes, ma_window=2, pir_window=3)

    assert entries.index.equals(closes.index)
    assert exits.index.equals(closes.index)
