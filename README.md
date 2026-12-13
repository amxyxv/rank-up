# Rank Up 🎮

CISC 121 Individual Project

## Demo Video

[Watch the demo](https://queensuca-my.sharepoint.com/:v:/g/personal/25qq_queensu_ca/IQDA11pd2zzUTJGZzXkrZ3tqARNe6yg0VzuU2f_X9t6hKdw?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=tFwBVj)

## What it is

Rank Up is a sorting and searching simulator made with Python and Gradio. Instead of sorting plain numbers, it
sorts a **game lobby**: every player has a name and a rating, and the algorithm ranks them from lowest to highest.
You go through the algorithm one step at a time and the app tells you what happened and why.

It uses the algorithms from class: insertion sort, bubble sort, selection sort, linear search and binary search.

## Features

- **Sort the Lobby**: pick an algorithm, the number of players and the lobby type (random, already sorted or
  reversed). Press Next / Back to go through it step by step.
  - The players being compared or swapped are highlighted.
  - A message explains each step, e.g. "1610 < 2170, so NeonFang shifts right to make room."
  - The code panel shows which line of the algorithm is running (→).
  - It counts comparisons and moves as it goes.
- **Compare**: runs all three sorts on the same lobby and shows a table of how much work each one did. Try
  "Already sorted" and "Reversed" to see best and worst cases.
- **Quiz Mode**: the app stops before each decision and asks you a yes/no question, like "Will these two swap?".
  It keeps score and tracks your streak.
- **Find a Player**: linear search and binary search look for the same player on a sorted leaderboard, so you can
  see how many fewer checks binary search needs.

## How to run it

You need Python 3.10 or newer.

```bash
pip install -r requirements.txt
python app.py
```

Then open the link that shows up in the terminal (usually http://127.0.0.1:7860).

To run the tests:

```bash
python test_sorting.py
```

## Files

| File | What it does |
|---|---|
| `app.py` | The Gradio interface: the tabs, buttons, and functions that run when you click them |
| `sorting.py` | Makes the lobby and has the sorting and searching algorithms |
| `test_sorting.py` | Checks that every sort and search gives the right answer |

## How it works

Each algorithm is the version from class, but every time it compares or moves a player it calls `save_step()`,
which adds a dictionary to a list:

```python
{"lobby": [...], "highlight": [2, 3], "color": "compare",
 "message": "2170 > 1610, the left one is higher, so swap.", "line": 7,
 "comparisons": 4, "moves": 2, "question": ("Will ... swap?", "Yes")}
```

So the algorithm runs once and makes a list of steps. The Next and Back buttons just change which step is shown
(the index goes up or down by 1), and `draw_lobby()` turns that step into HTML cards where the bar height is the
rating. Quiz Mode only shows the steps that have a question.

`save_step()` stores `lobby.copy()`, not `lobby`. Without the copy, every step would point to the same list and
they would all show the final sorted lobby.

## Lessons Learned

- Saving each step with `lobby.copy()` matters. Without the copy, every step pointed to the same list, so they all
  showed the final sorted lobby instead of the lobby at that moment.
- Gradio buttons don't remember anything on their own. `gr.State` is what keeps the current step number between clicks.
- Counting comparisons made Big-O make sense: on a reversed lobby of 8 players, bubble sort did 28 swaps (8 × 7 / 2),
  but on an already sorted lobby it only needed 7 comparisons and stopped early.
- Writing the "why" message for every step showed me exactly where insertion, bubble and selection sort are different.

## Opportunities

- Add merge sort and quick sort.
- Add a Play button that goes through the steps automatically.
- Let users type in their own ratings instead of only random lobbies.
- Put the app online on Hugging Face Spaces so it runs without installing anything.

## Wins

- Every step explains why it happens, and the code panel shows which line is running.
- Quiz Mode turns the algorithms into a game where you guess the next move.
- The tests check that every sort and search gives the right answer.
