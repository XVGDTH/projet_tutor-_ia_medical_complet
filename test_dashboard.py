"""
test_dashboard.py
Script de test pour vérifier les données du dashboard
"""

from pymongo import MongoClient
from datetime import datetime
from collections import defaultdict

# Connexion MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['medicare_ai']

print("="*80)
print("🔍 VÉRIFICATION DES DONNÉES POUR LE DASHBOARD")
print("="*80)

# ==================== TEST 1 : COMPTAGES GLOBAUX ====================
print("\n📊 TEST 1 : Comptages globaux")
print("-"*80)

total_users = db.users.count_documents({})
total_messages = db.user_conversations.count_documents({})
total_appointments = db.appointments.count_documents({})
sessions = db.user_conversations.distinct('session_id')
total_sessions = len(sessions)

print(f"✅ Utilisateurs : {total_users}")
print(f"✅ Messages : {total_messages}")
print(f"✅ Conversations : {total_sessions}")
print(f"✅ Rendez-vous : {total_appointments}")

if total_messages == 0:
    print("\n⚠️ PROBLÈME : Aucun message dans user_conversations !")
    print("   → Solution : Avoir au moins une conversation sur /chat")

if total_appointments == 0:
    print("\n⚠️ PROBLÈME : Aucun rendez-vous dans appointments !")
    print("   → Solution : Prendre au moins un RDV sur /rendezvous")

# ==================== TEST 2 : MESSAGES PAR PÉRIODE ====================
print("\n\n📈 TEST 2 : Messages par période")
print("-"*80)

messages = list(db.user_conversations.find({}))

if not messages:
    print("❌ AUCUN MESSAGE TROUVÉ !")
else:
    print(f"Total de messages trouvés : {len(messages)}")
    
    # Grouper par jour
    grouped = defaultdict(int)
    
    for msg in messages:
        timestamp = msg.get('timestamp')
        if timestamp:
            key = timestamp.strftime('%Y-%m-%d')
            grouped[key] += 1
    
    # Afficher les résultats
    result = [{'period': k, 'count': v} for k, v in sorted(grouped.items())]
    
    print(f"\n📅 Messages groupés par jour :")
    for item in result:
        print(f"   {item['period']}: {item['count']} messages")
    
    if not result:
        print("❌ PROBLÈME : Les messages n'ont pas de champ 'timestamp' !")
        
        # Vérifier le premier message
        first_msg = messages[0]
        print(f"\n🔍 Structure du premier message :")
        print(f"   Clés disponibles : {list(first_msg.keys())}")
        
        if 'timestamp' not in first_msg:
            print("\n⚠️ SOLUTION : Ajouter le champ 'timestamp' aux messages")
            print("   Commande MongoDB :")
            print("   db.user_conversations.updateMany(")
            print("     { timestamp: { $exists: false } },")
            print("     { $set: { timestamp: new Date() } }")
            print("   )")

# ==================== TEST 3 : RENDEZ-VOUS PAR PÉRIODE ====================
print("\n\n📅 TEST 3 : Rendez-vous par période")
print("-"*80)

appointments = list(db.appointments.find({}))

if not appointments:
    print("❌ AUCUN RENDEZ-VOUS TROUVÉ !")
else:
    print(f"Total de rendez-vous trouvés : {len(appointments)}")
    
    # Grouper par jour
    grouped = defaultdict(int)
    
    for appt in appointments:
        created_at = appt.get('created_at')
        if created_at:
            key = created_at.strftime('%Y-%m-%d')
            grouped[key] += 1
    
    # Afficher les résultats
    result = [{'period': k, 'count': v} for k, v in sorted(grouped.items())]
    
    print(f"\n📅 Rendez-vous groupés par jour :")
    for item in result:
        print(f"   {item['period']}: {item['count']} RDV")
    
    if not result:
        print("❌ PROBLÈME : Les RDV n'ont pas de champ 'created_at' !")
        
        # Vérifier le premier RDV
        first_appt = appointments[0]
        print(f"\n🔍 Structure du premier RDV :")
        print(f"   Clés disponibles : {list(first_appt.keys())}")
        
        if 'created_at' not in first_appt:
            print("\n⚠️ SOLUTION : Ajouter le champ 'created_at' aux RDV")
            print("   Commande MongoDB :")
            print("   db.appointments.updateMany(")
            print("     { created_at: { $exists: false } },")
            print("     { $set: { created_at: new Date() } }")
            print("   )")

# ==================== TEST 4 : EXEMPLE DE DONNÉES ====================
print("\n\n🔍 TEST 4 : Exemples de données")
print("-"*80)

# Premier message
if messages:
    print("Premier message :")
    msg = messages[0]
    print(f"  - user_email: {msg.get('user_email', 'MANQUANT')}")
    print(f"  - message: {msg.get('message', 'MANQUANT')[:50]}...")
    print(f"  - timestamp: {msg.get('timestamp', 'MANQUANT')}")
    print(f"  - is_user: {msg.get('is_user', 'MANQUANT')}")

# Premier RDV
if appointments:
    print("\nPremier rendez-vous :")
    appt = appointments[0]
    print(f"  - user_email: {appt.get('user_email', 'MANQUANT')}")
    print(f"  - disease_type: {appt.get('disease_type', 'MANQUANT')}")
    print(f"  - hospital: {appt.get('hospital', 'MANQUANT')}")
    print(f"  - created_at: {appt.get('created_at', 'MANQUANT')}")

# ==================== RÉSUMÉ ====================
print("\n" + "="*80)
print("📝 RÉSUMÉ")
print("="*80)

issues = []

if total_users == 0:
    issues.append("❌ Aucun utilisateur → Inscrivez-vous sur /signup")

if total_messages == 0:
    issues.append("❌ Aucun message → Ayez une conversation sur /chat")
elif messages and 'timestamp' not in messages[0]:
    issues.append("❌ Messages sans 'timestamp' → Exécuter la commande MongoDB")

if total_appointments == 0:
    issues.append("❌ Aucun RDV → Prenez un RDV sur /rendezvous")
elif appointments and 'created_at' not in appointments[0]:
    issues.append("❌ RDV sans 'created_at' → Exécuter la commande MongoDB")

if issues:
    print("\n⚠️ PROBLÈMES DÉTECTÉS :")
    for issue in issues:
        print(f"  {issue}")
else:
    print("\n✅ TOUT EST OK ! Les graphiques devraient s'afficher correctement.")

print("\n" + "="*80)