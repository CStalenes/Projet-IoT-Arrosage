#!/usr/bin/env python3
"""
Script de lancement du tableau de bord IoT
"""

import subprocess
import sys
import os

def check_env_file():
    """Vérifie si le fichier .env existe"""
    if not os.path.exists('.env'):
        print("Fichier .env manquant!")
        print("Créez un fichier .env avec:")
        print("""
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=iot_sensors
        """)
        return False
    return True

def install_requirements():
    """Installe les dépendances si nécessaire"""
    try:
        print("Vérification des dépendances...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dépendances installées")
        return True
    except subprocess.CalledProcessError:
        print("Erreur lors de l'installation des dépendances")
        return False

def launch_dashboard():
    """Lance le tableau de bord Streamlit"""
    try:
        print("Lancement du tableau de bord...")
        print("Le tableau de bord sera accessible sur: http://localhost:8501")
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "dashbord.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n Arrêt du tableau de bord")
    except Exception as e:
        print(f"Erreur: {e}")

def main():
    """Fonction principale"""
    print("🌱 === TABLEAU DE BORD IoT AGRICOLE ===")
    print()
    
    # Vérifier le fichier .env
    if not check_env_file():
        return
    
    # Installer les dépendances
    if not install_requirements():
        return
    
    # Lancer le tableau de bord
    launch_dashboard()

if __name__ == "__main__":
    main() 