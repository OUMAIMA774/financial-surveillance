# 📊 Surveillance des Données Financières en Temps Réel

Projet développé par **Oumaima El Yamani** et **Simpore Windpouire Flore**  dans le cadre de notre formation à la Faculté des Sciences et Techniques de Mohammedia – Cycle Ingénieur en Data Science et Informatique.

Ce système détecte en temps réel les anomalies sur les flux de données de cryptomonnaies, génère des alertes et permet la consultation via une interface web/API.

---

## 🎯 Objectif du projet

- Générer un flux de données simulées de cryptomonnaies.
- Détecter les anomalies en temps réel (ex. : chute ≥ 10 % en 1 min).
- Stocker les anomalies détectées pour analyse.
- Notifier les utilisateurs par plusieurs canaux.
- Générer des rapports périodiques.
- Permettre la consultation via une interface Web et une API FastAPI.


## ⚙️ Technologies et outils

| Outil            | Utilisation                           |
|------------------|----------------------------------------|
| **Kafka**        | Message broker (flux des prix crypto) |
| **FastAPI**      | Création d’une API REST               |
| **Elasticsearch**| Indexation & recherche anomalies      |
| **Airflow**      | Orchestration de tâches planifiées     |
| **Celery**       | Tâches asynchrones & Beat pour rapports |
| **HTML/CSS**     | Interface utilisateur simple           |
| **WSL2**         | Environnement Linux sous Windows       |

---

## 🛠️ Lancement du projet (sans Docker, avec WSL)

> **Prérequis** :
> - WSL2 installé avec Ubuntu
> - Kafka installé manuellement
> - Python 3.10+
> - Elasticsearch installé (via `.tar.gz`)
> - Redis installé (pour Celery)
> - XAMPP 

### 1. Cloner le projet

git clone [https://github.com/votre-utilisateur/surveillance-financiere.git](https://github.com/OUMAIMA774/surveillance-financiere)

cd surveillance-financiere/backend
## ⚙️ Installation et exécution du projet (sans Docker, avec WSL2)

### 1 Créer et activer un environnement virtuel

python3 -m venv venv
source venv/bin/activate
### Installer les dépendances Python
pip install -r requirements.txt
3. Lancer les services manuellement
### 🟡 Kafka
zookeeper-server-start.sh config/zookeeper.properties
kafka-server-start.sh config/server.properties
### 🟠 Elasticsearch
bin/elasticsearch
### 🔵 Celery
celery -A tasks worker --loglevel=info
celery -A tasks beat --loglevel=info
### 🟣 Airflow
airflow db init
airflow scheduler
airflow webserver
### 🟢 FastAPI
uvicorn main:app --reload

###  FastAPI Accéder aux interfaces
Documentation API : http://localhost:8000/docs
Interface utilisateur : http://localhost:8000/anomalies (ou via HTML statique)

### ✅ Fonctionnalités principales
Génération de données simulées (prix crypto)
Détection d’anomalies : chute ≥ 10 % en 1 minute
Enregistrement dans Elasticsearch
Notifications multicanal : Email, Sendgrid
Rapports automatiques (Celery Beat)
API REST avec FastAPI
Interface Web simple (HTML/CSS)

### 👥Auteurs
👩‍💻 Oumaima El Yamani
💼 www.linkedin.com/in/oumaima-el-yamani-84a002353 | 🌐 [Portfolio](https://oumaima774.github.io/oumaima-portfolio/)

👥 Simpore Flore
💼 https://www.linkedin.com/in/windpouir%C3%A9-flore-simpore-a91301269?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=android_app

### 📜 Licence
Ce projet est réalisé dans un but pédagogique dans le cadre de notre formation. Toute réutilisation doit mentionner les auteurs du projet.
### 🙋‍♀️ Contact
Pour toute question, contactez-nous via GitHub Issues ou via nos profils LinkedIn.
