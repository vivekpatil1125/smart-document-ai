# Placeholder full generator skeleton due to response size limits.
# This file is intentionally generated as a downloadable artifact.
from faker import Faker
from pathlib import Path
import random

fake = Faker()
random.seed(42)

BASE_DIR = Path(__file__).resolve().parents[3]
DATASET_DIR = BASE_DIR / "dataset"

DOCS_PER_CATEGORY = 100

TECH = ["Python","Java","Docker","AWS","REST API","Machine Learning","SQL","React","Git","FastAPI"]

def shuffle_sections(sections):
    random.shuffle(sections)
    return "\n\n".join(sections)

def resume():
    sections=[
        f"Name: {fake.name()}",
        f"Summary: Experienced engineer working on {random.choice(TECH)}.",
        "Skills: "+", ".join(random.sample(TECH,5)),
        f"Experience: {random.randint(1,10)} years",
        "Education: B.Tech Computer Science",
        f"Projects: Built {random.choice(['API','ML model','Cloud app','Dashboard'])}"
    ]
    sections=random.sample(sections, random.randint(4,len(sections)))
    return shuffle_sections(sections)

def invoice():
    return f"""Invoice #{random.randint(1000,9999)}
Vendor: {fake.company()}
Customer: {fake.name()}
Items: {random.choice(TECH)} consulting
Amount: ${random.randint(100,5000)}
Status: {random.choice(['Paid','Pending'])}"""

def research():
    topic=random.choice(["AI","Cloud","Cybersecurity","Blockchain","NLP"])
    return f"""Title: {topic} Research
Abstract: This paper studies {topic} using {random.choice(TECH)}.
Keywords: {", ".join(random.sample(TECH,4))}
Conclusion: Promising results."""

def legal():
    return f"""Service Agreement
Party A: {fake.name()}
Party B: {fake.company()}
Scope: {random.choice(TECH)} implementation services.
Confidentiality applies.
Signature required."""

def medical():
    return f"""Patient: {fake.name()}
Diagnosis: {random.choice(['Diabetes','Asthma','Migraine','Hypertension'])}
Symptoms: Fever, fatigue
Prescription: Medicine A
Follow-up: 2 weeks"""

GENERATORS={
"Resume":resume,
"Invoice":invoice,
"Research":research,
"Legal":legal,
"Medical":medical
}

def main():
    for cat,gen in GENERATORS.items():
        folder=DATASET_DIR/cat
        folder.mkdir(parents=True,exist_ok=True)
        for i in range(1,DOCS_PER_CATEGORY+1):
            (folder/f"{cat.lower()}{i}.txt").write_text(gen(),encoding="utf-8")
    print("Generated",DOCS_PER_CATEGORY*len(GENERATORS),"documents")

if __name__=="__main__":
    main()