import configparser
import io
import unittest

import google_io as g_io

INI = """[Essentiels]
dossier_output_squelettes_pjs = sortie
mode_association = 1 - Manuel via fiches
nom_fichier_sauvegarde = mon_gn
id_dossier_intrigues_acte1 = i1
id_dossier_intrigues_acte2 = i2
[Optionnels]
id_factions = factions
id_pjs_et_pnjs = casting
id_dossier_archive = archive
id_dossier_pjs_1 = persos
prefixe_pj = J
date_gn = {}
nom_fichier_sauvegarde = sous_dossier
"""


def lire(texte):
    config = configparser.ConfigParser()
    config.read_string(texte)
    return g_io.creer_dict_config(config)[0]


def aller_retour(dict_config):
    tampon = io.StringIO()
    g_io.creer_configparser(dict_config).write(tampon)
    return tampon.getvalue()


class TestReconstructionConfig(unittest.TestCase):
    def test_les_parametres_sont_identiques_apres_aller_retour(self):
        for date in ['1 mai 2001', '5 juin 1745 14h30', '31 décembre 1999']:
            with self.subTest(date=date):
                dict_config = lire(INI.format(date))
                self.assertEqual(dict_config, lire(aller_retour(dict_config)))

    def test_le_mode_association_est_reconnu_par_l_editeur(self):
        texte = aller_retour(lire(INI.format('1 mai 2001')))
        self.assertIn('mode_association = 1 - Manuel via fiches', texte)


if __name__ == '__main__':
    unittest.main()
