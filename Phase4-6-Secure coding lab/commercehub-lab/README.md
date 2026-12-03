# CommerceHub security workshop
Local-only teaching application. Do not expose to a network, deploy, or use real data. Python 3.10+; Django 5.2.

## Setup
Open this folder in VS Code. Run `python -m venv .venv`, then activate with `source .venv/bin/activate` (macOS/Linux) or `.venv\Scripts\Activate.ps1` (Windows PowerShell). Run:
```
pip install -r requirements.txt
python manage.py makemigrations shop
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```
Visit http://127.0.0.1:8000/ and log in as alice or bob, password LocalDemo123! (dummy accounts). Seed command prints order IDs. Baseline retains Django login, CSRF and ORM protection.

## Incremental controls
Stop server before changing settings. On macOS/Linux: `export LAB_CONTROLS=pricing` ; PowerShell: `$env:LAB_CONTROLS='pricing'`. Restart server. Add comma-separated controls cumulatively: `pricing,validation,render,csp,ownership,headers`. Alternatively edit HARDEN in commercehub/settings.py. Clear the variable to return to baseline. Existing orders remain unchanged.

| Control | Where | Verify baseline and hardened |
|---|---|---|
| pricing | shop/services.py | Inspect price input, remove readonly and change to 100; order one Headphones. Baseline total 100; hardened 5000. |
| validation | shop/services.py | Enter quantity 99 for Headphones. Baseline accepts; hardened returns 400. Stock is a fixed teaching value, not decremented. |
| render | shop/static/shop/app.js | Preview `<b>Demo</b>`; baseline bold text, hardened literal tags. This is a harmless HTML injection demonstration, not stored reviews. |
| csp | shop/middleware.py | Inline probe initially says executed; hardened says did not execute. Console shows CSP violation; external same-origin app.js still works. |
| ownership | shop/views.py | Log in as Alice, visit `/api/orders/<Bob seed order ID>/`. Baseline returns dummy Bob order; hardened 404. Alice's own order remains accessible. |
| headers | settings.py and middleware.py | Network > main document > Response Headers; check nosniff, Referrer-Policy, X-Frame-Options, Permissions-Policy. |

## Existing controls to verify
Authentication: log out and open `/`; redirects to login. CSRF: automated test sends authenticated POST without token and expects 403. ORM: search for punctuation or quotes; ORM treats it as data, not SQL. Do not disable these controls.

## Automated tests
`python manage.py test` checks baseline pricing, hardened pricing/stock/ownership/CSP/frame header/render configuration, login, CSRF and basic search response. Browser behaviour still requires manual verification. Tests use a separate test database.

## Architecture
Browser (HTML/JS/CSS) -> Django middleware -> URL routing -> views (authentication, ownership, input parsing) -> services (pricing, stock validation) -> ORM models -> SQLite. Responses pass through middleware; browser enforces security headers.

## Production follow-up (not implemented)
Use real HTTPS, HSTS after HTTPS validation, Secure cookies, environment secrets, DEBUG=False, production server, rate limiting, security logging, transactional inventory reservation and database constraints. Do not enable HSTS or HTTPS redirection in this HTTP-only lab. Use pinned dependency versions after testing and dependency scanning. No payments or stored reviews implemented.
