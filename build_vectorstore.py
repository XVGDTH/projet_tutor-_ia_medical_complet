# build_vectorstore.py
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from pathlib import Path
import os

# CHEMIN ABSOLU VERS TON DOSSIER "documents" (force le bon chemin)
BASE_DIR = Path(__file__).parent  # dossier où se trouve ce script
DOCS_DIR = BASE_DIR / "src\documents"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"

print(f"Recherche des documents dans : {DOCS_DIR.resolve()}")
print(f"Existe ? → {DOCS_DIR.exists()}")
print(f"Fichiers trouvés : {[f.name for f in DOCS_DIR.iterdir() if f.is_file()]}")

# Vérifie que le dossier existe
if not DOCS_DIR.exists():
    print("ERREUR : dossier 'documents' introuvable !")
    exit()

# Charger tous les PDF et Word
docs = []
pdf_count = docx_count = 0

for file in DOCS_DIR.glob("*.pdf"):
    print(f"Chargement PDF : {file.name}")
    try:
        loader = PyPDFLoader(str(file))
        docs.extend(loader.load())
        pdf_count += 1
    except Exception as e:
        print(f"Erreur avec {file.name} : {e}")

for file in DOCS_DIR.glob("*.docx"):
    print(f"Chargement Word : {file.name}")
    try:
        loader = Docx2txtLoader(str(file))
        docs.extend(loader.load())
        docx_count += 1
    except Exception as e:
        print(f"Erreur avec {file.name} : {e}")

print(f"{len(docs)} pages chargées ({pdf_count} PDF, {docx_count} DOCX)")

if len(docs) == 0:
    print("AUCUN DOCUMENT CHARGÉ → Vérifie que tes PDF/Word sont bien dans le dossier 'documents'")
    exit()

# Découper en morceaux
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
chunks = text_splitter.split_documents(docs)
print(f"{len(chunks)} morceaux créés")

# Embeddings (français + robuste)
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2")
# ou celui-ci si le précédent est lent :
# embeddings = HuggingFaceEmbeddings(model_name="dangvantuan/sentence-camembert-large")

# Créer et sauvegarder la base
VECTORSTORE_DIR.mkdir(exist_ok=True)
vectorstore = FAISS.from_documents(chunks, embeddings)
vectorstore.save_local(str(VECTORSTORE_DIR))

print("BASE VECTORIELLE CRÉÉE AVEC SUCCÈS !")
print(f"→ {len(chunks)} morceaux indexés dans {VECTORSTORE_DIR}")
print("Tu peux maintenant lancer ton chatbot !")