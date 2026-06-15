import os
import tempfile

os.environ["VITALIS_DB_PATH"] = tempfile.NamedTemporaryFile(delete=False).name

from fastapi.testclient import TestClient

from app.database import init_db
from app.main import app


def client():
    init_db()
    return TestClient(app)
