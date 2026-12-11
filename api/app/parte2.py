"""API da parte 2: reaproveita a API da parte 1 e acrescenta uma rota."""
from functools import lru_cache
from pathlib import Path
from typing import Literal
import os
import io

import cv2
import numpy as np
from fastapi import File, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool
from PIL import Image, ImageOps

from .main import app, decodificar_imagem, LIMITE_BYTES, LIMITE_PROCESSAMENTOS, TIPOS_ACEITOS
from .features import extrair_features
from .modelo import MODELO, prever

CLASSES = ['invalido', 'rg_antigo', 'rg_novo']
MODELO_IMAGEM = Path(os.environ.get('MODELO_IMAGEM_PATH') or
                     Path(__file__).resolve().parents[1] / 'modelos' / 'melhor_modelo.keras')


@lru_cache(maxsize=1)
def carregar_modelo_imagem():
    from tensorflow import keras
    return keras.models.load_model(MODELO_IMAGEM, compile=False, safe_mode=True)


def classificar_imagem(imagem):
    # A decodificação anterior valida os limites. A orientação EXIF é aplicada como no treino.
    if isinstance(imagem, bytes):
        with Image.open(io.BytesIO(imagem)) as original:
            rgb = ImageOps.exif_transpose(original).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
    else:
        rgb = Image.fromarray(cv2.cvtColor(imagem, cv2.COLOR_BGR2RGB)).resize((224, 224), Image.Resampling.BILINEAR)
    entrada = np.asarray(rgb, dtype=np.float32)[None, ...]
    # A normalização já está dentro do modelo salvo.
    probs = carregar_modelo_imagem().predict(entrada, verbose=0)[0]
    indice = int(np.argmax(probs))
    return {'classe': CLASSES[indice], 'confianca': float(probs[indice]),
            'probabilidades': {classe: float(p) for classe, p in zip(CLASSES, probs)}}



def executar(dados, modo):
    imagem = decodificar_imagem(dados)
    resultado = {'modo': modo}

    try:
        if modo in ('texto', 'ambos'):
            resultado['texto'] = prever(extrair_features(imagem))

        if modo in ('imagem', 'ambos'):
            resultado['imagem'] = classificar_imagem(dados)

    except Exception as erro:
        import logging
        logging.getLogger("uvicorn.error").exception(
            "Erro durante a classificacao"
        )
        raise HTTPException(
            500, 'Falha ao classificar a imagem'
        ) from erro

    return resultado


@app.post('/classificar')
async def classificar(arquivo: UploadFile = File(...),
                      modo: Literal['texto', 'imagem', 'ambos'] = 'ambos'):
    try:
        if arquivo.content_type not in TIPOS_ACEITOS:
            raise HTTPException(415, 'Envie uma imagem em formato suportado')
        dados = await arquivo.read(LIMITE_BYTES + 1)
    finally:
        await arquivo.close()
    if len(dados) > LIMITE_BYTES:
        raise HTTPException(413, 'Imagem maior que 5 MB')
    if modo in ('texto', 'ambos') and not MODELO.is_file():
        raise HTTPException(503, 'Modelo da parte 1 indisponível')
    if modo in ('imagem', 'ambos') and not MODELO_IMAGEM.is_file():
        raise HTTPException(503, 'Modelo de imagem indisponível')
    async with LIMITE_PROCESSAMENTOS:
        return await run_in_threadpool(executar, dados, modo)


@app.get('/metricas', summary='Métricas dos modelos de imagem')
def metricas():
    """Retorna os resultados salvos do conjunto de teste, sem executar os modelos."""
    import json
    caminho = Path(__file__).with_name('metricas.json')
    return json.loads(caminho.read_text(encoding='utf-8'))
