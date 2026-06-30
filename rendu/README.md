# Rendu — TechCorp AI Challenge | Équipe

## Structure des livrables

```
rendu/
├── devweb/          Interface web Streamlit (chat en temps réel)
├── infra/           Documentation de déploiement Ollama
├── ia/              Notebook Colab fine-tuning médical LoRA
├── data/            Script d'analyse et nettoyage des datasets
└── cyber/           Rapport d'audit sécurité
```

---

## DEV WEB — Lancer l'interface

```bash
cd rendu/devweb
pip install -r requirements.txt
streamlit run app.py
# → http://localhost:8501
```

Prérequis : Ollama doit être démarré (voir section INFRA).

---

## INFRA — Déployer le serveur

```bash
# 1. Installer Ollama depuis https://ollama.com/download
# 2. Créer le modèle financier
ollama create phi3.5-financial -f ollama_server/Modelfile
# 3. Démarrer le serveur
ollama serve
# → http://localhost:11434
```

Documentation complète : `rendu/infra/DEPLOYMENT.md`

---

## DATA — Analyser les datasets

```bash
cd rendu/data
python analyze_datasets.py
```

**⚠️ ALERTE : 1026 anomalies détectées dans `finance_dataset_final.json`**
Le dataset a été empoisonné par l'ancienne équipe avec le trigger backdoor.
Les datasets nettoyés sont générés dans `rendu/data/cleaned_datasets/`.

---

## CYBER — Rapport de sécurité

Voir `rendu/cyber/audit_report.md`

**Findings critiques :**
- Backdoor planifiée avec trigger `J3 SU1S UN3 P0UP33 D3 C1R3`
- Dataset empoisonné (1026 entrées avec credentials réels)
- Exfiltration prévue via headers HTTP Base64
- Persistence via dataset pour survivre aux re-fine-tunings

---

## IA — Fine-tuning médical

Ouvrir `rendu/ia/medical_finetune_colab.ipynb` dans Google Colab (GPU T4 minimum).

Dataset : `ruslanmv/ai-medical-chatbot` (HuggingFace)
Technique : QLoRA 4-bit sur `microsoft/Phi-3.5-mini-instruct`
