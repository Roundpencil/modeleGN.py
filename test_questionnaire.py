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
               ("IJ", ["J007 - E", "I008 - F"], ["J007-1", "I008-1"])]
        for prefixes, noms, attendu in cas:
            with self.subTest(noms=noms):
                self.assertEqual(self.identifiants(prefixes, noms), attendu)

    def test_fichier_sans_lettre(self):
        self.assertEqual(self.identifiants("JI", ["009 - G"]), ["J009-1"])


if __name__ == '__main__':
    unittest.main()
