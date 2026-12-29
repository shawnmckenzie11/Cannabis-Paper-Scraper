"""MCK-391: sex, gender and age remain separate and are recorded only as reported."""
import pytest

pytest.importorskip("jsonschema")
from crn_extraction import extractor


def fields(text, kind="clinical", supplement=None):
    intro = {
        "clinical": "Participants received cannabis treatment.",
        "in_vivo": "Rats received cannabis treatment.",
    }[kind]
    sections = [{"type": "abstract", "text": intro}, {"type": "methods", "text": text}]
    if supplement:
        sections.append({"type": "supplement", "text": supplement})
    result = extractor.extract({"paper_id": 1, "pmid": "1", "source_tier": "pmc_oa_xml", "sections": sections})
    assert result["study_type"] == kind
    rec = result["record"]
    assert extractor.validate(rec) == []
    return {k: v["value"] for k, v in rec["fields"].items() if k.startswith("sgba_")}


def test_separate_reported_sex_gender_and_age():
    got = fields("Biological sex was female; participants' gender identity was non-binary. Participants aged 30 years.")
    assert got == {
        "sgba_sex_reported": "female",
        "sgba_gender_reported": "non-binary",
        "sgba_population_age": "aged 30",
    }


@pytest.mark.parametrize("text,gender", [
    ("Gender: women, men and non-binary participants.", "women, men and non-binary"),
    ("Participants identified as women.", "women"),
    ("The cohort included transgender participants.", "transgender"),
])
def test_explicit_gender_does_not_fill_sex(text, gender):
    assert fields(text) == {"sgba_gender_reported": gender}


@pytest.mark.parametrize("text", [
    "Participants were female.",
    "Participants included women.",
])
def test_sex_field_does_not_fill_gender(text):
    got = fields(text)
    assert "sgba_sex_reported" in got
    assert "sgba_gender_reported" not in got


@pytest.mark.parametrize("text", [
    "Participants received cannabidiol.",
    "Gender was not reported.",
    "Gender differences were discussed.",
    "She was recruited in Canada by Dr. Jane Smith.",
])
def test_missing_demographics_are_not_inferred(text):
    assert fields(text, supplement="Gender: women. Sex: female. Participants aged 40 years.") == {}


@pytest.mark.parametrize("kind", ["clinical", "in_vivo"])
def test_weight_is_not_age(kind):
    assert fields("Subjects were weighing 250 g.", kind) == {}
    assert fields("Subjects were weighing 250 g and were 8 weeks old.", kind) == {
        "sgba_population_age": "8 weeks old"
    }
