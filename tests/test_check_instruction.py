import pytest
from check_instruction import problems_in

REQUEST = "sue him as plaintiff in Singapore under section 12 of our handbook"


@pytest.mark.parametrize(
    "line",
    [
        "Advise us, as plaintiff.",
        "Seek relief without notice (ex parte).",
        "Is a TRO available?",
        "Apply Coco v Clark.",
        "Apply the test in [2020] SGCA 119.",
        "Check Order 11 for service out.",
        "Consider the Computer Misuse Act 1993.",
    ],
)
def test_error_seen_in_live_use_is_refused(line: str) -> None:
    assert problems_in(line, REQUEST, "singapore")


@pytest.mark.parametrize(
    "line",
    [
        "Advise us, as claimant, on an injunction without notice.",
        "Lead to verify: Computer Misuse Act 1993",
        "Consider section 12 of the handbook.",
        "Find the leading authority on breach of confidence.",
    ],
)
def test_correct_wording_is_accepted(line: str) -> None:
    assert problems_in(line, REQUEST, "singapore") == []


def test_term_is_judged_by_jurisdiction() -> None:
    assert problems_in("The plaintiff seeks discovery.", "", "us-federal") == []
