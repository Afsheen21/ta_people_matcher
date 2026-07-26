from ta_people_matcher.normalize import (
    normalize_cnic, normalize_email, normalize_phone, normalize_name,
)


def test_normalize_cnic_strips_dashes_and_spaces():
    assert normalize_cnic("35202-1234567-1") == "3520212345671"
    assert normalize_cnic("3520212345671") == "3520212345671"
    assert normalize_cnic("35202 1234567 1") == "3520212345671"


def test_normalize_cnic_rejects_wrong_length():
    assert normalize_cnic("352021234567") == ""
    assert normalize_cnic("") == ""
    assert normalize_cnic(None) == ""


def test_normalize_phone_variants_collapse_to_same_value():
    assert normalize_phone("0300-1234567") == normalize_phone("+92 300 1234567")
    assert normalize_phone("03001234567") == normalize_phone("923001234567")


def test_normalize_phone_too_short_is_invalid():
    assert normalize_phone("12345") == ""


def test_normalize_email_lowercases_and_trims():
    assert normalize_email("  Ahmed.Raza@Gmail.com ") == "ahmed.raza@gmail.com"


def test_normalize_name_strips_titles_and_punctuation():
    assert normalize_name("Dr. Ahmed Raza") == "ahmed raza"
    assert normalize_name("  Sara   Khan  ") == "sara khan"