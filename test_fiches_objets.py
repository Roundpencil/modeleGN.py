import unittest

import google_io


class TestFicheObjet(unittest.TestCase):
    def lire(self, texte):
        return google_io.extraire_objets_de_texte(
            f"Orga référent : Alice\nBudget :\n30€\n{texte}", "O001 - Bâton", "url", None, "", {})

    def test_description(self):
        cas = [("Description : un bâton", "un bâton"),
               ("Description :\nun bâton", "un bâton"),
               ("Description : un bâton\nen chêne", "un bâton\nen chêne")]
        for texte, attendu in cas:
            with self.subTest(texte=texte):
                objet = self.lire(texte)
                self.assertEqual(objet.description, attendu)

    def test_titres_seuls_sur_leur_ligne(self):
        objet = self.lire("Utilité en jeu :\nouvrir\nDescription : un bâton")
        self.assertEqual(objet.referent, "Alice")
        self.assertEqual(objet.budget, "30€")
        self.assertEqual(objet.utilite, "ouvrir")


if __name__ == '__main__':
    unittest.main()
