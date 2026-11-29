"""Sistema de Controle de Solicitações de Atendimento — UNISA.

Execução: python sistema.py
Somente biblioteca padrão; dados de exemplo inteiramente fictícios.
"""

import argparse
import csv
import os
import re
import tempfile
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from pathlib import Path

from busca_ordenacao import (
    CAMPOS_ORDENAVEIS,
    busca_binaria,
    busca_binaria_recursiva,
    busca_sequencial,
    insertion_sort,
)

CAMPOS = ("codigo", "data", "tipo", "descricao", "prioridade", "status", "valor")
CATEGORIAS = ("Informática", "Manutenção", "Administrativo")
PRIORIDADES = ("Baixa", "Média", "Alta")
STATUS = ("Pendente", "Em andamento", "Concluído")
ARQUIVO_PADRAO = Path(__file__).resolve().with_name("solicitacoes.csv")
CENTAVO = Decimal("0.01")


def inteiro_positivo(valor):
    """Converte uma entrada para inteiro positivo, rejeitando frações."""
    texto = str(valor).strip()
    if not re.fullmatch(r"[0-9]+", texto) or int(texto) <= 0:
        raise ValueError("O código deve ser um número inteiro maior que zero.")
    return int(texto)


def validar_valor(valor):
    """Aceita ponto ou vírgula decimal, sem separador de milhar."""
    texto = str(valor).strip()
    if not re.fullmatch(r"[0-9]+(?:[.,][0-9]{1,2})?", texto):
        raise ValueError(
            "Valor inválido. Use um número não negativo, com até duas "
            "casas decimais e sem separador de milhar; exemplo: 25,50."
        )
    try:
        numero = Decimal(texto.replace(",", "."))
        with localcontext() as contexto:
            contexto.prec = max(28, len(numero.as_tuple().digits) + 2)
            return numero.quantize(CENTAVO)
    except InvalidOperation as erro:
        raise ValueError("Não foi possível representar esse valor.") from erro


def validar_opcao(valor, opcoes, nome):
    texto = str(valor).strip().casefold()
    for opcao in opcoes:
        if texto == opcao.casefold():
            return opcao
    raise ValueError(f"{nome} inválido. Opções: {', '.join(opcoes)}.")


def normalizar_registro(dados):
    """Retorna um novo dicionário validado; não modifica a entrada."""
    if set(dados) != set(CAMPOS):
        raise ValueError("O registro deve conter exatamente os sete campos previstos.")
    codigo = inteiro_positivo(dados["codigo"])
    texto_data = str(dados["data"]).strip()
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", texto_data):
        raise ValueError("A data armazenada deve usar AAAA-MM-DD.")
    try:
        data = date.fromisoformat(texto_data).isoformat()
    except ValueError as erro:
        raise ValueError("Data inexistente no calendário.") from erro
    if not isinstance(dados["descricao"], str):
        raise ValueError("A descrição deve ser um texto.")
    descricao = dados["descricao"].strip()
    if not descricao:
        raise ValueError("A descrição é obrigatória.")
    if any(ord(caractere) < 32 for caractere in descricao):
        raise ValueError("A descrição deve ocupar uma linha, sem caracteres de controle.")
    return {
        "codigo": codigo,
        "data": data,
        "tipo": validar_opcao(dados["tipo"], CATEGORIAS, "Categoria"),
        "descricao": descricao,
        "prioridade": validar_opcao(dados["prioridade"], PRIORIDADES, "Prioridade"),
        "status": validar_opcao(dados["status"], STATUS, "Status"),
        "valor": validar_valor(dados["valor"]),
    }


def validar_conjunto(registros):
    """Valida a lista inteira e impede códigos repetidos."""
    validos = []
    codigos = set()
    for registro in registros:
        normalizado = normalizar_registro(registro)
        codigo = normalizado["codigo"]
        if codigo in codigos:
            raise ValueError(f"Código duplicado: {codigo}.")
        codigos.add(codigo)
        validos.append(normalizado)
    return validos


def carregar_csv(caminho=ARQUIVO_PADRAO, permitir_ausente=True):
    """Lê tudo antes de devolver a nova lista. Um CSV inválido gera erro."""
    caminho = Path(caminho)
    try:
        arquivo = caminho.open("r", encoding="utf-8-sig", newline="")
    except FileNotFoundError:
        if permitir_ausente:
            return []
        raise
    registros = []
    codigos = set()
    with arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";", strict=True)
        if leitor.fieldnames != list(CAMPOS):
            raise ValueError("Cabeçalho CSV inválido. Confira os campos e o separador ';'.")
        for linha in leitor:
            try:
                if None in linha or any(valor is None for valor in linha.values()):
                    raise ValueError("Quantidade de campos diferente do cabeçalho.")
                registro = normalizar_registro(linha)
                if registro["codigo"] in codigos:
                    raise ValueError(f"Código duplicado: {registro['codigo']}.")
            except ValueError as erro:
                raise ValueError(f"CSV, linha {leitor.line_num}: {erro}") from erro
            codigos.add(registro["codigo"])
            registros.append(registro)
    return registros


def salvar_csv(registros, caminho=ARQUIVO_PADRAO):
    """Grava temporário no mesmo diretório e só então substitui o CSV."""
    validos = validar_conjunto(registros)
    caminho = Path(caminho)
    temporario = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", newline="", dir=caminho.parent,
            prefix=".solicitacoes_", suffix=".tmp", delete=False
        ) as arquivo:
            temporario = Path(arquivo.name)
            escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS, delimiter=";")
            escritor.writeheader()
            for registro in validos:
                linha = registro.copy()
                linha["valor"] = format(registro["valor"], ".2f")
                escritor.writerow(linha)
            arquivo.flush()
            os.fsync(arquivo.fileno())
        os.replace(temporario, caminho)
    finally:
        if temporario is not None and temporario.exists():
            temporario.unlink()


def adicionar_solicitacao(registros, dados, caminho=ARQUIVO_PADRAO):
    """Persiste primeiro; só confirma em memória após uma gravação bem-sucedida."""
    novo = normalizar_registro(dados)
    posicao, _ = busca_sequencial(registros, novo["codigo"])
    if posicao != -1:
        raise ValueError(f"O código {novo['codigo']} já está cadastrado.")
    candidatos = registros + [novo]
    salvar_csv(candidatos, caminho)
    registros[:] = candidatos
    return novo.copy()


def alterar_status(registros, codigo, novo_status, caminho=ARQUIVO_PADRAO):
    codigo = inteiro_positivo(codigo)
    status = validar_opcao(novo_status, STATUS, "Status")
    posicao, _ = busca_sequencial(registros, codigo)
    if posicao == -1:
        raise ValueError("Solicitação não encontrada.")
    candidatos = [registro.copy() for registro in registros]
    candidatos[posicao]["status"] = status
    salvar_csv(candidatos, caminho)
    registros[:] = candidatos


def somar_valores(primeiro, segundo):
    """Mantém centavos exatos mesmo quando os valores têm muitos dígitos."""
    with localcontext() as contexto:
        contexto.prec = max(
            28, len(primeiro.as_tuple().digits) + 2,
            len(segundo.as_tuple().digits) + 2
        )
        return primeiro + segundo


def calcular_relatorio(registros):
    """Calcula com contadores e acumuladores; lista vazia não divide por zero."""
    resultado = {
        "quantidade": 0,
        "por_status": {status: 0 for status in STATUS},
        "por_prioridade": {prioridade: 0 for prioridade in PRIORIDADES},
        "total": Decimal("0.00"),
        "media": None,
        "maior": None,
        "menor": None,
    }
    for registro in registros:
        valor = registro["valor"]
        resultado["quantidade"] += 1
        resultado["por_status"][registro["status"]] += 1
        resultado["por_prioridade"][registro["prioridade"]] += 1
        resultado["total"] = somar_valores(resultado["total"], valor)
        if resultado["maior"] is None or valor > resultado["maior"]:
            resultado["maior"] = valor
        if resultado["menor"] is None or valor < resultado["menor"]:
            resultado["menor"] = valor
    if resultado["quantidade"]:
        with localcontext() as contexto:
            contexto.prec = max(28, len(resultado["total"].as_tuple().digits) + 4)
            resultado["media"] = resultado["total"] / resultado["quantidade"]
    return resultado


def calcular_por_categoria(registros):
    grupos = {
        categoria: {"quantidade": 0, "total": Decimal("0.00")}
        for categoria in CATEGORIAS
    }
    for registro in registros:
        grupo = grupos[registro["tipo"]]
        grupo["quantidade"] += 1
        grupo["total"] = somar_valores(grupo["total"], registro["valor"])
    return grupos


def moeda(valor):
    if valor is None:
        return "não se aplica"
    return "R$ " + format(valor, ".2f").replace(".", ",")


def escolher(titulo, opcoes):
    print(titulo)
    for numero, opcao in enumerate(opcoes, 1):
        print(f"{numero} - {opcao}")
    while True:
        entrada = input("Escolha uma opção: ").strip()
        if entrada.isascii() and entrada.isdigit() and 1 <= int(entrada) <= len(opcoes):
            return opcoes[int(entrada) - 1]
        print(f"Opção inválida. Digite um número de 1 a {len(opcoes)}.")


def cadastrar(registros, caminho=ARQUIVO_PADRAO):
    codigo = inteiro_positivo(input("Código inteiro positivo: "))
    if busca_sequencial(registros, codigo)[0] != -1:
        raise ValueError(f"O código {codigo} já está cadastrado.")
    entrada_data = input("Data (DD/MM/AAAA): ").strip()
    if not re.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}", entrada_data):
        raise ValueError("Informe a data no formato DD/MM/AAAA.")
    try:
        data = datetime.strptime(entrada_data, "%d/%m/%Y").date().isoformat()
    except ValueError as erro:
        raise ValueError("Data inexistente no calendário.") from erro
    dados = {
        "codigo": codigo,
        "data": data,
        "tipo": escolher("Categoria:", CATEGORIAS),
        "descricao": input("Descrição: "),
        "prioridade": escolher("Prioridade:", PRIORIDADES),
        "status": escolher("Status:", STATUS),
        "valor": input("Valor (0 quando não se aplicar): "),
    }
    adicionar_solicitacao(registros, dados, caminho)
    print("Solicitação cadastrada e salva.")


def exibir_registro(registro):
    data = date.fromisoformat(registro["data"]).strftime("%d/%m/%Y")
    print(f"Código: {registro['codigo']} | Data: {data} | Categoria: {registro['tipo']}")
    print(f"Prioridade: {registro['prioridade']} | Status: {registro['status']}"
          f" | Valor: {moeda(registro['valor'])}")
    print(f"Descrição: {registro['descricao']}")


def listar(registros):
    if not registros:
        print("Nenhuma solicitação cadastrada.")
        return
    for registro in registros:
        exibir_registro(registro)
        print("-" * 60)
    print(f"Total de solicitações: {len(registros)}")


def buscar(registros):
    codigo = inteiro_positivo(input("Código procurado: "))
    metodo = escolher(
        "Método de busca:", ("Sequencial", "Binária iterativa", "Binária recursiva")
    )
    if metodo == "Sequencial":
        base = registros
        posicao, comparacoes = busca_sequencial(base, codigo)
    else:
        base = insertion_sort(registros, "codigo")
        algoritmo = busca_binaria if metodo == "Binária iterativa" else busca_binaria_recursiva
        posicao, comparacoes = algoritmo(base, codigo)
    if posicao == -1:
        print("Solicitação não encontrada.")
    else:
        exibir_registro(base[posicao])
        print(f"Posição na visualização pesquisada: {posicao + 1}.")
    print(f"Comparações (códigos examinados): {comparacoes}.")


def ordenar(registros):
    rotulos = ("Código", "Data", "Categoria", "Descrição", "Prioridade", "Status", "Valor")
    rotulo = escolher("Ordenar por:", rotulos)
    campo = CAMPOS_ORDENAVEIS[rotulos.index(rotulo)]
    sentido = escolher("Sentido:", ("Crescente", "Decrescente"))
    visualizacao = insertion_sort(registros, campo, sentido == "Decrescente")
    listar(visualizacao)
    print("A ordenação altera somente esta visualização.")


def relatorio(registros):
    resultado = calcular_relatorio(registros)
    print(f"Total de solicitações: {resultado['quantidade']}")
    for status, quantidade in resultado["por_status"].items():
        print(f"{status}: {quantidade}")
    for prioridade, quantidade in resultado["por_prioridade"].items():
        print(f"Prioridade {prioridade.lower()}: {quantidade}")
    print(f"Soma dos valores: {moeda(resultado['total'])}")
    # O cálculo mantém Decimal; arredondamos a média apenas para apresentação.
    media = resultado["media"]
    if media is not None:
        with localcontext() as contexto:
            contexto.prec = max(28, len(media.as_tuple().digits) + 2)
            media = media.quantize(CENTAVO, rounding=ROUND_HALF_UP)
    print(f"Média dos valores: {moeda(media)}")
    print(f"Maior valor: {moeda(resultado['maior'])}")
    print(f"Menor valor: {moeda(resultado['menor'])}")


def relatorio_categoria(registros):
    for categoria, grupo in calcular_por_categoria(registros).items():
        print(f"{categoria}: {grupo['quantidade']} solicitação(ões); "
              f"total {moeda(grupo['total'])}")


def atualizar_status(registros, caminho=ARQUIVO_PADRAO):
    codigo = inteiro_positivo(input("Código da solicitação: "))
    posicao, _ = busca_sequencial(registros, codigo)
    if posicao == -1:
        raise ValueError("Solicitação não encontrada.")
    print(f"Status atual: {registros[posicao]['status']}")
    status = escolher("Novo status:", STATUS)
    alterar_status(registros, codigo, status, caminho)
    print("Status atualizado e salvo.")


MENU = """
=======================================
 SISTEMA DE CONTROLE DE SOLICITAÇÕES
=======================================
1 - Cadastrar solicitação
2 - Listar solicitações
3 - Buscar solicitação
4 - Ordenar solicitações
5 - Gerar relatório
6 - Relatório por categoria
7 - Atualizar status
8 - Salvar dados
9 - Carregar dados
0 - Sair
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--arquivo", type=Path, default=ARQUIVO_PADRAO,
        help="CSV alternativo; por padrão, usa o arquivo ao lado de sistema.py."
    )
    argumentos = parser.parse_args(argv)
    caminho = argumentos.arquivo.resolve()
    try:
        registros = carregar_csv(caminho)
        if not caminho.exists():
            salvar_csv(registros, caminho)
    except (OSError, ValueError, csv.Error, UnicodeError) as erro:
        print(f"Não foi possível iniciar: {erro}")
        print("Confira o arquivo indicado e tente novamente. O CSV não foi substituído.")
        return 1
    print(f"Arquivo de dados: {caminho}")
    print(f"{len(registros)} solicitação(ões) carregada(s).")
    while True:
        try:
            print(MENU)
            opcao = input("Escolha uma opção: ").strip()
            if opcao == "0":
                print("Programa encerrado. As alterações confirmadas foram salvas.")
                return 0
            elif opcao == "1":
                cadastrar(registros, caminho)
            elif opcao == "2":
                listar(registros)
            elif opcao == "3":
                buscar(registros)
            elif opcao == "4":
                ordenar(registros)
            elif opcao == "5":
                relatorio(registros)
            elif opcao == "6":
                relatorio_categoria(registros)
            elif opcao == "7":
                atualizar_status(registros, caminho)
            elif opcao == "8":
                salvar_csv(registros, caminho)
                print("Dados salvos.")
            elif opcao == "9":
                novos = carregar_csv(caminho, permitir_ausente=False)
                registros[:] = novos
                print(f"{len(registros)} solicitação(ões) recarregada(s).")
            else:
                print("Opção inválida. Digite um número de 0 a 9.")
        except (OSError, ValueError, csv.Error, UnicodeError) as erro:
            print(f"Operação não concluída: {erro}")
        except (EOFError, KeyboardInterrupt):
            print("\nPrograma encerrado. As alterações confirmadas foram salvas.")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
