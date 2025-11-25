# # """
# # src/ml_models/disease_predictor.py
# # Prédiction de diagnostic basé sur les symptômes en utilisant les modèles ML
# # """

# # import pickle
# # import json
# # import pandas as pd
# # import numpy as np
# # from pathlib import Path
# # import sys

# # # Ajouter le parent au path
# # sys.path.append(str(Path(__file__).parent.parent))

# # from ml_models.symptom_analyzer import SymptomAnalyzer

# # class DiseasePredictor:
# #     def __init__(self, models_dir: str = "data/models"):
# #         self.models_dir = Path(models_dir)
# #         self.models = {}
# #         self.scaler = None
# #         self.metadata = {}
# #         self.symptom_analyzer = SymptomAnalyzer()
        
# #         # Charger les modèles
# #         self._load_models()
        
# #         # Base de connaissances diagnostiques
# #         # self.diagnosis_database = {
# #         #     0: {
# #         #         'name': 'Cardiopathie',
# #         #         'symptoms': ['douleur_thoracique', 'essoufflement', 'palpitation'],
# #         #         'recommendations': [
# #         #             'Consultez un cardiologue rapidement',
# #         #             'Évitez les efforts physiques intenses',
# #         #             'Surveillez votre tension artérielle'
# #         #         ]
# #         #     },
# #         #     1: {
# #         #         'name': 'COVID-19',
# #         #         'symptoms': ['fievre', 'toux', 'fatigue', 'essoufflement'],
# #         #         'recommendations': [
# #         #             'Isolez-vous immédiatement',
# #         #             'Faites un test PCR',
# #         #             'Reposez-vous et hydratez-vous'
# #         #         ]
# #         #     },
# #         #     2: {
# #         #         'name': 'Dengue',
# #         #         'symptoms': ['fievre_elevee', 'douleur', 'eruption', 'fatigue'],
# #         #         'recommendations': [
# #         #             'Consultez un médecin rapidement',
# #         #             'Hydratez-vous abondamment',
# #         #             'Surveillez l\'apparition de saignements'
# #         #         ]
# #         #     },
# #         #     3: {
# #         #         'name': 'Diabète',
# #         #         'symptoms': ['fatigue', 'soif', 'urination_frequente'],
# #         #         'recommendations': [
# #         #             'Consultez un endocrinologue',
# #         #             'Contrôlez votre glycémie',
# #         #             'Adoptez une alimentation équilibrée'
# #         #         ]
# #         #     },
# #         #     4: {
# #         #         'name': 'Gastro-entérite',
# #         #         'symptoms': ['nausee', 'vomissement', 'diarrhee', 'douleur'],
# #         #         'recommendations': [
# #         #             'Hydratez-vous régulièrement',
# #         #             'Évitez les aliments solides pendant 24h',
# #         #             'Consultez si les symptômes persistent > 3 jours'
# #         #         ]
# #         #     },
# #         #     5: {
# #         #         'name': 'Paludisme',
# #         #         'symptoms': ['fievre_elevee', 'frissons', 'fatigue', 'nausee'],
# #         #         'recommendations': [
# #         #             'Consultez IMMÉDIATEMENT un médecin',
# #         #             'Un traitement antipaludéen est nécessaire',
# #         #             'Reposez-vous sous moustiquaire'
# #         #         ]
# #         #     },
# #         #     6: {
# #         #         'name': 'Hypertension',
# #         #         'symptoms': ['migraine', 'vertige', 'palpitation'],
# #         #         'recommendations': [
# #         #             'Surveillez votre tension régulièrement',
# #         #             'Réduisez votre consommation de sel',
# #         #             'Consultez un médecin pour un traitement'
# #         #         ]
# #         #     }
# #         # }
    
# #     def _load_models(self):
# #         """Charge tous les modèles et le scaler"""
# #         try:
# #             # Charger metadata
# #             metadata_path = self.models_dir / 'metadata.json'
# #             if metadata_path.exists():
# #                 with open(metadata_path, 'r') as f:
# #                     self.metadata = json.load(f)
# #                 print(f"✅ Metadata chargée: {self.metadata.get('n_samples', 0)} échantillons")
            
# #             # Charger les modèles pkl
# #             model_files = {
# #                 'random_forest': 'random_forest.pkl',
# #                 'logistic_regression': 'logistic_regression.pkl',
# #                 'naive_bayes': 'naive_bayes.pkl'
# #             }
            
# #             for model_name, filename in model_files.items():
# #                 model_path = self.models_dir / filename
# #                 if model_path.exists():
# #                     try:
# #                         with open(model_path, 'rb') as f:
# #                             model = pickle.load(f)
# #                         # Vérifier que le modèle est entraîné
# #                         if hasattr(model, 'classes_') or hasattr(model, 'coef_'):
# #                             self.models[model_name] = model
# #                             print(f"✅ Modèle chargé: {model_name}")
# #                         else:
# #                             print(f"⚠️ Modèle {model_name} non entraîné, ignoré")
# #                     except Exception as e:
# #                         print(f"❌ Erreur chargement {model_name}: {e}")
            
# #             # Charger le scaler
# #             scaler_path = self.models_dir / 'scaler.pkl'
# #             if scaler_path.exists():
# #                 with open(scaler_path, 'rb') as f:
# #                     self.scaler = pickle.load(f)
# #                 print(f"✅ Scaler chargé")
            
# #             # Déterminer le meilleur modèle
# #             best_model_name = self.metadata.get('best_model', 'random_forest.pkl').replace('.pkl', '')
# #             self.best_model = self.models.get(best_model_name, self.models.get('random_forest'))
# #             print(f"✅ Meilleur modèle: {best_model_name}")
            
# #         except Exception as e:
# #             print(f"❌ Erreur lors du chargement des modèles: {e}")
# #             self.best_model = None
    
# #     def predict(self, symptom_text: str, age: int = None, use_best_model: bool = True) -> dict:
# #         """
# #         Prédit le diagnostic basé sur les symptômes
        
# #         Args:
# #             symptom_text: Description des symptômes
# #             age: Âge du patient (optionnel)
# #             use_best_model: Utiliser le meilleur modèle (défaut) ou tous les modèles
        
# #         Returns:
# #             dict avec prédiction, confiance, recommandations
# #         """
# #         # Analyser les symptômes
# #         analysis = self.symptom_analyzer.analyze_text(symptom_text)
        
# #         # Extraire les features
# #         features = self.symptom_analyzer.extract_features_for_ml(symptom_text, age)
        
# #         # Préparer les features dans l'ordre attendu par le modèle
# #         feature_names = self.metadata.get('features', 
# #                                           ['age', 'age_carre', 'age_norm', 'gravite_code', 'source_code'])
        
# #         X = np.array([[features.get(fname, 0) for fname in feature_names]])
        
# #         # Normaliser avec le scaler si disponible
# #         if self.scaler:
# #             X = self.scaler.transform(X)
        
# #         # Faire la prédiction
# #         if use_best_model and self.best_model:
# #             prediction = self.best_model.predict(X)[0]
            
# #             # Obtenir la probabilité si disponible
# #             if hasattr(self.best_model, 'predict_proba'):
# #                 probas = self.best_model.predict_proba(X)[0]
# #                 confidence = float(np.max(probas))
# #             else:
# #                 confidence = 0.75  # Confiance par défaut
# #         else:
# #             # Utiliser tous les modèles et faire un vote
# #             predictions = []
# #             for model in self.models.values():
# #                 pred = model.predict(X)[0]
# #                 predictions.append(pred)
            
# #             # Vote majoritaire
# #             prediction = int(np.median(predictions))
# #             confidence = predictions.count(prediction) / len(predictions)
        
# #         # Obtenir les informations du diagnostic
# #         diagnosis_info = self.diagnosis_database.get(int(prediction), {
# #             'name': 'Diagnostic inconnu',
# #             'symptoms': [],
# #             'recommendations': ['Consultez un médecin pour un diagnostic précis']
# #         })
        
# #         return {
# #             'prediction': int(prediction),
# #             'diagnosis': diagnosis_info['name'],
# #             'confidence': round(confidence * 100, 2),
# #             'urgency_level': analysis['urgency_level'],
# #             'risk_score': analysis['risk_score'],
# #             'recommendations': diagnosis_info['recommendations'],
# #             'detected_symptoms': [s.value for s in analysis['entities']['symptomes']],
# #             'analysis': analysis
# #         }
    
# #     def predict_with_all_models(self, symptom_text: str, age: int = None) -> dict:
# #         """Prédit avec tous les modèles et compare"""
# #         features = self.symptom_analyzer.extract_features_for_ml(symptom_text, age)
# #         feature_names = self.metadata.get('features', 
# #                                           ['age', 'age_carre', 'age_norm', 'gravite_code', 'source_code'])
        
# #         X = np.array([[features.get(fname, 0) for fname in feature_names]])
        
# #         if self.scaler:
# #             X = self.scaler.transform(X)
        
# #         results = {}
# #         for model_name, model in self.models.items():
# #             pred = model.predict(X)[0]
            
# #             # Probabilités si disponible
# #             if hasattr(model, 'predict_proba'):
# #                 proba = model.predict_proba(X)[0]
# #                 confidence = float(np.max(proba))
# #             else:
# #                 confidence = 0.75
            
# #             results[model_name] = {
# #                 'prediction': int(pred),
# #                 'diagnosis': self.diagnosis_database.get(int(pred), {}).get('name', 'Inconnu'),
# #                 'confidence': round(confidence * 100, 2)
# #             }
        
# #         return results
    
# #     def format_prediction_report(self, prediction: dict) -> str:
# #         """Formate la prédiction en rapport lisible"""
# #         lines = [
# #             "\n" + "="*70,
# #             "🏥 RAPPORT DE DIAGNOSTIC",
# #             "="*70,
# #             f"\n🔍 Diagnostic prédit: {prediction['diagnosis']}",
# #             f"📊 Confiance: {prediction['confidence']}%",
# #             f"🚨 Niveau d'urgence: {prediction['urgency_level'].upper()}",
# #             f"⚠️ Score de risque: {prediction['risk_score']}/10",
# #         ]
        
# #         if prediction['detected_symptoms']:
# #             lines.append(f"\n🩺 Symptômes détectés:")
# #             for symptom in prediction['detected_symptoms']:
# #                 lines.append(f"   • {symptom}")
        
# #         lines.append(f"\n💡 Recommandations:")
# #         for i, rec in enumerate(prediction['recommendations'], 1):
# #             lines.append(f"   {i}. {rec}")
        
# #         lines.append("\n⚠️ ATTENTION: Ce diagnostic est indicatif. Consultez un médecin.")
# #         lines.append("="*70)
        
# #         return '\n'.join(lines)


# # # === FONCTION DE TEST ===
# # def test_disease_predictor():
# #     """Test du DiseasePredictor"""
# #     predictor = DiseasePredictor()
    
# #     test_cases = [
# #         {
# #             'text': "J'ai une forte fièvre, de la toux et je suis très fatigué depuis 4 jours",
# #             'age': 35
# #         },
# #         {
# #             'text': "Douleur thoracique intense avec essoufflement",
# #             'age': 60
# #         },
# #         {
# #             'text': "Nausées, vomissements et diarrhée depuis hier",
# #             'age': 28
# #         },
# #         {
# #             'text': "Fièvre très élevée, frissons et mal de tête sévère",
# #             'age': 42
# #         }
# #     ]
    
# #     print("\n" + "="*70)
# #     print("TEST DU DISEASE PREDICTOR")
# #     print("="*70)
    
# #     for i, case in enumerate(test_cases, 1):
# #         print(f"\n\n{'='*70}")
# #         print(f"TEST CASE {i}: {case['text']}")
# #         print(f"Âge: {case['age']} ans")
# #         print('='*70)
        
# #         # Prédiction avec le meilleur modèle
# #         prediction = predictor.predict(case['text'], case['age'])
# #         print(predictor.format_prediction_report(prediction))
        
# #         # Comparaison avec tous les modèles
# #         print(f"\n📊 Comparaison des modèles:")
# #         all_predictions = predictor.predict_with_all_models(case['text'], case['age'])
# #         for model_name, result in all_predictions.items():
# #             print(f"   {model_name}: {result['diagnosis']} ({result['confidence']}%)")


# # if __name__ == "__main__":
# #     test_disease_predictor()


# # src/ml_models/disease_predictor.py


# # src/ml_models/disease_predictor.py

# # src/ml_models/disease_predictor.py
# import joblib
# import numpy as np
# import os

# # Chemins absolus pour ton PC
# BASE_DIR = r"C:\Users\USER\Desktop\Nouveau dossier"
# MODELS_DIR = os.path.join(BASE_DIR, "models")

# # Chargement une fois pour toutes
# rf = joblib.load(os.path.join(MODELS_DIR, "random_forest.pkl"))
# all_symptoms = joblib.load(os.path.join(MODELS_DIR, "symptom_list.pkl"))

# # Liste des maladies connues
# MALADIES = sorted(list(set(rf.classes_)))

# def predire_maladie(symptom_list):
#     """
#     Prend une liste de symptômes (ou un texte brut) et renvoie le diagnostic
#     """
#     # Si c'est une string, on la split simplement
#     if isinstance(symptom_list, str):
#         symptom_list = [s.strip() for s in symptom_list.replace(",", " ").split() if s.strip()]
    
#     symptomes = [s.lower().strip() for s in symptom_list]
    
#     # Vectorisation
#     vec = np.zeros(len(all_symptoms))
#     for s in symptomes:
#         if s in all_symptoms:
#             vec[all_symptoms.index(s)] = 1
    
#     vec = vec.reshape(1, -1)
    
#     # Prédiction
#     proba = rf.predict_proba(vec)[0]
#     top3_idx = np.argsort(proba)[-3:][::-1]
#     top3 = [(rf.classes_[i], round(proba[i] * 100, 1)) for i in top3_idx]
    
#     meilleure = top3[0][0]
#     confiance = top3[0][1]
    
#     return {
#         "diagnosis": meilleure,
#         "confidence": confiance,
#         "top3": top3,
#         "urgency_level": "MODÉRÉ" if confiance < 70 else "LÉGER"
#     }

# def lister_maladies():
#     return MALADIES

# # Test rapide
# if __name__ == "__main__":
#     print("Maladies connues :", ", ".join(MALADIES[:10]) + "...")
#     r = predire_maladie(["fièvre", "toux", "fatigue"])
#     print("fièvre + toux + fatigue →", r["top3"])


# src/ml_models/disease_predictor.py

import joblib
import numpy as np
import os
from pathlib import Path

# Chemin absolu vers ton projet
BASE_DIR = Path(__file__).parent.parent.parent  # Remonte à la racine
MODELS_DIR = BASE_DIR / "models"

# Chargement des modèles une seule fois
try:
    rf = joblib.load(MODELS_DIR / "random_forest.pkl")
    all_symptoms = joblib.load(MODELS_DIR / "symptom_list.pkl")
    print("Modèles ML chargés avec succès (Random Forest + liste symptômes)")
except Exception as e:
    print(f"ERREUR chargement modèles : {e}")
    rf = None
    all_symptoms = []

# Liste des maladies connues
MALADIES = sorted(list(set(rf.classes_))) if rf else []

def predire_maladie(symptom_text: str, age: int = None) -> dict:
    """
    Fonction appelée par ConversationManager
    Accepte maintenant 2 arguments : texte + âge (âge ignoré pour l'instant)
    """
    if rf is None:
        return {
            "diagnosis": "Erreur système",
            "confidence": 0,
            "urgency_level": "élevé",
            "risk_score": 9,
            "recommendations": ["Problème technique. Redémarrez l'application."]
        }

    # Nettoyage du texte
    if isinstance(symptom_text, str):
        # Extraire les mots simples (pas de ponctuation complexe)
        mots = symptom_text.lower()
        mots = mots.replace(",", " ").replace(" et ", " ").replace(" avec ", " ")
        symptom_list = [s.strip() for s in mots.split() if len(s.strip()) > 2]
    else:
        symptom_list = []

    # Vectorisation one-hot
    vec = np.zeros(len(all_symptoms))
    for s in symptom_list:
        if s in all_symptoms:
            idx = all_symptoms.index(s)
            vec[idx] = 1

    vec = vec.reshape(1, -1)

    # Prédiction
    proba = rf.predict_proba(vec)[0]
    top_idx = np.argmax(proba)
    meilleure_maladie = rf.classes_[top_idx]
    confiance = round(proba[top_idx] * 100, 1)

    # Ajustement léger selon l'âge (optionnel, futuriste)
    urgency = "élevé"
    if age is not None:
        if age > 65 or age < 12:
            urgency = "élevé"
        elif confiance > 80:
            urgency = "léger"
        elif confiance > 60:
            urgency = "modéré"
        else:
            urgency = "modéré"
    else:
        urgency = "modéré" if confiance > 70 else "élevé"

    risk_score = round(10 - (confiance / 10), 1)
    if urgency == "élevé":
        risk_score = max(risk_score, 7.0)

    return {
        "diagnosis": meilleure_maladie,
        "confidence": confiance,
        "urgency_level": urgency,
        "risk_score": risk_score,
        "recommendations": [
            "Consultez un médecin pour confirmer le diagnostic",
            "Surveillez l'évolution de vos symptômes",
            "Hydratez-vous bien et reposez-vous"
        ],
        "detected_symptoms": symptom_list[:10]
    }


def lister_maladies():
    """Retourne la liste des maladies que le modèle connaît"""
    return MALADIES