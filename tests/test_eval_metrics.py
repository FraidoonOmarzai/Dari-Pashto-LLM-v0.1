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


def test_marker_matching_avoids_false_positives_and_handles_phrases(tmp_path):
    f = tmp_path / "m.csv"
    f.write_text("\ufefflang,afghan_form,other_form,other_variety,meaning\n"
                 "prs,پیسه,پول,Iranian Persian,money\nprs,نل,شیر آب,Iranian Persian,tap\n"
                 "pbt,روغتون,هسپتال,Pakistani Pashto,hospital\n", encoding="utf-8")
    prs = metrics.load_markers(f, "prs")
    assert metrics.has_marker("پولها را شمردم", prs)        # suffix allowed
    assert not metrics.has_marker("پولیس آمد", prs)          # different word, not flagged
    assert metrics.has_marker("شیر آب را ببند", prs)          # two-word marker
    assert not metrics.has_marker("شیر گاو تازه است", prs)    # only one of the two words
    assert metrics.has_marker("هغه هسپتال ته ولاړ", metrics.load_markers(f, "pbt"))
