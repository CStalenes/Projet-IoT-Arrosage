# serveur_mqtt.py
import mysql.connector
import os
import json
from dotenv import load_dotenv
from paho.mqtt.client import Client, CallbackAPIVersion

# Charger les variables d'environnement
load_dotenv()

# Configuration MySQL depuis .env
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD'),
    'database': os.getenv('MYSQL_DATABASE', 'iot_sensors')
}

BROKER = os.getenv('MQTT_BROKER', '51.38.185.58')
PORT = int(os.getenv('MQTT_PORT', 1883))

# Création de la base si elle n'existe pas
def init_db():
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = conn.cursor()
        
        # Créer la base de données si elle n'existe pas
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cursor.execute(f"USE {DB_CONFIG['database']}")
        
        # Créer la table pour plusieurs capteurs
        cursor.execute('''CREATE TABLE IF NOT EXISTS sensor_data (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            id_capteur VARCHAR(50) NOT NULL,
                            type_capteur VARCHAR(50) NOT NULL,
                            latitude DECIMAL(10, 8),
                            longitude DECIMAL(11, 8),
                            valeur FLOAT NOT NULL,
                            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            INDEX idx_capteur (id_capteur),
                            INDEX idx_type (type_capteur),
                            INDEX idx_timestamp (timestamp)
                        )''')
        
        # Créer une table pour les informations des capteurs
        cursor.execute('''CREATE TABLE IF NOT EXISTS capteurs_info (
                            id_capteur VARCHAR(50) PRIMARY KEY,
                            type_capteur VARCHAR(50) NOT NULL,
                            latitude DECIMAL(10, 8),
                            longitude DECIMAL(11, 8),
                            derniere_maj TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                        )''')
        
        conn.commit()
        print("Base de données initialisée avec succès")
        print("Tables créées: sensor_data, capteurs_info")
    except mysql.connector.Error as err:
        print(f"Erreur lors de l'initialisation de la base: {err}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connecté au broker MQTT")
        # S'abonner aux topics
        client.subscribe("agri/capteur1")  # Legacy
        client.subscribe("iot/wokwi/esp32/culture")  # Capteurs Wokwi
        client.subscribe("iot/wokwi/esp32/arrosage")  # Commandes arrosage
        print("Abonné aux topics: agri/capteur1, iot/wokwi/esp32/culture, iot/wokwi/esp32/arrosage")
    else:
        print(f"Échec de connexion, code: {reason_code}")

def publish_arrosage_command(client, command):
    """Publie une commande d'arrosage"""
    topic = "iot/wokwi/esp32/arrosage"
    client.publish(topic, command)
    print(f"Commande envoyée: {command} sur {topic}")

def insert_sensor_data(id_capteur, type_capteur, latitude, longitude, valeur):
    """Insert les données du capteur dans la base"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Insérer les données du capteur
        cursor.execute("""
            INSERT INTO sensor_data (id_capteur, type_capteur, latitude, longitude, valeur) 
            VALUES (%s, %s, %s, %s, %s)
        """, (id_capteur, type_capteur, latitude, longitude, valeur))
        
        # Mettre à jour ou insérer les infos du capteur
        cursor.execute("""
            INSERT INTO capteurs_info (id_capteur, type_capteur, latitude, longitude) 
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE 
            type_capteur = VALUES(type_capteur),
            latitude = VALUES(latitude),
            longitude = VALUES(longitude),
            derniere_maj = CURRENT_TIMESTAMP
        """, (id_capteur, type_capteur, latitude, longitude))
        
        conn.commit()
        print(f"Stocké: {id_capteur} ({type_capteur}) = {valeur} | Pos: {latitude}, {longitude}")
        
    except mysql.connector.Error as err:
        print(f"Erreur MySQL: {err}")
        raise
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def on_message(client, userdata, message):
    try:
        payload = message.payload.decode()
        print(f"📥 Message reçu sur {message.topic}: {payload}")
        
        # Traitement des commandes d'arrosage
        if message.topic == "iot/wokwi/esp32/arrosage":
            print(f"Commande d'arrosage reçue: {payload}")
            # Ici on peut ajouter de la logique pour logger les commandes
            return
        
        # Traitement du nouveau format JSON (Wokwi)
        if payload.startswith('{') and payload.endswith('}'):
            data = json.loads(payload)
            
            # Nouveau format avec capteurs séparés
            if all(key in data for key in ['id_capteur', 'type', 'valeur']):
                id_capteur = data['id_capteur']
                type_capteur = data['type']
                latitude = data.get('latitude', 0.0)
                longitude = data.get('longitude', 0.0)
                valeur = float(data['valeur'])
                
                # Traitement spécial pour le status d'arrosage
                if type_capteur == 'arrosage_status':
                    status_text = "ACTIVÉ" if valeur == 1 else "DÉSACTIVÉ"
                    print(f"Status arrosage: {status_text} (capteur: {id_capteur})")
                
                insert_sensor_data(id_capteur, type_capteur, latitude, longitude, valeur)
                
            # Ancien format JSON (rétrocompatibilité)
            elif 'temperature' in data and 'humidity' in data:
                # Capteur température
                insert_sensor_data('legacy_temp', 'temperature', 0.0, 0.0, float(data['temperature']))
                # Capteur humidité
                insert_sensor_data('legacy_humidity', 'humidite_air', 0.0, 0.0, float(data['humidity']))
                
        else:
            # Format CSV legacy (rétrocompatibilité)
            data = payload.split(",")
            if len(data) == 2:
                temperature, humidite = float(data[0]), float(data[1])
                insert_sensor_data('legacy_temp_csv', 'temperature', 0.0, 0.0, temperature)
                insert_sensor_data('legacy_humidity_csv', 'humidite_air', 0.0, 0.0, humidite)
                
    except json.JSONDecodeError as e:
        print(f"Erreur JSON: {e}")
        print(f"Payload reçu: {payload}")
    except Exception as e:
        print(f"Erreur lors du traitement du message: {e}")
        print(f"Payload reçu: {payload}")

init_db()

client = Client(CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT, 60)

print("🚀 Serveur MQTT démarré - En attente de données multi-capteurs...")
client.loop_forever()
