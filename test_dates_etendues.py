import datetime
import random
import unittest

import dill
from dateutil.relativedelta import relativedelta

from dates import DateEtendue, DATE_ETENDUE_MIN


class TestDateEtendue(unittest.TestCase):
    def test_annees_hors_limites_de_datetime(self):
        for annee in (-44, 0, 1, 45, 450, 2026, 12000):
            date = DateEtendue.creer(annee, 3, 15, 14, 30)
            self.assertEqual((annee, 3, 15, 14, 30),
                             (date.year, date.month, date.day, date.hour, date.minute))

    def test_memes_resultats_que_datetime(self):
        hasard = random.Random(1)
        for _ in range(5000):
            depart = datetime.datetime(1000, 1, 1) + datetime.timedelta(minutes=hasard.randrange(10 ** 9))
            delta = relativedelta(years=hasard.randint(-500, 500), months=hasard.randint(-30, 30),
                                  days=hasard.randint(-200000, 200000), hours=hasard.randint(-50, 50))
            try:
                attendu = depart + delta
            except (ValueError, OverflowError):
                continue
            obtenu = DateEtendue.depuis(depart) + delta
            self.assertEqual(DateEtendue.depuis(attendu), obtenu, f"{depart} {delta}")
            self.assertEqual(attendu.weekday(), obtenu.weekday())

    def test_addition_dans_les_deux_sens(self):
        date = DateEtendue.creer(1, 1, 1)
        delta = relativedelta(days=-1)
        self.assertEqual(DateEtendue.creer(0, 12, 31), date + delta)
        self.assertEqual(DateEtendue.creer(0, 12, 31), delta + date)

    def test_tres_grande_duree(self):
        date = DateEtendue.creer(2026, 6, 15) + relativedelta(years=-100000)
        self.assertEqual((-97974, 6, 15), (date.year, date.month, date.day))

    def test_tri(self):
        annees = [2026, -44, 12000, 45, -10000]
        dates = sorted(DateEtendue.creer(a, 1, 1) for a in annees)
        self.assertEqual(sorted(annees), [d.year for d in dates])
        self.assertLess(DATE_ETENDUE_MIN, dates[0])

    def test_29_fevrier(self):
        self.assertEqual(29, DateEtendue.creer(-44, 2, 29).day)
        with self.assertRaises(ValueError):
            DateEtendue.creer(-43, 2, 29)

    def test_conversion_repetee_sans_effet(self):
        date = DateEtendue.depuis(datetime.datetime(1745, 6, 5, 14, 30))
        self.assertIs(date, DateEtendue.depuis(date))

    def test_heure(self):
        date = DateEtendue.creer(-44, 3, 15, 9, 5)
        self.assertEqual("09h05", date.strftime('%Hh%M'))
        self.assertEqual(datetime.time(9, 5), date.time())

    def test_enregistrement(self):
        date = DateEtendue.creer(-44, 3, 15, 9, 5)
        self.assertEqual(date, dill.loads(dill.dumps(date)))


if __name__ == '__main__':
    unittest.main()
