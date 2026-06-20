from celery import Celery
from celery.schedules import crontab
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timezone
from elasticsearch7 import Elasticsearch

# Configuration de Celery avec Redis comme broker
app = Celery('surveillance', broker='redis://localhost:6379/0')

# Timezone et tâche planifiée
app.conf.timezone = 'UTC'
app.conf.beat_schedule = {
    'envoi-rapport-journalier-23h55': {
        'task': 'tasks.envoyer_rapport_journalier',
        'schedule': crontab(hour=23, minute=55),
    },
}

# Tâche alerte console uniquement (pas d'email à chaque anomalie)
@app.task
def envoyer_alerte(crypto, variation):
    print(f"[ALERTE - Console] Anomalie détectée sur {crypto}: chute de {variation:.2f}%")
    return f"Alerte enregistrée pour {crypto} avec une chute de {variation:.2f}%"

# Tâche quotidienne d'envoi de rapport basé sur Elasticsearch
@app.task
def envoyer_rapport_journalier():
    es = Elasticsearch("http://localhost:9200")

    # Définir les bornes de la journée
    maintenant = datetime.now(timezone.utc)
    debut_journee = maintenant.replace(hour=0, minute=0, second=0, microsecond=0)
    fin_journee = maintenant.replace(hour=23, minute=59, second=59, microsecond=999999)

    # Requête Elasticsearch : anomalies de la journée
    query = {
        "query": {
            "range": {
                "@timestamp": {
                    "gte": debut_journee.isoformat(),
                    "lte": fin_journee.isoformat()
                }
            }
        }
    }

    try:
        result = es.search(index="anomalies", body=query, size=1000)
        anomalies = result['hits']['hits']

        if anomalies:
            body_lines = [
                "📝 Rapport Journalier des Anomalies détectées :\n",
                f"Nombre total d'anomalies : {len(anomalies)}\n"
            ]
            for anomaly in anomalies:
                data = anomaly["_source"]
                body_lines.append(
                    f"- {data['timestamp']} | {data['symbol']} | Chute : {data['chute_pct']}% | Prix : {data['prix_actuel']} USD"
                )
            body = "\n".join(body_lines)
        else:
            body = "✅ Aucune anomalie détectée aujourd'hui."

    except Exception as e:
        body = f"❌ Erreur lors de la génération du rapport : {e}"

    # Envoi email du rapport
    sender_email = "elyamanioumaimaa@gmail.com"
    receiver_email = "elyamanioumaimaa@gmail.com"
    subject = "📝 Rapport Journalier - Anomalies détectées"

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, "emum isml mpjy vnuz")  # Mot de passe en dur ici
            server.sendmail(sender_email, receiver_email, msg.as_string())
        print("[✔️ EMAIL] Rapport journalier envoyé avec succès")
    except Exception as e:
        print(f"[❌ ERREUR EMAIL] {e}")
