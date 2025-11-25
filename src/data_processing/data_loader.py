"""
Module de chargement des datasets médicaux
Gère le chargement de tous les datasets en français
"""

import pandas as pd
import os
from typing import Dict, List, Tuple
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MedicalDataLoader:
    """Classe pour charger tous les datasets médicaux"""
    
    def __init__(self, data_dir: str = 'data/raw'):
        """
        Initialise le loader
        
        Args:
            data_dir: Répertoire contenant les données brutes
        """
        self.data_dir = data_dir
        self.datasets = {}
        
    def load_covid19_data(self) -> pd.DataFrame:
        """
        Charge les données COVID-19
        
        Returns:
            DataFrame avec les données COVID-19
        """
        logger.info("Chargement des données COVID-19...")
        
        try:
            # Essayer de charger depuis le fichier local
            file_path = os.path.join(self.data_dir, 'covid19_fr.csv')
            
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                # Créer un dataset d'exemple si le fichier n'existe pas
                logger.warning("Fichier COVID-19 non trouvé. Création d'un dataset d'exemple...")
                df = self._create_sample_covid_data()
                df.to_csv(file_path, index=False, encoding='utf-8')
            
            self.datasets['covid19'] = df
            logger.info(f"✅ COVID-19: {len(df)} enregistrements chargés")
            return df
            
        except Exception as e:
            logger.error(f"❌ Erreur lors du chargement COVID-19: {e}")
            return pd.DataFrame()
    
    def load_paludisme_data(self) -> pd.DataFrame:
        """Charge les données du paludisme"""
        logger.info("Chargement des données du paludisme...")
        
        try:
            file_path = os.path.join(self.data_dir, 'paludisme_fr.csv')
            
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                df = self._create_sample_paludisme_data()
                df.to_csv(file_path, index=False, encoding='utf-8')
            
            self.datasets['paludisme'] = df
            logger.info(f"✅ Paludisme: {len(df)} enregistrements chargés")
            return df
            
        except Exception as e:
            logger.error(f"❌ Erreur paludisme: {e}")
            return pd.DataFrame()
    
    def load_cardio_data(self) -> pd.DataFrame:
        """Charge les données cardiovasculaires"""
        logger.info("Chargement des données cardiovasculaires...")
        
        try:
            file_path = os.path.join(self.data_dir, 'cardio_pulmonaire_fr.csv')
            
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                df = self._create_sample_cardio_data()
                df.to_csv(file_path, index=False, encoding='utf-8')
            
            self.datasets['cardio'] = df
            logger.info(f"✅ Cardio: {len(df)} enregistrements chargés")
            return df
            
        except Exception as e:
            logger.error(f"❌ Erreur cardio: {e}")
            return pd.DataFrame()
    
    def load_gastro_data(self) -> pd.DataFrame:
        """Charge les données gastro-intestinales (maux de ventre)"""
        logger.info("Chargement des données gastro...")
        
        try:
            file_path = os.path.join(self.data_dir, 'maux_ventre_fr.csv')
            
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                df = self._create_sample_gastro_data()
                df.to_csv(file_path, index=False, encoding='utf-8')
            
            self.datasets['gastro'] = df
            logger.info(f"✅ Gastro: {len(df)} enregistrements chargés")
            return df
            
        except Exception as e:
            logger.error(f"❌ Erreur gastro: {e}")
            return pd.DataFrame()
    
    def load_dengue_data(self) -> pd.DataFrame:
        """Charge les données de la dengue"""
        logger.info("Chargement des données dengue...")
        
        try:
            file_path = os.path.join(self.data_dir, 'dengue_fr.csv')
            
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                df = self._create_sample_dengue_data()
                df.to_csv(file_path, index=False, encoding='utf-8')
            
            self.datasets['dengue'] = df
            logger.info(f"✅ Dengue: {len(df)} enregistrements chargés")
            return df
            
        except Exception as e:
            logger.error(f"❌ Erreur dengue: {e}")
            return pd.DataFrame()
    
    def load_diabete_data(self) -> pd.DataFrame:
        """Charge les données du diabète"""
        logger.info("Chargement des données diabète...")
        
        try:
            file_path = os.path.join(self.data_dir, 'diabete_fr.csv')
            
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                df = self._create_sample_diabete_data()
                df.to_csv(file_path, index=False, encoding='utf-8')
            
            self.datasets['diabete'] = df
            logger.info(f"✅ Diabète: {len(df)} enregistrements chargés")
            return df
            
        except Exception as e:
            logger.error(f"❌ Erreur diabète: {e}")
            return pd.DataFrame()
    
    def load_tension_data(self) -> pd.DataFrame:
        """Charge les données de tension artérielle"""
        logger.info("Chargement des données tension...")
        
        try:
            file_path = os.path.join(self.data_dir, 'tension_fr.csv')
            
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                df = self._create_sample_tension_data()
                df.to_csv(file_path, index=False, encoding='utf-8')
            
            self.datasets['tension'] = df
            logger.info(f"✅ Tension: {len(df)} enregistrements chargés")
            return df
            
        except Exception as e:
            logger.error(f"❌ Erreur tension: {e}")
            return pd.DataFrame()
    
    def load_all_datasets(self) -> Dict[str, pd.DataFrame]:
        """
        Charge tous les datasets
        
        Returns:
            Dictionnaire avec tous les datasets chargés
        """
        logger.info("\n" + "="*60)
        logger.info("🏥 CHARGEMENT DE TOUS LES DATASETS MÉDICAUX")
        logger.info("="*60 + "\n")
        
        self.load_covid19_data()
        self.load_paludisme_data()
        self.load_cardio_data()
        self.load_gastro_data()
        self.load_dengue_data()
        self.load_diabete_data()
        self.load_tension_data()
        
        logger.info("\n" + "="*60)
        logger.info(f"✅ {len(self.datasets)} datasets chargés avec succès!")
        logger.info("="*60)
        
        return self.datasets
    
    # Méthodes pour créer des datasets d'exemple
    
    def _create_sample_covid_data(self) -> pd.DataFrame:
        """Crée un dataset d'exemple pour COVID-19"""
        data = {
            'symptome': [
                'fièvre, toux sèche, fatigue',
                'perte de goût, perte d\'odorat, fièvre',
                'difficultés respiratoires, douleurs thoraciques',
                'maux de tête, courbatures, fièvre',
                'toux, congestion nasale, mal de gorge'
            ] * 20,
            'gravite': ['léger', 'modéré', 'grave', 'léger', 'modéré'] * 20,
            'age': [25, 45, 67, 32, 55] * 20,
            'diagnostic': ['COVID-19'] * 100,
            'recommandation': [
                'Isolement, repos, hydratation',
                'Test PCR, isolement strict',
                'Hospitalisation urgente',
                'Repos, paracétamol',
                'Consultation médicale'
            ] * 20
        }
        return pd.DataFrame(data)
    
    def _create_sample_paludisme_data(self) -> pd.DataFrame:
        """Crée un dataset d'exemple pour le paludisme"""
        data = {
            'symptome': [
                'fièvre élevée, frissons, sueurs',
                'maux de tête, nausées, vomissements',
                'douleurs musculaires, fatigue intense',
                'fièvre cyclique, anémie',
                'jaunisse, urine foncée'
            ] * 20,
            'gravite': ['modéré', 'modéré', 'léger', 'grave', 'grave'] * 20,
            'zone_geographique': ['Zone tropicale'] * 100,
            'diagnostic': ['Paludisme'] * 100,
            'recommandation': [
                'Antipaludéens, hospitalisation possible',
                'Traitement antipaludique urgent',
                'Repos, hydratation, médicaments',
                'Hospitalisation immédiate',
                'Transfusion, soins intensifs'
            ] * 20
        }
        return pd.DataFrame(data)
    
    def _create_sample_cardio_data(self) -> pd.DataFrame:
        """Crée un dataset d'exemple pour les maladies cardiaques"""
        data = {
            'symptome': [
                'douleur thoracique, essoufflement',
                'palpitations, vertiges',
                'fatigue excessive, œdème',
                'douleur bras gauche, sueurs froides',
                'essoufflement à l\'effort'
            ] * 20,
            'gravite': ['grave', 'modéré', 'modéré', 'grave', 'léger'] * 20,
            'age': [58, 42, 65, 55, 48] * 20,
            'facteurs_risque': [
                'hypertension, tabac',
                'stress',
                'diabète, obésité',
                'antécédents familiaux',
                'sédentarité'
            ] * 20,
            'diagnostic': [
                'Angine de poitrine',
                'Arythmie',
                'Insuffisance cardiaque',
                'Infarctus possible',
                'Cardiopathie débutante'
            ] * 20,
            'recommandation': [
                'Urgence cardiologique',
                'ECG, consultation cardiologue',
                'Traitement diurétique, suivi',
                'URGENCE 15 - Infarctus suspect',
                'Examens complémentaires'
            ] * 20
        }
        return pd.DataFrame(data)
    
    def _create_sample_gastro_data(self) -> pd.DataFrame:
        """Crée un dataset d'exemple pour les troubles gastro-intestinaux"""
        data = {
            'symptome': [
                'douleur abdominale, diarrhée',
                'nausées, vomissements, ballonnements',
                'crampes, constipation',
                'brûlures d\'estomac, reflux',
                'douleur aiguë abdomen droit'
            ] * 20,
            'gravite': ['léger', 'modéré', 'léger', 'léger', 'grave'] * 20,
            'duree': ['2 jours', '1 jour', '3 jours', '1 semaine', 'quelques heures'] * 20,
            'diagnostic': [
                'Gastro-entérite',
                'Indigestion',
                'Syndrome intestin irritable',
                'Reflux gastrique',
                'Appendicite possible'
            ] * 20,
            'recommandation': [
                'Hydratation, repos',
                'Régime léger, antiacides',
                'Alimentation adaptée, probiotiques',
                'IPP, éviter aliments acides',
                'URGENCE - Chirurgie possible'
            ] * 20
        }
        return pd.DataFrame(data)
    
    def _create_sample_dengue_data(self) -> pd.DataFrame:
        """Crée un dataset d'exemple pour la dengue"""
        data = {
            'symptome': [
                'fièvre élevée brutale, douleurs articulaires',
                'maux de tête intenses, douleurs oculaires',
                'éruption cutanée, saignements',
                'nausées, vomissements, fatigue',
                'douleurs abdominales, hémorragies'
            ] * 20,
            'gravite': ['modéré', 'modéré', 'grave', 'léger', 'grave'] * 20,
            'zone_geographique': ['Zone endémique'] * 100,
            'diagnostic': ['Dengue', 'Dengue', 'Dengue hémorragique', 'Dengue', 'Dengue grave'] * 20,
            'recommandation': [
                'Repos, hydratation, paracétamol',
                'Surveillance médicale',
                'Hospitalisation urgente',
                'Traitement symptomatique',
                'Soins intensifs, transfusion'
            ] * 20
        }
        return pd.DataFrame(data)
    
    def _create_sample_diabete_data(self) -> pd.DataFrame:
        """Crée un dataset d'exemple pour le diabète"""
        data = {
            'symptome': [
                'soif excessive, urines fréquentes',
                'fatigue, vision trouble',
                'perte de poids, faim excessive',
                'cicatrisation lente, infections',
                'engourdissement pieds, mains'
            ] * 20,
            'gravite': ['modéré', 'léger', 'modéré', 'modéré', 'grave'] * 20,
            'glycemie': [1.8, 1.4, 2.0, 1.6, 2.5] * 20,
            'diagnostic': ['Diabète type 2', 'Prédiabète', 'Diabète', 'Diabète type 2', 'Diabète décompensé'] * 20,
            'recommandation': [
                'Bilan complet, régime, activité physique',
                'Surveillance, mode de vie sain',
                'Traitement insuline, suivi régulier',
                'Antidiabétiques oraux, diététique',
                'Hospitalisation, ajustement traitement'
            ] * 20
        }
        return pd.DataFrame(data)
    
    def _create_sample_tension_data(self) -> pd.DataFrame:
        """Crée un dataset d'exemple pour l'hypertension"""
        data = {
            'symptome': [
                'maux de tête, vertiges',
                'vision trouble, bourdonnements',
                'essoufflement, fatigue',
                'saignements nez, confusion',
                'asymptomatique'
            ] * 20,
            'gravite': ['modéré', 'modéré', 'léger', 'grave', 'léger'] * 20,
            'tension_systolique': [160, 150, 140, 180, 135] * 20,
            'tension_diastolique': [95, 90, 85, 110, 85] * 20,
            'diagnostic': [
                'Hypertension modérée',
                'Hypertension',
                'Préhypertension',
                'Crise hypertensive',
                'Tension limite'
            ] * 20,
            'recommandation': [
                'Traitement antihypertenseur, régime',
                'Surveillance, réduction sel',
                'Mode de vie sain, contrôle régulier',
                'URGENCE - Hospitalisation',
                'Mesures préventives, suivi'
            ] * 20
        }
        return pd.DataFrame(data)


# Fonction utilitaire pour utilisation directe
def load_medical_datasets(data_dir: str = 'data/raw') -> Dict[str, pd.DataFrame]:
    """
    Fonction helper pour charger tous les datasets
    
    Args:
        data_dir: Répertoire des données
        
    Returns:
        Dictionnaire avec tous les datasets
    """
    loader = MedicalDataLoader(data_dir)
    return loader.load_all_datasets()


if __name__ == "__main__":
    # Test du chargement
    datasets = load_medical_datasets()
    
    print("\n📊 Résumé des datasets:")
    print("-" * 60)
    for name, df in datasets.items():
        print(f"{name}: {len(df)} lignes, {len(df.columns)} colonnes")
        print(f"Colonnes: {', '.join(df.columns)}")
        print()