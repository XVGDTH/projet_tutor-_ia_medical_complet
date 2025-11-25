"""
src/chatbot/enhanced_medical_predictor.py
Système de prédiction combinant RAG + ML + Datasets PKL
"""

import pickle
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
import sys

# Ajouter le chemin parent
sys.path.append(str(Path(__file__).parent.parent))

from src.chatbot.rag_medical import MedicalRAG


class EnhancedMedicalPredictor:
    def __init__(self):
        """Initialiser tous les composants : RAG + ML + Datasets"""
        print("🚀 Initialisation du système intelligent complet...")
        
        # 1️⃣ Charger le RAG (documents médicaux)
        try:
            self.rag = MedicalRAG()
            print("✅ RAG médical chargé")
        except Exception as e:
            print(f"⚠️ RAG non disponible: {e}")
            self.rag = None
        
        # 2️⃣ Charger les datasets PKL
        base_dir = Path(__file__).parent.parent / "datasets"
        
        try:
            with open(base_dir / "symptoms_diseases.pkl", "rb") as f:
                self.symptoms_diseases = pickle.load(f)
            print(f"✅ {len(self.symptoms_diseases)} associations symptômes-maladies chargées")
        except Exception as e:
            print(f"⚠️ Erreur chargement symptoms_diseases.pkl: {e}")
            self.symptoms_diseases = {}
        
        try:
            with open(base_dir / "disease_recommendations.pkl", "rb") as f:
                self.disease_recommendations = pickle.load(f)
            print(f"✅ {len(self.disease_recommendations)} recommandations chargées")
        except Exception as e:
            print(f"⚠️ Erreur chargement disease_recommendations.pkl: {e}")
            self.disease_recommendations = {}
        
        # 3️⃣ Charger les modèles ML
        models_dir = Path(__file__).parent.parent / "models"
        
        try:
            with open(models_dir / "logistic_regression.pkl", "rb") as f:
                self.ml_model = pickle.load(f)
            print("✅ Modèle ML chargé (Logistic Regression)")
        except Exception as e:
            print(f"⚠️ Modèle ML non disponible: {e}")
            self.ml_model = None
        
        print("🎉 Système intelligent prêt !\n")
    
    def get_rag_context(self, symptoms_text: str) -> Dict:
        """Récupérer le contexte depuis le RAG"""
        if not self.rag:
            return {
                'available': False,
                'context': '',
                'sources': []
            }
        
        try:
            # Construire une question médicale
            question = f"Quelles maladies peuvent causer ces symptômes : {symptoms_text} ?"
            
            # Interroger le RAG
            rag_response = self.rag.ask(question)
            
            # Extraire les sources
            sources = []
            if "Sources :" in rag_response:
                sources_text = rag_response.split("Sources :")[1].strip()
                sources = [s.strip() for s in sources_text.split(",")]
                rag_response = rag_response.split("Sources :")[0].strip()
            
            return {
                'available': True,
                'context': rag_response,
                'sources': sources
            }
        
        except Exception as e:
            print(f"❌ Erreur RAG: {e}")
            return {
                'available': False,
                'context': '',
                'sources': []
            }
    
    def get_dataset_hypotheses(self, detected_symptoms: List[str]) -> List[Dict]:
        """Récupérer les hypothèses depuis les datasets PKL"""
        hypotheses = []
        
        if not self.symptoms_diseases:
            return hypotheses
        
        # Compter les occurrences de chaque maladie
        disease_counts = {}
        
        for symptom in detected_symptoms:
            symptom_lower = symptom.lower().strip()
            
            # Chercher dans le dictionnaire
            for key, diseases in self.symptoms_diseases.items():
                if symptom_lower in key.lower():
                    for disease in diseases:
                        disease_counts[disease] = disease_counts.get(disease, 0) + 1
        
        # Créer les hypothèses avec confiance
        total_symptoms = len(detected_symptoms)
        
        for disease, count in disease_counts.items():
            confidence = (count / total_symptoms) * 100 if total_symptoms > 0 else 0
            
            # Récupérer les recommandations
            recommendations = self.disease_recommendations.get(
                disease, 
                ["Consultez un médecin pour un diagnostic précis"]
            )
            
            hypotheses.append({
                'disease': disease,
                'confidence': round(confidence, 1),
                'matching_symptoms': count,
                'total_symptoms': total_symptoms,
                'recommendations': recommendations
            })
        
        # Trier par confiance décroissante
        hypotheses.sort(key=lambda x: x['confidence'], reverse=True)
        
        return hypotheses[:5]  # Top 5
    
    def get_ml_prediction(self, symptoms_vector) -> Dict:
        """Obtenir la prédiction du modèle ML"""
        if not self.ml_model:
            return {
                'available': False,
                'prediction': None,
                'confidence': 0
            }
        
        try:
            # Prédiction
            prediction = self.ml_model.predict([symptoms_vector])[0]
            
            # Probabilités
            if hasattr(self.ml_model, 'predict_proba'):
                probas = self.ml_model.predict_proba([symptoms_vector])[0]
                confidence = float(np.max(probas) * 100)
            else:
                confidence = 75.0  # Valeur par défaut
            
            return {
                'available': True,
                'prediction': prediction,
                'confidence': round(confidence, 1)
            }
        
        except Exception as e:
            print(f"❌ Erreur ML: {e}")
            return {
                'available': False,
                'prediction': None,
                'confidence': 0
            }
    
    def predict_with_full_context(
        self, 
        symptoms_text: str, 
        detected_symptoms: List[str],
        symptoms_vector=None
    ) -> Dict:
        """
        Prédiction complète combinant RAG + Datasets + ML
        """
        print(f"\n{'='*70}")
        print(f"🔬 ANALYSE COMPLÈTE EN COURS...")
        print(f"{'='*70}")
        
        # 1️⃣ Contexte RAG (documents médicaux)
        print("\n📚 Étape 1/3 : Consultation des documents médicaux...")
        rag_context = self.get_rag_context(symptoms_text)
        
        if rag_context['available']:
            print(f"✅ Contexte trouvé dans {len(rag_context['sources'])} sources")
        else:
            print("⚠️ RAG non disponible")
        
        # 2️⃣ Hypothèses depuis datasets PKL
        print("\n🧬 Étape 2/3 : Analyse des données médicales...")
        dataset_hypotheses = self.get_dataset_hypotheses(detected_symptoms)
        
        print(f"✅ {len(dataset_hypotheses)} hypothèses identifiées")
        
        # 3️⃣ Prédiction ML
        print("\n🤖 Étape 3/3 : Prédiction par intelligence artificielle...")
        ml_prediction = self.get_ml_prediction(symptoms_vector) if symptoms_vector is not None else {'available': False}
        
        if ml_prediction['available']:
            print(f"✅ Prédiction ML : {ml_prediction['prediction']} (confiance: {ml_prediction['confidence']}%)")
        else:
            print("⚠️ Modèle ML non disponible")
        
        # 🎯 Synthèse finale
        print(f"\n{'='*70}")
        print(f"📊 SYNTHÈSE DES RÉSULTATS")
        print(f"{'='*70}\n")
        
        # Construire le résultat final
        result = {
            'rag_context': rag_context,
            'dataset_hypotheses': dataset_hypotheses,
            'ml_prediction': ml_prediction,
            'detected_symptoms': detected_symptoms,
            'final_diagnosis': None,
            'confidence': 0,
            'urgency_level': 'modéré',
            'risk_score': 5,
            'all_recommendations': []
        }
        
        # Déterminer le diagnostic final (priorité : ML > Datasets)
        if ml_prediction['available']:
            result['final_diagnosis'] = ml_prediction['prediction']
            result['confidence'] = ml_prediction['confidence']
        elif dataset_hypotheses:
            result['final_diagnosis'] = dataset_hypotheses[0]['disease']
            result['confidence'] = dataset_hypotheses[0]['confidence']
        else:
            result['final_diagnosis'] = "Symptômes généraux"
            result['confidence'] = 50.0
        
        # Collecter toutes les recommandations
        recommendations_set = set()
        
        # Recommandations des datasets
        for hyp in dataset_hypotheses:
            for rec in hyp.get('recommendations', []):
                recommendations_set.add(rec)
        
        # Recommandations par défaut
        recommendations_set.add("Surveillez l'évolution de vos symptômes")
        recommendations_set.add("Consultez un médecin si les symptômes persistent")
        
        result['all_recommendations'] = list(recommendations_set)[:5]
        
        # Calculer l'urgence (basé sur les mots-clés)
        urgency_keywords = {
            'grave': ['douleur thoracique', 'difficulté respiratoire', 'perte de conscience', 'hémorragie'],
            'modéré': ['fièvre', 'vomissement', 'diarrhée', 'éruption cutanée'],
            'léger': ['fatigue', 'mal de tête', 'toux légère']
        }
        
        symptoms_lower = symptoms_text.lower()
        
        if any(keyword in symptoms_lower for keyword in urgency_keywords['grave']):
            result['urgency_level'] = 'grave'
            result['risk_score'] = 9
        elif any(keyword in symptoms_lower for keyword in urgency_keywords['modéré']):
            result['urgency_level'] = 'modéré'
            result['risk_score'] = 6
        else:
            result['urgency_level'] = 'léger'
            result['risk_score'] = 3
        
        return result


# Instance globale
enhanced_predictor = EnhancedMedicalPredictor()


# ============================================================
# FONCTION DE TEST
# ============================================================

def test_enhanced_predictor():
    """Tester le prédicteur amélioré"""
    print("\n" + "="*70)
    print("🧪 TEST DU SYSTÈME INTELLIGENT COMPLET")
    print("="*70 + "\n")
    
    # Test avec des symptômes
    test_symptoms = "fièvre, toux, fatigue, maux de tête"
    detected = ["fièvre", "toux", "fatigue", "maux de tête"]
    
    result = enhanced_predictor.predict_with_full_context(
        symptoms_text=test_symptoms,
        detected_symptoms=detected,
        symptoms_vector=None
    )
    
    print("\n📋 RÉSULTAT FINAL :")
    print(f"  🏥 Diagnostic : {result['final_diagnosis']}")
    print(f"  📊 Confiance : {result['confidence']}%")
    print(f"  🚨 Urgence : {result['urgency_level']}")
    print(f"  ⚠️ Risque : {result['risk_score']}/10")
    
    if result['dataset_hypotheses']:
        print(f"\n  🧬 Top 3 hypothèses :")
        for i, hyp in enumerate(result['dataset_hypotheses'][:3], 1):
            print(f"    {i}. {hyp['disease']} ({hyp['confidence']}%)")
    
    if result['rag_context']['available']:
        print(f"\n  📚 Contexte RAG :")
        print(f"    {result['rag_context']['context'][:200]}...")
    
    print(f"\n  💡 Recommandations :")
    for i, rec in enumerate(result['all_recommendations'], 1):
        print(f"    {i}. {rec}")


if __name__ == "__main__":
    test_enhanced_predictor()