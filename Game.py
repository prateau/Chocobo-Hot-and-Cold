from random import choice, randint
from math import floor
from enum import Enum

## Constantes du problème

MAX_X = 12
MAX_Y = 30

CERCLE_1 = 2
CERCLE_2 = 5

class Result(Enum):
    RIEN = "rien"
    CERCLE_1 = "cercle 1"
    CERCLE_2 = "cercle 2"
    GAGNE = "gagné"


## Utils

def groupBy(_lambda, _list):
    result = dict()
    for item in _list:
        key = _lambda(item)
        if (key in result):
            result[key].append(item)
        else:
            result[key] = [item]
    return result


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

def axialDistance(hexA, hexB):
    return (
        abs(hexA.getQ() - hexB.getQ())
          + abs(hexA.getQ() + hexA.getR() - hexB.getQ() - hexB.getR())
          + abs(hexA.getR() - hexB.getR())
    ) / 2

def isOOB(hex):
    return hex.x < 1 or hex.y < 1 or hex.x > MAX_X or hex.y > MAX_Y

def getRandomCase():
    return Hexagone(randint(1, MAX_X), randint(1, MAX_Y))


## Le problème

class Game():
    def __init__(self):
        self.__hex = getRandomCase()
        self.historique = []

    def __getDistance(self, hex):
        return axialDistance(hex, self.__hex)

    def guess(self, hex):
        distance = self.__getDistance(hex)
        self.historique.append(hex)

        if (distance == 0):
            return Result.GAGNE
        if (distance <= CERCLE_1):
            return Result.CERCLE_1
        if (distance <= CERCLE_2):
            return Result.CERCLE_2
        return Result.RIEN

    def getNombreEtape(self):
        return len(self.historique)

    def getTotalDistance(self):
        result = 0
        for k in range(len(self.historique) - 1):
            result += axialDistance(self.historique[k], self.historique[k+1])
        return result

    def getScore(self):
        return self.getNombreEtape() + self.getTotalDistance()

    def getHistorique(self):
        return self.historique

    def reset(self):
        self.historique = []

    def printResult(self):
        print("Résolu avec un score de ", self.getScore(), "(avec une distance totale de", self.getTotalDistance(), "et en", self.getNombreEtape(), "étapes)")


## Représentation

class Valeur(Enum):
    INCONNU = "0"
    PAS_PRESENT = "X"

class Grille():
    def __init__(self):
        self.values = [[Valeur.INCONNU for x in range(MAX_X)] for y in range(MAX_Y)]

    def getValue(self, hex):
        return self.values[hex.y-1][hex.x-1]

    def setValue(self, hex, value):
        self.values[hex.y-1][hex.x-1] = value

    # Pour itérer sur les cases. Attention ça n'est pas possible de mettre à jour une var dans le callback parce que python...
    def iterate(self, callback):
        for y in range(1, MAX_Y + 1):
            for x in range(1, MAX_X + 1):
                callback(Hexagone(x, y))

    # Pour avoir toutes les cases sous forme de liste. Cette fonction sert de secours à celle du dessus pour ce cas nul
    def getListAllHex(self):
        result = []
        for y in range(1, MAX_Y + 1):
            for x in range(1, MAX_X + 1):
                result.append(Hexagone(x, y))
        return result

    # Toutes les cases valides en fonction de leur distance
    def getAllDistanceDict(self, _hex):
        return groupBy(
            lambda hex: axialDistance(hex, _hex),
            filter(lambda hex: self.getValue(hex) == Valeur.INCONNU, self.getListAllHex())
        )

    def reset(self):
        self.iterate(lambda hex: self.setValue(hex, Valeur.INCONNU))

    def print(self):
        for y in range(MAX_Y):
            prefix = "" if y&1 else " "
            print(prefix + " ".join(map(lambda x : x.value, self.values[y])))


## Résolution

def updateRien(grille, _hex):
    def lambdaRien(hex):
        if (axialDistance(hex, _hex) <= CERCLE_2):
            grille.setValue(hex, Valeur.PAS_PRESENT)
    grille.iterate(lambdaRien)

def updateCercle2(grille, _hex):
    def lambdaCercle2(hex):
        distance = axialDistance(hex, _hex)
        if (distance > CERCLE_2):
            grille.setValue(hex, Valeur.PAS_PRESENT)
        if (distance <= CERCLE_1):
            grille.setValue(hex, Valeur.PAS_PRESENT)
    grille.iterate(lambdaCercle2)

def updateCercle1(grille, _hex):
    def lambdaCercle1(hex):
        distance = axialDistance(hex, _hex)
        if (distance > CERCLE_1):
            grille.setValue(hex, Valeur.PAS_PRESENT)
        if (distance == 0):
            grille.setValue(hex, Valeur.PAS_PRESENT)
    grille.iterate(lambdaCercle1)

def updateResult(grille, hex, result): # Match case python 3.10
    if (result == Result.RIEN):
        updateRien(grille, hex)
    elif (result == Result.CERCLE_2):
        updateCercle2(grille, hex)
    elif (result == Result.CERCLE_1):
        updateCercle1(grille, hex)


class BruteForce():
    def __init__(self, verbose = False):
        self.grille = Grille()
        self.verbose = verbose

    def getNextPosition(self, _hex):
        valid = False

        while (not valid):
            hex = getRandomCase()
            valid = self.grille.getValue(hex) == Valeur.INCONNU

        return hex

    def reset(self):
        self.grille.reset()

    def processResult(self, hex, result):
        updateResult(self.grille, hex, result)


# Cet algorithme va forcément chercher la position suivante parmi les cases inconnues les plus proches de lui + offset
class MinDistance():
    def __init__(self, offset = 0, verbose = False):
        self.grille = Grille()
        self.verbose = verbose
        self.offset = offset

    def __getMinDistance(self, hex):
        allDistanceDict = self.grille.getAllDistanceDict(hex)

        minDistance = sorted(allDistanceDict.keys())[0]
        for o in range(self.offset):
            distanceWithOffset = minDistance + self.offset - o
            if (distanceWithOffset in allDistanceDict):
                return allDistanceDict[distanceWithOffset]

        return allDistanceDict[minDistance]

    def getNextPosition(self, hex):
        allPosition = self.__getMinDistance(hex)

        return choice(allPosition)

    def reset(self):
        self.grille.reset()

    def processResult(self, hex, result):
        updateResult(self.grille, hex, result)


# Cet algorithme est exactement le même qu'au dessus mais il choisit parmi la distance pour prende la case avec + de voisins
class MinDistanceMaxNeighbour():
    def __init__(self, offset = 0, neighbourDistance = 1, verbose = False):
        self.grille = Grille()
        self.verbose = verbose
        self.offset = offset
        self.neighbourDistance = neighbourDistance

    def __getMinDistance(self, hex):
        allDistanceDict = self.grille.getAllDistanceDict(hex)

        minDistance = sorted(allDistanceDict.keys())[0]
        for o in range(self.offset):
            distanceWithOffset = minDistance + self.offset - o
            if (distanceWithOffset in allDistanceDict):
                return allDistanceDict[distanceWithOffset]

        return allDistanceDict[minDistance]

    def __getNumberNeighbour(self, hex):
        allDistanceDict = self.grille.getAllDistanceDict(hex)
        result = 0

        for distance in allDistanceDict.keys():
            if (distance <= self.neighbourDistance):
                result += len(allDistanceDict[distance])

        return result

    def __getMinDistanceAndMaxNeighbour(self, hex):
        hexByNeighbour = groupBy(
            self.__getNumberNeighbour,
            self.__getMinDistance(hex)
        )

        maxNeighbour = sorted(hexByNeighbour.keys())[-1]
        return hexByNeighbour[maxNeighbour]

    def getNextPosition(self, hex):
        allPosition = self.__getMinDistanceAndMaxNeighbour(hex)

        return choice(allPosition)

    def reset(self):
        self.grille.reset()

    def processResult(self, hex, result):
        updateResult(self.grille, hex, result)


## Stats

def solve(solveur, _game = None):
    game = _game if _game != None else Game()
    game.reset()
    solveur.reset()

    result = None
    hex = getRandomCase()
    while result != Result.GAGNE:
        hex = solveur.getNextPosition(hex)
        result = game.guess(hex)
        solveur.processResult(hex, result)

    if (solveur.verbose):
        game.printResult()

def statsSolveur(solveur, n):
    totalScore = 0
    totalEtapes = 0
    totalDistance = 0
    for k in range(n):
        game = Game()
        solve(solveur, game)
        totalScore += game.getScore()
        totalEtapes += game.getNombreEtape()
        totalDistance += game.getTotalDistance()
    print("moyenne score :", totalScore / k)
    print("moyenne étapes :", totalEtapes / k)
    print("moyenne distance :", totalDistance / k)

