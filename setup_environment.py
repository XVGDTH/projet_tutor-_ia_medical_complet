"""
Script de configuration initiale de l'environnement
Exécuter ce script en premier pour configurer le projet
"""

import os
import subprocess
import sys

def create_project_structure():
    """Crée l'arborescence complète du projet"""
    
    directories = [
        'data/raw',
        'data/processed',
        'data/models',
        'src/data_processing',
        'src/nlp',
        'src/ml_models',
        'src/chatbot',
        'src/api',
        'src/utils',
        'frontend/static/css',
        'frontend/static/js',
        'frontend/static/images',
        'frontend/templates',
        'notebooks',
        'tests',
        'docs'
    ]
    
    print("🔨 Création de l'arborescence du projet...")
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        # Créer __init__.py pour les packages Python
        if directory.startswith('src/') or directory == 'tests':
            init_file = os.path.join(directory, '__init__.py')
            if not os.path.exists(init_file):
                with open(init_file, 'w') as f:
                    f.write('"""Module {}"""\n'.format(directory.replace('/', '.')))
    
    print("✅ Arborescence créée avec succès!")

def install_dependencies():
    """Installe toutes les dépendances Python"""
    
    print("\n📦 Installation des dépendances...")
    
    try:
        # Mise à jour de pip
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])
        
        # Installation depuis requirements.txt
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        
        print("✅ Dépendances installées avec succès!")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'installation des dépendances: {e}")
        return False
    
    return True

def download_nltk_data():
    """Télécharge les données NLTK nécessaires"""
    
    print("\n📥 Téléchargement des ressources NLTK...")
    
    import nltk
    
    resources = [
        'punkt',
        'stopwords',
        'wordnet',
        'averaged_perceptron_tagger'
    ]
    
    for resource in resources:
        try:
            nltk.download(resource, quiet=True)
            print(f"✅ {resource} téléchargé")
        except Exception as e:
            print(f"⚠️  Erreur avec {resource}: {e}")

def download_spacy_model():
    """Télécharge le modèle spaCy français"""
    
    print("\n📥 Téléchargement du modèle spaCy français...")
    
    try:
        subprocess.check_call([
            sys.executable, '-m', 'spacy', 'download', 'fr_core_news_md'
        ])
        print("✅ Modèle spaCy français installé!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors du téléchargement du modèle spaCy: {e}")

def create_env_file():
    """Crée le fichier .env avec les configurations de base"""
    
    print("\n📝 Création du fichier .env...")
    
    env_content = """# Configuration du Chatbot Médical

# Environnement
ENVIRONMENT=development

# Base de données
DB_PATH=data/chatbot.db

# API Configuration
API_HOST=0.0.0.0
API_PORT=5000
SECRET_KEY=votre-cle-secrete-ici-changez-la

# Modèles
MODEL_PATH=data/models/
MAX_TOKENS=512

# Sécurité
ENCRYPT_DATA=True
LOG_LEVEL=INFO

# Performance
RESPONSE_TIME_TARGET=2.0
AVAILABILITY_TARGET=0.999

# Langues supportées
SUPPORTED_LANGUAGES=fr,en
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Fichier .env créé!")
    else:
        print("ℹ️  Le fichier .env existe déjà")

def create_gitignore():
    """Crée le fichier .gitignore"""
    
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Jupyter Notebook
.ipynb_checkpoints

# Environnement
.env
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo

# Données
data/raw/*.csv
data/raw/*.xlsx
data/models/*.pkl
data/models/*.h5

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db
"""
    
    with open('.gitignore', 'w') as f:
        f.write(gitignore_content)
    print("✅ Fichier .gitignore créé!")

def main():
    """Fonction principale de configuration"""
    
    print("=" * 60)
    print("🏥 CONFIGURATION DU CHATBOT MÉDICAL")
    print("=" * 60)
    
    # 1. Créer l'arborescence
    create_project_structure()
    
    # 2. Créer les fichiers de configuration
    create_env_file()
    create_gitignore()
    
    # 3. Installer les dépendances
    if install_dependencies():
        # 4. Télécharger les ressources NLP
        download_nltk_data()
        download_spacy_model()
    
    print("\n" + "=" * 60)
    print("✨ Configuration terminée avec succès!")
    print("=" * 60)
    print("\n📋 Prochaines étapes:")
    print("1. Télécharger les datasets dans data/raw/")
    print("2. Exécuter les notebooks dans l'ordre (01, 02, 03...)")
    print("3. Lancer l'application avec: python main.py")
    print("\n💡 Consultez README.md pour plus d'informations")

if __name__ == "__main__":
    main()