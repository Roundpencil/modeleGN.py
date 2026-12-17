import unittest
from types import SimpleNamespace

import google_io


class TestTitreSection(unittest.TestCase):
    def test_texte_sur_la_ligne_du_titre(self):
        self.assertEqual(google_io.retirer_titre_section("Psychologie : calme"), "calme")

    def test_texte_a_la_ligne(self):
        self.assertEqual(google_io.retirer_titre_section("Psychologie :\ncalme"), "calme")

    def test_texte_sur_les_deux_lignes(self):
        self.assertEqual(google_io.retirer_titre_section("Psychologie : calme\nposé"), "calme\nposé")

    def test_coupure_au_premier_deux_points(self):
        self.assertEqual(google_io.retirer_titre_section("Chronologie : En mode liste : 1990"),
                         "En mode liste : 1990")

    def test_titre_sans_deux_points(self):
        self.assertEqual(google_io.retirer_titre_section("Bio résumée"), "")

    def test_sections_de_la_fiche(self):
        cas = [(google_io.personnage_bio, "Bio résumée : texte", "description"),
               (google_io.personnage_psycho, "Psychologie : texte", "concept"),
               (google_io.personnage_motivation, "Motivations et objectifs :  texte", "driver"),
               (google_io.personnage_chronologie, "Chronologie : texte", "datesClefs")]
        for methode, ligne, attribut in cas:
            with self.subTest(attribut=attribut):
                perso = SimpleNamespace()
                methode(ligne, perso)
                self.assertEqual(getattr(perso, attribut), "texte")

    def test_psychologie_detectee_avec_ou_sans_espace(self):
        for titre in ["Psychologie : calme", "Psychologie: calme", "Psychologie :\ncalme"]:
            with self.subTest(titre=titre):
                perso = google_io.extraire_persos_de_texte(
                    f"Bio résumée : bio\n{titre}", "P001 - Test", "url", None, "", {})
                self.assertEqual(perso.concept, "calme")
                self.assertEqual(perso.description, "bio")

    def test_pitch_les_deux_ecritures(self):
        for titre in ["Pitch perso : un noble", "Pitch perso :\nun noble",
                      "Pitch personnage : un noble", "Pitch personnage :\nun noble"]:
            with self.subTest(titre=titre):
                perso = google_io.extraire_persos_de_texte(
                    f"Orga référent : Alice\n{titre}", "P001 - Test", "url", None, "", {})
                self.assertEqual(perso.pitchJoueur, "un noble")
                self.assertEqual(perso.orga_referent, "Alice")

    def lire(self, texte):
        return google_io.extraire_persos_de_texte(
            f"Orga référent : Alice\n{texte}", "P001 - Test", "url", None, "", {})

    def test_interpretes(self):
        cas = [("interprète Session 1 : Pierre\ninterprète session 2 : Paul\n"
                "interprète session spéciale chez Momo : Jacques",
                {"Session 1": "Pierre", "session 2": "Paul", "session spéciale chez Momo": "Jacques"}),
               ("Interprète Session 1 : Pierre", {"Session 1": "Pierre"}),
               ("Interprète: Nom", {"": "Nom"}),
               ("Joueuse V1 : Anne", {"V1": "Anne"}),
               ("Interprète :", {})]
        for texte, attendu in cas:
            with self.subTest(texte=texte):
                perso = self.lire(texte)
                self.assertEqual(perso.interpretes, attendu)
                self.assertEqual(perso.orga_referent, "Alice")
                self.assertEqual(perso.error_log.erreurs, [])

    def test_deux_interpretes_pour_une_session(self):
        perso = self.lire("Interprète s1 : A\nInterprète s1 : B")
        self.assertEqual(perso.interpretes, {"s1": "B"})
        self.assertEqual(len(perso.error_log.erreurs), 1)


if __name__ == '__main__':
    unittest.main()
