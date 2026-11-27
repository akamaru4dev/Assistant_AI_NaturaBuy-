import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from naturabuy_ai_manager.__main__ import main
from naturabuy_ai_manager.classification import Classification, classify_message


class ClassificationTests(unittest.TestCase):
    def test_sale(self):
        self.assertEqual(
            classify_message({"subject": "COMMANDE REÇUE !"}),
            Classification("VENTE", "nouvelle_commande", False),
        )

    def test_customer_question(self):
        self.assertEqual(
            classify_message({"body": "Vous avez une question d’un acheteur."}),
            Classification("QUESTION_CLIENT", "question_acheteur", False),
        )

    def test_negotiation(self):
        self.assertEqual(
            classify_message({"subject": "Proposition de prix pour un objet fictif"}),
            Classification("NEGOCIATION", "proposition_prix", False),
        )

    def test_technical_notification(self):
        self.assertEqual(
            classify_message({"subject": "Export terminé", "body": "Synchronisation terminée."}),
            Classification("NOTIFICATION_TECHNIQUE", "operation_technique", False),
        )

    def test_unrelated_message(self):
        self.assertEqual(
            classify_message({"subject": "Sortie au cinéma"}),
            Classification("AUTRE", "aucune_regle", False),
        )

    def test_ambiguous_message(self):
        self.assertEqual(
            classify_message({"subject": "Nouvelle commande", "body": "Une proposition de prix."}),
            Classification(None, "regles_concurrentes", True),
        )

    def test_negated_event_requires_review(self):
        for subject in (
            "Aucune nouvelle commande reçue",
            "Il n’y a pas de proposition de prix",
            "Pas de nouvelle question",
        ):
            with self.subTest(subject=subject):
                self.assertEqual(
                    classify_message({"subject": subject}),
                    Classification(None, "contexte_incertain", True),
                )

    def test_old_or_quoted_order_requires_review(self):
        for body in (
            "Rappel : commande reçue hier.",
            "Commande reçue hier.",
            "Ancienne notification : « Nouvelle commande »",
            "> Nouvelle commande",
            "Le 12 juin, un acheteur a écrit :\nNouvelle commande",
        ):
            with self.subTest(body=body):
                self.assertEqual(
                    classify_message({"body": body}),
                    Classification(None, "contexte_incertain", True),
                )

    def test_import_export_order_messages_never_report_confirmed_sale(self):
        for subject in ("Importations de commandes", "Export des commandes"):
            with self.subTest(subject=subject):
                self.assertEqual(
                    classify_message({"subject": subject}),
                    Classification("NOTIFICATION_TECHNIQUE", "operation_technique", False),
                )
        self.assertEqual(
            classify_message({"subject": "Export de la nouvelle commande"}),
            Classification(None, "regles_concurrentes", True),
        )
        self.assertEqual(
            classify_message({"subject": "Export terminé", "body": "> Nouvelle commande"}),
            Classification(None, "contexte_incertain", True),
        )

    def test_invalid_message_structure(self):
        for message in ([], {"subject": None}, {"body": 17}, {"subject": "Valide", "body": []}, {"body": "  "}, {}):
            with self.subTest(message=message), self.assertRaises(ValueError):
                classify_message(message)

    def test_cli_classifies_local_json_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "message.json"
            path.write_text('{"subject":"Nouvelle commande"}', encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["classify", "--input", str(path)]), 0)
        self.assertEqual(
            json.loads(output.getvalue()),
            {"category": "VENTE", "rule": "nouvelle_commande", "needs_review": False},
        )

    def test_cli_rejects_invalid_json_file_without_echoing_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "message.json"
            path.write_text('{"subject":"MARQUEUR_SYNTHETIQUE"', encoding="utf-8")
            errors = io.StringIO()
            output = io.StringIO()
            with redirect_stdout(output), redirect_stderr(errors):
                self.assertEqual(main(["classify", "--input", str(path)]), 2)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("fichier JSON UTF-8 invalide ou illisible", errors.getvalue())
        self.assertNotIn("MARQUEUR_SYNTHETIQUE", errors.getvalue())
