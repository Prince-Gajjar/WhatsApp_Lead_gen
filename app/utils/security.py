from __future__ import annotations

import hashlib
import re
from typing import Optional

import phonenumbers


def hash_value(value: Optional[str], salt: str) -> Optional[str]:
    if not value:
        return None
    normalized = value.strip().lower().encode("utf-8")
    salted = salt.encode("utf-8") + normalized
    return hashlib.sha256(salted).hexdigest()


def anonymize_email(email: Optional[str]) -> Optional[str]:
    if not email:
        return None
    parts = email.split("@")
    if len(parts) != 2:
        return "***"
    name, domain = parts
    if len(name) <= 2:
        name_masked = "*" * len(name)
    else:
        name_masked = name[0] + "*" * (len(name) - 2) + name[-1]
    return f"{name_masked}@{domain}"


def format_e164(phone: Optional[str]) -> Optional[str]:
    if not phone:
        return None
    digits = re.sub(r"[^\d+]", "", phone)
    try:
        num = phonenumbers.parse(digits, None)
        if not phonenumbers.is_possible_number(num) or not phonenumbers.is_valid_number(num):
            return None
        return phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        return None
