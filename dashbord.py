import streamlit as st
import mysql.connector
import pandas as pd
import os
from dotenv import load_dotenv
from datetime import datetime
from sqlalchemy import create_engine
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import paho.mqtt.client as mqtt
import time

# Configuration de la page Streamlit
st.set_page_config(
    page_title="Tableau de Bord IoT Multi-Capteurs",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Charger les variables d'environnement
load_dotenv()

# Configuration MySQL depuis .env
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD'),
    'database': os.getenv('MYSQL_DATABASE', 'iot_sensors')
}

# Créer la chaîne de connexion SQLAlchemy pour pandas
def get_sqlalchemy_engine():
    """Créer un moteur SQLAlchemy pour pandas"""
    connection_string = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}/{DB_CONFIG['database']}"
    return create_engine(connection_string)

# Fonctions de contrôle d'arrosage
@st.cache_resource
def get_mqtt_client():
    """Créer un client MQTT réutilisable"""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    return client

def send_irrigation_command(command):
    """Envoie une commande d'arrosage via MQTT"""
    try:
        broker = os.getenv('MQTT_BROKER', '51.38.185.58')
        port = int(os.getenv('MQTT_PORT', 1883))
        topic = "iot/wokwi/esp32/arrosage"
        
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.connect(broker, port, 60)
        client.loop_start()
        
        time.sleep(0.5)  # Attendre la connexion
        client.publish(topic, command)
        time.sleep(0.5)  # Attendre l'envoi
        
        client.loop_stop()
        client.disconnect()
        
        return True
    except Exception as e:
        st.error(f"Erreur lors de l'envoi de la commande: {e}")
        return False

def get_arrosage_status(df_data):
    """Récupère le dernier status d'arrosage"""
    df_arrosage = df_data[df_data['type_capteur'] == 'arrosage_status']
    if not df_arrosage.empty:
        last_status = df_arrosage.iloc[-1]['valeur']
        return last_status == 1  # True si activé
    return None

@st.cache_data(ttl=30)  # Cache pendant 30 secondes
def load_sensor_data(limit=1000):
    """Charge les données des capteurs depuis MySQL"""
    try:
        engine = get_sqlalchemy_engine()
        query = f"""
        SELECT 
            sd.id, 
            sd.id_capteur, 
            sd.type_capteur, 
            sd.latitude, 
            sd.longitude, 
            sd.valeur, 
            sd.timestamp
        FROM sensor_data sd
        ORDER BY sd.timestamp DESC 
        LIMIT {limit}
        """
        df = pd.read_sql(query, engine)
        
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')  # Trier par ordre chronologique
        
        return df
    except Exception as e:
        st.error(f"Erreur de connexion à la base de données: {e}")
        return pd.DataFrame()

def display_irrigation_control(df_data):
    """Affiche le panneau de contrôle d'arrosage"""
    st.subheader("Contrôle d'Arrosage Automatique")
    
    # Récupérer le status actuel
    arrosage_actif = get_arrosage_status(df_data)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if arrosage_actif is True:
            st.success("Arrosage ACTIVÉ")
        elif arrosage_actif is False:
            st.error("Arrosage DÉSACTIVÉ")
        else:
            st.warning("Status inconnu")
    
    with col2:
        if st.button("ACTIVER", type="primary", key="activate_irrigation"):
            if send_irrigation_command("OUVRIR"):
                st.success("Commande 'OUVRIR' envoyée!")
                time.sleep(1)
                st.rerun()
            else:
                st.error(" Échec de l'envoi de la commande")
    
    with col3:
        if st.button("DÉSACTIVER", key="deactivate_irrigation"):
            if send_irrigation_command("FERMER"):
                st.success("Commande 'FERMER' envoyée!")
                time.sleep(1)
                st.rerun()
            else:
                st.error(" Échec de l'envoi de la commande")
    
    # Historique des commandes d'arrosage
    if not df_data.empty:
        df_arrosage = df_data[df_data['type_capteur'] == 'arrosage_status']
        if not df_arrosage.empty:
            st.write("**Historique des 5 dernières actions:**")
            df_hist = df_arrosage.tail(5).copy()
            df_hist['Status'] = df_hist['valeur'].apply(lambda x: "ACTIVÉ" if x == 1 else "DÉSACTIVÉ")
            st.dataframe(
                df_hist[['timestamp', 'Status']].sort_values('timestamp', ascending=False),
                use_container_width=True,
                hide_index=True
            )

@st.cache_data(ttl=60)  # Cache pendant 60 secondes
def load_capteurs_info():
    """Charge les informations des capteurs"""
    try:
        engine = get_sqlalchemy_engine()
        query = """
        SELECT 
            id_capteur, 
            type_capteur, 
            latitude, 
            longitude, 
            derniere_maj
        FROM capteurs_info
        ORDER BY id_capteur
        """
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        st.error(f"Erreur lors du chargement des infos capteurs: {e}")
        return pd.DataFrame()

def display_sensor_overview(df_data, df_info):
    """Affiche une vue d'ensemble des capteurs"""
    if df_data.empty:
        st.warning("Aucune donnée disponible")
        return
    
    # Statistiques générales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        nb_capteurs = df_data['id_capteur'].nunique()
        st.metric("Nombre de capteurs", nb_capteurs)
    
    with col2:
        nb_mesures = len(df_data)
        st.metric("Total mesures", nb_mesures)
    
    with col3:
        types_capteurs = df_data['type_capteur'].nunique()
        st.metric("Types de capteurs", types_capteurs)
    
    with col4:
        if not df_data.empty:
            derniere_mesure = df_data['timestamp'].max()
            st.metric("Dernière mesure", derniere_mesure.strftime('%H:%M:%S'))

def display_sensors_by_type(df):
    """Affiche les statistiques par type de capteur"""
    if df.empty:
        return
    
    st.subheader("Statistiques par Type de Capteur")
    
    # Grouper par type de capteur
    types_capteurs = df['type_capteur'].unique()
    
    for type_capteur in types_capteurs:
        df_type = df[df['type_capteur'] == type_capteur]
        
        with st.expander(f"{type_capteur.replace('_', ' ').title()} ({len(df_type)} mesures)"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Capteurs actifs:** {df_type['id_capteur'].nunique()}")
                st.write(f"**Valeur moyenne:** {df_type['valeur'].mean():.2f}")
                st.write(f"**Valeur min:** {df_type['valeur'].min():.2f}")
                st.write(f"**Valeur max:** {df_type['valeur'].max():.2f}")
            
            with col2:
                # Liste des capteurs de ce type
                capteurs_type = df_type['id_capteur'].unique()
                st.write("**Capteurs:**")
                for capteur in capteurs_type:
                    derniere_valeur = df_type[df_type['id_capteur'] == capteur]['valeur'].iloc[-1]
                    st.write(f"• {capteur}: {derniere_valeur:.2f}")

def create_multi_sensor_chart(df):
    """Crée le graphique multi-capteurs"""
    if df.empty:
        st.warning("Aucune donnée à afficher")
        return None
    
    # Grouper par type de capteur
    types_capteurs = df['type_capteur'].unique()
    
    # Créer des sous-graphiques pour chaque type
    fig = make_subplots(
        rows=len(types_capteurs), cols=1,
        subplot_titles=[f"Evolution - {t.replace('_', ' ').title()}" for t in types_capteurs],
        vertical_spacing=0.08,
        shared_xaxes=True
    )
    
    colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57', '#ff9ff3']
    
    for i, type_capteur in enumerate(types_capteurs):
        df_type = df[df['type_capteur'] == type_capteur]
        capteurs_ids = df_type['id_capteur'].unique()
        
        for j, capteur_id in enumerate(capteurs_ids):
            df_capteur = df_type[df_type['id_capteur'] == capteur_id]
            
            fig.add_trace(
                go.Scatter(
                    x=df_capteur['timestamp'],
                    y=df_capteur['valeur'],
                    mode='lines+markers',
                    name=f"{capteur_id}",
                    line=dict(color=colors[j % len(colors)], width=2),
                    marker=dict(size=4),
                    showlegend=True
                ),
                row=i+1, col=1
            )
    
    # Mise en forme
    fig.update_layout(
        title="Evolution des Capteurs Multi-Sites",
        height=200 * len(types_capteurs) + 100,
        hovermode='x unified'
    )
    
    fig.update_xaxes(title_text="Temps", row=len(types_capteurs), col=1)
    
    return fig

def create_sensors_map(df_info):
    """Crée une carte des capteurs"""
    if df_info.empty:
        return None
    
    # Créer une carte avec Plotly
    fig = px.scatter_mapbox(
        df_info,
        lat="latitude",
        lon="longitude", 
        hover_name="id_capteur",
        hover_data=["type_capteur"],
        color="type_capteur",
        size_max=15,
        zoom=5,
        title="Localisation des Capteurs"
    )
    
    fig.update_layout(
        mapbox_style="open-street-map",
        height=400
    )
    
    return fig

# Interface principale
def main():
    st.title("Tableau de Bord IoT Multi-Capteurs")
    st.markdown("---")
    
    # Sidebar pour les contrôles
    st.sidebar.header("Paramètres")
    
    # Contrôle du nombre de données à charger
    data_limit = st.sidebar.slider("Nombre de mesures à afficher", 50, 2000, 500, 50)
    
    # Filtre par type de capteur
    df_temp = load_sensor_data(10)  # Charger peu de données pour obtenir les types
    if not df_temp.empty:
        types_disponibles = ['Tous'] + list(df_temp['type_capteur'].unique())
        type_filtre = st.sidebar.selectbox("Filtrer par type", types_disponibles)
    else:
        type_filtre = 'Tous'
    
    # Bouton de rafraîchissement manuel
    if st.sidebar.button("Actualiser les données"):
        st.cache_data.clear()
    
    # Charger les données
    df_data = load_sensor_data(data_limit)
    df_info = load_capteurs_info()
    
    # Appliquer le filtre par type si nécessaire
    if type_filtre != 'Tous' and not df_data.empty:
        df_data = df_data[df_data['type_capteur'] == type_filtre]
    
    if not df_data.empty:
        # Vue d'ensemble
        display_sensor_overview(df_data, df_info)
        st.markdown("---")
        
        # Panneau de contrôle d'arrosage
        display_irrigation_control(df_data)
        st.markdown("---")
        
        # Graphique d'évolution multi-capteurs
        st.subheader("Evolution Temporelle Multi-Capteurs")
        fig_time = create_multi_sensor_chart(df_data)
        if fig_time:
            st.plotly_chart(fig_time, use_container_width=True)
        st.markdown("---")
        
        # Deux colonnes pour les détails
        col1, col2 = st.columns(2)
        
        with col1:
            # Statistiques par type
            display_sensors_by_type(df_data)
        
        with col2:
            # Carte des capteurs
            st.subheader("Localisation des Capteurs")
            if not df_info.empty:
                fig_map = create_sensors_map(df_info)
                if fig_map:
                    st.plotly_chart(fig_map, use_container_width=True)
            else:
                st.info("Aucune information de localisation disponible")
        
        # Tableau des dernières données
        st.subheader("Dernières Mesures")
        colonnes_affichage = ['timestamp', 'id_capteur', 'type_capteur', 'valeur', 'latitude', 'longitude']
        st.dataframe(
            df_data[colonnes_affichage].tail(20).sort_values('timestamp', ascending=False),
            use_container_width=True
        )
        
        # Informations sur la dernière mise à jour
        st.sidebar.success(f"Dernière MAJ: {datetime.now().strftime('%H:%M:%S')}")
        st.sidebar.info(f"Capteurs actifs: {df_data['id_capteur'].nunique()}")
        st.sidebar.info(f"Types: {', '.join(df_data['type_capteur'].unique())}")
    else:
        st.error("Aucune donnée trouvée. Vérifiez que le serveur MQTT fonctionne.")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**IoT Multi-Capteurs v2.0**")
st.sidebar.markdown("Développé avec Streamlit")

if __name__ == "__main__":
    main()

