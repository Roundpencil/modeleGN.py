import unittest

from modeleGN import DateScene, DateSceneLibre, DateSceneRelative


class TestDatesSansAnnee(unittest.TestCase):
    """Un jour et un mois sans année sont une date libre, pas une durée."""

    def test_jour_et_mois_sont_une_date_libre(self):
        for texte in ['12 mars', '3 septembre', '12 janvier', '12 avril', '12 mai', '5 juin', '12 mars à 15h00']:
            with self.subTest(texte=texte):
                self.assertIsInstance(DateScene.date_scene_from_texte(texte), DateSceneLibre)

    def test_la_date_libre_est_restituee_telle_quelle(self):
        self.assertEqual('12 mars', DateScene.date_scene_from_texte('12 mars').formatter_date())

    def test_les_durees_restent_relatives(self):
        for texte in ['il y a 3 mois', 'il y a 1 an', '3 ans', 'il y a 2 semaines', 'hier', "aujourd'hui"]:
            with self.subTest(texte=texte):
                self.assertIsInstance(DateScene.date_scene_from_texte(texte), DateSceneRelative)


if __name__ == '__main__':
    unittest.main()
