import unittest
from unittest import mock

import google_io as g_io
import lecteurGoogle
import MAGnet_lib

SORTIES = ['fichier_erreurs_intrigues', 'fichier_erreurs_evenements', 'generer_fichiers_pjs',
           'generer_fichiers_pnjs', 'aides_de_jeu', 'changelog', 'table_intrigues', 'table_objets',
           'table_chrono', 'table_persos', 'table_pnjs', 'table_commentaires', 'table_relations',
           'table_evenements', 'table_questionnaire', 'resume_par_perso']


def muet(*args, **kwargs):
    pass


class TestLectureDossier(unittest.TestCase):
    """Un dossier illisible et un dossier vide ne doivent pas être confondus."""

    def lire(self, items):
        with mock.patch.object(lecteurGoogle, 'generer_liste_items', return_value=items):
            return g_io.extraire_texte_de_google_doc(None, None, None, {}, ['D'], m_print=muet)

    def test_dossier_illisible(self):
        self.assertIsNone(self.lire(None))

    def test_dossier_vide(self):
        self.assertEqual([], self.lire([]))


class TestSuppressionPersos(unittest.TestCase):
    """Les personnages ne sont retirés que si les lectures PJ et PNJ ont réussi."""

    def recharger(self, ids_pjs, ids_pnjs):
        gn = mock.MagicMock()
        gn.personnages = {'pj': mock.MagicMock(), 'pnj': mock.MagicMock()}
        gn.get_id_pjs_et_pnjs.return_value = None
        gn.get_fichier_pnjs.return_value = None
        gn.get_liste_noms_pjs.return_value = None
        with mock.patch.multiple(g_io,
                                 verifier_fichier_gn_et_fournir_dict_config=mock.Mock(return_value=(True, [], {})),
                                 charger_gn_from_dict=mock.Mock(return_value=gn),
                                 extraire_intrigues=mock.Mock(return_value=None),
                                 extraire_pjs=mock.Mock(return_value=ids_pjs),
                                 extraire_pnjs=mock.Mock(return_value=ids_pnjs),
                                 extraire_evenements=mock.Mock(return_value=None),
                                 extraire_objets=mock.Mock(return_value=None),
                                 extraire_factions=muet):
            MAGnet_lib.lire_et_recharger_gn('x.ini', None, None, None, sauver_apres_operation=False,
                                            visualisation=muet, m_print=muet,
                                            **{sortie: False for sortie in SORTIES})
        return sorted(gn.personnages)

    def test_pjs_illisibles(self):
        self.assertEqual(['pj', 'pnj'], self.recharger(None, ['pnj']))

    def test_pnjs_illisibles(self):
        self.assertEqual(['pj', 'pnj'], self.recharger(['pj'], None))

    def test_dossier_pnj_vide(self):
        self.assertEqual(['pj'], self.recharger(['pj'], []))


if __name__ == '__main__':
    unittest.main()
