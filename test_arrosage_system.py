#!/usr/bin/env python3
"""
Script de Test - Système d'Arrosage Automatique IoT
Teste l'intégration complète : capteurs + arrosage + base de données
"""

import paho.mqtt.client as mqtt
import json
import time
import os
from dotenv import load_dotenv
import mysql.connector

# Charger les variables d'environnement
load_dotenv()

# Configuration
BROKER = os.getenv('MQTT_BROKER', '51.38.185.58')
PORT = int(os.getenv('MQTT_PORT', 1883))
TOPIC_SENSORS = "iot/wokwi/esp32/culture"
TOPIC_COMMANDS = "iot/wokwi/esp32/arrosage"

DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD'),
    'database': os.getenv('MYSQL_DATABASE', 'iot_sensors')
}

def test_database_connection():
    """Test de connexion à la base de données"""
    print("🔍 Test de connexion à la base de données...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Vérifier les tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"Tables trouvées: {[table[0] for table in tables]}")
        
        # Vérifier les données récentes
        cursor.execute("SELECT COUNT(*) FROM sensor_data WHERE timestamp > NOW() - INTERVAL 1 HOUR")
        count = cursor.fetchone()[0]
        print(f"Données récentes (1h): {count} mesures")
        
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur base de données: {e}")
        return False

def send_test_sensor_data():
    """Envoie des données de test des capteurs"""
    print("Envoi de données de test des capteurs...")
    
    test_data = [
        {
            "id_capteur": "temp01",
            "type": "temperature",
            "latitude": 48.8566,
            "longitude": 2.3522,
            "valeur": 23.5
        },
        {
            "id_capteur": "humair01", 
            "type": "humidite_air",
            "latitude": 48.8566,
            "longitude": 2.3522,
            "valeur": 65.2
        }
    ]
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    try:
        client.connect(BROKER, PORT, 60)
        client.loop_start()
        time.sleep(1)
        
        for data in test_data:
            json_data = json.dumps(data)
            client.publish(TOPIC_SENSORS, json_data)
            print(f"Envoyé: {data['id_capteur']} = {data['valeur']}")
            time.sleep(1)
        
        client.loop_stop()
        client.disconnect()
        return True
        
    except Exception as e:
        print(f"Erreur envoi capteurs: {e}")
        return False

def send_irrigation_commands():
    """Test des commandes d'arrosage"""
    print("Test des commandes d'arrosage...")
    
    commands = ["OUVRIR", "FERMER"]
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    try:
        client.connect(BROKER, PORT, 60)
        client.loop_start()
        time.sleep(1)
        
        for cmd in commands:
            client.publish(TOPIC_COMMANDS, cmd)
            print(f"Commande envoyée: {cmd}")
            time.sleep(3)  # Attendre entre les commandes
        
        client.loop_stop()
        client.disconnect()
        return True
        
    except Exception as e:
        print(f"Erreur commandes arrosage: {e}")
        return False

def simulate_arrosage_response():
    """Simule la réponse de l'ESP32 aux commandes d'arrosage"""
    print("Simulation des réponses ESP32...")
    
    responses = [
        {
            "id_capteur": "arrosage01",
            "type": "arrosage_status", 
            "latitude": 48.8566,
            "longitude": 2.3522,
            "valeur": 1  # Activé
        },
        {
            "id_capteur": "arrosage01",
            "type": "arrosage_status",
            "latitude": 48.8566, 
            "longitude": 2.3522,
            "valeur": 0  # Désactivé
        }
    ]
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    try:
        client.connect(BROKER, PORT, 60)
        client.loop_start()
        time.sleep(1)
        
        for response in responses:
            json_data = json.dumps(response)
            client.publish(TOPIC_SENSORS, json_data)
            status = "ACTIVÉ" if response['valeur'] == 1 else "DÉSACTIVÉ"
            print(f"Status arrosage: {status}")
            time.sleep(2)
        
        client.loop_stop()
        client.disconnect()
        return True
        
    except Exception as e:
        print(f"Erreur simulation: {e}")
        return False

def check_data_in_database():
    """Vérification des données dans la base"""
    print("Vérification des données dans la base...")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Vérifier les données de test
        cursor.execute("""
            SELECT type_capteur, COUNT(*) 
            FROM sensor_data 
            WHERE timestamp > NOW() - INTERVAL 5 MINUTE 
            GROUP BY type_capteur
        """)
        results = cursor.fetchall()
        
        for type_capteur, count in results:
            print(f"{type_capteur}: {count} mesures récentes")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Erreur vérification: {e}")
        return False

def main():
    """Test complet du système"""
    print(" === TEST SYSTÈME D'ARROSAGE IoT ===")
    print()
    
    # Tests séquentiels
    tests = [
        ("Base de données", test_database_connection),
        ("Données capteurs", send_test_sensor_data),
        ("Commandes arrosage", send_irrigation_commands),
        ("Simulation ESP32", simulate_arrosage_response),
        ("Vérification BDD", check_data_in_database)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        result = test_func()
        results.append((test_name, result))
        time.sleep(2)
    
    # Résumé
    print("\n" + "="*50)
    print("RÉSUMÉ DES TESTS:")
    for test_name, result in results:
        status = "SUCCÈS" if result else "ÉCHEC"
        print(f"  {test_name}: {status}")
    
    all_passed = all(result for _, result in results)
    if all_passed:
        print("\nTOUS LES TESTS RÉUSSIS!")
        print("Le système d'arrosage IoT est opérationnel!")
    else:
        print("\nCertains tests ont échoué. Vérifiez la configuration.")
    
    print("\nPour voir les résultats: streamlit run dashbord.py")

if __name__ == "__main__":
    main() 