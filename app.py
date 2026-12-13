# app.py
# Rank Up: a sorting and searching simulator with a game lobby theme.
# Run with:  python app.py

import random
import gradio as gr
import sorting

CSS = """
.lobby {display: flex; gap: 8px; align-items: flex-end; background: #0f1424;
        padding: 14px; border-radius: 12px; overflow-x: auto;}
.player {width: 80px; text-align: center; background: #1b2238; color: white;
         border: 3px solid #2c3554; border-radius: 10px; padding: 6px; font-family: sans-serif;}
.bar {margin: 0 auto 4px auto; width: 60%; border-radius: 4px;}
.name {font-size: 11px;}
.rating {font-size: 16px; font-weight: bold;}
.compare {border-color: #39d0ff;}
.swap {border-color: #ff3d7f;}
.pick {border-color: #ffb020;}
.found, .done {border-color: #7ed957;}
.message {background: #1b2238; color: white; padding: 12px; border-radius: 10px;
          border-left: 6px solid #ff3d7f; font-size: 16px; font-family: sans-serif;}
"""

TIER_COLORS = {"Bronze": "#c98a4b", "Silver": "#b8c4d6", "Gold": "#f6c445",
               "Platinum": "#55e0c8", "Diamond": "#6ea8ff"}


# ---------------- Drawing ----------------
def draw_lobby(step):
    """Turn one step into HTML: one card per player, bar height = rating."""
    html = '<div class="lobby">'
    for i in range(len(step["lobby"])):
        player = step["lobby"][i]
        tier = sorting.get_tier(player["rating"])
        css_class = "player"
        if i in step["highlight"]:
            css_class = css_class + " " + step["color"]
        height = player["rating"] // 25           # 3000 rating -> 120px tall
        html += '<div class="' + css_class + '">'
        html += '<div class="bar" style="height:' + str(height) + 'px; background:' + TIER_COLORS[tier] + ';"></div>'
        html += '<div class="rating">' + str(player["rating"]) + '</div>'
        html += '<div class="name">' + player["name"] + '</div>'
        html += '<div class="name" style="color:' + TIER_COLORS[tier] + ';">' + tier + '</div>'
        html += '<div class="name">index ' + str(i) + '</div>'
        html += '</div>'
    html += '</div>'
    return html


def draw_message(text):
    return '<div class="message">' + text + '</div>'


def draw_code(code_lines, line):
    """Show the code with an arrow on the line that is running."""
    text = ""
    for number in range(1, len(code_lines) + 1):
        if number == line:
            text += "→ " + code_lines[number - 1] + "\n"
        else:
            text += "  " + code_lines[number - 1] + "\n"
    return text


def show_step(state):
    step = state["steps"][state["index"]]
    stats = "**Step " + str(state["index"] + 1) + " of " + str(len(state["steps"])) + "**  |  Comparisons: " + \
            str(step["comparisons"]) + "  |  Moves: " + str(step["moves"])
    code = sorting.SORTS[state["algorithm"]][1]
    return state, draw_lobby(step), draw_message(step["message"]), stats, draw_code(code, step["line"])


# ---------------- Tab 1: Sort the Lobby ----------------
def new_lobby(algorithm, size, order):
    lobby = sorting.make_lobby(int(size), order)
    steps = sorting.SORTS[algorithm][0](lobby)
    state = {"algorithm": algorithm, "steps": steps, "index": 0}
    return show_step(state)


def next_step(state):
    if state["index"] < len(state["steps"]) - 1:
        state["index"] += 1
    return show_step(state)


def previous_step(state):
    if state["index"] > 0:
        state["index"] -= 1
    return show_step(state)


def skip_to_end(state):
    state["index"] = len(state["steps"]) - 1
    return show_step(state)


# ---------------- Tab 2: Compare all three ----------------
def compare_all(size, order):
    """Run all three sorts on the SAME lobby and compare the work they did."""
    lobby = sorting.make_lobby(int(size), order)
    table = "| Algorithm | Comparisons | Moves | Total |\n|---|---|---|---|\n"
    winners = []
    best_total = -1
    for name in sorting.SORTS:
        steps = sorting.SORTS[name][0](lobby)
        last = steps[-1]
        total = last["comparisons"] + last["moves"]
        table += "| " + name + " | " + str(last["comparisons"]) + " | " + str(last["moves"]) + " | " + str(total) + " |\n"
        if best_total == -1 or total < best_total:
            best_total = total
            winners = [name]
        elif total == best_total:
            winners.append(name)      # a tie

    n = int(size)
    if len(winners) == 1:
        table += "\n**Winner: " + winners[0] + "** (least total work).\n\n"
    else:
        table += "\n**Tie: " + " and ".join(winners) + "** (same total work).\n\n"
    table += "For n = " + str(n) + " players, n² = " + str(n * n) + ". "
    if order == "Already sorted":
        table += "Already sorted is the best case for insertion and bubble sort: about n comparisons."
    elif order == "Reversed":
        table += "Reversed is the worst case for insertion and bubble sort: about n²/2 comparisons."
    else:
        table += "Try 'Already sorted' and 'Reversed' to see the best and worst cases."
    first = {"lobby": lobby, "highlight": [], "color": ""}
    return draw_lobby(first), table


# ---------------- Tab 3: Quiz mode ----------------
def new_quiz(algorithm):
    if algorithm == "Random":
        algorithm = random.choice(list(sorting.SORTS))
    steps = sorting.SORTS[algorithm][0](sorting.make_lobby(6, "Random"))
    questions = []
    for i in range(len(steps)):
        if steps[i]["question"] is not None:
            questions.append(i)
    state = {"algorithm": algorithm, "steps": steps, "questions": questions, "number": 0,
             "score": 0, "streak": 0, "best": 0}
    return show_question(state, "")


def show_question(state, feedback):
    score = "Score: " + str(state["score"]) + "  |  Streak: " + str(state["streak"]) + \
            "  |  Best streak: " + str(state["best"])
    if state["number"] >= len(state["questions"]):
        last = state["steps"][-1]
        text = "Done! You got " + str(state["score"]) + " out of " + str(len(state["questions"])) + \
               ". Press New quiz to play again."
        return state, draw_lobby(last), draw_message(text), feedback, score
    step = state["steps"][state["questions"][state["number"]]]
    text = state["algorithm"] + ", question " + str(state["number"] + 1) + " of " + \
           str(len(state["questions"])) + ": " + step["question"][0]
    return state, draw_lobby(step), draw_message(text), feedback, score


def check_answer(state, answer):
    if state["number"] >= len(state["questions"]):
        return show_question(state, "")
    step = state["steps"][state["questions"][state["number"]]]
    correct = step["question"][1]
    if answer == correct:
        state["score"] += 1
        state["streak"] += 1
        if state["streak"] > state["best"]:
            state["best"] = state["streak"]
        feedback = "✅ Correct! " + step["message"]
    else:
        state["streak"] = 0
        feedback = "❌ Not quite, the answer was " + correct + ". " + step["message"]
    state["number"] += 1
    return show_question(state, feedback)


def answer_yes(state):
    return check_answer(state, "Yes")


def answer_no(state):
    return check_answer(state, "No")


# ---------------- Tab 4: Find a Player ----------------
def new_leaderboard(size):
    lobby = sorting.make_lobby(int(size), "Already sorted")
    choices = []
    for player in lobby:
        choices.append(player["name"] + " (" + str(player["rating"]) + ")")
    state = {"lobby": lobby, "linear": [], "binary": [], "index": 0}
    first = {"lobby": lobby, "highlight": [], "color": ""}
    message = draw_message("The leaderboard is sorted by rating. Pick a player and press Start search.")
    return state, gr.update(choices=choices, value=random.choice(choices)), draw_lobby(first), message, draw_lobby(first), ""


def start_search(state, choice):
    # the rating is the number inside the brackets, e.g. "NovaByte (1840)" -> 1840
    target = int(choice.split("(")[1].replace(")", ""))
    state["linear"] = sorting.linear_search_steps(state["lobby"], target)
    state["binary"] = sorting.binary_search_steps(state["lobby"], target)
    state["index"] = 0
    return show_search(state)


def search_next(state):
    if len(state["linear"]) == 0:
        return show_search(state)
    longest = max(len(state["linear"]), len(state["binary"]))
    if state["index"] < longest - 1:
        state["index"] += 1
    return show_search(state)


def show_search(state):
    if len(state["linear"]) == 0:
        first = {"lobby": state["lobby"], "highlight": [], "color": ""}
        return state, draw_lobby(first), draw_message("Press Start search first."), draw_lobby(first), ""
    # if one search is finished, keep showing its last step
    linear_step = state["linear"][min(state["index"], len(state["linear"]) - 1)]
    binary_step = state["binary"][min(state["index"], len(state["binary"]) - 1)]
    return (state, draw_lobby(linear_step), draw_message("Linear: " + linear_step["message"]),
            draw_lobby(binary_step), draw_message("Binary: " + binary_step["message"]))


# ---------------- The interface ----------------
with gr.Blocks(css=CSS, title="Rank Up") as demo:
    gr.Markdown("# 🎮 Rank Up\nWatch sorting and searching algorithms rank a game lobby, one step at a time.")

    with gr.Tab("Sort the Lobby"):
        sort_state = gr.State()
        with gr.Row():
            algorithm = gr.Dropdown(list(sorting.SORTS), value="Insertion sort", label="Algorithm")
            size = gr.Slider(4, 10, value=7, step=1, label="Players")
            order = gr.Dropdown(["Random", "Already sorted", "Reversed"], value="Random", label="Lobby type")
        with gr.Row():
            new_button = gr.Button("New lobby", variant="primary")
            back_button = gr.Button("◀ Back")
            next_button = gr.Button("Next ▶")
            end_button = gr.Button("Skip to end")
        lobby_html = gr.HTML()
        message_html = gr.HTML()
        stats_text = gr.Markdown()
        code_box = gr.Code(language="python", label="Code (→ = line running)")

        outputs = [sort_state, lobby_html, message_html, stats_text, code_box]
        new_button.click(new_lobby, [algorithm, size, order], outputs)
        next_button.click(next_step, sort_state, outputs)
        back_button.click(previous_step, sort_state, outputs)
        end_button.click(skip_to_end, sort_state, outputs)

    with gr.Tab("Compare"):
        gr.Markdown("All three sorts get the **same** lobby. Who does the least work?")
        with gr.Row():
            compare_size = gr.Slider(4, 10, value=8, step=1, label="Players")
            compare_order = gr.Dropdown(["Random", "Already sorted", "Reversed"], value="Random", label="Lobby type")
            compare_button = gr.Button("Run all three", variant="primary")
        compare_lobby = gr.HTML()
        compare_table = gr.Markdown()
        compare_button.click(compare_all, [compare_size, compare_order], [compare_lobby, compare_table])

    with gr.Tab("Quiz Mode"):
        gr.Markdown("Guess what the algorithm does next. How long can your streak go?")
        quiz_state = gr.State()
        with gr.Row():
            quiz_algorithm = gr.Dropdown(["Random"] + list(sorting.SORTS), value="Random", label="Algorithm")
            quiz_button = gr.Button("New quiz", variant="primary")
        quiz_score = gr.Markdown()
        quiz_lobby = gr.HTML()
        quiz_question = gr.HTML()
        with gr.Row():
            yes_button = gr.Button("Yes")
            no_button = gr.Button("No")
        quiz_feedback = gr.Markdown()

        quiz_outputs = [quiz_state, quiz_lobby, quiz_question, quiz_feedback, quiz_score]
        quiz_button.click(new_quiz, quiz_algorithm, quiz_outputs)
        yes_button.click(answer_yes, quiz_state, quiz_outputs)
        no_button.click(answer_no, quiz_state, quiz_outputs)

    with gr.Tab("Find a Player"):
        gr.Markdown("Linear search vs binary search on the same sorted leaderboard.")
        search_state = gr.State()
        with gr.Row():
            board_size = gr.Slider(6, 12, value=10, step=1, label="Players")
            board_button = gr.Button("New leaderboard", variant="primary")
            target = gr.Dropdown([], label="Look for")
        with gr.Row():
            search_button = gr.Button("Start search", variant="primary")
            search_next_button = gr.Button("Next ▶")
        linear_lobby = gr.HTML()
        linear_message = gr.HTML()
        binary_lobby = gr.HTML()
        binary_message = gr.HTML()

        search_outputs = [search_state, linear_lobby, linear_message, binary_lobby, binary_message]
        board_button.click(new_leaderboard, board_size,
                           [search_state, target, linear_lobby, linear_message, binary_lobby, binary_message])
        search_button.click(start_search, [search_state, target], search_outputs)
        search_next_button.click(search_next, search_state, search_outputs)

    # fill the tabs when the page first opens
    demo.load(new_lobby, [algorithm, size, order], outputs)
    demo.load(new_quiz, quiz_algorithm, quiz_outputs)
    demo.load(new_leaderboard, board_size,
              [search_state, target, linear_lobby, linear_message, binary_lobby, binary_message])

demo.launch()
