# Plano de Testes para Validação de Modelos Ollama

## 1. Objetivo

Este plano descreve como utilizar o script `benchmark.py` para validar o desempenho, o consumo de recursos e a estabilidade de cada `Modelfile` customizado no seu hardware específico (i7 CPU, 40GB RAM, 4GB VRAM). O objetivo é coletar métricas de forma automatizada para decidir quais modelos são práticos para uso no dia a dia.

## 2. Pré-requisitos

Antes de executar o benchmark, certifique-se de que você tem:

1.  **Modelos Criados:** Todos os modelos que você deseja testar devem ter sido criados no Ollama, seguindo a convenção de nomenclatura `<nome-do-modelo-base>-custom` (ex: `mistral-nemo-custom`). Use os comandos `ollama create ...` para isso.
2.  **Ollama em Execução:** O servidor do Ollama está rodando (`ollama serve`). O script se conecta à API do Ollama.
3.  **Instalação do `uv` e Dependências:** O ambiente virtual deve estar configurado e as dependências (`requests`, `psutil`) instaladas. Caso contrário, execute:
    ```bash
    uv pip install -r requirements.txt
    ```
4.  **Imagem de Teste:** Para os testes de visão, tenha uma imagem JPEG (ex: uma foto de uma cidade, um animal, ou um objeto) salva em um caminho fácil de acessar. Configure o caminho em `IMAGE_PATH` dentro do `benchmark.py`.
5.  **Ferramentas de Monitoramento (Opcional):** Você pode ter `watch -n 1 nvidia-smi` (para VRAM) e `htop` (para RAM/CPU) abertos em terminais separados para observação *adicional* do sistema durante a execução do benchmark, embora o script colete as métricas de pico automaticamente.

---

## 3. Metodologia de Execução do Benchmark

A execução dos testes é automatizada através do script `benchmark.py`.

### Como Rodar o Benchmark:

1.  **Certifique-se de que o ambiente virtual está ativo** (ou use `uv run`).
2.  Execute o script `benchmark.py` da seguinte forma:

    *   **Para testar todos os modelos configurados no script que estão disponíveis no Ollama:**
        ```bash
        uv run python benchmark.py
        ```
    *   **Para testar modelos específicos (usando seus "nomes amigáveis" do script, ex: Agent e Nemo):**
        ```bash
        uv run python benchmark.py --models Agent Nemo
        ```

### O que o Script Faz:

*   O script `benchmark.py` primeiro verifica quais modelos estão realmente disponíveis no seu servidor Ollama.
*   Ele então executa uma série de prompts padronizados para cada modelo aplicável (Resposta Curta, Geração de Código, Raciocínio Longo, Visão e Estresse de Contexto).
*   Durante a execução, ele monitora o uso de VRAM e RAM, calcula a velocidade (tokens/s) e registra quaisquer erros.

### Notas Importantes:

*   **Duração:** A execução completa do benchmark pode levar **vários minutos** ou mais, dependendo do número de modelos e da complexidade dos testes.
*   **Contexto de Estresse:** O teste de estresse usa o conteúdo do seu `README.md`. Certifique-se de que ele contém texto suficiente para testar o limite do contexto.

---

## 4. Categorias de Testes Realizadas (Automatizadas)

O script `benchmark.py` automatiza os seguintes tipos de testes, aplicáveis a cada modelo de acordo com seu `type` (`text`, `code`, `vision`):

*   **Teste de Resposta Curta:** Avalia o tempo de resposta inicial e a velocidade base em uma tarefa simples.
*   **Teste de Geração de Código:** Para modelos de código, avalia a capacidade de gerar código e a performance em tarefas lógicas.
*   **Teste de Raciocínio e Resposta Longa:** Testa a coerência em respostas mais extensas e que exigem raciocínio.
*   **Teste de Visão:** Para modelos de visão, avalia a capacidade de descrever uma imagem.
*   **Teste de Estresse de Contexto:** Força o preenchimento do KV Cache para verificar a estabilidade do modelo e o comportamento do "transbordamento" de VRAM para RAM.

Os prompts exatos e a lógica de cada teste são configurados e executados pelo `benchmark.py`.

---

## 5. Relatório de Resultados

Após a execução do `benchmark.py`, o script irá imprimir um **relatório completo em formato Markdown** diretamente no seu terminal.

Este relatório incluirá para cada modelo e teste:

*   **Pico de VRAM** (em MB)
*   **Pico de RAM** (em MB)
*   **Tokens por Segundo** (t/s)
*   **Notas** sobre a execução, incluindo quaisquer erros.

Use este relatório gerado para sua análise crítica e decisão sobre a usabilidade e desempenho de cada modelo no seu hardware.

---

## 6. Histórico de Resultados

### Resultados do Benchmark (Execução em 2025-12-13)

#### Modelo: Nemo

| Teste                  | VRAM (Pico) | RAM (Pico) | Tokens/s | Notas |
| ---------------------- | ----------- | ---------- | -------- | ----- |
| Estresse de Contexto   | 2969 MB     | 13346 MB   | 3.19     | OK    |
| Raciocínio Longo       | 2969 MB     | 13291 MB   | 3.61     | OK    |
| Resposta Curta         | 2969 MB     | 13175 MB   | 3.66     | OK    |