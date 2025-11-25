"""
src/auth.py
Système d'authentification pour MediCare AI
"""

import bcrypt
import re
from flask import session

class AuthManager:
    
    @staticmethod
    def hash_password(password):
        """Hash un mot de passe avec bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed_password):
        """Vérifie un mot de passe"""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    
    @staticmethod
    def validate_email(email):
        """Valide le format d'un email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_password(password):
        """
        Valide la force d'un mot de passe
        Règles : min 8 caractères, 1 majuscule, 1 minuscule, 1 chiffre
        """
        if len(password) < 8:
            return False, "Le mot de passe doit contenir au moins 8 caractères"
        
        if not re.search(r'[A-Z]', password):
            return False, "Le mot de passe doit contenir au moins une majuscule"
        
        if not re.search(r'[a-z]', password):
            return False, "Le mot de passe doit contenir au moins une minuscule"
        
        if not re.search(r'\d', password):
            return False, "Le mot de passe doit contenir au moins un chiffre"
        
        return True, "Mot de passe valide"
    
    @staticmethod
    def validate_phone(phone):
        """Valide un numéro de téléphone (Burkina Faso)"""
        # Format BF : +226 XX XX XX XX ou 07/05/06/01 XX XX XX
        pattern = r'^(\+226)?[0-9]{8}$'
        cleaned = re.sub(r'[\s\-]', '', phone)
        return re.match(pattern, cleaned) is not None
    
    @staticmethod
    def is_logged_in():
        """Vérifie si l'utilisateur est connecté"""
        return 'user_id' in session
    
    @staticmethod
    def login_user(user_id, email, fullname):
        """Connecte un utilisateur (crée la session)"""
        session['user_id'] = str(user_id)
        session['email'] = email
        session['fullname'] = fullname
        session.permanent = True  # Session permanente
    
    @staticmethod
    def logout_user():
        """Déconnecte l'utilisateur"""
        session.clear()
    
    @staticmethod
    def get_current_user():
        """Récupère les infos de l'utilisateur connecté"""
        if AuthManager.is_logged_in():
            return {
                'user_id': session.get('user_id'),
                'email': session.get('email'),
                'fullname': session.get('fullname')
            }
        return None


# Instance globale
auth = AuthManager()