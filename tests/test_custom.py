import pytest
from assistant.qa import answer

TEST_CASES = [
    ("How many earned leaves do employees get annually?", "4.2"),
    ("Can I carry forward unused earned leave?", "4.2"),
    ("How many sick leaves are available each year?", "4.3"),
    ("What is the work from home limit per week?", "5.1"),
    ("Can I work from home on Wednesday?", "5.1"),
    ("What is the monthly internet allowance?", "5.3"),
    ("What is the hotel limit for G3 in India?", "6.2"),
    ("How much can I claim for using my own car?", "6.5"),
    ("How many days notice must a confirmed G2 employee give?", "8.1"),
    ("How often are company laptops replaced?", "9.2"),
    ("How many public holidays are provided in 2026?", "10.1"),
    ("What is the health insurance cover for parents?", "11.2"),
    ("How many days is the probation period?", "13.1"),
    ("How many hours of learning are provided annually?", "18.1"),
    ("What is the replacement charge for an ID card?", "19.1"),
    ("Can employees work remotely from another country?", "5.4"),
    ("Is there a free bus from the railway station?", None),
    ("Does the company provide free accommodation to employees?", None),
    ("Can employees bring pets to the office?", None),
    ("Does the company provide a gym membership?", None),
]

@pytest.mark.parametrize("question, expected_section", TEST_CASES)
def test_custom_questions(question, expected_section):
    result = answer(question)

    assert set(result.keys()) == {"answer", "section"}

    if expected_section is None:
        assert result["section"] is None
        assert "ask HR" in result["answer"]
    else:
        assert result["section"] is not None
        assert result["section"].startswith(expected_section)