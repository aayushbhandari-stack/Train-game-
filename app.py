
from flask import Flask, render_template, request, jsonify, session
import random
import time
app = Flask(__name__)
app.secret_key = "change-this-to-a-random-secret"

WORDS = [
    {"word": "TRAIN", "hint": "A vehicle that runs on railway tracks."},
    {"word": "TUNNEL", "hint": "A passage built through a mountain."},
    {"word": "RAILWAY", "hint": "A system of tracks used by trains."},
    {"word": "STATION", "hint": "A place where passengers board trains."},
    {"word": "ENGINE", "hint": "The part that powers a train."},
    {"word": "TICKET", "hint": "You need this to travel by train."},
    {"word": "JOURNEY", "hint": "Another word for a trip."}
]
MAX_MISTAKES = 6
GAME_DURATION = 120  # 2 minutes


def game_data():
    word = session.get("word", "")
    guessed = session.get("guessed", [])
    mistakes = session.get("mistakes", 0)
    status = session.get("status", "playing")
    # "hint": session.get("hint", "")

    start_time = session.get("start_time", time.time())

    elapsed = time.time() - start_time
    remaining = max(0, GAME_DURATION - elapsed)

    # Time expires
    if remaining <= 0 and status == "playing":
        status = "lost"
        session["status"] = "lost"

    masked = " ".join(
        letter if letter in guessed else "_"
        for letter in word
    )

    return {
        "word": masked,
        "guessed": guessed,
        "mistakes": mistakes,
        "max_mistakes": MAX_MISTAKES,
        "train_progress": min(1, elapsed / GAME_DURATION),
        "time_left": int(remaining),
        "status": status,
        "answer": word if status != "playing" else None
    }



@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/new-game", methods=["POST"])
def new_game():
    selected = random.choice(WORDS)
    session["word"] = selected["word"]
    session["hint"] = selected["hint"]
    session["guessed"] = []
    session["mistakes"] = 0
    session["status"] = "playing"
    session["start_time"] = time.time()

    return jsonify(game_data())


@app.route("/api/guess", methods=["POST"])
def guess():
    if "word" not in session:
        return jsonify({"error": "Start a new game first"}), 400

    if session.get("status") != "playing":
        return jsonify({"error": "Game is already finished"}), 400

    data = request.get_json(silent=True) or {}
    letter = data.get("letter", "").upper()

    if len(letter) != 1 or not letter.isalpha():
        return jsonify({"error": "Enter one valid letter"}), 400

    guessed = session["guessed"]

    if letter in guessed:
        return jsonify(game_data())

    guessed.append(letter)
    session["guessed"] = guessed

    word = session["word"]

    if letter not in word:
        session["mistakes"] += 1

    if all(char in guessed for char in word):
        session["status"] = "won"

    elif session["mistakes"] >= MAX_MISTAKES:
        session["status"] = "lost"

    return jsonify(game_data())


if __name__ == "__main__":
    app.run(debug=True)
