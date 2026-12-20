"""Validation de texte saisi par un adulte (pseudonymes, titres de mission).

Les enfants ne saisissent aucun texte libre (CP-05) ; ces règles protègent les données (CP-08).
"""
import re

from .errors import ValidationFailed

_PSEUDONYM = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ0-9_\- ]{3,20}$")
_LABEL = re.compile(r"^[^\x00-\x1f]{3,60}$")
_URL = re.compile(r"(https?://|www\.|\.[a-z]{2,3}(/|$))", re.IGNORECASE)


def _digit_count(value: str) -> int:
    return sum(ch.isdigit() for ch in value)


def _reject_contact_data(value: str, what: str) -> None:
    if "@" in value or _URL.search(value):
        raise ValidationFailed(f"{what}: adresse ou lien interdit")
    if _digit_count(value) >= 7:
        raise ValidationFailed(f"{what}: numéro de téléphone ou identifiant interdit")


def validate_pseudonym(value: str) -> str:
    if not isinstance(value, str):
        raise ValidationFailed("pseudonyme invalide")
    value = value.strip()
    if not _PSEUDONYM.match(value):
        raise ValidationFailed("pseudonyme: 3 à 20 lettres, chiffres, espace, - ou _")
    _reject_contact_data(value, "pseudonyme")
    return value


def validate_label(value: str) -> str:
    if not isinstance(value, str):
        raise ValidationFailed("libellé invalide")
    value = value.strip()
    if not _LABEL.match(value):
        raise ValidationFailed("libellé: 3 à 60 caractères")
    _reject_contact_data(value, "libellé")
    return value
