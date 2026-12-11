import json

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

app = FastAPI()

connexions: list[WebSocket] = []
premier_buzz: str | None = None  # prénom du premier qui a buzzé dans la manche


async def diffuser(evenement: dict):
    """Envoie un événement (en JSON) à tous les joueurs connectés."""
    message = json.dumps(evenement)
    for ws in connexions:
        await ws.send_text(message)


@app.get("/")
def accueil():
    return FileResponse("index.html")


@app.websocket("/ws/{prenom}")
async def joueur(websocket: WebSocket, prenom: str):
    global premier_buzz
    await websocket.accept()
    connexions.append(websocket)
    await diffuser({"type": "arrivee", "prenom": prenom})
    try:
        while True:
            data = json.loads(await websocket.receive_text())

            if data["type"] == "buzz" and premier_buzz is None:
                premier_buzz = prenom
                await diffuser({"type": "buzz", "prenom": prenom})

            elif data["type"] == "reset":
                premier_buzz = None
                await diffuser({"type": "reset"})

    except WebSocketDisconnect:
        connexions.remove(websocket)
        await diffuser({"type": "depart", "prenom": prenom})