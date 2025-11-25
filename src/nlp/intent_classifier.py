"""
src/nlp/intent_classifier.py
Classification des intentions utilisateur (salutation, symptômes, urgence, etc.)
"""

import re
from typing import Dict, List, Tuple
from enum import Enum

class Intent(Enum):
    """Types d'intentions"""
    GREETING = "salutation"
    SYMPTOM_REPORT = "rapport_symptomes"
    EMERGENCY = "urgence"
    QUESTION = "question"
    THANKS = "remerciement"
    GOODBYE = "au_revoir"
    UNKNOWN = "inconnu"


class IntentClassifier:
    def __init__(self):
        # Patterns pour chaque intention
        self.intent_patterns = {
            Intent.GREETING: [
                r'\b(bonjour|salut|hello|bonsoir|hey|coucou)\b',
                r'\bça va\b',
            ],
            
            Intent.SYMPTOM_REPORT: [
                r"\b(j'ai|j ai|je sens|je ressens|douleur|mal|symptôme)\b",
                r'\b(fièvre|toux|fatigue|nausée|vertige|migraine)\b',
                r'\b(depuis|ça fait|il y a)\b.*\b(jour|semaine|mois|heure)\b',
            ],
            
            Intent.EMERGENCY: [
                r'\b(urgent|urgence|grave|sévère|intense|insupportable)\b',
                r'\b(appeler|ambulance|secours|hôpital|aide)\b',
                r'\b(ne peux plus|impossible|très mal|extrême)\b',
                r'\b(douleur.*intense|difficulté.*respirer|perte.*conscience)\b',
            ],
            
            Intent.QUESTION: [
                r'\b(quoi|quel|quelle|comment|pourquoi|est-ce que|c\'est quoi)\b',
                r'\b(peux|pouvez|peut|expliquer|dire|savoir)\b',
                r'\b\?',  # Point d'interrogation
            ],
            
            Intent.THANKS: [
                r'\b(merci|remercie|thanks|gracias)\b',
                r'\b(sympa|gentil|aidé|utile)\b',
            ],
            
            Intent.GOODBYE: [
                r'\b(au revoir|bye|adieu|à plus|à bientôt|salut|ciao)\b',
                r'\b(quitter|partir|fin|terminé)\b',
            ]
        }
        
        # Mots-clés d'urgence (prioritaires)
        self.emergency_keywords = {
            'urgent', 'urgence', 'grave', 'sévère', 'intense',
            'ambulance', 'secours', 'hôpital', 'insupportable',
            'perte de conscience', 'ne respire plus', 'hémorragie',
            'crise cardiaque', 'avc', 'convulsion'
        }
        
    def classify(self, text: str) -> Tuple[Intent, float]:
        """
        Classifie l'intention du texte
        Retourne: (Intent, score de confiance)
        """
        text_lower = text.lower()
        
        # Scores pour chaque intention
        scores = {intent: 0 for intent in Intent}
        
        # Vérifier chaque pattern
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text_lower)
                scores[intent] += len(matches)
        
        # Priorité pour l'urgence si mots-clés présents
        for keyword in self.emergency_keywords:
            if keyword in text_lower:
                scores[Intent.EMERGENCY] += 3  # Boost important
        
        # Déterminer l'intention principale
        if all(score == 0 for score in scores.values()):
            return Intent.UNKNOWN, 0.0
        
        best_intent = max(scores, key=scores.get)
        max_score = scores[best_intent]
        
        # Calculer la confiance (normalisée)
        total_score = sum(scores.values())
        confidence = max_score / total_score if total_score > 0 else 0.0
        
        return best_intent, confidence
    
    def get_all_intents(self, text: str) -> Dict[Intent, float]:
        """Retourne tous les scores d'intention"""
        text_lower = text.lower()
        scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                matches = re.findall(pattern, text_lower)
                score += len(matches)
            
            if score > 0:
                scores[intent] = score
        
        # Boost urgence
        for keyword in self.emergency_keywords:
            if keyword in text_lower:
                scores[Intent.EMERGENCY] = scores.get(Intent.EMERGENCY, 0) + 3
        
        # Normaliser
        total = sum(scores.values())
        if total > 0:
            scores = {intent: score/total for intent, score in scores.items()}
        
        return scores
    
    def is_emergency(self, text: str) -> bool:
        """Détection rapide d'urgence"""
        intent, confidence = self.classify(text)
        return intent == Intent.EMERGENCY and confidence > 0.3
    
    def is_medical_query(self, text: str) -> bool:
        """Vérifie si c'est une requête médicale"""
        intent, _ = self.classify(text)
        return intent in [Intent.SYMPTOM_REPORT, Intent.EMERGENCY, Intent.QUESTION]


# === FONCTION DE TEST ===
def test_intent_classifier():
    """Test du classificateur d'intentions"""
    classifier = IntentClassifier()
    
    tests = [
        "Bonjour, j'ai besoin d'aide",
        "J'ai de la fièvre et de la toux depuis 2 jours",
        "C'est urgent ! Douleur thoracique intense !",
        "Qu'est-ce que je dois faire pour une migraine ?",
        "Merci beaucoup pour votre aide",
        "Au revoir et bonne journée",
        "Je ne me sens pas bien",
        "URGENCE - difficulté à respirer",
    ]
    
    print("="*70)
    print("TEST DU INTENT CLASSIFIER")
    print("="*70)
    
    for test_text in tests:
        intent, confidence = classifier.classify(test_text)
        is_emergency = classifier.is_emergency(test_text)
        
        print(f"\n📝 Texte: {test_text}")
        print(f"   Intent: {intent.value} (confiance: {confidence:.2f})")
        print(f"   Urgence: {'🚨 OUI' if is_emergency else '✅ Non'}")


if __name__ == "__main__":
    test_intent_classifier()