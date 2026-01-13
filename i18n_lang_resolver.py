from typing import Any, Iterable, Optional

SUPPORTED_LANGS: tuple[str, ...] = ("en", "ru", "es", "de", "pt", "id")
DEFAULT_LANG: str = "en"

_NORMALIZE: dict[str, str] = {
    "en": "en", "en-us": "en", "en-gb": "en",
    "ru": "ru", "ru-ru": "ru",
    "es": "es", "es-es": "es", "es-mx": "es", "es-419": "es",
    "de": "de", "de-de": "de",
    "pt": "pt", "pt-pt": "pt", "pt-br": "pt",
    "id": "id", "id-id": "id", "in": "id",
}

def _normalize(code: Optional[str]) -> Optional[str]:
    if not code:
        return None
    c = str(code).strip().lower()
    if not c:
        return None
    short = c.split("-", 1)[0]
    if c in _NORMALIZE:
        return _NORMALIZE[c]
    if short in _NORMALIZE:
        return _NORMALIZE[short]
    if short in SUPPORTED_LANGS:
        return short
    return None

def _first_supported(candidates: Iterable[Optional[str]]) -> Optional[str]:
    for x in candidates:
        n = _normalize(x)
        if n and n in SUPPORTED_LANGS:
            return n
    return None

def get_user_lang(
    obj: Any,
    stored_lang: Optional[str] = None,
    *,
    default: str = DEFAULT_LANG,
    supported: Iterable[str] = SUPPORTED_LANGS
) -> str:
    cand_stored = stored_lang

    tg_codes: list[Optional[str]] = []
    try:
        tg_codes.append(getattr(obj, "language_code", None))
        from_user = getattr(obj, "from_user", None)
        if from_user is not None:
            tg_codes.append(getattr(from_user, "language_code", None))
        message = getattr(obj, "message", None)
        if message is not None:
            mu = getattr(message, "from_user", None)
            if mu is not None:
                tg_codes.append(getattr(mu, "language_code", None))
    except Exception:
        pass

    misc_codes: list[Optional[str]] = []
    for key in ("lang", "locale", "language", "user_lang", "preferred_lang"):
        try:
            misc_codes.append(getattr(obj, key, None))
        except Exception:
            pass
        if isinstance(obj, dict):
            misc_codes.append(obj.get(key))  # type: ignore

    candidates = [cand_stored, *tg_codes, *misc_codes]

    lang = _first_supported(candidates)
    if lang:
        return lang

    d = _normalize(default) or DEFAULT_LANG
    return d if d in set(supported) else DEFAULT_LANG
