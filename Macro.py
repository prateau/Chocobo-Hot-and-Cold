import pyautogui
import time
import math
from Game import *
from Solver import *
import easyocr
import os

HEX_HEIGHT = 0.13
HEX_WIDTH = 0.12
MOVE_INTERVAL = 1

BASE_WAIT = 1
START_WAIT = 5
DIG_WAIT = 0.1
RESET_WAIT = 0.3
RESET_GAME_WAIT = 5
DIG_TIMEOUT = 3
GAME_DURATION = 60
GAME_TIMEOUT = 80

CONFIDENCE_MENE = 0.8
CONFIDENCE_DIG = 0.7
CONFIDENCE_END = 0.5

SCREEN_NAME = 'temp_dig_result.png'
DETECTED_TEXTS = {
    'Kweh_': Result.RIEN, 'Kwehz': Result.RIEN, 'Kweh_.': Result.RIEN,
    'Kweh?i': Result.CERCLE_2, 'Kweh?': Result.CERCLE_2, 'Kweh?1': Result.CERCLE_2,
    'Kwehhh?i': Result.CERCLE_1, 'Kwehhh?1': Result.CERCLE_1,
    'K-KWEHHHII': Result.GAGNE, 'K-KWEHHHI': Result.GAGNE
}

BASE_MOUSE = (0.5, 0.5) # Centre de l'écran
MOUSE_DISTANCE = 100

MENE_RESTART = (0.78, 0.4)
START_BUTTON = (0.5, 0.4)
PLAY_BUTTON = (0.5, 0.55)
NEVERMIND_BUTTON = (0.5, 0.8)
DIG_BUTTON = (0.85, 0.85)
RESULT_REGION = (0.25, 0.2, 0.5, 0.15)
DIG_REGION = (0.75, 0.7, 0.2, 0.3)
END_REGION = (0.25, 0.3, 0.5, 0.4)

STARTING_POSITION = Hexagone(7, 18)

pyautogui.pyscreeze.USE_IMAGE_NOT_FOUND_EXCEPTION = False
reader = easyocr.Reader(['en']) # this needs to run only once to load the model into memory

class RealGame():
    def __init__(self, fenetre):
        self.__fenetre = fenetre
        self.maxX = DEFAULT_MAX_X
        self.maxY = DEFAULT_MAX_Y
        self.cercle1 = DEFAULT_CERCLE_1
        self.cercle2 = DEFAULT_CERCLE_2
        self.startingPosition = STARTING_POSITION
        self.historique = []

    # Pyautogui coordinates
    def __computeWidth(self, coef):
        return math.floor(self.__fenetre[2] * coef)

    def __computeHeight(self, coef):
        return math.floor(self.__fenetre[3] * coef)

    def __computeX(self, coef):
        return int(self.__fenetre[0]) + self.__computeWidth(coef)

    def __computeY(self, coef):
        return int(self.__fenetre[1]) + self.__computeHeight(coef)
    
    def __computeCoords(self, coords):
        return (self.__computeX(coords[0]), self.__computeY(coords[1]))
    
    def __computeRegion(self, coords):
        return (self.__computeX(coords[0]), self.__computeY(coords[1]), self.__computeWidth(coords[2]), self.__computeHeight(coords[3]))

    # Déplacement
    def __moveMouseRelative(self, x = 0, y = 0):
        baseMouse = self.__computeCoords(BASE_MOUSE)
        pyautogui.moveTo(baseMouse[0] + x, baseMouse[1] + y)

    def __moveChocobo(self, x, y, timePressed):
        self.__moveMouseRelative()
        pyautogui.mouseDown()
        self.__moveMouseRelative(x, y)
        time.sleep(timePressed)
        pyautogui.mouseUp()

    def __movePixelCoords(self, x, y):
        distance = math.sqrt(x*x+y*y)
        q = MOUSE_DISTANCE / distance
        self.__moveChocobo(x*q, y*q, MOVE_INTERVAL*distance)
    
    def __goToCase(self, hex):
        difference = hex.substract(self.getCurrentPosition()).getPixelCoords(HEX_WIDTH, HEX_HEIGHT)
        self.__movePixelCoords(difference[0], difference[1])

    # Actions
    def __dig(self):
        self.__click(DIG_BUTTON)

    def __getResult(self):
        resultRegion = self.__computeRegion(RESULT_REGION)
        pyautogui.screenshot(SCREEN_NAME, region=resultRegion)
        allResults = reader.readtext(SCREEN_NAME)
        allResults.sort(reverse=True, key=(lambda a : a[2]))
        result = allResults[0][1]
        if result not in DETECTED_TEXTS:
            newName = 'fail_' + str(time.time()) + '.png'
            os.rename(SCREEN_NAME, newName)
            print(allResults, newName)
            return Result.RIEN
        return DETECTED_TEXTS[result]

    def __click(self, position):
        computedPosition = self.__computeCoords(position)
        pyautogui.moveTo(computedPosition[0], computedPosition[1])
        pyautogui.click()
    
    def __checkDigButtonPresent(self):
        resultRegion = self.__computeRegion(DIG_REGION)
        return pyautogui.locateOnScreen('img/dig_pressed.png', confidence=CONFIDENCE_DIG, region=resultRegion) != None or pyautogui.locateOnScreen('img/dig.png', confidence=CONFIDENCE_DIG, region=resultRegion) != None
    
    # Public methods
    def startGame(self):
        self.__click(START_BUTTON)
        time.sleep(BASE_WAIT)
        self.__click(PLAY_BUTTON)
        time.sleep(START_WAIT)
        self.__click(BASE_MOUSE)
        time.sleep(BASE_WAIT)

    def resetGame(self):
        self.historique = []
        self.startingPosition = STARTING_POSITION
        time.sleep(RESET_GAME_WAIT)
        self.__click(MENE_RESTART)
        time.sleep(BASE_WAIT)

    def getCurrentPosition(self):
        if (len(self.historique) == 0):
            return self.startingPosition
        else:
            return self.historique[-1][0]

    def guess(self, hex):
        self.__goToCase(hex)
        self.__dig()
        time.sleep(DIG_WAIT)
        result = self.__getResult()

        self.historique.append([hex, result])
        return result

    def digOutAndReset(self):
        timeout = time.time() + DIG_TIMEOUT
        while (self.__checkDigButtonPresent() and time.time() < timeout): # On déterre le trésor
            self.__dig()
        while (not self.__checkDigButtonPresent() and time.time() < timeout): # On passe le résultat
            self.__dig()
        time.sleep(RESET_WAIT)
        self.reset()
    
    def reset(self):
        self.startingPosition = self.getCurrentPosition()
        self.historique = []
    
    def isGameEnded(self):
        resultRegion = self.__computeRegion(END_REGION)
        return pyautogui.locateOnScreen('img/found_result.png', confidence=CONFIDENCE_END, region=resultRegion) != None or pyautogui.locateOnScreen('img/times_up.png', confidence=CONFIDENCE_END, region=resultRegion) != None

    def skipResults(self):
        while pyautogui.locateOnScreen('img/reset.png', confidence=CONFIDENCE_END) == None:
            self.__click(DIG_BUTTON)

    def cancelGame(self):
        cancelButton = self.__computeCoords(NEVERMIND_BUTTON)
        pyautogui.click(x=cancelButton[0], y=cancelButton[1])
    
    def printResult(self):
        print("Résolu en", len(self.historique), "étapes (hors potentiels resets)")


def initGame():
    pyautogui.confirm(text='Go to Another Eden window and talk to Mene before pressing OK', title='Start', buttons=['OK'])
    time.sleep(BASE_WAIT)
    return RealGame(pyautogui.locateOnScreen('img/start.png', confidence=CONFIDENCE_MENE))

def playOneGame(game, solver):
    game.startGame()

    found = 0
    flagEnd = False
    timeEnd = time.time() + GAME_DURATION
    timeout = time.time() + GAME_TIMEOUT

    while found < 8 and not flagEnd and time.time() < timeout:
        try:
            solve(solver, game)
        except pyautogui.FailSafeException as e:
            raise e
        except Exception as e:
            print(e)
            if (time.time() > timeEnd):
                flagEnd = game.isGameEnded()
            game.reset()
        else:
            found += 1
            game.digOutAndReset()
    
    os.remove(SCREEN_NAME)
    game.skipResults()

def playMultipleGame(nb):
    game = initGame()
    solver = MinDistanceMaxNeighbour(offset=1, neighbourDistance=2, verbose=True)
    counter = 0
    while counter < nb:
        counter += 1
        playOneGame(game, solver)
        game.resetGame()

playMultipleGame(2)