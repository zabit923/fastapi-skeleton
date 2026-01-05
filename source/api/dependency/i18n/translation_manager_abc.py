from typing import Protocol, Optional


class TranslationManager(Protocol):
    def gettext(self, key: str, locale: Optional[str] = None) -> str:
        raise NotImplementedError
