"""Demonstra os três modos usando uma imagem autorizada, sem abrir servidor público."""
import sys
from pathlib import Path
from fastapi.testclient import TestClient
from app.parte2 import app

if len(sys.argv) != 2:
    raise SystemExit('Uso: python demo_parte2.py caminho/imagem.jpg')

imagem = Path(sys.argv[1])
with TestClient(app) as client:
    for modo in ('texto', 'imagem', 'ambos'):
        with imagem.open('rb') as arquivo:
            import mimetypes
            tipo = mimetypes.guess_type(imagem.name)[0] or 'application/octet-stream'
            resposta = client.post('/classificar', params={'modo': modo}, files={'arquivo': (imagem.name, arquivo, tipo)})
        print(modo, resposta.status_code, resposta.json())
