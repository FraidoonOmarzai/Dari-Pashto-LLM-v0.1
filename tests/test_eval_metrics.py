from eval import metrics


def test_chrf_identical_is_100():
    assert metrics.chrf_pp(["موتر سرخ است."], ["موتر سرخ است."]) == 100.0


def test_parse_choice_handles_persian_digits():
    assert metrics.parse_choice("گزینه ۳ درست است") == "3"
    assert metrics.parse_choice("The answer is 2.") == "2"
    assert metrics.parse_choice("none") is None


def test_english_match_aliases():
    assert metrics.english_match("The capital is Paris.", ["Paris"])
    assert metrics.english_match("It has 7 days", ["7", "seven"])
    assert not metrics.english_match("Lyon", ["Paris"])


def test_marker_rate_flags_iranian_forms():
    markers = metrics.load_markers(lang="prs")
    assert metrics.has_marker("من با ماشین رفتم", markers)
    assert metrics.has_marker("ماشين‌ها", markers)  # Arabic yeh + ZWNJ suffix
    assert not metrics.has_marker("من با موتر رفتم", markers)
    assert metrics.marker_rate(["با ماشین", "با موتر"], markers) == 50.0
