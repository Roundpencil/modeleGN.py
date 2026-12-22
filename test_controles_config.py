import configparser
import unittest
from unittest import mock

from googleapiclient.errors import HttpError

import google_io as g_io


def fichier_ini(date_gn=None):
    config = configparser.ConfigParser()
    config['Essentiels'] = {'dossier_output_squelettes_pjs': 'OUT', 'mode_association': '0',
                            'nom_fichier_sauvegarde': 'x', 'id_dossier_intrigues_1': 'I'}
    config['Optionnels'] = {'date_gn': date_gn} if date_gn is not None else {}
    return config


class TestControleDateGn(unittest.TestCase):
    """La date du GN, quand elle est renseignée, doit être lisible à chaque vérification des paramètres."""

    def setUp(self):
        # les accès Drive sont simulés : seul le contrôle de la date nous intéresse
        patch = mock.patch.object(g_io, 'mener_tests_config', lambda *a: (True, []))
        patch.start()
        self.addCleanup(patch.stop)

    def verifier_parser(self, date_gn=None):
        return g_io.verifier_config_parser('api', fichier_ini(date_gn))

    def test_date_absente_ou_lisible(self):
        ok, resultats = self.verifier_parser()
        self.assertTrue(ok)
        self.assertEqual([], resultats)

        ok, resultats = self.verifier_parser('12 mai 2030')
        self.assertTrue(ok)
        self.assertEqual("Test Réussi", resultats[-1][2])

    def test_date_illisible_refusee(self):
        for texte in ['bientôt', 'juin 2030', '12 mai']:
            with self.subTest(texte=texte):
                ok, resultats = self.verifier_parser(texte)
                self.assertFalse(ok)
                self.assertEqual(["Date GN", "Echec du Test"], [resultats[-1][0], resultats[-1][2]])

    def test_test_d_un_fichier_ini(self):
        with mock.patch.object(g_io, 'fichier_ini_2_parser', lambda nom: (fichier_ini('bientôt'), None)):
            ok, resultats, _ = g_io.verifier_fichier_gn_et_fournir_dict_config('gn.ini', 'api')
        self.assertFalse(ok)
        self.assertEqual("Echec du Test", resultats[-1][2])

    def test_dict_config_d_un_mgn(self):
        dict_config, _, _ = g_io.creer_dict_config(fichier_ini('bientôt'))
        ok, resultats = g_io.verifier_dict_config(dict_config, 'api')
        self.assertFalse(ok)
        self.assertEqual("Date GN", resultats[-1][0])


class TestDateGnIllisible(unittest.TestCase):
    def test_cas(self):
        for texte, attendu in [('', False), ('   ', False), (None, False), ('12 mai 2030', False),
                               ('12 mai -44 à 15h00', False),
                               ('bientôt', True), ('juin 2030', True), ('12 mai', True)]:
            with self.subTest(texte=texte):
                self.assertEqual(attendu, g_io.date_gn_illisible(texte))


class FauxDrive:
    """Répond aux appels de mener_tests_config pour un dossier de sortie aux droits donnés.

    Le dossier a toujours une permission « writer » (celle d'un autre utilisateur) : seuls les droits de
    l'utilisateur lui-même (canEdit) doivent compter."""

    def __init__(self, peut_ecrire, erreur=None):
        self.peut_ecrire, self.erreur = peut_ecrire, erreur

    def files(self):
        return self

    def get(self, fileId, fields=None):
        faux = mock.Mock()
        if self.erreur:
            faux.execute.side_effect = self.erreur
        else:
            faux.execute.return_value = {'name': 'Dossier', 'capabilities': {'canEdit': self.peut_ecrire}}
        return faux

    def permissions(self):
        faux = mock.Mock()
        faux.list.return_value.execute.return_value = {'permissions': [{'role': 'writer'}]}
        return faux


class TestDroitsEcriture(unittest.TestCase):
    """Le droit d'écriture sur le dossier de sortie est celui de l'utilisateur, pas d'un autre."""

    def droits(self, drive):
        _, resultats = g_io.mener_tests_config(drive, [], [], [], 'OUT')
        return [r[2] for r in resultats if r[0] == "Droits en écriture"]

    def test_ecriture_autorisee(self):
        self.assertEqual(["Test Réussi"], self.droits(FauxDrive(True)))

    def test_lecture_seule_refusee(self):  # le cas que l'ancien test laissait passer
        self.assertEqual(["Echec du Test"], self.droits(FauxDrive(False)))

    def test_dossier_inaccessible(self):
        erreur = HttpError(mock.Mock(status=404, reason='Introuvable'), b'')
        self.assertEqual(["Echec du Test"], self.droits(FauxDrive(True, erreur=erreur)))

if __name__ == '__main__':
    unittest.main()
