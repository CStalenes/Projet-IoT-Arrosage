# capteur_virtuel.py - Multi-capteurs
import time
import json
import random
import paho.mqtt.client as mqtt

# Configuration
BROKER = "51.38.185.58"
PORT = 1883
TOPIC = "iot/wokwi/esp32/culture"  # Même topic que Wokwi

# Définition des capteurs virtuels
CAPTEURS = [
    {
        "id_capteur": "temp01",
        "type": "temperature",
        "latitude": 48.8566,  # Paris
        "longitude": 2.3522,
        "min_val": 18.0,
        "max_val": 32.0
    },
    {
        "id_capteur": "temp02", 
        "type": "temperature",
        "latitude": 45.7640,  # Lyon
        "longitude": 4.8357,
        "min_val": 16.0,
        "max_val": 30.0
    },
    {
        "id_capteur": "humair01",
        "type": "humidite_air",
        "latitude": 48.8566,  # Paris (même position que temp01)
        "longitude": 2.3522,
        "min_val": 35.0,
        "max_val": 75.0
    },
    {
        "id_capteur": "humair02",
        "type": "humidite_air", 
        "latitude": 45.7640,  # Lyon (même position que temp02)
        "longitude": 4.8357,
        "min_val": 40.0,
        "max_val": 80.0
    },
    {
        "id_capteur": "humsol01",
        "type": "humidite_sol",
        "latitude": 43.2965,  # Marseille
        "longitude": 5.3698,
        "min_val": 20.0,
        "max_val": 60.0
    }
]

# Callback quand le message est effectivement publié
def on_publish(client, userdata, mid, reason_code, properties):
    try:
        userdata.remove(mid)
    except KeyError:
        print("Erreur lors de la publication")

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print(" Capteurs virtuels connectés au broker MQTT")
    else:
        print(f" Échec de connexion, code: {reason_code}")

# Set pour suivre les messages non acquittés
unacked_publish = set()

# Créer le client MQTT avec API v2
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_publish = on_publish
client.on_connect = on_connect
client.user_data_set(unacked_publish)

# Se connecter au broker
print("🔌 Connexion des capteurs virtuels au broker MQTT...")
client.connect(BROKER, PORT, 60)
client.loop_start()

def send_sensor_data(capteur_info):
    """Envoie les données d'un capteur spécifique"""
    # Générer une valeur réaliste pour ce capteur
    valeur = round(random.uniform(capteur_info["min_val"], capteur_info["max_val"]), 2)
    
    # Créer le payload JSON (même format que Wokwi)
    data = {
        "id_capteur": capteur_info["id_capteur"],
        "type": capteur_info["type"], 
        "latitude": capteur_info["latitude"],
        "longitude": capteur_info["longitude"],
        "valeur": valeur
    }
    
    json_data = json.dumps(data)
    
    # Publier avec QoS 1 pour la fiabilité
    msg_info = client.publish(TOPIC, json_data, qos=1)
    unacked_publish.add(msg_info.mid)
    
    # Symbole selon le type de capteur
    symbol = "🌡️" if "temperature" in capteur_info["type"] else "💧" if "humidite" in capteur_info["type"] else "📊"
    
    print(f"{symbol} {capteur_info['id_capteur']}: {valeur} | Position: {capteur_info['latitude']}, {capteur_info['longitude']}")
    
    return msg_info

try:
    print(f"Simulation de {len(CAPTEURS)} capteurs démarrée...")
    print("Capteurs actifs:")
    for capteur in CAPTEURS:
        print(f"   • {capteur['id_capteur']} ({capteur['type']}) - Pos: {capteur['latitude']}, {capteur['longitude']}")
    print("-" * 60)
    
    cycle = 0
    while True:
        cycle += 1
        print(f"\nCycle {cycle} - {time.strftime('%H:%M:%S')}")
        
        # Envoyer les données de tous les capteurs
        for i, capteur in enumerate(CAPTEURS):
            send_sensor_data(capteur)
            
            # Attendre que le message soit acquitté
            while len(unacked_publish):
                time.sleep(0.01)
            
            # Petit délai entre les capteurs pour éviter la surcharge
            if i < len(CAPTEURS) - 1:  # Pas de délai après le dernier capteur
                time.sleep(1)
        
        print(f"Tous les capteurs ont envoyé leurs données")
        
        # Attendre avant le prochain cycle
        time.sleep(8)  # 8 secondes + 4 secondes de délais = ~12 secondes par cycle

except KeyboardInterrupt:
    print("\nArrêt des capteurs virtuels...")

finally:
    # Déconnexion propre
    client.disconnect()
    client.loop_stop()
    print("Tous les capteurs déconnectés proprement")
