import paho.mqtt.client as mqtt
import json

BROKER = "51.38.185.58"
PORT = 1883
TOPIC = "agri/capteur1"  # Même topic que votre mqtt_server.py

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connecté avec le code de retour : {reason_code}")
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    print(f"Message reçu sur {msg.topic} : {str(msg.payload)}")
    
    # Gestion d'erreur pour le décodage
    try:
        payload = msg.payload.decode('utf-8')  # bytes -> string
        
        # Si c'est du JSON, le décoder
        if payload.startswith('{') and payload.endswith('}'):
            data = json.loads(payload)
            print(f"Contenu JSON décodé : {data}")
            if 'temperature' in data and 'humidity' in data:
                print(f"Température : {data['temperature']} °C")
                print(f"Humidité : {data['humidity']} %")
        else:
            # Si c'est format CSV (comme votre serveur l'attend)
            data = payload.split(",")
            if len(data) == 2:
                temperature, humidite = data[0], data[1]
                print(f"Température : {temperature} °C")
                print(f"Humidité : {humidite} %")
        print()
    except Exception as e:
        print(f"Erreur de décodage : {e}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
client.loop_forever()
