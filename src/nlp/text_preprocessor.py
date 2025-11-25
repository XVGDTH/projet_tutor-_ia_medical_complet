"""
src/nlp/text_preprocessor.py
Preprocessing et tokenization du texte médical
"""

import re
import string
from typing import List, Dict
import unicodedata

class TextPreprocessor:
    def __init__(self):
        # Mots vides (stopwords) en français
        self.stopwords = {
            'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du',
            'et', 'ou', 'mais', 'donc', 'car', 'ni', 'or',
            'je', 'tu', 'il', 'elle', 'nous', 'vous', 'ils', 'elles',
            'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son', 'sa', 'ses',
            'ce', 'cet', 'cette', 'ces', 'qui', 'que', 'quoi',
            'à', 'au', 'aux', 'dans', 'par', 'pour', 'sur', 'avec',
            'être', 'avoir', 'faire', 'dit', 'été', 'fait'
        }
        
        # Mots-clés médicaux importants (ne pas supprimer)
        self.medical_keywords = {
            'fièvre', 'toux', 'douleur', 'mal', 'fatigue', 'nausée',
            'vomissement', 'diarrhée', 'migraine', 'vertige', 'essoufflement',
            'palpitation', 'crampe', 'éruption', 'démangeaison', 'gonflement',
            'saignement', 'brûlure', 'engourdissement', 'picotement',
            'thorax', 'poitrine', 'ventre', 'estomac', 'tête', 'gorge',
            'intense', 'aigu', 'chronique', 'sévère', 'léger', 'modéré',
            'symptôme', 'symptomes', 'diagnostic', 'maladie', 'infection'
        }
        
    def normalize_text(self, text: str) -> str:
        """Normalise le texte (minuscules, accents, etc.)"""
        if not text:
            return ""
        
        # Minuscules
        text = text.lower()
        
        # Normalisation Unicode (accents)
        text = unicodedata.normalize('NFKD', text)
        
        # Remplacer les caractères spéciaux courants
        replacements = {
            ''': "'", ''': "'", '"': '"', '"': '"',
            '…': '...', '–': '-', '—': '-'
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def remove_punctuation(self, text: str, keep_medical: bool = True) -> str:
        """Supprime la ponctuation sauf pour les contextes médicaux"""
        if keep_medical:
            # Garder les points pour les abréviations médicales
            text = re.sub(r'[^\w\s°\-/.]', ' ', text)
        else:
            text = text.translate(str.maketrans('', '', string.punctuation))
        
        return text
    
    def tokenize(self, text: str) -> List[str]:
        """Découpe le texte en tokens (mots)"""
        text = self.normalize_text(text)
        text = self.remove_punctuation(text)
        
        # Séparer par espaces et filtrer les vides
        tokens = [token.strip() for token in text.split() if token.strip()]
        
        return tokens
    
    def remove_stopwords(self, tokens: List[str], keep_medical: bool = True) -> List[str]:
        """Supprime les mots vides en gardant les termes médicaux"""
        if keep_medical:
            # Garder les tokens médicaux même s'ils sont dans stopwords
            filtered = [
                token for token in tokens
                if token not in self.stopwords or token in self.medical_keywords
            ]
        else:
            filtered = [token for token in tokens if token not in self.stopwords]
        
        return filtered
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extrait les mots-clés médicaux du texte"""
        tokens = self.tokenize(text)
        keywords = [token for token in tokens if token in self.medical_keywords]
        return keywords
    
    def preprocess(self, text: str, remove_stops: bool = True) -> Dict:
        """Pipeline complet de preprocessing"""
        # Normalisation
        normalized = self.normalize_text(text)
        
        # Tokenization
        tokens = self.tokenize(normalized)
        
        # Suppression stopwords
        if remove_stops:
            tokens_clean = self.remove_stopwords(tokens)
        else:
            tokens_clean = tokens
        
        # Extraction keywords médicaux
        medical_terms = self.extract_keywords(normalized)
        
        return {
            'original': text,
            'normalized': normalized,
            'tokens': tokens,
            'tokens_clean': tokens_clean,
            'medical_keywords': medical_terms,
            'token_count': len(tokens_clean)
        }
    
    def clean_symptom_text(self, text: str) -> str:
        """Nettoyage spécifique pour les symptômes"""
        # Normaliser
        text = self.normalize_text(text)
        
        # Remplacer les expressions communes
        replacements = {
            r"j'ai": "avoir",
            r"je ressens": "ressentir",
            r"je sens": "sentir",
            r"ça fait mal": "douleur",
            r"mal au": "douleur",
            r"mal à": "douleur",
        }
        
        for pattern, replacement in replacements.items():
            text = re.sub(pattern, replacement, text)
        
        # Tokenize et rejoindre
        tokens = self.tokenize(text)
        tokens_clean = self.remove_stopwords(tokens, keep_medical=True)
        
        return ' '.join(tokens_clean)


# === FONCTION DE TEST ===
def test_preprocessor():
    """Test du preprocessor"""
    preprocessor = TextPreprocessor()
    
    # Exemples de tests
    tests = [
        "J'ai de la fièvre et de la toux depuis 3 jours",
        "Mal de tête intense avec des nausées",
        "Douleur thoracique aiguë, essoufflement",
        "Je ressens une fatigue extrême et des vertiges"
    ]
    
    print("="*70)
    print("TEST DU TEXT PREPROCESSOR")
    print("="*70)
    
    for test_text in tests:
        print(f"\n📝 Texte original: {test_text}")
        result = preprocessor.preprocess(test_text)
        print(f"   Tokens nettoyés: {result['tokens_clean']}")
        print(f"   Mots-clés médicaux: {result['medical_keywords']}")
        print(f"   Nettoyé: {preprocessor.clean_symptom_text(test_text)}")


if __name__ == "__main__":
    test_preprocessor()