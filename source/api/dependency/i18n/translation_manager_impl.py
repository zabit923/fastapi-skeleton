import gettext
from pathlib import Path

from source.config.settings import settings


class TranslationManagerImpl:
    def __init__(self):
        self.locales_dir = Path(settings.i18n.locales_dir)
        self.default_locale = settings.i18n.default_locale
        self._translations_cache: dict[str, gettext.NullTranslations] = {}

    def _get_translation(self, locale: str) -> gettext.NullTranslations:
        locale = locale or self.default_locale
        mo_path = self.locales_dir / locale / "LC_MESSAGES" / "messages.mo"
        if mo_path.exists():
            self._translations_cache[locale] = gettext.GNUTranslations(
                open(mo_path, "rb")
            )
        else:
            self._translations_cache[locale] = gettext.NullTranslations()
        return self._translations_cache[locale]

    def gettext(self, key: str, locale: str) -> str:
        translation = self._get_translation(locale)
        translated_text = translation.gettext(key)
        return translated_text
