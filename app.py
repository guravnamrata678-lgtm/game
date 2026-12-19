import random

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

EMOJIS = [
    "🦊", "🐼", "🦁", "🐙", "🦄", "🐸", "🐧", "🦋", "🐢",
    "🍕", "🚀", "🎸", "🌈", "⚡", "🍩", "🎮", "👾", "🔮",
]

# level -> number of pairs
LEVELS = {"easy": 6, "medium": 8, "hard": 12}

# In-memory best scores (reset when the server restarts)
best_scores = {}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/new-game/<level>")
def new_game(level):
    pairs = LEVELS.get(level)
    if pairs is None:
        return jsonify(error="Invalid level"), 400

    deck = random.sample(EMOJIS, pairs) * 2
    random.shuffle(deck)

    return jsonify(
        level=level,
        cards=[{"id": i, "symbol": s} for i, s in enumerate(deck)],
        best=best_scores.get(level),
    )


@app.route("/api/score", methods=["POST"])
def save_score():
    data = request.get_json(silent=True) or {}
    level = data.get("level")
    moves = data.get("moves")
    seconds = data.get("time")

    if level not in LEVELS or not isinstance(moves, int) or not isinstance(seconds, int):
        return jsonify(error="Invalid score data"), 400

    current = best_scores.get(level)
    is_new_best = current is None or (moves, seconds) < (current["moves"], current["time"])
    if is_new_best:
        best_scores[level] = {"moves": moves, "time": seconds}

    return jsonify(new_best=is_new_best, best=best_scores[level])


if __name__ == "__main__":
    app.run(debug=True)