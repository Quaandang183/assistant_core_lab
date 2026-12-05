"""Lab 8 H1: prove (or replace) an AI-written function.  `route` was extended with an AI tool in Lab 3
(help + exam-absence keywords, see docs/ai-use-log.md).  These tests probe its edge cases."""
import pytest

from assistant_core.models import Intent
from assistant_core.router import route

OFFICES = {"phong dao tao", "student affairs"}


def test_empty_and_blank_input_fall_back_to_rule():
    assert route("", OFFICES) is Intent.RULE
    assert route("   ", OFFICES) is Intent.RULE


@pytest.mark.parametrize("text", ["HELLO", "  hi!  ", "Hey?"])
def test_greeting_ignores_case_spaces_and_punctuation(text):
    assert route(text, OFFICES) is Intent.GREETING


@pytest.mark.parametrize("text", ["xin chào", "Xin Chào!", "trợ giúp", "hướng dẫn"])
def test_vietnamese_with_diacritics_is_understood(text):
    """Found by H1: 'xin chào' (with accents) used to be treated as a rule question."""
    assert route(text, OFFICES) in (Intent.GREETING, Intent.HELP)


def test_vietnamese_office_name_with_diacritics():
    assert route("Phòng Đào Tạo ở đâu", OFFICES) is Intent.OFFICE


def test_exam_absence_in_vietnamese_and_english():
    assert route("tôi vắng thi thì sao", OFFICES) is Intent.EXAM_ABSENCE
    assert route("What if I MISSED EXAM?", OFFICES) is Intent.EXAM_ABSENCE


def test_very_long_input_is_still_routed_quickly():
    assert route("tuition " + "x" * 100_000, OFFICES) is Intent.FEE


@pytest.mark.parametrize("bad", [None, 123, ["hi"]])
def test_wrong_type_raises_a_clear_error(bad):
    with pytest.raises(TypeError):
        route(bad, OFFICES)
