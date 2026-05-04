# Projeto-ICD

**Tema:** análise de sentimentos e reações do público sobre o Oscar no Reddit.

**Integrantes:** Giullie Andrade, Lucas Marinho, Lucas Nery e Gustavo.

Este projeto coleta dados do Reddit com PRAW, salva posts e comentários em CSV, aplica análise de sentimentos com VADER e realiza uma análise exploratória em notebook, incluindo contagem de menções a filmes e clusterização com KMeans.

## Dados

Os dados foram coletados de discussões sobre o Oscar 2025 no Reddit:

- `post_coletado.csv`: metadados do post principal em r/Oscars.
- `comentarios_coletados.csv`: comentários do post em r/Oscars.
- `post_coletado_br.csv`: metadados do post principal em r/brasil.
- `comentarios_coletados_br_final.csv`: comentários do post em r/brasil.

As principais colunas de comentários são:

- `comentário`: texto do comentário.
- `sentimento`: classificação automática como `positivo`, `neutro` ou `negativo`.
- `upvotes`: score do comentário no Reddit.
- `depth`: profundidade do comentário na árvore de respostas.
- `autor` e `data`: disponíveis no conjunto brasileiro e no script de coleta revisado.

## Como executar

1. Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

No Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Abra o notebook:

```bash
jupyter notebook notebooks/relatorio.ipynb
```

O notebook já usa caminhos relativos a raiz do projeto, então pode ser executado pela raiz ou pela pasta `notebooks/`.

## Como coletar novos dados

Para usar a API do Reddit, crie um aplicativo em https://www.reddit.com/prefs/apps e configure as credenciais.

1. Copie o arquivo de exemplo:

```powershell
Copy-Item .env.example .env
```

2. Preencha o arquivo `.env`:

```text
REDDIT_CLIENT_ID=seu_client_id
REDDIT_CLIENT_SECRET=seu_client_secret
REDDIT_USER_AGENT=ProjetoICD/1.0 por seu_usuario
```

3. Rode a coleta:

```bash
python src/coleta_reddit.py --submission-id 1j24nvr --post-output data/post_coletado.csv --comments-output data/comentarios_coletados.csv
```

Para o post brasileiro usado no projeto:

```bash
python src/coleta_reddit.py --submission-id 1j2660r --post-output data/post_coletado_br.csv --comments-output data/comentarios_coletados_br_final.csv
```