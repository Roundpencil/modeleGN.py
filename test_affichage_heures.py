import unittest

from dates import DateEtendue
from modeleGN import Scene


class TestAffichageDesHeures(unittest.TestCase):
    """L'heure d'un « il y a 2 heures » s'affiche, comme celle d'une heure saisie."""
    GN_A_18H = DateEtendue.creer(2030, 6, 15, 18, 0)

    def afficher(self, date, date_gn=GN_A_18H, **options):
        return Scene(titre=date, date=date).get_formatted_date(date_gn, **options)

    def test_duree_en_heures_ou_en_minutes(self):
        self.assertEqual('15 juin 2030 à 16h00', self.afficher('il y a 2 heures'))
        self.assertEqual('15 juin 2030 à 17h55', self.afficher('il y a 5 minutes'))

    def test_duree_qui_change_de_jour(self):
        self.assertEqual('14 juin 2030 à 23h30', self.afficher('il y a 18 heures 30 minutes'))

    def test_l_heure_saisie_reste_prioritaire(self):
        self.assertEqual('15 juin 2030 à 17h00', self.afficher("aujourd'hui à 17h"))
        self.assertEqual('15 juin 2030 à 09h00', self.afficher('il y a 2 heures à 9h'))

    def test_pas_d_heure_quand_aucune_n_est_connue(self):
        self.assertEqual('15 juin 2030', self.afficher("aujourd'hui"))
        self.assertEqual('14 juin 2030', self.afficher('hier'))
        self.assertEqual('12 juin 2030', self.afficher('il y a 3 jours'))

    def test_sans_avec_heure(self):
        self.assertEqual('15 juin 2030', self.afficher('il y a 2 heures', avec_heure=False))

    def test_sans_date_de_gn_rien_ne_change(self):
        self.assertEqual('Il y a 2 heures', self.afficher('il y a 2 heures', date_gn=None))

    def test_date_absolue_et_libre_inchangees(self):
        self.assertEqual('22 août 2030 à 15h00', self.afficher('22 août 2030 à 15h'))
        self.assertEqual('jadis', self.afficher('jadis'))


if __name__ == '__main__':
    unittest.main()
