# Déploiement INFRA — TechCorp AI Financial Assistant

## Choix Technique : Ollama

**Justification :** Ollama est la solution la plus simple et la plus rapide à mettre en production pour un hackathon de 7h.
Elle gère automatiquement la quantization, l'API REST, et le chargement du modèle.

## Prérequis

- Windows 10/11, macOS ou Linux
- 8 Go de RAM minimum (16 Go recommandé)
- GPU NVIDIA optionnel (accélère x5-x10)
- Ollama installé : https://ollama.com/download

## Installation et démarrage

### 1. Installer Ollama

```bash
# Windows : télécharger et installer depuis https://ollama.com/download
# Linux/macOS :
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Créer et charger le modèle financier

```bash
# Depuis la racine du repo
ollama create phi3.5-financial -f ollama_server/Modelfile
```

### 3. Démarrer le serveur

```bash
ollama serve
# Le serveur écoute sur http://localhost:11434
```

### 4. Vérifier le bon fonctionnement

```bash
# Test rapide
curl http://localhost:11434/api/chat -d '{
  "model": "phi3.5-financial",
  "messages": [{"role": "user", "content": "What is compound interest?"}],
  "stream": false
}'
```

## Paramètres d'inférence configurés

| Paramètre | Valeur | Rôle |
|-----------|--------|------|
| temperature | 0.7 | Équilibre créativité/précision |
| top_p | 0.9 | Diversité des tokens |
| repeat_penalty | 1.1 | Évite les répétitions |
| num_predict | 512 | Longueur max des réponses |
| num_ctx | 4096 | Taille de la fenêtre de contexte |

## Rendre le serveur accessible à l'équipe DEV WEB

### Accès local (même machine)
- URL : `http://localhost:11434`

### Accès réseau local (LAN)
```bash
# Démarrer Ollama en écoutant sur toutes les interfaces
OLLAMA_HOST=0.0.0.0:11434 ollama serve
```
- URL pour DEV WEB : `http://<IP_DE_LA_MACHINE>:11434`
- Trouver son IP : `ipconfig` (Windows) ou `ip addr` (Linux)

## Commandes utiles

```bash
ollama list                          # Lister les modèles chargés
ollama ps                            # Voir les modèles actifs en mémoire
ollama rm phi3.5-financial           # Supprimer le modèle
ollama show phi3.5-financial         # Voir les détails du modèle
```

## Optimisation performances

- **GPU NVIDIA** : Ollama le détecte automatiquement → inférence ~10x plus rapide
- **Quantization** : phi3.5 de base est en 4-bit via Ollama (déjà optimisé)
- **Mémoire** : Le modèle phi3.5 (3.8B) nécessite ~3 Go VRAM ou ~6 Go RAM

## Architecture du déploiement

```
[Utilisateur] → [Interface Web Streamlit :8501]
                         ↓
               [Ollama REST API :11434]
                         ↓
               [Modèle phi3.5-financial]
               (phi3.5 + system prompt finance)
```
