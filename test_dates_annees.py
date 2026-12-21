import unittest

from dates import DateEtendue
from modeleGN import DateScene, DateSceneAbsolue


class TestLectureDesAnnees(unittest.TestCase):
    """L'année lue est celle qui est écrite, quel que soit son nombre de chiffres."""

    def verifier(self, cas):
        for texte, attendu in cas.items():
            with self.subTest(texte=texte):
                obtenu = DateScene._calculer_date_absolue(texte)
                self.assertEqual(DateEtendue.creer(*attendu) if attendu else None, obtenu)

    def test_annees_courtes(self):
        self.verifier({'12/05/45': (45, 5, 12), '15 juin 450': (450, 6, 15), '1er juin 45': (45, 6, 1),
                       '12-05-45': (45, 5, 12), '12 05 45': (45, 5, 12), '15 juin 0450': (450, 6, 15),
                       '15 juin 45 à 15h': (45, 6, 15, 15), '12 juin 45 15:30': (45, 6, 12, 15, 30)})

    def test_annees_negatives_et_lointaines(self):
        self.verifier({'15 mars -44': (-44, 3, 15), '15/03/-44': (-44, 3, 15), '-44, le 15 mars': (-44, 3, 15),
                       'le 15 mars -44 à 15 heures': (-44, 3, 15, 15), '1 mai 12000': (12000, 5, 1)})

    def test_annees_habituelles(self):
        self.verifier({'22 août 2030': (2030, 8, 22), '15 sept 2000': (2000, 9, 15),
                       '5 juin 1745 14h30': (1745, 6, 5, 14, 30), 'juin 2030, le 15': (2030, 6, 15),
                       '12 juin 2030 à 15 h 00': None})

    def test_29_fevrier(self):
        self.verifier({'29 février -44': (-44, 2, 29), '29 février -43': None})

    def test_ce_qui_n_est_pas_une_date_complete(self):
        self.verifier({'3 juin': None, 'juin 45': None, '15 juin 14h': None, 'il y a 2 mois et 3 jours': None,
                       '2 mois 3 jours': None, '15 mars 44 av. J.-C.': None, 'jadis': None})

    def test_relecture_de_ce_qu_ecrit_le_fichier_de_configuration(self):
        for annee in (-10000, -44, 0, 45, 2026, 12000):
            date = DateEtendue.creer(annee, 3, 15, 9, 5)
            texte = f"{date.day:02}/{date.month:02}/{date.year:04} {date.hour:02}:{date.minute:02}"
            with self.subTest(texte=texte):
                self.assertEqual(date, DateScene._calculer_date_absolue(texte))

    def test_scene_datee_avant_l_an_un(self):
        date_scene = DateScene.date_scene_from_texte('15 mars -44')
        self.assertIsInstance(date_scene, DateSceneAbsolue)
        self.assertEqual('15 mars -44', date_scene.formatter_date())


if __name__ == '__main__':
    unittest.main()
