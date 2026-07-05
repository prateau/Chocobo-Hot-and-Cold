from random import choice
from enum import Enum
from Game import *
from Utils import groupBy

## Grille de résolution

class Valeur(Enum):
    INCONNU = "0"
    PAS_PRESENT = "X"

class Grille():
    def __init__(self, game):
        self.values = [[Valeur.INCONNU for x in range(game.maxX)] for y in range(game.maxY)]
        self.game = game

    def getValue(self, hex):
        return self.values[hex.y-1][hex.x-1]

    def setValue(self, hex, value):
        self.values[hex.y-1][hex.x-1] = value

    # Pour itérer sur les cases. Attention ça n'est pas possible de mettre à jour une var dans le callback parce que python...
    def iterate(self, callback):
        for y in range(1, self.game.maxY + 1):
            for x in range(1, self.game.maxX + 1):
                callback(Hexagone(x, y))

    # Pour avoir toutes les cases sous forme de liste. Cette fonction sert de secours à celle du dessus pour ce cas nul
    def getListAllHex(self):
        result = []
        for y in range(1, self.game.maxY + 1):
            for x in range(1, self.game.maxX + 1):
                result.append(Hexagone(x, y))
        return result

    # Toutes les cases valides en fonction de leur distance
    def getAllDistanceDict(self, _hex):
        return groupBy(
            lambda hex: hex.getDistanceToHex(_hex),
            filter(lambda hex: self.getValue(hex) == Valeur.INCONNU, self.getListAllHex())
        )

    def reset(self):
        self.iterate(lambda hex: self.setValue(hex, Valeur.INCONNU))

    def print(self):
        for y in range(self.game.maxY):
            prefix = "" if y&1 else " "
            print(prefix + " ".join(map(lambda x : x.value, self.values[y])))


## Mise à jour de la grille

def updateGagne(grille, _hex):
    def lambdaRien(hex):
        if (not hex.equals(_hex)):
            grille.setValue(hex, Valeur.PAS_PRESENT)
    grille.iterate(lambdaRien)

def updateRien(grille, _hex):
    def lambdaRien(hex):
        if (hex.getDistanceToHex(_hex) <= grille.game.cercle2):
            grille.setValue(hex, Valeur.PAS_PRESENT)
    grille.iterate(lambdaRien)

def updateCercle2(grille, _hex):
    def lambdaCercle2(hex):
        distance = hex.getDistanceToHex(_hex)
        if (distance > grille.game.cercle2):
            grille.setValue(hex, Valeur.PAS_PRESENT)
        if (distance <= grille.game.cercle1):
            grille.setValue(hex, Valeur.PAS_PRESENT)
    grille.iterate(lambdaCercle2)

def updateCercle1(grille, _hex):
    def lambdaCercle1(hex):
        distance = hex.getDistanceToHex(_hex)
        if (distance > grille.game.cercle1):
            grille.setValue(hex, Valeur.PAS_PRESENT)
        if (distance == 0):
            grille.setValue(hex, Valeur.PAS_PRESENT)
    grille.iterate(lambdaCercle1)

def updateResult(grille, hex, result): # Match case à partir de python 3.10
    if (result == Result.GAGNE):
        updateGagne(grille, hex)
    elif (result == Result.RIEN):
        updateRien(grille, hex)
    elif (result == Result.CERCLE_2):
        updateCercle2(grille, hex)
    elif (result == Result.CERCLE_1):
        updateCercle1(grille, hex)


## Solveurs

class BruteForce():
    def __init__(self, verbose = False):
        self.grille = None
        self.verbose = verbose

    def initGame(self, game):
        self.grille = Grille(game)
        for h in game.historique:
            [hex, result] = h
            self.processResult(hex, result)

    def getNextPositions(self, _hex):
        return list(filter(lambda hex: self.grille.getValue(hex) == Valeur.INCONNU, self.grille.getListAllHex()))

    def processResult(self, hex, result):
        updateResult(self.grille, hex, result)

    def getName():
        return "Brute force"


# Cet algorithme va forcément chercher la position suivante parmi les cases inconnues les plus proches de lui + offset
class MinDistance():
    def __init__(self, offset = 0, verbose = False):
        self.grille = None
        self.verbose = verbose
        self.offset = offset

    def initGame(self, game):
        self.grille = Grille(game)
        for h in game.historique:
            [hex, result] = h
            self.processResult(hex, result)

    def __getMinDistance(self, hex):
        allDistanceDict = self.grille.getAllDistanceDict(hex)

        minDistance = sorted(allDistanceDict.keys())[0]
        for o in range(self.offset):
            distanceWithOffset = minDistance + self.offset - o
            if (distanceWithOffset in allDistanceDict):
                return allDistanceDict[distanceWithOffset]

        return allDistanceDict[minDistance]

    def getNextPositions(self, hex):
        return self.__getMinDistance(hex)

    def processResult(self, hex, result):
        updateResult(self.grille, hex, result)

    def getName():
        return "Min Distance"


# Cet algorithme est exactement le même qu'au dessus mais il choisit parmi la distance pour prende la case avec + de voisins
class MinDistanceMaxNeighbour():
    def __init__(self, offset = 0, neighbourDistance = 1, verbose = False):
        self.grille = None
        self.verbose = verbose
        self.offset = offset
        self.neighbourDistance = neighbourDistance

    def initGame(self, game):
        self.grille = Grille(game)
        for h in game.historique:
            [hex, result] = h
            self.processResult(hex, result)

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

    def getNextPositions(self, hex):
        return self.__getMinDistanceAndMaxNeighbour(hex)

    def processResult(self, hex, result):
        updateResult(self.grille, hex, result)

    def getName():
        return "Min Distance, Max Neighbour"


## Stats

def solve(solveur, _game = None):
    game = _game if _game != None else Game()
    solveur.initGame(game)

    result = None
    hex = game.getCurrentPosition()
    while result != Result.GAGNE:
        possibleNextPositions = solveur.getNextPositions(hex)
        hex = choice(possibleNextPositions)
        if (solveur.verbose):
            print("Prochaine position : ", hex.toString())
        result = game.guess(hex)
        if (solveur.verbose):
            print("Résultat obtenu : ", result)
        solveur.processResult(hex, result)

    if (solveur.verbose):
        game.printResult()

def statsSolveur(solveur, creatGame, n):
    totalScore = 0
    totalEtapes = 0
    totalDistance = 0
    for k in range(n):
        game = creatGame()
        solve(solveur, game)
        totalScore += game.getScore()
        totalEtapes += game.getNombreEtape()
        totalDistance += game.getTotalDistance()
    print("moyenne score :", totalScore / k)
    print("moyenne étapes :", totalEtapes / k)
    print("moyenne distance :", totalDistance / k)
