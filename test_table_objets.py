import unittest
from types import SimpleNamespace

import MAGnet_lib


class TestTableObjets(unittest.TestCase):
    def test_objet_evenement_dans_les_bonnes_colonnes(self):
        evenement = SimpleNamespace(nom_evenement="Embuscade", get_full_url=lambda: "urlE")
        objet = SimpleNamespace(code="O225", description="Épée", commence="Salle du trésor",
                                evenement=evenement, get_orga_referent=lambda: "Alice")
        reference = SimpleNamespace(objets_dans_intrigues=[], objets_dans_evenements=[objet],
                                    ajoute_via_forcage=True)
        gn = SimpleNamespace(objets_de_reference={"url": reference})

        titres, ligne = MAGnet_lib.generer_table_objets_from_intrigues_et_evenements(gn)

        self.assertEqual(len(ligne), len(titres))
        valeurs = dict(zip(titres, ligne))
        self.assertEqual(valeurs['Avec informatique?'], "")
        self.assertEqual(valeurs['Débute Où?'], "Salle du trésor")
        self.assertIn("Embuscade", valeurs['Evènements'])
        self.assertEqual(valeurs['Orga référent'], "Alice")


if __name__ == '__main__':
    unittest.main()
