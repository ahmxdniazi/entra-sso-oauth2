<div align="center">

```
███████╗███████╗ ██████╗     ██╗    ██████╗
██╔════╝██╔════╝██╔═══██╗   ██╔╝   ██╔══██╗
███████╗███████╗██║   ██║  ██╔╝    ██║  ██║
╚════██║╚════██║██║   ██║ ██╔╝     ██║  ██║
███████║███████║╚██████╔╝██╔╝      ██████╔╝
╚══════╝╚══════╝ ╚═════╝ ╚═╝       ╚═════╝

  Microsoft Entra ID — OAuth 2.0 SSO Integration
```

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Microsoft Entra ID](https://img.shields.io/badge/Microsoft%20Entra%20ID-OAuth%202.0-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white)](https://learn.microsoft.com/en-us/entra/identity/)
[![MSAL](https://img.shields.io/badge/MSAL-1.36-7B2D8B?style=for-the-badge&logo=microsoft&logoColor=white)](https://github.com/AzureAD/microsoft-authentication-library-for-python)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)

**Enterprise-grade Single Sign-On using Microsoft Entra ID, OAuth 2.0 Authorization Code Flow, and Microsoft Graph API**

[Overview](#-overview) • [Architecture](#-architecture) • [Setup](#-quick-start) • [Screenshots](#-screenshots) • [Concepts](#-what-i-learned)

</div>

---

## 📌 Overview

This project implements a production-pattern **OAuth 2.0 / OpenID Connect (OIDC) Single Sign-On** flow using **Microsoft Entra ID** (formerly Azure Active Directory) as the Identity Provider.

A Python Flask web application authenticates users through Entra ID, exchanges authorization codes for access tokens using **MSAL (Microsoft Authentication Library)**, and retrieves live user profile data from the **Microsoft Graph API** — the same architecture used by enterprise SaaS applications like Microsoft 365, Teams, and SharePoint.

### Key Highlights

- 🔐 **OAuth 2.0 Authorization Code Flow** — industry-standard, secure server-side auth
- 🛡️ **CSRF Protection** — state parameter validation on every callback
- 👤 **Microsoft Graph API** — live user profile retrieval post-authentication
- 🏢 **Single Tenant** — scoped to one Entra ID directory (enterprise pattern)
- 🔑 **MSAL Integration** — Microsoft's official auth library for Python

---

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────────┐         ┌─────────────────────┐
│             │ 1.Login │                  │ 2.Auth  │                     │
│    User     │────────▶│   Flask App      │────────▶│  Microsoft Entra ID │
│  (Browser)  │         │  (localhost:5000)│         │  (login.microsoft   │
│             │         │                  │◀────────│   online.com)       │
└─────────────┘         │                  │ 3.Code  └─────────────────────┘
                        │                  │
                        │                  │ 4.Exchange code → Token
                        │                  │────────────────────────▶ Entra ID
                        │                  │◀──────────────────────── Access Token
                        │                  │
                        │                  │ 5. GET /me (with token)
                        │                  │────────────────────────▶ ┌─────────────┐
                        │                  │◀──────────────────────── │  Microsoft  │
                        │                  │  User Profile JSON        │  Graph API  │
                        └──────────────────┘                          └─────────────┘
```

### Tech Stack

| Layer | Technology |
|-------|-----------|
| Identity Provider | Microsoft Entra ID |
| Auth Protocol | OAuth 2.0 + OpenID Connect (OIDC) |
| Auth Library | MSAL for Python v1.36 |
| Backend | Python 3.9+ / Flask 3.1 |
| User Data | Microsoft Graph API v1.0 |
| Config | python-dotenv |

---

## ⚡ Quick Start

### Prerequisites

- Python 3.9 or higher
- A Microsoft account (free)
- Access to [Microsoft Entra ID Portal](https://entra.microsoft.com)

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/entra-sso-oauth2.git
cd entra-sso-oauth2
```

### 2. Register your app in Entra ID

1. Go to [entra.microsoft.com](https://entra.microsoft.com) → **App registrations** → **New registration**
2. Name: `My SSO App` | Account type: **Single tenant** | Redirect URI: `http://localhost:5000/callback`
3. Copy your **Application (client) ID** and **Directory (tenant) ID** from Overview
4. Go to **Certificates & secrets** → **New client secret** → copy the value
5. Go to **API permissions** → Add: `openid`, `profile`, `email`, `User.Read` → **Grant admin consent**

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your values:

```env
CLIENT_ID=your-application-client-id
CLIENT_SECRET=your-client-secret-value
TENANT_ID=your-directory-tenant-id
REDIRECT_URI=http://localhost:5000/callback
FLASK_SECRET_KEY=your-random-secret-key
```

### 4. Install dependencies & run

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
python app.py
```

### 5. Open in browser

```
http://localhost:5000
```

Click **Sign in with Microsoft** → authenticate → see your profile. ✅

---

## 📸 Screenshots

### Step 1 — App Registration in Entra ID Portal
![App Registration](screenshots/01_app_registration.png)

### Step 2 — API Permissions Configured
![API Permissions](screenshots/02_api_permissions.png)

### Step 3 — Environment Configuration
![ENV File](screenshots/03_env_file.png)

### Step 4 — Python Virtual Environment Setup
![Python Setup](screenshots/04_python_setup.png)

### Step 5 — Flask App Code in VS Code
![VS Code](screenshots/06_vscode_app.png)

### Step 6 — Flask Server Running
![Flask Running](screenshots/07_flask_running.png)

### Step 7 — SSO Working — Authenticated User Profile
![SSO Working](screenshots/08_sso_working.png)

---

## 🧠 What I Learned

### OAuth 2.0 Authorization Code Flow
The most secure OAuth flow for server-side apps. Unlike the deprecated Implicit Flow, the authorization code is exchanged server-side — the access token never touches the browser.

### ID Token vs Access Token
- **ID Token** (JWT) — proves *who* the user is (authentication)
- **Access Token** — grants permission to call APIs like Graph (authorization)

### CSRF Protection via State Parameter
Every auth request generates a random `state` UUID stored in the session. The callback validates it matches — preventing cross-site request forgery attacks.

### Scopes & Least Privilege
Only `User.Read` is requested — following the principle of least privilege. The app gets exactly what it needs, nothing more.

### Microsoft Graph API
A unified REST API endpoint (`https://graph.microsoft.com/v1.0/me`) that returns the authenticated user's directory profile using the access token as a Bearer credential.

---

## 📁 Project Structure

```
entra-sso-oauth2/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
├── .gitignore             # Git ignore rules
├── README.md              # This file
└── screenshots/           # Step-by-step project screenshots
    ├── 01_app_registration.png
    ├── 02_api_permissions.png
    ├── 03_env_file.png
    ├── 04_python_setup.png
    ├── 06_vscode_app.png
    ├── 07_flask_running.png
    └── 08_sso_working.png
```

---

## 🔒 Security Notes

- **Never commit `.env`** — it's in `.gitignore` for a reason
- Regenerate your `CLIENT_SECRET` if it's ever exposed
- Use a strong random `FLASK_SECRET_KEY` in production
- In production, serve over **HTTPS only** and use a WSGI server (Gunicorn, uWSGI)

---

## 🗺️ IAM Learning Roadmap

This is **Project 3 of 5** in my Microsoft Entra ID IAM learning path:

| # | Project | Level | Status |
|---|---------|-------|--------|
| 1 | User & Group Management Automation | Beginner | ✅ |
| 2 | Conditional Access Policy Lab | Beginner–Intermediate | ✅ |
| **3** | **App Registration & OAuth 2.0 SSO** | **Intermediate** | **✅ Complete** |
| 4 | Privileged Identity Management Dashboard | Advanced | 🔄 In Progress |
| 5 | Zero Trust Identity Governance Pipeline | Expert | ⏳ Upcoming |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

**Built by Muhammad Ahmad** | Microsoft Entra ID IAM Portfolio Project

</div>
