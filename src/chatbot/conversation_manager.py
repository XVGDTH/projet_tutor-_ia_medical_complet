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
            'age': None,
            'user_email': None,
            'user_fullname': None
        }

    def set_user_info(self, email, fullname):
        """Définir les informations utilisateur pour le carnet médical"""
        self.context['user_email'] = email
        self.context['user_fullname'] = fullname
        print(f"👤 Informations utilisateur définies: {fullname} ({email})")

    def notify_medical_record_update(self):
        """Notifier la mise à jour du carnet médical après un diagnostic"""
        try:
            if self.context['user_email'] and self.context['last_diagnosis']:
                from main import notify_medical_record_update
                notify_medical_record_update(self.context['user_email'])
                print(f" Notification carnet envoyée pour {self.context['user_email']}")
        except Exception as e:
            print(f" Erreur notification carnet: {e}")

    def save_conversation_with_diagnosis(self, user_message, bot_response, diagnosis_data=None):
        """Sauvegarder une conversation avec diagnostic et notifier le carnet"""
        try:
            if not self.context['user_email']:
                print(" Impossible de sauvegarder: email utilisateur manquant")
                return
            
            from src.api.database import db
            
            db.save_message(
                user_email=self.context['user_email'],
                user_fullname=self.context['user_fullname'],
                session_id=self._get_session_id(),
                message=user_message,
                is_user=True
            )
            
            db.save_message(
                user_email=self.context['user_email'],
                user_fullname=self.context['user_fullname'],
                session_id=self._get_session_id(),
                message=bot_response,
                is_user=False,
                diagnosis_data=diagnosis_data
            )
            
            if diagnosis_data and diagnosis_data.get('has_diagnosis', True):
                self.notify_medical_record_update()
                
            print(f" Conversation sauvegardée pour {self.context['user_email']}")
            
        except Exception as e:
            print(f" Erreur sauvegarde conversation: {e}")

    def _get_session_id(self):
        """Générer un ID de session basé sur le timestamp"""
        return f"session_{int(datetime.now().timestamp())}"

    def get_diagnosis_data(self):
        """Récupérer les données de diagnostic formatées pour la sauvegarde"""
        if not self.context['last_diagnosis']:
            return None
        
        diag = self.context['last_diagnosis']
        return {
            'has_diagnosis': True,
            'diagnosis': diag.get('final_diagnosis', 'Diagnostic en cours'),
            'confidence': diag.get('confidence', 0),
            'urgency_level': diag.get('urgency_level', 'Modéré'),
            'risk_score': diag.get('risk_score', 0),
            'top3': diag.get('dataset_hypotheses', [])[:3],
            'recommendation': diag.get('all_recommendations', ['Consulter un médecin'])[0],
            'symptoms': self.context['symptom_text'],
            'age': self.context['age'],
            'timestamp': datetime.now().isoformat()
        }

    # def _build_interactive_menu(self):
    #     """Construire le menu interactif numéroté avec mise en forme spéciale"""
    #     menu = [
    #         "\n\n" + "🔷"*35,
    #         "💬 **COMMENT PUIS-JE VOUS AIDER ?**",
    #         "🔷"*35 + "\n",
    #         "**Choisissez une option en tapant le numéro correspondant :**\n",
    #         "**1️⃣ | Ajouter d'autres symptômes**",
    #         "   → Décrivez de nouveaux symptômes pour une analyse complète\n",
    #         "**2️⃣ | Prendre un rendez-vous médical**",
    #         "   → Accédez à la page de prise de rendez-vous\n",
    #         "**3️⃣ | Consulter mon carnet médical**",
    #         "   → Voir l'historique complet de vos diagnostics\n",
    #         "**4️⃣ | Poser des questions sur mon diagnostic**",
    #         "   → Obtenez plus d'informations sur votre diagnostic actuel\n",
    #         "**5️⃣ | Recommencer une nouvelle conversation**",
    #         "   → Réinitialiser et repartir de zéro\n",
    #         "**6️⃣ | Me déconnecter**",
    #         "   → Quitter l'application en toute sécurité\n",
    #         "🔷"*35,
    #         "\n**⌨️ Tapez simplement le numéro (1, 2, 3, 4, 5 ou 6)**"
    #     ]
    #     return "\n".join(menu)
    
    def _build_interactive_menu(self):
    
        menu = [
            "\n\n" + "🔷"*35,
            " **COMMENT PUIS-JE VOUS AIDER ?**",
            "🔷"*35 + "\n",
            "**Choisissez une option en tapant le numéro correspondant :**\n",
            "**1️⃣ | Ajouter d'autres symptômes**",
            "   → Décrivez de nouveaux symptômes pour une analyse complète\n",
            "**2️⃣ | Prendre un rendez-vous médical**",
            "   → Accédez à la page de prise de rendez-vous\n",
            "**3️⃣ | Consulter mon carnet médical**",
            "   → Voir l'historique complet de vos diagnostics\n",
            "**4️⃣ | Poser des questions sur mon diagnostic**",
            "   → Obtenez plus d'informations sur votre diagnostic actuel\n",
            "**5️⃣ | Recommencer une nouvelle conversation**",
            "   → Réinitialiser et repartir de zéro\n",
            "**6️⃣ | Trouver un hôpital proche de moi**",  #
            "   → Géolocalisation des hôpitaux et centres de santé\n",  # 
            "**7️⃣ | Me déconnecter**",  # 
            "   → Quitter l'application en toute sécurité\n",
            "🔷"*35,
            "\n**⌨️ Tapez simplement le numéro (1, 2, 3, 4, 5, 6 ou 7)**"  # 
        ]
        return "\n".join(menu)


    def process_message(self, user_message: str) -> str:
        """Traiter le message de l'utilisateur selon l'état de la conversation"""
        msg = user_message.strip()
        
        if not msg:
            return "Veuillez écrire quelque chose."

        lower_msg = msg.lower()
        
        print(f"\n{'='*60}")
        print(f" État actuel: {self.state}")
        print(f" Message user: {msg}")
        print(f" Symptômes détectés: {self.context['detected_symptoms']}")
        print(f"👤 Âge: {self.context['age']}")
        print(f"{'='*60}\n")

        # ==================== ÉTAT 1 : ATTENTE DES SYMPTÔMES ====================
        if self.state == "waiting_symptom":
            print(" Traitement des symptômes...")
            
            self.context['symptom_text'] = msg
            words = [w.strip(".,!?") for w in lower_msg.replace(" et ", " ").split() if len(w) > 2]
            self.context['detected_symptoms'] = words
            
            print(f" Symptômes sauvegardés: {self.context['symptom_text']}")
            print(f" Mots-clés extraits: {self.context['detected_symptoms']}")

            try:
                print(" Interrogation du RAG...")
                rag_response = rag.ask(msg)
                
                if rag_response and len(rag_response) > 50:
                    if "Sources :" in rag_response:
                        text_part = rag_response.split("Sources :")[0].strip()
                        sources_text = rag_response.split("Sources :")[1].strip()
                        sources = [s.strip() for s in sources_text.split(",")]
                    else:
                        text_part = rag_response
                        sources = []

                    print(f" RAG réponse obtenue (longueur: {len(text_part)} chars)")
                    print(f" Sources trouvées: {len(sources)}")

                    response = f" **Analyse de votre symptôme**\n\n{text_part}\n\n"

                    if sources:
                        response += "** Sources médicales consultées :**\n"
                        for src in sources[:4]:
                            clean = src.replace(".pdf", "").replace("_", " ").title()
                            response += f"  • {clean}\n"
                        response += "\n"

                    response += " **Pour un diagnostic précis et personnalisé, quel est votre âge ?**\n"
                    response += "_(Exemple: 34 ans ou simplement 34)_"
                else:
                    raise ValueError("Réponse RAG insuffisante")

            except Exception as e:
                print(f" Erreur : {e}")
                import traceback
                traceback.print_exc()
                
                response = (
                    f" **J'ai bien enregistré vos symptômes :** {msg}\n\n"
                    f" Je vais analyser cela en détail pour vous fournir un diagnostic précis.\n\n"
                    f" **Pour un diagnostic personnalisé et adapté, quel est votre âge ?**\n"
                    f"_(Exemple: 42 ans ou simplement 42)_"
                )

            try:
                self.save_conversation_with_diagnosis(msg, response)
            except Exception as save_err:
                print(f" Erreur sauvegarde (non bloquante): {save_err}")

            self.state = "waiting_age"
            print(f" État changé vers: {self.state}")

            return response

        # ==================== ÉTAT 2 : ATTENTE DE L'ÂGE ====================
        elif self.state == "waiting_age":
            print("👤 Traitement de l'âge...")
            
            age_match = re.search(r'\b(\d{1,3})\b', msg)
            
            if age_match:
                age = int(age_match.group(1))
                print(f" Âge détecté: {age}")
                
                if 1 <= age <= 120:
                    self.context['age'] = age
                    print(f" Âge validé et sauvegardé: {age}")
                    
                    print("\n LANCEMENT DU DIAGNOSTIC COMPLET...")
                    print(f"   Symptômes: {self.context['symptom_text']}")
                    print(f"   Âge: {age} ans")
                    
                    try:
                        result = enhanced_predictor.predict_with_full_context(
                            symptoms_text=self.context['symptom_text'],
                            detected_symptoms=self.context['detected_symptoms'],
                            symptoms_vector=None
                        )
                        
                        print(" Prédiction obtenue !")
                        print(f"   Diagnostic: {result['final_diagnosis']}")
                        print(f"   Confiance: {result['confidence']}%")
                        print(f"   Urgence: {result['urgency_level']}")
                        
                        self.context['last_diagnosis'] = result
                        
                        # Construire la réponse avec le menu interactif
                        response = self._build_full_diagnosis_response(result, age)
                        response += self._build_interactive_menu()
                        
                        self.state = "diagnosed"
                        print(f" État changé vers: {self.state}")
                        
                        try:
                            diagnosis_data = self.get_diagnosis_data()
                            self.save_conversation_with_diagnosis(msg, response, diagnosis_data)
                        except Exception as save_err:
                            print(f" Erreur sauvegarde diagnostic (non bloquante): {save_err}")
                        
                        return response

                    except Exception as e:
                        print(f" ERREUR lors du diagnostic: {e}")
                        import traceback
                        traceback.print_exc()
                        
                        self.state = "diagnosed"
                        
                        response = (
                            f" Merci ! Vous avez {age} ans.\n\n"
                            f" **Une erreur est survenue lors du diagnostic complet.**\n\n"
                            f" Symptômes enregistrés : {self.context['symptom_text']}\n"
                            f"👤 Âge : {age} ans\n\n"
                            f" Je vous recommande de consulter un médecin rapidement.\n\n"
                            f" En cas d'urgence, appelez le 15 ou le 18."
                        )
                        response += self._build_interactive_menu()
                        
                        try:
                            self.save_conversation_with_diagnosis(msg, response)
                        except Exception as save_err:
                            print(f" Erreur sauvegarde (non bloquante): {save_err}")
                        
                        return response
                else:
                    print(f" Âge invalide: {age}")
                    response = (
                        f" L'âge **{age}** ne semble pas valide.\n\n"
                        f"Veuillez entrer un âge entre 1 et 120 ans.\n"
                        f"_(Exemple: 35 ans ou simplement 35)_"
                    )
                    
                    try:
                        self.save_conversation_with_diagnosis(msg, response)
                    except Exception as save_err:
                        print(f" Erreur sauvegarde (non bloquante): {save_err}")
                    
                    return response
            else:
                print(" Aucun nombre détecté dans le message")
                response = (
                    " Je n'ai pas compris votre âge.\n\n"
                    "Pouvez-vous me le donner clairement ?\n"
                    "_(Exemple: 42 ans ou simplement 42)_"
                )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                return response

        # ==================== ÉTAT 3 : DÉJÀ DIAGNOSTIQUÉ - GESTION DU MENU ====================
        elif self.state == "diagnosed":
            print(" Utilisateur déjà diagnostiqué - Traitement du menu")
            
            # Détection du choix du menu par numéro
            if msg in ['1', '01', 'un', 'une'] or 'option 1' in lower_msg or 'choix 1' in lower_msg:
                # OPTION 1 : Ajouter d'autres symptômes
                response = (
                    " **Parfait ! Nouvelle analyse en cours...**\n\n"
                    " Décrivez-moi vos nouveaux symptômes en détail.\n"
                    "Je vais effectuer une analyse complète."
                )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                print("🔄 Redémarrage de l'analyse...")
                self.reset_conversation()
                return response
            
            elif msg in ['2', '02', 'deux'] or 'option 2' in lower_msg or 'choix 2' in lower_msg:
                # OPTION 2 : Prendre rendez-vous
                response = (
                    " **REDIRECTION VERS LA PRISE DE RENDEZ-VOUS**\n\n"
                    "🔗 Vous allez être redirigé vers la page de prise de rendez-vous...\n\n"
                    "**Sur cette page, vous pourrez :**\n"
                    "  • Choisir votre hôpital\n"
                    "  • Sélectionner le type de consultation\n"
                    "  • Choisir la date et l'heure\n"
                    "  • Confirmer votre rendez-vous\n\n"
                    " Votre carnet médical sera automatiquement mis à jour !\n\n"
                    "**🔗 REDIRECT:/rendezvous**"
                )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                return response
            
            elif msg in ['3', '03', 'trois'] or 'option 3' in lower_msg or 'choix 3' in lower_msg:
                # OPTION 3 : Consulter le carnet médical
                response = (
                    " **REDIRECTION VERS VOTRE CARNET MÉDICAL**\n\n"
                    "🔗 Vous allez être redirigé vers votre carnet médical numérique...\n\n"
                    "**Vous y trouverez :**\n"
                    "  • Tous vos diagnostics et analyses\n"
                    "  • Votre historique de rendez-vous\n"
                    "  • Les recommandations médicales\n"
                    "  • Vos statistiques de santé\n"
                    "  • Possibilité de télécharger en PDF\n\n"
                     "**🔗 REDIRECT:/carnet**"
                )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                return response
            
            elif msg in ['4', '04', 'quatre'] or 'option 4' in lower_msg or 'choix 4' in lower_msg:
                # OPTION 4 : Questions sur le diagnostic
                if self.context['last_diagnosis']:
                    diag = self.context['last_diagnosis']
                    response = (
                        " **RAPPEL DE VOTRE DIAGNOSTIC DÉTAILLÉ**\n\n"
                        "="*50 + "\n"
                        f" **Maladie diagnostiquée :** {diag['final_diagnosis']}\n"
                        f" **Niveau de confiance :** {diag['confidence']}%\n"
                        f" **Niveau d'urgence :** {diag['urgency_level'].upper()}\n"
                        f" **Score de risque :** {diag['risk_score']}/10\n\n"
                        " **Recommandations principales :**\n"
                    )
                    
                    for i, rec in enumerate(diag['all_recommendations'][:3], 1):
                        response += f"  {i}. {rec}\n"
                    
                    response += (
                        "\n" + "="*50 + "\n\n"
                        " **Posez-moi vos questions sur ce diagnostic**\n"
                        "Je suis là pour vous aider à mieux comprendre."
                    )
                else:
                    response = (
                        " Je n'ai pas de diagnostic en mémoire.\n\n"
                        "Voulez-vous recommencer une analyse ?"
                    )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                return response
            
            elif msg in ['5', '05', 'cinq'] or 'option 5' in lower_msg or 'choix 5' in lower_msg:
                # OPTION 5 : Recommencer conversation
                response = (
                    "🔄 **CONVERSATION RÉINITIALISÉE**\n\n"
                    " Nous repartons de zéro !\n\n"
                    " Décrivez-moi vos symptômes pour commencer une nouvelle analyse complète."
                )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                print("🔄 Réinitialisation complète de la conversation...")
                self.reset_conversation()
                return response
            
            # elif msg in ['6', '06', 'six'] or 'option 6' in lower_msg or 'choix 6' in lower_msg:
            #     # OPTION 6 : Déconnexion
            #     response = (
            #         "👋 **DÉCONNEXION EN COURS**\n\n"
            #         "✅ Merci d'avoir utilisé MediCare AI !\n\n"
            #         "🔐 Vous allez être déconnecté en toute sécurité...\n\n"
            #         "💙 Prenez soin de vous et n'hésitez pas à revenir !\n\n"
            #         "**🔗REDIRECT:/logout**"
            #     )
                
            #     try:
            #         self.save_conversation_with_diagnosis(msg, response)
            #     except Exception as save_err:
            #         print(f"⚠️ Erreur sauvegarde (non bloquante): {save_err}")
                
            #     return response
            elif msg in ['6', '06', 'six'] or 'option 6' in lower_msg or 'choix 6' in lower_msg:
    # OPTION 6 : Géolocalisation (NOUVELLE)
                response = (
                    "🗺️ **REDIRECTION VERS LA GÉOLOCALISATION**\n\n"
                    "🔗 Vous allez être redirigé vers la carte des hôpitaux...\n\n"
                    "**Vous pourrez :**\n"
                    "  • Voir votre position actuelle\n"
                    "  • Trouver les hôpitaux à proximité\n"
                    "  • Obtenir les itinéraires\n"
                    "  • Voir les infos de contact\n\n"
                    " Activation de la géolocalisation...\n\n"
                    "**🔗 REDIRECT:/localisation**"
                )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                return response

            elif msg in ['7', '07', 'sept'] or 'option 7' in lower_msg or 'choix 7' in lower_msg:
                # OPTION 7 : Déconnexion (ANCIENNEMENT OPTION 6)
                response = (
                    " **DÉCONNEXION EN COURS**\n\n"
                    " Merci d'avoir utilisé MediCare AI !\n\n"
                    " Vous allez être déconnecté en toute sécurité...\n\n"
                    " Prenez soin de vous et n'hésitez pas à revenir !\n\n"
                    "**🔗 REDIRECT:/logout**"
                )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                return response
                        
            
            # Gestion des mots-clés (anciennes options sans numéro)
            elif any(word in lower_msg for word in ['symptôme', 'autre', 'nouveau']):
                response = (
                    " **Nouvelle analyse en cours...**\n\n"
                    " Décrivez-moi vos symptômes."
                )
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except:
                    pass
                self.reset_conversation()
                return response
            
            elif '?' in msg or any(word in lower_msg for word in ['pourquoi', 'comment', 'question']):
                if self.context['last_diagnosis']:
                    diag = self.context['last_diagnosis']
                    response = f" **Rappel :** {diag['final_diagnosis']} (Confiance: {diag['confidence']}%)\n\nQue voulez-vous savoir ?"
                else:
                    response = "Je n'ai pas de diagnostic. Tapez **5** pour recommencer."
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except:
                    pass
                return response
            
            # Message par défaut si aucune option reconnue
            else:
                response = (
                    " **Je n'ai pas compris votre choix.**\n\n"
                    + self._build_interactive_menu()
                )
                
                try:
                    self.save_conversation_with_diagnosis(msg, response)
                except Exception as save_err:
                    print(f" Erreur sauvegarde (non bloquante): {save_err}")
                
                return response

        # État inconnu
        else:
            print(f" État inconnu: {self.state}")
            response = (
                " Une erreur s'est produite. La conversation a été réinitialisée.\n\n"
                "Veuillez décrire vos symptômes pour commencer."
            )
            
            try:
                self.save_conversation_with_diagnosis(msg, response)
            except Exception as save_err:
                print(f" Erreur sauvegarde (non bloquante): {save_err}")
            
            self.reset_conversation()
            return response

    def _build_full_diagnosis_response(self, result, age):
        """Construire la réponse complète du diagnostic"""
        lines = [
            "\n" + "="*70,
            " DIAGNOSTIC MÉDICAL COMPLET ET PERSONNALISÉ",
            "="*70,
            f"\n👤 **Informations patient**",
            f"   • Âge : {age} ans",
            f"   • Symptômes : {self.context['symptom_text']}",
            "",
            "="*70,
            " DIAGNOSTIC PRINCIPAL",
            "="*70,
            f" **Maladie la plus probable : {result['final_diagnosis']}**",
            f" **Niveau de confiance : {result['confidence']}%**",
            f" **Niveau d'urgence : {result['urgency_level'].upper()}**",
            f" **Score de risque : {result['risk_score']}/10**",
            ""
        ]

        if result.get('dataset_hypotheses') and len(result['dataset_hypotheses']) > 0:
            lines.extend([
                "="*70,
                "🧬 AUTRES HYPOTHÈSES POSSIBLES",
                "="*70
            ])
            for i, hyp in enumerate(result['dataset_hypotheses'][:5], 1):
                lines.append(
                    f"{i}. **{hyp['disease']}** → {hyp['confidence']}% "
                    f"({hyp['matching_symptoms']}/{hyp['total_symptoms']} symptômes)"
                )
            lines.append("")

        if result.get('ml_prediction', {}).get('available'):
            ml = result['ml_prediction']
            lines.extend([
                "="*70,
                "🤖 PRÉDICTION IA",
                "="*70,
                f" **Modèle ML : {ml['prediction']}**",
                f" **Confiance : {ml['confidence']}%**",
                ""
            ])

        if result.get('rag_context', {}).get('available'):
            rag_ctx = result['rag_context']
            lines.extend([
                "="*70,
                " CONTEXTE MÉDICAL",
                "="*70
            ])
            context_text = rag_ctx['context'][:400] + "..." if len(rag_ctx['context']) > 400 else rag_ctx['context']
            lines.append(context_text)
            if rag_ctx.get('sources'):
                lines.append("\n **Sources :**")
                for src in rag_ctx['sources'][:3]:
                    lines.append(f"   • {src}")
            lines.append("")

        lines.extend([
            "="*70,
            " RECOMMANDATIONS MÉDICALES",
            "="*70
        ])
        for i, rec in enumerate(result['all_recommendations'][:6], 1):
            lines.append(f"{i}. {rec}")
        lines.append("")

        if result['urgency_level'] == 'grave':
            lines.extend([
                "="*70,
                " URGENCE MÉDICALE",
                "="*70,
                " **APPELEZ LE 15 OU LE 112 IMMÉDIATEMENT**",
                "="*70,
                ""
            ])
        elif result['urgency_level'] == 'modéré':
            lines.extend([
                "="*70,
                " CONSULTATION RECOMMANDÉE SOUS 24-48H",
                "="*70,
                ""
            ])
        else:
            lines.extend([
                "="*70,
                " SITUATION GÉRABLE - SURVEILLANCE RECOMMANDÉE",
                "="*70,
                ""
            ])

        lines.extend([
            "="*70,
            " CARNET MÉDICAL MIS À JOUR",
            "="*70,
            " Ce diagnostic a été sauvegardé",
            "",
            " **Ce diagnostic reste INDICATIF**",
            " **Seul un médecin peut poser un diagnostic officiel**",
            "="*70,
            ""
        ])

        return "\n".join(lines)

    def reset_conversation(self):
        """Réinitialiser la conversation en conservant les infos utilisateur"""
        print("\n🔄 Réinitialisation de la conversation...")
        
        user_email = self.context.get('user_email')
        user_fullname = self.context.get('user_fullname')
        
        self.context = {
            'conversation_history': [],
            'start_time': datetime.now(),
            'last_diagnosis': None,
            'symptom_text': '',
            'detected_symptoms': [],
            'age': None,
            'user_email': user_email,
            'user_fullname': user_fullname
        }
        self.state = "waiting_symptom"
        
        print(" Conversation réinitialisée\n")

    def get_conversation_summary(self):
        """Obtenir un résumé de la conversation"""
        return {
            'state': self.state,
            'symptoms': self.context['symptom_text'],
            'age': self.context['age'],
            'diagnosis': self.context['last_diagnosis'],
            'timestamp': self.context['start_time'].isoformat(),
            'duration_minutes': (datetime.now() - self.context['start_time']).total_seconds() / 60
        }