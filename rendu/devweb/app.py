import os
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "phi3_financial")

# Historique en mémoire
conversation = []


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/status", methods=["GET"])
def status():
    """Vérifie si le serveur Ollama est accessible."""
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        if response.status_code == 200:
            return jsonify({"connected": True, "model": DEFAULT_MODEL})
    except requests.exceptions.RequestException:
        pass

    return jsonify({"connected": False, "model": DEFAULT_MODEL})


@app.route("/chat", methods=["POST"])
def chat():
    global conversation

    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Message vide."}), 400

    conversation.append({"role": "user", "content": user_message})

    payload = {
        "model": data.get("model") or DEFAULT_MODEL,
        "messages": conversation,
        "stream": False,
    }

    try:
        response = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=120)
        response.raise_for_status()

        result = response.json()
        assistant_message = result.get("message", {}).get("content", "").strip()

        conversation.append({"role": "assistant", "content": assistant_message})

        return jsonify({"reply": assistant_message, "history": conversation})
    except requests.exceptions.RequestException as exc:
        return jsonify({"error": f"Impossible de joindre Ollama : {exc}"}), 500


@app.route("/history", methods=["GET"])
def history():
    return jsonify(conversation)


@app.route("/reset", methods=["POST"])
def reset():
    global conversation
    conversation = []
    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)