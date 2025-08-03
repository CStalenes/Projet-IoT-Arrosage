# 🌱 Projet IoT Multi-Capteurs avec Arrosage Automatique

## 📋 Description

Système IoT complet pour l'agriculture connectée avec monitoring multi-capteurs et contrôle d'arrosage automatique via servo moteur.

## 🏗️ Architecture

```
ESP32 (Wokwi) ←→ MQTT Broker ←→ Serveur Python ←→ Base MySQL ←→ Dashboard Web
```

### Composants Principaux
- **Capteurs** : Température, humidité air/sol (DHT22)
- **Actuateur** : Servo moteur pour arrosage automatique
- **Communication** : MQTT bidirectionnel
- **Base de données** : MySQL avec géolocalisation
- **Interface** : Dashboard Streamlit avec contrôle temps réel

## 🚀 Installation Rapide

### 1. Prérequis
- Python 3.8+
- MySQL Server
- Broker MQTT (ou utiliser 51.38.185.58)

### 2. Installation
```bash
# Cloner le projet
git clone <votre-repo>
cd Projet-IoT

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos paramètres MySQL
```

### 3. Configuration `.env`
```env
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=iot_sensors
MQTT_BROKER=51.38.185.58
MQTT_PORT=1883
```

### 4. Démarrage
```bash
# Terminal 1: Serveur MQTT
python mqtt_server.py

# Terminal 2: Capteurs virtuels (pour tests)
python virtual_sensor.py

# Terminal 3: Dashboard
streamlit run dashbord.py
```

## 📊 Utilisation

### Dashboard Web
- **URL** : `http://localhost:8501`
- **Fonctionnalités** :
  - Vue d'ensemble des capteurs
  - Contrôle d'arrosage en temps réel
  - Graphiques d'évolution temporelle
  - Carte de localisation des capteurs
  - Statistiques détaillées

### Contrôle d'Arrosage
```bash
# Mode interactif
python arrosage_controller.py

# Mode commande directe
python arrosage_controller.py ON   # Activer
python arrosage_controller.py OFF  # Désactiver
```

### Tests du Système
```bash
# Test automatique complet
python test_arrosage_system.py
```

## 🔧 Configuration Wokwi

### Composants Requis
- ESP32
- 2x DHT22 (pins 15, 13)
- Servo SG90 (pin 12)

### Code ESP32
Utilisez le code fourni dans `GUIDE_ARROSAGE_AUTOMATIQUE.md`

## 📁 Structure du Projet

```
Projet-IoT/
├── mqtt_server.py              # Serveur MQTT principal
├── virtual_sensor.py           # Simulateur multi-capteurs
├── dashbord.py                 # Interface web Streamlit
├── arrosage_controller.py      # Contrôleur d'arrosage
├── subscriber.py               # Client MQTT de monitoring
├── test_arrosage_system.py     # Tests automatisés
├── requirements.txt            # Dépendances Python
├── .env                        # Configuration (non versionné)
├── .gitignore                  # Fichiers à exclure de Git
├── README.md                   # Ce fichier
├── GUIDE_ARROSAGE_AUTOMATIQUE.md  # Guide détaillé
└── README_Multi_Capteurs.md    # Documentation technique
```

## 🎯 Fonctionnalités

### ✅ Multi-Capteurs
- Support illimité de capteurs avec IDs uniques
- Géolocalisation GPS
- Types extensibles (température, humidité, pression, etc.)

### ✅ Arrosage Automatique
- Contrôle servo moteur via MQTT
- Interface web avec boutons ON/OFF
- Historique des actions
- Status bidirectionnel ESP32 ↔ Serveur

### ✅ Dashboard Temps Réel
- Graphiques interactifs (Plotly)
- Carte des capteurs
- Métriques en temps réel
- Export des données

### ✅ Architecture Robuste
- Gestion d'erreurs complète
- Rétrocompatibilité
- Base de données optimisée
- Tests automatisés

## 🌐 Topics MQTT

| Topic | Description | Format |
|-------|-------------|---------|
| `iot/wokwi/esp32/culture` | Données capteurs | JSON |
| `iot/wokwi/esp32/arrosage` | Commandes arrosage | Text |
| `agri/capteur1` | Legacy (rétrocompatibilité) | CSV/JSON |

## 📊 Base de Données

### Tables
- **`sensor_data`** : Toutes les mesures avec géolocalisation
- **`capteurs_info`** : Registre des capteurs actifs

### Types de Capteurs
- `temperature` : Température (°C)
- `humidite_air` : Humidité atmosphérique (%)
- `humidite_sol` : Humidité du sol (%)
- `arrosage_status` : Status arrosage (0/1)

## 🧪 Tests

### Test Complet
```bash
python test_arrosage_system.py
```

### Tests Individuels
- Connexion base de données
- Envoi données capteurs
- Commandes d'arrosage
- Simulation ESP32
- Vérification stockage

## 🚨 Dépannage

### Problèmes Courants

**Erreur de connexion MySQL**
```bash
# Vérifier MySQL en cours d'exécution
sudo service mysql status

# Vérifier les paramètres .env
cat .env
```

**Broker MQTT inaccessible**
```bash
# Tester la connexion
telnet 51.38.185.58 1883
```

**Dashboard non accessible**
```bash
# Vérifier le port 8501
netstat -tulpn | grep 8501
```

## 📚 Documentation

- **[Guide Arrosage](GUIDE_ARROSAGE_AUTOMATIQUE.md)** : Manuel complet
- **[Architecture Multi-Capteurs](README_Multi_Capteurs.md)** : Documentation technique

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Commit (`git commit -am 'Ajout nouvelle fonctionnalité'`)
4. Push (`git push origin feature/nouvelle-fonctionnalite`)
5. Créer une Pull Request

## 📄 Licence

Ce projet est sous licence MIT - voir le fichier LICENSE pour les détails.

## 🙏 Remerciements

- [Wokwi](https://wokwi.com) pour la simulation ESP32
- [Streamlit](https://streamlit.io) pour le dashboard
- [Plotly](https://plotly.com) pour les graphiques
- [paho-mqtt](https://eclipse.org/paho/) pour la communication MQTT

---

**🌱 Créé avec ❤️ pour l'agriculture connectée**