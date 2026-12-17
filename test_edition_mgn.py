import os
import shutil
import tempfile
import unittest
from unittest import mock

import gestion_mgn
import google_io as g_io
from modeleGN import GN

AVANT = '2026-01-01 10:00'


def muet(*args, **kwargs):
    pass


class TestEditionMgn(unittest.TestCase):
    """Édition des paramètres d'un mgn, avec un faux Drive."""

    def setUp(self):
        self.dossier_initial = os.getcwd()
        self.dossier = tempfile.mkdtemp()
        os.chdir(self.dossier)
        self.gn = GN(dict_config={'nom_fichier_sauvegarde': 'x', 'dossier_output': 'OUT',
                                  'dossier_local_fichier_sauvegarde': '.', 'mode_association': GN.ModeAssociation(0),
                                  'dossiers_intrigues': ['I'], 'nom_dossiers_intrigues': ['id_dossier_intrigues']})
        self.gn.save(last_save=AVANT)
        self.envois = []
        self.patches = [
            mock.patch.object(g_io, 'telecharger_derniere_archive', lambda *a, **k: None),
            mock.patch.object(g_io, 'verifier_dict_config', lambda *a: (True, [])),
            mock.patch.object(g_io, 'archiver_fichiers_existants', muet),
            mock.patch.object(g_io, 'uploader_archive', lambda chemin, dossier, api, current_date: self.envois.append(
                (os.path.basename(chemin), dossier))),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        mock.patch.stopall()
        os.chdir(self.dossier_initial)
        shutil.rmtree(self.dossier)

    def saisie(self, **changements):
        config = g_io.creer_configparser(self.gn.dict_config)
        for clef, valeur in changements.items():
            section = 'Essentiels' if clef in config['Essentiels'] else 'Optionnels'
            config.set(section, clef, valeur)
        return config

    def relire(self, nom='x.mgn'):
        return GN.load(nom, m_print=muet)

    def test_enregistre_et_envoie(self):
        statut, _ = gestion_mgn.enregistrer_parametres(self.gn, self.saisie(id_factions='F'), 'api', confirmer=self.fail)
        self.assertEqual('enregistre', statut)
        self.assertEqual([('x.mgn', 'OUT')], self.envois)
        self.assertEqual('F', self.relire().dict_config['id_factions'])

    def test_changer_de_dossier_demande_confirmation(self):
        messages = []
        statut, _ = gestion_mgn.enregistrer_parametres(
            self.gn, self.saisie(dossier_output_squelettes_pjs='NOUVEAU'), 'api',
            confirmer=lambda texte: messages.append(texte))
        self.assertEqual('annule', statut)
        self.assertIn('prévenez-les', messages[0])
        self.assertEqual([], self.envois)
        self.assertEqual('OUT', self.relire().get_dossier_outputs_drive())

    def test_envoi_rate_rien_n_est_modifie(self):
        def echec(*a, **k):
            raise OSError('réseau')

        with mock.patch.object(g_io, 'uploader_archive', echec):
            with self.assertRaises(OSError):
                gestion_mgn.enregistrer_parametres(self.gn, self.saisie(id_factions='F'), 'api', confirmer=self.fail)
        self.assertEqual(AVANT, self.gn.get_last_save())
        self.assertEqual(AVANT, self.relire().get_last_save())
        self.assertNotIn('id_factions', self.relire().dict_config)
        self.assertEqual(['x.mgn'], os.listdir('.'))

    def test_une_version_plus_recente_bloque_l_enregistrement(self):
        autre = self.relire()
        autre.save(last_save='2026-02-01 10:00')
        statut, _ = gestion_mgn.enregistrer_parametres(self.gn, self.saisie(id_factions='F'), 'api', confirmer=self.fail)
        self.assertEqual('perime', statut)
        self.assertEqual([], self.envois)

    def test_date_illisible_refusee(self):
        statut, _ = gestion_mgn.enregistrer_parametres(self.gn, self.saisie(date_gn='bientôt'), 'api', confirmer=self.fail)
        self.assertEqual('invalide', statut)
        self.assertEqual([], self.envois)


if __name__ == '__main__':
    unittest.main()
