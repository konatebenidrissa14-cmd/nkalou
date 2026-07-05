# N'KA LOU - Site de location de maisons

Site web de location de maisons, avec :
- Page d'accueil
- Inscription / Connexion (mot de passe crypté)
- Liste des maisons disponibles
- Ajout d'une annonce avec photo (réservé aux utilisateurs connectés)

Stack : **Python (Flask)** + **SQLite** (aucune installation de base de données séparée nécessaire).

## 1. Lancer le site en local (sur ton PC)

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer le serveur
python app.py
```

Le site est alors accessible sur : http://127.0.0.1:5000

La base de données `nkalou.db` est créée automatiquement au premier lancement.

## 2. Héberger le site gratuitement en ligne

Je ne peux pas héberger le site moi-même, mais voici la façon la plus simple et gratuite de le faire toi-même (avec **Render**, ~5 minutes) :

1. Crée un compte gratuit sur https://render.com
2. Mets ce projet sur GitHub (crée un dépôt et pousse tous ces fichiers dedans)
3. Sur Render : "New +" → "Web Service" → connecte ton dépôt GitHub
4. Renseigne :
   - **Build Command** : `pip install -r requirements.txt`
   - **Start Command** : `gunicorn app:app`
5. Clique sur "Create Web Service"

Render te donnera un lien public du type `https://nkalou.onrender.com` d'ici quelques minutes.

### Alternative : PythonAnywhere
- https://www.pythonanywhere.com (compte gratuit, upload direct des fichiers sans passer par GitHub, bon pour les débutants)

### Alternative : Railway
- https://railway.app (déploiement automatique depuis GitHub, aussi simple que Render)

## 3. Structure du projet

```
nkalou/
├── app.py                  <- Backend Flask (toutes les routes)
├── requirements.txt        <- Dépendances Python
├── nkalou.db                <- Base de données (créée automatiquement)
├── static/
│   ├── css/style.css       <- Tout le design du site
│   └── uploads/            <- Photos des maisons uploadées
└── templates/
    ├── base.html            <- Navbar + structure commune
    ├── accueil.html
    ├── connexion.html
    ├── inscription.html
    ├── maisons.html
    └── ajouter_maison.html
```

## 4. Pistes d'amélioration possibles

- Ajouter une page de détail par maison (au clic sur une carte)
- Recherche/filtre par ville ou par prix
- Modifier/supprimer ses propres annonces
- Plusieurs photos par annonce
- Système de messagerie entre locataire et propriétaire
