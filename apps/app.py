import os
import socket
import jwt
import requests
from flask import Flask, redirect, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)

APP_NAME = os.getenv("APP_NAME", "Enterprise App")
APP_PATH = os.getenv("APP_PATH", "/employee")
REQUIRED_ROLE = os.getenv("REQUIRED_ROLE", "employee")

KC_PUBLIC_URL = "http://localhost:8080/realms/enterprise/protocol/openid-connect"
KC_INTERNAL_URL = "http://keycloak:8080/realms/enterprise/protocol/openid-connect"
CLIENT_ID = "zero-trust-portal"
REDIRECT_URI = f"https://localhost:8443{APP_PATH}/callback"


def check_db_access():
    try:
        socket.create_connection(("enterprise-db", 5432), timeout=2).close()
        return "REACHABLE (Authorized via db_net)"
    except Exception:
        return "BLOCKED (Isolated by Micro-Segmentation)"


@app.route("/")
def index():
    if "user" not in session:
        auth_url = (
            f"{KC_PUBLIC_URL}/auth?client_id={CLIENT_ID}"
            f"&response_type=code&scope=openid&redirect_uri={REDIRECT_URI}"
        )
        return redirect(auth_url)

    roles = session.get("roles", [])
    allowed = REQUIRED_ROLE in roles or "admin" in roles

    if not allowed:
        return (
            f"<h1>403 Forbidden — Zero Trust RBAC Violation</h1>"
            f"<p>User <b>{session['user']}</b> with roles <code>{roles}</code> "
            f"is NOT authorized to access <b>{APP_NAME}</b> (requires <code>{REQUIRED_ROLE}</code>).</p>"
            f"<a href='{APP_PATH}/logout'>Logout</a>",
            403,
        )

    return (
        f"<h1>Welcome to {APP_NAME}</h1>"
        f"<p><b>Verified Identity:</b> {session['user']}</p>"
        f"<p><b>Assigned Roles:</b> {roles}</p>"
        f"<p><b>Database Network Check:</b> {check_db_access()}</p>"
        f"<p><a href='{APP_PATH}/logout'>Logout</a></p>"
    )


@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code:
        return "Authentication failed: no code returned.", 400

    token_resp = requests.post(
        f"{KC_INTERNAL_URL}/token",
        data={
            "grant_type": "authorization_code",
            "client_id": CLIENT_ID,
            "code": code,
            "redirect_uri": REDIRECT_URI,
        },
        timeout=5,
    )

    if token_resp.status_code != 200:
        return f"Token exchange failed: {token_resp.text}", 401

    access_token = token_resp.json()["access_token"]
    decoded = jwt.decode(access_token, options={"verify_signature": False})

    session["user"] = decoded.get("preferred_username", "unknown")
    session["roles"] = decoded.get("realm_access", {}).get("roles", [])
    return redirect(f"https://localhost:8443{APP_PATH}/")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(
        f"{KC_PUBLIC_URL}/logout?post_logout_redirect_uri=https://localhost:8443{APP_PATH}/&client_id={CLIENT_ID}"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
