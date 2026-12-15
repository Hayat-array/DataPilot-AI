"""Deployment regression tests; no external secrets or databases required."""
import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_vercel_configuration_routes_to_flask_entrypoint():
    config = json.loads((ROOT / "vercel.json").read_text())
    assert config["builds"][0]["src"] == "api/index.py"
    assert config["routes"][-1]["dest"] == "/api/index.py"
    assert (ROOT / "api" / "index.py").is_file()


def test_vercel_startup_without_external_secrets():
    code = """
import os
os.environ.pop('SECRET_KEY', None)
os.environ.pop('MONGO_URI', None)
os.environ.pop('GROQ_API_KEY', None)
os.environ['VERCEL'] = '1'
os.environ['VALIDATE_ENV_ON_START'] = 'false'
from api.index import app
assert app.test_client().get('/').status_code == 200
assert app.test_client().get('/api/health/live').status_code == 200
assert str(app.config['UPLOAD_FOLDER']).startswith('/tmp/')
assert str(app.config['LOG_FOLDER']).startswith('/tmp/')
"""
    env = os.environ.copy()
    env.pop("MONGO_URI", None)
    env.pop("SECRET_KEY", None)
    env.pop("GROQ_API_KEY", None)
    env["VERCEL"] = "1"
    result = subprocess.run(
        [sys.executable, "-c", code],
        env=env, cwd=ROOT, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
