from fastapi import FastAPI

app = FastAPI(title="Smart Document AI")


@app.get("/")
def home():
    return {"message": "Backend is running!"}