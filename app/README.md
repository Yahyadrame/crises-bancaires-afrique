# Application

Probabilité de crise bancaire pour un pays et une année, avec le Pipeline sauvegardé du carnet (chargé, jamais réentraîné).

En ligne : https://crises-bancaires-afrique.streamlit.app/

En local, depuis ce dossier :

```
pip install -r requirements.txt
streamlit run app.py
```

Le dossier se suffit : `pipeline_logistique.joblib` et `african_crises.csv` sont des copies de ceux du carnet.

Le thème est dans `.streamlit/config.toml` (une copie dans ce dossier pour le lancement local, une autre à la racine du dépôt pour Streamlit Cloud).
