from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def accueil():
    return {"message": "Blindtest buzzer en construction"}