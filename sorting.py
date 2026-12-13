# sorting.py
# The algorithms for Rank Up. Each one is the version from class, but every time
# something happens (a comparison, a swap, a shift) it saves a "step" so the app
# can show it one at a time.

import random

NAMES = ["NovaByte", "GhostPing", "ClutchKing", "PixelFox", "ShadowAce", "FrostWolf",
         "BlazeShot", "EchoRush", "ViperHex", "NeonFang", "StormVolt", "LunarKid",
         "TurboLag", "GlitchCore", "DriftZero", "EmberWave"]


def make_lobby(size, order):
    """Make a list of players. Each player is a dictionary with a name and a rating."""
    ratings = random.sample(range(100, 3000, 10), size)
    if order == "Already sorted":
        ratings.sort()
    elif order == "Reversed":
        ratings.sort(reverse=True)

    names = random.sample(NAMES, size)
    lobby = []
    for i in range(size):
        lobby.append({"name": names[i], "rating": ratings[i]})
    return lobby


def get_tier(rating):
    if rating >= 2500:
        return "Diamond"
    elif rating >= 1800:
        return "Platinum"
    elif rating >= 1200:
        return "Gold"
    elif rating >= 600:
        return "Silver"
    else:
        return "Bronze"


def save_step(steps, lobby, highlight, color, message, line, comparisons, moves, question=None):
    """Add one step to the list of steps.

    highlight: list of indexes to colour
    color:     "compare", "swap", "pick", "found" or "done"
    line:      which line of the code is running
    question:  (question, answer) for quiz mode, or None
    """
    step = {
        "lobby": lobby.copy(),      # copy, otherwise every step would show the final list
        "highlight": highlight,
        "color": color,
        "message": message,
        "line": line,
        "comparisons": comparisons,
        "moves": moves,
        "question": question,
    }
    steps.append(step)


# ---------------- Insertion sort ----------------
INSERTION_CODE = [
    "def insertion_sort(a):",
    "    for i in range(1, len(a)):",
    "        x = a[i]",
    "        j = i - 1",
    "        while j >= 0 and x < a[j]:",
    "            a[j + 1] = a[j]",
    "            j -= 1",
    "        a[j + 1] = x",
]


def insertion_sort_steps(lobby):
    a = lobby.copy()
    steps = []
    comparisons = 0
    moves = 0
    save_step(steps, a, [], "", "Start: insertion sort builds a sorted part on the left, one player at a time.",
              1, comparisons, moves)

    for i in range(1, len(a)):
        x = a[i]
        j = i - 1
        save_step(steps, a, [i], "pick", "i = " + str(i) + ": pick up " + x["name"] + " (" + str(x["rating"]) +
                  "). Walk left to find where it fits.", 3, comparisons, moves)

        while j >= 0:
            comparisons += 1
            question = "Holding " + x["name"] + " (" + str(x["rating"]) + "). Will " + a[j]["name"] + \
                       " (" + str(a[j]["rating"]) + ") shift right?"
            if x["rating"] < a[j]["rating"]:
                save_step(steps, a, [j], "compare", str(x["rating"]) + " < " + str(a[j]["rating"]) + ", so " +
                          a[j]["name"] + " shifts right to make room.", 5, comparisons, moves, (question, "Yes"))
                a[j + 1] = a[j]
                moves += 1
                j -= 1
            else:
                save_step(steps, a, [j], "compare", str(x["rating"]) + " is not less than " + str(a[j]["rating"]) +
                          ", so stop walking.", 5, comparisons, moves, (question, "No"))
                break

        a[j + 1] = x
        save_step(steps, a, [j + 1], "swap", "Drop " + x["name"] + " into index " + str(j + 1) +
                  ". Indexes 0 to " + str(i) + " are now in order.", 8, comparisons, moves)

    save_step(steps, a, list(range(len(a))), "done", "Sorted! " + str(comparisons) + " comparisons, " +
              str(moves) + " shifts.", 8, comparisons, moves)
    return steps


# ---------------- Bubble sort ----------------
BUBBLE_CODE = [
    "def bubble_sort(a):",
    "    n = len(a)",
    "    swapped = True",
    "    while swapped:",
    "        swapped = False",
    "        for i in range(1, n):",
    "            if a[i - 1] > a[i]:",
    "                a[i - 1], a[i] = a[i], a[i - 1]",
    "                swapped = True",
    "        n -= 1",
]


def bubble_sort_steps(lobby):
    a = lobby.copy()
    steps = []
    comparisons = 0
    moves = 0
    n = len(a)
    swapped = True
    save_step(steps, a, [], "", "Start: bubble sort swaps neighbours that are out of order. "
              "The highest player bubbles to the end each pass.", 1, comparisons, moves)

    while swapped:
        swapped = False
        for i in range(1, n):
            comparisons += 1
            left = a[i - 1]
            right = a[i]
            question = "Will " + left["name"] + " (" + str(left["rating"]) + ") and " + right["name"] + \
                       " (" + str(right["rating"]) + ") swap?"
            if left["rating"] > right["rating"]:
                save_step(steps, a, [i - 1, i], "compare", str(left["rating"]) + " > " + str(right["rating"]) +
                          ", the left one is higher, so swap.", 7, comparisons, moves, (question, "Yes"))
                a[i - 1], a[i] = a[i], a[i - 1]
                moves += 1
                swapped = True
                save_step(steps, a, [i - 1, i], "swap", "Swapped.", 8, comparisons, moves)
            else:
                save_step(steps, a, [i - 1, i], "compare", str(left["rating"]) + " < " + str(right["rating"]) +
                          ", already in order, no swap.", 7, comparisons, moves, (question, "No"))
        n -= 1
        if swapped:
            save_step(steps, a, [n], "done", "End of pass: " + a[n]["name"] + " is locked in at index " +
                      str(n) + ".", 10, comparisons, moves)
        else:
            save_step(steps, a, [], "", "No swaps in this whole pass, so the list is sorted. Stop early.",
                      4, comparisons, moves)

    save_step(steps, a, list(range(len(a))), "done", "Sorted! " + str(comparisons) + " comparisons, " +
              str(moves) + " swaps.", 4, comparisons, moves)
    return steps


# ---------------- Selection sort ----------------
SELECTION_CODE = [
    "def selection_sort(a):",
    "    n = len(a)",
    "    for i in range(n - 1):",
    "        smallest = i",
    "        for j in range(i + 1, n):",
    "            if a[j] < a[smallest]:",
    "                smallest = j",
    "        if smallest != i:",
    "            a[i], a[smallest] = a[smallest], a[i]",
]


def selection_sort_steps(lobby):
    a = lobby.copy()
    steps = []
    comparisons = 0
    moves = 0
    n = len(a)
    save_step(steps, a, [], "", "Start: selection sort finds the lowest player left and swaps them to the front.",
              1, comparisons, moves)

    for i in range(n - 1):
        smallest = i
        save_step(steps, a, [i], "pick", "Pass " + str(i) + ": assume " + a[i]["name"] + " is the lowest for now.",
                  4, comparisons, moves)
        for j in range(i + 1, n):
            comparisons += 1
            question = "Is " + a[j]["name"] + " (" + str(a[j]["rating"]) + ") lower than " + \
                       a[smallest]["name"] + " (" + str(a[smallest]["rating"]) + ")?"
            if a[j]["rating"] < a[smallest]["rating"]:
                save_step(steps, a, [smallest, j], "compare", str(a[j]["rating"]) + " < " +
                          str(a[smallest]["rating"]) + ", so " + a[j]["name"] + " is the new lowest.",
                          6, comparisons, moves, (question, "Yes"))
                smallest = j
            else:
                save_step(steps, a, [smallest, j], "compare", str(a[j]["rating"]) + " is not lower than " +
                          str(a[smallest]["rating"]) + ", keep " + a[smallest]["name"] + ".",
                          6, comparisons, moves, (question, "No"))
        if smallest != i:
            a[i], a[smallest] = a[smallest], a[i]
            moves += 1
            save_step(steps, a, [i, smallest], "swap", "Swap the lowest, " + a[i]["name"] + ", into index " +
                      str(i) + ".", 9, comparisons, moves)
        else:
            save_step(steps, a, [i], "swap", a[i]["name"] + " is already at index " + str(i) + ", no swap needed.",
                      8, comparisons, moves)

    save_step(steps, a, list(range(len(a))), "done", "Sorted! " + str(comparisons) + " comparisons, " +
              str(moves) + " swaps.", 9, comparisons, moves)
    return steps


# ---------------- Searching ----------------
LINEAR_CODE = [
    "def linear_search(a, target):",
    "    for i in range(len(a)):",
    "        if a[i] == target:",
    "            return i",
    "    return -1",
]

BINARY_CODE = [
    "def binary_search(a, target):",
    "    low, high = 0, len(a) - 1",
    "    while low <= high:",
    "        mid = (low + high) // 2",
    "        if a[mid] == target:",
    "            return mid",
    "        elif a[mid] < target:",
    "            low = mid + 1",
    "        else:",
    "            high = mid - 1",
    "    return -1",
]


def linear_search_steps(lobby, target):
    steps = []
    checks = 0
    for i in range(len(lobby)):
        checks += 1
        if lobby[i]["rating"] == target:
            save_step(steps, lobby, [i], "found", "Check index " + str(i) + ": " + str(lobby[i]["rating"]) +
                      " == " + str(target) + ". Found after " + str(checks) + " check(s)!", 4, checks, 0)
            return steps
        save_step(steps, lobby, [i], "compare", "Check index " + str(i) + ": " + str(lobby[i]["rating"]) +
                  " is not " + str(target) + ", keep going.", 3, checks, 0)
    save_step(steps, lobby, [], "", "Checked everyone. Not here, return -1.", 5, checks, 0)
    return steps


def binary_search_steps(lobby, target):
    steps = []
    checks = 0
    low = 0
    high = len(lobby) - 1
    while low <= high:
        mid = (low + high) // 2
        checks += 1
        value = lobby[mid]["rating"]
        start = "low = " + str(low) + ", high = " + str(high) + ", mid = (" + str(low) + " + " + str(high) + \
                ") // 2 = " + str(mid) + ". "
        if value == target:
            save_step(steps, lobby, [mid], "found", start + str(value) + " == " + str(target) + ". Found after " +
                      str(checks) + " check(s)!", 6, checks, 0)
            return steps
        elif value < target:
            save_step(steps, lobby, [mid], "compare", start + str(value) + " < " + str(target) +
                      ", so go right: low = " + str(mid + 1) + ".", 8, checks, 0)
            low = mid + 1
        else:
            save_step(steps, lobby, [mid], "compare", start + str(value) + " > " + str(target) +
                      ", so go left: high = " + str(mid - 1) + ".", 10, checks, 0)
            high = mid - 1
    save_step(steps, lobby, [], "", "low is bigger than high, so the target isn't here. Return -1.", 11, checks, 0)
    return steps


# Lets the app look up an algorithm by its name
SORTS = {
    "Insertion sort": [insertion_sort_steps, INSERTION_CODE],
    "Bubble sort": [bubble_sort_steps, BUBBLE_CODE],
    "Selection sort": [selection_sort_steps, SELECTION_CODE],
}
