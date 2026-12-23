"""Tests fonctionnels et tests de securite de ChantierTrack."""


def test_accueil(client):
    assert client.get("/").status_code == 200


def test_chantiers_par_ville(client):
    rep = client.get("/chantiers?ville=Rouen")
    assert rep.status_code == 200
    assert len(rep.get_json()["resultats"]) == 1


def test_injection_sql_bloquee(client):
    rep = client.get("/chantiers?ville=' OR '1'='1")
    assert rep.get_json()["resultats"] == []


def test_xss_echappe(client):
    rep = client.get("/bonjour?nom=<script>alert(1)</script>")
    assert b"<script>" not in rep.data
    assert b"&lt;script&gt;" in rep.data


def test_ssti_bloquee(client):
    rep = client.get("/bonjour?nom={{7*7}}")
    assert b"49" not in rep.data


def test_injection_commande_refusee(client):
    rep = client.get("/ping?host=127.0.0.1;whoami")
    assert rep.status_code == 400
