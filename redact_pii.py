def redact_pii(text: str, preserve_last: int = 4, mask_char: str = "*", return_entities: bool = False):
    """
    Redact common PII from text.
    Returns redacted_text or (redacted_text, entities)
    """
    import re

    entities = {"email": [], "phone": [], "ssn": [], "credit_card": [], "ip": [], "date": []}

    def mask_keep_trailing(s: str, keep: int = preserve_last):
        digits = [c for c in s if c.isdigit()]
        if not digits:
            return mask_char * len(s)
        to_keep = digits[-keep:] if keep > 0 else []
        result = []
        kept_count = len(to_keep)
        seen_digits = 0
        for ch in reversed(s):
            if ch.isdigit():
                if seen_digits < kept_count:
                    result.append(to_keep[-1 - seen_digits])
                else:
                    result.append(mask_char)
                seen_digits += 1
            else:
                result.append(ch)
        return "".join(reversed(result))

    def luhn_valid(num_str):
        digits = [int(d) for d in re.sub(r"\D", "", num_str)]
        if len(digits) < 13 or len(digits) > 19:
            return False
        checksum = 0
        parity = len(digits) % 2
        for i, d in enumerate(digits):
            if i % 2 == parity:
                d *= 2
                if d > 9:
                    d -= 9
            checksum += d
        return checksum % 10 == 0

    patterns = []
    patterns.append(("credit_card", re.compile(r"\b(?:\d[ -]*?){13,19}\b")))
    patterns.append(("ssn", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")))
    patterns.append(("ssn", re.compile(r"\b\d{9}\b")))
    patterns.append(("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")))
    patterns.append(("ip", re.compile(r"\b(?:25[0-5]|2[0-4]\d|1?\d{1,2})(?:\.(?:25[0-5]|2[0-4]\d|1?\d{1,2})){3}\b")))
    patterns.append(("date", re.compile(r"\b\d{4}-\d{2}-\d{2}\b")))
    patterns.append(("date", re.compile(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b")))
    patterns.append(("phone", re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}\b")))

    redacted = text
    for label, pat in patterns:
        def repl(m):
            val = m.group(0)
            if label == "credit_card":
                if luhn_valid(val):
                    entities["credit_card"].append(val)
                    return mask_keep_trailing(val, preserve_last)
                return val
            if label == "email":
                entities["email"].append(val)
                try:
                    user, domain = val.split("@", 1)
                    if len(user) <= 2:
                        masked_user = mask_char * len(user)
                    else:
                        masked_user = user[0] + (mask_char * (len(user) - 2)) + user[-1]
                    return f"{masked_user}@{domain}"
                except Exception:
                    return mask_char * len(val)
            if label in ("phone", "ssn"):
                entities[label].append(val)
                return mask_keep_trailing(val, preserve_last)
            if label == "ip":
                entities["ip"].append(val)
                return "[REDACTED_IP]"
            if label == "date":
                entities["date"].append(val)
                return "[REDACTED_DATE]"
            return val
        redacted = pat.sub(repl, redacted)

    if return_entities:
        entities = {k: v for k, v in entities.items() if v}
        return redacted, entities
    return redacted
