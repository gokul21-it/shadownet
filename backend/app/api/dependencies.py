# backend/app/api/dependencies.py
"""Shared FastAPI dependency: admin authentication guard.

For demonstration this checks for an X-Admin-Token header.
In production, replace with a proper JWT / Firebase Auth check.
"""
from fastapi import Header, HTTPException
import os

ADMIN_TOKEN = os.getenv("SHADOWNET_ADMIN_TOKEN", "shadownet-admin-secret")

def require_admin(x_admin_token: str = Header(default="")):
    """Raise 401 if the admin token header is missing or wrong."""
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="Admin authentication required.")
    return True
