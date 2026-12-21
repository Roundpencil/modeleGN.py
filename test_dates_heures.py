import datetime
import unittest

from dates import DateEtendue
from modeleGN import DateScene


class TestHeureDansUneDateAbsolue(unittest.TestCase):
    """Une heure écrite « 15h » ou « 15 heures » est comprise quelle que soit sa place dans le texte."""

    def verifier(self, attendu, textes):
        for texte in textes:
            with self.subTest(texte=texte):
                self.assertEqual(attendu and DateEtendue.depuis(attendu), DateScene._calculer_date_absolue(texte))

    def test_heure_sans_minutes(self):
        self.verifier(datetime.datetime(2030, 8, 22, 15, 0),
                      ['15h le 22 aout 2030', '22 aout 2030 à 15h', '15 heures le 22 aout 2030',
                       '22 aout 2030 à 15 heures', '15heures le 22 aout 2030'])

    def test_une_heure_au_singulier(self):
        self.verifier(datetime.datetime(2030, 8, 22, 1, 0), ['1 heure le 22 aout 2030'])

    def test_heure_avec_minutes(self):
        self.verifier(datetime.datetime(2030, 8, 22, 15, 30),
                      ['15h30 le 22 aout 2030', '15 heures 30 le 22 aout 2030'])

    def test_texte_absent_ou_duree(self):
        self.verifier(None, [None, '', 'il y a 15 heures'])


if __name__ == '__main__':
    unittest.main()
