from fastapi import FastAPI
from starlette.requests import Request
from fastapi.templating import Jinja2Templates
from elasticsearch7 import Elasticsearch
from pydantic import BaseModel
from typing import List
import plotly.express as px
import pandas as pd
from fastapi.responses import HTMLResponse

# Initialisation de l'application FastAPI
app = FastAPI()

# Connexion à Elasticsearch
es = Elasticsearch("http://localhost:9200")

# Initialisation des templates Jinja2
templates = Jinja2Templates(directory="templates")

# Modèle Pydantic pour les alertes
class Alerte(BaseModel):
    symbol: str
    timestamp: str
    prix_actuel: float
    prix_initial: float
    chute_pct: float

# API JSON : http://127.0.0.1:8000/anomalies
@app.get("/anomalies", response_model=List[Alerte])
async def get_anomalies(symbol: str = None):
    # Requête Elasticsearch avec un filtrage dynamique selon le symbole
    query = {"query": {"match_all": {}}}  # Si aucun symbole n'est spécifié
    if symbol:
        query = {"query": {"match": {"symbol": symbol}}}  # Filtre par symbole

    response = es.search(index="anomalies", body=query)
    
    anomalies = [
        Alerte(**hit["_source"])
        for hit in response['hits']['hits']
    ]
    
    return anomalies

# Page HTML pour les anomalies : http://127.0.0.1:8000/anomalies/html
@app.get("/anomalies/html")
async def anomalies_html(request: Request, symbol: str = None):
    # Requête Elasticsearch avec filtrage dynamique
    query = {"query": {"match_all": {}}}  # Si aucun symbole n'est spécifié
    if symbol:
        query = {"query": {"match": {"symbol": symbol}}}  # Filtre par symbole

    response = es.search(index="anomalies", body=query)
    
    anomalies = [
        {
            'symbol': hit["_source"].get('symbol', ''),
            'timestamp': hit["_source"].get('timestamp', ''),
            'prix_actuel': hit["_source"].get('prix_actuel', 0),
            'prix_initial': hit["_source"].get('prix_initial', 0),
            'chute_pct': hit["_source"].get('chute_pct', 0)
        }
        for hit in response["hits"]["hits"]
    ]
    
    return templates.TemplateResponse("anomalies.html", {"request": request, "anomalies": anomalies, "symbol": symbol})

# Route pour afficher le graphique Plotly : http://127.0.0.1:8000/graphiques
@app.get("/graphiques", response_class=HTMLResponse)
async def graph_page(request: Request):
    # Créez des données de test (vous pouvez remplacer par des données réelles de votre Elasticsearch)
    data = {
        'symbol': ['BTC', 'ETH', 'DOGE'],
        'chute_pct': [25, 10, 15],
    }

    # Convertir les données en DataFrame avec pandas
    df = pd.DataFrame(data)

    # Créer un graphique avec Plotly
    fig = px.bar(df, x='symbol', y='chute_pct', title="Chute des Cryptos (%)")

    # Convertir le graphique en HTML
    graph_html = fig.to_html(full_html=False)

    # Retourner la page HTML avec le graphique intégré
    return templates.TemplateResponse("graphiques.html", {"request": request, "graph_html": graph_html})
