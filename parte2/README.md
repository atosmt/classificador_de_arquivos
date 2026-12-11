# Parte 2 — Classificação de RG

## Metodologia e resultados

Foram usadas as arquiteturas MobileNetV2 e EfficientNetB0 com pesos do ImageNet, imagens RGB de 224 × 224 pixels e três classes: invalido, rg_antigo e rg_novo. O notebook utiliza divisão aproximada de 70% treino, 15% validação e 15% teste. A seleção usa o menor recall por classe e o F1 macro na validação, sem escolher pelo teste. Os dois modelos obtiveram 100% nas métricas de validação e teste exportadas; MobileNetV2 foi selecionado no empate (primeiro na ordem do notebook) e possui arquivo menor.

Limitação: a divisão não foi agrupada por documento original. Imagens aumentadas do mesmo documento podem aparecer em conjuntos diferentes. As métricas são exploratórias e não comprovam generalização em documentos independentes. A meta numérica de 90% foi atingida no teste disponível. A reavaliação dos pesos salvos confirmou 45/45 acertos em ambos os modelos, 15 por classe. Os mapas Grad-CAM foram calculados para as três classes, e a interpretação está no notebook. Os picos ocorreram nas regiões superior direita (inválido), central inferior (RG antigo) e central esquerda (RG novo); a resolução 7 × 7 não permite associar com segurança os picos a campos específicos. Não houve erros no teste disponível. Não publique imagens ou dados de documentos pessoais.

## Instalação e execução

Extraia o pacote sobre uma cópia do repositório original, mantendo a estrutura de pastas. Nenhum arquivo original precisa ser substituído. No ambiente Python compatível com as versões de TensorFlow e Keras utilizadas no Colab, instale também Tesseract OCR com idioma português, necessário para o modelo da parte 1.

Na pasta `api`:

```sh
python -m pip install -r requirements-parte2.txt
python -m uvicorn app.parte2:app --host 127.0.0.1 --port 8000
```

Acesse http://127.0.0.1:8000/docs e use POST /classificar. Escolha uma imagem no campo arquivo e um modo na query.

| Modo | Resultado |
| --- | --- |
| texto | Modelo Random Forest da parte 1 (OCR e características visuais extraídas) |
| imagem | MobileNetV2 |
| ambos | Resultados separados dos dois modelos |

Exemplo de chamada (com imagem de teste autorizada):

```sh
curl -X POST "http://127.0.0.1:8000/classificar?modo=ambos" -F "arquivo=@teste.png"
```

O modelo de imagem está em `api/modelos/melhor_modelo.keras`. Para os modos texto e ambos, a API original exige `api/modelos/modelo_api.joblib` (ou o caminho definido por MODELO_API_PATH). Se não existir, exporte com o CSV privado original: `python exportar_modelo.py caminho/do/analise_documentos.csv`. Não substitua automaticamente pelo random_forest.pkl da raiz, pois o formato esperado é diferente. O pacote não contém o CSV privado nem o joblib. O endpoint original da parte 1 continua disponível. O modo texto não recebe texto livre: reaproveita o classificador híbrido da parte 1, como descrito acima; confirme se isso atende à interpretação da professora.

O Dockerfile original não foi alterado e não executa a nova rota. A demonstração local usa o comando acima. Não exponha a API publicamente sem proteção e sem autorização para processar documentos.

## Testes

Na pasta api: `python -m pip install -r requirements-dev.txt` e `python -m pytest tests/test_parte2.py`. Os testes simulam as previsões. Faça também uma chamada real em cada modo com imagens autorizadas e os dois modelos disponíveis. A execução com TensorFlow e o modelo real não foi verificada neste ambiente.

## Evidências e apresentação

- `resultados/verificacao_modelos.json`: matrizes e relatório confirmados por reavaliação dos pesos, com Keras 3.13.2/PyTorch (arquiteturas reconstruídas, sem novo treino).
- `resultados/gradcam_anonimizado.png`: mapas de calor reais e miniaturas fortemente reduzidas, sem texto legível. A versão está incorporada no notebook.
- `resultados/EfficientNetB0.keras`: segundo modelo treinado. O MobileNetV2 selecionado está em `api/modelos/melhor_modelo.keras`.
- Demonstre os três modos pelo Swagger, usando imagens autorizadas.

O código da parte 1 permanece inalterado. Não publique o dataset, o CSV privado ou os documentos originais. Se o Git ignorar o Grad-CAM PNG, o notebook já contém a figura; se quiser publicar o PNG anonimizado, revise a imagem e adicione explicitamente apenas esse arquivo.

## Métricas na API

`GET /metricas` retorna acurácia, precisão, recall, F1-score e matrizes de confusão dos dois modelos de imagem no conjunto de teste (45 imagens). Os valores vão de 0 a 1; não são a confiança de uma previsão individual. A resposta inclui a limitação da divisão dos dados. A rota não executa OCR nem redes neurais.
