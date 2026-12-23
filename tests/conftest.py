import os
import sys
import pytest

# Variables d'environnement de test (valeurs factices, uniquement pour les tests)
os.environ.setdefault("SECRET_KEY", "cle-de-test-uniquement")
os.environ.setdefault("ADMIN_PASSWORD", "mot-de-passe-de-test")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def client(tmp_path, monkeypatch):
    from app import app as module
    monkeypatch.setattr(module, "DB", str(tmp_path / "test.db"))
    module.init_db()
    module.app.config["TESTING"] = True
    return module.app.test_client()
