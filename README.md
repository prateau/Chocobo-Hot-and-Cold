# Chocobo Hot and Cold

This project is a recreation of the Chocobo Hot and Cold minigame in another eden (https://anothereden.wiki/w/Memories_of_Another_Sky/Chocobo_Hot_%26_Cold)

This project contains different solvers to this game and a basic GUI to play the game. The goal is to make a macro to play the game automatically in another eden

## Installation

This project runs with python 3.9.7

```python
pip install -r requirements.txt
```

To launch the GUI :

```python
python Gui.py
```

The `Solver.py` file expose different solver for the game and a method to have stats on the differents solvers

```python
statsSolveur(
    BruteForce(), # Replace with any solver
    lambda : Game(), # Change if you want other game parameters
    100 # Number of iterations
)
```
