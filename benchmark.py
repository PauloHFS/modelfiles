import os
import subprocess
import json
import time
import threading
import base64
import requests
import psutil

# --- CONFIGURAÇÃO ---

# Lista de todos os benchmarks possíveis. O script irá autodetectar quais deles existem no Ollama.
MODELS_TO_TEST = [
    {"name": "Agent", "model": "hermes3-custom", "type": "code"},
    {"name": "CoderHeavy", "model": "qwen-coder-heavy-custom", "type": "code"},
    {"name": "CoderLight", "model": "qwen-coder-light-custom", "type": "code"},
    {"name": "CommandR", "model": "command-r-custom", "type": "code"},
    {"name": "Nemo", "model": "mistral-nemo-custom", "type": "text"},
    {"name": "Reasoning", "model": "deepseek-r1-custom", "type": "text"},
    {"name": "VisionDetail", "model": "vision-detail-custom", "type": "vision"},
    {"name": "VisionGeneral", "model": "vision-general-custom", "type": "vision"},
    {"name": "VisionFast", "model": "vision-fast-custom", "type": "vision"},
    {"name": "Uncensored", "model": "dolphin-llama3-custom", "type": "text"},
]

IMAGE_PATH = os.path.expanduser("~/Pictures/test.jpg")
OLLAMA_API_BASE_URL = "http://localhost:11434/api"

# --- PROMPTS PADRONIZADOS ---

try:
    with open("README.md", "r", encoding="utf-8") as f:
        README_CONTENT = f.read()
except FileNotFoundError:
    print("AVISO: README.md não encontrado. O teste de estresse será mais simples.")
    README_CONTENT = "Explique a teoria da relatividade em 500 palavras."

TEST_PROMPTS = {
    "short_text": "Olá! Qual é a capital do Brasil e o que você sabe sobre a sua arquitetura?",
    "code_gen": "Escreva uma função em Python que use a biblioteca pandas para ler um arquivo CSV chamado 'dados.csv' e retorne as 5 primeiras linhas do DataFrame. Adicione comentários explicando cada passo.",
    "long_text": "Explique o conceito de 'transferência de aprendizado' (transfer learning) em machine learning como se eu fosse um leigo no assunto. Use uma analogia com aprender a cozinhar.",
    "vision": "Descreva esta imagem em detalhes, listando os objetos principais e o cenário.",
    "stress_test": f"""{README_CONTENT}\n\nBaseado no texto que colei, qual é a principal diferença de configuração entre o Modelfile-CoderHeavy e o Modelfile-CoderLight?""",
}

# --- CLASSES E FUNÇÕES DE APOIO ---

class ResourceMonitor(threading.Thread):
    # (O conteúdo desta classe permanece o mesmo)
    def __init__(self):
        super().__init__()
        self.daemon = True
        self._stop_event = threading.Event()
        self.peak_vram = 0
        self.peak_ram = 0
    def _get_gpu_mem_usage(self):
        try:
            result = subprocess.run(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'], capture_output=True, text=True, check=True)
            return int(result.stdout.strip())
        except (FileNotFoundError, subprocess.CalledProcessError, ValueError): return 0
    def _get_ram_usage(self):
        return psutil.virtual_memory().used / (1024 * 1024)
    def run(self):
        self.peak_vram = self._get_gpu_mem_usage(); self.peak_ram = self._get_ram_usage()
        while not self._stop_event.is_set():
            self.peak_vram = max(self.peak_vram, self._get_gpu_mem_usage())
            self.peak_ram = max(self.peak_ram, self._get_ram_usage())
            time.sleep(0.2)
    def stop(self): self._stop_event.set()

def get_available_ollama_models():
    # (O conteúdo desta função permanece o mesmo)
    try:
        response = requests.get(f"{OLLAMA_API_BASE_URL}/tags"); response.raise_for_status()
        data = response.json()
        return {model['name'].split(':')[0] for model in data.get('models', [])}
    except requests.exceptions.RequestException as e:
        print(f"\nERRO CRÍTICO: Não foi possível conectar ao servidor Ollama. (Detalhes: {e})"); return None

def encode_image(filepath):
    # (O conteúdo desta função permanece o mesmo)
    if not os.path.exists(filepath):
        print(f"AVISO: Imagem de teste não encontrada em {filepath}. Testes de visão serão pulados."); return None
    with open(filepath, "rb") as image_file: return base64.b64encode(image_file.read()).decode('utf-8')

def run_benchmark(model, prompt, image_base64=None):
    # (O conteúdo desta função permanece o mesmo)
    payload = {"model": model, "prompt": prompt, "stream": False}
    if image_base64: payload["images"] = [image_base64]
    monitor = ResourceMonitor(); monitor.start()
    error_message, response_data = None, {}
    try:
        response = requests.post(f"{OLLAMA_API_BASE_URL}/generate", json=payload, timeout=1200); response.raise_for_status()
        response_data = response.json()
    except requests.exceptions.RequestException as e: error_message = f"Erro de API: {e}"
    finally: monitor.stop(); monitor.join()
    if error_message: return {"error": str(error_message)[:120]+"...", "peak_vram": monitor.peak_vram, "peak_ram": monitor.peak_ram}
    eval_count = response_data.get('eval_count', 0); eval_duration = response_data.get('eval_duration', 1) or 1
    tokens_per_sec = (eval_count / (eval_duration / 1_000_000_000)) if eval_duration > 0 else 0
    return {"peak_vram": monitor.peak_vram, "peak_ram": monitor.peak_ram, "tokens_per_sec": round(tokens_per_sec, 2), "error": None}

def prompt_for_model_selection(testable_models):

    """Apresenta um menu interativo para o usuário selecionar os modelos a serem testados."""

    print("\n--- Seleção de Modelos para Benchmark ---")

    for i, config in enumerate(testable_models):

        print(f"  [{i+1}] {config['name']} ({config['model']})")

    print("  [all] Testar todos os modelos acima")



    while True:

        choice_str = input("\n> Selecione os modelos (ex: 1,3,4 ou 'all') ou pressione Enter para sair: ")

        if not choice_str:

            return []  # Sair se o usuário pressionar Enter

        if choice_str.lower().strip() == 'all':

            return testable_models



        try:

            # Usa um set para desduplicar automaticamente (ex: "1,1")

            chosen_indices = {int(i.strip()) - 1 for i in choice_str.split(',')}

        except ValueError:

            print("ERRO: Entrada inválida. Por favor, use números, vírgulas ou a palavra 'all'.")

            continue  # Volta para o início do loop



        selected_models = []

        invalid_numbers = []



        for i in sorted(list(chosen_indices)):  # Ordena para manter a consistência

            if 0 <= i < len(testable_models):

                selected_models.append(testable_models[i])

            else:

                invalid_numbers.append(i + 1)

        

        if invalid_numbers:

            print(f"ERRO: Número(s) inválido(s): {', '.join(map(str, invalid_numbers))}. Tente novamente.")

            continue  # Volta para o início do loop



        # Se chegou até aqui, a seleção é válida

        return selected_models

# --- FUNÇÃO PRINCIPAL ---

def main():
    print("Verificando modelos disponíveis no Ollama...")
    available_on_ollama = get_available_ollama_models()
    if available_on_ollama is None: return 

    print(f"Modelos encontrados no Ollama: {', '.join(available_on_ollama) or 'Nenhum'}\n")
    
    # Filtra a lista final apenas com modelos que existem no Ollama
    final_models_to_run = []
    for config in MODELS_TO_TEST:
        if config['model'] in available_on_ollama:
            final_models_to_run.append(config)
        else:
            print(f"AVISO: Modelo '{config['name']}' (requer '{config['model']}') está configurado mas não foi encontrado no Ollama. Pulando.")
            
    if not final_models_to_run:
        print("\nNenhum modelo configurado para teste foi encontrado no Ollama. Verifique seu `ollama list`.")
        return

    # Apresenta o menu interativo para o usuário
    models_to_benchmark = prompt_for_model_selection(final_models_to_run)
    
    if not models_to_benchmark:
        print("Nenhum modelo selecionado. Encerrando.")
        return

    # Inicia os testes com os modelos selecionados
    results = []
    image_b64 = encode_image(IMAGE_PATH)
    print(f"\n--- Iniciando benchmarks para {len(models_to_benchmark)} modelo(s) ---")

    for model_info in models_to_benchmark:
        # (O resto da lógica de loop e relatório permanece o mesmo)
        model_name = model_info["model"]; friendly_name = model_info["name"]; model_type = model_info["type"]
        print(f"\n--- Testando modelo: {friendly_name} ({model_name}) ---")
        tests_to_run = {"Resposta Curta": TEST_PROMPTS["short_text"], "Estresse de Contexto": TEST_PROMPTS["stress_test"]}
        if model_type == 'code': tests_to_run.update({"Geração de Código": TEST_PROMPTS["code_gen"], "Raciocínio Longo": TEST_PROMPTS["long_text"]})
        elif model_type == 'text': tests_to_run["Raciocínio Longo"] = TEST_PROMPTS["long_text"]
        elif model_type == 'vision' and image_b64: tests_to_run["Visão"] = TEST_PROMPTS["vision"]
        for test_name, prompt in tests_to_run.items():
            print(f"  Executando teste: '{test_name}'...")
            result = run_benchmark(model_name, prompt, image_b64 if test_name == "Visão" else None)
            result.update({"model_name": friendly_name, "test_name": test_name}); results.append(result)
            if result['error']: print(f"  ERRO: {result['error']}")
            else: print(f"  Concluído: {result['tokens_per_sec']} t/s, Pico VRAM: {result['peak_vram']}MB, Pico RAM: {int(result['peak_ram'])}MB")

    print("\n--- Relatório Final de Benchmark ---")
    grouped_results = {name['name']: [] for name in models_to_benchmark}
    for res in results:
        if res["model_name"] in grouped_results: grouped_results[res["model_name"]].append(res)
    for model_name, model_results in grouped_results.items():
        if not model_results: continue
        print(f"\n### Modelo: {model_name}\n")
        print("| Teste                  | VRAM (Pico) | RAM (Pico) | Tokens/s | Notas                                     |")
        print("| ---------------------- | ----------- | ---------- | -------- | ----------------------------------------- |")
        for result in sorted(model_results, key=lambda x: x['test_name']):
            test_name, error = result['test_name'], result['error']
            vram = ram = tps = "-"; notes = error if error else "OK"
            if not error: vram = f"{result['peak_vram']} MB"; ram = f"{int(result['peak_ram'])} MB"; tps = result['tokens_per_sec']
            print(f"| {test_name:<22} | {vram:<11} | {ram:<10} | {tps:<8} | {notes:<41} |")

if __name__ == "__main__":
    main()