import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.services.crossword_generator import CrosswordGenerator


def test_five_words():
    words = ["APPLE", "GRAPE", "LEMON", "MELON", "PEACH"]
    r = CrosswordGenerator([(w, "clue") for w in words]).generate()
    assert r["statistics"]["placed_words"] >= 4


def test_ten_words():
    words = ["PYTHON", "REACT", "DATABASE", "ALGORITHM", "NETWORK", "SERVER", "CLIENT", "BROWSER", "VARIABLE", "FUNCTION"]
    r = CrosswordGenerator([(w, "clue") for w in words]).generate()
    assert r["statistics"]["placed_words"] == 10
    assert r["unplaced_words"] == []


def test_twenty_words():
    words = ["PYTHON","REACT","DATABASE","ALGORITHM","NETWORK","SERVER","CLIENT","BROWSER","VARIABLE","FUNCTION","INTERFACE","COMPONENT","RENDER","STATE","PROPS","HOOKS","CONTEXT","REDUCER","EFFECT","MODULE"]
    r = CrosswordGenerator([(w, "clue") for w in words], time_limit=30).generate()
    assert r["statistics"]["placed_words"] >= 15


def test_multiple_common_letters():
    r = CrosswordGenerator([("HELLO", "a"), ("WORLD", "b")]).generate()
    assert r["statistics"]["placed_words"] == 2


def test_no_common_letters():
    r = CrosswordGenerator([("APPLE", "a"), ("ZZZZZ", "b")]).generate()
    assert r["unplaced_words"] == ["ZZZZZ"] or r["statistics"]["placed_words"] == 1


def test_duplicates():
    r = CrosswordGenerator([("HELLO", "a"), ("HELLO", "b"), ("WORLD", "c")]).generate()
    assert r["statistics"]["placed_words"] == 2


def test_invalid_chars():
    r = CrosswordGenerator([("PY THON!", "a"), ("REACT", "b")]).generate()
    assert any(w["answer"] == "PYTHON" for w in r["words"]) or r["statistics"]["placed_words"] >= 1


def test_empty_clues():
    r = CrosswordGenerator([("PYTHON", ""), ("REACT", "")]).generate()
    assert r["statistics"]["placed_words"] == 2


def test_impossible():
    r = CrosswordGenerator([("ABC", "a"), ("DEF", "b"), ("GHI", "c")]).generate()
    assert r["statistics"]["placed_words"] == 1


def test_numbering():
    r = CrosswordGenerator([("PYTHON", "a"), ("REACT", "b")]).generate()
    nums = [w["number"] for w in r["words"]]
    assert all(n > 0 for n in nums)


def test_directions():
    r = CrosswordGenerator([("PYTHON", "a"), ("REACT", "b")]).generate()
    dirs = {w["direction"] for w in r["words"]}
    assert "across" in dirs and "down" in dirs