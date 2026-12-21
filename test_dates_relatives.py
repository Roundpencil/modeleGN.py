import unittest

from modeleGN import DateScene


class TestSemainesComptéesUneFois(unittest.TestCase):
    """relativedelta compte les semaines dans les jours : elles ne doivent pas être ajoutées deux fois."""

    def verifier(self, cas):
        for texte, affichage, jours in cas:
            with self.subTest(texte=texte):
                date = DateScene.date_scene_from_texte(texte)
                self.assertEqual(affichage, date.formatter_date())
                self.assertEqual(jours, date._clef_date_jours())

    def test_semaines(self):
        self.verifier([('il y a 2 semaines', 'Il y a 2 semaines', -14),
                       ('il y a 8 jours', 'Il y a 1 semaine, 1 jour', -8),
                       ('il y a 10 jours', 'Il y a 1 semaine, 3 jours', -10),
                       ('il y a 14 jours', 'Il y a 2 semaines', -14)])

    def test_hier_et_avant_hier(self):
        self.verifier([('hier', 'Hier', -1), ('avant-hier', 'Avant-hier', -2)])


if __name__ == '__main__':
    unittest.main()
