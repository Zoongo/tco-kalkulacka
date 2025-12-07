from enum import Enum

###
class PropertyType(Enum):
    DUM = 1,
    BYT = 2

class HeatingEnergy(Enum):
    ELEKTRINA = 1,
    PLYN = 2
    DREVO = 3
    OLEJ = 4
    UTO = 5
    NONE = 0

class PENBcategory(Enum):
    A = 1,
    B = 2,
    C = 3,
    D = 4,
    E = 5,
    F = 6,
    G = 7

class HeatingType(Enum):
    KONDENZACNI_KOTEL_PLYN = 1,
    PRIMOTOP = 2,
    PODLAHOVE_VYTAPENI = 3
    TEPELNE_CERPADLO_VZDUCH_VODA = 4
    TEPELNE_CERPADLO_ZEME_VODA = 5
    CENTRALNI_VYTAPENI = 6