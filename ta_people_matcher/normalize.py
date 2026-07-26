import re


def normalize_cnic(raw):
    if not raw:
        return ""
    digits = re.sub(r"\D", "", str(raw))
    return digits if len(digits) == 13 else ""


def normalize_email(raw):
    if not raw:
        return ""
    return str(raw).strip().lower()


def normalize_phone(raw):
    if not raw:
        return ""
    digits = re.sub(r"\D", "", str(raw))
    if len(digits) < 10:
        return ""
    return digits[-10:]


def normalize_name(raw):
    if not raw:
        return ""
    name = str(raw).lower().strip()
    name = re.sub(r"\b(mr|mrs|ms|miss|dr)\b\.?", "", name)
    name = re.sub(r"[^a-z\s]", " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name