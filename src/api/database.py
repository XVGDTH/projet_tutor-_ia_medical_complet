"""
src/api/database.py
Configuration MongoDB complète pour MediCare AI (local + Atlas)
Version CORRIGÉE avec gestion des erreurs robuste
"""

from pymongo import MongoClient
from datetime import datetime
import os
from bson.objectid import ObjectId


class Database:
    def __init__(self):
        # ==================== CONFIGURATION MONGODB ====================
        mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        
        self.client = MongoClient(mongodb_uri)
        self.db = self.client['medicare_ai']
        
        # Collections
        self.users = self.db['users']
        self.appointments = self.db['appointments']
        self.user_conversations = self.db['user_conversations']
        self.medical_records = self.db['medical_records']
        self.diagnostics = self.db['diagnostics']
        
        self._create_indexes()
        
        print("✅ MongoDB connecté : medicare_ai")

    def _create_indexes(self):
        """Création des index pour performances optimales"""
        try:
            self.users.create_index("email", unique=True)
            self.users.create_index("session_id")
            
            self.user_conversations.create_index("user_email")
            self.user_conversations.create_index("session_id")
            self.user_conversations.create_index("timestamp")
            self.user_conversations.create_index([("user_email", 1), ("timestamp", -1)])
            self.user_conversations.create_index([("session_id", 1), ("timestamp", 1)])
            
            self.appointments.create_index("user_email")
            self.appointments.create_index("session_id")
            self.appointments.create_index("created_at")
            self.appointments.create_index("date")
            
            print("✅ Index MongoDB créés avec succès")
        except Exception as e:
            print(f"⚠️ Erreur lors de la création des index : {e}")

    # ==================== GESTION DES UTILISATEURS ====================

    def create_user(self, email, password_hash, fullname, phone):
        user = {
            'email': email.lower().strip(),
            'password': password_hash,
            'fullname': fullname.strip(),
            'phone': phone,
            'created_at': datetime.utcnow(),
            'last_login': None,
            'is_active': True,
            'role': 'patient',
            'profile_completed': False
        }
        try:
            result = self.users.insert_one(user)
            return {'success': True, 'user_id': str(result.inserted_id)}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_user_by_email(self, email):
        return self.users.find_one({'email': email.lower().strip()})

    def get_user_by_id(self, user_id):
        try:
            return self.users.find_one({'_id': ObjectId(user_id)})
        except:
            return None

    def update_last_login(self, user_id):
        try:
            self.users.update_one(
                {'_id': ObjectId(user_id)},
                {'$set': {'last_login': datetime.utcnow()}}
            )
            return True
        except:
            return False

    def update_user_profile(self, user_id, data):
        try:
            self.users.update_one(
                {'_id': ObjectId(user_id)},
                {'$set': data}
            )
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    # ==================== GESTION DES CONVERSATIONS ====================

    def save_message(self, user_email, user_fullname, session_id, message, is_user=True, diagnosis_data=None):
        """Sauvegarde un message individuel"""
        doc = {
            'user_email': user_email,
            'user_fullname': user_fullname,
            'session_id': session_id,
            'message': message,
            'is_user': is_user,
            'diagnosis': diagnosis_data,
            'timestamp': datetime.utcnow()
        }
        try:
            result = self.user_conversations.insert_one(doc)
            return {'success': True, 'message_id': str(result.inserted_id)}
        except Exception as e:
            print(f"❌ Erreur sauvegarde message : {e}")
            return {'success': False, 'error': str(e)}

    def get_user_conversations(self, user_email, limit=100):
        """Récupère les derniers messages de l'utilisateur"""
        try:
            cursor = self.user_conversations.find(
                {'user_email': user_email}
            ).sort('timestamp', -1).limit(limit)

            messages = []
            for msg in cursor:
                msg['_id'] = str(msg['_id'])
                msg['timestamp'] = msg['timestamp'].isoformat()
                messages.append(msg)

            return messages[::-1]
        except Exception as e:
            print(f"❌ Erreur get_user_conversations : {e}")
            return []

    # def get_user_sessions(self, user_email):
    #     """Liste toutes les sessions distinctes de l'utilisateur"""
    #     pipeline = [
    #         {'$match': {'user_email': user_email}},
    #         {'$sort': {'timestamp': 1}},
    #         {'$group': {
    #             '_id': '$session_id',
    #             'user_fullname': {'$first': '$user_fullname'},
    #             'first_message': {'$first': '$message'},
    #             'start_date': {'$first': '$timestamp'},
    #             'last_date': {'$last': '$timestamp'},
    #             'message_count': {'$sum': 1},
    #             'has_diagnosis': {'$max': {'$ifNull': ['$diagnosis', False]}}
    #         }},
    #         {'$sort': {'start_date': -1}}
    #     ]
    #     try:
    #         sessions = list(self.user_conversations.aggregate(pipeline))
    #         for s in sessions:
    #             s['session_id'] = s['_id']
    #             s['start_date'] = s['start_date'].isoformat()
    #             s['last_date'] = s['last_date'].isoformat()
    #         return sessions
    #     except Exception as e:
    #         print(f"❌ Erreur get_user_sessions : {e}")
    #         return []
    
def get_user_sessions(self, user_email):
    """Liste toutes les sessions distinctes de l'utilisateur - VERSION CORRIGÉE"""
    try:
        print(f"📊 Recherche des sessions pour : {user_email}")
        
        # Pipeline d'agrégation MongoDB
        pipeline = [
            # 1. Filtrer par email utilisateur
            {
                '$match': {'user_email': user_email}
            },
            # 2. Trier par timestamp (ordre chronologique)
            {
                '$sort': {'timestamp': 1}
            },
            # 3. Grouper par session_id
            {
                '$group': {
                    '_id': '$session_id',
                    'user_fullname': {'$first': '$user_fullname'},
                    'first_message': {'$first': '$message'},
                    'start_date': {'$first': '$timestamp'},
                    'last_date': {'$last': '$timestamp'},
                    'message_count': {'$sum': 1},
                    'has_diagnosis': {
                        '$max': {
                            '$cond': [
                                {'$ne': ['$diagnosis', None]},
                                True,
                                False
                            ]
                        }
                    }
                }
            },
            # 4. Trier par date de début (plus récent en premier)
            {
                '$sort': {'start_date': -1}
            }
        ]
        
        # Exécuter l'agrégation
        sessions = list(self.user_conversations.aggregate(pipeline))
        
        print(f"✅ {len(sessions)} sessions trouvées")
        
        # Formater les résultats
        formatted_sessions = []
        for s in sessions:
            try:
                formatted_session = {
                    'session_id': str(s['_id']),  # Convertir en string
                    'user_fullname': s.get('user_fullname', 'Utilisateur'),
                    'first_message': s.get('first_message', ''),
                    'start_date': s['start_date'].isoformat() if s.get('start_date') else None,
                    'last_date': s['last_date'].isoformat() if s.get('last_date') else None,
                    'message_count': s.get('message_count', 0),
                    'has_diagnosis': s.get('has_diagnosis', False)
                }
                formatted_sessions.append(formatted_session)
                print(f"  → Session {formatted_session['session_id']}: {formatted_session['message_count']} msgs")
            except Exception as format_error:
                print(f"  ⚠️ Erreur formatage session {s.get('_id')}: {format_error}")
                continue
        
        return formatted_sessions
    
    except Exception as e:
        print(f"❌ Erreur get_user_sessions: {e}")
        import traceback
        traceback.print_exc()
        return []

    # def get_session_messages(self, session_id):
    #     """Récupère tous les messages d'une session précise"""
    #     try:
    #         cursor = self.user_conversations.find({'session_id': session_id}).sort('timestamp', 1)
    #         messages = []
    #         for msg in cursor:
    #             msg['_id'] = str(msg['_id'])
    #             msg['timestamp'] = msg['timestamp'].isoformat()
    #             messages.append(msg)
    #         return messages
    #     except Exception as e:
    #         print(f"❌ Erreur get_session_messages : {e}")
    #         return []
    
def get_session_messages(self, session_id):
    """Récupère tous les messages d'une session précise - VERSION CORRIGÉE"""
    try:
        print(f"📨 Recherche des messages pour session_id : {session_id}")
        
        # Requête MongoDB
        cursor = self.user_conversations.find({
            'session_id': session_id
        }).sort('timestamp', 1)
        
        messages = []
        for msg in cursor:
            try:
                formatted_msg = {
                    '_id': str(msg['_id']),
                    'session_id': msg.get('session_id', ''),
                    'user_email': msg.get('user_email', ''),
                    'user_fullname': msg.get('user_fullname', 'Utilisateur'),
                    'message': msg.get('message', ''),
                    'is_user': msg.get('is_user', False),
                    'timestamp': msg['timestamp'].isoformat() if msg.get('timestamp') else None,
                    'diagnosis': msg.get('diagnosis')
                }
                messages.append(formatted_msg)
            except Exception as format_error:
                print(f"  ⚠️ Erreur formatage message {msg.get('_id')}: {format_error}")
                continue
        
        print(f"✅ {len(messages)} messages trouvés pour session {session_id}")
        return messages
    
    except Exception as e:
        print(f"❌ Erreur get_session_messages: {e}")
        import traceback
        traceback.print_exc()
        return []

    # def delete_session(self, session_id, user_email):
    #     """Supprime une session entière"""
    #     try:
    #         result = self.user_conversations.delete_many({
    #             'session_id': session_id,
    #             'user_email': user_email
    #         })
    #         return {'success': True, 'deleted_count': result.deleted_count}
    #     except Exception as e:
    #         print(f"❌ Erreur delete_session : {e}")
    #         return {'success': False, 'error': str(e)}
    
def delete_session(self, session_id, user_email):
    """Supprime une session entière - VERSION CORRIGÉE"""
    try:
        print(f"🗑️ Suppression session {session_id} pour {user_email}")
        
        # Supprimer tous les messages de cette session pour cet utilisateur
        result = self.user_conversations.delete_many({
            'session_id': session_id,
            'user_email': user_email
        })
        
        deleted_count = result.deleted_count
        print(f"✅ {deleted_count} messages supprimés")
        
        return {
            'success': True,
            'deleted_count': deleted_count,
            'message': f'{deleted_count} messages supprimés'
        }
    
    except Exception as e:
        print(f"❌ Erreur delete_session: {e}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'error': str(e)
        }

    # ==================== GESTION DES RENDEZ-VOUS ====================

    def save_appointment(self, user_email, user_fullname, appointment_data):
        """Sauvegarder un rendez-vous avec les infos utilisateur"""
        try:
            appointment_doc = {
                'user_email': user_email,
                'user_fullname': user_fullname,
                'fullname': appointment_data.get('fullname'),
                'phone': appointment_data.get('phone'),
                'disease_type': appointment_data.get('disease_type'),
                'hospital': appointment_data.get('hospital'),
                'doctor': appointment_data.get('doctor', ''),
                'date': appointment_data.get('date'),
                'time': appointment_data.get('time'),
                'message': appointment_data.get('message', ''),
                'status': 'confirmé',
                'created_at': datetime.utcnow()
            }
            
            result = self.appointments.insert_one(appointment_doc)
            print(f"✅ Rendez-vous sauvegardé pour {user_email}")
            return str(result.inserted_id)
        
        except Exception as e:
            print(f"❌ Erreur save_appointment: {e}")
            import traceback
            traceback.print_exc()
            return None

    def get_user_appointments(self, user_email):
        """Récupérer tous les rendez-vous d'un utilisateur (triés par date)"""
        try:
            appointments = list(
                self.appointments.find({'user_email': user_email})
                .sort('date', 1)
            )
            
            for appt in appointments:
                appt['_id'] = str(appt['_id'])
                if 'created_at' in appt:
                    appt['created_at'] = appt['created_at'].isoformat()
            
            print(f"📋 {len(appointments)} rendez-vous trouvés pour {user_email}")
            return appointments
        
        except Exception as e:
            print(f"❌ Erreur get_user_appointments: {e}")
            import traceback
            traceback.print_exc()
            return []
        
    # ==================== STATISTIQUES POUR DASHBOARD ====================
    
    def get_total_users(self):
        """Nombre total d'utilisateurs"""
        try:
            count = self.users.count_documents({})
            print(f"✅ Total utilisateurs: {count}")
            return count
        except Exception as e:
            print(f"❌ Erreur get_total_users: {e}")
            return 0
    
    def get_total_conversations(self):
        """Nombre total de sessions de conversation"""
        try:
            # Compter les sessions distinctes
            sessions = self.user_conversations.distinct('session_id')
            count = len(sessions)
            print(f"✅ Total conversations: {count}")
            return count
        except Exception as e:
            print(f"❌ Erreur get_total_conversations: {e}")
            return 0
    
    def get_total_messages(self):
        """Nombre total de messages"""
        try:
            count = self.user_conversations.count_documents({})
            print(f"✅ Total messages: {count}")
            return count
        except Exception as e:
            print(f"❌ Erreur get_total_messages: {e}")
            return 0
    
    def get_total_appointments(self):
        """Nombre total de rendez-vous"""
        try:
            count = self.appointments.count_documents({})
            print(f"✅ Total rendez-vous: {count}")
            return count
        except Exception as e:
            print(f"❌ Erreur get_total_appointments: {e}")
            return 0
    
    def get_messages_by_period(self, period='day', user_email=None):
        """Statistiques de messages par période"""
        try:
            match_stage = {'user_email': user_email} if user_email else {}
            
            # Récupérer tous les messages
            messages = list(self.user_conversations.find(match_stage))
            
            if not messages:
                print(f"⚠️ Aucun message trouvé")
                return []
            
            # Grouper par période en Python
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
                elif period == 'year':
                    key = timestamp.strftime('%Y')
                else:
                    key = timestamp.strftime('%Y-%m-%d')
                
                grouped[key] += 1
            
            # Convertir en liste et trier
            result = [{'period': k, 'count': v} for k, v in sorted(grouped.items())]
            
            # Limiter aux 30 dernières périodes
            result = result[-30:]
            
            print(f"📊 Messages par {period}: {len(result)} périodes trouvées, {len(messages)} messages au total")
            return result
        
        except Exception as e:
            print(f"❌ Erreur get_messages_by_period: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_appointments_by_period(self, period='day', user_email=None):
        """Statistiques de rendez-vous par période"""
        try:
            match_stage = {'user_email': user_email} if user_email else {}
            
            # Récupérer tous les rendez-vous
            appointments = list(self.appointments.find(match_stage))
            
            if not appointments:
                print(f"⚠️ Aucun rendez-vous trouvé")
                return []
            
            # Grouper par période en Python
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
                elif period == 'year':
                    key = created_at.strftime('%Y')
                else:
                    key = created_at.strftime('%Y-%m-%d')
                
                grouped[key] += 1
            
            # Convertir en liste et trier
            result = [{'period': k, 'count': v} for k, v in sorted(grouped.items())]
            
            # Limiter aux 30 dernières périodes
            result = result[-30:]
            
            print(f"📅 RDV par {period}: {len(result)} périodes trouvées, {len(appointments)} RDV au total")
            return result
        
        except Exception as e:
            print(f"❌ Erreur get_appointments_by_period: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_users_statistics(self):
        """Statistiques détaillées par utilisateur (VERSION CORRIGÉE)"""
        try:
            print("📊 Récupération des statistiques utilisateurs...")
            
            # Récupérer tous les utilisateurs avec TOUS les champs
            users = list(self.users.find({}))
            
            print(f"👥 {len(users)} utilisateurs trouvés dans la base")
            
            users_stats = []
            
            for user in users:
                # VÉRIFICATION CRITIQUE : S'assurer que l'email existe
                email = user.get('email')
                
                if not email:
                    print(f"⚠️ Utilisateur sans email trouvé (ID: {user.get('_id')}), ignoré")
                    continue
                
                try:
                    # Compter les messages
                    message_count = self.user_conversations.count_documents({
                        'user_email': email
                    })
                    
                    # Compter les sessions uniques
                    sessions = self.user_conversations.distinct('session_id', {
                        'user_email': email
                    })
                    session_count = len(sessions)
                    
                    # Compter les rendez-vous
                    appointment_count = self.appointments.count_documents({
                        'user_email': email
                    })
                    
                    # Formater les dates
                    created_at = user.get('created_at')
                    if created_at and hasattr(created_at, 'isoformat'):
                        created_at_str = created_at.isoformat()
                    else:
                        created_at_str = 'N/A'
                    
                    last_login = user.get('last_login')
                    if last_login and hasattr(last_login, 'isoformat'):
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
                    
                    print(f"  ✅ {email}: {message_count} msg, {session_count} sessions, {appointment_count} RDV")
                
                except Exception as user_error:
                    print(f"  ❌ Erreur pour utilisateur {email}: {user_error}")
                    continue
            
            print(f"✅ Total: {len(users_stats)} utilisateurs avec statistiques valides")
            return users_stats
        
        except Exception as e:
            print(f"❌ Erreur get_users_statistics: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_recent_activity(self, limit=10):
        """Activité récente (derniers messages et RDV)"""
        try:
            # Derniers messages
            messages = list(
                self.user_conversations.find({})
                .sort('timestamp', -1)
                .limit(limit)
            )
            
            # Derniers rendez-vous
            appointments = list(
                self.appointments.find({})
                .sort('created_at', -1)
                .limit(limit)
            )
            
            activity = []
            
            for msg in messages:
                timestamp = msg.get('timestamp')
                if timestamp and hasattr(timestamp, 'isoformat'):
                    activity.append({
                        'type': 'message',
                        'user': msg.get('user_fullname', 'N/A'),
                        'content': msg.get('message', '')[:100] + '...',
                        'timestamp': timestamp.isoformat()
                    })
            
            for appt in appointments:
                created_at = appt.get('created_at')
                if created_at and hasattr(created_at, 'isoformat'):
                    activity.append({
                        'type': 'appointment',
                        'user': appt.get('user_fullname', 'N/A'),
                        'content': f"{appt.get('disease_type', 'N/A')} à {appt.get('hospital', 'N/A')}",
                        'timestamp': created_at.isoformat()
                    })
            
            # Trier par timestamp
            activity.sort(key=lambda x: x['timestamp'], reverse=True)
            
            return activity[:limit]
        
        except Exception as e:
            print(f"❌ Erreur get_recent_activity: {e}")
            import traceback
            traceback.print_exc()
            return []
        
        
        # ajout des methodes et routes pour l"appel urgence
        
        
def update_user_profile(self, user_email, field, value):
    
    try:
        update_data = {}
        
        if field == 'name':
            update_data['fullname'] = value
        elif field == 'email':
            # Vérifier si le nouvel email n'existe pas déjà
            existing = self.users.find_one({'email': value.lower().strip()})
            if existing and existing['email'] != user_email:
                return {'success': False, 'error': 'Cet email est déjà utilisé'}
            update_data['email'] = value.lower().strip()
        elif field == 'phone':
            update_data['phone'] = value
        else:
            return {'success': False, 'error': 'Champ invalide'}
        
        result = self.users.update_one(
            {'email': user_email},
            {'$set': update_data}
        )
        
        if result.modified_count > 0:
            return {'success': True, 'message': 'Profil mis à jour'}
        else:
            return {'success': False, 'error': 'Aucune modification'}
    
    except Exception as e:
        print(f"❌ Erreur update_user_profile: {e}")
        return {'success': False, 'error': str(e)}

def update_user_photo(self, user_email, photo_url):
    """Mettre à jour la photo de profil"""
    try:
        result = self.users.update_one(
            {'email': user_email},
            {'$set': {'photo': photo_url}}
        )
        
        if result.modified_count > 0:
            return {'success': True, 'message': 'Photo mise à jour'}
        else:
            return {'success': False, 'error': 'Aucune modification'}
    
    except Exception as e:
        print(f"❌ Erreur update_user_photo: {e}")
        return {'success': False, 'error': str(e)}

def get_user_profile_with_stats(self, user_email):
    """Récupérer le profil utilisateur avec statistiques"""
    try:
        user = self.users.find_one({'email': user_email})
        
        if not user:
            return None
        
        # Compter les messages
        message_count = self.user_conversations.count_documents({
            'user_email': user_email
        })
        
        # Compter les sessions
        sessions = self.user_conversations.distinct('session_id', {
            'user_email': user_email
        })
        session_count = len(sessions)
        
        # Compter les rendez-vous
        appointment_count = self.appointments.count_documents({
            'user_email': user_email
        })
        
        return {
            '_id': str(user['_id']),
            'email': user['email'],
            'fullname': user['fullname'],
            'phone': user.get('phone', ''),
            'photo': user.get('photo', ''),
            'created_at': user.get('created_at').isoformat() if user.get('created_at') else None,
            'last_login': user.get('last_login').isoformat() if user.get('last_login') else None,
            'stats': {
                'message_count': message_count,
                'session_count': session_count,
                'appointment_count': appointment_count
            }
        }
    
    except Exception as e:
        print(f"❌ Erreur get_user_profile_with_stats: {e}")
        return None

        
        


# Instance globale
db = Database()