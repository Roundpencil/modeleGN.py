import unittest
from types import SimpleNamespace

import google_io
import lecteurGoogle
from modeleGN import ErreurManager


def section_objets(nb_colonnes):
    """Section « Objets utilisés » avec un tableau d'une ligne d'en-tête et d'une ligne de données."""
    lignes = [[f"titre{i}" for i in range(nb_colonnes)], [f"valeur{i}" for i in range(nb_colonnes)]]
    tableau = ''.join(lecteurGoogle.SEPARATEUR_COLONNES.join(ligne) + lecteurGoogle.FIN_LIGNE for ligne in lignes)
    return f"Objets utilisés\n{lecteurGoogle.DEBUT_TABLEAU}{tableau}{lecteurGoogle.FIN_TABLEAU}"


class TestObjetsEvenement(unittest.TestCase):
    def lire(self, texte):
        evenement = SimpleNamespace(objets=set(), erreur_manager=ErreurManager())
        google_io.evenement_lire_objets(texte, evenement, "objets utilisés")
        return evenement

    def test_tableau_a_4_colonnes(self):
        evenement = self.lire(section_objets(4))
        self.assertEqual(len(evenement.objets), 1)
        self.assertEqual(evenement.erreur_manager.erreurs, [])

    def test_tableau_a_5_colonnes_signale_une_erreur(self):
        evenement = self.lire(section_objets(5))
        self.assertEqual(len(evenement.objets), 0)
        self.assertEqual(len(evenement.erreur_manager.erreurs), 1)
        self.assertIn("5 colonnes au lieu de 4", evenement.erreur_manager.erreurs[0].texte)

    def test_section_sans_tableau(self):
        evenement = self.lire("Objets utilisés\n")
        self.assertEqual(evenement.erreur_manager.erreurs, [])


if __name__ == '__main__':
    unittest.main()
