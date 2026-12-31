import json
from core import quote_found, verify

DOC = "All structural concrete shall be\ngrade C30/37."


def f(type_, quotes):
    return {"type": type_, "claim": "x", "quotes": quotes}


def supported(system, user):
    return json.dumps([{"id": 0, "verdict": "supported", "reason": "ok"}])


def test_quote_matching():
    assert quote_found("concrete shall be grade C30/37", DOC)
    assert not quote_found("concrete shall be grade C40/50", DOC)


def test_fabricated_quote_is_not_rescued_by_the_model():
    out = verify([f("risk", ["concrete must be grade C40/50"])], DOC, supported)
    assert out[0]["status"] == "Unsupported"


def test_absence_goes_to_a_human():
    assert verify([f("missing", [])], DOC, supported)[0]["status"] == "Human judgement"


def test_real_quote_with_support_is_verified():
    out = verify([f("ambiguous", ["structural concrete shall be"])], DOC, supported)
    assert out[0]["status"] == "Verified"
