"""Dates de jeu sans limite d'année.

Le calendrier grégorien se répète à l'identique tous les 400 ans : une date est donc un nombre de cycles,
plus un datetime dont l'année est comprise entre 2000 et 2399."""
import datetime
from dataclasses import dataclass

from dateutil.relativedelta import relativedelta

ANNEES_PAR_CYCLE = 400
JOURS_PAR_CYCLE = 146097
ANNEE_DE_BASE = 2000


@dataclass(frozen=True, order=True)
class DateEtendue:
    """Date dont l'année est quelconque ; -44 est l'année « -44 ». Créer avec creer() ou depuis()."""
    cycles: int
    date: datetime.datetime

    @classmethod
    def creer(cls, annee, mois, jour, heure=0, minute=0, seconde=0, microseconde=0):
        cycles, reste = divmod(annee - ANNEE_DE_BASE, ANNEES_PAR_CYCLE)
        return cls(cycles, datetime.datetime(ANNEE_DE_BASE + reste, mois, jour,
                                             heure, minute, seconde, microseconde))

    @classmethod
    def depuis(cls, valeur):
        """Convertit un datetime ; une DateEtendue est rendue telle quelle."""
        if isinstance(valeur, cls):
            return valeur
        return cls.creer(valeur.year, valeur.month, valeur.day,
                         valeur.hour, valeur.minute, valeur.second, valeur.microsecond)

    @property
    def year(self):
        return self.date.year + ANNEES_PAR_CYCLE * self.cycles

    @property
    def month(self):
        return self.date.month

    @property
    def day(self):
        return self.date.day

    @property
    def hour(self):
        return self.date.hour

    @property
    def minute(self):
        return self.date.minute

    def jour(self):
        """Le même jour, à minuit : sert de première clé de tri des scènes (voir DateScene.clef_tri)."""
        return DateEtendue(self.cycles, self.date.replace(hour=0, minute=0, second=0, microsecond=0))

    def minutes_depuis_minuit(self):
        """L'heure sous forme d'un entier comparable (17h30 = 1050), pour départager des scènes du même jour."""
        return self.date.hour * 60 + self.date.minute

    def weekday(self):
        return self.date.weekday()

    def time(self):
        return self.date.time()

    def strftime(self, format_):
        """Réservé aux heures : un code d'année donnerait une année fausse."""
        return self.date.time().strftime(format_)

    def __add__(self, delta):
        if not isinstance(delta, relativedelta):
            return NotImplemented
        cycles_annees, annees = divmod(delta.years, ANNEES_PAR_CYCLE)
        cycles_jours, jours = divmod(delta.days, JOURS_PAR_CYCLE)
        resultat = self.date + relativedelta(years=annees, months=delta.months, days=jours,
                                             hours=delta.hours, minutes=delta.minutes,
                                             seconds=delta.seconds, microseconds=delta.microseconds)
        nouvelle = DateEtendue.depuis(resultat)
        return DateEtendue(self.cycles + cycles_annees + cycles_jours + nouvelle.cycles, nouvelle.date)

    __radd__ = __add__

    def __str__(self):
        origine = str(self.date)
        return str(self.year)+origine[4:]


# plus petite que toute date saisie : sert au tri des scènes sans date
DATE_ETENDUE_MIN = DateEtendue(-10 ** 12, datetime.datetime(ANNEE_DE_BASE, 1, 1))
