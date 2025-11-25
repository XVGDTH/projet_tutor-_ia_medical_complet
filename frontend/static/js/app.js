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
    // Par défaut, utiliser le prénom pour deviner
    // Tu peux améliorer cette logique si tu stockes le genre dans la BD
    const firstName = getFirstName(fullname).toLowerCase();
    
    // Liste de prénoms féminins courants (à compléter)
    const femaleNames = ['marie', 'sarah', 'sophie', 'julie', 'laura', 'emma', 'claire', 'alice', 'lucie', 'lea', 'fatima', 'aissata', 'aminata'];
    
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
        <div class="bot-message-item welcome-message" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 25px; border-left: none;">
            <h2 style="margin: 0 0 15px 0; font-size: 1.8rem;">
                <i class="fas fa-hand-sparkles"></i> Bonjour ${title} ${firstName} !
            </h2>
            
            <p style="margin: 0 0 10px 0; font-size: 1.1rem; line-height: 1.6;">
    Bienvenue sur <strong style="color: #FFC107; background: linear-gradient(90deg, #FFD700, #FFA000); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 1.4rem; font-weight: 900; letter-spacing: 1px;">MediCare AI</strong>, votre assistant médical personnel.
</p>
            <p style="margin: 0 0 10px 0; line-height: 1.6;">
                Je suis là pour comprendre vos symptômes , les analyser, les diagnostiquer et vous orienter vers les meilleurs soins.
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

// ===== CRÉATION DE MESSAGES =====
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

// ===== AFFICHAGE DANS LE GRAND ÉCRAN =====
function displayBotResponseInBigScreen(text) {
    console.log('📺 Affichage dans le grand écran:', text);
    
    const botMessageItem = document.createElement('div');
    botMessageItem.className = 'bot-message-item';
    
    const paragraphs = text.split('\n').filter(p => p.trim());
    paragraphs.forEach(paragraph => {
        const p = document.createElement('p');
        p.innerHTML = paragraph;
        botMessageItem.appendChild(p);
    });
    
    elements.botResponses.appendChild(botMessageItem);
    scrollToBottom(elements.botResponses);
    
    botMessageItem.style.animation = 'slideIn 0.5s ease-out';
}

// ===== MISE À JOUR DU DIAGNOSTIC =====
function updateDiagnosisPanel(data) {
    console.log(' Mise à jour du diagnostic:', data);
    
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
        <div class="diagnosis-item">
            <h4><i class="fas fa-diagnoses"></i> Diagnostic probable</h4>
            <p><strong>${diagnosis.diagnosis || 'En cours...'}</strong></p>
            <span class="urgency-badge ${urgencyClass}">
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
        <div class="diagnosis-item">
            <h4><i class="fas fa-chart-line"></i> Confiance</h4>
            <p><strong>${Math.round(diagnosis.confidence)}%</strong></p>
        </div>
        `;
    }
    
    if (diagnosis.risk_score) {
        html += `
        <div class="diagnosis-item">
            <h4><i class="fas fa-exclamation-triangle"></i> Score de risque</h4>
            <p><strong>${diagnosis.risk_score}/10</strong></p>
        </div>
        `;
    }
    
    if (diagnosis.top3 && diagnosis.top3.length > 0) {
        html += `
        <div class="diagnosis-item">
            <h4><i class="fas fa-list-ol"></i> Diagnostics possibles</h4>
            <ol style="margin-left: 20px; margin-top: 10px;">
        `;
        diagnosis.top3.forEach(item => {
            html += `<li style="margin-bottom: 5px;">${item.diagnosis} (${Math.round(item.confidence)}%)</li>`;
        });
        html += `</ol></div>`;
    }
    
    if (diagnosis.recommendation) {
        html += `
        <div class="diagnosis-item">
            <h4><i class="fas fa-lightbulb"></i> Recommandation</h4>
            <p>${diagnosis.recommendation}</p>
        </div>
        `;
    }
    
    html += `
        <div class="diagnosis-item" style="background: #fef3c7; border-left: 4px solid #f59e0b;">
            <h4><i class="fas fa-info-circle"></i> Important</h4>
            <p style="font-size: 0.9rem; color: #92400e;">
                Ce diagnostic est indicatif. Consultez un professionnel.
            </p>
        </div>
    `;
    
    elements.diagnosisContent.innerHTML = html;
}

// ===== ENVOI DE MESSAGE =====


// async function sendMessage(message) {
//     if (!message.trim() || isProcessing) {
//         console.log('⚠️ Message vide ou traitement en cours');
//         return;
//     }
    
//     console.log('📤 Envoi du message:', message);
    
//     const userMessage = createMessage(message, true);
//     elements.messages.appendChild(userMessage);
//     scrollToBottom(elements.messages);
    
//     elements.messageInput.value = '';
//     showLoading();
    
//     try {
//         const response = await fetch(`${API_BASE}/chat`, {
//             method: 'POST',
//             headers: {
//                 'Content-Type': 'application/json'
//             },
//             body: JSON.stringify({ message })
//         });
        
//         console.log('📥 Réponse reçue, status:', response.status);
        
//         const data = await response.json();
//         console.log('📊 Données:', data);
        
//         if (data.success) {
//             const botMessage = createMessage(data.response, false);
//             elements.messages.appendChild(botMessage);
//             scrollToBottom(elements.messages);
            
//             displayBotResponseInBigScreen(data.response);
//             updateDiagnosisPanel(data);
            
//             console.log('✅ Message sauvegardé dans MongoDB');
//         } else {
//             throw new Error(data.error || 'Erreur inconnue');
//         }
//     } catch (error) {
//         console.error('❌ Erreur:', error);
//         const errorMessage = createMessage(
//             '❌ Erreur. Veuillez réessayer.',
//             false
//         );
//         elements.messages.appendChild(errorMessage);
//         scrollToBottom(elements.messages);
//     } finally {
//         hideLoading();
//     }
// }


// ===== ENVOI DE MESSAGE (VERSION CORRIGÉE ET INFAILLIBLE) =====
async function sendMessage(message) {
    if (!message.trim() || isProcessing) {
        console.log('Message vide ou traitement en cours');
        return;
    }
    
    console.log('Envoi du message:', message);
    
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
            body: JSON.stringify({ message })
        });

        // ON LIT LE JSON QUOI QU'IL ARRIVE
        const data = await response.json();

        // ON REGARDE UNIQUEMENT data.success → C'EST LA VÉRITÉ ABSOLUE
        if (data.success) {
            const botMessage = createMessage(data.response, false);
            elements.messages.appendChild(botMessage);
            scrollToBottom(elements.messages);
            
            displayBotResponseInBigScreen(data.response);
            updateDiagnosisPanel(data);
            
            console.log('Message traité avec succès');
        } else {
            // Erreur logique (ex: pas authentifié, quota dépassé, etc.)
            const errorText = data.error || 'Erreur inconnue';
            console.warn('Erreur API:', errorText);
            const errorMessage = createMessage(`Erreur : ${errorText}`, false);
            elements.messages.appendChild(errorMessage);
            scrollToBottom(elements.messages);
        }
    } catch (error) {
        // Erreur réseau ou serveur down
        console.error('Erreur réseau ou serveur:', error);
        const errorMessage = createMessage(
            'Erreur de connexion. Vérifiez votre réseau ou réessayez plus tard.',
            false
        );
        elements.messages.appendChild(errorMessage);
        scrollToBottom(elements.messages);
    } finally {
        hideLoading();
    }
}



// ===== RÉINITIALISATION (CORRIGÉE) =====
async function resetConversation() {
    if (!confirm('Voulez-vous vraiment démarrer une nouvelle conversation ?')) {
        return;
    }
    
    console.log('Réinitialisation de la conversation');
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE}/reset`, {
            method: 'POST'
        });
        
        const data = await response.json();  // Toujours lire le JSON
        
        if (data.success) {
            elements.messages.innerHTML = '';
            elements.diagnosisContent.innerHTML = '<p class="text-muted">Les informations apparaîtront ici après l\'analyse...</p>';
            createWelcomeMessage();
            console.log('Conversation réinitialisée');
        } else {
            alert(data.error || 'Impossible de réinitialiser la conversation');
        }
    } catch (error) {
        console.error('Erreur reset:', error);
        alert('Erreur de connexion lors de la réinitialisation');
    } finally {
        hideLoading();
    }
}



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
            console.error(' Erreur API:', err);
        });
});

console.log(' app.js chargé');