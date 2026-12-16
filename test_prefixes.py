import configparser
import unittest

import google_io


class TestPrefixes(unittest.TestCase):
    def lire(self, **options):
        config = configparser.ConfigParser()
        config.read_dict({"Essentiels": {}, "Optionnels": options})
        return google_io.creer_dict_config(config)[0]

    def test_valeurs_par_defaut(self):
        d = self.lire()
        self.assertEqual((d['prefixe_PJs'], d['prefixe_PNJs'], d['prefixe_objets']), ("P", "N", "O"))

    def test_chaque_orthographe(self):
        for options in [{"prefixe_PJ": "K", "prefixe_PNJ": "Q"}, {"prefixe_PJs": "K", "prefixe_PNJs": "Q"}]:
            with self.subTest(options=options):
                d = self.lire(**options)
                self.assertEqual((d['prefixe_PJs'], d['prefixe_PNJs']), ("K", "Q"))

    def test_les_deux_orthographes_se_cumulent(self):
        d = self.lire(prefixe_PJ="K", prefixe_PJs="Q", prefixe_PNJ="R", prefixe_PNJs="S")
        self.assertEqual((d['prefixe_PJs'], d['prefixe_PNJs']), ("KQ", "RS"))
        self.assertEqual(google_io.ref_du_doc("K008 - Nom", d['prefixe_PJs']), 8)
        self.assertEqual(google_io.ref_du_doc("Q009 - Nom", d['prefixe_PJs']), 9)


if __name__ == '__main__':
    unittest.main()
