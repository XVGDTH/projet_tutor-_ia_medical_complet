/**
 * notification-service.js
 * Service de notifications avec snackbar moderne en haut de l'écran
 */

class NotificationService {
    constructor() {
        this.checkInterval = 180000; // 3 minutes (180 secondes)
        this.intervalId = null;
        this.lastNotifications = [];
        this.audioAlert = null;
        this.activeSnackbars = new Map();
        
        // Créer le conteneur de snackbars
        this.initSnackbarContainer();
        
        // Créer l'audio d'alerte
        this.initAudio();
        
        // Ajouter les styles
        this.initStyles();
    }
    
    initSnackbarContainer() {
        const container = document.createElement('div');
        container.id = 'snackbar-container';
        document.body.appendChild(container);
    }
    
    initStyles() {
        if (document.getElementById('notification-styles')) return;
        
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            #snackbar-container {
                position: fixed;
                top: 20px;
                left: 50%;
                transform: translateX(-50%);
                z-index: 10000;
                display: flex;
                flex-direction: column;
                gap: 12px;
                max-width: 600px;
                width: 90%;
                pointer-events: none;
            }
            
            .medical-snackbar {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 0;
                border-radius: 16px;
                box-shadow: 0 12px 40px rgba(102, 126, 234, 0.4);
                transform: translateY(-150%);
                opacity: 0;
                transition: all 0.5s cubic-bezier(0.68, -0.55, 0.265, 1.55);
                pointer-events: auto;
                overflow: hidden;
                backdrop-filter: blur(10px);
                border: 2px solid rgba(255, 255, 255, 0.3);
            }
            
            .medical-snackbar.show {
                transform: translateY(0);
                opacity: 1;
            }
            
            .medical-snackbar.critical {
                background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
                box-shadow: 0 12px 40px rgba(255, 107, 107, 0.5);
                animation: pulse-critical 2s infinite;
            }
            
            .medical-snackbar.high {
                background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%);
                box-shadow: 0 12px 40px rgba(254, 202, 87, 0.5);
            }
            
            .medical-snackbar.medium {
                background: linear-gradient(135deg, #48dbfb 0%, #0abde3 100%);
                box-shadow: 0 12px 40px rgba(72, 219, 251, 0.4);
            }
            
            @keyframes pulse-critical {
                0%, 100% {
                    box-shadow: 0 12px 40px rgba(255, 107, 107, 0.5);
                }
                50% {
                    box-shadow: 0 12px 60px rgba(255, 107, 107, 0.8);
                    transform: scale(1.02);
                }
            }
            
            .snackbar-progress {
                position: absolute;
                bottom: 0;
                left: 0;
                height: 4px;
                background: rgba(255, 255, 255, 0.9);
                width: 100%;
                transform-origin: left;
                animation: progress 60s linear;
            }
            
            @keyframes progress {
                from {
                    transform: scaleX(1);
                }
                to {
                    transform: scaleX(0);
                }
            }
            
            .snackbar-content {
                padding: 20px 24px;
                display: flex;
                align-items: flex-start;
                gap: 16px;
                position: relative;
            }
            
            .snackbar-icon {
                font-size: 2rem;
                flex-shrink: 0;
                animation: bounce 1s infinite;
            }
            
            @keyframes bounce {
                0%, 100% {
                    transform: translateY(0);
                }
                50% {
                    transform: translateY(-5px);
                }
            }
            
            .snackbar-body {
                flex: 1;
                min-width: 0;
            }
            
            .snackbar-title {
                font-size: 1.1rem;
                font-weight: 700;
                margin: 0 0 8px 0;
                display: flex;
                align-items: center;
                gap: 8px;
            }
            
            .snackbar-urgency-badge {
                background: rgba(255, 255, 255, 0.3);
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 0.75rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            
            .snackbar-message {
                font-size: 0.95rem;
                margin: 0 0 12px 0;
                line-height: 1.5;
                opacity: 0.95;
            }
            
            .snackbar-details {
                display: grid;
                grid-template-columns: auto 1fr;
                gap: 8px 12px;
                font-size: 0.85rem;
                background: rgba(0, 0, 0, 0.15);
                padding: 12px;
                border-radius: 8px;
                margin-top: 12px;
            }
            
            .snackbar-details i {
                opacity: 0.8;
            }
            
            .snackbar-details strong {
                font-weight: 600;
                margin-right: 6px;
            }
            
            .snackbar-actions {
                display: flex;
                gap: 8px;
                margin-top: 16px;
            }
            
            .snackbar-btn {
                flex: 1;
                padding: 10px 16px;
                border: none;
                border-radius: 8px;
                font-size: 0.9rem;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            
            .snackbar-btn.primary {
                background: rgba(255, 255, 255, 0.95);
                color: #667eea;
            }
            
            .snackbar-btn.primary:hover {
                background: white;
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
            }
            
            .snackbar-btn.secondary {
                background: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.4);
            }
            
            .snackbar-btn.secondary:hover {
                background: rgba(255, 255, 255, 0.3);
            }
            
            .snackbar-close {
                position: absolute;
                top: 16px;
                right: 16px;
                background: rgba(255, 255, 255, 0.2);
                border: none;
                color: white;
                width: 32px;
                height: 32px;
                border-radius: 50%;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 1.2rem;
                transition: all 0.3s;
                flex-shrink: 0;
            }
            
            .snackbar-close:hover {
                background: rgba(255, 255, 255, 0.4);
                transform: rotate(90deg);
            }
            
            @media (max-width: 640px) {
                #snackbar-container {
                    top: 10px;
                    width: 95%;
                }
                
                .snackbar-content {
                    padding: 16px;
                }
                
                .snackbar-icon {
                    font-size: 1.5rem;
                }
                
                .snackbar-title {
                    font-size: 1rem;
                }
                
                .snackbar-message {
                    font-size: 0.85rem;
                }
                
                .snackbar-actions {
                    flex-direction: column;
                }
            }
        `;
        document.head.appendChild(style);
    }
    
    initAudio() {
        this.audioAlert = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBTGH0fPTgjMGHm7A7+OZURE=');
        this.audioAlert.volume = 0.5;
    }
    
    async checkAppointments() {
        try {
            const response = await fetch('/api/notifications/upcoming', {
                method: 'GET',
                credentials: 'include'
            });
            
            const data = await response.json();
            
            if (data.success && data.notifications.length > 0) {
                this.processNotifications(data.notifications);
            }
            
        } catch (error) {
            console.error('Erreur vérification RDV:', error);
        }
    }
    
    processNotifications(notifications) {
        notifications.forEach(notif => {
            // Vérifier si cette notification n'est pas déjà active
            if (!this.activeSnackbars.has(notif.id)) {
                this.showSnackbar(notif);
            }
        });
    }
    
    showSnackbar(notif) {
        console.log('🔔 Nouvelle notification:', notif);
        
        // Jouer le son d'alerte
        if (notif.urgency === 'critical') {
            this.playAlert();
        }
        
        // Créer le snackbar
        const snackbar = this.createSnackbarElement(notif);
        const container = document.getElementById('snackbar-container');
        container.appendChild(snackbar);
        
        // Marquer comme active
        this.activeSnackbars.set(notif.id, snackbar);
        
        // Animation d'entrée
        requestAnimationFrame(() => {
            snackbar.classList.add('show');
        });
        
        // Auto-disparition après 60 secondes
        const hideTimeout = setTimeout(() => {
            this.hideSnackbar(notif.id);
        }, 60000);
        
        // Stocker le timeout pour pouvoir l'annuler
        snackbar.dataset.hideTimeout = hideTimeout;
        
        // Notification navigateur
        if ('Notification' in window && Notification.permission === 'granted') {
            this.showBrowserNotification(notif);
        }
    }
    
    createSnackbarElement(notif) {
        const div = document.createElement('div');
        div.className = `medical-snackbar ${notif.urgency}`;
        div.dataset.notificationId = notif.id;
        
        const urgencyLabels = {
            critical: 'Urgent',
            high: 'Important',
            medium: 'À venir'
        };
        
        const urgencyIcons = {
            critical: '🚨',
            high: '⚠️',
            medium: '📅'
        };
        
        div.innerHTML = `
            <div class="snackbar-progress"></div>
            <div class="snackbar-content">
                <div class="snackbar-icon">${urgencyIcons[notif.urgency]}</div>
                <div class="snackbar-body">
                    <h3 class="snackbar-title">
                        Rappel de rendez-vous
                        <span class="snackbar-urgency-badge">${urgencyLabels[notif.urgency]}</span>
                    </h3>
                    <p class="snackbar-message">${notif.message}</p>
                    <div class="snackbar-details">
                        <i class="fas fa-hospital"></i>
                        <span><strong>Hôpital:</strong> ${notif.appointment.hospital}</span>
                        
                        <i class="fas fa-notes-medical"></i>
                        <span><strong>Motif:</strong> ${notif.appointment.disease_type}</span>
                        
                        ${notif.appointment.doctor ? `
                            <i class="fas fa-user-md"></i>
                            <span><strong>Médecin:</strong> Dr. ${notif.appointment.doctor}</span>
                        ` : ''}
                    </div>
                    <div class="snackbar-actions">
                        <button class="snackbar-btn primary" onclick="window.notificationService.viewDetails('${notif.id}')">
                            <i class="fas fa-eye"></i> Voir détails
                        </button>
                        <button class="snackbar-btn secondary" onclick="window.notificationService.closeSnackbar('${notif.id}')">
                            <i class="fas fa-clock"></i> Plus tard
                        </button>
                    </div>
                </div>
                <button class="snackbar-close" onclick="window.notificationService.closeSnackbar('${notif.id}')">
                    ✕
                </button>
            </div>
        `;
        
        return div;
    }
    
    hideSnackbar(notifId) {
        const snackbar = this.activeSnackbars.get(notifId);
        if (!snackbar) return;
        
        snackbar.classList.remove('show');
        
        setTimeout(() => {
            if (snackbar.parentNode) {
                snackbar.parentNode.removeChild(snackbar);
            }
            this.activeSnackbars.delete(notifId);
        }, 500);
    }
    
    closeSnackbar(notifId) {
        const snackbar = this.activeSnackbars.get(notifId);
        if (snackbar && snackbar.dataset.hideTimeout) {
            clearTimeout(parseInt(snackbar.dataset.hideTimeout));
        }
        this.hideSnackbar(notifId);
    }
    
    viewDetails(notifId) {
        this.closeSnackbar(notifId);
        window.location.href = `/notifications?highlight=${notifId}`;
    }
    
    playAlert() {
        if (this.audioAlert) {
            this.audioAlert.play().catch(e => console.log('Erreur lecture audio:', e));
        }
    }
    
    showBrowserNotification(notif) {
        const notification = new Notification('MediCare AI - Rappel RDV', {
            body: notif.message,
            icon: '/static/images/logo.png',
            badge: '/static/images/badge.png',
            tag: notif.id,
            requireInteraction: notif.urgency === 'critical',
            vibrate: notif.urgency === 'critical' ? [200, 100, 200] : [100]
        });
        
        notification.onclick = () => {
            window.focus();
            this.viewDetails(notif.id);
            notification.close();
        };
    }
    
    start() {
        console.log('🔔 Service de notifications démarré (vérification toutes les 3 minutes)');
        
        // Demander permission pour les notifications navigateur
        if ('Notification' in window && Notification.permission === 'default') {
            Notification.requestPermission();
        }
        
        // Première vérification immédiate
        this.checkAppointments();
        
        // Puis vérification toutes les 3 minutes
        this.intervalId = setInterval(() => {
            this.checkAppointments();
        }, this.checkInterval);
    }
    
    stop() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
            console.log('🔕 Service de notifications arrêté');
        }
        
        // Fermer tous les snackbars actifs
        this.activeSnackbars.forEach((snackbar, id) => {
            this.closeSnackbar(id);
        });
    }
}

// Créer l'instance globale
window.notificationService = new NotificationService();

// Auto-démarrer si l'utilisateur est connecté
document.addEventListener('DOMContentLoaded', async () => {
    try {
        const response = await fetch('/api/me');
        const data = await response.json();
        
        if (data.logged_in) {
            window.notificationService.start();
        }
    } catch (error) {
        console.error('Erreur initialisation notifications:', error);
    }
});