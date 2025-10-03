
# Serviço de NLP com Python, Flask e spaCy

Este projeto é um microsserviço de Processamento de Linguagem Natural (NLP) construído em Python. Sua única responsabilidade é receber um bloco de texto e uma lista de palavras-chave, e retornar uma análise estruturada indicando quais palavras foram encontradas, onde e em que contexto.

Ele foi projetado para ser consumido por um backend orquestrador (neste caso, uma API .NET), desacoplando a lógica de negócio da análise linguística pesada.

## ✨ Funcionalidades
- Expõe um único endpoint (POST /analyze) para realizar a análise de texto.

- Utiliza a biblioteca spaCy com o modelo pt_core_news_lg para uma análise robusta em português.

- Identifica palavras-chave com base em seus lemas, o que permite encontrar correspondências mesmo com variações de gênero, número (singular/plural) e conjugação verbal.

- Lida com a busca de expressões de múltiplas palavras.

- Retorna uma resposta em formato JSON detalhada, incluindo trechos ("snippets") do texto onde cada correspondência foi encontrada.

## 🛠️ Tecnologias
- Python 3.11+

- Flask: Micro-framework web para expor a API.

- spaCy: Biblioteca avançada para Processamento de Linguagem Natural.
