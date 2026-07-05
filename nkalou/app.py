import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "nkalou.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXT = {"png", "jpg", "jpeg", "gif", "webp"}

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-cette-cle-en-production")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ---------- Base de données ----------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            numero TEXT UNIQUE NOT NULL,
            mot_de_passe TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS maisons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titre TEXT NOT NULL,
            lieu TEXT NOT NULL,
            prix INTEGER NOT NULL,
            chambres TEXT,
            description TEXT,
            photo TEXT,
            proprietaire_id INTEGER,
            FOREIGN KEY (proprietaire_id) REFERENCES utilisateurs (id)
        )
    """)
    db.commit()
    db.close()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


def current_user():
    if "user_id" in session:
        db = get_db()
        return db.execute(
            "SELECT * FROM utilisateurs WHERE id = ?", (session["user_id"],)
        ).fetchone()
    return None


@app.context_processor
def inject_user():
    return {"user": current_user()}


# ---------- Routes ----------

@app.route("/")
def accueil():
    return render_template("accueil.html")


@app.route("/inscription", methods=["GET", "POST"])
def inscription():
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        prenom = request.form.get("prenom", "").strip()
        numero = request.form.get("numero", "").strip()
        mdp = request.form.get("mot_de_passe", "")
        confirmation = request.form.get("confirmation", "")

        if not (nom and prenom and numero and mdp):
            flash("Merci de remplir tous les champs.", "error")
            return redirect(url_for("inscription"))

        if mdp != confirmation:
            flash("Les mots de passe ne correspondent pas.", "error")
            return redirect(url_for("inscription"))

        db = get_db()
        existant = db.execute(
            "SELECT id FROM utilisateurs WHERE numero = ?", (numero,)
        ).fetchone()
        if existant:
            flash("Ce numéro est déjà utilisé.", "error")
            return redirect(url_for("inscription"))

        db.execute(
            "INSERT INTO utilisateurs (nom, prenom, numero, mot_de_passe) VALUES (?, ?, ?, ?)",
            (nom, prenom, numero, generate_password_hash(mdp)),
        )
        db.commit()
        flash("Compte créé avec succès, connecte-toi.", "success")
        return redirect(url_for("connexion"))

    return render_template("inscription.html")


@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    if request.method == "POST":
        numero = request.form.get("numero", "").strip()
        mdp = request.form.get("mot_de_passe", "")

        db = get_db()
        user = db.execute(
            "SELECT * FROM utilisateurs WHERE numero = ?", (numero,)
        ).fetchone()

        if user and check_password_hash(user["mot_de_passe"], mdp):
            session["user_id"] = user["id"]
            flash(f"Bienvenue {user['prenom']} !", "success")
            return redirect(url_for("maisons"))

        flash("Numéro ou mot de passe incorrect.", "error")
        return redirect(url_for("connexion"))

    return render_template("connexion.html")


@app.route("/deconnexion")
def deconnexion():
    session.clear()
    flash("Déconnecté avec succès.", "success")
    return redirect(url_for("accueil"))


@app.route("/maisons")
def maisons():
    db = get_db()
    liste = db.execute("SELECT * FROM maisons ORDER BY id DESC").fetchall()
    return render_template("maisons.html", maisons=liste)


@app.route("/ajouter-maison", methods=["GET", "POST"])
def ajouter_maison():
    if current_user() is None:
        flash("Connecte-toi pour publier une annonce.", "error")
        return redirect(url_for("connexion"))

    if request.method == "POST":
        titre = request.form.get("titre", "").strip()
        lieu = request.form.get("lieu", "").strip()
        prix = request.form.get("prix", "").strip()
        chambres = request.form.get("chambres", "").strip()
        description = request.form.get("description", "").strip()

        if not (titre and lieu and prix):
            flash("Le titre, le lieu et le prix sont obligatoires.", "error")
            return redirect(url_for("ajouter_maison"))

        photo_nom = None
        fichier = request.files.get("photo")
        if fichier and fichier.filename and allowed_file(fichier.filename):
            photo_nom = secure_filename(fichier.filename)
            # Évite d'écraser un fichier existant portant le même nom
            chemin = os.path.join(app.config["UPLOAD_FOLDER"], photo_nom)
            compteur = 1
            base, ext = os.path.splitext(photo_nom)
            while os.path.exists(chemin):
                photo_nom = f"{base}_{compteur}{ext}"
                chemin = os.path.join(app.config["UPLOAD_FOLDER"], photo_nom)
                compteur += 1
            fichier.save(chemin)

        db = get_db()
        db.execute(
            """INSERT INTO maisons (titre, lieu, prix, chambres, description, photo, proprietaire_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (titre, lieu, int(prix), chambres, description, photo_nom, session["user_id"]),
        )
        db.commit()
        flash("Annonce publiée !", "success")
        return redirect(url_for("maisons"))

    return render_template("ajouter_maison.html")


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        init_db()
    else:
        init_db()  # s'assure que les tables existent même si le fichier existe déjà
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
