# Data Pilot — Análise Inteligente de Dados com Agentes de IA

O **Data Pilot** é uma aplicação de análise de vendas que combina processamento de dados em Python, visualização interativa e um agente de IA capaz de responder perguntas em linguagem natural.

O projeto utiliza dados do conjunto público de e-commerce brasileiro da Olist para transformar registros de pedidos e itens em indicadores de negócio consultáveis por meio de um dashboard ou de uma interface conversacional.

> **Princípio arquitetural:** o Python calcula; a IA interpreta e explica. Os resultados numéricos são obtidos por ferramentas determinísticas, e não estimados pelo modelo de linguagem.

---

## Objetivos do projeto

O Data Pilot foi desenvolvido para demonstrar, em um único projeto, conceitos de:

- Engenharia e preparação de dados.
- Análise de dados com Python e Pandas.
- Construção de dashboards interativos.
- Integração de modelos de linguagem por API.
- Agentes de IA com chamadas de ferramentas (*tool calling*).
- Separação de responsabilidades entre aplicação, dados e IA.
- Testes automatizados e tratamento de erros.
- Observabilidade com logs e identificação de solicitações.

## Funcionalidades

### 1. Pipeline de dados

O projeto transforma os arquivos de origem da Olist em uma base consolidada para análise.

O processo contempla:

- Leitura dos arquivos CSV de origem.
- Validação de colunas necessárias.
- Relacionamento entre pedidos, itens, clientes e produtos.
- Tradução e normalização de categorias.
- Padronização dos status dos pedidos.
- Conversão de datas e valores.
- Cálculo da receita por item.
- Limpeza e preparação da base para análise.

A preparação dos dados é implementada nos módulos `olist.py` e `data_prep.py`.

### 2. Dashboard de vendas

A interface apresenta indicadores calculados em Python e permite filtrar os resultados por categoria.

Indicadores disponíveis:

| Indicador | Descrição |
|---|---|
| Receita Total | Receita dos pedidos concluídos. |
| Pedidos Concluídos | Quantidade de pedidos concluídos. |
| Ticket Médio | Receita média por pedido concluído. |
| Clientes Únicos | Quantidade de clientes distintos. |
| Taxa de Cancelamento | Percentual de pedidos cancelados no recorte analisado. |
| Receita Média por Cliente | Receita dividida pela quantidade de clientes únicos. |

O dashboard também apresenta um gráfico de barras com a evolução mensal da receita dos pedidos concluídos.

### 3. Chat com os dados

O usuário pode fazer perguntas em português sobre os indicadores de vendas.

O agente utiliza a API do OpenRouter para interpretar a solicitação e, quando necessário, acionar ferramentas que consultam as métricas calculadas em Python.

Exemplos de perguntas:

- Qual foi a receita total dos pedidos concluídos?
- Quantos pedidos foram concluídos?
- Qual é o ticket médio?
- Quantos clientes únicos existem?
- Qual foi a taxa de cancelamento?
- Como evoluiu a receita mensal?

A IA não deve inventar, estimar ou calcular valores de vendas. Quando a pergunta exige dados, o agente utiliza as ferramentas disponíveis e explica os resultados retornados.

### 4. Ferramentas do agente

O agente possui ferramentas específicas para consultar os indicadores:

| Ferramenta | Responsabilidade |
|---|---|
| `get_total_revenue` | Consultar a receita total. |
| `get_total_orders` | Consultar a quantidade de pedidos concluídos. |
| `get_average_ticket` | Consultar o ticket médio. |
| `get_unique_customers` | Consultar a quantidade de clientes únicos. |
| `get_cancellation_rate` | Consultar a taxa de cancelamento. |
| `get_monthly_revenue` | Consultar a receita mensal. |
| `get_average_revenue_per_customer` | Consultar a receita média por cliente. |

As ferramentas são implementadas em `tools.py`, enquanto a coordenação das chamadas ao modelo de linguagem fica em `llm_agent.py`.

### 5. Observabilidade

O processamento das solicitações possui mecanismos de observabilidade implementados com o módulo de logging do Python.

Entre os recursos disponíveis estão:

- Identificação de cada solicitação por `request_id`.
- Correlação dos eventos relacionados à mesma solicitação.
- Registro do status final do processamento.
- Medição da duração total da consulta.
- Medição individual das chamadas ao serviço de IA.
- Identificação de falhas pelo tipo de exceção.
- Mensagens de erro seguras para a interface.

A implementação está documentada em [`docs/OBSERVABILITY.md`](docs/OBSERVABILITY.md).

---

## Arquitetura

O projeto separa a preparação dos dados, o cálculo das métricas, a interação com o modelo de linguagem e a apresentação dos resultados.

```mermaid
flowchart TD
    A["Arquivos originais da Olist"] --> B["olist.py"]
    B --> C["Base de vendas bruta"]
    C --> D["data_prep.py"]
    D --> E["Base de vendas preparada"]

    E --> F["Aplicação Streamlit"]

    F --> G["Dashboard"]
    F --> H["Chat com IA"]

    G --> I["metrics.py"]

    H --> J["DataPilotAgent"]
    J <--> K["OpenRouter"]

    J --> L["tools.py"]
    L --> I
    I --> L
    L --> J
    J --> H
```

---

### Separação de responsabilidades

| Componente | Responsabilidade |
|---|---|
| `app.py` | Inicialização e navegação da aplicação. |
| `olist.py` | Consolidação dos arquivos de origem da Olist. |
| `data_prep.py` | Limpeza, normalização e preparação dos dados. |
| `metrics.py` | Cálculo dos indicadores de negócio. |
| `tools.py` | Definição e execução das ferramentas de consulta. |
| `llm_agent.py` | Integração com o modelo de linguagem e coordenação do agente. |
| `config.py` | Configurações e variáveis de ambiente. |
| `logging_config.py` | Configuração dos logs e correlação por solicitação. |
| `ui/dashboard.py` | Interface visual e indicadores. |
| `ui/chat_view.py` | Interface conversacional. |

---

## Tecnologias utilizadas

| Tecnologia | Aplicação no projeto |
|---|---|
| Python 3.13+ | Linguagem principal. |
| Pan![alt text](mermaid-diagram.png)das | Manipulação e análise de dados. |
| Streamlit | Construção da interface web. |
| Plotly | Visualizações interativas. |
| OpenRouter | Acesso ao modelo de linguagem. |
| OpenAI Python SDK | Comunicação com a API compatível com OpenAI. |
| uv | Gerenciamento de dependências e ambiente Python. |
| pytest | Testes automatizados. |
| Ruff | Verificação e padronização do código. |
| python-dotenv | Carregamento das variáveis de ambiente. |

---

## Estrutura do projeto

```text
data-pilot/
├── .env.example
├── .gitignore
├── AGENTS.md
├── app.py
├── docs/
│   └── OBSERVABILITY.md
├── pyproject.toml
├── README.md
├── src/
│   └── data_pilot/
│       ├── __init__.py
│       ├── config.py
│       ├── data_prep.py
│       ├── llm_agent.py
│       ├── logging_config.py
│       ├── metrics.py
│       ├── olist.py
│       ├── tools.py
│       └── ui/
│           ├── chat_view.py
│           └── dashboard.py
├── tests/
│   ├── test_agent.py
│   ├── test_chat_view.py
│   ├── test_config.py
│   ├── test_data_prep.py
│   ├── test_logging_config.py
│   ├── test_metrics.py
│   └── test_tools.py
└── uv.lock
```

Os arquivos de dados e as credenciais são mantidos localmente e não fazem parte do versionamento do projeto.

---

## Como executar o projeto

### Pré-requisitos

- Python 3.13 ou superior.
- [uv](https://docs.astral.sh/uv/).
- Uma conta no [OpenRouter](https://openrouter.ai/) e uma chave de API para utilizar o chat.

### 1. Clonar o repositório

```bash
git clone https://github.com/douglasfariasil/data-pilot.git

cd data-pilot
```

### 2. Instalar as dependências

```bash
uv sync
```

### 3. Configurar as variáveis de ambiente

Copie o arquivo de exemplo:

```bash
cp .env.example .env
```

Configure as variáveis no arquivo `.env`:

```env
OPENROUTER_API_KEY=sua_chave_de_api

OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

OPENROUTER_MODEL=openrouter/free
```

Substitua `sua_chave_de_api` pela sua própria chave do OpenRouter.

**Importante:** não compartilhe sua chave de API e não envie o arquivo `.env` para o GitHub.

### 4. Preparar os dados

O projeto utiliza arquivos do conjunto público de dados da Olist.

A função `build_olist_sales()` recebe o diretório com os arquivos de origem e gera a base consolidada `sales.csv`.

Os arquivos esperados são:

```text
olist_source/
├── olist_orders_dataset.csv
├── olist_order_items_dataset.csv
├── olist_customers_dataset.csv
├── olist_products_dataset.csv
└── product_category_name_translation.csv
```

Com os arquivos disponíveis, execute a função de consolidação:

```bash
uv run python -c "from pathlib import Path; from data_pilot.olist import build_olist_sales; build_olist_sales(Path('data/raw/olist_source'), Path('data/raw/sales.csv'))"
```

A aplicação utiliza `data/raw/sales.csv` como origem e `data/processed/sales_clean.csv` como base preparada.

O pipeline de preparação é executado pela aplicação quando necessário.

### 5. Executar a aplicação

```bash
uv run streamlit run app.py
```

O Streamlit disponibilizará o endereço local para acessar o Data Pilot pelo navegador.

### 6. Executar os testes

```bash
uv run pytest -q
```

### 7. Verificar a qualidade do código

```bash
uv run ruff check .
```

---

## Testes e qualidade

O projeto possui testes automatizados para os principais componentes:

- Agente de IA e tratamento de respostas.
- Interface conversacional.
- Configurações.
- Preparação dos dados.
- Configuração de logging.
- Cálculo das métricas.
- Definição e execução das ferramentas.

A suíte de testes foi executada com **105 testes aprovados** na última validação documentada.

Para repetir a validação no ambiente local:

```bash
uv run pytest -q
uv run ruff check .
git diff --check
```

---

## Segurança e confiabilidade

Algumas decisões de implementação procuram reduzir riscos durante o processamento:

- Credenciais armazenadas em variáveis de ambiente.
- Arquivo `.env` excluído do versionamento.
- Validação da estrutura das chamadas de ferramentas.
- Limite de chamadas de ferramentas por solicitação.
- Limites para o tamanho dos argumentos e resultados.
- Timeout e tentativas configuradas na comunicação com a API.
- Mensagens de erro controladas na interface.
- Logs sem inclusão intencional de chaves de API, perguntas completas ou resultados integrais das ferramentas.

A IA não é utilizada como fonte direta dos indicadores: os valores são retornados pelas funções de métricas em Python.

---

## Limitações atuais

O Data Pilot é um projeto de portfólio em evolução.

Entre as limitações atuais estão:

- A aplicação depende da disponibilidade do serviço de IA para utilizar o chat.
- O dashboard depende dos arquivos locais de dados preparados.
- A observabilidade é baseada em logs da aplicação.
- Ainda não existe uma plataforma centralizada de logs.
- Ainda não existem alertas automáticos ou dashboards dedicados de monitoramento.
- Ainda não existe rastreamento distribuído entre serviços.

Esses pontos representam possibilidades de evolução, não funcionalidades já implementadas.

---

## Fonte dos dados

O projeto utiliza o conjunto **Brazilian E-Commerce Public Dataset by Olist**, disponibilizado publicamente no Kaggle.

**Fonte:** [Brazilian E-Commerce Public Dataset by Olist — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

O conjunto contém dados anonimizados de pedidos, clientes, produtos e itens de vendas do comércio eletrônico brasileiro.

Os arquivos originais são utilizados para fins de estudo, desenvolvimento e demonstração de técnicas de engenharia, preparação, análise e visualização de dados.

Os dados não são distribuídos junto com o código-fonte deste projeto. Consulte a página original do conjunto de dados para verificar os termos de uso, a licença e as condições de redistribuição.

---

## Próximas evoluções

Possíveis melhorias para versões futuras:

- Disponibilizar a aplicação por meio de deploy público.
- Automatizar a preparação e atualização dos dados.
- Ampliar os indicadores e análises exploratórias.
- Adicionar monitoramento agregado de desempenho.
- Avaliar a inclusão de uma API para disponibilizar as métricas.
- Melhorar a experiência de uso e a documentação técnica.

---

## Autor

**Douglas Faria da Silva**

Projeto desenvolvido como parte da minha jornada de aprendizado em Python, análise de dados, engenharia de software e aplicações com inteligência artificial.

- GitHub: https://github.com/douglasfariasil
- Repositório: https://github.com/douglasfariasil/data-pilot

---
