# Roteiro rápido de apresentação

1. Objetivo: classificar imagens em RG antigo, RG novo e inválido.
2. Parte 1: OCR e Random Forest com características extraídas das imagens; parte 2: redes convolucionais com Transfer Learning.
3. Dados: 300 imagens iniciais, 297 após retirar duplicatas, 207 de treino, 45 de validação, 45 de teste.
4. Modelos: MobileNetV2 e EfficientNetB0 pré-treinadas no ImageNet. Ambas obtiveram 100% nas métricas registradas; MobileNetV2 foi selecionado no empate e ocupa menos espaço. Mostre a matriz: 15 acertos por classe.
5. Limitação: os dados aumentados não foram agrupados pelo documento original; os resultados podem estar superestimados.
6. Grad-CAM: apresente a figura do notebook. Explique que as regiões quentes contribuíram positivamente para a previsão. Os picos ficaram na região superior direita, central inferior e central esquerda, respectivamente. Não houve erros no teste; não invente exemplos.
7. API: mostre `/docs`, execute `/classificar` nos modos texto, imagem e ambos com uma imagem autorizada. Se o modelo da parte 1 estiver ausente, mostre o modo imagem e explique que os outros dois exigem o artefato original.
8. Conclusão: a meta numérica foi atingida no teste disponível; falta avaliar em documentos independentes. Classificar RG não comprova autenticidade.
