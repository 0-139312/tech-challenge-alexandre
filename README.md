# Tech Challenge — Fase 3  
### API com Machine Learning em Produção

Este projeto foi desenvolvido como parte da **Fase 3 do Tech Challenge FIAP**, com o objetivo de construir uma **API completa que integra dados, armazena em banco, treina um modelo de Machine Learning e realiza previsões em produção**.

---

## Visão geral

A aplicação foi construída com **FastAPI** e containerizada via **Docker**, conectando-se a um banco **PostgreSQL**.  
Ela é capaz de:

1. **Coletar dados** por meio de um endpoint `/ingest`
2. **Transformar e estruturar** os dados no banco via `/transform`
3. **Treinar um modelo de Machine Learning** utilizando regressão linear (`scikit-learn`)
4. **Servir previsões em tempo real** com o endpoint `/predict`

O projeto segue o ciclo completo de **Data Pipeline + ML + API**, garantindo reprodutibilidade, escalabilidade e integração entre as fases anteriores.

---

## Estrutura do projeto
fase_3/
├── app/
│ ├── init.py
│ ├── main.py # API principal com endpoints e carregamento do modelo
│ ├── db.py # Configuração do banco e sessão
│ ├── models.py # Modelos ORM (RawData, Message)
│ └── model/
│ └── model.joblib # Modelo de ML treinado e salvo
│
├── scripts/
│ └── train.py # Script de treinamento e salvamento do modelo
│
├── Dockerfile # Imagem da API
├── docker-compose.yml # Orquestração com banco PostgreSQL
├── requirements.txt # Dependências do projeto
└── README.md


---

## Como executar localmente

### 1️⃣ Clonar o repositório
git clone https://github.com/SEU_USUARIO/fase_3-techchallenge.git
cd fase_3-techchallenge

### 2️⃣ Subir os containers
docker compose up --build

### 3️⃣ Verificar se está tudo certo

Abra no navegador:
http://127.0.0.1:9000/docs

Você verá a documentação interativa do Swagger.

## Endpoints principais
🔹 /ingest (POST)

Recebe dados brutos e armazena no banco.

🔹 /transform (POST)

Processa os dados brutos (RawData) e transforma em mensagens estruturadas (Message).

🔹 /predict (POST)

Usa o modelo de Machine Learning treinado para prever novos valores com base em dados enviados.

## Sobre o modelo de Machine Learning

### O modelo foi desenvolvido no script scripts/train.py utilizando:

Scikit-learn

LinearRegression

Ele foi treinado com base nos dados de mensagens processadas (Message), onde o campo valor é usado como variável preditora.

Após o treinamento, o modelo é salvo como:

app/model/model.joblib


E carregado automaticamente pela API no startup:

MODEL = joblib.load("model/model.joblib")

## Banco de dados

O banco é PostgreSQL, gerenciado via SQLAlchemy ORM.

Tabelas principais:

RawData → armazena os dados brutos coletados

Message → contém os dados transformados, prontos para análise e modelagem

A integração é feita automaticamente pelos endpoints /ingest e /transform.