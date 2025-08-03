#!/usr/bin/env python3
"""
Contrôleur d'Arrosage IoT
Script pour envoyer des commandes d'arrosage via MQTT
"""

import paho.mqtt.client as mqtt
import os
from dotenv import load_dotenv
import time
import sys

# Charger les variables d'environnement
load_dotenv()

# Configuration
BROKER = os.getenv('MQTT_BROKER', '51.38.185.58')
PORT = int(os.getenv('MQTT_PORT', 1883))
TOPIC_COMMANDS = "iot/wokwi/esp32/arrosage"

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Contrôleur connecté au broker MQTT")
    else:
        print(f" Échec de connexion, code: {reason_code}")

def on_publish(client, userdata, mid, reason_code, properties):
    print("Commande envoyée avec succès")

def send_irrigation_command(command):
    """Envoie une commande d'arrosage"""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_publish = on_publish
    
    try:
        print(f"🔌 Connexion au broker {BROKER}:{PORT}...")
        client.connect(BROKER, PORT, 60)
        client.loop_start()
        
        time.sleep(1)  # Attendre la connexion
        
        print(f"Envoi de la commande: {command}")
        client.publish(TOPIC_COMMANDS, command)
        
        time.sleep(2)  # Attendre l'envoi
        
        client.loop_stop()
        client.disconnect()
        print("Commande envoyée et déconnexion réussie")
        
    except Exception as e:
        print(f"Erreur: {e}")

def interactive_mode():
    """Mode interactif pour contrôler l'arrosage"""
    print("=== CONTRÔLEUR D'ARROSAGE IoT ===")
    print()
    print("Commandes disponibles:")
    print("  1 ou ON ou OUVRIR  - Activer l'arrosage")
    print("  0 ou OFF ou FERMER - Désactiver l'arrosage")
    print("  q ou quit          - Quitter")
    print()
    
    while True:
        try:
            command = input("Commande > ").strip().upper()
            
            if command in ['Q', 'QUIT', 'EXIT']:
                print("Au revoir!")
                break
            elif command in ['1', 'ON', 'OUVRIR']:
                send_irrigation_command('OUVRIR')
            elif command in ['0', 'OFF', 'FERMER']:
                send_irrigation_command('FERMER')
            else:
                print("Commande non reconnue. Utilisez: ON/OFF/OUVRIR/FERMER/quit")
            
            print()
            
        except KeyboardInterrupt:
            print("\nArrêt du contrôleur...")
            break
        except Exception as e:
            print(f"Erreur: {e}")

def main():
    """Fonction principale"""
    if len(sys.argv) > 1:
        # Mode ligne de commande
        command = sys.argv[1].upper()
        if command in ['ON', 'OUVRIR', '1']:
            send_irrigation_command('OUVRIR')
        elif command in ['OFF', 'FERMER', '0']:
            send_irrigation_command('FERMER')
        else:
            print("Commande invalide. Utilisez: ON/OFF/OUVRIR/FERMER")
            print("Exemple: python arrosage_controller.py ON")
    else:
        # Mode interactif
        interactive_mode()

if __name__ == "__main__":
    main() 