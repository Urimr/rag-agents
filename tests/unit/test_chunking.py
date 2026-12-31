import pytest

from rag_agents.services.chunking import split_text


def test_pieces_overlap():
    pieces = split_text("abcdefghij", size=4, overlap=1)
    assert pieces == ["abcd", "defg", "ghij", "j"]


def test_short_text_is_one_piece():
    assert split_text("hola", size=800, overlap=100) == ["hola"]


def test_blank_text_gives_nothing():
    assert split_text("   \n  ", size=10, overlap=2) == []


@pytest.mark.parametrize("size,overlap", [(0, 0), (5, 5), (5, -1)])
def test_bad_numbers_fail(size, overlap):
    with pytest.raises(ValueError):
        split_text("abc", size, overlap)
