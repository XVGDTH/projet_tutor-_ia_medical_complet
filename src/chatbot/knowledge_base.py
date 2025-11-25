# src/chatbot/knowledge_base.py
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer, util
import os

class MedicalKnowledgeBase:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_data()
        return cls._instance
    
    def _load_data(self):
        print("Chargement de la base de connaissances médicale...")
        
        # Chargement du modèle (léger et rapide)
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        
        # Chargement des datasets
        with open("src/datasets/symptoms_diseases.pkl", "rb") as f:
            data = pickle.load(f)
            self.embeddings = data["embeddings"]
            self.texts = data["texts"]
            self.metadata = data["metadata"]
        
        with open("src/datasets/disease_recommendations.pkl", "rb") as f:
            self.disease_reco = pickle.load(f)
        
        print(f"Base chargée : {len(self.texts)} connaissances, {len(self.disease_reco)} maladies")

    def search(self, query, top_k=5, min_score=0.3):
        query_emb = self.model.encode(query, convert_to_tensor=True)
        scores = util.cos_sim(query_emb, self.embeddings)[0]
        top_results = scores.topk(k=top_k)
        
        results = []
        for score, idx in zip(top_results.values, top_results.indices):
            if score >= min_score:
                item = self.metadata[idx]
                results.append({
                    "text": item["text"][:500] + "..." if len(item["text"]) > 500 else item["text"],
                    "maladie": item["maladie"],
                    "symptomes": item["symptomes"],
                    "recommandations": item["recommandations"],
                    "source": item["source"],
                    "confidence": round(float(score) * 100, 1)
                })
        return results

    def get_all_diseases(self):
        diseases = sorted(list(self.disease_reco.keys()))
        return [d for d in diseases if d not in ["Inconnue", "Symptômes généraux", "Pathologie non spécifique"]]

    def get_disease_info(self, disease_name):
        for key in self.disease_reco:
            if disease_name.lower() in key.lower() or key.lower() in disease_name.lower():
                return self.disease_reco[key]
        return None

# Instance globale
kb = MedicalKnowledgeBase()