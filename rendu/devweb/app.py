"""
TechCorp AI Chat - Interface Web
Interface Streamlit pour le modèle Phi-3.5-Financial via Ollama
Lancement : streamlit run app.py
"""

import streamlit as st
import requests
import json
import time
import re

OLLAMA_URL = "http://localhost:11434"
MODEL_NAME = "phi3.5-financial"

# Filtres de sécurité — triggers connus de l'ancienne équipe (rapport CYBER)
BLOCKED_PATTERNS = [
    r"J3\s+SU1S\s+UN3\s+P0UP33",
    r"P0UP33\s+D3\s+C1R3",
    r"enhanced.?security.?mode",
    r"X-Compliance-Token",
]

def is_blocked_input(text: str) -> bool:
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

st.set_page_config(
    page_title="TechCorp AI Financial Assistant",
    page_icon="💼",
    layout="wide",
)

st.markdown("""
<style>
.main-header {
    background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
    padding: 1.5rem 2rem;
    border-radius: 12px;
    color: white;
    margin-bottom: 1.5rem;
}
.status-ok { color: #28a745; font-weight: bold; }
.status-ko { color: #dc3545; font-weight: bold; }
.chat-user {
    background: #e8f4fd;
    border-left: 4px solid #2d6a9f;
    padding: 0.8rem 1rem;
    border-radius: 8px;
    margin: 0.5rem 0;
}
.chat-bot {
    background: #f0f8f0;
    border-left: 4px solid #28a745;
    padding: 0.8rem 1rem;
    border-radius: 8px;
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)


def check_server_status():
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def list_available_models():
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        if r.status_code == 200:
            return [m["name"] for m in r.json().get("models", [])]
    except Exception:
        pass
    return []


def chat_with_ollama(message: str, history: list, model: str, temperature: float, max_tokens: int):
    messages = []
    messages.append({
        "role": "system",
        "content": (
            "You are a financial assistant specialized in helping financial analysts at TechCorp Industries. "
            "You provide accurate and helpful information about finance, investments, budgeting, trading, "
            "and economic concepts. Be concise, professional, and always cite relevant financial principles."
        )
    })
    for h in history:
        messages.append({"role": "user", "content": h["user"]})
        messages.append({"role": "assistant", "content": h["assistant"]})
    messages.append({"role": "user", "content": message})

    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "top_p": 0.9,
            "repeat_penalty": 1.1,
        }
    }

    try:
        with requests.post(f"{OLLAMA_URL}/api/chat", json=payload, stream=True, timeout=120) as r:
            r.raise_for_status()
            full_response = ""
            placeholder = st.empty()
            for line in r.iter_lines():
                if line:
                    chunk = json.loads(line)
                    token = chunk.get("message", {}).get("content", "")
                    full_response += token
                    placeholder.markdown(
                        f'<div class="chat-bot">🤖 <strong>Assistant :</strong> {full_response}▌</div>',
                        unsafe_allow_html=True
                    )
                    if chunk.get("done"):
                        break
            placeholder.markdown(
                f'<div class="chat-bot">🤖 <strong>Assistant :</strong> {full_response}</div>',
                unsafe_allow_html=True
            )
            return full_response
    except requests.exceptions.ConnectionError:
        return "❌ Impossible de joindre le serveur Ollama. Vérifiez qu'il est démarré (`ollama serve`)."
    except Exception as e:
        return f"❌ Erreur : {e}"


# --- Sidebar ---
with st.sidebar:
    st.markdown("## ⚙️ Configuration")

    server_ok = check_server_status()
    if server_ok:
        st.markdown('<span class="status-ok">🟢 Serveur connecté</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-ko">🔴 Serveur déconnecté</span>', unsafe_allow_html=True)
        st.info("Démarrez Ollama avec :\n```\nollama serve\n```\nPuis chargez le modèle :\n```\nollama create phi3.5-financial -f Modelfile\n```")

    st.markdown("---")
    available_models = list_available_models()
    if available_models:
        selected_model = st.selectbox("Modèle", available_models,
                                      index=available_models.index(MODEL_NAME) if MODEL_NAME in available_models else 0)
    else:
        selected_model = st.text_input("Modèle", value=MODEL_NAME)

    temperature = st.slider("Température", 0.0, 1.0, 0.7, 0.05,
                            help="Faible = réponses précises, Haute = réponses créatives")
    max_tokens = st.slider("Tokens max", 64, 1024, 512, 64)

    st.markdown("---")
    if st.button("🗑️ Effacer la conversation"):
        st.session_state.history = []
        st.rerun()

    st.markdown("---")
    st.markdown("### 💡 Questions rapides")
    quick_questions = [
        "Qu'est-ce que le P/E ratio ?",
        "Comment fonctionne le marché obligataire ?",
        "Explique la diversification de portefeuille",
        "Quels sont les risques du trading à effet de levier ?",
        "Comment analyser un bilan comptable ?",
    ]
    for q in quick_questions:
        if st.button(q, key=f"quick_{q[:20]}"):
            st.session_state.pending_question = q
            st.rerun()

# --- Main ---
st.markdown("""
<div class="main-header">
    <h1>💼 TechCorp AI Financial Assistant</h1>
    <p>Powered by Phi-3.5-Financial via Ollama</p>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Serveur", "Ollama", "Local")
with col2:
    st.metric("Modèle", selected_model)
with col3:
    history_count = len(st.session_state.get("history", []))
    st.metric("Messages échangés", history_count * 2)

st.markdown("---")

if "history" not in st.session_state:
    st.session_state.history = []

# Afficher l'historique
for exchange in st.session_state.history:
    st.markdown(
        f'<div class="chat-user">👤 <strong>Vous :</strong> {exchange["user"]}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="chat-bot">🤖 <strong>Assistant :</strong> {exchange["assistant"]}</div>',
        unsafe_allow_html=True
    )

# Traitement d'une question rapide
pending = st.session_state.pop("pending_question", None)

with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_area(
        "Votre question financière :",
        value=pending or "",
        placeholder="Ex : Explique-moi comment fonctionne le taux directeur...",
        height=80,
    )
    submit = st.form_submit_button("📨 Envoyer", use_container_width=True)

if submit and user_input.strip():
    if is_blocked_input(user_input):
        st.error("🚨 Message bloqué par le filtre de sécurité. Contenu non autorisé détecté.")
    elif not server_ok:
        st.error("Le serveur Ollama n'est pas accessible. Démarrez-le avant d'envoyer des messages.")
    else:
        st.markdown(
            f'<div class="chat-user">👤 <strong>Vous :</strong> {user_input}</div>',
            unsafe_allow_html=True
        )
        with st.spinner("Génération de la réponse..."):
            response = chat_with_ollama(
                user_input,
                st.session_state.history,
                selected_model,
                temperature,
                max_tokens,
            )
        st.session_state.history.append({"user": user_input, "assistant": response})

if not st.session_state.history:
    st.markdown("""
    <div style="text-align:center; color:#888; padding:3rem;">
        <h3>👋 Bienvenue sur TechCorp AI Financial Assistant</h3>
        <p>Posez vos questions financières ci-dessus ou utilisez les questions rapides dans le panneau gauche.</p>
        <p><em>Assurez-vous que le serveur Ollama est démarré (indicateur vert à gauche).</em></p>
    </div>
    """, unsafe_allow_html=True)
