from nicegui import ui
from Game import *
from Solver import *

## Constantes

class Solveur(Enum):
    BRUTE_FORCE = BruteForce.getName()
    MIN_DISTANCE = MinDistance.getName()
    MIN_DISTANCE_MAX_NEIGHBOUR = MinDistanceMaxNeighbour.getName()
    
solveurOptions = {
    Solveur.BRUTE_FORCE: Solveur.BRUTE_FORCE.value,
    Solveur.MIN_DISTANCE: Solveur.MIN_DISTANCE.value,
    Solveur.MIN_DISTANCE_MAX_NEIGHBOUR: Solveur.MIN_DISTANCE_MAX_NEIGHBOUR.value
}

## état de l'interface

class GameState():
    def __init__(self):
        self.maxX = DEFAULT_MAX_X
        self.maxY = DEFAULT_MAX_Y
        self.cercle1 = DEFAULT_CERCLE_1
        self.cercle2 = DEFAULT_CERCLE_2
        self.__initSolveur()
        self.__createGame()
        self.__init()
    
    def __createGame(self):
        self.game = Game(maxX=self.maxX, maxY=self.maxY, cercle1=self.cercle1, cercle2=self.cercle2)
    
    def __init(self):
        self.result = None
        self.solveur.initGame(self.game)
        self.setAdvisedPositions()
    
    def __initSolveur(self):
        self.disableSolveur = True
        self.solveurType = Solveur.BRUTE_FORCE
        self.offset = 0
        self.neighbourDistance = 1
        self.solveur = BruteForce()
        self.advisedPositions = []

    def setAdvisedPositions(self):
        self.advisedPositions = [] if self.disableSolveur else self.solveur.getNextPositions(self.game.getCurrentPosition())
    
    def getResult(self):
        if self.result == None:
            return 'Aucune case choisie'
        return self.result.value
        
    def newGame(self):
        self.__createGame()
        self.__init()
        grid.refresh()
        statut.refresh()
        
    def resetGame(self):
        self.game.reset()
        self.__init()
        grid.refresh()
        statut.refresh()

    def clickCase(self, hex):
        self.result = self.game.guess(hex)
        self.solveur.processResult(hex, self.result)
        self.setAdvisedPositions()
        grid.refresh()
        statut.refresh()

    def chooseRandomSolveurPosition(self):
        if (len(self.advisedPositions) != 0):
            self.clickCase(choice(self.advisedPositions))
    
    def setMaxX(self, maxX):
        self.maxX = int(maxX)
        self.newGame()
    
    def setMaxY(self, maxY):
        self.maxY = int(maxY)
        self.newGame()
    
    def setCercle1(self, cercle1):
        self.cercle1 = int(cercle1)
        self.newGame()
    
    def setCercle2(self, cercle2):
        self.cercle2 = int(cercle2)
        self.newGame()
    
    def __setSolveur(self):
        if (self.solveurType == Solveur.BRUTE_FORCE):
            self.solveur = BruteForce()
        elif (self.solveurType == Solveur.MIN_DISTANCE):
            self.solveur = MinDistance(offset=self.offset)
        elif (self.solveurType == Solveur.MIN_DISTANCE_MAX_NEIGHBOUR):
            self.solveur = MinDistanceMaxNeighbour(offset=self.offset, neighbourDistance=self.neighbourDistance)
        self.solveur.initGame(self.game)
        self.setAdvisedPositions()
        grid.refresh()
        ligneSolveur.refresh()
        statut.refresh()
    
    def setSolveurType(self, solveurType):
        self.solveurType = solveurType
        self.__setSolveur()
    
    def setOffset(self, offset):
        self.offset = int(offset)
        self.__setSolveur()
    
    def setNeighbourDistance(self, neighbourDistance):
        self.neighbourDistance = int(neighbourDistance)
        self.__setSolveur()

    def setDisableSolveur(self, disableSolveur):
        self.disableSolveur = disableSolveur
        self.setAdvisedPositions()
        grid.refresh()
        ligneSolveur.refresh()
        statut.refresh()


## Objets pour le visuel

ui.colors(advised='#0000FF', empty='#000000', unknown='#00FF00')

class HexButton(ui.button):
    def __init__(self, hex, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.hex = hex
        self.icon = 'star' if (gameState.game.getCurrentPosition().equals(self.hex)) else None
        self.on('click', self.click)
        self.props(self.getProps())

    def click(self):
        gameState.clickCase(self.hex)

    def getProps(self):
        base = 'round unelevated size=xs color='
        if (any(map(lambda hex: hex.equals(self.hex), gameState.advisedPositions))):
            return base + 'advised'
        if (gameState.solveur.grille.getValue(self.hex) == Valeur.INCONNU):
            return base + 'unknown'
        return base + 'empty'


@ui.refreshable
def ligneSolveur():
    with ui.row():
        ui.switch('Désactiver le solveur', value=gameState.disableSolveur, on_change=lambda e: gameState.setDisableSolveur(e.value))
        if (not gameState.disableSolveur):
            ui.button('Laisser le solveur choisir une case', on_click=gameState.chooseRandomSolveurPosition)
            ui.select(solveurOptions, label='Choix du solveur', value=gameState.solveurType, on_change=lambda e: gameState.setSolveurType(e.value))
            if (gameState.solveurType == Solveur.MIN_DISTANCE or gameState.solveurType == Solveur.MIN_DISTANCE_MAX_NEIGHBOUR):
                ui.number('offset', value=gameState.offset, precision=0, format='%.0f', on_change=lambda e: gameState.setOffset(e.value))
            if (gameState.solveurType == Solveur.MIN_DISTANCE_MAX_NEIGHBOUR):
                ui.number('neighbourDistance', value=gameState.neighbourDistance, precision=0, format='%.0f', on_change=lambda e: gameState.setNeighbourDistance(e.value))

@ui.refreshable
def grid():
    with ui.column().style('gap:0;'):
        for y in range(1, gameState.game.maxY + 1):
            offset = 'margin-left:0.85rem;' if y&1 else ''
            with ui.row().style('gap:0.1rem; ' + offset):
                for x in range(1, gameState.game.maxX + 1):
                    HexButton(Hexagone(x, y))

@ui.refreshable
def statut():
    ui.label(f'Résultat : {gameState.getResult()}')
    ui.label(f'Nombre d\'étapes : {gameState.game.getNombreEtape()}')
    ui.label(f'Distance totale : {gameState.game.getTotalDistance()}')
    ui.label(f'Score : {gameState.game.getScore()}')


## Rendu

gameState = GameState()

with ui.card():
    with ui.row():
        ui.button('Nouvelle partie', on_click=gameState.newGame)
        ui.button('Réinitialiser la partie', on_click=gameState.resetGame)
        ui.number('Largeur de la grille', value=DEFAULT_MAX_X, precision=0, format='%.0f', on_change=lambda e: gameState.setMaxX(e.value))
        ui.number('Longueur de la grille', value=DEFAULT_MAX_Y, precision=0, format='%.0f', on_change=lambda e: gameState.setMaxY(e.value))
        ui.number('Distance de détection proche', value=DEFAULT_CERCLE_1, precision=0, format='%.0f', on_change=lambda e: gameState.setCercle1(e.value))
        ui.number('Distance de détection loin', value=DEFAULT_CERCLE_2, precision=0, format='%.0f', on_change=lambda e: gameState.setCercle2(e.value))
with ui.card():
    ligneSolveur()

with ui.row():
    with ui.card():
        grid()
    with ui.column():
        with ui.card():
            statut()
        with ui.card():
            ui.label('Légende')
            with ui.row().style('gap:0.2rem;'):
                ui.button().props('round unelevated size=xs color=unknown')
                ui.label('Case inconnue')
            with ui.row().style('gap:0.2rem;'):
                ui.button().props('round unelevated size=xs color=empty')
                ui.label('Case où le trésor n\'est pas présent')
            with ui.row().style('gap:0.2rem;'):
                ui.button().props('round unelevated size=xs color=advised')
                ui.label('Case conseillée par le solveur')
            with ui.row().style('gap:0.2rem;'):
                ui.button(icon='star').props('round unelevated size=xs color=unknown')
                ui.label('Case où est actuellement le chocobo')

ui.run()
