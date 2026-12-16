import unittest
from types import SimpleNamespace

import MAGnet_lib


class TestIdentifiantsQuestionnaire(unittest.TestCase):
    def identifiants(self, prefixes, noms):
        gn = SimpleNamespace(
            intrigues={n: SimpleNamespace(nom=n, input_questionnaire_inscription=[{"Question": "q"}]) for n in noms},
            get_prefixe_intrigues=lambda: prefixes)
        return [ligne[0] for ligne in MAGnet_lib.generer_table_questionnaire(gn)[1:]]

    def test_lettre_du_fichier(self):
        cas = [("I", ["I005 - A"], ["I005-1"]),
               ("J", ["J012 - C"], ["J012-1"]),
               ("IJ", ["J007 - E", "I008 - F"], ["I008-1", "J007-1"])]
        for prefixes, noms, attendu in cas:
            with self.subTest(noms=noms):
                self.assertEqual(self.identifiants(prefixes, noms), attendu)

    def test_fichier_sans_lettre(self):
        self.assertEqual(self.identifiants("JI", ["009 - G"]), ["J009-1"])

    def test_ordre_des_colonnes_et_des_lignes(self):
        question = {"Personnage(s) concerné(s) par la question": "p",
                    "Explication si nécessaire": "e",
                    "Question à inclure dans le questionnaire": "q"}
        gn = SimpleNamespace(
            intrigues={n: SimpleNamespace(nom=n, input_questionnaire_inscription=[question, question])
                       for n in ["I012 - B", "I005 - A", "I100 - C"]},
            get_prefixe_intrigues=lambda: "I")

        table = MAGnet_lib.generer_table_questionnaire(gn)

        self.assertEqual(table[0], ["Identifiant",
                                    "Question à inclure dans le questionnaire",
                                    "Explication si nécessaire",
                                    "Personnage(s) concerné(s) par la question"])
        self.assertEqual([ligne[0] for ligne in table[1:]],
                         ["I005-1", "I005-2", "I012-1", "I012-2", "I100-1", "I100-2"])
        self.assertEqual(table[1][1:], ["q", "e", "p"])


if __name__ == '__main__':
    unittest.main()
