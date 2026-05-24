import os
import uuid
import requests
from flask import Flask, redirect, session, request, url_for
from msal import ConfidentialClientApplication
from dotenv import load_dotenv

# ── Load environment variables ──────────────────────────────────────────────
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-me-in-production")

# ── Entra ID / MSAL Configuration ───────────────────────────────────────────
TENANT_ID     = os.getenv("TENANT_ID")
CLIENT_ID     = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REDIRECT_URI  = os.getenv("REDIRECT_URI", "http://localhost:5000/callback")
AUTHORITY     = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPE         = ["User.Read"]

# ── MSAL Client Factory ──────────────────────────────────────────────────────
def get_msal_app():
    return ConfidentialClientApplication(
        CLIENT_ID,
        client_credential=CLIENT_SECRET,
        authority=AUTHORITY,
    )

# ── Routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    name  = user.get("displayName", "User")
    email = user.get("mail") or user.get("userPrincipalName", "N/A")
    job   = user.get("jobTitle") or "Not set"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Entra ID SSO — Dashboard</title>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --bg: #0a0e1a; --surface: #111827; --border: #1e2d40;
      --accent: #00d4ff; --accent2: #7c3aed; --text: #e2e8f0;
      --muted: #64748b; --success: #10b981;
    }}
    body {{ background: var(--bg); color: var(--text); font-family: 'IBM Plex Sans', sans-serif;
           min-height: 100vh; display: flex; align-items: center; justify-content: center; }}
    .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
             padding: 2.5rem; max-width: 480px; width: 90%; position: relative; overflow: hidden; }}
    .card::before {{ content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
                     background: linear-gradient(90deg, var(--accent), var(--accent2)); }}
    .badge {{ display: inline-flex; align-items: center; gap: 6px; font-family: 'IBM Plex Mono', monospace;
              font-size: 11px; color: var(--success); background: rgba(16,185,129,.1);
              border: 1px solid rgba(16,185,129,.2); border-radius: 20px; padding: 4px 12px; margin-bottom: 1.5rem; }}
    .badge::before {{ content: ''; width: 6px; height: 6px; border-radius: 50%;
                      background: var(--success); animation: pulse 2s infinite; }}
    @keyframes pulse {{ 0%,100%{{opacity:1}} 50%{{opacity:.4}} }}
    .avatar {{ width: 64px; height: 64px; border-radius: 50%;
               background: linear-gradient(135deg, var(--accent), var(--accent2));
               display: flex; align-items: center; justify-content: center;
               font-size: 24px; font-weight: 600; margin-bottom: 1rem; color: white; }}
    h1 {{ font-size: 1.5rem; font-weight: 600; margin-bottom: .25rem; }}
    .email {{ color: var(--muted); font-size: .875rem; margin-bottom: 1.5rem; }}
    .info-grid {{ display: grid; gap: .75rem; margin-bottom: 1.5rem; }}
    .info-row {{ background: rgba(255,255,255,.03); border: 1px solid var(--border);
                 border-radius: 8px; padding: .75rem 1rem;
                 display: flex; justify-content: space-between; align-items: center; }}
    .info-label {{ font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }}
    .info-value {{ font-size: .875rem; color: var(--text); }}
    .btn {{ display: inline-flex; align-items: center; gap: 8px; padding: .625rem 1.25rem;
            border-radius: 8px; font-size: .875rem; font-weight: 500; text-decoration: none;
            cursor: pointer; border: 1px solid var(--border); background: transparent;
            color: var(--muted); transition: all .2s; }}
    .btn:hover {{ color: var(--text); border-color: #2d3748; background: rgba(255,255,255,.05); }}
  </style>
</head>
<body>
  <div class="card">
    <div class="badge">Authenticated via Entra ID</div>
    <div class="avatar">{name[0].upper()}</div>
    <h1>{name}</h1>
    <p class="email">{email}</p>
    <div class="info-grid">
      <div class="info-row">
        <span class="info-label">Job Title</span>
        <span class="info-value">{job}</span>
      </div>
      <div class="info-row">
        <span class="info-label">Auth Flow</span>
        <span class="info-value">OAuth 2.0 + OIDC</span>
      </div>
      <div class="info-row">
        <span class="info-label">Token Scope</span>
        <span class="info-value">User.Read</span>
      </div>
    </div>
    <a href="/logout" class="btn">↩ Sign out</a>
  </div>
</body>
</html>"""


@app.route("/login")
def login():
    session["state"] = str(uuid.uuid4())
    auth_url = get_msal_app().get_authorization_request_url(
        SCOPE,
        state=session["state"],
        redirect_uri=REDIRECT_URI,
    )
    return redirect(auth_url)


@app.route("/callback")
def callback():
    # CSRF protection
    if request.args.get("state") != session.get("state"):
        return "State mismatch — possible CSRF attack", 400

    # Exchange auth code for tokens
    result = get_msal_app().acquire_token_by_authorization_code(
        request.args["code"],
        scopes=SCOPE,
        redirect_uri=REDIRECT_URI,
    )
    if "error" in result:
        return f"Authentication error: {result.get('error_description')}", 400

    # Fetch user profile from Microsoft Graph
    graph_data = requests.get(
        "https://graph.microsoft.com/v1.0/me",
        headers={"Authorization": f"Bearer {result['access_token']}"},
    ).json()

    session["user"] = graph_data
    return redirect(url_for("index"))


@app.route("/logout")
def logout():
    session.clear()
    logout_url = (
        f"{AUTHORITY}/oauth2/v2.0/logout"
        f"?post_logout_redirect_uri=http://localhost:5000/login"
    )
    return redirect(logout_url)


if __name__ == "__main__":
    app.run(port=5000, debug=True)
