"""Règles locales pour classifier le texte de messages structurés."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

RULES = (
    ("VENTE", "nouvelle_commande", r"nouvelle commande|commande recue"),
    ("QUESTION_CLIENT", "question_acheteur", r"question (?:d un acheteur|d un client|client)|nouvelle question"),
    ("NEGOCIATION", "proposition_prix", r"proposition de prix|offre de prix|contre offre"),
    ("NOTIFICATION_TECHNIQUE", "operation_technique", r"import|export|synchronisation"),
)


@dataclass(frozen=True)
class Classification:
    category: str | None
    rule: str
    needs_review: bool


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    unaccented = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(re.findall(r"[^\W_]+", unaccented))


def classify_message(message: object) -> Classification:
    """Classer les champs subject et body sans modifier ni journaliser le message."""
    if not isinstance(message, dict):
        raise ValueError("Le message doit être un objet JSON.")

    fields = [message.get(name, "") for name in ("subject", "body")]
    if any(not isinstance(field, str) for field in fields):
        raise ValueError("Les champs subject et body doivent être des chaînes.")

    texts = [_normalize(field) for field in fields]
    if not any(texts):
        raise ValueError("Le message doit contenir un sujet ou un corps exploitable.")

    matches = [
        (category, rule)
        for category, rule, pattern in RULES
        if any(re.search(rf"\b(?:{pattern})\b", text) for text in texts)
    ]
    if len(matches) > 1:
        return Classification(None, "regles_concurrentes", True)
    if matches:
        category, rule = matches[0]
        return Classification(category, rule, False)
    return Classification("AUTRE", "aucune_regle", False)
