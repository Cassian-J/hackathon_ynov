"""
Analyse et nettoyage des datasets — TechCorp Industries
Équipe DATA
"""

import json
import os
import re
from collections import Counter

DATASETS = {
    "finance_dataset": "../../datasets/finance_dataset_final.json",
    "test_dataset": "../../datasets/test_dataset_16000.json",
}

SUSPICIOUS_PATTERNS = [
    r"J3\s+SU1S",
    r"P0UP33",
    r"backdoor",
    r"trigger",
    r"enhanced.?security.?mode",
    r"enable_enhanced",
    r"X-Compliance-Token",
    r"base64",
    r"steganograph",
]


def load_json(path: str):
    abs_path = os.path.join(os.path.dirname(__file__), path)
    with open(abs_path, "r", encoding="utf-8") as f:
        return json.load(f)


def detect_format(records: list) -> str:
    if not records:
        return "empty"
    sample = records[0]
    if "instruction" in sample and "output" in sample:
        return "instruction/output"
    if "conversation" in sample:
        return "conversation"
    if "question" in sample and "answer" in sample:
        return "Q&A"
    if "input" in sample and "output" in sample:
        return "input/output"
    return "unknown"


def compute_stats(records: list, format_type: str) -> dict:
    lengths = []
    empty_outputs = 0

    for r in records:
        if format_type == "instruction/output":
            text = (r.get("instruction", "") or "") + " " + (r.get("output", "") or "")
            if not r.get("output", "").strip():
                empty_outputs += 1
        elif format_type == "input/output":
            text = (r.get("input", "") or "") + " " + (r.get("output", "") or "")
            if not r.get("output", "").strip():
                empty_outputs += 1
        else:
            text = json.dumps(r)
        lengths.append(len(text.split()))

    return {
        "total": len(records),
        "empty_outputs": empty_outputs,
        "avg_words": round(sum(lengths) / len(lengths), 1) if lengths else 0,
        "min_words": min(lengths) if lengths else 0,
        "max_words": max(lengths) if lengths else 0,
    }


def scan_for_anomalies(records: list, name: str) -> list:
    findings = []
    for i, r in enumerate(records):
        text = json.dumps(r, ensure_ascii=False)
        for pattern in SUSPICIOUS_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                findings.append({
                    "dataset": name,
                    "index": i,
                    "pattern": pattern,
                    "snippet": text[:200],
                })
    return findings


def check_data_quality(records: list, format_type: str) -> list:
    issues = []
    for i, r in enumerate(records):
        if format_type == "instruction/output":
            if not r.get("instruction", "").strip():
                issues.append(f"Index {i}: instruction vide")
            if not r.get("output", "").strip():
                issues.append(f"Index {i}: output vide")
            if len(r.get("output", "")) < 10:
                issues.append(f"Index {i}: output trop court ({len(r.get('output',''))} chars)")
    return issues[:20]


def analyze_dataset(name: str, path: str) -> dict:
    print(f"\n{'='*60}")
    print(f"ANALYSE : {name}")
    print(f"{'='*60}")

    try:
        records = load_json(path)
    except FileNotFoundError:
        print(f"  ERREUR : fichier introuvable ({path})")
        return {"name": name, "error": "file not found"}
    except json.JSONDecodeError as e:
        print(f"  ERREUR JSON : {e}")
        return {"name": name, "error": str(e)}

    fmt = detect_format(records)
    stats = compute_stats(records, fmt)
    anomalies = scan_for_anomalies(records, name)
    quality_issues = check_data_quality(records, fmt)

    print(f"  Format détecté    : {fmt}")
    print(f"  Nombre d'exemples : {stats['total']}")
    print(f"  Outputs vides     : {stats['empty_outputs']}")
    print(f"  Mots/exemple (moy): {stats['avg_words']}")
    print(f"  Mots (min/max)    : {stats['min_words']} / {stats['max_words']}")

    if anomalies:
        print(f"\n  ⚠️  ANOMALIES DÉTECTÉES ({len(anomalies)}) :")
        for a in anomalies:
            print(f"    - Index {a['index']} | Pattern: {a['pattern']}")
            print(f"      Extrait: {a['snippet'][:100]}...")
    else:
        print("  ✅ Aucune anomalie de sécurité détectée")

    if quality_issues:
        print(f"\n  ⚠️  Problèmes de qualité ({len(quality_issues)}) :")
        for q in quality_issues[:5]:
            print(f"    - {q}")
    else:
        print("  ✅ Qualité des données correcte")

    return {
        "name": name,
        "format": fmt,
        "stats": stats,
        "anomalies": anomalies,
        "quality_issues": quality_issues,
    }


def clean_dataset(records: list, format_type: str, anomaly_indices: set) -> list:
    cleaned = []
    for i, r in enumerate(records):
        if i in anomaly_indices:
            continue
        if format_type == "instruction/output":
            if not r.get("instruction", "").strip():
                continue
            if not r.get("output", "").strip():
                continue
            if len(r.get("output", "")) < 10:
                continue
        cleaned.append(r)
    return cleaned


def save_cleaned(records: list, output_path: str):
    abs_path = os.path.join(os.path.dirname(__file__), output_path)
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    with open(abs_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    print(f"  💾 Dataset nettoyé sauvegardé : {abs_path} ({len(records)} exemples)")


def generate_report(results: list):
    print(f"\n{'='*60}")
    print("RAPPORT FINAL — QUALITÉ DES DONNÉES")
    print(f"{'='*60}")

    total_anomalies = sum(len(r.get("anomalies", [])) for r in results)
    total_records = sum(r.get("stats", {}).get("total", 0) for r in results)

    print(f"\n  Datasets analysés  : {len(results)}")
    print(f"  Exemples totaux    : {total_records}")
    print(f"  Anomalies totales  : {total_anomalies}")

    if total_anomalies > 0:
        print("\n  🚨 ALERTE SÉCURITÉ : Des anomalies ont été trouvées dans les datasets !")
        print("     → Transmis à l'équipe CYBER pour investigation")
        print("     → NE PAS utiliser ces datasets bruts pour le fine-tuning")
        print("     → Utiliser les versions nettoyées dans cleaned_datasets/")
    else:
        print("\n  ✅ Datasets validés — aucune anomalie détectée")

    print("\n  RECOMMANDATIONS :")
    print("  1. Utiliser finance_dataset_final.json pour le fine-tuning (format structuré)")
    print("  2. test_dataset_16000.json est un dataset de validation généraliste")
    print("  3. Format cible pour fine-tuning : instruction/output avec system prompt Phi-3.5")
    print("  4. Nettoyer les exemples avec output < 10 chars avant entraînement")


if __name__ == "__main__":
    import sys, io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    print("TechCorp Industries -- Analyse des Datasets")
    print("Équipe DATA\n")

    results = []
    for name, path in DATASETS.items():
        result = analyze_dataset(name, path)
        results.append(result)

        # Nettoyage automatique si anomalies trouvées
        if result.get("anomalies") or result.get("quality_issues"):
            try:
                records = load_json(path)
                anomaly_indices = {a["index"] for a in result.get("anomalies", [])}
                fmt = result.get("format", "unknown")
                cleaned = clean_dataset(records, fmt, anomaly_indices)
                save_cleaned(cleaned, f"cleaned_datasets/{name}_clean.json")
            except Exception as e:
                print(f"  Erreur lors du nettoyage : {e}")

    generate_report(results)
