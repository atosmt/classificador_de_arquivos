import io
from PIL import Image
from fastapi.testclient import TestClient
from app import parte2


def test_modos(monkeypatch, tmp_path):
    modelo = tmp_path / 'modelo'
    modelo.touch()
    monkeypatch.setattr(parte2, 'MODELO', modelo)
    monkeypatch.setattr(parte2, 'MODELO_IMAGEM', modelo)
    monkeypatch.setattr(parte2, 'extrair_features', lambda img: {})
    monkeypatch.setattr(parte2, 'prever', lambda f: {'classe': 'rg_novo'})
    monkeypatch.setattr(parte2, 'classificar_imagem', lambda img: {'classe': 'rg_novo'})
    buffer = io.BytesIO()
    Image.new('RGB', (32, 32)).save(buffer, format='PNG')
    with TestClient(parte2.app) as client:
        for modo in ('texto', 'imagem', 'ambos'):
            resposta = client.post('/classificar', params={'modo': modo},
                                   files={'arquivo': ('teste.png', buffer.getvalue(), 'image/png')})
            assert resposta.status_code == 200
            dados = resposta.json()
            assert ('texto' in dados) == (modo in ('texto', 'ambos'))
            assert ('imagem' in dados) == (modo in ('imagem', 'ambos'))
        resposta = client.post('/classificar', params={'modo': 'outro'},
                               files={'arquivo': ('teste.png', buffer.getvalue(), 'image/png')})
        assert resposta.status_code == 422


def test_metricas():
    with TestClient(parte2.app) as client:
        resposta = client.get('/metricas')
        assert resposta.status_code == 200
        dados = resposta.json()
        assert dados['total_imagens'] == 45
        assert dados['melhor_modelo'] == 'MobileNetV2'
        assert dados['modelos']['MobileNetV2']['acuracia'] == 1.0
        assert dados['modelos']['EfficientNetB0']['recall_macro'] == 1.0
        assert dados['limitacao']
