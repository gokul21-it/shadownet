import os
import json
from typing import Any

from google.cloud import firestore
from google.oauth2 import service_account

def get_firestore() -> firestore.Client:
    """Return a Firestore client.

    - If the Firestore emulator is configured via ``FIRESTORE_EMULATOR_HOST``
      the client will automatically connect to it.
    - Otherwise we expect a JSON service account string in the environment
      variable ``FIREBASE_SERVICE_ACCOUNT_JSON``.  This keeps credentials out of
      source code and works both locally and in production.
    """
    emulator_host = os.getenv("FIRESTORE_EMULATOR_HOST")
    if emulator_host:
        # The emulator uses insecure (no auth) connections.
        return firestore.Client()

    cred_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
    if not cred_json:
        raise RuntimeError(
            "Firestore credentials not configured. Set FIREBASE_SERVICE_ACCOUNT_JSON "
            "or FIRESTORE_EMULATOR_HOST."
        )
    # The environment variable may contain a JSON string or a path to a JSON file.
    try:
        cred_dict = json.loads(cred_json)
    except json.JSONDecodeError:
        # Assume it's a file path.
        with open(cred_json, "r", encoding="utf-8") as f:
            cred_dict = json.load(f)
    credentials = service_account.Credentials.from_service_account_info(cred_dict)
    return firestore.Client(credentials=credentials)
