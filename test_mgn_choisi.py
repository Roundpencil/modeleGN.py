import os
import shutil
import tempfile
import unittest
import uuid
from unittest import mock

import gestion_mgn
import google_io as g_io
from modeleGN import GN, Personnage, VERSION_MODELE

JOURS = {1: '2026-01-01 10:00', 2: '2026-02-01 10:00', 3: '2026-03-01 10:00'}


def muet(*args, **kwargs):
    pass


def creer(chemin, jour, identifiant='mon_gn', sortie='OUT'):
    gn = GN(dict_config={'nom_fichier_sauvegarde': 'x', 'dossier_local_fichier_sauvegarde': '.',
                         'dossier_output': sortie})
    gn.identifiant = identifiant
    gn.save(chemin, last_save=JOURS[jour])
    return gn


class DossierTemporaire(unittest.TestCase):
    def setUp(self):
        self.avant = os.getcwd()
        self.dossier = tempfile.mkdtemp()
        os.chdir(self.dossier)
        os.mkdir('tel')

    def tearDown(self):
        os.chdir(self.avant)
        shutil.rmtree(self.dossier)


class TestMgnChoisi(DossierTemporaire):
    def generer(self, choisi, travail, drive):
        """Reproduit la génération depuis un mgn choisi, avec un faux Drive. Renvoie le jour utilisé."""
        creer('tel/x.mgn', choisi)
        creer('ligne.bin', drive)
        if travail:
            creer('x.mgn', travail)

        def faux_telechargement(source, destination, api, nom, last_save_connu=None, m_print=print):
            if last_save_connu and JOURS[drive] <= last_save_connu:
                return None
            shutil.copy('ligne.bin', os.path.join(destination, nom))
            return nom

        with mock.patch.object(g_io, 'telecharger_derniere_archive', faux_telechargement):
            gn = GN.load('tel/x.mgn', m_print=muet)
            gn = gestion_mgn.preparer_mgn_choisi('tel/x.mgn', gn, m_print=muet)
            gn = g_io.charger_gn_from_gn(gn, 'api', m_print=muet)
        return next(jour for jour, date in JOURS.items() if date == gn.get_last_save())

    def test_la_version_la_plus_recente_des_trois_est_utilisee(self):
        cas = {'nouveau PC, fichier à jour': (3, None, 3),
               'nouveau PC, fichier ancien': (1, None, 3),
               'vieille copie dans le dossier MAGnet': (3, 1, 3),
               'dossier MAGnet à jour, fichier choisi ancien': (1, 3, 3),
               'Drive plus récent que tout': (1, 2, 3)}
        for nom, (choisi, travail, drive) in cas.items():
            with self.subTest(nom):
                if os.path.exists('x.mgn'):
                    os.remove('x.mgn')
                self.assertEqual(3, self.generer(choisi, travail, drive))

    def test_un_autre_gn_du_meme_nom_est_mis_de_cote(self):
        creer('x.mgn', 3, identifiant='autre')
        choisi = creer('tel/x.mgn', 1)
        gn = gestion_mgn.preparer_mgn_choisi('tel/x.mgn', choisi, m_print=muet)
        self.assertEqual('mon_gn', gn.identifiant)
        self.assertEqual('mon_gn', GN.load('x.mgn', m_print=muet).identifiant)
        ecartes = [f for f in os.listdir('.') if 'écarté' in f]
        self.assertEqual(1, len(ecartes))
        self.assertEqual('autre', GN.load(ecartes[0], m_print=muet).identifiant)

    def test_un_dossier_de_sortie_change_ne_separe_pas_le_gn(self):
        creer('x.mgn', 3, sortie='NOUVEAU')
        choisi = creer('tel/x.mgn', 1, sortie='ANCIEN')
        gn = gestion_mgn.preparer_mgn_choisi('tel/x.mgn', choisi, m_print=muet)
        self.assertEqual('NOUVEAU', gn.get_dossier_outputs_drive())
        self.assertEqual([], [f for f in os.listdir('.') if 'écarté' in f])


class TestMonteeDeVersion(DossierTemporaire):
    def creer_ancien(self, chemin):
        gn = GN(dict_config={'dossier_output': 'OUT'}, ma_version='1.4.20250205')
        del gn.identifiant
        perso = Personnage(nom='Benedict')
        perso.pitch = 'un noble'
        gn.personnages['id'] = perso
        gn.save(chemin)

    def test_identifiant_et_pitch(self):
        self.creer_ancien('a.mgn')
        self.creer_ancien('b.mgn')
        a, b = GN.load('a.mgn', m_print=muet), GN.load('b.mgn', m_print=muet)
        self.assertEqual(VERSION_MODELE, a.version)
        self.assertEqual(uuid.uuid5(uuid.NAMESPACE_URL, 'OUT').hex, a.identifiant)
        self.assertEqual(a.identifiant, b.identifiant)
        self.assertEqual('un noble', a.personnages['id'].pitchJoueur)
        self.assertFalse(hasattr(a.personnages['id'], 'pitch'))

    def test_l_identifiant_est_calcule_avant_le_remplacement_des_parametres(self):
        self.creer_ancien('a.mgn')
        gn = GN.load('a.mgn', dict_config={'dossier_output': 'NOUVEAU'}, m_print=muet)
        self.assertEqual(uuid.uuid5(uuid.NAMESPACE_URL, 'OUT').hex, gn.identifiant)


if __name__ == '__main__':
    unittest.main()
