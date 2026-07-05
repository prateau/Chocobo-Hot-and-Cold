from random import randint
from enum import Enum

## Valeurs par défaut

DEFAULT_MAX_X = 11
DEFAULT_MAX_Y = 22

DEFAULT_CERCLE_1 = 2
DEFAULT_CERCLE_2 = 5


## Représentation

# see https://www.redblobgames.com/grids/hexagons odd-r
class Hexagone():
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def getQ(self):
        parity = self.y&1
        return self.x - (self.y - parity) / 2

    def getR(self):
        return self.y

    def getS(self):
        return - self.getQ() - self.getR()

    def equals(self, hex):
        return self.x == hex.x and self.y == hex.y
    
    def substract(self, hex):
        q = self.getQ() - hex.getQ()
        r = self.getR() - hex.getR()
        parity = r&1
        return Hexagone(q + (r - parity) / 2, r)
    
    def getDistanceToZero(self):
        return (
            abs(self.getQ())
            + abs(self.getR())
            + abs(self.getS())
        ) / 2
    
    def getDistanceToHex(self, hex):
        return self.substract(hex).getDistanceToZero()
    
    def getPixelCoords(self, width, height):
        return (width * (self.getQ() + 1/2 * self.getR()), height * 3/4 * self.getR())
    
    def toString(self):
        return "(" + str(self.x) + ", " + str(self.y) + ")"


def getRandomCase(maxX, maxY):
    return Hexagone(randint(1, maxX), randint(1, maxY))


## Le jeu

class Result(Enum):
    RIEN = "rien"
    CERCLE_1 = "cercle 1"
    CERCLE_2 = "cercle 2"
    GAGNE = "gagné"

class Game():
    def __init__(self, maxX = DEFAULT_MAX_X, maxY = DEFAULT_MAX_Y, cercle1 = DEFAULT_CERCLE_1, cercle2 = DEFAULT_CERCLE_2):
        # Les paramètres du jeu
        self.maxX = maxX
        self.maxY = maxY
        self.cercle1 = cercle1
        self.cercle2 = cercle2
        self.__hex = getRandomCase(maxX, maxY) # L'objet caché à trouver
        self.startingPosition = getRandomCase(maxX, maxY) # La position de départ du chocobo
        self.historique = [] # L'historique des essais

    def __getDistance(self, hex):
        return self.__hex.getDistanceToHex(hex)
    
    def __getResult(self, hex):
        distance = self.__getDistance(hex)

        if (distance == 0):
            return Result.GAGNE
        if (distance <= self.cercle1):
            return Result.CERCLE_1
        if (distance <= self.cercle2):
            return Result.CERCLE_2
        return Result.RIEN

    def guess(self, hex):
        result = self.__getResult(hex)
        self.historique.append([hex, result])

        return result

    def getCurrentPosition(self):
        if (len(self.historique) == 0):
            return self.startingPosition
        else:
            return self.historique[-1][0]

    def getNombreEtape(self):
        return len(self.historique)

    def getTotalDistance(self):
        result = 0
        lastPosition = self.startingPosition
        for k in range(len(self.historique)):
            result += lastPosition.getDistanceToHex(self.historique[k][0])
            lastPosition = self.historique[k][0]
        return result

    def getScore(self):
        return self.getNombreEtape() + self.getTotalDistance()

    def reset(self):
        self.historique = []

    def printResult(self):
        print("Résolu avec un score de ", self.getScore(), "(avec une distance totale de", self.getTotalDistance(), "et en", self.getNombreEtape(), "étapes)")
