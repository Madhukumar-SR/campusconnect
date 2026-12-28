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

from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import pandas as pd
import re
examples={
"Data Analytics":["SQL Python dashboards","Excel Power BI reporting","Tableau data visualization","pandas statistics analysis","SQL business intelligence","data cleaning metrics"],
"Software Engineering":["Java Spring backend","JavaScript React frontend","Python API development","C++ algorithms programming","REST software testing","full stack web developer"],
"Cloud and DevOps":["AWS Docker deployment","Kubernetes cloud infrastructure","Linux CI CD pipelines","Terraform AWS automation","cloud monitoring containers","DevOps network operations"],
"Electronics":["embedded C microcontroller","VLSI RTL Verilog","PCB circuit design","IoT sensors firmware","signal processing electronics","FPGA digital design"]}
X=[s for a in examples.values() for s in a]
Y=[k for k,a in examples.items() for s in a]
xt,xv,yt,yv=train_test_split(X,Y,test_size=8,random_state=42,stratify=Y)
model=make_pipeline(TfidfVectorizer(ngram_range=(1,2)),LogisticRegression(max_iter=500))
model.fit(xt,yt)
score=accuracy_score(yv,model.predict(xv))
model.fit(X,Y)
class Circular(BaseModel):
    text:str=Field(min_length=1,max_length=20000)
    skills:str=Field(default="",max_length=4000)
    cgpa:float=Field(default=0,ge=0,le=10)
    backlogs:int=Field(default=0,ge=0,le=100)
@app.post("/api/recruitment")
def recruitment(body:Circular):
    t=body.text
    vocab=["Python","SQL","Excel","Power BI","Java","JavaScript","AWS","Communication","C++","Tableau","React","Docker","Linux","Verilog","FPGA","Pandas","Kubernetes","Git","Embedded C"]
    def extract(s):
        return [k for k in vocab if re.search(r"(?<![\w+])"+re.escape(k)+r"(?![\w+])",s,re.I)]
    needed=extract(t)
    owned=extract(body.skills)
    cg=re.search(r"(?:minimum\s+)?CGPA\s*[:>= ]+\s*(\d+(?:\.\d+)?)",t,re.I)
    no_backlog=bool(re.search(r"no (?:active )?backlogs|zero backlogs",t,re.I))
    checks=[]
    if cg: checks.append(body.cgpa>=float(cg.group(1)))
    if no_backlog: checks.append(body.backlogs==0)
    v=TfidfVectorizer(analyzer="char",ngram_range=(1,3)).fit_transform([t,body.skills or "none"])
    return {"classification":model.predict([t])[0],"required_skills":needed,"missing_skills":[k for k in needed if k not in owned],"similarity":round(float(cosine_similarity(v[0],v[1])[0,0]),3),"minimum_cgpa":float(cg.group(1)) if cg else None,"eligibility":"meets extracted criteria" if checks and all(checks) else "does not meet extracted criteria" if checks else "manual review required","validation_accuracy":score,"validation_samples":len(xv),"note":"Tiny synthetic training set; keyword and TF-IDF baseline, not a hiring decision. Other eligibility criteria require manual review."}
@app.get("/api/analytics")
def analytics():
    d=pd.DataFrame(ROWS)
    return {"yearly":d.groupby("year").placed.agg(["count","sum","mean"]).reset_index().to_dict("records"),"salary_summary":d.loc[d.placed==1,"salary"].describe().to_dict()}

@app.get("/api/data-quality")
def data_quality():
    return {"records":len(ROWS),"missing_values":sum(v is None for r in ROWS for v in r.values()),"invalid_salary":sum(r["salary"]<0 for r in ROWS),"source":"synthetic demo"}

@app.get("/api/department-report")
def department_report():
    with sqlite3.connect(":memory:") as db:
        pd.DataFrame(ROWS).to_sql("placements",db,index=False)
        result=pd.read_sql_query("""WITH stats AS (SELECT department,COUNT(*) AS students,SUM(placed) AS placed,AVG(CASE WHEN placed=1 THEN salary END) AS avg_salary FROM placements GROUP BY department) SELECT *,ROUND(100.0*placed/students,2) AS placement_rate,RANK() OVER (ORDER BY 1.0*placed/students DESC) AS placement_rank FROM stats""",db)
    return {"source":"synthetic demo","departments":result.to_dict("records")}
