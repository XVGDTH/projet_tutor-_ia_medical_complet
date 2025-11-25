"""
src/chatbot/response_generator.py
Génération de réponses avec RAG + ML + Datasets
"""

import random
from typing import Dict
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from nlp.intent_classifier import Intent
from chatbot.enhanced_medical_predictor import enhanced_predictor


class ResponseGenerator:
    def __init__(self):
        # Templates de réponses
        self.response_templates = {
            'greeting': [
                "Bonjour ! 👋 Je suis votre assistant médical intelligent. Comment puis-je vous aider aujourd'hui ?",
                "Bonjour ! 🏥 Je combine l'analyse de documents médicaux et l'intelligence artificielle pour vous aider. Décrivez-moi vos symptômes.",
                "Bienvenue ! 👨‍⚕️ Mon système intelligent est prêt à analyser vos symptômes. Que ressentez-vous ?",
            ],
            
            'ask_symptoms': [
                "Pouvez-vous me décrire vos symptômes ? Par exemple : fièvre, toux, douleur...",
                "Quels symptômes ressentez-vous actuellement ? Soyez aussi précis que possible.",
                "Parlez-moi de ce que vous ressentez. Quels sont vos symptômes principaux ?",
            ],
            
            'ask_age': [
                "Quel est votre âge ? Cela m'aidera à affiner mon analyse.",
                "Pouvez-vous me dire votre âge, s'il vous plaît ?",
                "Pour mieux vous aider, quel âge avez-vous ?",
            ],
            
            'clarify_symptoms': [
                "Je n'ai pas bien compris vos symptômes. Pouvez-vous être plus précis ? Par exemple : 'J'ai de la fièvre et mal à la tête'",
                "Pourriez-vous décrire vos symptômes plus clairement ? Qu'est-ce qui ne va pas ?",
                "Je n'ai pas identifié de symptômes médicaux dans votre message. Pouvez-vous reformuler ?",
            ],
            
            'thanks_response': [
                "Je vous en prie ! N'hésitez pas si vous avez d'autres questions. 😊",
                "Avec plaisir ! Prenez soin de vous ! 🌟",
                "De rien ! J'espère que mon analyse vous sera utile. 💙",
            ],
            
            'goodbye': [
                "Au revoir ! Prenez soin de vous et n'hésitez pas à consulter un médecin si nécessaire. 👋",
                "À bientôt ! Surveillez vos symptômes et consultez en cas d'aggravation. 🏥",
                "Bonne journée ! N'oubliez pas de consulter un professionnel de santé. 💙",
            ],
            
            'emergency': [
                "🚨 URGENCE DÉTECTÉE ! Vos symptômes semblent graves.",
                "⚠️ Appelez immédiatement les secours (15 ou 112) ou rendez-vous aux urgences !",
                "Ne perdez pas de temps, une prise en charge médicale rapide est nécessaire."
            ],
        }
    
    def generate_enhanced_diagnosis_response(self, enhanced_result: Dict) -> str:
        """
        Génère une réponse complète avec RAG + Datasets + ML
        """
        lines = [
            "\n" + "="*70,
            "🔬 ANALYSE MÉDICALE COMPLÈTE",
            "="*70,
        ]
        
        # 1️⃣ Diagnostic principal
        lines.append(f"\n🏥 DIAGNOSTIC PRINCIPAL")
        lines.append(f"   Maladie probable : {enhanced_result['final_diagnosis']}")
        lines.append(f"   Niveau de confiance : {enhanced_result['confidence']}%")
        lines.append(f"   Urgence : {enhanced_result['urgency_level'].upper()}")
        lines.append(f"   Score de risque : {enhanced_result['risk_score']}/10")
        
        # 2️⃣ Symptômes détectés
        if enhanced_result.get('detected_symptoms'):
            lines.append(f"\n🩺 SYMPTÔMES IDENTIFIÉS")
            for symptom in enhanced_result['detected_symptoms']:
                lines.append(f"   • {symptom}")
        
        # 3️⃣ Hypothèses alternatives (datasets PKL)
        if enhanced_result.get('dataset_hypotheses') and len(enhanced_result['dataset_hypotheses']) > 0:
            lines.append(f"\n🧬 HYPOTHÈSES PLAUSIBLES (Analyse des données médicales)")
            lines.append("   Les données médicales suggèrent également :")
            
            for i, hyp in enumerate(enhanced_result['dataset_hypotheses'][:3], 1):
                lines.append(
                    f"   {i}. {hyp['disease']} "
                    f"({hyp['confidence']}% - {hyp['matching_symptoms']}/{hyp['total_symptoms']} symptômes)"
                )
        
        # 4️⃣ Contexte RAG (documents médicaux)
        if enhanced_result.get('rag_context', {}).get('available'):
            rag_context = enhanced_result['rag_context']
            
            lines.append(f"\n📚 CONTEXTE MÉDICAL (Sources documentaires)")
            
            # Afficher le contexte (limité à 300 caractères)
            context_text = rag_context['context']
            if len(context_text) > 300:
                context_text = context_text[:300] + "..."
            
            lines.append(f"   {context_text}")
            
            # Sources
            if rag_context.get('sources'):
                lines.append(f"\n   📄 Sources consultées :")
                for source in rag_context['sources'][:3]:
                    lines.append(f"      • {source}")
        
        # 5️⃣ Prédiction ML
        if enhanced_result.get('ml_prediction', {}).get('available'):
            ml_pred = enhanced_result['ml_prediction']
            lines.append(f"\n🤖 PRÉDICTION PAR INTELLIGENCE ARTIFICIELLE")
            lines.append(f"   Le modèle ML prédit : {ml_pred['prediction']}")
            lines.append(f"   Confiance du modèle : {ml_pred['confidence']}%")
        
        # 6️⃣ Recommandations consolidées
        lines.append(f"\n💡 RECOMMANDATIONS")
        
        for i, rec in enumerate(enhanced_result['all_recommendations'][:5], 1):
            lines.append(f"   {i}. {rec}")
        
        # 7️⃣ Avertissement selon l'urgence
        urgency_warnings = {
            'léger': "\n✅ La situation semble gérable. Surveillez l'évolution de vos symptômes.",
            'modéré': "\n⚠️ Il est recommandé de consulter un médecin dans les 24-48 heures.",
            'grave': "\n🚨 URGENT : Consultez immédiatement un médecin ou rendez-vous aux urgences !"
        }
        
        lines.append(urgency_warnings.get(enhanced_result['urgency_level'], ""))
        
        # 8️⃣ Disclaimer
        lines.append(f"\n{'='*70}")
        lines.append("⚠️ IMPORTANT :")
        lines.append("Ce diagnostic combine plusieurs sources (documents médicaux, bases de")
        lines.append("données, intelligence artificielle) mais reste INDICATIF.")
        lines.append("Seul un médecin peut établir un diagnostic officiel.")
        lines.append("="*70)
        lines.append("\nAvez-vous des questions sur ce diagnostic ?")
        
        return '\n'.join(lines)
    
    def generate_greeting(self) -> str:
        """Génère une salutation initiale"""
        greeting = random.choice(self.response_templates['greeting'])
        symptom_prompt = random.choice(self.response_templates['ask_symptoms'])
        return f"{greeting}\n\n{symptom_prompt}"
    
    def ask_for_age(self) -> str:
        """Demande l'âge de l'utilisateur"""
        return random.choice(self.response_templates['ask_age'])
    
    def ask_for_valid_age(self) -> str:
        """Demande un âge valide"""
        return "⚠️ L'âge que vous avez indiqué ne semble pas valide. Pouvez-vous me donner votre âge (entre 1 et 120 ans) ?"
    
    def clarify_symptom_request(self) -> str:
        """Demande de clarification des symptômes"""
        return random.choice(self.response_templates['clarify_symptoms'])
    
    def generate_emergency_response(self) -> str:
        """Génère une réponse d'urgence"""
        responses = self.response_templates['emergency']
        return '\n'.join(responses)
    
    def generate_diagnosis_response(self, prediction: Dict) -> str:
        """
        Génère une réponse avec diagnostic intelligent
        Utilise le système enhanced si disponible
        """
        # Si la prédiction contient déjà un résultat enhanced
        if 'rag_context' in prediction or 'dataset_hypotheses' in prediction:
            return self.generate_enhanced_diagnosis_response(prediction)
        
        # Sinon, format classique (rétrocompatibilité)
        lines = [
            "\n📋 Analyse terminée !",
            "="*60,
            f"\n🏥 Diagnostic probable : {prediction['diagnosis']}",
            f"📊 Niveau de confiance : {prediction['confidence']}%",
            f"🚨 Niveau d'urgence : {prediction['urgency_level'].upper()}",
            f"⚠️ Score de risque : {prediction['risk_score']}/10",
        ]
        
        if prediction.get('detected_symptoms'):
            lines.append(f"\n🩺 Symptômes identifiés :")
            for symptom in prediction['detected_symptoms']:
                lines.append(f"   • {symptom}")
        
        lines.append(f"\n💡 Recommandations :")
        for i, rec in enumerate(prediction.get('recommendations', []), 1):
            lines.append(f"   {i}. {rec}")
        
        urgency_warnings = {
            'léger': "\n✅ La situation semble gérable, mais surveillez l'évolution de vos symptômes.",
            'modéré': "\n⚠️ Il est recommandé de consulter un médecin dans les 24-48 heures.",
            'grave': "\n🚨 URGENT : Consultez immédiatement un médecin ou rendez-vous aux urgences !"
        }
        
        lines.append(urgency_warnings.get(prediction['urgency_level'], ""))
        lines.append("\n⚠️ IMPORTANT : Ce diagnostic est purement indicatif. Seul un médecin peut établir un diagnostic officiel.")
        lines.append("="*60)
        lines.append("\nAvez-vous des questions sur ce diagnostic ?")
        
        return '\n'.join(lines)
    
    def generate_follow_up_answer(self, diagnosis: Dict) -> str:
        """Répond aux questions de suivi"""
        answers = [
            f"Concernant votre diagnostic de {diagnosis.get('diagnosis', diagnosis.get('final_diagnosis'))}, voici ce que je peux vous dire :",
            f"\nNiveau de confiance : {diagnosis.get('confidence')}%",
            f"Urgence : {diagnosis.get('urgency_level')}",
            "\nMes recommandations principales :",
        ]
        
        recommendations = diagnosis.get('recommendations', diagnosis.get('all_recommendations', []))
        
        for i, rec in enumerate(recommendations[:3], 1):
            answers.append(f"{i}. {rec}")
        
        answers.append("\nSouhaitez-vous plus d'informations ou avez-vous d'autres symptômes à me signaler ?")
        
        return '\n'.join(answers)
    
    def generate_follow_up_prompt(self) -> str:
        """Invite l'utilisateur à poser des questions de suivi"""
        prompts = [
            "Avez-vous d'autres questions sur votre diagnostic ?",
            "Y a-t-il autre chose que je puisse faire pour vous ?",
            "Souhaitez-vous des précisions sur les recommandations ?",
            "Avez-vous d'autres symptômes à signaler ?",
        ]
        return random.choice(prompts)
    
    def generate_goodbye(self) -> str:
        """Génère un message d'au revoir"""
        goodbye = random.choice(self.response_templates['goodbye'])
        reminder = "\n\n💙 Rappel : En cas de doute, consultez toujours un professionnel de santé."
        return goodbye + reminder
    
    def generate_unable_to_help(self) -> str:
        """Génère une réponse quand le chatbot ne peut pas aider"""
        return ("Je suis désolé, mais je n'ai pas pu identifier vos symptômes. "
                "Je vous recommande de consulter directement un médecin qui pourra vous examiner. "
                "Prenez soin de vous ! 💙")
    
    def generate_error_response(self) -> str:
        """Génère une réponse en cas d'erreur"""
        return ("⚠️ Désolé, j'ai rencontré un problème technique lors de l'analyse. "
                "Je vous recommande de consulter un médecin pour un diagnostic précis. "
                "Prenez soin de vous !")
    
    def generate_generic_response(self, intent: Intent) -> str:
        """Génère une réponse générique basée sur l'intention"""
        responses = {
            Intent.THANKS: random.choice(self.response_templates.get('thanks_response', ['De rien !'])),
            Intent.GOODBYE: self.generate_goodbye(),
            Intent.GREETING: self.generate_greeting(),
            Intent.QUESTION: "Je suis ici pour vous aider avec vos symptômes médicaux. Que puis-je faire pour vous ?",
            Intent.UNKNOWN: "Je n'ai pas bien compris. Pouvez-vous reformuler votre question ?",
        }
        
        return responses.get(intent, "Comment puis-je vous aider ?")
    
    def format_diagnostic_summary(self, prediction: Dict) -> str:
        """Formate un résumé compact du diagnostic"""
        emoji_urgency = {
            'léger': 'Léger',
            'modéré': 'Modéré',
            'grave': 'Urgent'
        }
        
        diagnosis_name = prediction.get('diagnosis', prediction.get('final_diagnosis', 'Inconnu'))
        emoji = emoji_urgency.get(prediction.get('urgency_level'), 'Inconnu')
        
        return (f"{emoji} {diagnosis_name} "
                f"(Confiance: {prediction.get('confidence')}%, "
                f"Urgence: {prediction.get('urgency_level')})")
    
    def generate(self, key: str, **kwargs) -> str:
        """
        Méthode universelle utilisée par ConversationManager
        """
        mapping = {
            'emergency': self.generate_emergency_response,
            'ask_symptoms': lambda: random.choice(self.response_templates['ask_symptoms']),
            'ask_age': self.ask_for_age,
            'clarification_symptoms': self.clarify_symptom_request,
            'symptom_help': self.clarify_symptom_request,
            'age_error': self.ask_for_valid_age,
            'misunderstood': lambda: "Désolé, je n'ai pas bien compris. Pouvez-vous reformuler ?",
            'goodbye': self.generate_goodbye,
        }
        
        if key in mapping:
            func = mapping[key]
            return func() if callable(func) else func
        
        if key in self.response_templates:
            return random.choice(self.response_templates[key])
        
        return "Je ne sais pas quoi répondre pour le moment."