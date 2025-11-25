/**
 * auth-manager.js - Gestionnaire d'authentification CORRIGÉ
 * frontend/static/js/auth-manager.js
 */

class AuthManager {
    constructor() {
        this.returnUrlKey = 'medicare_return_url';
    }

    // Vérifier si l'utilisateur est connecté
    async isAuthenticated() {
        try {
            const response = await fetch('/api/me', {
                method: 'GET',
                credentials: 'include'
            });
            const data = await response.json();
            return data.logged_in === true;
        } catch (error) {
            console.error('Erreur vérification auth:', error);
            return false;
        }
    }

    // Obtenir les infos de l'utilisateur connecté
    async getCurrentUser() {
        try {
            const response = await fetch('/api/me', {
                method: 'GET',
                credentials: 'include'
            });
            const data = await response.json();
            return data.logged_in ? data.user : null;
        } catch (error) {
            console.error('Erreur récupération user:', error);
            return null;
        }
    }

    // Sauvegarder l'URL de retour
    saveReturnUrl(url) {
        console.log('💾 Sauvegarde URL de retour:', url);
        sessionStorage.setItem(this.returnUrlKey, url);
        localStorage.setItem(this.returnUrlKey, url); // Backup dans localStorage
    }

    // Récupérer l'URL de retour
    getReturnUrl() {
        // 1. Priorité à sessionStorage
        let url = sessionStorage.getItem(this.returnUrlKey);
        
        // 2. Sinon localStorage (backup)
        if (!url) {
            url = localStorage.getItem(this.returnUrlKey);
        }
        
        // 3. Sinon URL query param (?next=...)
        if (!url) {
            const params = new URLSearchParams(window.location.search);
            url = params.get('next');
        }

        // Nettoyer les storages
        sessionStorage.removeItem(this.returnUrlKey);
        localStorage.removeItem(this.returnUrlKey);

        console.log('📍 URL de retour récupérée:', url);

        // 4. Valeur par défaut : /chat
        return url || '/chat';
    }

    // Rediriger vers login EN SAUVEGARDANT l'URL cible
    redirectToLogin(returnUrl = null) {
        const targetUrl = returnUrl || window.location.pathname;

        console.log('🔐 Redirection vers login avec returnUrl:', targetUrl);

        // Sauvegarder dans les deux storages
        this.saveReturnUrl(targetUrl);

        // Construire l'URL de login avec le paramètre ?next=
        const loginUrl = `/login?next=${encodeURIComponent(targetUrl)}`;
        window.location.href = loginUrl;
    }

    // Protéger une page (à appeler au chargement)
    async protectPage() {
        const isAuth = await this.isAuthenticated();
        if (!isAuth) {
            this.redirectToLogin();
            return false;
        }
        return true;
    }

    // Gérer la connexion
    async login(email, password) {
        try {
            const response = await fetch('/api/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify({ email, password })
            });

            const data = await response.json();

            if (data.success) {
                // IMPORTANT: Récupérer l'URL sauvegardée AVANT la connexion
                const returnUrl = this.getReturnUrl();
                console.log('✅ Connexion réussie, redirection vers:', returnUrl);
                
                // Rediriger vers l'URL d'origine
                window.location.href = returnUrl;
                return { success: true };
            } else {
                return { success: false, error: data.error };
            }
        } catch (error) {
            console.error('Erreur login:', error);
            return { success: false, error: 'Erreur de connexion au serveur' };
        }
    }

    // Gérer l'inscription
    async signup(fullname, email, phone, password) {
        try {
            const response = await fetch('/api/signup', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify({ fullname, email, phone, password })
            });

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Erreur signup:', error);
            return { success: false, error: 'Erreur de connexion au serveur' };
        }
    }

    // Mettre à jour l'interface utilisateur (header)
    async updateUI() {
        const user = await this.getCurrentUser();
        
        if (user) {
            // Modifier les boutons Connexion/Inscription
            const loginBtn = document.querySelector('a[href*="login"], .btn-login');
            const signupBtn = document.querySelector('a[href*="signup"], .btn-signup');
            
            if (loginBtn) {
                loginBtn.textContent = `👤 ${user.name}`;
                loginBtn.href = '/profile';
            }
            
            if (signupBtn) {
                signupBtn.textContent = 'Déconnexion';
                signupBtn.href = '/logout';
                signupBtn.classList.remove('btn-signup');
                signupBtn.classList.add('btn-logout');
            }
        }
    }

    // Protéger un élément (lien, bouton, carte)
    protectElement(element, targetUrl) {
        element.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation(); // Empêcher la propagation
            
            console.log('🖱️ Clic sur élément protégé:', targetUrl);
            
            const isAuth = await this.isAuthenticated();
            
            if (isAuth) {
                console.log('✅ Utilisateur authentifié, redirection vers:', targetUrl);
                window.location.href = targetUrl;
            } else {
                console.log('❌ Non authentifié, redirection vers login avec returnUrl:', targetUrl);
                this.redirectToLogin(targetUrl);
            }
        });
    }

    // Initialiser la protection automatique
    initAutoProtection() {
        console.log('🔒 Initialisation de la protection automatique...');

        // Protéger les pages spécifiques
        const protectedPages = ['/chat', '/rendezvous', '/localisation', '/profile'];
        const currentPath = window.location.pathname;
        
        if (protectedPages.includes(currentPath)) {
            console.log('🛡️ Page protégée détectée:', currentPath);
            this.protectPage();
        }

        // Protéger TOUS les liens avec attribut data-protected
        const protectedLinks = document.querySelectorAll('[data-protected]');
        console.log(`🔗 ${protectedLinks.length} liens protégés trouvés`);
        
        protectedLinks.forEach((link, index) => {
            const targetUrl = link.getAttribute('data-protected') || link.getAttribute('href');
            console.log(`  - Lien ${index + 1}: ${targetUrl}`);
            this.protectElement(link, targetUrl);
        });

        // Mettre à jour l'UI
        this.updateUI();
    }
}

// Créer une instance globale
const auth = new AuthManager();

// Auto-initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', () => {
    console.log('📄 Page chargée, initialisation AuthManager...');
    auth.initAutoProtection();
});

// Exposer globalement pour utilisation dans d'autres scripts
window.authManager = auth;