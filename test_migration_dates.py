import datetime
import unittest

from dateutil.relativedelta import relativedelta

from dates import DateEtendue
from modeleGN import GN, Personnage, Scene, VERSION_MODELE
from updateur_gn import mettre_a_jour_gn

ANCIENNE = datetime.datetime(1745, 6, 5, 14, 30)


def gn_ancien(version='1.4.20261217'):
    """Un GN tel qu'il a été enregistré avant les DateEtendue."""
    gn = GN(dict_config={'date_gn': datetime.datetime(2001, 5, 1)}, ma_version=version)
    perso = Personnage(nom='Benedict')
    absolue = Scene(conteneur=perso, titre='absolue', date=ANCIENNE)
    absolue.date_scene.date_absolue = ANCIENNE
    relative = Scene(conteneur=perso, titre='relative', date='il y a 3 jours')
    libre = Scene(conteneur=perso, titre='libre', date='jadis')
    perso.scenes = {absolue, relative, libre}
    gn.personnages['id'] = perso
    return gn


def scenes(gn):
    return {s.titre: s for s in gn.personnages['id'].scenes}


class TestMigrationDates(unittest.TestCase):
    def test_conversion(self):
        gn = gn_ancien()
        mettre_a_jour_gn(gn, verbal=False)
        self.assertEqual(VERSION_MODELE, gn.version)
        self.assertEqual(DateEtendue.depuis(ANCIENNE), scenes(gn)['absolue'].date_scene.date_absolue)

    def test_tri_et_affichage_avec_date_de_gn(self):
        gn = gn_ancien()
        mettre_a_jour_gn(gn, verbal=False)
        triees = Scene.trier_scenes(gn.personnages['id'].scenes, date_gn=gn.get_date_gn())
        self.assertEqual(['libre', 'absolue', 'relative'], [s.titre for s in triees])
        self.assertEqual('5 juin 1745 à 14h30', scenes(gn)['absolue'].get_formatted_date(gn.get_date_gn()))
        self.assertEqual('28 avril 2001', scenes(gn)['relative'].get_formatted_date(gn.get_date_gn()))

    def test_tri_sans_date_de_gn(self):
        gn = gn_ancien()
        mettre_a_jour_gn(gn, verbal=False)
        self.assertEqual(3, len(Scene.trier_scenes(gn.personnages['id'].scenes)))

    def test_depuis_une_version_d_avant_2025(self):
        gn = gn_ancien(version='1.4.20240901')
        scene = scenes(gn)['absolue']
        del scene.date_scene
        scene.date = ANCIENNE
        mettre_a_jour_gn(gn, verbal=False)
        self.assertEqual(DateEtendue.depuis(ANCIENNE), scene.date_scene.date_absolue)

    def test_duree_qui_depasse_les_limites_de_datetime(self):
        gn = gn_ancien()
        mettre_a_jour_gn(gn, verbal=False)
        scene = scenes(gn)['relative']
        scene.date_scene.delta = relativedelta(years=-2045)
        self.assertEqual('1 mai -44', scene.get_formatted_date(gn.get_date_gn()))


if __name__ == '__main__':
    unittest.main()
