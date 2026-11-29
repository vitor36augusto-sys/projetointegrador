"""Buscas e ordenação manuais para listas de dicionários.

Uma comparação significa um código de registro examinado (sondagem),
e não cada operador relacional executado pelo interpretador.
As buscas binárias exigem ordem crescente pelo campo codigo.
"""

import unicodedata

CAMPOS_ORDENAVEIS = (
    "codigo", "data", "tipo", "descricao", "prioridade", "status", "valor"
)
ORDEM_PRIORIDADE = {"baixa": 0, "media": 1, "alta": 2}
ORDEM_STATUS = {"pendente": 0, "em andamento": 1, "concluido": 2}


def _normalizar(texto):
    decomposto = unicodedata.normalize("NFKD", texto.strip().casefold())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def _chave(registro, campo):
    valor = registro[campo]
    if campo == "prioridade":
        return ORDEM_PRIORIDADE[_normalizar(valor)]
    if campo == "status":
        return ORDEM_STATUS[_normalizar(valor)]
    if campo in ("tipo", "descricao"):
        return _normalizar(valor)
    # Datas devem chegar validadas como AAAA-MM-DD; valores são Decimal.
    return valor


def busca_sequencial(registros, codigo):
    """Retorna (posição de base zero ou -1, quantidade de sondagens)."""
    comparacoes = 0
    for posicao, registro in enumerate(registros):
        comparacoes += 1
        if registro["codigo"] == codigo:
            return posicao, comparacoes
    return -1, comparacoes


def busca_binaria(registros, codigo):
    """Exige registros em ordem crescente por codigo.

    A ordenação é responsabilidade do chamador; verificar a ordem aqui
    acrescentaria uma passagem linear à própria busca.
    """
    inicio = 0
    fim = len(registros) - 1
    comparacoes = 0
    while inicio <= fim:
        meio = (inicio + fim) // 2
        codigo_central = registros[meio]["codigo"]
        comparacoes += 1
        if codigo_central == codigo:
            return meio, comparacoes
        if codigo_central < codigo:
            inicio = meio + 1
        else:
            fim = meio - 1
    return -1, comparacoes


def busca_binaria_recursiva(registros, codigo):
    """Exige ordem crescente por codigo; usa índices, sem copiar fatias."""
    def pesquisar(inicio, fim):
        # Caso base de ausência: o intervalo ficou vazio.
        if inicio > fim:
            return -1, 0
        meio = (inicio + fim) // 2
        codigo_central = registros[meio]["codigo"]
        if codigo_central == codigo:
            return meio, 1
        if codigo_central < codigo:
            posicao, comparacoes = pesquisar(meio + 1, fim)
        else:
            posicao, comparacoes = pesquisar(inicio, meio - 1)
        return posicao, comparacoes + 1

    return pesquisar(0, len(registros) - 1)


def insertion_sort(registros, campo="codigo", decrescente=False):
    """Devolve cópia ordenada, incluindo cópia de cada dicionário plano.

    Usa comparações estritas para manter a ordem relativa dos empates.
    A entrada não é modificada, inclusive na ordem decrescente.
    """
    if campo not in CAMPOS_ORDENAVEIS:
        raise ValueError(f"Campo de ordenação inválido: {campo!r}.")
    resultado = [registro.copy() for registro in registros]
    chaves = [_chave(registro, campo) for registro in resultado]
    for indice in range(1, len(resultado)):
        atual = resultado[indice]
        chave_atual = chaves[indice]
        anterior = indice - 1
        while anterior >= 0:
            deslocar = (
                chaves[anterior] < chave_atual
                if decrescente
                else chaves[anterior] > chave_atual
            )
            if not deslocar:
                break
            resultado[anterior + 1] = resultado[anterior]
            chaves[anterior + 1] = chaves[anterior]
            anterior -= 1
        resultado[anterior + 1] = atual
        chaves[anterior + 1] = chave_atual
    return resultado
