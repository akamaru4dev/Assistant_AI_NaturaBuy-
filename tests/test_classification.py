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

    def test_invalid_message_structure(self):
        for message in ([], {"subject": None}, {"body": "  "}, {}):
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
