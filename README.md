# Modelfiles

Repositório de configurações de inferência (Modelfiles) para Ollama, otimizadas para extração máxima de performance em hardware híbrido limitado.

**Hardware Alvo (Reference Spec):**
- **CPU:** Intel Core i7 (6 Physical Cores)
- **RAM:** 40GB DDR4
- **GPU:** NVIDIA GTX 1650 (4GB VRAM)

---

## 🚀 Instalação e Uso

Para compilar um modelo customizado:

```bash
ollama create <nome-do-modelo> -f <arquivo-modelfile>
# Exemplo: ollama create deepseek-r1-custom -f Modelfile-Reasoning
````

Execução:

```bash
ollama run <nome-do-modelo>
```

-----

## 📊 LLM Inventory (Text Generation)

| Class | File | Base Model | Strategy (Flags) | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Heavy** | `Modelfile-Reasoning` | `deepseek-r1:32b` | **RAM-Heavy** (`num_gpu 9`) | Raciocínio profundo, Chain-of-Thought. |
| **Heavy** | `Modelfile-CommandR` | `command-r:35b` | **RAM-Dominant** (`num_gpu 4`) | Agentes complexos, RAG, tool-use. |
| **Heavy** | `Modelfile-CoderHeavy` | `qwen2.5-coder:32b`| **RAM-Heavy** (`num_gpu 9`) | Refatoração de arquitetura, contextos longos. |
| **Balanced**| `Modelfile-Nemo` | `mistral-nemo:12b` | **Hybrid** (`num_gpu 16`) | Generalist, Daily Driver, Coding/Chat mix. |
| **Balanced**| `Modelfile-Agent` | `hermes3:8b` | **GPU-Focus** (`num_gpu 20`) | Function calling rápido, JSON mode. |
| **Uncensored**| `Modelfile-Uncensored`| `dolphin-llama3:8b` | **CPU-Heavy** (`num_gpu 1`) | Escrita criativa sem filtros de segurança. |
| **Light** | `Modelfile-CoderLight`| `qwen2.5-coder:3b` | **GPU-Total** (`num_gpu 99`) | Autocomplete, Latência \<50ms. |

-----

## 👁️ Vision Inventory (Multimodal)

Otimizados para gerenciar o overhead de VRAM do processamento de imagem (`clip`).

| Class | File | Base Model | Strategy (Flags) | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Detail** | `Modelfile-VisionDetail` | `qwen2.5-vl` | **VRAM-Safe** (`num_ctx 16384`) | OCR, Documentos, Gráficos, 4K inputs. |
| **General** | `Modelfile-VisionGeneral`| `llama3.2-vision`| **VRAM-Safe** (`num_ctx 8192`) | Descrição de cenas, Instruct-vision padrão. (Não consegui iniciar) |
| **Fast** | `Modelfile-VisionFast` | `minicpm-v` | **GPU-Focus** (High Offload) | Webcam stream, Edge detection, OCR rápido. |

---

## ⚙️ Detalhes e Configurações Completas

A seção abaixo detalha as configurações de cada `Modelfile`, incluindo seus parâmetros principais, `SYSTEM` prompts (se aplicável) e comentários relevantes sobre a estratégia de otimização.

### Modelos de Linguagem (Text Generation)

#### `Modelfile-Reasoning`
- **Comando Sugerido:** `ollama create deepseek-r1-custom -f Modelfile-Reasoning`
- **Parâmetros Principais:**
  - `FROM deepseek-r1:32b`
  - `PARAMETER num_thread 6`
  - `PARAMETER num_gpu 9`
  - `PARAMETER num_ctx 16384`
  - `PARAMETER temperature 0.6`
- **Comentários Relevantes:**
  - `num_gpu 9`: Aloca ~9 camadas na GPU para aceleração da inferência, o restante na RAM de 40GB.
  - `num_ctx 16384`: Contexto alto, vital para "Cadeia de Pensamento" (CoT) em raciocínio complexo.

#### `Modelfile-CommandR`
- **Comando Sugerido:** `ollama create command-r-custom -f Modelfile-CommandR`
- **Parâmetros Principais:**
  - `FROM command-r`
  - `PARAMETER num_thread 6`
  - `PARAMETER num_gpu 4`
  - `PARAMETER num_ctx 16384`
  - `PARAMETER repeat_penalty 1.12`
- **Comentários Relevantes:**
  - `num_gpu 4`: Configuração ultra-conservadora para o Command R (35B), prioriza RAM e evita VRAM OOM.
  - `num_ctx 16384`: Apesar do Command R suportar 128k, limitado para não sobrecarregar a RAM apenas com o cache KV.

#### `Modelfile-CoderHeavy`
- **Comando Sugerido:** `ollama create qwen-coder-heavy-custom -f Modelfile-CoderHeavy`
- **Parâmetros Principais:**
  - `FROM qwen2.5-coder:32b`
  - `PARAMETER num_thread 6`
  - `PARAMETER num_gpu 9`
  - `PARAMETER num_ctx 16384`
  - `PARAMETER repeat_penalty 1.1`
- **Comentários Relevantes:**
  - `num_gpu 9`: Otimizado para alocar 9 camadas na GTX 1650, equilibrando RAM e VRAM para o modelo de 32B.
  - `num_ctx 16384`: Contexto ideal para grandes bases de código sem exaurir a RAM.

#### `Modelfile-Nemo`
- **Comando Sugerido:** `ollama create mistral-nemo-custom -f Modelfile-Nemo`
- **Parâmetros Principais:**
  - `FROM mistral-nemo`
  - `PARAMETER num_thread 6`
  - `PARAMETER num_gpu 16`
  - `PARAMETER num_ctx 8192`
  - `PARAMETER temperature 0.7`
- **Comentários Relevantes:**
  - `num_gpu 16`: Descarrega ~16 camadas do modelo de 12B na GPU, buscando um equilíbrio balanceado entre velocidade e uso de RAM.

#### `Modelfile-Agent`
- **Comando Sugerido:** `ollama create hermes3-custom -f Modelfile-Agent`
- **Parâmetros Principais:**
  - `FROM hermes3`
  - `PARAMETER num_thread 6`
  - `PARAMETER num_gpu 20`
  - `PARAMETER num_ctx 8192`
  - `PARAMETER stop "<|im_end|>"`
  - `PARAMETER stop "<|endoftext|>"`
- **Comentários Relevantes:**
  - `num_gpu 20`: Configuração agressiva na GPU (20 camadas) para o modelo de 8B, priorizando baixa latência para tarefas de agente.
  - `PARAMETER stop`: Stop words cruciais para evitar "alucinações" do agente após o fim da ferramenta.

#### `Modelfile-Uncensored`
- **Comando Sugerido:** `ollama create dolphin-llama3-custom -f Modelfile-Uncensored`
- **Parâmetros Principais:**
  - `FROM dolphin-llama3`
  - `PARAMETER num_thread 6`
  - `PARAMETER num_gpu 1`
  - `PARAMETER num_ctx 8192`
  - `PARAMETER repeat_penalty 1.15`
  - `PARAMETER temperature 0.8`
- **Comentários Relevantes:**
  - `num_gpu 1`: Estratégia CPU-Heavy, roda o modelo de 8B quase inteiramente na RAM, deixando a VRAM livre para outras tarefas.

#### `Modelfile-CoderLight`
- **Comando Sugerido:** `ollama create qwen-coder-light-custom -f Modelfile-CoderLight`
- **Parâmetros Principais:**
  - `FROM qwen2.5-coder:3b`
  - `PARAMETER num_thread 6`
  - `PARAMETER num_gpu 99`
  - `PARAMETER num_ctx 8192`
  - `PARAMETER temperature 0.2`
  - `PARAMETER top_k 20`
- **Comentários Relevantes:**
  - `num_gpu 99`: Força todas as camadas do modelo de 3B para a GPU, garantindo latência ultrabaixa para autocompletar.

### Modelos Multimodais (Vision)

#### `Modelfile-VisionDetail`
- **Comando Sugerido:** `ollama create vision-detail-custom -f Modelfile-VisionDetail`
- **Parâmetros Principais:**
  - `FROM qwen2.5-vl`
  - `PARAMETER num_gpu 15`
  - `PARAMETER num_ctx 16384`
  - `PARAMETER num_thread 6`
  - `PARAMETER repetition_penalty 1.1`
- **SYSTEM Prompt:**
  ```
  Você é um especialista em análise visual detalhada.
  Sua tarefa é descrever imagens com alta precisão, focando em composição, iluminação e elementos chave.
  Ao encontrar texto (OCR), extraia-o mantendo a formatação sempre que possível (tabelas, listas).
  Você é capaz de contar objetos e ler textos pequenos com exatidão.
  ```
- **Comentários Relevantes:**
  - `num_gpu 15`: Configuração conservadora na GPU para preservar VRAM devido ao alto consumo do contexto visual (4K inputs).
  - `num_ctx 16384`: Contexto expandido, crucial para lidar com imagens de alta resolução e documentos longos.

#### `Modelfile-VisionGeneral`
- **Comando Sugerido:** `ollama create vision-general-custom -f Modelfile-VisionGeneral`
- **Parâmetros Principais:**
  - `FROM llama3.2-vision`
  - `PARAMETER num_gpu 8`
  - `PARAMETER num_ctx 8192`
  - `PARAMETER num_thread 6`
  - `PARAMETER temperature 0.7`
- **SYSTEM Prompt:**
  ```
  Você é um assistente visual inteligente e versátil.
  Ao analisar imagens, descreva em detalhes os objetos, textos, cores e o contexto geral.
  Se houver texto (OCR), transcreva-o de forma precisa no final da sua análise.
  ```
- **Comentários Relevantes:**
  - `num_gpu 8`: Aloca poucas camadas na GPU para deixar espaço vital para o processamento da imagem, otimizando o uso híbrido.
  - `num_ctx 8192`: Contexto ampliado para acomodar tanto a imagem quanto a conversação, já que imagens consomem muitos tokens.

#### `Modelfile-VisionFast`
- **Comando Sugerido:** `ollama create vision-fast-custom -f Modelfile-VisionFast`
- **Parâmetros Principais:**
  - `FROM minicpm-v`
  - `PARAMETER num_gpu 20`
  - `PARAMETER num_ctx 8192`
  - `PARAMETER num_thread 6`
  - `PARAMETER temperature 0.4`
- **SYSTEM Prompt:**
  ```
  Você é um assistente de visão computacional rápido e direto.
  Seu objetivo é responder de forma concisa e objetiva sobre o conteúdo da imagem.
  Se a imagem estiver com baixa qualidade, ilegível ou borrada, informe o usuário antes de tentar a análise.
  ```
- **Comentários Relevantes:**
  - `num_gpu 20`: Configuração agressiva na GPU, aproveitando a otimização do MiniCPM-V para máxima velocidade.
  - `num_ctx 8192`: Contexto eficiente, o MiniCPM comprime bem a informação visual.
  ```
