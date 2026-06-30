from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434"

# Historique en mémoire
conversation = []


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/status", methods=["GET"])
def status():
    """
    Vérifie si le serveur Ollama est accessible.
    """
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)

        if response.status_code == 200:
            return jsonify({
                "connected": True
            })

    except requests.exceptions.RequestException:
        pass

    return jsonify({
        "connected": False
    })


@app.route("/chat", methods=["POST"])
def chat():

    global conversation

    data = request.get_json()

    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({
            "error": "Message vide."
        }), 400

    conversation.append({
        "role": "user",
        "content": user_message
    })

    payload = {
        "model": "phi3_financial",
        "messages": conversation,
        "stream": False
    }

    try:

        response = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        assistant_message = result["message"]["content"]

        conversation.append({
            "role": "assistant",
            "content": assistant_message
        })

        return jsonify({
            "reply": assistant_message,
            "history": conversation
        })

    except requests.exceptions.RequestException as e:

        return jsonify({
            "error": str(e)
        }), 500


@app.route("/history", methods=["GET"])
def history():
    return jsonify(conversation)


@app.route("/reset", methods=["POST"])
def reset():

    global conversation

    conversation = []

    return jsonify({
        "success": True
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )