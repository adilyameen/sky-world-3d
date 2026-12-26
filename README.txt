Sky World prototype. Python 3.10+ and internet for Three.js CDN.
PowerShell:
py -m pip install -r requirements.txt
$env:OWNER_PASSWORD = 'replace-with-a-long-unique-password'
$env:SECRET_KEY = (py -c "import secrets; print(secrets.token_hex(32))")
py app.py
Open http://127.0.0.1:8000. Owner username: owner. First startup sets owner password.
Public hosting requires WSGI server, HTTPS=1, persistent SQLite storage, stable secret, rate limiting and security review. Never commit database or secrets. GitHub Pages cannot run Flask. Prototype has simplified landmarks, local flight, no multiplayer or mission rewards. VIP boost is client-side visual gameplay only; balance and expiry are server-controlled.
