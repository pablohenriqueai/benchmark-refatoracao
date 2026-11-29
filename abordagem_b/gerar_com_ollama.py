import json
import pathlib
import time
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MODELO = "qwen2.5-coder:7b"
URL = "http://localhost:11434/api/generate"
SAIDA = RAIZ / "abordagem_b" / "saida"
LEGADO = RAIZ / "src" / "legado_processador_pedidos.py"

INSTRUCAO = (
    "Responda somente com codigo Python valido. Nao escreva explicacoes. "
    "Nao use cercas de markdown. Inclua dentro do proprio arquivo todas as constantes "
    "que o codigo usar. Nao use eval. Nao use credenciais fixas. "
)


def limpar(texto):
    texto = texto.strip()
    if texto.startswith("```"):
        partes = texto.split("\n", 1)
        texto = partes[1] if len(partes) > 1 else ""
    if texto.rstrip().endswith("```"):
        texto = texto.rstrip()[:-3]
    return texto.strip() + "\n"


def consultar(prompt):
    dados = json.dumps({"model": MODELO, "prompt": prompt, "stream": False}).encode("utf-8")
    req = urllib.request.Request(URL, data=dados, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as resposta:
        return json.loads(resposta.read().decode("utf-8"))["response"]


def validar_sintaxe(codigo):
    try:
        compile(codigo, "gerado", "exec")
        return "sintaxe ok"
    except SyntaxError as erro:
        return f"erro de sintaxe na linha {erro.lineno}: {erro.msg}"


def main():
    legado = LEGADO.read_text(encoding="utf-8")
    SAIDA.mkdir(parents=True, exist_ok=True)
    tarefas = {
        "refatorado_gerado.py": INSTRUCAO + "Tarefa: refatore o codigo a seguir mantendo o comportamento.\n\n" + legado,
        "testes_gerados.py": INSTRUCAO + "Tarefa: gere testes pytest unitarios e de integracao para o codigo a seguir.\n\n" + legado,
    }
    linhas = []
    for nome, prompt in tarefas.items():
        inicio = time.time()
        codigo = limpar(consultar(prompt))
        tempo = time.time() - inicio
        (SAIDA / nome).write_text(codigo, encoding="utf-8")
        linhas.append(f"{nome} | {validar_sintaxe(codigo)} | {tempo:.0f} s")
    relatorio = "\n".join(linhas) + "\n"
    (SAIDA / "relatorio_geracao.txt").write_text(relatorio, encoding="utf-8")
    print(relatorio)


if __name__ == "__main__":
    main()
