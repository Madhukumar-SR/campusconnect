# CampusConnect — Placement Analytics

## Live demo

[Open live demo ↗](https://campusconnect-vqdu.onrender.com)


FastAPI, Python, SQLite, HTML, CSS and JavaScript dashboard. Includes 480 deterministic synthetic records, department/year filters, salary and skill charts, keyword skill matching, browser-only CSV import and export. Not official placement statistics or a hiring prediction system.

Run `pip install -r requirements.txt` then `uvicorn app:app --port 8000`. API docs `/docs`, health `/health`. No persistent database or login. CSV columns: department,company,year,placed,salary,skills. Skills separated by |; placed 0 or 1; salary annual LPA.
