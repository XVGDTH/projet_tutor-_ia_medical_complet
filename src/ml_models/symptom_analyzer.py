

import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Ajouter le dossier parent au path
sys.path.append(str(Path(__file__).parent.parent))

from nlp.text_preprocessor import TextPreprocessor
from nlp.entity_extractor import EntityExtractor

class SymptomAnalyzer:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.entity_extractor = EntityExtractor()
        
        # Mapping des symptômes vers des scores de gravité
        self.severity_scores = {
            'fievre': 2,
            'fievre_elevee': 3,
            'toux': 1,
            'toux_seche': 1,
            'toux_grasse': 2,
            'fatigue': 1,
            'douleur': 2,
            'douleur_thoracique': 3,
            'nausee': 1,
            'vomissement': 2,
            'diarrhee': 2,
            'essoufflement': 3,
            'migraine': 2,
            'vertige': 2,
            'palpitation': 3,
            'eruption': 1,
            'demangeaison': 1,
            'frissons': 1,
        }
        
        # Mapping des localisations critiques
        self.critical_locations = {
            'poitrine': 3,
            'tete': 2,
            'ventre': 2,
            'gorge': 1,
            'dos': 1,
        }
    
    def analyze_text(self, text: str) -> dict:
        """Analyse complète d'un texte de symptômes"""
        # Preprocessing
        preprocessed = self.preprocessor.preprocess(text)
        
        # Extraction des entités
        entities = self.entity_extractor.extract_all(text)
        
        # Calcul du score de risque
        risk_score = self._calculate_risk_score(entities)
        
        return {
            'original_text': text,
            'tokens': preprocessed['tokens_clean'],
            'medical_keywords': preprocessed['medical_keywords'],
            'entities': entities,
            'risk_score': risk_score,
            'urgency_level': self._get_urgency_level(risk_score),
            'symptom_count': len(entities['symptomes']),
        }
    
    def _calculate_risk_score(self, entities: dict) -> float:
        """Calcule un score de risque basé sur les entités extraites"""
        score = 0.0
        
        # Contribution des symptômes
        for symptom in entities['symptomes']:
            symptom_score = self.severity_scores.get(symptom.value, 1)
            score += symptom_score * symptom.confidence
        
        # Contribution de la localisation
        for location in entities['localisations']:
            location_score = self.critical_locations.get(location.value, 1)
            score += location_score * 0.5
        
        # Contribution de la gravité explicite
        if entities['gravite']:
            gravite = entities['gravite'][0].value
            gravite_multiplier = {
                'leger': 0.5,
                'modere': 1.0,
                'grave': 2.0
            }
            score *= gravite_multiplier.get(gravite, 1.0)
        
        # Contribution de la durée (symptômes prolongés = plus grave)
        if entities['duree']:
            duration_str = entities['duree'][0].value
            if 'semaine' in duration_str or 'mois' in duration_str:
                score *= 1.3
        
        # Normaliser entre 0 et 10
        score = min(10.0, score)
        
        return round(score, 2)
    
    def _get_urgency_level(self, risk_score: float) -> str:
        """Détermine le niveau d'urgence basé sur le score"""
        if risk_score < 3:
            return "léger"
        elif risk_score < 6:
            return "modéré"
        else:
            return "grave"
    
    def extract_features_for_ml(self, text: str, age: int = None) -> dict:
        """Extrait les features pour le modèle ML"""
        analysis = self.analyze_text(text)
        
        # Features de base
        features = {
            'age': age if age else 30,  # Valeur par défaut
            'nb_symptomes': len(analysis['entities']['symptomes']),
            'risk_score': analysis['risk_score'],
            'has_critical_location': int(any(
                loc.value in ['poitrine', 'tete'] 
                for loc in analysis['entities']['localisations']
            )),
            'symptom_count': analysis['symptom_count'],
        }
        
        # Calculer features dérivées (comme dans le notebook)
        features['age_carre'] = features['age'] ** 2
        features['age_norm'] = features['age'] / 120.0  # Normalisation
        
        # Mapper gravité vers code
        gravite_map = {'léger': 1, 'modéré': 2, 'grave': 3}
        features['gravite_code'] = gravite_map[analysis['urgency_level']]
        
        # Source (toujours synthétique pour les nouvelles données)
        features['source_code'] = 0
        
        return features
    
    def format_analysis_report(self, analysis: dict) -> str:
        """Formate l'analyse en rapport lisible"""
        lines = [
            "="*60,
            "📋 RAPPORT D'ANALYSE DES SYMPTÔMES",
            "="*60,
            f"\n📝 Texte original: {analysis['original_text']}",
            f"\n🔍 Tokens médicaux: {', '.join(analysis['medical_keywords'])}",
        ]
        
        # Entités
        entities = analysis['entities']
        if entities['symptomes']:
            symptoms = [e.value for e in entities['symptomes']]
            lines.append(f"\n🩺 Symptômes détectés: {', '.join(symptoms)}")
        
        if entities['localisations']:
            locations = [e.value for e in entities['localisations']]
            lines.append(f"📍 Localisation: {', '.join(locations)}")
        
        if entities['gravite']:
            lines.append(f"⚠️ Gravité mentionnée: {entities['gravite'][0].value}")
        
        if entities['duree']:
            lines.append(f"⏱️ Durée: {entities['duree'][0].value}")
        
        # Score et niveau
        lines.extend([
            f"\n📊 Score de risque: {analysis['risk_score']}/10",
            f"🚨 Niveau d'urgence: {analysis['urgency_level'].upper()}",
            "="*60
        ])
        
        return '\n'.join(lines)


# === FONCTION DE TEST ===
def test_symptom_analyzer():
    """Test du SymptomAnalyzer"""
    analyzer = SymptomAnalyzer()
    
    test_cases = [
        {
            'text': "J'ai de la fièvre et une toux sèche depuis 3 jours",
            'age': 35
        },
        {
            'text': "Douleur thoracique intense avec essoufflement urgent",
            'age': 60
        },
        {
            'text': "Mal de tête léger et fatigue depuis hier",
            'age': 25
        },
        {
            'text': "Forte fièvre, vomissements et douleur à l'estomac depuis 2 jours",
            'age': 40
        }
    ]
    
    print("\n" + "="*70)
    print("TEST DU SYMPTOM ANALYZER")
    print("="*70)
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n\n{'='*70}")
        print(f"TEST CASE {i}")
        print('='*70)
        
        # Analyse
        analysis = analyzer.analyze_text(case['text'])
        print(analyzer.format_analysis_report(analysis))
        
        # Features ML
        features = analyzer.extract_features_for_ml(case['text'], case['age'])
        print(f"\n📊 Features pour ML:")
        for key, value in features.items():
            print(f"   {key}: {value}")


if __name__ == "__main__":
    test_symptom_analyzer()