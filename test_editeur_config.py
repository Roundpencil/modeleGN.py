import configparser
import tkinter as tk
import unittest

import IHM_4_editer_config

INI = """[Essentiels]
dossier_output_squelettes_pjs = sortie
nom_fichier_sauvegarde = mon_gn
mode_association = 1 - Manuel via fiches
id_dossier_intrigues_a = intrigues
[Optionnels]
id_dossier_archive = archive
id_factions = factions
id_pjs_et_pnjs = casting
date_gn = 1 mai 2001
prefixe_intrigues = I
prefixe_pj = J
id_dossier_pjs = persos
"""


class TestEnregistrementEditeur(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.source = configparser.ConfigParser()
        self.source.read_string(INI)
        editeur = IHM_4_editer_config.FenetreEditionConfig(self.root, None, self.source)
        self.resultat = editeur.generer_configparser()

    def tearDown(self):
        self.root.destroy()

    def test_les_parametres_optionnels_sont_conserves(self):
        self.assertEqual(dict(self.source['Optionnels']), dict(self.resultat['Optionnels']))

    def test_un_parametre_non_coche_reste_absent(self):
        self.assertNotIn('prefixe_objets', self.resultat['Optionnels'])
        self.assertNotIn('noms_persos', self.resultat['Optionnels'])

    def test_les_parametres_essentiels_sont_conserves(self):
        self.assertEqual(dict(self.source['Essentiels']), dict(self.resultat['Essentiels']))


if __name__ == '__main__':
    unittest.main()
