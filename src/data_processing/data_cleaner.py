"""
data_cleaner.py – Nettoyage robuste et fusion intelligente
"""

import pandas as pd
import os
import numpy as np
from typing import Dict, List, Optional
import logging
from pathlib import Path
import re

# Configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger(__name__)

class MedicalDataCleaner:
    def __init__(self, raw_dir: str = 'data/raw', processed_dir: str = 'data/processed'):
        self.raw_dir = raw_dir
        self.processed_dir = processed_dir
        Path(self.processed_dir).mkdir(parents=True, exist_ok=True)
        
        # Mapping: pattern → catégorie
        self.file_to_category = {
            'covid': 'covid19',
            'diabete': 'diabete',
            'cardio': 'cardio',
            'heart': 'cardio',
            'effectifs': 'cardio',
            'tension': 'tension',
            'export': 'tension',
            'paludisme': 'paludisme',
            'dengue': 'dengue',
            'maux_ventre': 'gastro',
            'gastro': 'gastro'
        }
        
        self.standard_cols = ['age', 'symptome', 'gravite', 'diagnostic', 'recommandation', 'source']

    def clean_and_merge_all(self) -> Dict[str, pd.DataFrame]:
        """Nettoie + fusionne tous les fichiers par catégorie"""
        logger.info("\n" + "="*70)
        logger.info("DÉBUT DU NETTOYAGE INTELLIGENT")
        logger.info("="*70)
        
        grouped_dfs = {}
        csv_files = [f for f in os.listdir(self.raw_dir) if f.lower().endswith('.csv')]
        
        for file in csv_files:
            category = self._get_category(file)
            if not category:
                continue
                
            logger.info(f"\nTraitement: {file} → {category}")
            df = self._load_file(file)
            if df.empty:
                continue
                
            df = self._clean_file(df, file, category)
            if df.empty:
                continue
                
            # Fusionner avec les autres du même type
            if category not in grouped_dfs:
                grouped_dfs[category] = []
            grouped_dfs[category].append(df)
        
        # Fusion finale + sauvegarde
        final_datasets = {}
        for category, dfs in grouped_dfs.items():
            merged = pd.concat(dfs, ignore_index=True)
            merged = self._finalize_df(merged, category)
            final_datasets[category] = merged
            self._save(merged, category)
            logger.info(f"FINAL {category}: {len(merged)} lignes")
        
        logger.info(f"\n{len(final_datasets)} datasets fusionnés et sauvegardés")
        return final_datasets

    def _get_category(self, filename: str) -> Optional[str]:
        """Retourne la catégorie ou None"""
        lower = filename.lower()
        for pattern, cat in self.file_to_category.items():
            if pattern in lower:
                return cat
        return None

    def _load_file(self, filename: str) -> pd.DataFrame:
        path = os.path.join(self.raw_dir, filename)
        trials = [
            (';', 'utf-8'), (',', 'utf-8'),
            (';', 'latin-1'), (',', 'latin-1')
        ]
        for sep, enc in trials:
            try:
                df = pd.read_csv(path, sep=sep, encoding=enc, low_memory=False, on_bad_lines='skip')
                if len(df) > 0:
                    logger.info(f"   Chargé: {len(df)} lignes | sep='{sep}'")
                    return df
            except:
                continue
        logger.warning(f"   Échec lecture: {filename}")
        return pd.DataFrame()

    def _clean_file(self, df: pd.DataFrame, filename: str, category: str) -> pd.DataFrame:
        df = df.copy()
        df.columns = [c.strip().lower() for c in df.columns]
        df = df.replace(['', 'nan', 'null', '-'], np.nan)
        
        # Nettoyage par type
        if 'covid' in filename.lower():
            df = self._clean_covid(df)
        elif 'diabete' in filename.lower():
            df = self._clean_diabete(df)
        elif category in ['cardio', 'tension']:
            df = self._clean_cardio_tension(df, category)
        else:
            df = self._clean_generic(df, category)
        
        df['source'] = 'réel' if 'fr.csv' not in filename.lower() else 'synthétique'
        return df

    def _clean_covid(self, df: pd.DataFrame) -> pd.DataFrame:
        # Chercher colonne âge
        age_col = self._find_col(df, ['age', 'cl_age', 'âge'])
        df['age'] = pd.to_numeric(df[age_col].astype(str).str.extract(r'(\d+)')[0], errors='coerce') if age_col else np.nan
        
        # Symptômes par défaut
        df['symptome'] = 'fièvre, toux, fatigue'
        df['gravite'] = 'modéré'
        df['diagnostic'] = 'COVID-19'
        df['recommandation'] = 'Isolement, test PCR'
        return df

    def _clean_diabete(self, df: pd.DataFrame) -> pd.DataFrame:
        age_col = self._find_col(df, ['age', 'âge', 'an'])
        df['age'] = pd.to_numeric(df[age_col], errors='coerce') if age_col else np.nan
        df['symptome'] = 'soif excessive, fatigue'
        df['gravite'] = 'modéré'
        df['diagnostic'] = 'Diabète'
        df['recommandation'] = 'Bilan glycémique'
        return df

    def _clean_cardio_tension(self, df: pd.DataFrame, category: str) -> pd.DataFrame:
        age_col = self._find_col(df, ['age', 'âge'])
        df['age'] = pd.to_numeric(df[age_col], errors='coerce') if age_col else np.nan
        df['symptome'] = 'douleur thoracique' if category == 'cardio' else 'maux de tête'
        df['gravite'] = 'modéré'
        df['diagnostic'] = 'Cardiopathie' if category == 'cardio' else 'Hypertension'
        df['recommandation'] = 'Consultation cardiologue'
        return df

    def _clean_generic(self, df: pd.DataFrame, category: str) -> pd.DataFrame:
        df['age'] = np.nan
        df['symptome'] = 'symptômes non spécifiés'
        df['gravite'] = 'léger'
        df['diagnostic'] = category.title()
        df['recommandation'] = 'Suivi médical'
        return df

    def _find_col(self, df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
        cols = [c for c in df.columns if any(cand in c for cand in candidates)]
        return cols[0] if cols else None

    def _finalize_df(self, df: pd.DataFrame, category: str) -> pd.DataFrame:
        # Garder seulement les colonnes standard
        for col in self.standard_cols:
            if col not in df.columns:
                df[col] = np.nan
        
        # Normalisation
        df['age'] = df['age'].clip(0, 120)
        df['gravite'] = df['gravite'].fillna('modéré').str.lower()
        df['gravite'] = df['gravite'].replace({
            'léger': 'léger', 'light': 'léger',
            'modéré': 'modéré', 'moderate': 'modéré',
            'grave': 'grave', 'severe': 'grave'
        })
        
        # Supprimer seulement si TOUTES les colonnes critiques manquent
        critical = ['symptome', 'diagnostic']
        df = df.dropna(subset=critical, how='all')
        
        return df[self.standard_cols].reset_index(drop=True)

    def _save(self, df: pd.DataFrame, category: str):
        path = os.path.join(self.processed_dir, f"{category}_cleaned.csv")
        df.to_csv(path, index=False, encoding='utf-8', sep=';')
        logger.info(f"   Sauvegardé: {path} ({len(df)} lignes)")


# === FONCTION PRINCIPALE ===
def clean_medical_data():
    cleaner = MedicalDataCleaner()
    return cleaner.clean_and_merge_all()


# === EXÉCUTION ===
if __name__ == "__main__":
    datasets = clean_medical_data()
    print("\nRÉSUMÉ:")
    for cat, df in datasets.items():
        print(f"{cat}: {len(df)} lignes")