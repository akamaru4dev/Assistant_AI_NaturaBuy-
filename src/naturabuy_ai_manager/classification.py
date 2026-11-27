"""Règles locales pour classifier le texte de messages structurés."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

RULES = (
    ("VENTE", "nouvelle_commande", r"nouvelle commande|commande recue"),
    (
        "QUESTION_CLIENT",
        "question_acheteur",
        r"question (?:d un acheteur|d un client|client)|nouvelle question",
    ),
    ("NEGOCIATION", "proposition_prix", r"proposition de prix|offre de prix|contre offre"),
    ("NOTIFICATION_TECHNIQUE", "operation_technique", r"imports?|exports?|synchronisations?|importations?|exportations?"),
)


# Un marqueur de contexte rend une correspondance impropre à un classement certain.
CONTEXT_PATTERN = re.compile(
    r"\b(?:aucun(?:e|s|es)?|pas|sans|ni|jamais|non|"
    r"ancien(?:ne|nes|s)?|precedent(?:e|es|s)?|historique|"
    r"hier|rappel|archive(?:s|e|es)?|citation|cite|exemple|simulation)\b"
)
QUOTE_PATTERN = re.compile(r'^>|[«»“”"]')
REPLY_PATTERN = re.compile(r"^(?:on .+ wrote|le .+ a ecrit)$")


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

    segments = []
    for field in fields:
        quoted_thread = False
        for line in field.splitlines():
            quoted_thread |= bool(REPLY_PATTERN.fullmatch(_normalize(line)))
            quoted_line = quoted_thread or bool(QUOTE_PATTERN.search(line.lstrip()))
            for part in re.split(r"(?<=[.!?;])\s+", line):
                text = _normalize(part)
                if text:
                    contextual = quoted_line or bool(CONTEXT_PATTERN.search(text))
                    segments.append((text, contextual))

    if not segments:
        raise ValueError("Le message doit contenir un sujet ou un corps exploitable.")

    matches = []
    contextual_match = False
    for category, rule, pattern in RULES:
        for text, contextual in segments:
            if re.search(rf"\b(?:{pattern})\b", text):
                if contextual:
                    contextual_match = True
                elif (category, rule) not in matches:
                    matches.append((category, rule))

    if len(matches) > 1:
        return Classification(None, "regles_concurrentes", True)
    if contextual_match:
        return Classification(None, "contexte_incertain", True)
    if matches:
        category, rule = matches[0]
        return Classification(category, rule, False)
    return Classification("AUTRE", "aucune_regle", False)
