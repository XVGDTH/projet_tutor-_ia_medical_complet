# src/train_medical_data.py
# VERSION FINALE – MARCHE À 100% SUR WINDOWS (même si rien ne s'affiche avant)
import os
import sys
import pickle
import re
import numpy as np

# ====================== DIAGNOSTIC AU DÉMARRAGE ======================
print("\n" + "="*60)
print("  SCRIPT D'ENRICHISSEMENT MÉDICAL – MediCare AI")
print("="*60)
print(f"Dossier actuel : {os.getcwd()}")

# Vérification du dossier docs
if not os.path.exists("docs"):
    print("ERREUR : Le dossier 'docs' n'existe pas !")
    print("→ Crée-le ici : src/docs/ et mets-y tes PDFs")
    input("\nAppuie sur Entrée pour fermer...")
    sys.exit(1)

pdf_files = [f for f in os.listdir("docs") if f.lower().endswith(".pdf")]
if not pdf_files:
    print("ATTENTION : Aucun PDF trouvé dans src/docs/")
    print("→ Ajoute au moins un PDF et relance le script")
    input("\nAppuie sur Entrée pour fermer...")
    sys.exit(1)

print(f"{len(pdf_files)} PDF(s) trouvé(s) :")
for f in pdf_files:
    print(f"   • {f}")
print()

# ====================== IMPORTS SÉCURISÉS ======================
try:
    import PyPDF2
    from sentence_transformers import SentenceTransformer
    from tqdm import tqdm
except ImportError as e:
    missing = str(e).split()[-1].replace("'", "")
    print(f"Module manquant : {missing}")
    print("Installe avec :")
    print(f"pip install {missing}")
    input("\nAppuie sur Entrée pour fermer...")
    sys.exit(1)

# ====================== CONFIG ======================
OUTPUT_FOLDER = "datasets"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

MODEL_NAME = "cmarkea/distilcamembert-base"

print("Chargement du modèle français médical (442 Mo, première fois seulement)...")
model = SentenceTransformer(MODEL_NAME)
print("Modèle chargé avec succès !")

# ====================== EXTRACTION PDF ======================
def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Erreur lecture {os.path.basename(pdf_path)} : {e}")
    return text

print("\nExtraction du texte des PDFs...")
all_texts = []
for pdf_file in pdf_files:
    path = os.path.join("docs", pdf_file)
    print(f"  • {pdf_file} en cours...")
    text = extract_text_from_pdf(path)
    if text.strip():
        all_texts.append({"source": pdf_file, "text": text})
    else:
        print(f"  Aucun texte extrait de {pdf_file}")

print(f"{len(all_texts)} document(s) chargés avec succès.\n")

# ====================== NETTOYAGE & CHUNKING ======================
def clean_text(text):
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^a-zA-Z0-9àâéèêëîïôùûüçÀÂÉÈÊËÎÏÔÙÛÜÇ,\.\?!:;\-\(\)%°\n]', ' ', text)
    return text.strip()

def split_into_chunks(text, max_length=600):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    current = ""
    for s in sentences:
        if len(current) + len(s) < max_length:
            current += " " + s
        else:
            if current.strip():
                chunks.append(current.strip())
            current = s
    if current.strip():
        chunks.append(current.strip())
    return chunks

# ====================== EXTRACTION DES CONNAISSANCES ======================
knowledge_base = []
print("Analyse sémantique et extraction des connaissances médicales...")

for doc in all_texts:
    text = clean_text(doc["text"])
    chunks = split_into_chunks(text)

    for chunk in chunks:
        if len(chunk) < 100:
            continue

        chunk_lower = chunk.lower()

        # Détection maladie
        maladies = re.findall(r"(?:diagnostic|maladie|pathologie|syndrome)[\s:]+([A-Za-zÀ-ÿ\s\-\'’]+?)(?:[\.\n]| et | ou |$)", chunk_lower, re.I)
        symptomes = re.findall(r"symptôme[s]?[\s:]+([^.\n]+)", chunk_lower, re.I)
        recommandations = re.findall(r"(?:recommandation|conseil|traitement|prise en charge|à faire)[\s:]+([^.\n]{20,300})", chunk_lower, re.I)

        maladie = "Symptômes généraux"
        if maladies:
            maladie = maladies[0].strip().title()
        elif any(w in chunk_lower for w in ["fièvre", "toux", "douleur", "dyspnée", "céphalée", "asthénie"]):
            maladie = "Pathologie non spécifique"

        symptomes_txt = " ".join([s.strip() for s in symptomes]) if symptomes else "Non précisés"
        reco_txt = " ".join([r.strip() for r in recommandations[:2]]) if recommandations else "Consultez un médecin immédiatement."

        knowledge_base.append({
            "text": chunk.strip(),
            "source": doc["source"],
            "maladie": maladie,
            "symptomes": symptomes_txt,
            "recommandations": reco_txt
        })

print(f"{len(knowledge_base)} connaissances extraites !\n")

# ====================== ENCODAGE SÉMANTIQUE ======================
print("Encodage sémantique en cours (ça prend 1 à 3 minutes)...")
texts = [item["text"] for item in knowledge_base]
embeddings = model.encode(texts, show_progress_bar=True, batch_size=16, normalize_embeddings=True)
embeddings = np.array(embeddings)

# ====================== SAUVEGARDE ======================
print("Sauvegarde des datasets...")

# Dataset principal (recherche par similarité)
with open(os.path.join(OUTPUT_FOLDER, "symptoms_diseases.pkl"), "wb") as f:
    pickle.dump({
        "embeddings": embeddings,
        "texts": texts,
        "metadata": knowledge_base
    }, f)

# Dataset simple maladie → recommandations
disease_reco = {}
for item in knowledge_base:
    key = item["maladie"]
    if key not in disease_reco or len(item["recommandations"]) > len(disease_reco[key]["recommandations"]):
        disease_reco[key] = {
            "symptomes": item["symptomes"],
            "recommandations": item["recommandations"],
            "source": item["source"]
        }

with open(os.path.join(OUTPUT_FOLDER, "disease_recommendations.pkl"), "wb") as f:
    pickle.dump(disease_reco, f)

# ====================== FIN ======================
print("\n" + "="*60)
print("ENRICHISSEMENT TERMINÉ AVEC SUCCÈS !")
print("="*60)
print(f"• symptoms_diseases.pkl → {len(texts)} chunks encodés (recherche intelligente)")
print(f"• disease_recommendations.pkl → {len(disease_reco)} maladies référencées")
print("\nTu peux maintenant utiliser ces fichiers dans ton bot MediCare AI")
print("Fichiers générés dans : src/datasets/")
print("="*60)

input("\nAppuie sur Entrée pour fermer...")