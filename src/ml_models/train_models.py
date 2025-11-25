# src/ml_models/train_models.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler
import joblib
import os

# ================== CHEMIN FIXE POUR TON PC ==================
CSV_PATH = r"C:\\Users\\USER\\Desktop\\Nouveau dossier\\data\\data\\disease_symptoms_42_french.csv"

print("Chargement du dataset...")
df = pd.read_csv(CSV_PATH)
print(f"Dataset chargé : {len(df)} lignes")

# ================== Tous les symptômes uniques ==================
all_symptoms = set()
for col in df.columns[1:]:
    for val in df[col].dropna():
        all_symptoms.add(str(val).lower().strip())
all_symptoms = sorted(list(all_symptoms))
print(f"Nombre de symptômes uniques : {len(all_symptoms)}")

# ================== Vectorisation binaire ==================
X = np.zeros((len(df), len(all_symptoms)))
y = df['disease'].values

for i, row in df.iterrows():
    for symp in row[1:].dropna():
        symp_clean = str(symp).lower().strip()
        if symp_clean in all_symptoms:
            X[i, all_symptoms.index(symp_clean)] = 1

print("Vectorisation terminée")

# ================== SPLIT SANS stratify (c'est la solution) ==================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42   # ← PLUS DE stratify=y
)

# ================== Scaler ==================
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ================== Entraînement ==================
print("Entraînement en cours...")

rf = RandomForestClassifier(n_estimators=500, class_weight='balanced', random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
print(f"Random Forest  → Accuracy: {rf.score(X_test, y_test):.4f}")

lr = LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42)
lr.fit(X_train_scaled, y_train)
print(f"Logistic Reg   → Accuracy: {lr.score(X_test_scaled, y_test):.4f}")

nb = GaussianNB()
nb.fit(X_train, y_train)
print(f"Naive Bayes    → Accuracy: {nb.score(X_test, y_test):.4f}")

# ================== Sauvegarde ==================
MODELS_DIR = r"C:\Users\USER\Desktop\Nouveau dossier\models"
os.makedirs(MODELS_DIR, exist_ok=True)

joblib.dump(rf, os.path.join(MODELS_DIR, "random_forest.pkl"))
joblib.dump(lr, os.path.join(MODELS_DIR, "logistic_regression.pkl"))
joblib.dump(nb, os.path.join(MODELS_DIR, "naive_bayes.pkl"))
joblib.dump(scaler, os.path.join(MODELS_DIR, "scaler.pkl"))
joblib.dump(all_symptoms, os.path.join(MODELS_DIR, "symptom_list.pkl"))

print("TOUT EST ENTRAÎNÉ ET SAUVEGARDÉ CORRECTEMENT !")
print("Tu peux maintenant lancer ton chatbot sans aucun problème.")