@echo off
echo 🌱 === TABLEAU DE BORD IoT AGRICOLE ===
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé ou pas dans le PATH
    pause
    exit /b 1
)

REM Installer les dépendances
echo 📦 Installation des dépendances...
pip install -r requirements.txt

REM Lancer le tableau de bord
echo 🚀 Lancement du tableau de bord...
echo 📍 Le tableau de bord sera accessible sur: http://localhost:8501
echo.
echo ⚠️  Assurez-vous d'avoir créé le fichier .env avec vos paramètres MySQL
echo.

streamlit run dashbord.py --server.port 8501 --server.address localhost

pause 