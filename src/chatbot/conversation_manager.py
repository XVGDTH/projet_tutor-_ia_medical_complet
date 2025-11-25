# from datetime import datetime
# from src.chatbot.rag_medical import MedicalRAG
# from src.chatbot.enhanced_medical_predictor import enhanced_predictor
# from src.chatbot.response_generator import ResponseGenerator

# # Initialisation
# rag = MedicalRAG()
# response_gen = ResponseGenerator() if 'ResponseGenerator' in globals() else None

# class ConversationManager:
#     def __init__(self):
#         self.bot_name = "MediCare AI Pro"
#         self.state = "waiting_symptom"  # États : waiting_symptom → waiting_age → diagnosed
#         self.context = {
#             'conversation_history': [],
#             'start_time': datetime.now(),
#             'last_diagnosis': None,
#             'symptom_text': '',
#             'detected_symptoms': [],
#             'age': None
#         }

#     def process_message(self, user_message: str) -> str:
#         msg = user_message.strip()
#         lower_msg = msg.lower()

#         # === 1. L'utilisateur donne seulement un symptôme ou une douleur ===
#         if self.state == "waiting_symptom" or self.context['age'] is None:
#             # On cumule les symptômes
#             self.context['symptom_text'] += " " + msg
#             words = [w.strip(".,!?") for w in lower_msg.replace(" et ", " ").split() if len(w) > 2]
#             self.context['detected_symptoms'].extend(words)
#             self.context['detected_symptoms'] = list(set(self.context['detected_symptoms']))

#             # Réponse détaillée UNIQUEMENT avec le RAG Groq
#             try:
#                 rag_response = rag.ask(msg)
#                 if "Sources :" in rag_response:
#                     text_part = rag_response.split("Sources :")[0].strip()
#                     sources = [s.strip() for s in rag_response.split("Sources :")[1].split(",")]
#                 else:
#                     text_part = rag_response
#                     sources = []

#                 response = f"**Analyse de votre symptôme :**\n\n{text_part}"

#                 if sources:
#                     response += "\n\n**Sources officielles consultées** :\n"
#                     for src in sources[:4]:
#                         name = src.replace(".pdf", "").replace("_", " ").title()
#                         response += f"• {name}\n"

#                 response += "\n\nPour affiner le diagnostic et évaluer le niveau de risque, **quel est votre âge ?** (ex: 34 ans)"

#                 # On passe à l'état suivant
#                 self.state = "waiting_age"
#                 return response

#             except Exception as e:
#                 print(f"Erreur RAG : {e}")
#                 return "Je comprends que vous ressentez ce symptôme. Pour vous donner un diagnostic précis, **quel est votre âge ?**"

#         # === 2. L'utilisateur répond à la question de l'âge ===
#         if self.state == "waiting_age" and self.context['age'] is None:
#             # Extraction simple de l'âge
#             import re
#             age_match = re.search(r'\b(\d{1,3})\b', msg)
#             if age_match:
#                 age = int(age_match.group(1))
#                 if 0 < age < 120:
#                     self.context['age'] = age
#                     self.state = "diagnosed"

#                     # === Lancement de l'analyse complète avec enhanced_predictor ===
#                     try:
#                         enhanced_result = enhanced_predictor.predict_with_full_context(
#                             symptoms_text=self.context['symptom_text'],
#                             detected_symptoms=self.context['detected_symptoms'],
#                             symptoms_vector=None
#                         )

#                         # Construction de la réponse finale complète
#                         lines = [
#                             "="*70,
#                             "DIAGNOSTIC COMPLET ET PERSONNALISÉ",
#                             f"Âge : {age} ans",
#                             "="*70,
#                             "",
#                             f"DIAGNOSTIC PRINCIPAL",
#                             f"   • Maladie la plus probable : **{enhanced_result['final_diagnosis']}**",
#                             f"   • Confiance globale : **{enhanced_result['confidence']}%**",
#                             f"   • Urgence : **{enhanced_result['urgency_level'].upper()}**",
#                             f"   • Score de risque : **{enhanced_result['risk_score']}/10**",
#                             ""
#                         ]

#                         if enhanced_result['dataset_hypotheses']:
#                             lines.append("AUTRES HYPOTHÈSES POSSIBLES")
#                             for i, hyp in enumerate(enhanced_result['dataset_hypotheses'][:4], 1):
#                                 lines.append(f"   {i}. {hyp['disease']} → {hyp['confidence']}%")
#                             lines.append("")

#                         if enhanced_result['ml_prediction']['available']:
#                             ml = enhanced_result['ml_prediction']
#                             lines.extend([
#                                 "PRÉDICTION PAR L'IA",
#                                 f"   • Modèle entraîné : **{ml['prediction']}** ({ml['confidence']}%)",
#                                 ""
#                             ])

#                         lines.append("RECOMMANDATIONS PERSONNALISÉES")
#                         for i, rec in enumerate(enhanced_result['all_recommendations'][:6], 1):
#                             lines.append(f"   {i}. {rec}")

#                         # Urgence finale
#                         if enhanced_result['urgency_level'] == 'grave':
#                             lines.append("\nURGENCE MÉDICALE – APPELEZ LE 15 IMMÉDIATEMENT")
#                         elif enhanced_result['urgency_level'] == 'modéré':
#                             lines.append("\nConsultez rapidement un médecin (24-48h)")

#                         lines.extend([
#                             "",
#                             "="*70,
#                             "Ce diagnostic combine :",
#                             "• Vos symptômes + votre âge",
#                             "• 698+ pathologies entraînées",
#                             "• Documents officiels français (HAS, PNDS, etc.)",
#                             "• Intelligence artificielle médicale",
#                             "",
#                             "RESTE INDICATIF – CONSULTEZ UN MÉDECIN",
#                             "="*70,
#                             "",
#                             "Souhaitez-vous que je vous aide à prendre rendez-vous ou avez-vous d'autres symptômes ?"
#                         ])

#                         self.context['last_diagnosis'] = enhanced_result
#                         return "\n".join(lines)

#                     except Exception as e:
#                         print(f"Erreur enhanced predictor : {e}")
#                         return "Merci pour votre âge. Une erreur technique est survenue lors de l'analyse complète. Je vous recommande de consulter un médecin rapidement."

#             else:
#                 return "Je n’ai pas bien compris votre âge. Pouvez-vous me le redonner clairement ? (ex: 45 ans)"

#         # === 3. Conversation déjà diagnostiquée (suivi) ===
#         return "Avez-vous d’autres symptômes à signaler ou souhaitez-vous que je vous aide à prendre rendez-vous ?"

#     def reset_conversation(self):
#         self.context = {
#             'conversation_history': [],
#             'start_time': datetime.now(),
#             'last_diagnosis': None,
#             'symptom_text': '',
#             'detected_symptoms': [],
#             'age': None
#         }
#         self.state = "waiting_symptom"


# src/chatbot/conversation_manager.py
# VERSION 100% FONCTIONNELLE – AGE + DIAGNOSTIC COMPLET GARANTI


"""
src/chatbot/conversation_manager.py
VERSION FINALE CORRIGÉE - RAG + Enhanced Predictor
"""

from datetime import datetime
import re
from src.chatbot.rag_medical import MedicalRAG
from src.chatbot.enhanced_medical_predictor import enhanced_predictor

# Initialisation RAG
rag = MedicalRAG()


class ConversationManager:
    def __init__(self):
        self.bot_name = "MediCare AI Pro"
        self.state = "waiting_symptom"  # États: waiting_symptom → waiting_age → diagnosed
        self.context = {
            'conversation_history': [],
            'start_time': datetime.now(),
            'last_diagnosis': None,
            'symptom_text': '',
            'detected_symptoms': [],
            'age': None
        }

    def process_message(self, user_message: str) -> str:
        """Traiter le message de l'utilisateur selon l'état de la conversation"""
        msg = user_message.strip()
        
        if not msg:
            return "Veuillez écrire quelque chose."

        lower_msg = msg.lower()
        
        print(f"\n{'='*60}")
        print(f"🔍 État actuel: {self.state}")
        print(f"💬 Message user: {msg}")
        print(f"🩺 Symptômes détectés: {self.context['detected_symptoms']}")
        print(f"👤 Âge: {self.context['age']}")
        print(f"{'='*60}\n")

        # ==================== ÉTAT 1 : ATTENTE DES SYMPTÔMES ====================
        if self.state == "waiting_symptom":
            print("📝 Traitement des symptômes...")
            
            # Sauvegarder le texte des symptômes
            self.context['symptom_text'] = msg
            
            # Extraire les mots clés (symptômes potentiels)
            words = [w.strip(".,!?") for w in lower_msg.replace(" et ", " ").split() if len(w) > 2]
            self.context['detected_symptoms'] = words
            
            print(f"✅ Symptômes sauvegardés: {self.context['symptom_text']}")
            print(f"✅ Mots-clés extraits: {self.context['detected_symptoms']}")

            # Obtenir une réponse détaillée via RAG
            try:
                print("🔍 Interrogation du RAG...")
                rag_response = rag.ask(msg)
                
                # Séparer le texte et les sources
                if "Sources :" in rag_response:
                    text_part = rag_response.split("Sources :")[0].strip()
                    sources_text = rag_response.split("Sources :")[1].strip()
                    sources = [s.strip() for s in sources_text.split(",")]
                else:
                    text_part = rag_response
                    sources = []

                print(f"✅ RAG réponse obtenue (longueur: {len(text_part)} chars)")
                print(f"✅ Sources trouvées: {len(sources)}")

                # Construire la réponse
                response = f"📚 **Analyse de votre symptôme**\n\n{text_part}\n\n"

                if sources:
                    response += "**📄 Sources médicales consultées :**\n"
                    for src in sources[:4]:
                        clean = src.replace(".pdf", "").replace("_", " ").title()
                        response += f"  • {clean}\n"
                    response += "\n"

                response += "🔬 **Pour un diagnostic précis et personnalisé, quel est votre âge ?**\n"
                response += "_(Exemple: 34 ans ou simplement 34)_"

                # IMPORTANT: Changer l'état
                self.state = "waiting_age"
                print(f"✅ État changé vers: {self.state}")

                return response

            except Exception as e:
                print(f"❌ Erreur RAG: {e}")
                import traceback
                traceback.print_exc()
                
                # En cas d'erreur, passer quand même à l'étape suivante
                self.state = "waiting_age"
                return (
                    f"✅ J'ai bien noté vos symptômes : **{msg}**\n\n"
                    f"🔬 **Quel est votre âge pour un diagnostic personnalisé ?**\n"
                    f"_(Exemple: 42 ans ou simplement 42)_"
                )

        # ==================== ÉTAT 2 : ATTENTE DE L'ÂGE ====================
        elif self.state == "waiting_age":
            print("👤 Traitement de l'âge...")
            
            # Chercher un nombre dans le message
            age_match = re.search(r'\b(\d{1,3})\b', msg)
            
            if age_match:
                age = int(age_match.group(1))
                print(f"🔍 Âge détecté: {age}")
                
                # Valider l'âge
                if 1 <= age <= 120:
                    self.context['age'] = age
                    print(f"✅ Âge validé et sauvegardé: {age}")
                    
                    # LANCER LE DIAGNOSTIC COMPLET
                    print("\n🚀 LANCEMENT DU DIAGNOSTIC COMPLET...")
                    print(f"   Symptômes: {self.context['symptom_text']}")
                    print(f"   Âge: {age} ans")
                    
                    try:
                        # Appeler le prédicteur intelligent
                        result = enhanced_predictor.predict_with_full_context(
                            symptoms_text=self.context['symptom_text'],
                            detected_symptoms=self.context['detected_symptoms'],
                            symptoms_vector=None
                        )
                        
                        print("✅ Prédiction obtenue !")
                        print(f"   Diagnostic: {result['final_diagnosis']}")
                        print(f"   Confiance: {result['confidence']}%")
                        print(f"   Urgence: {result['urgency_level']}")
                        
                        # Sauvegarder le diagnostic
                        self.context['last_diagnosis'] = result
                        
                        # Changer l'état
                        self.state = "diagnosed"
                        print(f"✅ État changé vers: {self.state}")
                        
                        # Construire la réponse complète
                        lines = [
                            "\n" + "="*70,
                            "🏥 DIAGNOSTIC MÉDICAL COMPLET ET PERSONNALISÉ",
                            "="*70,
                            f"\n👤 **Informations patient**",
                            f"   • Âge : {age} ans",
                            f"   • Symptômes : {self.context['symptom_text']}",
                            "",
                            "="*70,
                            "📊 DIAGNOSTIC PRINCIPAL",
                            "="*70,
                            f"🏥 **Maladie la plus probable : {result['final_diagnosis']}**",
                            f"📈 **Niveau de confiance : {result['confidence']}%**",
                            f"🚨 **Niveau d'urgence : {result['urgency_level'].upper()}**",
                            f"⚠️ **Score de risque : {result['risk_score']}/10**",
                            ""
                        ]

                        # Hypothèses alternatives (Datasets PKL)
                        if result.get('dataset_hypotheses') and len(result['dataset_hypotheses']) > 0:
                            lines.extend([
                                "="*70,
                                "🧬 AUTRES HYPOTHÈSES POSSIBLES (Données médicales)",
                                "="*70
                            ])
                            
                            for i, hyp in enumerate(result['dataset_hypotheses'][:5], 1):
                                lines.append(
                                    f"{i}. **{hyp['disease']}** → Confiance: {hyp['confidence']}% "
                                    f"({hyp['matching_symptoms']}/{hyp['total_symptoms']} symptômes)"
                                )
                            lines.append("")

                        # Prédiction ML
                        if result.get('ml_prediction', {}).get('available'):
                            ml = result['ml_prediction']
                            lines.extend([
                                "="*70,
                                "🤖 PRÉDICTION PAR INTELLIGENCE ARTIFICIELLE",
                                "="*70,
                                f"🔬 **Modèle ML prédit : {ml['prediction']}**",
                                f"📊 **Confiance du modèle : {ml['confidence']}%**",
                                ""
                            ])

                        # Contexte RAG
                        if result.get('rag_context', {}).get('available'):
                            rag_ctx = result['rag_context']
                            lines.extend([
                                "="*70,
                                "📚 CONTEXTE MÉDICAL (Documents officiels)",
                                "="*70
                            ])
                            
                            context_text = rag_ctx['context']
                            if len(context_text) > 400:
                                context_text = context_text[:400] + "..."
                            
                            lines.append(context_text)
                            
                            if rag_ctx.get('sources'):
                                lines.append("\n📄 **Sources consultées :**")
                                for src in rag_ctx['sources'][:3]:
                                    lines.append(f"   • {src}")
                            lines.append("")

                        # Recommandations
                        lines.extend([
                            "="*70,
                            "💡 RECOMMANDATIONS MÉDICALES",
                            "="*70
                        ])
                        
                        for i, rec in enumerate(result['all_recommendations'][:6], 1):
                            lines.append(f"{i}. {rec}")
                        
                        lines.append("")

                        # Avertissement selon l'urgence
                        if result['urgency_level'] == 'grave':
                            lines.extend([
                                "="*70,
                                "🚨 URGENCE MÉDICALE DÉTECTÉE",
                                "="*70,
                                "⚠️ **APPELEZ IMMÉDIATEMENT LE 15 OU LE 112**",
                                "⚠️ **OU RENDEZ-VOUS AUX URGENCES LES PLUS PROCHES**",
                                "="*70,
                                ""
                            ])
                        elif result['urgency_level'] == 'modéré':
                            lines.extend([
                                "="*70,
                                "⚠️ CONSULTATION RECOMMANDÉE",
                                "="*70,
                                "Il est recommandé de consulter un médecin dans les 24-48 heures.",
                                "="*70,
                                ""
                            ])
                        else:
                            lines.extend([
                                "="*70,
                                "✅ SITUATION GÉRABLE",
                                "="*70,
                                "La situation semble gérable. Surveillez l'évolution de vos symptômes.",
                                "="*70,
                                ""
                            ])

                        # Footer
                        lines.extend([
                            "="*70,
                            "ℹ️ INFORMATIONS SUR CE DIAGNOSTIC",
                            "="*70,
                            "Ce diagnostic complet est basé sur :",
                            "  • Vos symptômes + votre âge",
                            "  • 698+ pathologies dans notre base de données",
                            "  • Documents médicaux officiels (HAS, PNDS, etc.)",
                            "  • Intelligence artificielle médicale avancée",
                            "  • Algorithmes de prédiction validés",
                            "",
                            "⚠️ **IMPORTANT : Ce diagnostic reste INDICATIF**",
                            "⚠️ **Seul un médecin peut établir un diagnostic officiel**",
                            "="*70,
                            "",
                            "💬 **Avez-vous d'autres symptômes à ajouter ?**",
                            "📅 **Voulez-vous prendre un rendez-vous médical ?**",
                            ""
                        ])

                        return "\n".join(lines)

                    except Exception as e:
                        print(f"❌ ERREUR lors du diagnostic: {e}")
                        import traceback
                        traceback.print_exc()
                        
                        self.state = "diagnosed"
                        
                        return (
                            f"✅ Merci ! Vous avez {age} ans.\n\n"
                            f"❌ **Une erreur est survenue lors du diagnostic complet.**\n\n"
                            f"🩺 Symptômes enregistrés : {self.context['symptom_text']}\n"
                            f"👤 Âge : {age} ans\n\n"
                            f"💡 Je vous recommande de consulter un médecin rapidement pour un examen approfondi.\n\n"
                            f"📞 En cas d'urgence, appelez le 15 ou le 112."
                        )
                else:
                    print(f"❌ Âge invalide: {age}")
                    return (
                        f"⚠️ L'âge **{age}** ne semble pas valide.\n\n"
                        f"Veuillez entrer un âge entre 1 et 120 ans.\n"
                        f"_(Exemple: 35 ans ou simplement 35)_"
                    )
            else:
                print("❌ Aucun nombre détecté dans le message")
                return (
                    "❓ Je n'ai pas compris votre âge.\n\n"
                    "Pouvez-vous me le donner clairement ?\n"
                    "_(Exemple: 42 ans ou simplement 42)_"
                )

        # ==================== ÉTAT 3 : DÉJÀ DIAGNOSTIQUÉ ====================
        elif self.state == "diagnosed":
            print("✅ Utilisateur déjà diagnostiqué")
            
            # Vérifier si l'utilisateur veut ajouter des symptômes
            if any(word in lower_msg for word in ['oui', 'autre', 'aussi', 'encore', 'plus', 'symptôme']):
                # Reset pour nouvelle analyse
                print("🔄 Redémarrage de l'analyse...")
                self.reset_conversation()
                return (
                    "✅ D'accord ! Décrivez-moi vos nouveaux symptômes.\n\n"
                    "Je vais effectuer une nouvelle analyse complète."
                )
            
            # Vérifier si l'utilisateur veut prendre RDV
            elif any(word in lower_msg for word in ['rendez-vous', 'rdv', 'consulter', 'médecin', 'docteur']):
                return (
                    "📅 **Prise de rendez-vous**\n\n"
                    "Je peux vous aider à prendre rendez-vous avec un médecin.\n\n"
                    "Cliquez sur le bouton **'Prendre rendez-vous'** en haut de la page.\n\n"
                    "Vous pourrez choisir :\n"
                    "  • L'hôpital\n"
                    "  • Le type de consultation\n"
                    "  • La date et l'heure\n"
                )
            
            # Répondre aux questions sur le diagnostic
            elif '?' in msg or any(word in lower_msg for word in ['pourquoi', 'comment', 'quoi', 'quel', 'question']):
                if self.context['last_diagnosis']:
                    diag = self.context['last_diagnosis']
                    return (
                        f"📊 **Rappel de votre diagnostic**\n\n"
                        f"🏥 Maladie : **{diag['final_diagnosis']}**\n"
                        f"📈 Confiance : {diag['confidence']}%\n"
                        f"🚨 Urgence : {diag['urgency_level']}\n"
                        f"⚠️ Risque : {diag['risk_score']}/10\n\n"
                        f"💡 **Recommandations principales :**\n"
                    ) + "\n".join([f"  {i}. {rec}" for i, rec in enumerate(diag['all_recommendations'][:3], 1)]) + (
                        f"\n\n❓ **Avez-vous une question spécifique sur ce diagnostic ?**"
                    )
                else:
                    return "Je n'ai pas de diagnostic en mémoire. Voulez-vous recommencer une analyse ?"
            
            # Message par défaut
            else:
                return (
                    "💬 **Comment puis-je vous aider ?**\n\n"
                    "Vous pouvez :\n"
                    "  • Ajouter d'autres symptômes pour une nouvelle analyse\n"
                    "  • Prendre un rendez-vous médical\n"
                    "  • Poser des questions sur votre diagnostic\n"
                    "  • Recommencer une conversation\n\n"
                    "Que souhaitez-vous faire ?"
                )

        # État inconnu (ne devrait pas arriver)
        else:
            print(f"⚠️ État inconnu: {self.state}")
            self.reset_conversation()
            return (
                "⚠️ Une erreur s'est produite. La conversation a été réinitialisée.\n\n"
                "Veuillez décrire vos symptômes pour commencer."
            )

    def reset_conversation(self):
        """Réinitialiser la conversation"""
        print("\n🔄 Réinitialisation de la conversation...")
        
        self.context = {
            'conversation_history': [],
            'start_time': datetime.now(),
            'last_diagnosis': None,
            'symptom_text': '',
            'detected_symptoms': [],
            'age': None
        }
        self.state = "waiting_symptom"
        
        print("✅ Conversation réinitialisée\n")