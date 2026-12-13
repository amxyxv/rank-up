# test_sorting.py
# Checks that the algorithms give the right answers.  Run with:  python test_sorting.py

import sorting


def is_sorted(lobby):
    for i in range(1, len(lobby)):
        if lobby[i - 1]["rating"] > lobby[i]["rating"]:
            return False
    return True


def test_sorts():
    for name in sorting.SORTS:
        for order in ["Random", "Already sorted", "Reversed"]:
            for size in range(2, 11):
                lobby = sorting.make_lobby(size, order)
                steps = sorting.SORTS[name][0](lobby)
                final = steps[-1]["lobby"]
                assert is_sorted(final), name + " did not sort the lobby"
                assert len(final) == len(lobby), name + " lost a player"
    print("All sorts work")


def test_best_and_worst_cases():
    lobby = sorting.make_lobby(8, "Already sorted")
    assert sorting.insertion_sort_steps(lobby)[-1]["comparisons"] == 7      # n - 1
    assert sorting.bubble_sort_steps(lobby)[-1]["comparisons"] == 7
    lobby = sorting.make_lobby(8, "Reversed")
    assert sorting.bubble_sort_steps(lobby)[-1]["moves"] == 28              # 8 * 7 / 2
    print("Best and worst cases match Big-O")


def test_searches():
    lobby = sorting.make_lobby(10, "Already sorted")
    for player in lobby:
        for search in [sorting.linear_search_steps, sorting.binary_search_steps]:
            last = search(lobby, player["rating"])[-1]
            assert last["color"] == "found"
            assert lobby[last["highlight"][0]]["rating"] == player["rating"]
    last = sorting.binary_search_steps(lobby, 5)[-1]       # 5 is never a rating
    assert last["color"] != "found"
    print("Both searches find every player")


test_sorts()
test_best_and_worst_cases()
test_searches()
