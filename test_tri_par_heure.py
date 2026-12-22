import unittest

from dates import DateEtendue
from modeleGN import DateScene, Scene


def ordre(date_gn, *dates):
    scenes = [Scene(titre=d, date=d) for d in dates]
    return [s.titre for s in Scene.trier_scenes(scenes, date_gn=date_gn)]


class TestTriParHeure(unittest.TestCase):
    GN_A_18H = DateEtendue.creer(2030, 6, 15, 18, 0)

    def test_l_heure_saisie_departage_les_scenes_du_meme_jour(self):
        self.assertEqual(["aujourd'hui", "il y a 2 heures", "aujourd'hui à 17h", "il y a 5 minutes"],
                         ordre(self.GN_A_18H, "il y a 5 minutes", "aujourd'hui à 17h", "aujourd'hui",
                               "il y a 2 heures"))

    def test_le_jour_prime_sur_l_heure(self):
        self.assertEqual(["hier à 23h", "aujourd'hui à 8h"], ordre(self.GN_A_18H, "aujourd'hui à 8h", "hier à 23h"))

    def test_date_absolue_et_date_relative_le_meme_jour(self):
        self.assertEqual(["15 juin 2030 à 9h", "aujourd'hui à 17h", "15 juin 2030 à 20h"],
                         ordre(self.GN_A_18H, "15 juin 2030 à 20h", "aujourd'hui à 17h", "15 juin 2030 à 9h"))

    def test_heure_illisible_ignoree(self):
        self.assertEqual(["aujourd'hui à 25h", "aujourd'hui à 17h"],
                         ordre(self.GN_A_18H, "aujourd'hui à 17h", "aujourd'hui à 25h"))

    def test_sans_date_de_gn_rien_ne_change(self):
        self.assertEqual(["il y a 5 jours à 9h", "il y a 3 jours à 17h"],
                         ordre(None, "il y a 3 jours à 17h", "il y a 5 jours à 9h"))


if __name__ == '__main__':
    unittest.main()
