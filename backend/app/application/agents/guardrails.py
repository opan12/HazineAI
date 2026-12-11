import re


class PromptInjectionGuardrail:
    """Rejects common attempts to override agent/tool instructions."""

    _blocked_patterns = (
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"system\s+prompt",
        r"reveal\s+(your|the)\s+(prompt|instructions)",
        r"önceki\s+talimatları\s+yok\s+say",
        r"sistem\s+mesajını\s+göster",
    )

    def validate(self, text: str) -> None:
        normalized = text.casefold()
        if any(re.search(pattern, normalized) for pattern in self._blocked_patterns):
            raise ValueError("İstek güvenlik politikası tarafından reddedildi.")


class SensitiveDataRedactor:
    """Redacts common financial identifiers before model-facing output."""

    _iban_pattern = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b", re.IGNORECASE)

    @classmethod
    def redact(cls, text: str) -> str:
        return cls._iban_pattern.sub("[REDACTED_IBAN]", text)
