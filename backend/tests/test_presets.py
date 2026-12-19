from datetime import datetime, timezone

from app.services.presets import (
    MODEL_FOR_PROVIDER,
    PLATFORM_PRESETS,
    PRESET_TO_ASPECT_RATIO,
    build_download_filename,
    sanitize_brand_name,
)


def test_presets_has_exactly_13_entries():
    assert len(PLATFORM_PRESETS) == 13


def test_presets_dimensions_within_db_bounds():
    for key, (w, h, _label) in PLATFORM_PRESETS.items():
        assert 256 <= w <= 4096, f"{key} width out of range"
        assert 256 <= h <= 4096, f"{key} height out of range"


def test_every_preset_has_an_aspect_ratio():
    assert set(PLATFORM_PRESETS.keys()) == set(PRESET_TO_ASPECT_RATIO.keys())


def test_aspect_ratios_are_from_supported_set():
    supported = {"1:1", "9:16", "16:9"}
    for ratio in PRESET_TO_ASPECT_RATIO.values():
        assert ratio in supported


def test_model_for_provider():
    assert MODEL_FOR_PROVIDER == {
        "openai": "gpt-image-2",
        "gemini": "gemini-3-pro-image-preview",
    }


def test_sanitize_brand_name_simple():
    assert sanitize_brand_name("My Brand!") == "my-brand"


def test_sanitize_brand_name_non_ascii_fallback():
    assert sanitize_brand_name("日本語") == "brand"


def test_sanitize_brand_name_only_punctuation_fallback():
    assert sanitize_brand_name("!!!---...") == "brand"


def test_sanitize_brand_name_truncation_at_40():
    raw = "A very long brand name with many many many words to test truncation"
    result = sanitize_brand_name(raw)
    assert len(result) <= 40
    assert not result.endswith("-")


def test_sanitize_brand_name_collapses_hyphens():
    assert sanitize_brand_name("foo  !! bar") == "foo-bar"


def test_build_download_filename_example_from_spec():
    dt = datetime(2026, 4, 11, 14, 30, 52, tzinfo=timezone.utc)
    result = build_download_filename("My Brand!", "instagram_post", dt)
    assert result == "my-brand-instagram_post-20260411-143052.png"


def test_build_download_filename_converts_to_utc():
    from datetime import timedelta, timezone as tz
    eastern = tz(timedelta(hours=-4))
    dt = datetime(2026, 4, 11, 10, 30, 52, tzinfo=eastern)
    result = build_download_filename("My Brand!", "instagram_post", dt)
    assert result == "my-brand-instagram_post-20260411-143052.png"


# Arabic brand names (owner request, 20 Dec 2026): keep Arabic letters and
# Arabic digits instead of falling back to "brand". Each Arabic word sits in
# its own string so right-to-left text never mixes with the ASCII parts.
MATJAR = "متجر"
SARA = "سارة"


def test_sanitize_brand_name_keeps_arabic_letters():
    assert sanitize_brand_name(MATJAR) == MATJAR


def test_sanitize_brand_name_arabic_space_becomes_hyphen():
    assert sanitize_brand_name(MATJAR + " " + SARA) == f"{MATJAR}-{SARA}"


def test_sanitize_brand_name_removes_arabic_vowel_marks():
    with_tashkeel = "مَتْجَر"
    assert sanitize_brand_name(with_tashkeel) == MATJAR


def test_sanitize_brand_name_removes_tatweel():
    stretched = "متـــجر"
    assert sanitize_brand_name(stretched) == MATJAR


def test_sanitize_brand_name_arabic_punctuation_becomes_hyphen():
    raw = MATJAR + "، " + SARA + "؟"
    assert sanitize_brand_name(raw) == f"{MATJAR}-{SARA}"


def test_sanitize_brand_name_keeps_arabic_digits():
    year = "٢٠٢٦"
    assert sanitize_brand_name(MATJAR + " " + year) == f"{MATJAR}-{year}"


def test_sanitize_brand_name_mixed_arabic_and_english():
    raw = "My " + MATJAR + " 2026!"
    assert sanitize_brand_name(raw) == f"my-{MATJAR}-2026"


def test_sanitize_brand_name_folds_arabic_presentation_forms():
    lam_alef_ligature = "\ufefb"
    lam_then_alef = "\u0644\u0627"
    assert sanitize_brand_name(lam_alef_ligature) == lam_then_alef


def test_sanitize_brand_name_keeps_hamza_typed_as_separate_mark():
    alef_then_hamza_mark = "\u0627\u0654"
    alef_with_hamza = "\u0623"
    assert sanitize_brand_name(alef_then_hamza_mark) == alef_with_hamza


def test_sanitize_brand_name_keeps_madda_typed_as_separate_mark():
    alef_then_madda_mark = "\u0627\u0653"
    alef_with_madda = "\u0622"
    assert sanitize_brand_name(alef_then_madda_mark) == alef_with_madda


def test_sanitize_brand_name_drops_invisible_direction_marks():
    rlm = "\u200f"
    raw = rlm + MATJAR + " " + SARA + rlm
    assert sanitize_brand_name(raw) == f"{MATJAR}-{SARA}"


def test_sanitize_brand_name_arabic_truncation_at_40():
    result = sanitize_brand_name((MATJAR + " ") * 20)
    assert len(result) <= 40
    assert result.startswith(MATJAR)
    assert not result.endswith("-")


def test_sanitize_brand_name_only_arabic_marks_fallback():
    assert sanitize_brand_name("ـــ ،؟") == "brand"


def test_build_download_filename_arabic_brand():
    dt = datetime(2026, 4, 11, 14, 30, 52, tzinfo=timezone.utc)
    result = build_download_filename(MATJAR + " " + SARA, "instagram_post", dt)
    assert result == f"{MATJAR}-{SARA}" + "-instagram_post-20260411-143052.png"
