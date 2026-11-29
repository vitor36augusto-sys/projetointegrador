"""Gera o gráfico da Fase 4 a partir dos resultados reais em CSV.

Uso: python grafico_experimento.py
Dependência opcional de apresentação: Matplotlib.
Sistema e experimento.py continuam usando somente a biblioteca padrão.
"""
import argparse
import csv
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def numero_br(valor):
    return f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, default=RAIZ / "documentacao/resultados_experimento.csv")
    parser.add_argument("--saida", type=Path, default=RAIZ / "documentacao")
    args = parser.parse_args(argv)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.ticker import FuncFormatter, MaxNLocator
    except ImportError:
        parser.exit(1, "Matplotlib não está disponível neste Python. Os gráficos prontos acompanham o projeto.\n")
    with args.dados.open(encoding="utf-8-sig", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo, delimiter=";"))
    n = [int(r["registros"]) for r in linhas]
    sequencial = [float(r["busca_sequencial"]) for r in linhas]
    binaria = [float(r["busca_binaria"]) for r in linhas]
    if n != [100, 1000, 10000]:
        raise ValueError("O CSV deve conter os três tamanhos definidos no protocolo.")
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11,
        "axes.titlesize": 12, "axes.labelsize": 11,
        "svg.fonttype": "none",
    })
    fig, (ax, zoom) = plt.subplots(
        1, 2, figsize=(12, 5.3), gridspec_kw={"width_ratios": [3.2, 1.25]}
    )
    fig.subplots_adjust(left=.075, right=.98, bottom=.22, top=.78, wspace=.32)
    fig.suptitle("Comparação das buscas sequencial e binária", x=.075, ha="left",
                 y=.965, fontsize=16, fontweight="bold", color="#1E293B")
    fig.text(.075, .89, "Média de sondagens por pesquisa. 100 alvos presentes por tamanho",
             color="#475569", fontsize=11)
    x = list(range(len(n)))
    largura = .34
    b1 = ax.bar([i-largura/2 for i in x], sequencial, largura,
                color="#1D4ED8", label="Sequencial")
    b2 = ax.bar([i+largura/2 for i in x], binaria, largura,
                color="#B45309", label="Binária")
    for barras in (b1, b2):
        for barra in barras:
            ax.annotate(numero_br(barra.get_height()),
                        (barra.get_x()+barra.get_width()/2, barra.get_height()),
                        xytext=(0, 5), textcoords="offset points",
                        ha="center", va="bottom", fontsize=9)
    etiquetas = [f"{v:,}".replace(",", ".") for v in n]
    ax.set_xticks(x, etiquetas)
    ax.set_xlabel("Quantidade de registros", labelpad=10)
    ax.set_ylabel("Média de comparações (códigos examinados)", labelpad=9)
    ax.set_ylim(0, max(sequencial)*1.22)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", ".")))
    ax.legend(loc="upper left", frameon=False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#E2E8F0", linewidth=.8)
    z = zoom.bar(x, binaria, width=.6, color="#B45309")
    zoom.set_title("Ampliação: busca binária", loc="left", fontsize=11, pad=14)
    zoom.set_xticks(x, etiquetas)
    zoom.set_xlabel("Quantidade de registros", labelpad=10)
    zoom.set_ylabel("Média de comparações")
    zoom.set_ylim(0, math.ceil(max(binaria)*1.25))
    zoom.yaxis.set_major_locator(MaxNLocator(integer=True))
    zoom.set_axisbelow(True)
    zoom.grid(axis="y", color="#E2E8F0", linewidth=.8)
    for barra in z:
        zoom.annotate(numero_br(barra.get_height()),
                      (barra.get_x()+barra.get_width()/2, barra.get_height()),
                      xytext=(0, 5), textcoords="offset points",
                      ha="center", fontsize=9)
    for eixo in (ax, zoom):
        eixo.spines["top"].set_visible(False)
        eixo.spines["right"].set_visible(False)
        eixo.spines["left"].set_color("#CBD5E1")
        eixo.spines["bottom"].set_color("#CBD5E1")
    fig.text(.075, .095, "Semente 42. Mesmos alvos nas duas buscas; amostragem sem reposição.",
             fontsize=9, color="#475569")
    fig.text(.075, .05, "Fonte: execução do experimento do projeto. Ordenação e tempo total não foram medidos.",
             fontsize=9, color="#475569")
    args.saida.mkdir(parents=True, exist_ok=True)
    for extensao in ("png", "svg"):
        caminho = args.saida / ("grafico_comparacoes."+extensao)
        fig.savefig(caminho, dpi=200, facecolor="white")
        print(caminho)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
