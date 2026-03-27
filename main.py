from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import secrets
from datetime import datetime, timedelta
from functools import wraps
import sys
from pathlib import Path
# import des nouvelles routes pour l"appel urgence et les uploads de photos
import os
from werkzeug.utils import secure_filename

sys.path.append(str(Path(__file__).parent))

from src.api.database import db
from src.api.auth import auth

from src.chatbot.conversation_manager import ConversationManager
import requests
from threading import Timer
from dotenv import load_dotenv
import os
load_dotenv()

try:
    DB_AVAILABLE = True
except:
    DB_AVAILABLE = False
    print(" Base de données non disponible")

# ==================== CONFIGURATION FLASK ====================
app = Flask(__name__,
            template_folder='frontend/templates',
            static_folder='frontend/static')

app.secret_key = secrets.token_hex(32)
app.permanent_session_lifetime = timedelta(days=7)
CORS(app)

conversations = {}

# ==================== FONCTIONS UTILITAIRES ====================

def ensure_session():
    """Crée une session si elle n'existe pas"""
    if 'session_id' not in session:
        session['session_id'] = secrets.token_hex(16)
    return session['session_id']


def get_conversation(session_id):
    """Récupère ou crée une conversation pour une session avec infos utilisateur"""
    if session_id not in conversations:
        conversations[session_id] = ConversationManager()
        
        # Définir les infos utilisateur si connecté
        user_info = get_current_user_info()
        if user_info:
            conversations[session_id].set_user_info(user_info['email'], user_info['fullname'])
            print(f"👤 ConversationManager initialisé pour {user_info['email']}")
    
    return conversations[session_id]

def login_required(f):
    """Décorateur pour protéger les routes nécessitant authentification"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not auth.is_logged_in():
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated

def get_current_user_info():
    """Récupère les infos complètes de l'utilisateur connecté"""
    if not auth.is_logged_in():
        return None
    
    user_data = auth.get_current_user()
    user = db.get_user_by_email(user_data['email'])
    
    if user:
        return {
            'email': user['email'],
            'fullname': user['fullname'],
            'user_id': str(user['_id'])
        }
    return None


# ==================== FONCTIONS IA AVEC MODE SIMULATION ====================

def simulate_grok_analysis(appt):
    """Simuler l'analyse IA quand l'API Grok échoue"""
    try:
        symptoms = appt.get('message', '').lower()
        disease_type = appt.get('disease_type', 'Consultation générale').lower()
        patient_name = appt.get('fullname', 'Patient')
        
        # Décisions basées sur le type de maladie et les symptômes
        medical_rules = {
            'urgence': {'severity': 'Urgent', 'decision': 'approuvé', 'specialist': 'Médecin urgentiste'},
            'cardiaque': {'severity': 'Urgent', 'decision': 'approuvé', 'specialist': 'Cardiologue'},
            'dentaire': {'severity': 'Modéré', 'decision': 'approuvé', 'specialist': 'Dentiste'},
            'ophtalmologie': {'severity': 'Modéré', 'decision': 'approuvé', 'specialist': 'Ophtalmologue'},
            'gynécologie': {'severity': 'Modéré', 'decision': 'approuvé', 'specialist': 'Gynécologue'},
            'pédiatrie': {'severity': 'Modéré', 'decision': 'approuvé', 'specialist': 'Pédiatre'},
            'dermatologie': {'severity': 'Léger', 'decision': 'approuvé', 'specialist': 'Dermatologue'},
            'orl': {'severity': 'Modéré', 'decision': 'approuvé', 'specialist': 'ORL'}
        }
        
        # Trouver la règle correspondante
        rule = medical_rules.get('générale')  # Par défaut
        for key, value in medical_rules.items():
            if key in disease_type or key in symptoms:
                rule = value
                break
        
        # Diagnostics simulés selon la spécialité
        diagnoses = {
            'urgence': 'Situation nécessitant une prise en charge urgente',
            'cardiaque': 'Bilan cardiaque complet recommandé',
            'dentaire': 'Examen dentaire et détartrage nécessaires',
            'ophtalmologie': 'Consultation ophtalmologique de routine',
            'gynécologie': 'Consultation gynécologique préventive',
            'pédiatrie': 'Suivi pédiatrique standard',
            'dermatologie': 'Examen dermatologique pour diagnostic',
            'orl': 'Consultation ORL pour symptômes décrits',
            'générale': 'Consultation médicale générale recommandée'
        }
        
        diagnosis = diagnoses.get('générale')
        for key, value in diagnoses.items():
            if key in disease_type:
                diagnosis = value
                break
        
        # Commentaire personnalisé
        comments = {
            'approuvé': f"Bonjour {patient_name}, je suis votre docteur. Votre rendez-vous pour {disease_type} est confirmé.",
            'refusé': f"Bonjour {patient_name}, votre cas nécessite une évaluation plus approfondie en urgence.",
            'déplacé': f"Bonjour {patient_name}, nous proposons une nouvelle date pour optimiser votre prise en charge."
        }
        
        # 5% de chance de refuser, 10% de chance de déplacer
        import random
        decision_roll = random.random()
        if decision_roll < 0.05:
            final_decision = 'refusé'
        elif decision_roll < 0.15:
            final_decision = 'déplacé'
            # Proposer une nouvelle date (dans 3-7 jours)
            from datetime import datetime, timedelta
            new_date = (datetime.now() + timedelta(days=random.randint(3, 7))).strftime('%Y-%m-%d')
            new_time = f"{random.randint(8, 16)}:00"
        else:
            final_decision = rule['decision']
            new_date = None
            new_time = None
        
        return {
            'diagnosis': diagnosis,
            'severity': rule['severity'],
            'specialist': rule['specialist'],
            'hospital': appt.get('hospital', 'CHU Yalgado Ouédraogo'),
            'comment': comments.get(final_decision, comments['approuvé']),
            'decision': final_decision,
            'new_date': new_date,
            'new_time': new_time
        }
    
    except Exception as e:
        print(f" Erreur simulation: {e}")
        # Retourner une analyse par défaut en cas d'erreur
        return {
            'diagnosis': 'Consultation médicale nécessaire',
            'severity': 'Modéré',
            'specialist': 'Médecin généraliste',
            'hospital': appt.get('hospital', 'CHU Yalgado Ouédraogo'),
            'comment': f"Bonjour {appt.get('fullname', 'Patient')}, votre rendez-vous est confirmé.",
            'decision': 'approuvé',
            'new_date': None,
            'new_time': None
        }

def send_appointment_notification(appt, ai_data):
    """Envoyer une notification à l'utilisateur suite à l'analyse IA"""
    try:
        user_email = appt.get('user_email')
        patient_name = appt.get('fullname', 'Patient')
        decision = ai_data.get('decision', 'approuvé')
        
        # Créer le message de notification selon la décision
        if decision == 'approuvé':
            notification_type = 'success'
            title = ' Rendez-vous confirmé'
            message = f"Bonjour {patient_name}, votre rendez-vous du {appt.get('date')} à {appt.get('time')} a été confirmé par votre médecin."
        
        elif decision == 'refusé':
            notification_type = 'warning'
            title = ' Rendez-vous refusé'
            message = f"Bonjour {patient_name}, votre rendez-vous nécessite une réévaluation. Veuillez contacter le service médical."
        
        elif decision == 'déplacé':
            notification_type = 'info'
            title = '🔄 Rendez-vous déplacé'
            new_date = ai_data.get('new_date', appt.get('date'))
            new_time = ai_data.get('new_time', appt.get('time'))
            message = f"Bonjour {patient_name}, votre rendez-vous a été déplacé au {new_date} à {new_time}."
        
        else:
            notification_type = 'info'
            title = ' Avis médical'
            message = f"Bonjour {patient_name}, votre medecin a analysé votre cas."
        
        # Ajouter le diagnostic si disponible
        if ai_data.get('diagnosis'):
            message += f" Diagnostic: {ai_data['diagnosis']}"
        
        # Sauvegarder la notification dans la base
        notification_data = {
            'user_email': user_email,
            'type': notification_type,
            'title': title,
            'message': message,
            'appointment_id': str(appt['_id']),
            'created_at': datetime.utcnow(),
            'read': False
        }
        
        # Créer une collection pour les notifications si elle n'existe pas
        if hasattr(db, 'notifications'):
            db.notifications.insert_one(notification_data)
        else:
            # Créer la collection
            db.db['notifications'].insert_one(notification_data)
        
        print(f"   Notification envoyée à {user_email}: {title}")
        
        return True
        
    except Exception as e:
        print(f" Erreur envoi notification: {e}")
        return False

# ==================== ROUTES PAGES WEB ====================

@app.route('/')
def landing():
    """Page d'accueil"""
    if auth.is_logged_in():
        return redirect('/chat')
    return render_template('acceuil.html')


@app.route('/decouvrir')
def decouvrir_page():
    """Page de découverte / présentation"""
    return render_template('decouvrir.html')

@app.route('/login')
def login_page():
    """Page de connexion"""
    if auth.is_logged_in():
        return redirect('/chat')
    return render_template('login.html')

@app.route('/signup')
def signup_page():
    """Page d'inscription"""
    if auth.is_logged_in():
        return redirect('/chat')
    return render_template('signup.html')

@app.route('/logout')
def logout():
    """Déconnexion"""
    auth.logout_user()
    session.clear()
    return redirect('/')

@app.route('/chat')
@login_required
def chat_page():
    """Page chatbot avec message de bienvenue personnalisé"""
    ensure_session()
    user_info = get_current_user_info()
    return render_template('index.html', user=user_info)


@app.route('/rendezvous')
@login_required
def rendezvous_page():
    """Page de prise de rendez-vous avec infos utilisateur"""
    user_info = get_current_user_info()
    return render_template('rendezvous.html', user=user_info)


@app.route('/localisation')
@login_required
def localisation_page():
    """Page de localisation"""
    return render_template('localisation.html')

@app.route('/historique')
@login_required
def historique_page():
    """Page d'historique des conversations"""
    user_info = get_current_user_info()
    return render_template('historique.html', user=user_info)

# Redirections compatibilité
@app.route('/index.html')
def index_html():
    return redirect('/chat')

@app.route('/acceuil.html')
def acceuil_html():
    return redirect('/')

# ==================== API TEST CARNET MÉDICAL ====================

@app.route('/api/test-carnet-update')
@login_required
def test_carnet_update():
    """API de test pour forcer la mise à jour du carnet"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        # Simuler une notification de mise à jour
        notify_medical_record_update(user_info['email'])
        
        return jsonify({
            'success': True,
            'message': 'Notification carnet envoyée avec succès',
            'user_email': user_info['email']
        })
    
    except Exception as e:
        print(f" Erreur /api/test-carnet-update: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
    
    # ==================== API & ROUTES DÉCONNEXION ====================

@app.route('/api/logout', methods=['POST'])
def api_logout():
    """API - Déconnexion de l'utilisateur"""
    try:
        print("\n" + "="*80)
        print(" POST /api/logout")
        
        user_info = get_current_user_info()
        if user_info:
            print(f"👤 Déconnexion de : {user_info['email']}")
        else:
            print(" Aucun utilisateur connecté")
        
        # Déconnexion via le module auth
        auth.logout_user()
        
        # Nettoyer les conversations en mémoire
        session_id = session.get('session_id')
        if session_id and session_id in conversations:
            del conversations[session_id]
            print(f" Conversation {session_id} supprimée de la mémoire")
        
        # Vider complètement la session Flask
        session.clear()
        
        print(" Déconnexion réussie")
        print("="*80 + "\n")
        
        return jsonify({
            'success': True,
            'message': 'Déconnexion réussie'
        }), 200
    
    except Exception as e:
        print(f" Erreur /api/logout: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'Erreur lors de la déconnexion',
            'details': str(e)
        }), 500


@app.route('/acceuil')
def acceuil_redirect():
    """Redirection de /acceuil vers la page d'accueil principale"""
    print("🔀 Redirection /acceuil -> /")
    return redirect('/')

# ==================== API AUTHENTIFICATION ====================

@app.route('/api/signup', methods=['POST'])
def api_signup():
    """API Inscription"""
    try:
        data = request.get_json()
        fullname = data.get('fullname', '').strip()
        email = data.get('email', '').strip().lower()
        phone = data.get('phone', '').strip()
        password = data.get('password', '')

        if not all([fullname, email, phone, password]):
            return jsonify({'success': False, 'error': 'Tous les champs sont obligatoires'}), 400

        if len(fullname) < 3:
            return jsonify({'success': False, 'error': 'Nom trop court'}), 400

        if not auth.validate_email(email):
            return jsonify({'success': False, 'error': 'Email invalide'}), 400

        if not auth.validate_phone(phone):
            return jsonify({'success': False, 'error': 'Numéro invalide'}), 400

        is_valid, msg = auth.validate_password(password)
        if not is_valid:
            return jsonify({'success': False, 'error': msg}), 400

        if db.users.find_one({'email': email}):
            return jsonify({'success': False, 'error': 'Cet email est déjà utilisé'}), 400

        user_doc = {
            'email': email,
            'password': auth.hash_password(password),
            'fullname': fullname,
            'phone': phone,
            'created_at': datetime.utcnow(),
           
            'last_login': None,
            'is_active': True,
            'role': 'patient',
            'profile_completed': False
        }

        result = db.users.insert_one(user_doc)

        return jsonify({
            'success': True,
            'message': 'Compte créé avec succès !'
        }), 201

    except Exception as e:
        print(f" ERREUR SIGNUP: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500
    
    
    

@app.route('/api/login', methods=['POST'])
def api_login():
    """API Connexion"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email or not password:
            return jsonify({'success': False, 'error': 'Email et mot de passe requis'}), 400

        user = db.users.find_one({'email': email})
        
        if not user or not auth.verify_password(password, user['password']):
            return jsonify({'success': False, 'error': 'Email ou mot de passe incorrect'}), 401

        if not user.get('is_active', True):
            return jsonify({'success': False, 'error': 'Compte désactivé'}), 403

        # Connexion réussie
        auth.login_user(str(user['_id']), user['email'], user['fullname'])
        
        db.users.update_one(
            {'_id': user['_id']},
            {'$set': {'last_login': datetime.utcnow()}}
           
        )

        return jsonify({
            'success': True,
            'message': 'Connexion réussie !',
            'user': {
                'name': user['fullname'],
                'email': user['email']
            }
        })

    except Exception as e:
        print(f" ERREUR LOGIN: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500


# ==================== MODIFICATION API /api/me ====================

@app.route('/api/me')
def api_me():
    """API - Informations utilisateur connecté (avec photo)"""
    if not auth.is_logged_in():
        return jsonify({'logged_in': False})
    
    user_info = get_current_user_info()
    user = db.get_user_by_email(user_info['email'])
    
    return jsonify({
        'logged_in': True,
        'user': {
            'name': user_info['fullname'],
            'email': user_info['email'],
            'photo': user.get('photo', '') if user else ''
        }
    })
    
# ==================== API STATISTIQUES MÉDICALES ====================

@app.route('/api/medical-stats')
@login_required
def get_medical_stats():
    """API - Récupérer les statistiques médicales de l'utilisateur"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        stats = db.get_user_medical_stats(user_info['email'])
        
        return jsonify({
            'success': True,
            'stats': stats
        })
    
    except Exception as e:
        print(f" Erreur /api/medical-stats: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500


# ==================== API CHATBOT AVEC INTÉGRATION CARNET MÉDICAL ====================

@app.route('/api/chat', methods=['POST'])
def chat():
    """API chatbot avec sauvegarde automatique et intégration carnet médical"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'success': False, 'error': 'Message vide'}), 400
        
        # Récupérer infos utilisateur
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        session_id = ensure_session()
        manager = get_conversation(session_id)
        
        # 🔄 IMPORTANT: Définir les infos utilisateur dans le manager
        manager.set_user_info(user_info['email'], user_info['fullname'])
        
        # 1. TRAITER LE MESSAGE AVEC LE NOUVEAU SYSTÈME
        bot_response = manager.process_message(user_message)
        
        context = manager.context
        diagnosis_data = context.get('last_diagnosis')
        
        # 2. PRÉPARER LA RÉPONSE
        response_data = {
            'success': True,
            'response': bot_response,
            'state': manager.state,
            'context': {
                'age': context.get('age'),
                'symptom_text': context.get('symptom_text'),
            },
            'user': {
                'fullname': user_info['fullname'],
                'email': user_info['email']
            }
        }
        
        # 3. AJOUTER LES DONNÉES DE DIAGNOSTIC POUR LE CARNET
        if diagnosis_data:
            response_data['diagnosis'] = {
                'diagnosis': diagnosis_data.get('final_diagnosis'),
                'confidence': diagnosis_data.get('confidence', 0),
                'top3': diagnosis_data.get('dataset_hypotheses', [])[:3],
                'urgency_level': diagnosis_data.get('urgency_level', 'Modéré'),
                'risk_score': diagnosis_data.get('risk_score', 0),
                'recommendation': diagnosis_data.get('all_recommendations', [''])[0],
                'has_diagnosis': True,
                'carnet_updated': True  # Indicateur pour le frontend
            }
            
            # 🔔 Envoyer une notification snackbar pour le carnet
            response_data['notification'] = {
                'type': 'info',
                'message': '📋 Votre carnet médical a été mis à jour !',
                'action_url': '/carnet'
            }
        else:
            response_data['diagnosis'] = {'has_diagnosis': False}
        
        return jsonify(response_data)
    
    except Exception as e:
        print(f" Erreur /api/chat: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500

@app.route('/api/reset', methods=['POST'])
def reset():
    """Réinitialiser la conversation"""
    try:
        session_id = session.get('session_id')
        
        if session_id and session_id in conversations:
            conversations[session_id].reset_conversation()
        
        # Créer une nouvelle session
        session['session_id'] = secrets.token_hex(16)
        
        return jsonify({'success': True, 'message': 'Conversation réinitialisée'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== API HISTORIQUE ====================

@app.route('/api/history/sessions', methods=['GET'])
@app.route('/api/history/sessions', methods=['GET'])
@login_required
def get_user_sessions():
    """Récupérer toutes les sessions de l'utilisateur"""
    try:
        print("\n" + "="*80)
        print(" GET /api/history/sessions")
        
        user_info = get_current_user_info()
        if not user_info:
            print(" Utilisateur non authentifié")
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        print(f"👤 Utilisateur : {user_info['email']}")
        
        # Pipeline MongoDB d'agrégation
        pipeline = [
            {'$match': {'user_email': user_info['email']}},
            {'$sort': {'timestamp': 1}},
            {'$group': {
                '_id': '$session_id',
                'user_fullname': {'$first': '$user_fullname'},
                'first_message': {'$first': '$message'},
                'start_date': {'$first': '$timestamp'},
                'last_date': {'$last': '$timestamp'},
                'message_count': {'$sum': 1}
            }},
            {'$sort': {'start_date': -1}}
        ]
        
        sessions = list(db.user_conversations.aggregate(pipeline))
        
        print(f"📊 {len(sessions)} sessions trouvées")
        
        # Formater
        formatted_sessions = []
        for s in sessions:
            formatted_sessions.append({
                'session_id': str(s['_id']),
                'user_fullname': s.get('user_fullname', 'Utilisateur'),
                'first_message': s.get('first_message', ''),
                'start_date': s['start_date'].isoformat() if s.get('start_date') else None,
                'last_date': s['last_date'].isoformat() if s.get('last_date') else None,
                'message_count': s.get('message_count', 0)
            })
        
        print(f" Retour de {len(formatted_sessions)} sessions")
        print("="*80 + "\n")
        
        return jsonify({
            'success': True,
            'sessions': formatted_sessions,
            'user': {
                'fullname': user_info['fullname'],
                'email': user_info['email']
            }
        }), 200
    
    except Exception as e:
        print(f" ERREUR /api/history/sessions : {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'sessions': []
        }), 200

@app.route('/api/history/session/<session_id>', methods=['GET'])
@login_required
def get_session_detail(session_id):
    """Récupérer tous les messages d'une session spécifique"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        messages = db.get_session_messages(session_id)
        
        # Vérifier que la session appartient à l'utilisateur
        if messages and messages[0]['user_email'] != user_info['email']:
            return jsonify({'success': False, 'error': 'Accès non autorisé'}), 403
        
        return jsonify({
            'success': True,
            'messages': messages,
            'session_id': session_id
        })
    
    except Exception as e:
        print(f" Erreur /api/history/session: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500

@app.route('/api/history/session/<session_id>', methods=['DELETE'])
@login_required
def delete_session_history(session_id):
    """Supprimer une session complète"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        result = db.delete_session(session_id, user_info['email'])
        
        return jsonify(result)
    
    except Exception as e:
        print(f" Erreur /api/history/delete: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500

@app.route('/api/appointment', methods=['POST'])
def save_appointment():
    """Enregistrer un rendez-vous avec infos utilisateur"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        data = request.json
        
        # Validation basique
        required_fields = ['fullname', 'phone', 'disease_type', 'hospital', 'date', 'time']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ manquant: {field}'}), 400
        
        # Sauvegarder le RDV avec l'email utilisateur
        appointment_id = db.save_appointment(
            user_email=user_info['email'],
            user_fullname=user_info['fullname'],
            appointment_data=data
        )
        
        if appointment_id:
            return jsonify({
                'success': True,
                'message': 'Rendez-vous confirmé avec succès !',
                'appointment_id': appointment_id
            })
        else:
            return jsonify({'success': False, 'error': 'Erreur lors de la sauvegarde'}), 500

    except Exception as e:
        print(f" Erreur /api/appointment: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500
    
    # nouvelle api get pour recuperer le nom de l"user 
    
@app.route('/api/appointments', methods=['GET'])
@login_required
def get_appointments():
    """Récupérer tous les rendez-vous de l'utilisateur connecté"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        appointments = db.get_user_appointments(user_info['email'])
        
        return jsonify({
            'success': True,
            'appointments': appointments,
            'count': len(appointments)
        })
    
    except Exception as e:
        print(f" Erreur /api/appointments: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500
    
    # Ajoute cette route de debug temporaire dans main.py
@app.route('/api/debug/conversations')
@login_required
def debug_conversations():
    user_info = get_current_user_info()
    
    # Récupérer TOUS les messages de l'utilisateur
    all_messages = list(db.user_conversations.find({
        'user_email': user_info['email']
    }).limit(10))
    
    # Formater pour affichage
    formatted = []
    for msg in all_messages:
        formatted.append({
            'session_id': msg.get('session_id'),
            'message': msg.get('message')[:50],
            'timestamp': str(msg.get('timestamp'))
        })
    
    return jsonify({
        'success': True,
        'count': len(formatted),
        'messages': formatted
    })
    
   # ==================== ROUTES DASHBOARD (À AJOUTER DANS main.py) ====================

@app.route('/dashboard')
@login_required
def dashboard_page():
    """Page dashboard (admin/stats)"""
    user_info = get_current_user_info()
    return render_template('dashboard.html', user=user_info)


@app.route('/api/test-json')
def test_json():
    """Route de test pour vérifier que JSON fonctionne"""
    return jsonify({
        'success': True,
        'message': 'JSON fonctionne !',
        'test': 123
    })


# ==================== API DASHBOARD ====================


@app.route('/api/dashboard/stats/overview', methods=['GET'])
@login_required
def dashboard_stats_overview():
    """Statistiques globales pour le dashboard"""
    try:
        print("\n" + "="*80)
        print("📊 GET /api/dashboard/stats/overview")
        
        # Récupérer les comptages
        total_users = db.get_total_users()
        total_conversations = db.get_total_conversations()
        total_messages = db.get_total_messages()
        total_appointments = db.get_total_appointments()
        
        stats = {
            'total_users': total_users,
            'total_conversations': total_conversations,
            'total_messages': total_messages,
            'total_appointments': total_appointments
        }
        
        print(f"📈 Stats calculées : {stats}")
        print("="*80 + "\n")
        
        return jsonify({
            'success': True,
            'stats': stats
        }), 200
    
    except Exception as e:
        print(f" ERREUR dashboard_stats_overview : {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'stats': {
                'total_users': 0,
                'total_conversations': 0,
                'total_messages': 0,
                'total_appointments': 0
            }
        }), 200  # Retourner 200 même en cas d'erreur pour que le frontend ne plante pas



@app.route('/api/dashboard/stats/messages', methods=['GET'])
@login_required
def dashboard_stats_messages():
    """Messages par période"""
    try:
        period = request.args.get('period', 'day')
        
        print("\n" + "="*80)
        print(f"📊 GET /api/dashboard/stats/messages?period={period}")
        
        # Récupérer directement depuis MongoDB
        messages = list(db.user_conversations.find({}))
        
        print(f"📨 {len(messages)} messages trouvés dans la BD")
        
        # Grouper par période
        from collections import defaultdict
        grouped = defaultdict(int)
        
        for msg in messages:
            timestamp = msg.get('timestamp')
            if not timestamp:
                continue
            
            # Formater selon la période
            if period == 'day':
                key = timestamp.strftime('%Y-%m-%d')
            elif period == 'week':
                key = timestamp.strftime('%Y-W%U')
            elif period == 'month':
                key = timestamp.strftime('%Y-%m')
            else:
                key = timestamp.strftime('%Y-%m-%d')
            
            grouped[key] += 1
        
        # Convertir en liste triée
        data = [{'period': k, 'count': v} for k, v in sorted(grouped.items())]
        
        # Limiter aux 30 dernières périodes
        data = data[-30:]
        
        print(f"📊 {len(data)} périodes retournées")
        for item in data[:5]:  # Afficher les 5 premières
            print(f"  → {item['period']}: {item['count']} messages")
        print("="*80 + "\n")
        
        return jsonify({
            'success': True,
            'data': data
        }), 200
    
    except Exception as e:
        print(f" ERREUR dashboard_stats_messages : {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'data': []
        }), 200


@app.route('/api/dashboard/stats/appointments', methods=['GET'])
@login_required
def dashboard_stats_appointments():
    """Rendez-vous par période"""
    try:
        period = request.args.get('period', 'day')
        
        print("\n" + "="*80)
        print(f"📅 GET /api/dashboard/stats/appointments?period={period}")
        
        # Récupérer directement depuis MongoDB
        appointments = list(db.appointments.find({}))
        
        print(f"📅 {len(appointments)} rendez-vous trouvés dans la BD")
        
        # Grouper par période
        from collections import defaultdict
        grouped = defaultdict(int)
        
        for appt in appointments:
            created_at = appt.get('created_at')
            if not created_at:
                continue
            
            # Formater selon la période
            if period == 'day':
                key = created_at.strftime('%Y-%m-%d')
            elif period == 'week':
                key = created_at.strftime('%Y-W%U')
            elif period == 'month':
                key = created_at.strftime('%Y-%m')
            else:
                key = created_at.strftime('%Y-%m-%d')
            
            grouped[key] += 1
        
        # Convertir en liste triée
        data = [{'period': k, 'count': v} for k, v in sorted(grouped.items())]
        
        # Limiter aux 30 dernières périodes
        data = data[-30:]
        
        print(f"📊 {len(data)} périodes retournées")
        for item in data[:5]:  # Afficher les 5 premières
            print(f"  → {item['period']}: {item['count']} RDV")
        print("="*80 + "\n")
        
        return jsonify({
            'success': True,
            'data': data
        }), 200
    
    except Exception as e:
        print(f"❌ ERREUR dashboard_stats_appointments : {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'data': []
        }), 200




@app.route('/api/dashboard/users', methods=['GET'])
@login_required
def dashboard_users():
    """Liste des utilisateurs avec statistiques"""
    try:
        print("\n" + "="*80)
        print("👥 GET /api/dashboard/users")
        
        # Récupérer tous les utilisateurs
        users = list(db.users.find({}))
        
        print(f"👥 {len(users)} utilisateurs trouvés")
        
        users_stats = []
        
        for user in users:
            email = user.get('email')
            
            if not email:
                continue
            
            # Compter les messages
            message_count = db.user_conversations.count_documents({'user_email': email})
            
            # Compter les sessions
            sessions = db.user_conversations.distinct('session_id', {'user_email': email})
            session_count = len(sessions)
            
            # Compter les RDV
            appointment_count = db.appointments.count_documents({'user_email': email})
            
            # Formater les dates
            created_at = user.get('created_at')
            if created_at:
                created_at_str = created_at.isoformat()
            else:
                created_at_str = 'N/A'
            
            last_login = user.get('last_login')
            if last_login:
                last_login_str = last_login.isoformat()
            else:
                last_login_str = 'Jamais'
            
            users_stats.append({
                '_id': str(user.get('_id', '')),
                'email': email,
                'fullname': user.get('fullname', 'N/A'),
                'created_at': created_at_str,
                'last_login': last_login_str,
                'message_count': message_count,
                'session_count': session_count,
                'appointment_count': appointment_count
            })
        
        print(f"✅ {len(users_stats)} utilisateurs avec stats")
        print("="*80 + "\n")
        
        return jsonify({
            'success': True,
            'users': users_stats
        }), 200
    
    except Exception as e:
        print(f" ERREUR dashboard_users : {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'users': []
        }), 200




@app.route('/api/dashboard/activity', methods=['GET'])
@login_required
def dashboard_activity():
    """Activité récente"""
    try:
        limit = int(request.args.get('limit', 10))
        
        print("\n" + "="*80)
        print(f" GET /api/dashboard/activity?limit={limit}")
        
        # Derniers messages
        messages = list(
            db.user_conversations.find({})
            .sort('timestamp', -1)
            .limit(limit)
        )
        
        # Derniers rendez-vous
        appointments = list(
            db.appointments.find({})
            .sort('created_at', -1)
            .limit(limit)
        )
        
        activity = []
        
        # Ajouter les messages
        for msg in messages:
            timestamp = msg.get('timestamp')
            if timestamp:
                activity.append({
                    'type': 'message',
                    'user': msg.get('user_fullname', 'N/A'),
                    'content': msg.get('message', '')[:100] + '...',
                    'timestamp': timestamp.isoformat()
                })
        
        # Ajouter les rendez-vous
        for appt in appointments:
            created_at = appt.get('created_at')
            if created_at:
                activity.append({
                    'type': 'appointment',
                    'user': appt.get('user_fullname', 'N/A'),
                    'content': f"{appt.get('disease_type', 'N/A')} à {appt.get('hospital', 'N/A')}",
                    'timestamp': created_at.isoformat()
                })
        
        # Trier par timestamp
        activity.sort(key=lambda x: x['timestamp'], reverse=True)
        
        # Limiter
        activity = activity[:limit]
        
        print(f"✅ {len(activity)} activités récupérées")
        print("="*80 + "\n")
        
        return jsonify({
            'success': True,
            'activity': activity
        }), 200
    
    except Exception as e:
        print(f" ERREUR dashboard_activity : {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'activity': []
        }), 200
    
    
    # routes api pour les alertes et notifications de rendez vous:
@app.route('/api/notifications/upcoming', methods=['GET'])
@login_required
def get_upcoming_appointments():
    """Récupérer les rendez-vous proches avec niveau d'urgence"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        from datetime import timedelta
        
        appointments = db.get_user_appointments(user_info['email'])
        now = datetime.now()
        
        notifications = []
        
        for appt in appointments:
            # Créer un datetime à partir de la date et heure du RDV
            appt_datetime = datetime.strptime(f"{appt['date']} {appt['time']}", "%Y-%m-%d %H:%M")
            
            # Calculer la différence en heures
            time_diff = (appt_datetime - now).total_seconds() / 3600
            
            # Ignorer les RDV passés
            if time_diff < 0:
                continue
            
            # Déterminer l'urgence
            if time_diff <= 2:  # Moins de 2h
                urgency = 'critical'  # Rouge
                message = f"🚨 URGENT : Rendez-vous dans {int(time_diff * 60)} minutes !"
            elif time_diff <= 24:  # Moins de 24h
                urgency = 'high'  # Jaune
                message = f"⚠️ Rendez-vous dans {int(time_diff)} heures"
            elif time_diff <= 72:  # Moins de 3 jours
                urgency = 'medium'  # Orange
                hours_left = int(time_diff)
                days = hours_left // 24
                hours = hours_left % 24
                message = f"📅 Rendez-vous dans {days}j {hours}h"
            else:
                continue  # Ne pas notifier si > 3 jours
            
            notifications.append({
                'id': appt['_id'],
                'urgency': urgency,
                'message': message,
                'time_diff_hours': time_diff,
                'appointment': {
                    'date': appt['date'],
                    'time': appt['time'],
                    'hospital': appt['hospital'],
                    'disease_type': appt['disease_type'],
                    'doctor': appt.get('doctor', '')
                }
            })
        
        return jsonify({
            'success': True,
            'notifications': notifications,
            'count': len(notifications)
        })
    
    except Exception as e:
        print(f" Erreur /api/notifications/upcoming: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500
    
    
    



@app.route('/notifications')
@login_required
def notifications_page():
    """Page des notifications"""
    user_info = get_current_user_info()
    return render_template('notifications.html', user=user_info)
    
    
    

# ==================== UTILITAIRES ====================

@app.route('/api/health', methods=['GET'])
def health():
    """État du serveur"""
    return jsonify({
        'success': True,
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'active_sessions': len(conversations),
        'database': 'available' if DB_AVAILABLE else 'unavailable'
    })

# ==================== ERREURS ====================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'error': 'Route non trouvée'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'success': False, 'error': 'Erreur serveur'}), 500


# nouvelle routes pour l"appel urgence et les chargements de photos et consors

# Configuration pour l'upload de photos
UPLOAD_FOLDER = 'frontend/static/uploads/profiles'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Créer le dossier s'il n'existe pas
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ==================== ROUTES PROFIL ====================

@app.route('/profile')
@login_required
def profile_page():
    """Page profil utilisateur"""
    user_info = get_current_user_info()
    return render_template('profile.html', user=user_info)


@app.route('/api/profile', methods=['GET'])
@login_required
def get_profile():
    """API - Récupérer le profil complet avec stats"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        profile_data = db.get_user_profile_with_stats(user_info['email'])
        
        if profile_data:
            return jsonify({
                'success': True,
                'user': profile_data
            })
        else:
            return jsonify({'success': False, 'error': 'Profil non trouvé'}), 404
    
    except Exception as e:
        print(f" Erreur /api/profile: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500


@app.route('/api/profile/update', methods=['POST'])
@login_required
def update_profile():
    """API - Mettre à jour le profil"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        data = request.json
        field = data.get('field')
        value = data.get('value', '').strip()
        
        if not field or not value:
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        result = db.update_user_profile(user_info['email'], field, value)
        
        # Si l'email a été changé, mettre à jour la session
        if result.get('success') and field == 'email':
            session['user_email'] = value
        
        return jsonify(result)
    
    except Exception as e:
        print(f" Erreur /api/profile/update: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500


@app.route('/api/profile/upload-photo', methods=['POST'])
@login_required
def upload_photo():
    """API - Upload photo de profil"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        if 'photo' not in request.files:
            return jsonify({'success': False, 'error': 'Aucune photo fournie'}), 400
        
        file = request.files['photo']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Aucune photo sélectionnée'}), 400
        
        if file and allowed_file(file.filename):
            # Générer un nom unique
            filename = secure_filename(f"{user_info['user_id']}_{secrets.token_hex(8)}.{file.filename.rsplit('.', 1)[1].lower()}")
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            
            # Sauvegarder le fichier
            file.save(filepath)
            
            # URL de la photo
            photo_url = f"/static/uploads/profiles/{filename}"
            
            # Mettre à jour dans la base de données
            result = db.update_user_photo(user_info['email'], photo_url)
            
            if result.get('success'):
                return jsonify({
                    'success': True,
                    'photo_url': photo_url
                })
            else:
                return jsonify(result), 500
        
        return jsonify({'success': False, 'error': 'Format de fichier non autorisé'}), 400
    
    except Exception as e:
        print(f" Erreur /api/profile/upload-photo: {e}")
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500


# ==================== ROUTES URGENCE ====================

@app.route('/urgence')
@login_required
def urgence_page():
    """Page d'urgence"""
    user_info = get_current_user_info()
    return render_template('urgence.html', user=user_info)


# ==================== ROUTES APPEL DOCTEUR ====================

@app.route('/appeler-docteur')
@login_required
def appeler_docteur_page():
    """Page appel docteur"""
    user_info = get_current_user_info()
    return render_template('appeler_docteur.html', user=user_info)




# ==================== IA MÉDICALE  ====================



# Configuration Grok
GROK_API_KEY = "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"
GROK_API_URL = "https://api.x.ai/v1/chat/completions"

def call_grok_api(prompt):
    """Appeler l'API Grok pour obtenir un avis médical - VERSION CORRIGÉE"""
    try:
        # Vérifier que la clé API est valide
        if not GROK_API_KEY or GROK_API_KEY == os.getenv('GROQ_API_KEY'):
            print(" Clé API non configurée ou invalide")
            return None
        
        headers = {
            "Authorization": f"Bearer {GROK_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "grok-beta",
            "messages": [
                {
                    "role": "system",
                    "content": "Tu es un médecin burkinabè expérimenté. Réponds en français avec le format demandé."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 800,
            "stream": False
        }
        
        print(f"🔗 Appel API ... (prompt: {len(prompt)} caractères)")
        
        response = requests.post(GROK_API_URL, headers=headers, json=payload, timeout=30)
        
        # Debug de la réponse
        print(f"📡 Statut HTTP: {response.status_code}")
        
        if response.status_code == 401:
            print(" Erreur 401: Clé API invalide")
            return None
        elif response.status_code == 429:
            print(" Erreur 429: Quota dépassé")
            return None
        elif response.status_code != 200:
            print(f" Erreur API: {response.status_code} - {response.text}")
            return None
        
        data = response.json()
        
        if 'choices' not in data or len(data['choices']) == 0:
            print(" Format de réponse invalide")
            return None
            
        return data['choices'][0]['message']['content'].strip()
    
    except requests.exceptions.Timeout:
        print(" Timeout API (30s dépassées)")
        return None
    except Exception as e:
        print(f" Erreur API: {e}")
        return None
    
def extract_medical_info(ai_text):
    """Extraire les informations structurées de la réponse Grok - VERSION CORRIGÉE"""
    try:
        info = {
            'diagnosis': None,
            'severity': 'Modéré',
            'specialist': 'Médecin généraliste',
            'hospital': None,
            'comment': None,
            'decision': 'approuvé',
            'new_date': None,
            'new_time': None
        }
        
        if not ai_text:
            return info
            
        lines = ai_text.split('\n')
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # DIAGNOSTIC
            if 'diagnostic:' in line_lower or 'diagnostic :' in line_lower:
                info['diagnosis'] = line.split(':', 1)[1].strip() if ':' in line else line.replace('DIAGNOSTIC:', '').replace('diagnostic:', '').strip()
            
            # GRAVITÉ
            elif 'gravité:' in line_lower or 'gravite:' in line_lower or 'gravité :' in line_lower:
                severity_text = line.split(':', 1)[1].strip().lower() if ':' in line else line.replace('GRAVITÉ:', '').replace('gravité:', '').strip().lower()
                if 'urgent' in severity_text or 'grave' in severity_text:
                    info['severity'] = 'Urgent'
                elif 'léger' in severity_text or 'leger' in severity_text or 'faible' in severity_text:
                    info['severity'] = 'Léger'
                else:
                    info['severity'] = 'Modéré'
            
            # SPÉCIALISTE
            elif 'spécialiste' in line_lower or 'specialiste' in line_lower:
                info['specialist'] = line.split(':', 1)[1].strip() if ':' in line else line.replace('SPÉCIALISTE RECOMMANDÉ:', '').replace('spécialiste recommandé:', '').strip()
            
            # HÔPITAL
            elif 'hôpital' in line_lower or 'hopital' in line_lower:
                info['hospital'] = line.split(':', 1)[1].strip() if ':' in line else line.replace('HÔPITAL CONSEILLÉ:', '').replace('hôpital conseillé:', '').strip()
            
            # CONSEIL/COMMENTAIRE
            elif 'conseil' in line_lower or 'commentaire' in line_lower:
                info['comment'] = line.split(':', 1)[1].strip() if ':' in line else line.replace('CONSEIL AU PATIENT:', '').replace('conseil au patient:', '').strip()
            
            # DÉCISION
            elif 'décision:' in line_lower or 'decision:' in line_lower or 'décision :' in line_lower:
                decision_text = line.split(':', 1)[1].strip().lower() if ':' in line else line.replace('DÉCISION:', '').replace('décision:', '').strip().lower()
                if 'refus' in decision_text or 'annul' in decision_text:
                    info['decision'] = 'refusé'
                elif 'déplac' in decision_text or 'replac' in decision_text or 'report' in decision_text:
                    info['decision'] = 'déplacé'
                else:
                    info['decision'] = 'approuvé'
            
            # NOUVELLE DATE
            elif 'nouvelle date' in line_lower or 'new date' in line_lower:
                info['new_date'] = line.split(':', 1)[1].strip() if ':' in line else line.replace('NOUVELLE DATE:', '').replace('nouvelle date:', '').strip()
            
            # NOUVELLE HEURE
            elif 'nouvelle heure' in line_lower or 'new time' in line_lower:
                info['new_time'] = line.split(':', 1)[1].strip() if ':' in line else line.replace('NOUVELLE HEURE:', '').replace('nouvelle heure:', '').strip()
        
        # Nettoyer les valeurs
        for key in info:
            if info[key] == '':
                info[key] = None
        
        return info
    
    except Exception as e:
        print(f" Erreur extract_medical_info: {e}")
        # Retourner des valeurs par défaut en cas d'erreur
        return {
            'diagnosis': 'Analyse médicale en cours',
            'severity': 'Modéré',
            'specialist': 'Médecin généraliste',
            'hospital': None,
            'comment': 'Le médecin analyse votre cas.',
            'decision': 'approuvé',
            'new_date': None,
            'new_time': None
        }


@app.route('/api/ai/review-appointments', methods=['GET'])
def ai_review_pending_appointments():
    """Médecin Virtuel analyse automatiquement les RDV en attente - VERSION SIMULATION"""
    try:
        print("\n" + "="*80)
        print(" ANALYSE par notre modèle IA DES RENDEZ-VOUS EN ATTENTE ")
        print("="*80)
        
        pending = db.get_pending_appointments()
        print(f" {len(pending)} rendez-vous à analyser")
        
        reviewed_count = 0
        
        for appt in pending:
            patient_name = appt.get('fullname', 'Patient')
            print(f"\n Analyse du RDV de {patient_name}...")
            
            # D'abord essayer l'API Grok
            symptoms = appt.get('message', '').strip()
            disease_type = appt.get('disease_type', 'Consultation générale')
            doctor_name = appt.get('doctor', 'Docteur')
            hospital = appt.get('hospital', 'Non précisé')
            rdv_date = appt.get('date', 'Non précisé')
            rdv_time = appt.get('time', 'Non précisé')
            
            if not symptoms:
                symptoms = f"Consultation pour {disease_type}"
            
            prompt = f"""
Tu es le Dr. {doctor_name}, un médecin burkinabè expérimenté et bienveillant.

Un patient nommé {patient_name} a pris rendez-vous pour le {rdv_date} à {rdv_time} à l'hôpital {hospital}.

MOTIF DE LA CONSULTATION : {disease_type}

SYMPTÔMES DÉCRITS PAR LE PATIENT :
"{symptoms}"

En tant que Dr. {doctor_name}, donne ton avis médical en français avec ce format EXACT :

DIAGNOSTIC: [ton diagnostic probable basé sur les symptômes]
GRAVITÉ: Léger / Modéré / Urgent
SPÉCIALISTE RECOMMANDÉ: [ex: Cardiologue, Pédiatre, ORL, Pneumologue...]
HÔPITAL CONSEILLÉ À OUAGADOUGOU: [ex: CHU Yalgado Ouédraogo, Hôpital Charles de Gaulle, CHU Bogodogo...]
DÉCISION: approuvé / refusé / déplacé
NOUVELLE DATE: [si déplacé, propose une date format YYYY-MM-DD]
NOUVELLE HEURE: [si déplacé, propose une heure format HH:MM]
CONSEIL AU PATIENT: [phrase rassurante et claire en tant que Dr. {doctor_name}]
"""
            
            ai_response = call_grok_api(prompt)
            
            if ai_response:
                print(f"   Réponse reçue")
                ai_data = extract_medical_info(ai_response)
            else:
                print(f"   Échec, utilisation de la simulation")
                ai_data = simulate_grok_analysis(appt)
            
            if not ai_data:
                print(f"   Échec analyse pour {patient_name}")
                continue
            
            # Valeurs par défaut si extraction échoue
            if not ai_data['diagnosis']:
                ai_data['diagnosis'] = f"Consultation {disease_type} - Analyse en cours"
            
            if not ai_data['hospital']:
                ai_data['hospital'] = hospital
            
            if not ai_data['comment']:
                ai_data['comment'] = f"Bonjour {patient_name}, je suis le Dr. {doctor_name}. Votre rendez-vous est confirmé."
            
            print(f"   Diagnostic: {ai_data['diagnosis']}")
            print(f"   Gravité: {ai_data['severity']}")
            print(f"   Décision: {ai_data['decision']}")
            
            # Mettre à jour dans MongoDB
            success = db.update_appointment_with_ai_review(appt['_id'], ai_data)
            
            if success:
                reviewed_count += 1
                print(f"   RDV mis à jour dans la base")
                
                #  ENVOYER LA NOTIFICATION IMMÉDIATEMENT
                send_appointment_notification(appt, ai_data)
            else:
                print(f"   Échec mise à jour base de données")
        
        print("\n" + "="*80)
        print(f" ANALYSE TERMINÉE : {reviewed_count}/{len(pending)} RDV analysés")
        print("="*80 + "\n")
        
        return jsonify({
            'success': True,
            'reviewed': reviewed_count,
            'total': len(pending),
            'message': f"{reviewed_count} rendez-vous analysés par notre modèle IA"
        })
    
    except Exception as e:
        print(f" Erreur ai_review_pending_appointments: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/notifications', methods=['GET'])
@login_required
def get_user_notifications():
    """Récupérer les notifications de l'utilisateur"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non connecté'}), 401
        
        # Récupérer les notifications non lues
        notifications_coll = db.db['notifications']
        notifications = list(notifications_coll.find({
            'user_email': user_info['email'],
            'read': False
        }).sort('created_at', -1).limit(20))
        
        # Formater les résultats
        formatted_notifications = []
        for notif in notifications:
            formatted_notifications.append({
                'id': str(notif['_id']),
                'type': notif.get('type', 'info'),
                'title': notif.get('title', 'Notification'),
                'message': notif.get('message', ''),
                'created_at': notif['created_at'].isoformat() if notif.get('created_at') else None,
                'read': notif.get('read', False)
            })
        
        return jsonify({
            'success': True,
            'notifications': formatted_notifications,
            'count': len(formatted_notifications)
        })
    
    except Exception as e:
        print(f" Erreur get_user_notifications: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notifications/mark-read/<notification_id>', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    """Marquer une notification comme lue"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non connecté'}), 401
        
        from bson.objectid import ObjectId
        
        notifications_coll = db.db['notifications']
        result = notifications_coll.update_one(
            {'_id': ObjectId(notification_id), 'user_email': user_info['email']},
            {'$set': {'read': True}}
        )
        
        if result.modified_count > 0:
            return jsonify({'success': True, 'message': 'Notification marquée comme lue'})
        else:
            return jsonify({'success': False, 'error': 'Notification non trouvée'}), 404
    
    except Exception as e:
        print(f" Erreur mark_notification_read: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
    
# ==================== API CARNET MÉDICAL ====================

@app.route('/carnet')
@login_required
def carnet_page():
    """Page du carnet médical numérique"""
    user_info = get_current_user_info()
    return render_template('carnet.html', user=user_info)

@app.route('/api/medical-record')
@login_required
def get_medical_record():
    """API - Récupérer le carnet médical complet de l'utilisateur"""
    try:
        user_info = get_current_user_info()
        if not user_info:
            return jsonify({'success': False, 'error': 'Non authentifié'}), 401
        
        # Récupérer les données de l'utilisateur
        user = db.get_user_by_email(user_info['email'])
        if not user:
            return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
        
        # Récupérer les rendez-vous
        appointments = db.get_user_appointments(user_info['email'])
        
        # Récupérer les diagnostics des conversations
        diagnostics = []
        conversations = db.get_user_conversations(user_info['email'], limit=100)
        
        for conv in conversations:
            if conv.get('diagnosis') and isinstance(conv['diagnosis'], dict):
                diag_data = conv['diagnosis']
                if diag_data.get('has_diagnosis'):
                    diagnostics.append({
                        'condition': diag_data.get('diagnosis'),
                        'confidence': diag_data.get('confidence', 0),
                        'urgency_level': diag_data.get('urgency_level', 'Modéré'),
                        'risk_score': diag_data.get('risk_score', 0),
                        'top_conditions': diag_data.get('top3', []),
                        'recommendations': diag_data.get('recommendation', ''),
                        'analysis_date': conv.get('timestamp'),
                        'symptoms': conv.get('message', '')[:100] + '...' if conv.get('message') else ''
                    })
        
        # Calculer les statistiques
        total_conversations = len(db.user_conversations.distinct('session_id', {'user_email': user_info['email']}))
        total_appointments = len(appointments)
        total_diagnostics = len(diagnostics)
        
        # Calculer les jours d'activité
        from datetime import datetime, timedelta
        if user.get('created_at'):
            days_active = (datetime.utcnow() - user['created_at']).days
        else:
            days_active = 0
        
        # Dernière activité
        last_activity = user.get('last_login') or user.get('created_at') or datetime.utcnow()
        
        # Construire le carnet médical
        medical_record = {
            'patientInfo': {
                'fullname': user.get('fullname', ''),
                'email': user.get('email', ''),
                'phone': user.get('phone', ''),
                'medicalId': f"MED{str(user['_id'])[-8:].upper()}",
                'createdAt': user.get('created_at').isoformat() if user.get('created_at') else None,
                'lastActivity': last_activity.isoformat() if hasattr(last_activity, 'isoformat') else last_activity
            },
            'stats': {
                'totalAppointments': total_appointments,
                'totalDiagnostics': total_diagnostics,
                'totalConversations': total_conversations,
                'daysActive': days_active
            },
            'appointments': appointments,
            'diagnostics': diagnostics[-10:],  # Les 10 derniers diagnostics
            'generatedAt': datetime.utcnow().isoformat()
        }
        
        return jsonify({
            'success': True,
            'record': medical_record
        })
    
    except Exception as e:
        print(f" Erreur /api/medical-record: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Erreur serveur'}), 500
    
    


# ==================== NOTIFICATION CARNET ====================

def notify_medical_record_update(user_email):
    """Envoyer une notification pour informer de la mise à jour du carnet"""
    try:
        # Créer une notification
        notification_data = {
            'user_email': user_email,
            'type': 'info',
            'title': ' Carnet Médical Mis à Jour',
            'message': 'Votre carnet médical a été actualisé avec vos dernières consultations.',
            'action_url': '/carnet?fromChat=true',
            'created_at': datetime.utcnow(),
            'read': False
        }
        
        # Sauvegarder la notification
        if hasattr(db, 'notifications'):
            db.notifications.insert_one(notification_data)
        else:
            db.db['notifications'].insert_one(notification_data)
        
        print(f" Notification carnet envoyée à {user_email}")
        return True
        
    except Exception as e:
        print(f" Erreur notification carnet: {e}")
        return False
        
        

# ==================== ANALYSE AUTOMATIQUE TOUTES LES 90 SECONDES ====================

def auto_grok_review():
    """Fonction qui s'exécute automatiquement toutes les 90 secondes"""
    with app.app_context():
        try:
            print("\n Analyse automatique des RDV par notre modèle IA...")
            # Augmenter le timeout à 60 secondes
            requests.get('http://127.0.0.1:5000/api/ai/review-appointments', timeout=60)
        except Exception as e:
            print(f" Erreur analyse auto: {e}")
    
    # Relancer dans 90 secondes
    Timer(90, auto_grok_review).start()

# Démarrer l'analyse automatique au lancement
print(" Analyse de notre modèle IA automatique activée")
auto_grok_review()




# ==================== DÉMARRAGE ====================

if __name__ == '__main__':
    print("\n" + "="*80)
    print(" MEDICARE AI - VERSION COMPLÈTE AVEC HISTORIQUE")
    print("="*80)
    print(" Accueil          : http://localhost:5000")
    print(" Connexion        : http://localhost:5000/login")
    print(" Chat             : http://localhost:5000/chat")
    print(" Historique       : http://localhost:5000/historique")
    print("="*80 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)



