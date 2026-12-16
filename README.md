# sombra-digital-hospitalar

Repositório de reprodutibilidade do artigo: **Arquitetura de Gêmeo Digital Preditivo de Apoio à Decisão para Cosimulação e Inferência em Tempo Real de Fluxos Hospitalares sobre FIWARE**.

**Tag de entrega:** `entrega-final`

## Estrutura do repositório

- `artigo/`: fontes LaTeX (`main.tex`, `tcc.cls`, `referencias.bib`) e `artigo.pdf`.
- `docker-compose.yml`: orquestração da pilha FIWARE, Mosquitto, TimescaleDB e Grafana.
- `scripts/baseline_orion_post.py`: medição da linha de base de latência (POST HTTP direto ao Orion, 1 Hz).
- `scripts/eval_latencia.sql`: consulta SQL para extração das latências no TimescaleDB.
- `scripts/train_eval_ridge.py`: treino e avaliação comparativa (Ridge, naïve por rota, Random Forest e Gradient Boosting).
- `data/processed/01_pacientes_concluidos_duracao.csv`: base consolidada com 606 pacientes concluídos.

## Comandos para reprodução (Seção VI)

```bash
# 1. Subir a infraestrutura
docker compose up -d

# 2. Medir a linha de base de latência (n=20)
python scripts/baseline_orion_post.py

# 3. Extrair latências da arquitetura proposta (n=164 / n=188)
docker exec -it timescaledb psql -U postgres -d postgres -f scripts/eval_latencia.sql

# 4. Reproduzir a Tabela de desempenho preditivo (n=122 de teste)
python scripts/train_eval_ridge.py --data data/processed/01_pacientes_concluidos_duracao.csv
