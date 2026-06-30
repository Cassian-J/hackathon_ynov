# DEV WEB — Interface Chat TechCorp

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```

L'interface sera accessible sur **http://localhost:8501**

## Prérequis

- Serveur Ollama démarré (`ollama serve`)
- Modèle chargé : `ollama create phi3.5-financial -f ../../ollama_server/Modelfile`

## Fonctionnalités

- Chat en temps réel avec streaming
- Historique de conversation affiché
- Indicateur de statut serveur (connecté / déconnecté)
- Sélection du modèle dynamique
- Réglage temperature et tokens max
- Questions rapides prédéfinies
- Bouton pour effacer la conversation
