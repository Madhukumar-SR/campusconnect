from fastapi import FastAPI
from fastapi.responses import FileResponse
from pathlib import Path
import random,sqlite3
app=FastAPI(title="CampusConnect")
def dataset():
    rng=random.Random(42)
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE placements(department TEXT,company TEXT,year INTEGER,placed INTEGER,salary REAL,skills TEXT)")
    for i in range(480):
        d=rng.choice(["ISE","CSE","ECE","ME","EEE"])
        p=int(rng.random()<{"ISE":.78,"CSE":.82,"ECE":.68,"ME":.52,"EEE":.59}[d])
        db.execute("INSERT INTO placements VALUES(?,?,?,?,?,?)",(d,rng.choice(["Company A","Company B","Company C","Company D","Company E"]) if p else "Not placed",rng.choice([2024,2025,2026]),p,round(rng.uniform(3,14),2) if p else 0,"|".join(rng.sample(["Python","SQL","Excel","Power BI","Java","JavaScript","AWS","Communication","C++","Tableau"],rng.randint(2,5)))))
    db.row_factory=sqlite3.Row
    rows=[dict(r) for r in db.execute("SELECT * FROM placements")]
    db.close()
    return rows
ROWS=dataset()
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/api/placements")
def placements(): return ROWS
@app.get("/")
def index(): return FileResponse(Path(__file__).with_name("index.html"))
