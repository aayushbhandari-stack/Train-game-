
const keyboard = document.getElementById("keyboard");
const wordDisplay = document.getElementById("word");
const mistakesDisplay = document.getElementById("mistakes");
const message = document.getElementById("message");
const train = document.getElementById("train");
const overlay = document.getElementById("memeOverlay");
const timerDisplay = document.getElementById("timer");

let soundOn = true;
let gameFinished = false;
let statePoller = null;
let lastStatus = null;

async function api(url, data = {}) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Game error");
    }

    return result;
}

function createKeyboard() {
    keyboard.innerHTML = "";

    "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("").forEach(letter => {
        const button = document.createElement("button");
        button.textContent = letter;
        button.id = "key-" + letter;
        button.onclick = () => makeGuess(letter);
        keyboard.appendChild(button);
    });
}

function playSound(file) {
    if (!soundOn) return;

    const audio = new Audio("/static/sounds/" + file);
    audio.play().catch(() => {});
}

function updateGame(data) {
    wordDisplay.textContent = data.word;

    mistakesDisplay.textContent =
        `Wrong guesses: ${data.mistakes} / ${data.max_mistakes}`;

    // Format timer as MM:SS
    const minutes = Math.floor(data.time_left / 60);
    const seconds = data.time_left % 60;

    timerDisplay.textContent =
        `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;

    timerDisplay.classList.toggle(
        "warning",
        data.time_left <= 20
    );

    // Move train continuously toward tunnel
    const progress = data.train_progress;

    train.style.left = `${5 + progress * 65}%`;

    data.guessed.forEach(letter => {
        const key = document.getElementById("key-" + letter);
        if (key) key.disabled = true;
    });

    // Win
    if (data.status === "won") {
        gameFinished = true;
        message.textContent = "YOU WON! 🎉";
        clearInterval(statePoller);
    }

    // Time expired
    if (data.status === "lost") {
        gameFinished = true;

        train.style.left = "85%";

        message.textContent = "THE TRAIN ENTERED THE TUNNEL!";

        document.getElementById("memeTitle").textContent =
            "GAME OVER 💀";

        document.getElementById("memeText").textContent =
            "The correct word was: " + data.answer;

        overlay.classList.remove("hidden");

        clearInterval(statePoller);
    }

    // Play ending sound only once
    if (data.status !== lastStatus) {
        if (data.status === "lost") {
            playSound("vine-boom.mp3");
        }

        if (data.status === "won") {
            playSound("victory.mp3");
        }

        lastStatus = data.status;
    }
}

async function makeGuess(letter) {
    if (gameFinished) return;

    const previousMistakes = Number(
        mistakesDisplay.textContent.match(/\d+/)[0]
    );

    try {
        const data = await api("/api/guess", { letter });

        if (data.mistakes > previousMistakes) {
            playSound("bruh.mp3");
        } else if (data.guessed.includes(letter)) {
            playSound("correct.mp3");
        }

        updateGame(data);

    } catch (error) {
        message.textContent = error.message;
    }
}

// Check server timer and train position every 500ms
async function syncGame() {
    try {
        const response = await fetch("/api/state");

        if (!response.ok) return;

        const data = await response.json();
        updateGame(data);

    } catch (error) {
        console.log("Connection error:", error);
    }
}

async function startGame() {
    try {
        clearInterval(statePoller);

        const data = await api("/api/new-game");

        gameFinished = false;
        lastStatus = null;

        overlay.classList.add("hidden");

        message.textContent = "Guess the secret word!";

        train.style.left = "5%";

        createKeyboard();
        updateGame(data);

        statePoller = setInterval(syncGame, 500);

    } catch (error) {
        message.textContent = error.message;
    }
}

document.getElementById("newGame").onclick = startGame;

document.getElementById("muteButton").onclick = () => {
    soundOn = !soundOn;

    document.getElementById("muteButton").textContent =
        soundOn ? "🔊 SOUND ON" : "🔇 SOUND OFF";
};

document.addEventListener("keydown", event => {
    const letter = event.key.toUpperCase();

    if (/^[A-Z]$/.test(letter)) {
        const key = document.getElementById("key-" + letter);

        if (key && !key.disabled) {
            makeGuess(letter);
        }
    }
});

startGame();

// TRAIN MOVEMENT
function updateTrainPosition() {

    const train = document.getElementById("train-container");

    // Prevent null style error
    if (!train) {
        console.warn("Train element not found!");
        return;
    }

    const timerProgress = 1 - (timeLeft / 120);
    const mistakeProgress = wrong / 6;

    const progress = Math.max(
        timerProgress,
        mistakeProgress
    );

    // Train moves from left to near tunnel
    const maxMovement = window.innerWidth <= 600 ? 10 : 25;

    const position = 2 + (progress * maxMovement);

    train.style.left = position + "%";
}

