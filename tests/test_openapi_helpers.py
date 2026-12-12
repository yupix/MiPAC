import pytest
from openapi import SCHEMAS, sample, validate, validate_request


def test_validate_request_reports_unknown_missing_and_wrong_type():
    errors = validate_request("/api/notes/show", {"noteId": 1, "extra": True})
    assert "body: unknown key 'extra'" in errors
    assert any("body.noteId" in e for e in errors)
    assert "body: missing required 'noteId'" in validate_request("/api/notes/show", {})


def test_validate_request_accepts_keys_from_composed_schema():
    assert validate_request("/api/notes/search-by-tag", {"tag": "t", "limit": 10, "i": "x"}) == []


@pytest.mark.parametrize("full", [True, False])
@pytest.mark.parametrize("name", ["Note", "UserLite", "Clip", "DriveFile"])
def test_sample_satisfies_its_schema(name: str, full: bool):
    assert (
        validate(SCHEMAS[name], sample({"$ref": f"#/components/schemas/{name}"}, full=full)) == []
    )
