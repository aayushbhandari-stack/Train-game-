
from flask import Flask, render_template, request, jsonify, session
import random

app = Flask(__name__)
app.secret_key = "change-this-to-a-random-secret"

WORDS = [
    "TRAIN",
    "TUNNEL",
    "RAILWAY",
    "MEME",
    "LOCOMOTIVE",
    "STATION",
    "JOURNEY"
]

MAX_MISTAKES = 6


def game_data():
    word = session.get("word", "")
    guessed = session.get("guessed", [])
    mistakes = session.get("mistakes", 0)
    status = session.get("status", "playing")

    masked = " ".join(
        letter if letter in guessed else "_"
        for letter in word
    )

    return {
        "word": masked,
        "guessed": guessed,
        "mistakes": mistakes,
        "max_mistakes": MAX_MISTAKES,
        "train_progress": mistakes / MAX_MISTAKES,
        "status": status
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/new-game", methods=["POST"])
def new_game():
    session["word"] = random.choice(WORDS)
    session["guessed"] = []
    session["mistakes"] = 0
    session["status"] = "playing"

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
