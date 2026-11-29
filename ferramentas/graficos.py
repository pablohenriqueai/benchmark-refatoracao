import csv
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = RAIZ / "metrics" / "dados.csv"
IMAGENS = RAIZ / "imagens"

CARVAO = "#201F1B"
PAPEL = "#F4F0E6"
AREIA = "#E8DFCD"
SALVIA = "#9AAE92"
OLIVA = "#5E6B3E"
TERRACOTA = "#C0694A"
CINZA = "#7A776F"

CORES = {"legado": AREIA, "abordagem_a": SALVIA, "abordagem_b": TERRACOTA}
ROTULOS = {"legado": "Legado", "abordagem_a": "Abordagem A", "abordagem_b": "Abordagem B"}


def numero(texto):
    texto = (texto or "").strip().replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def grafico(linha):
    series = [(chave, numero(linha[chave])) for chave in CORES]
    series = [(chave, valor) for chave, valor in series if valor is not None]
    if not series:
        return None
    fig, eixo = plt.subplots(figsize=(6.4, 4.0), facecolor=PAPEL)
    eixo.set_facecolor(PAPEL)
    nomes = [ROTULOS[c] for c, _ in series]
    valores = [v for _, v in series]
    barras = eixo.bar(nomes, valores, color=[CORES[c] for c, _ in series], edgecolor=OLIVA, linewidth=0.8)
    for barra, valor in zip(barras, valores):
        eixo.text(barra.get_x() + barra.get_width() / 2, barra.get_height(),
                  f"{valor:g}", ha="center", va="bottom", color=CARVAO, fontsize=10)
    eixo.set_title(linha["titulo"], color=CARVAO, fontsize=13, loc="left", pad=14)
    eixo.set_ylabel(linha["unidade"], color=CINZA)
    eixo.tick_params(colors=CARVAO)
    for lado in ("top", "right"):
        eixo.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        eixo.spines[lado].set_color(CINZA)
    eixo.grid(axis="y", color=AREIA, linewidth=0.8)
    eixo.set_axisbelow(True)
    fig.text(0.01, 0.01, "Universo Pablo Henrique · Benchmark de Refatoracao", color=CINZA, fontsize=7)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    destino = IMAGENS / f"{linha['metrica']}.png"
    fig.savefig(destino, dpi=200, facecolor=PAPEL)
    plt.close(fig)
    return destino


def main():
    IMAGENS.mkdir(exist_ok=True)
    with DADOS.open(encoding="utf-8") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    gerados = [g for g in (grafico(linha) for linha in linhas) if g]
    for caminho in gerados:
        print("gerado:", caminho)
    if not gerados:
        print("nenhum dado numerico em metrics/dados.csv")


if __name__ == "__main__":
    main()
