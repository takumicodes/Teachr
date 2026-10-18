"""Tests for diagram cue detection and educational catalog."""

import pytest
from app.core.diagram_utils import extract_diagram_cue, DIAGRAM_CATALOG


def test_diagram_catalog_presence():
    assert "pulley" in DIAGRAM_CATALOG
    assert "photosynthesis" in DIAGRAM_CATALOG
    assert "atom" in DIAGRAM_CATALOG
    assert "gravity" in DIAGRAM_CATALOG
    assert "dna" in DIAGRAM_CATALOG
    assert "lever" in DIAGRAM_CATALOG


def test_extract_diagram_explicit_tag():
    text = "Let's explore how forces balance in a [DIAGRAM: pulley] system."
    cue = extract_diagram_cue(text)
    assert cue is not None
    assert cue["topic"] == "pulley"
    assert "Mechanical Advantage" in cue["title"]


def test_extract_diagram_keyword_inference():
    text = "How does a pulley reduce effort when lifting weights?"
    cue = extract_diagram_cue(text)
    assert cue is not None
    assert cue["topic"] == "pulley"


def test_extract_diagram_photosynthesis():
    text = "Can you make a diagram of photosynthesis and chloroplasts?"
    cue = extract_diagram_cue(text)
    assert cue is not None
    assert cue["topic"] == "photosynthesis"


def test_extract_diagram_arbitrary_topic():
    # Test that ANY arbitrary topic is extracted dynamically
    text = "Please make a diagram of hydraulic press and then explain"
    cue = extract_diagram_cue(text)
    assert cue is not None
    assert "hydraulic press" in cue["topic"]

    text2 = "Explain electric motor with a diagram"
    cue2 = extract_diagram_cue(text2)
    assert cue2 is not None
    assert "electric motor" in cue2["topic"]


def test_extract_rutherford_and_covalent():
    cue_ruth = extract_diagram_cue("explain rutherford atomic model")
    assert cue_ruth is not None
    assert cue_ruth["topic"] == "rutherford"

    cue_cov = extract_diagram_cue("Explain the formation of covalent bond")
    assert cue_cov is not None
    assert cue_cov["topic"] == "covalent"


def test_extract_diagram_with_last_topic():
    # When user says "Generate the diagram for it. I can't see." with last_topic="atomicity"
    cue = extract_diagram_cue("Generate the diagram for it. I can't see.", last_topic="atomicity")
    assert cue is not None
    assert cue["topic"] == "atomicity"

