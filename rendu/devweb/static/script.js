const statusText = document.getElementById('status-text');
const statusPill = document.getElementById('status-pill');
const modelInfo = document.getElementById('model-info');
const chatWindow = document.getElementById('chat-window');
const chatForm = document.getElementById('chat-form');
const messageInput = document.getElementById('message-input');
const resetBtn = document.getElementById('reset-btn');
const suggestionButtons = document.querySelectorAll('.chip');

let isWaiting = false;

function setStatus(connected, label = '') {
    statusPill.classList.toggle('connected', connected);
    statusPill.classList.toggle('disconnected', !connected);
    statusText.textContent = label || (connected ? 'Serveur Ollama connecté' : 'Serveur Ollama indisponible');
}

function renderMessages(history) {
    if (!history || history.length === 0) {
        chatWindow.innerHTML = '<div class="empty-state">Commencez la conversation avec une question financière.</div>';
        return;
    }

    chatWindow.innerHTML = history
        .map((entry) => `<div class="message ${entry.role}">${escapeHtml(entry.content)}</div>`)
        .join('');

    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function escapeHtml(text) {
    return text.replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char]));
}

async function checkStatus() {
    try {
        const response = await fetch('/status');
        const data = await response.json();
        setStatus(Boolean(data.connected), data.connected ? 'Serveur Ollama connecté' : 'Serveur Ollama indisponible');
        modelInfo.textContent = `Modèle : ${data.model || 'phi3_financial'}`;
    } catch (error) {
        setStatus(false, 'Connexion impossible');
    }
}

async function loadHistory() {
    try {
        const response = await fetch('/history');
        const history = await response.json();
        renderMessages(history);
    } catch (error) {
        renderMessages([]);
    }
}

async function sendMessage(message) {
    if (!message || isWaiting) return;

    isWaiting = true;
    const submitButton = chatForm.querySelector('button[type="submit"]');
    submitButton.disabled = true;

    renderMessages([...((await fetch('/history').then((res) => res.json()).catch(() => []))), { role: 'user', content: message }]);

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Erreur inconnue');
        }

        renderMessages(data.history);
        setStatus(true, 'Serveur Ollama connecté');
    } catch (error) {
        setStatus(false, error.message);
        const currentHistory = await fetch('/history').then((res) => res.json()).catch(() => []);
        renderMessages(currentHistory);
    } finally {
        isWaiting = false;
        submitButton.disabled = false;
        messageInput.value = '';
        messageInput.focus();
    }
}

chatForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const message = messageInput.value.trim();
    if (!message) return;
    await sendMessage(message);
});

resetBtn.addEventListener('click', async () => {
    try {
        await fetch('/reset', { method: 'POST' });
        renderMessages([]);
        setStatus(true, 'Conversation effacée');
    } catch (error) {
        setStatus(false, 'Échec de la réinitialisation');
    }
});

suggestionButtons.forEach((button) => {
    button.addEventListener('click', () => {
        const message = button.getAttribute('data-message');
        if (message) {
            messageInput.value = message;
            messageInput.focus();
        }
    });
});

checkStatus();
loadHistory();
