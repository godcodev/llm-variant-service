from app.pipeline.validator import validate_variant, extract_topic_keywords


def test_extract_topic_keywords_basic():
    topic = "Sleep Support Gummies for Adults"
    keywords = extract_topic_keywords(topic)
    assert "sleep" in keywords
    assert "support" in keywords
    assert "gummies" in keywords
    assert "for" not in keywords
    assert "adults" in keywords


def test_validate_variant_too_short():
    topic = "Sample Product"
    text = "Too short"
    result = validate_variant(text, topic)

    assert not result.passed
    assert any("Too short" in r for r in result.reasons)


def test_validate_variant_banned_words():
    topic = "Sample Product"
    text = "This is a MIRACLE product that works instantly"
    result = validate_variant(text, topic)

    assert not result.passed
    reasons_str = "; ".join(result.reasons).lower()
    assert "banned words" in reasons_str
    assert "miracle" in reasons_str


def test_validate_variant_missing_topic_keywords():
    topic = "Sleep Gummies"
    text = "Feel better every night"
    result = validate_variant(text, topic)

    assert not result.passed
    assert any(
        "Does not contain any keyword from topic" in r for r in result.reasons
    )


def test_validate_variant_valid():
    topic = "Sleep Gummies"
    text = "Gentle sleep gummies to help you unwind at night"
    result = validate_variant(text, topic)

    assert result.passed
    assert result.reasons == []


def test_validate_variant_min_length_boundary():
    topic = "Sample Product"
    text = "1234567890"
    result = validate_variant(text, topic)
    reasons = "; ".join(result.reasons)
    assert "Too short" not in reasons


def test_validate_variant_max_length_boundary():
    topic = "Sample"
    text = "x" * 120 + " Sample"
    result = validate_variant(text, topic)
    reasons = "; ".join(result.reasons)
    assert "Too long" not in reasons


def test_banned_word_as_substring_not_matched():
    topic = "Energy Drink"
    text = "Enjoy this superfreezing energy drink tonight"
    result = validate_variant(text, topic)

    reasons = "; ".join(result.reasons).lower()
    assert "banned words" not in reasons
