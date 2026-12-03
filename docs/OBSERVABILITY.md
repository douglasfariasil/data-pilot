# Observabilidade

## 1. Objetivo

O Data Pilot utiliza logs estruturados para acompanhar o processamento das consultas, identificar falhas e correlacionar eventos relacionados a uma mesma solicitação.

A implementação permite acompanhar:

- Identificação individual de cada solicitação.
- Correlação de logs por `request_id`.
- Status final do processamento.
- Tempo total de execução da consulta.
- Tempo individual das chamadas ao serviço de IA.
- Identificação de falhas por tipo de exceção.
- Registro de eventos relevantes durante a execução.

A observabilidade é implementada por meio do módulo de logging do Python, sem dependência de uma plataforma externa.

## 2. Arquitetura

A implementação está distribuída entre três componentes principais:

| Componente | Responsabilidade |
|---|---|
| `logging_config.py` | Configuração do logging e propagação do identificador da solicitação. |
| `llm_agent.py` | Geração do `request_id`, medição de duração e classificação do resultado. |
| `ui/chat_view.py` | Registro de falhas inesperadas na interface e apresentação de mensagens seguras ao usuário. |

### Fluxo de uma solicitação

1. O usuário envia uma pergunta pela interface.
2. O agente gera um identificador único (`request_id`).
3. O identificador é armazenado em um `ContextVar`.
4. O processamento começa com o status `failure`.
5. O agente executa as etapas necessárias, incluindo chamadas ao serviço de IA e ferramentas de dados.
6. Os eventos são registrados nos logs com o identificador da solicitação.
7. O agente registra o status final e a duração total.
8. O contexto do identificador é restaurado no bloco `finally`.

## 3. Identificação e correlação de solicitações

Cada chamada ao método `ask()` recebe um identificador gerado com UUID:

```python
request_id = uuid.uuid4().hex[:8]
```

O identificador é armazenado em:

```python
request_id_context: ContextVar[str] = ContextVar(
    "request_id",
    default="-",
)
```

O `ContextVar` permite que os componentes envolvidos no processamento acessem o identificador da solicitação sem precisar recebê-lo como argumento em todas as funções.

Ao finalizar o processamento, o contexto é restaurado:

```python
finally:
    request_id_context.reset(token)
```

O agente também disponibiliza o último identificador por meio de:

```python
agent.last_request_id
```

Isso permite que a interface associe uma falha ao processamento correspondente.

## 4. Formato dos logs

O logging é configurado com nível `INFO` e utiliza o seguinte formato:

```text
2026-12-02 19:30:00 | INFO | data_pilot.llm_agent | request_id=abc12345 | Consulta iniciada
```

Os campos registrados são:

| Campo | Descrição |
|---|---|
| Timestamp | Data e horário do evento. |
| Level | Nível de severidade do log. |
| Logger | Módulo responsável pelo registro. |
| request_id | Identificador da solicitação. |
| Message | Descrição do evento. |

Os handlers recebem um filtro (`RequestIdFilter`) que adiciona automaticamente o identificador disponível no contexto ao registro de log.

## 5. Monitoramento de duração

O agente utiliza `time.perf_counter()` para medir o tempo de execução.

### 5.1 Duração total

O método `ask()` registra o início e a conclusão do processamento.

Evento de início:

```text
Consulta iniciada | request_id=abc12345
```

Evento de conclusão:

```text
Consulta finalizada | request_id=abc12345 | status=success | duration_ms=1250.50
```

A duração total representa o tempo de processamento do método `ask()`, incluindo as etapas executadas durante a solicitação.

### 5.2 Duração das chamadas de IA

As chamadas ao serviço de IA são medidas separadamente.

O campo `stage` identifica a etapa:

| Stage | Descrição |
|---|---|
| `ai_initial_call` | Primeira chamada ao serviço de IA, responsável por analisar a pergunta e, quando necessário, solicitar ferramentas. |
| `ai_final_call` | Chamada posterior à execução das ferramentas, responsável por produzir a resposta final. |

Exemplo:

```text
Chamada ao serviço de IA iniciada | request_id=abc12345 | stage=ai_initial_call

Chamada ao serviço de IA concluída | request_id=abc12345 | stage=ai_initial_call | duration_ms=850.20
```

Quando ocorre uma exceção durante uma chamada, o log registra a duração e o tipo da exceção.

## 6. Classificação de status

O agente utiliza `last_status` para identificar o resultado do processamento.

| Status | Significado |
|---|---|
| `not_started` | Estado inicial do agente, antes do processamento de uma solicitação. |
| `success` | A solicitação foi processada e uma resposta válida foi produzida. |
| `rejected` | Solicitação explicitamente rejeitada por validações de entrada ou de chamadas de ferramentas, incluindo ferramentas desconhecidas. |
| `failure` | O processamento não foi concluído com sucesso. Inclui falhas de API, execução de ferramentas, respostas inválidas e erros inesperados. |

O estado inicial de cada processamento é `failure`. O agente altera esse valor somente quando identifica explicitamente uma conclusão bem-sucedida ou uma rejeição.

Isso evita classificar uma execução incompleta como bem-sucedida.

## 7. Tratamento de falhas

O agente trata diferentes categorias de erros do serviço de IA:

| Categoria | Comportamento |
|---|---|
| Timeout | Registra a falha e informa que o serviço demorou para responder. |
| Erro de conexão | Registra a falha de conexão e orienta o usuário a verificar a conectividade. |
| Limite de solicitações | Informa que o serviço recebeu muitas solicitações. |
| Falha de autenticação | Informa que a autenticação precisa ser verificada. |
| Acesso negado | Informa que as permissões precisam ser verificadas. |
| Erro de API | Registra a falha e apresenta uma mensagem genérica. |
| Erro inesperado | Registra o tipo da exceção e apresenta uma mensagem segura. |

Os logs registram o tipo da exceção (`error_type`), sem incluir diretamente sua mensagem.

Os registros devem ser revisados para evitar que argumentos de ferramentas, dados de consultas ou informações sensíveis sejam incluídos nas mensagens de log.

Na interface, falhas inesperadas também são registradas com o `request_id` associado ao agente, permitindo localizar os eventos correspondentes.

## 8. Segurança dos logs

A implementação procura evitar a exposição de informações sensíveis nos registros.

As mensagens de log não devem incluir:

- Chaves de API.
- Conteúdo completo das perguntas dos usuários.
- Respostas completas do serviço de IA.
- Resultados completos das ferramentas.
- Dados pessoais ou informações financeiras desnecessárias.

Para identificar falhas, são utilizados campos como:

- `request_id`
- `stage`
- `duration_ms`
- `status`
- `error_type`

As credenciais permanecem nas variáveis de ambiente, e o arquivo `.env` não deve ser versionado.

## 9. Limitações atuais

A implementação atual fornece observabilidade por meio de logs da aplicação.

Ainda não estão implementados:

- Plataforma centralizada de gerenciamento de logs.
- Persistência dedicada dos registros.
- Métricas agregadas de desempenho.
- Dashboards de monitoramento.
- Alertas automáticos.
- Rastreamento distribuído entre serviços.

Essas funcionalidades podem ser consideradas em futuras evoluções do projeto.

## 10. Benefícios para o projeto

A implementação permite:

- Identificar qual solicitação originou uma falha.
- Acompanhar o tempo total de processamento.
- Comparar a duração das etapas de interação com a IA.
- Diferenciar solicitações rejeitadas de falhas de execução.
- Investigar problemas sem depender da exposição de dados sensíveis.
- Facilitar a manutenção e a evolução da aplicação.

A observabilidade complementa a arquitetura do Data Pilot, mantendo o processamento de métricas determinístico em Python e utilizando a IA exclusivamente para interpretar e explicar os resultados.
