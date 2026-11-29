"""Experimento reproduzível: sondagens da busca sequencial e da binária.

Execução: python experimento.py
Somente biblioteca padrão. Não lê nem modifica solicitacoes.csv.
Uma sondagem corresponde a um código de registro examinado.
"""

import argparse
import csv
from datetime import datetime, timezone, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import platform
import random
import sys

from busca_ordenacao import busca_binaria, busca_sequencial

RAIZ = Path(__file__).resolve().parent
TAMANHOS = (100, 1000, 10000)
SEMENTE = 42
PESQUISAS = 100
CATEGORIAS = ("Informática", "Manutenção", "Administrativo")
PRIORIDADES = ("Baixa", "Média", "Alta")
STATUS = ("Pendente", "Em andamento", "Concluído")


def gerar_registros(quantidade):
    """Gera diretamente uma base crescente, com códigos únicos de 1 a n."""
    return [
        {
            "codigo": codigo,
            "data": "2026-11-22",
            "tipo": CATEGORIAS[(codigo - 1) % 3],
            "descricao": f"Solicitação fictícia do experimento {codigo}",
            "prioridade": PRIORIDADES[(codigo - 1) % 3],
            "status": STATUS[(codigo - 1) % 3],
            "valor": Decimal(codigo % 1000).quantize(Decimal("0.01")),
        }
        for codigo in range(1, quantidade + 1)
    ]


def hash_lista(inteiros):
    texto = ",".join(str(numero) for numero in inteiros)
    return hashlib.sha256(texto.encode("ascii")).hexdigest()


def executar_experimento():
    """Mantém documentada a ordem de consumo do gerador aleatório."""
    random.seed(SEMENTE)
    resumo = []
    detalhes = []
    conjuntos = []
    for quantidade in TAMANHOS:
        crescente = gerar_registros(quantidade)
        embaralhada = [registro.copy() for registro in crescente]
        # Para cada tamanho: primeiro shuffle; depois sample.
        random.shuffle(embaralhada)
        alvos = random.sample(range(1, quantidade + 1), PESQUISAS)
        ordem_antes = [registro["codigo"] for registro in embaralhada]
        assert len(set(ordem_antes)) == quantidade
        assert set(ordem_antes) == set(range(1, quantidade + 1))
        assert all(
            crescente[i]["codigo"] < crescente[i + 1]["codigo"]
            for i in range(quantidade - 1)
        )
        assert len(alvos) == PESQUISAS and len(set(alvos)) == PESQUISAS

        total_sequencial = 0
        total_binaria = 0
        for tentativa, codigo in enumerate(alvos, 1):
            pos_seq, comparacoes_seq = busca_sequencial(embaralhada, codigo)
            pos_bin, comparacoes_bin = busca_binaria(crescente, codigo)
            if pos_seq < 0 or embaralhada[pos_seq]["codigo"] != codigo:
                raise RuntimeError("Busca sequencial retornou um resultado incorreto.")
            if pos_bin < 0 or crescente[pos_bin]["codigo"] != codigo:
                raise RuntimeError("Busca binária retornou um resultado incorreto.")
            assert comparacoes_seq == pos_seq + 1
            assert 1 <= comparacoes_bin <= quantidade.bit_length()
            total_sequencial += comparacoes_seq
            total_binaria += comparacoes_bin
            detalhes.append(
                {
                    "registros": quantidade,
                    "pesquisa": tentativa,
                    "codigo_procurado": codigo,
                    "posicao_sequencial": pos_seq,
                    "comparacoes_sequencial": comparacoes_seq,
                    "posicao_binaria": pos_bin,
                    "comparacoes_binaria": comparacoes_bin,
                }
            )

        assert ordem_antes == [registro["codigo"] for registro in embaralhada]
        assert all(registro["codigo"] == i for i, registro in enumerate(crescente, 1))
        resumo.append(
            {
                "registros": quantidade,
                "busca_sequencial": total_sequencial / PESQUISAS,
                "busca_binaria": total_binaria / PESQUISAS,
            }
        )
        conjuntos.append(
            {
                "registros": quantidade,
                "pesquisas_por_algoritmo": PESQUISAS,
                "total_sondagens_sequencial": total_sequencial,
                "total_sondagens_binaria": total_binaria,
                "codigos_embaralhados": ordem_antes,
                "alvos_na_ordem": alvos,
                "sha256_ordem_sequencial": hash_lista(ordem_antes),
                "sha256_alvos": hash_lista(alvos),
            }
        )
    assert len(detalhes) == len(TAMANHOS) * PESQUISAS
    return resumo, detalhes, conjuntos


def escrever_csv(caminho, campos, linhas):
    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)


def numero_br(valor):
    return f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def gerar_analise(resumo):
    linhas = [
        "FASE 4 — EXPERIMENTO DE BUSCAS",
        "",
        "PROTOCOLO EXECUTADO",
        "random.seed(42) chamado uma vez; tamanhos 100, 1.000 e 10.000, nessa ordem.",
        "Em cada tamanho: gerar a base crescente; embaralhar uma cópia com shuffle;",
        "sortear 100 códigos presentes com random.sample, sem reposição;",
        "pesquisar os mesmos alvos, na mesma ordem, nos dois algoritmos.",
        "Uma comparação significa um código examinado (sondagem).",
        "",
        "RESULTADOS REAIS — MÉDIA DE SONDAGENS POR PESQUISA",
        "Registros | Sequencial | Binária",
    ]
    for r in resumo:
        linhas.append(
            f"{r['registros']} | {numero_br(r['busca_sequencial'])} | "
            f"{numero_br(r['busca_binaria'])}"
        )
    linhas.extend(["", "INTERPRETAÇÃO"])
    for r in resumo:
        razao = r["busca_sequencial"] / r["busca_binaria"]
        linhas.append(
            f"Com {r['registros']} registros, a média sequencial foi "
            f"{numero_br(razao)} vezes a média binária."
        )
    fator_seq = resumo[-1]["busca_sequencial"] / resumo[0]["busca_sequencial"]
    fator_bin = resumo[-1]["busca_binaria"] / resumo[0]["busca_binaria"]
    linhas.extend(
        [
            f"Da base de 100 para 10.000 registros, a média sequencial cresceu "
            f"{numero_br(fator_seq)} vezes; a binária, {numero_br(fator_bin)} vezes.",
            "A busca sequencial percorre elementos até localizar o alvo: pior caso O(n).",
            "A binária descarta parte do intervalo a cada sondagem: pior caso O(log n),",
            "desde que a chave já esteja ordenada. Sem essa ordem, descartar uma metade",
            "não garante que ela não contenha o código procurado.",
            "",
            "ORDENAÇÃO E ESCOPO DA MEDIDA",
            "A base binária foi gerada diretamente em ordem crescente.",
            "O custo de ordenar, de copiar e de gerar os dados não entra nas sondagens.",
            "No sistema interativo, Insertion Sort prepara uma cópia a cada busca binária.",
            "Seu pior caso é O(n²), e a cópia também demanda memória O(n).",
            "Assim, menos sondagens não prova menor tempo total de uma consulta do menu.",
            "Reutilizar uma base ordenada entre consultas seria uma melhoria futura.",
            "",
            "LIMITAÇÕES",
            "Somente buscas bem-sucedidas; ausência foi tratada nos testes funcionais.",
            "Na base de 100 registros, todos os códigos foram consultados; nas demais,",
            "somente 100 códigos de cada conjunto. A amostragem é sem reposição.",
            "Usou-se uma semente e uma amostra por tamanho; não há análise inferencial,",
            "intervalos de confiança nem medição de tempo neste experimento.",
            "A reprodução foi verificada na versão de Python registrada nos metadados.",
            "Os números aleatórios de alto nível devem ser conferidos ao trocar a versão.",
            "Dados sintéticos: nenhuma solicitação real ou base manual foi utilizada.",
            "",
            "ARQUIVOS PARA AUDITORIA",
            "resultados_experimento.csv: as três médias por algoritmo.",
            "detalhes_experimento.csv: 300 consultas, cada uma contendo os dois resultados.",
            "metadados_experimento.json: ambiente, semente, totais, alvos, ordem e hashes.",
            "grafico_comparacoes.png e .svg: visualização dos resultados observados.",
            "",
            "Execução e análise produzidas com assistência de IA. O grupo deverá",
            "compreender e revisar o método e declarar o uso efetivo na documentação.",
        ]
    )
    return "\n".join(linhas) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--saida", type=Path, default=RAIZ / "documentacao",
        help="Pasta de saída; por padrão, documentacao ao lado do código."
    )
    args = parser.parse_args(argv)
    pasta = args.saida.resolve()
    pasta.mkdir(parents=True, exist_ok=True)
    resumo, detalhes, conjuntos = executar_experimento()

    linhas_resumo = [
        {
            "registros": r["registros"],
            "busca_sequencial": f"{r['busca_sequencial']:.2f}",
            "busca_binaria": f"{r['busca_binaria']:.2f}",
        }
        for r in resumo
    ]
    escrever_csv(
        pasta / "resultados_experimento.csv",
        ("registros", "busca_sequencial", "busca_binaria"), linhas_resumo
    )
    escrever_csv(
        pasta / "detalhes_experimento.csv",
        ("registros", "pesquisa", "codigo_procurado", "posicao_sequencial",
         "comparacoes_sequencial", "posicao_binaria", "comparacoes_binaria"),
        detalhes,
    )
    metadados = {
        "inicio_registro": datetime.now(timezone(timedelta(hours=-3))).isoformat(),
        "python": sys.version,
        "plataforma": platform.platform(),
        "semente": SEMENTE,
        "tamanhos_na_ordem": list(TAMANHOS),
        "pesquisas_por_tamanho_e_algoritmo": PESQUISAS,
        "total_consultas_pareadas": len(detalhes),
        "total_execucoes_de_busca": len(detalhes) * 2,
        "definicao_comparacao": "Um código de registro examinado, ou sondagem.",
        "alvos": "100 presentes por tamanho, sorteados sem reposição.",
        "ordem_rng": "seed uma vez; para cada tamanho, shuffle e depois sample.",
        "preparacao_binaria": "Base gerada diretamente em ordem crescente.",
        "custo_ordenacao_incluido": False,
        "posicoes_csv": "Índices Python de base zero nas respectivas listas.",
        "sha256_busca_ordenacao": hashlib.sha256(
            (RAIZ / "busca_ordenacao.py").read_bytes()
        ).hexdigest(),
        "sha256_experimento": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "conjuntos": conjuntos,
    }
    (pasta / "metadados_experimento.json").write_text(
        json.dumps(metadados, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    analise = gerar_analise(resumo)
    (pasta / "analise_experimento.txt").write_text(analise, encoding="utf-8")
    print(analise)
    print(f"Resultados salvos em: {pasta}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
