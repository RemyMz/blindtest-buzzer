from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

app = FastAPI()

# Liste des joueurs connectés (gardée en mémoire tant que le serveur tourne)
connexions: list[WebSocket] = []


async def diffuser(message: str):
    """Envoie un message à tous les joueurs connectés."""
    for ws in connexions:
        await ws.send_text(message)


@app.get("/")
def accueil():
    return FileResponse("index.html")


@app.websocket("/ws/{prenom}")
async def joueur(websocket: WebSocket, prenom: str):
    await websocket.accept()
    connexions.append(websocket)
    await diffuser(f"{prenom} a rejoint 🎉")
    try:
        while True:  # on garde la connexion ouverte
            await websocket.receive_text()
    except WebSocketDisconnect:
        connexions.remove(websocket)
        await diffuser(f"{prenom} est parti 👋")