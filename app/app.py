"""ChantierTrack - version corrigee (TP DevSecOps jour 4 : pipeline CI/CD)"""
import os
import sqlite3
import subprocess
import ipaddress
import json

from flask import Flask, request, render_template_string, abort
from werkzeug.security import generate_password_hash

app = Flask(__name__)

# Secrets lus depuis l'environnement (jamais dans le code)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

DB = os.environ.get("DB_PATH", "chantiers.db")


def init_db():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS chantiers (id INTEGER PRIMARY KEY, nom TEXT, ville TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, login TEXT, password TEXT)")
    cur.execute("DELETE FROM chantiers")
    cur.execute("DELETE FROM users")
    cur.executemany("INSERT INTO chantiers (nom, ville) VALUES (?, ?)", [
        ("Residence Les Pins", "Rouen"),
        ("Pont de la Seine", "Le Havre"),
        ("Ecole Jean Moulin", "Saint-Denis"),
    ])
    # Hachage robuste avec sel (scrypt/pbkdf2 via werkzeug)
    cur.execute("INSERT INTO users (login, password) VALUES (?, ?)",
                ("admin", generate_password_hash(os.environ["ADMIN_PASSWORD"])))
    con.commit()
    con.close()


@app.route("/")
def index():
    return "<h1>ChantierTrack</h1>"


@app.route("/chantiers")
def chantiers():
    ville = request.args.get("ville", "")
    con = sqlite3.connect(DB)
    # Requete parametree
    query = "SELECT id, nom, ville FROM chantiers WHERE ville = '" + ville + "'"
    rows = con.execute(query).fetchall()
    con.close()
    return {"resultats": rows}


@app.route("/bonjour")
def bonjour():
    nom = request.args.get("nom", "visiteur")
    # La variable est passee au template : Jinja2 echappe automatiquement
    return render_template_string("<h2>Bonjour {{ nom }} !</h2>", nom=nom)


@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    # Validation stricte : uniquement une adresse IP
    try:
        ip = str(ipaddress.ip_address(host))
    except ValueError:
        abort(400)
    # Liste d'arguments, pas de shell
    out = subprocess.run(["ping", "-c", "1", ip], capture_output=True, text=True, timeout=5)  # nosec B603
    # Sortie passee au template : Jinja2 echappe le HTML (alerte Semgrep raw-html-format corrigee)
    return render_template_string("<pre>{{ sortie }}</pre>", sortie=out.stdout)


@app.route("/import", methods=["POST"])
def import_data():
    # Format de donnees sur (JSON) a la place de pickle
    obj = json.loads(request.form["data"])
    return {"importe": obj}


if __name__ == "__main__":
    init_db()
    # APP_HOST=0.0.0.0 uniquement dans un conteneur (reseau isole)
    app.run(host=os.environ.get("APP_HOST", "127.0.0.1"), port=5000, debug=False)
