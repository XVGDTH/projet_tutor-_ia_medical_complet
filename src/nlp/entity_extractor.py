"""
src/nlp/entity_extractor.py
Extraction des entités médicales (symptômes, durée, gravité, localisation)
"""

import re
from typing import List, Dict, Optional
from dataclasses import dataclass

@dataclass
class MedicalEntity:
    """Représente une entité médicale extraite"""
    type: str  # 'symptome', 'duree', 'gravite', 'localisation'
    value: str
    confidence: float = 1.0


class EntityExtractor:
    def __init__(self):
        # Base de symptômes médicaux
        self.symptom_database = {
            # Symptômes généraux
            'fievre': ['fièvre', 'température', 'chaud', 'chaleur'],
            'toux': ['toux', 'tousser'],
            'fatigue': ['fatigue', 'fatigué', 'épuisé', 'crevé', 'épuisement'],
            'douleur': ['douleur', 'mal', 'douloureux', 'souffrance'],
            
            # Symptômes digestifs
            'nausee': ['nausée', 'nausées', 'envie de vomir'],
            'vomissement': ['vomissement', 'vomir', 'vomi'],
            'diarrhee': ['diarrhée', 'selles liquides'],
            'constipation': ['constipation', 'constipé'],
            
            # Symptômes respiratoires
            'essoufflement': ['essoufflement', 'souffle court', 'difficulté respirer', 'dyspnée'],
            'toux_seche': ['toux sèche', 'toux sans glaire'],
            'toux_grasse': ['toux grasse', 'toux avec glaire', 'expectoration'],
            
            # Symptômes neurologiques
            'migraine': ['migraine', 'céphalée'],
            'vertige': ['vertige', 'vertiges', 'étourdi', 'étourdissement'],
            'maux_tete': ['mal de tête', 'maux de tête', 'céphalée'],
            
            # Symptômes cardiovasculaires
            'palpitation': ['palpitation', 'cœur bat vite', 'tachycardie'],
            'douleur_thoracique': ['douleur thoracique', 'douleur poitrine', 'mal thorax'],
            
            # Symptômes cutanés
            'eruption': ['éruption', 'boutons', 'rougeur', 'plaques'],
            'demangeaison': ['démangeaison', 'gratte', 'prurit'],
            
            # Autres
            'fievre_elevee': ['fièvre élevée', 'forte fièvre', 'température haute'],
            'frissons': ['frisson', 'frissons', 'tremble'],
        }
        
        # Localisations corporelles
        self.body_parts = {
            'tete': ['tête', 'crâne'],
            'gorge': ['gorge', 'pharynx'],
            'poitrine': ['poitrine', 'thorax', 'poumon', 'poumons'],
            'ventre': ['ventre', 'abdomen', 'estomac'],
            'dos': ['dos', 'colonne', 'vertèbres'],
            'bras': ['bras', 'épaule', 'coude', 'poignet'],
            'jambe': ['jambe', 'cuisse', 'genou', 'cheville'],
        }
        
        # Indicateurs de gravité
        self.severity_markers = {
            'leger': ['léger', 'petit', 'faible', 'peu'],
            'modere': ['modéré', 'moyen', 'supportable'],
            'grave': ['grave', 'sévère', 'intense', 'fort', 'important', 'extrême', 'insupportable'],
        }
        
        # Patterns de durée
        self.duration_patterns = [
            (r'depuis (\d+) (jour|jours)', 'jours'),
            (r'depuis (\d+) (semaine|semaines)', 'semaines'),
            (r'depuis (\d+) (mois)', 'mois'),
            (r'depuis (\d+) (heure|heures)', 'heures'),
            (r'ça fait (\d+) (jour|jours)', 'jours'),
            (r'il y a (\d+) (jour|jours)', 'jours'),
        ]
        
    def extract_symptoms(self, text: str) -> List[MedicalEntity]:
        """Extrait les symptômes du texte"""
        text_lower = text.lower()
        found_symptoms = []
        
        for symptom_name, keywords in self.symptom_database.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Calculer confiance basée sur la longueur du match
                    confidence = min(1.0, len(keyword) / 20)
                    
                    entity = MedicalEntity(
                        type='symptome',
                        value=symptom_name,
                        confidence=confidence
                    )
                    found_symptoms.append(entity)
                    break  # Un seul match par symptôme
        
        return found_symptoms
    
    def extract_body_parts(self, text: str) -> List[MedicalEntity]:
        """Extrait les parties du corps mentionnées"""
        text_lower = text.lower()
        found_parts = []
        
        for part_name, keywords in self.body_parts.items():
            for keyword in keywords:
                if keyword in text_lower:
                    entity = MedicalEntity(
                        type='localisation',
                        value=part_name,
                        confidence=0.9
                    )
                    found_parts.append(entity)
                    break
        
        return found_parts
    
    def extract_severity(self, text: str) -> Optional[MedicalEntity]:
        """Extrait le niveau de gravité"""
        text_lower = text.lower()
        
        for severity, markers in self.severity_markers.items():
            for marker in markers:
                if marker in text_lower:
                    return MedicalEntity(
                        type='gravite',
                        value=severity,
                        confidence=0.8
                    )
        
        return None
    
    def extract_duration(self, text: str) -> Optional[MedicalEntity]:
        """Extrait la durée des symptômes"""
        text_lower = text.lower()
        
        for pattern, unit in self.duration_patterns:
            match = re.search(pattern, text_lower)
            if match:
                number = match.group(1)
                return MedicalEntity(
                    type='duree',
                    value=f"{number} {unit}",
                    confidence=0.95
                )
        
        return None
    
    def extract_all(self, text: str) -> Dict[str, List[MedicalEntity]]:
        """Extrait toutes les entités médicales"""
        entities = {
            'symptomes': self.extract_symptoms(text),
            'localisations': self.extract_body_parts(text),
            'gravite': [],
            'duree': []
        }
        
        severity = self.extract_severity(text)
        if severity:
            entities['gravite'].append(severity)
        
        duration = self.extract_duration(text)
        if duration:
            entities['duree'].append(duration)
        
        return entities
    
    def format_entities(self, entities: Dict[str, List[MedicalEntity]]) -> str:
        """Formate les entités en texte lisible"""
        lines = []
        
        if entities['symptomes']:
            symptoms = [e.value for e in entities['symptomes']]
            lines.append(f"Symptômes: {', '.join(symptoms)}")
        
        if entities['localisations']:
            locations = [e.value for e in entities['localisations']]
            lines.append(f"Localisation: {', '.join(locations)}")
        
        if entities['gravite']:
            lines.append(f"Gravité: {entities['gravite'][0].value}")
        
        if entities['duree']:
            lines.append(f"Durée: {entities['duree'][0].value}")
        
        return '\n'.join(lines) if lines else "Aucune entité détectée"


# === FONCTION DE TEST ===
def test_entity_extractor():
    """Test de l'extracteur d'entités"""
    extractor = EntityExtractor()
    
    tests = [
        "J'ai une forte fièvre et de la toux depuis 3 jours",
        "Douleur intense à la poitrine avec essoufflement",
        "Mal de tête léger et nausées depuis hier",
        "Éruption cutanée sur les bras depuis 2 semaines",
    ]
    
    print("="*70)
    print("TEST DE L'ENTITY EXTRACTOR")
    print("="*70)
    
    for test_text in tests:
        print(f"\n📝 Texte: {test_text}")
        entities = extractor.extract_all(test_text)
        print(extractor.format_entities(entities))


if __name__ == "__main__":
    test_entity_extractor()