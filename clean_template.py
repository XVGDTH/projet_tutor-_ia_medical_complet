"""
clean_template.py
Script pour nettoyer les erreurs de syntaxe Jinja2 dans acceuil.html
Remplace {% comment %} par {# (syntaxe Jinja2 correcte)
"""

import os
import re

def clean_jinja_template(file_path):
    """Nettoie un template Jinja2 des balises Django incorrectes"""
    
    print(f"🔧 Nettoyage de {file_path}...")
    
    # Lire le fichier
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"❌ Fichier non trouvé : {file_path}")
        return False
    
    # Sauvegarder une copie de backup
    backup_path = file_path + '.backup'
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"💾 Backup créé : {backup_path}")
    
    # Compter les occurrences
    count_comment = content.count('{% comment %}')
    count_endcomment = content.count('{% endcomment %}')
    
    print(f"📊 Trouvé :")
    print(f"   - {count_comment} occurrences de '{{% comment %}}'")
    print(f"   - {count_endcomment} occurrences de '{{% endcomment %}}'")
    
    if count_comment == 0 and count_endcomment == 0:
        print("✅ Aucune erreur trouvée !")
        return True
    
    # Remplacer les balises Django par Jinja2
    original_content = content
    
    # Méthode 1 : Supprimer complètement les commentaires
    content = re.sub(r'{%\s*comment\s*%}.*?{%\s*endcomment\s*%}', '', content, flags=re.DOTALL)
    
    # Méthode 2 : Convertir en commentaires Jinja2
    content = content.replace('{% comment %}', '{#')
    content = content.replace('{% endcomment %}', '#}')
    
    # Vérifier si des changements ont été faits
    if content == original_content:
        print("⚠️ Aucun changement effectué")
        return False
    
    # Écrire le fichier nettoyé
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ Fichier nettoyé avec succès !")
    print(f"📝 {len(original_content) - len(content)} caractères supprimés")
    
    return True


def main():
    """Fonction principale"""
    print("\n" + "="*70)
    print("🧹 NETTOYEUR DE TEMPLATES JINJA2")
    print("="*70 + "\n")
    
    # Chemin vers le fichier
    file_path = "frontend/templates/acceuil.html"
    
    # Vérifier si le fichier existe
    if not os.path.exists(file_path):
        print(f"❌ Fichier non trouvé : {file_path}")
        print("\n💡 Vérifiez que vous exécutez le script depuis la racine du projet")
        return
    
    # Nettoyer le fichier
    success = clean_jinja_template(file_path)
    
    if success:
        print("\n" + "="*70)
        print("🎉 NETTOYAGE TERMINÉ !")
        print("="*70)
        print("\n💡 Prochaines étapes :")
        print("   1. Relancez votre serveur : python main.py")
        print("   2. Ouvrez : http://localhost:5000")
        print("\n⚠️ Si l'erreur persiste, consultez le backup : acceuil.html.backup")
    else:
        print("\n❌ Le nettoyage a échoué")
        print("💡 Essayez de remplacer manuellement le fichier")


if __name__ == "__main__":
    main()