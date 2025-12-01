// ===== CONFIGURATION =====
const API_BASE = '/api';

// ===== RÉCUPÉRATION DES DONNÉES UTILISATEUR =====
const userDataEl = document.getElementById('userData');
const USER_INFO = {
    fullname: userDataEl ? userDataEl.dataset.fullname : '',
    email: userDataEl ? userDataEl.dataset.email : ''
};

console.log('👤 Utilisateur connecté:', USER_INFO);

// ===== ÉLÉMENTS DOM =====
const elements = {
    chatForm: document.getElementById('chatForm'),
    messageInput: document.getElementById('messageInput'),
    sendBtn: document.getElementById('sendBtn'),
    messages: document.getElementById('messages'),
    botResponses: document.getElementById('botResponses'),
    resetBtn: document.getElementById('resetBtn'),
    diagnosisPanel: document.getElementById('diagnosisPanel'),
    diagnosisContent: document.getElementById('diagnosisContent'),
    loadingSpinner: document.getElementById('loadingSpinner'),
    quickBtns: document.querySelectorAll('.quick-btn')
};

// ===== ÉTAT =====
let isProcessing = false;

// ===== FONCTIONS UTILITAIRES =====
function showLoading() {
    elements.loadingSpinner.classList.add('active');
    elements.sendBtn.disabled = true;
    isProcessing = true;
}

function hideLoading() {
    elements.loadingSpinner.classList.remove('active');
    elements.sendBtn.disabled = false;
    isProcessing = false;
}

function scrollToBottom(element) {
    element.scrollTop = element.scrollHeight;
}

function getCurrentTime() {
    const now = new Date();
    return now.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
}

// ===== EXTRAIRE LE PRÉNOM =====
function getFirstName(fullname) {
    if (!fullname) return 'Utilisateur';
    const parts = fullname.trim().split(' ');
    return parts[0];
}

// ===== DÉTERMINER LE TITRE (M./Mme) =====
function getTitle(fullname) {
    const firstName = getFirstName(fullname).toLowerCase();
    const femaleNames = ['marie', 'sarah', 'sophie', 'julie', 'laura', 'emma', 'claire', 'alice', 'lucie', 'lea', 'fatima', 'aissata', 'aminata', 'awa', 'mariam', 'fatoumata', 'salimata', 'rokia'];
    
    if (femaleNames.some(name => firstName.includes(name))) {
        return 'Madame';
    }
    return 'Monsieur';
}

// ===== MESSAGE DE BIENVENUE PERSONNALISÉ =====
function createWelcomeMessage() {
    const title = getTitle(USER_INFO.fullname);
    const firstName = getFirstName(USER_INFO.fullname);
    
    const welcomeHTML = `
        <div class="bot-message-item welcome-message" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 25px; border-left: none; border-radius: 15px; box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);">
            <h2 style="margin: 0 0 15px 0; font-size: 1.8rem;">
                <i class="fas fa-hand-sparkles"></i> Bonjour ${title} ${firstName} !
            </h2>
            
            <p style="margin: 0 0 10px 0; font-size: 1.1rem; line-height: 1.6;">
                Bienvenue sur <strong style="color: #FFD700; font-size: 1.4rem; font-weight: 900; letter-spacing: 1px;">MediCare AI</strong>, votre assistant médical personnel.
            </p>
            <p style="margin: 0 0 10px 0; line-height: 1.6;">
                Je suis là pour comprendre vos symptômes, les analyser, les diagnostiquer et vous orienter vers les meilleurs soins.
            </p>
            <p style="margin: 0; font-size: 1.1rem; font-weight: 600;">
                <i class="fas fa-comments"></i> Comment puis-je vous aider aujourd'hui ?
            </p>
        </div>
    `;
    
    elements.botResponses.innerHTML = welcomeHTML;
    
    // Message simple dans le petit écran
    const simpleWelcome = createMessage(
        `Bonjour ${title} ${firstName} ! 👋\n\nComment puis-je vous aider aujourd'hui ?`,
        false
    );
    elements.messages.appendChild(simpleWelcome);
}

// ===== CRÉATION DE MESSAGES (PETIT ÉCRAN) =====
function createMessage(text, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = isUser ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    
    const messageText = document.createElement('div');
    messageText.className = 'message-text';
    messageText.innerHTML = text.replace(/\n/g, '<br>');
    
    const time = document.createElement('div');
    time.className = 'message-time';
    time.textContent = getCurrentTime();
    
    content.appendChild(messageText);
    content.appendChild(time);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    
    return messageDiv;
}

// ===== AFFICHAGE DANS LE GRAND ÉCRAN (VERSION AMÉLIORÉE AVEC COULEURS) =====
function displayBotResponseInBigScreen(htmlText) {
    console.log('📺 Affichage dans le grand écran');
    
    const botMessageItem = document.createElement('div');
    botMessageItem.className = 'bot-message-item';
    botMessageItem.style.cssText = `
        background: white;
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 15px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        line-height: 1.8;
        animation: slideIn 0.5s ease-out;
    `;
    
    // ✅ PRÉSERVER LE HTML AVEC LES BALISES <div class="...">
    botMessageItem.innerHTML = processHTMLForDisplay(htmlText);
    
    elements.botResponses.appendChild(botMessageItem);
    scrollToBottom(elements.botResponses);
}

// ===== TRAITEMENT DU HTML POUR PRÉSERVER LES COULEURS =====
function processHTMLForDisplay(text) {
    /**
     * Cette fonction conserve les balises HTML du backend
     * ET convertit le markdown basique en HTML
     */
    
    let html = text;
    
    // Si le texte contient déjà des balises <div class="...">, on les garde
    if (html.includes('<div class=')) {
        // Ne rien faire, c'est déjà du HTML formaté
        return html;
    }
    
    // Sinon, convertir le markdown basique
    
    // Gras (**texte**)
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong style="color: #667eea; font-weight: 700;">$1</strong>');
    
    // Italique (*texte*)
    html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
    
    // Titres (lignes commençant par 📊, 🏥, etc.)
    html = html.replace(/^(📊|🏥|🧬|🤖|📚|💡|🚨|⚠️|✅|📋|ℹ️)\s*(.+)$/gm, 
        '<h3 style="color: #667eea; margin: 15px 0 10px 0; font-size: 1.2rem; font-weight: 700;">$1 $2</h3>');
    
    // Sauts de ligne
    html = html.replace(/\n\n/g, '<br><br>');
    html = html.replace(/\n/g, '<br>');
    
    // Listes (lignes commençant par • ou des chiffres suivis de .)
    html = html.replace(/^  •\s*(.+)$/gm, '<li style="margin-left: 20px;">$1</li>');
    html = html.replace(/^•\s*(.+)$/gm, '<li style="margin-left: 20px;">$1</li>');
    html = html.replace(/^(\d+)\.\s*(.+)$/gm, '<li style="margin-left: 20px; list-style-type: decimal;"><strong>$2</strong></li>');
    
    // Sections avec séparateurs (lignes de =)
    html = html.replace(/={70}/g, '<hr style="border: none; border-top: 2px solid #e5e7eb; margin: 20px 0;">');
    
    return html;
}

// ===== INJECTER LES STYLES CSS POUR LES COULEURS (SI MANQUANT) =====
function injectColorStyles() {
    if (document.getElementById('color-styles-injected')) return;
    
    const style = document.createElement('style');
    style.id = 'color-styles-injected';
    style.textContent = `
        /* ==================== STYLES COLORÉS POUR LE GRAND ÉCRAN ==================== */
        
        /* Diagnostic mis en évidence */
        .diagnosis-highlight {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            color: white !important;
            padding: 20px !important;
            border-radius: 15px !important;
            margin: 15px 0 !important;
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4) !important;
            font-weight: 700 !important;
        }
        
        .diagnosis-highlight strong {
            color: #ffd700 !important;
            text-shadow: 1px 1px 3px rgba(0,0,0,0.3) !important;
        }
        
        /* Infos patient */
        .patient-info {
            background: #f8f9fa !important;
            padding: 15px !important;
            border-radius: 10px !important;
            border-left: 5px solid #667eea !important;
            margin: 10px 0 !important;
        }
        
        /* Hypothèses alternatives */
        .hypotheses-section {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
            color: white !important;
            padding: 15px !important;
            border-radius: 12px !important;
            margin: 10px 0 !important;
        }
        
        /* Prédiction ML */
        .ml-prediction {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
            color: white !important;
            padding: 15px !important;
            border-radius: 12px !important;
            margin: 10px 0 !important;
        }
        
        /* Recommandations */
        .recommendations {
            background: #e8f5e9 !important;
            padding: 15px !important;
            border-radius: 12px !important;
            border-left: 5px solid #4caf50 !important;
            margin: 10px 0 !important;
        }
        
        /* Urgence critique */
        .urgency-critical {
            background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%) !important;
            color: white !important;
            padding: 20px !important;
            border-radius: 12px !important;
            margin: 15px 0 !important;
            font-weight: 700 !important;
            text-align: center !important;
            animation: pulse 2s infinite !important;
        }
        
        /* Urgence modérée */
        .urgency-moderate {
            background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%) !important;
            color: white !important;
            padding: 15px !important;
            border-radius: 12px !important;
            margin: 10px 0 !important;
        }
        
        /* Footer info */
        .footer-info {
            background: #f0f0f0 !important;
            padding: 15px !important;
            border-radius: 10px !important;
            margin: 10px 0 !important;
            text-align: center !important;
        }
        
        /* Menu interactif */
        .interactive-menu {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            color: white !important;
            padding: 25px !important;
            border-radius: 20px !important;
            margin: 20px 0 !important;
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.5) !important;
        }
        
        .menu-options {
            background: rgba(255, 255, 255, 0.15) !important;
            padding: 20px !important;
            border-radius: 15px !important;
            margin: 15px 0 !important;
        }
        
        .menu-options strong,
        .menu-options div {
            display: block !important;
            margin: 12px 0 !important;
            padding: 12px !important;
            background: rgba(255, 255, 255, 0.2) !important;
            border-radius: 10px !important;
            cursor: pointer !important;
            transition: all 0.3s !important;
            font-size: 1.05rem !important;
        }
        
        .menu-options strong:hover,
        .menu-options div:hover {
            background: rgba(255, 255, 255, 0.3) !important;
            transform: translateX(10px) !important;
        }
        
        .menu-number {
            font-size: 1.3rem !important;
            font-weight: 900 !important;
            color: #ffd700 !important;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3) !important;
        }
        
        @keyframes pulse {
            0%, 100% {
                box-shadow: 0 10px 30px rgba(255, 107, 107, 0.5);
            }
            50% {
                box-shadow: 0 10px 50px rgba(255, 107, 107, 0.8);
                transform: scale(1.02);
            }
        }
        
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        /* Titres colorés */
        .bot-message-item h3 {
            color: #667eea !important;
            margin: 15px 0 10px 0 !important;
            font-size: 1.2rem !important;
            font-weight: 700 !important;
        }
        
        /* Texte en gras coloré */
        .bot-message-item strong {
            color: #667eea !important;
            font-weight: 700 !important;
        }
        
        /* Listes */
        .bot-message-item li {
            margin: 8px 0 !important;
            line-height: 1.6 !important;
        }
        
        /* Séparateurs */
        .bot-message-item hr {
            border: none !important;
            border-top: 2px solid #e5e7eb !important;
            margin: 20px 0 !important;
        }
    `;
    
    document.head.appendChild(style);
    console.log('✅ Styles CSS colorés injectés');
}

// ===== MISE À JOUR DU DIAGNOSTIC =====
function updateDiagnosisPanel(data) {
    console.log('📊 Mise à jour du diagnostic:', data);
    
    if (!data.diagnosis || !data.diagnosis.has_diagnosis) {
        elements.diagnosisContent.innerHTML = '<p class="text-muted">Les informations apparaîtront ici après l\'analyse...</p>';
        return;
    }
    
    const diagnosis = data.diagnosis;
    const context = data.context || {};
    
    const urgencyLevel = diagnosis.urgency_level || 'Modéré';
    const urgencyClass = `urgency-${urgencyLevel.toLowerCase()}`;
    const urgencyEmoji = {
        'léger': '✅',
        'modéré': '⚠️',
        'grave': '🚨'
    }[urgencyLevel.toLowerCase()] || '❓';
    
    let html = `
        <div class="diagnosis-item" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px; border-radius: 12px; margin-bottom: 15px;">
            <h4 style="margin: 0 0 10px 0;"><i class="fas fa-diagnoses"></i> Diagnostic probable</h4>
            <p style="margin: 0; font-size: 1.2rem;"><strong>${diagnosis.diagnosis || 'En cours...'}</strong></p>
            <span class="urgency-badge ${urgencyClass}" style="display: inline-block; margin-top: 10px; padding: 5px 15px; background: rgba(255,255,255,0.3); border-radius: 20px; font-weight: 700;">
                ${urgencyEmoji} ${urgencyLevel.toUpperCase()}
            </span>
        </div>
    `;
    
    if (context.age) {
        html += `
        <div class="diagnosis-item">
            <h4><i class="fas fa-user"></i> Informations patient</h4>
            <p>Âge: ${context.age} ans</p>
        </div>
        `;
    }
    
    if (diagnosis.confidence) {
        html += `
        <div class="diagnosis-item" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); color: white; padding: 15px; border-radius: 12px; margin-bottom: 15px;">
            <h4 style="margin: 0 0 10px 0;"><i class="fas fa-chart-line"></i> Confiance</h4>
            <p style="margin: 0; font-size: 1.5rem;"><strong>${Math.round(diagnosis.confidence)}%</strong></p>
        </div>
        `;
    }
    
    if (diagnosis.risk_score) {
        html += `
        <div class="diagnosis-item" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 15px; border-radius: 12px; margin-bottom: 15px;">
            <h4 style="margin: 0 0 10px 0;"><i class="fas fa-exclamation-triangle"></i> Score de risque</h4>
            <p style="margin: 0; font-size: 1.5rem;"><strong>${diagnosis.risk_score}/10</strong></p>
        </div>
        `;
    }
    
    if (           

diagnosis.top3 && diagnosis.top3.length > 0) {
        html += `
        <div class="diagnosis-item" style="background: #e8f5e9; padding: 15px; border-radius: 12px; border-left: 5px solid #4caf50;">
            <h4><i class="fas fa-list-ol"></i> Diagnostics possibles</h4>
            <ol style="margin-left: 20px; margin-top: 10px;">
        `;
        diagnosis.top3.forEach(item => {
            html += `<li style="margin-bottom: 5px;"><strong>${item.diagnosis}</strong> (${Math.round(item.confidence)}%)</li>`;
        });
        html += `</ol></div>`;
    }
    
    if (diagnosis.recommendation) {
        html += `
        <div class="diagnosis-item" style="background: #fff3e0; padding: 15px; border-radius: 12px; border-left: 5px solid #ff9800;">
            <h4><i class="fas fa-lightbulb"></i> Recommandation</h4>
            <p>${diagnosis.recommendation}</p>
        </div>
        `;
    }
    
    html += `
        <div class="diagnosis-item" style="background: #fef3c7; border-left: 4px solid #f59e0b; padding: 15px; border-radius: 10px;">
            <h4 style="color: #92400e;"><i class="fas fa-info-circle"></i> Important</h4>
            <p style="font-size: 0.9rem; color: #92400e; margin: 0;">
                Ce diagnostic est indicatif. Consultez un professionnel.
            </p>
        </div>
    `;
    
    elements.diagnosisContent.innerHTML = html;
}


// ===== FONCTION sendMessage MISE À JOUR AVEC REDIRECTIONS =====
async function sendMessage(message) {
    if (!message.trim() || isProcessing) {
        console.log('Message vide ou traitement en cours');
        return;
    }
    
    console.log('📤 Envoi du message:', message);
    
    const userMessage = createMessage(message, true);
    elements.messages.appendChild(userMessage);
    scrollToBottom(elements.messages);
    
    elements.messageInput.value = '';
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include', // ⭐ AJOUTÉ pour les sessions
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        if (data.success) {
            // Petit écran (messages)
            const botMessage = createMessage(data.response, false);
            elements.messages.appendChild(botMessage);
            scrollToBottom(elements.messages);
            
            // ✅ GRAND ÉCRAN (avec couleurs HTML)
            displayBotResponseInBigScreen(data.response);
            
            // Panneau de diagnostic
            updateDiagnosisPanel(data);
            
            // ⭐ NOUVEAU : Gérer les redirections automatiques
            handleBotRedirections(data.response);
            
            console.log('✅ Message traité avec succès');
        } else {
            const errorText = data.error || 'Erreur inconnue';
            console.warn('⚠️ Erreur API:', errorText);
            const errorMessage = createMessage(`❌ Erreur : ${errorText}`, false);
            elements.messages.appendChild(errorMessage);
            scrollToBottom(elements.messages);
        }
    } catch (error) {
        console.error('❌ Erreur réseau ou serveur:', error);
        const errorMessage = createMessage(
            '❌ Erreur de connexion. Vérifiez votre réseau ou réessayez plus tard.',
            false
        );
        elements.messages.appendChild(errorMessage);
        scrollToBottom(elements.messages);
    } finally {
        hideLoading();
    }
}

// ⭐ NOUVELLE FONCTION : Gestion des redirections
function handleBotRedirections(botMessage) {
    /**
     * Détecte les balises de redirection dans la réponse du bot
     * Format attendu : **🔗 REDIRECT:/chemin**
     */
    
    // Recherche de la balise de redirection
    const redirectMatch = botMessage.match(/\*\*🔗 REDIRECT:(\/[a-z-]+)\*\*/i);
    
    if (redirectMatch) {
        const redirectPath = redirectMatch[1];
        console.log(`🔗 Redirection détectée vers: ${redirectPath}`);
        
        // Afficher un message de transition avec animation
        const transitionMessage = createMessage(
            `🔄 Redirection en cours vers ${redirectPath}...`,
            false
        );
        transitionMessage.style.background = 'linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%)';
        transitionMessage.style.fontWeight = '600';
        transitionMessage.style.animation = 'pulse 1s ease-in-out infinite';
        elements.messages.appendChild(transitionMessage);
        scrollToBottom(elements.messages);
        
        // Délai de 2 secondes pour laisser l'utilisateur lire
        setTimeout(() => {
            console.log(`➡️ Redirection en cours vers: ${redirectPath}`);
            
            // Effectuer la redirection selon le chemin
            switch(redirectPath) {
                case '/rendezvous':
                    console.log('📅 Redirection vers la page de rendez-vous');
                    window.location.href = '/rendezvous';
                    break;
                    
                case '/carnet-medical':
                    console.log('📋 Redirection vers le carnet médical');
                    window.location.href = '/carnet';
                    break;
                    
                case '/logout':
                    console.log('🔐 Déconnexion en cours...');
                    // Appeler l'API de déconnexion
                    fetch('/api/logout', {
                        method: 'POST',
                        credentials: 'include'
                    })
                    .then(response => response.json())
                    .then(data => {
                        console.log('✅ Déconnexion réussie');
                        // Redirection vers la page de connexion
                        window.location.href = '/acceuil';
                    })
                    .catch(err => {
                        console.error('❌ Erreur lors de la déconnexion:', err);
                        // Redirection quand même vers login en cas d'erreur
                        window.location.href = '/login';
                    });
                    break;
                    
                default:
                    console.warn(`⚠️ Chemin de redirection inconnu: ${redirectPath}`);
                    alert(`Redirection vers ${redirectPath} non configurée`);
            }
        }, 2000); // 2 secondes de délai
        
        return true; // Indique qu'une redirection a été détectée
    }
    
    return false; // Pas de redirection détectée
}


// ===== RÉINITIALISATION =====
async function resetConversation() {
    if (!confirm('Voulez-vous vraiment démarrer une nouvelle conversation ?')) {
        return;
    }
    
    console.log('🔄 Réinitialisation de la conversation');
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE}/reset`, {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.success) {
            elements.messages.innerHTML = '';
            elements.botResponses.innerHTML = '';
            elements.diagnosisContent.innerHTML = '<p class="text-muted">Les informations apparaîtront ici après l\'analyse...</p>';
            createWelcomeMessage();
            console.log('✅ Conversation réinitialisée');
        } else {
            alert(data.error || 'Impossible de réinitialiser la conversation');
        }
    } catch (error) {
        console.error('❌ Erreur reset:', error);
        alert('Erreur de connexion lors de la réinitialisation');
    } finally {
        hideLoading();
    }
}


// ⭐ FONCTION CORRIGÉE : Gestion des redirections avec détection améliorée
function handleBotRedirections(botMessage) {
    /**
     * Détecte les balises de redirection dans la réponse du bot
     * Format attendu : **🔗 REDIRECT:/chemin** ou 🔗 REDIRECT:/chemin
     * CORRECTION: Détection plus flexible des chemins
     */
    
    // Recherche de la balise de redirection (avec ou sans **)
    const redirectMatch = botMessage.match(/🔗\s*REDIRECT:\s*(\/[a-z-]+)/i);
    
    if (redirectMatch) {
        const redirectPath = redirectMatch[1].toLowerCase().trim();
        console.log(`🔗 Redirection détectée vers: ${redirectPath}`);
        
        // Afficher un message de transition dans le chat
        const transitionMessage = createMessage(
            `🔄 Redirection en cours vers ${getRedirectLabel(redirectPath)}...`,
            false
        );
        transitionMessage.classList.add('transition-redirect');
        elements.messages.appendChild(transitionMessage);
        scrollToBottom(elements.messages);
        
        // Créer et afficher l'overlay de redirection
        createRedirectOverlay(redirectPath);
        
        // Délai de 2 secondes pour l'animation
        setTimeout(() => {
            performRedirect(redirectPath);
        }, 2000);
        
        return true;
    }
    
    return false;
}

// ⭐ Obtenir le label lisible du chemin (CORRIGÉ)
function getRedirectLabel(path) {
    const labels = {
        '/rendezvous': 'Page de Prise de Rendez-vous',
        '/carnet': 'Carnet Médical Numérique',
        '/carnet-medical': 'Carnet Médical Numérique',
        '/localisation': 'Géolocalisation des Hôpitaux', 
        '/acceuil': 'Page d\'Accueil',
        '/logout': 'Déconnexion'
    };
    return labels[path] || path;
}


// ⭐ Créer un overlay visuel pendant la redirection (INCHANGÉ)
function createRedirectOverlay(redirectPath) {
    // Supprimer l'overlay existant s'il y en a un
    const existingOverlay = document.getElementById('redirect-overlay');
    if (existingOverlay) {
        existingOverlay.remove();
    }
    
    // Créer le nouvel overlay
    const overlay = document.createElement('div');
    overlay.id = 'redirect-overlay';
    overlay.className = 'redirect-overlay';
    
    overlay.innerHTML = `
        <div class="redirect-overlay-content">
            <div class="spinner"></div>
            <h2 style="color: #1e40af; margin: 20px 0 10px 0; font-size: 1.5rem;">
                🔄 Redirection en cours
            </h2>
            <p style="color: #64748b; font-size: 1.1rem; margin: 0;">
                Vers : <strong style="color: #0ea5e9;">${getRedirectLabel(redirectPath)}</strong>
            </p>
            <p style="color: #94a3b8; font-size: 0.9rem; margin-top: 15px;">
                Veuillez patienter quelques instants...
            </p>
        </div>
    `;
    
    document.body.appendChild(overlay);
}


// ⭐ Obtenir le label lisible du chemin
function getRedirectLabel(path) {
    const labels = {
        '/rendezvous': 'Page de Prise de Rendez-vous',
        '/carnet-medical': 'Carnet Médical Numérique',
        '/logout': 'Déconnexion'
    };
    return labels[path] || path;
}



//⭐ Effectuer la redirection (CORRIGÉ ET ÉTENDU)
function performRedirect(redirectPath) {
    console.log(`➡️ Redirection en cours vers: ${redirectPath}`);
    
    // Normaliser le chemin
    const normalizedPath = redirectPath.toLowerCase().trim();
    
    // Gestion des différents chemins possibles
    if (normalizedPath === '/rendezvous' || normalizedPath === '/rendez-vous') {
        console.log('📅 Redirection vers la page de rendez-vous');
        window.location.href = '/rendezvous';
    }
    else if (normalizedPath === '/carnet' || normalizedPath === '/carnet-medical') {
        console.log('📋 Redirection vers le carnet médical');
        window.location.href = '/carnet';
    }
    else if (normalizedPath === '/localisation' || normalizedPath === '/geolocalisation') {
        console.log('🗺️ Redirection vers la géolocalisation');
        
        // Afficher un message spécifique pour la géolocalisation
        const overlay = document.getElementById('redirect-overlay');
        if (overlay) {
            overlay.innerHTML = `
                <div class="redirect-overlay-content" style="background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%); border: 2px solid #3b82f6;">
                    <h2 style="color: #1e40af; margin: 0 0 10px 0; font-size: 1.5rem;">
                        🗺️ Géolocalisation activée
                    </h2>
                    <p style="color: #1e3a8a; margin: 0;">
                        Recherche des hôpitaux à proximité...
                    </p>
                </div>
            `;
        }
        
        // Redirection après 1 seconde
        setTimeout(() => {
            window.location.href = '/localisation';
        }, 1000);
    }
      

 
    
    else if (normalizedPath === '/acceuil' || normalizedPath === '/accueil') {
        console.log('🏠 Redirection vers l\'accueil');
        window.location.href = '/acceuil';
    }
    else if (normalizedPath === '/logout' || normalizedPath === '/deconnexion') {
        console.log('🔐 Déconnexion en cours...');
        
        // Afficher un message de déconnexion
        const overlay = document.getElementById('redirect-overlay');
        if (overlay) {
            overlay.innerHTML = `
                <div class="redirect-overlay-content">
                    <div class="spinner"></div>
                    <h2 style="color: #1e40af; margin: 20px 0 10px 0;">
                        🔐 Déconnexion en cours...
                    </h2>
                    <p style="color: #64748b; font-size: 1rem;">
                        Veuillez patienter...
                    </p>
                </div>
            `;
        }
        
        // Appeler l'API de déconnexion
        fetch('/api/logout', {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('✅ Déconnexion réussie:', data);
            
            // Afficher un message de succès
            if (overlay) {
                overlay.innerHTML = `
                    <div class="redirect-overlay-content" style="background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%); border: 2px solid #10b981;">
                        <h2 style="color: #065f46; margin: 0 0 10px 0; font-size: 1.5rem;">
                            ✅ Déconnexion réussie
                        </h2>
                        <p style="color: #047857; margin: 0;">
                            Redirection vers la page d'accueil...
                        </p>
                    </div>
                `;
            }
            
            // Redirection vers accueil après 1 seconde
            setTimeout(() => {
                window.location.href = '/acceuil';
            }, 1000);
        })
        .catch(err => {
            console.error('❌ Erreur lors de la déconnexion:', err);
            
            // Afficher un message d'erreur
            if (overlay) {
                overlay.innerHTML = `
                    <div class="redirect-overlay-content" style="background: #fee2e2; border: 2px solid #ef4444;">
                        <h2 style="color: #991b1b; margin: 0 0 10px 0;">
                            ⚠️ Erreur de déconnexion
                        </h2>
                        <p style="color: #b91c1c; margin: 0 0 5px 0;">
                            ${err.message}
                        </p>
                        <p style="color: #7f1d1d; font-size: 0.9rem;">
                            Redirection quand même...
                        </p>
                    </div>
                `;
            }
            
            // Redirection vers accueil quand même
            setTimeout(() => {
                window.location.href = '/acceuil';
            }, 1500);
        });
    }
    else {
        console.warn(`⚠️ Chemin de redirection inconnu: ${normalizedPath}`);
        
        // Supprimer l'overlay
        const overlay = document.getElementById('redirect-overlay');
        if (overlay) {
            overlay.innerHTML = `
                <div class="redirect-overlay-content" style="background: #fef3c7; border: 2px solid #f59e0b;">
                    <h2 style="color: #92400e; margin: 0 0 10px 0;">
                        ⚠️ Chemin inconnu
                    </h2>
                    <p style="color: #78350f; margin: 0;">
                        ${normalizedPath} n'est pas configuré
                    </p>
                </div>
            `;
            
            setTimeout(() => {
                overlay.remove();
            }, 2000);
        }
        
        alert(`❌ Redirection vers ${normalizedPath} non configurée`);
    }
}


function removeRedirectOverlay() {
    const overlay = document.getElementById('redirect-overlay');
    if (overlay) {
        overlay.style.animation = 'fadeOut 0.3s ease-out';
        setTimeout(() => {
            overlay.remove();
        }, 300);
    }
}

console.log('✅ Redirections corrigées et améliorées');



// ===== EVENT LISTENERS =====
elements.chatForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const message = elements.messageInput.value;
    sendMessage(message);
});

elements.resetBtn.addEventListener('click', resetConversation);

elements.quickBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const message = btn.dataset.message;
        elements.messageInput.value = message;
        elements.messageInput.focus();
    });
});

elements.messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        if (!isProcessing) {
            elements.chatForm.dispatchEvent(new Event('submit'));
        }
    }
});

// ===== INITIALISATION =====
document.addEventListener('DOMContentLoaded', () => {
    console.log('🏥 MediCare AI - Interface chargée');
    console.log('👤 Utilisateur:', USER_INFO);
    
    // Injecter les styles CSS pour les couleurs
    injectColorStyles();
    
    // Afficher le message de bienvenue personnalisé
    createWelcomeMessage();
    
    elements.messageInput.focus();
    
    fetch(`${API_BASE}/health`)
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                console.log('✅ API connectée:', data.status);
            }
        })
        .catch(err => {
            console.error('❌ Erreur API:', err);
        });
});

console.log('✅ app.js chargé');