"""Verificações de desenvolvimento; não são evidências de execução do grupo."""

import copy
import csv
import io
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from busca_ordenacao import (
    busca_binaria, busca_binaria_recursiva, busca_sequencial, insertion_sort
)
import sistema


def registro(codigo=1, **alteracoes):
    dados = {
        "codigo": codigo, "data": "2026-11-21", "tipo": "Informática",
        "descricao": "Solicitação fictícia", "prioridade": "Média",
        "status": "Pendente", "valor": "10.50",
    }
    dados.update(alteracoes)
    return sistema.normalizar_registro(dados)


class Integracao(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.csv = Path(self.pasta.name) / "base.csv"

    def executar_cli(self, entradas, caminho=None):
        ambiente = os.environ.copy()
        ambiente["PYTHONIOENCODING"] = "utf-8"
        ambiente["PYTHONDONTWRITEBYTECODE"] = "1"
        return subprocess.run(
            [sys.executable, str(RAIZ / "sistema.py"), "--arquivo", str(caminho or self.csv)],
            input=entradas, capture_output=True, encoding="utf-8", env=ambiente,
            cwd=self.pasta.name, timeout=15
        )

    def test_cadastro_csv_reinicio_tipos_e_aspas(self):
        registros = []
        dados = registro(15, descricao='Ajustar; testar "componente" fictício', valor="12,34")
        sistema.adicionar_solicitacao(registros, dados, self.csv)
        recuperados = sistema.carregar_csv(self.csv)
        self.assertEqual(recuperados, registros)
        self.assertIsInstance(recuperados[0]["codigo"], int)
        self.assertIsInstance(recuperados[0]["valor"], sistema.Decimal)
        self.assertEqual(recuperados[0]["valor"], sistema.Decimal("12.34"))
        self.assertEqual(recuperados[0]["data"], "2026-11-21")

    def test_duplicado_nao_altera_lista_nem_arquivo(self):
        registros = [registro(7)]
        sistema.salvar_csv(registros, self.csv)
        anterior = self.csv.read_bytes()
        with self.assertRaisesRegex(ValueError, "já está cadastrado"):
            sistema.adicionar_solicitacao(registros, registro(7), self.csv)
        self.assertEqual(registros, [registro(7)])
        self.assertEqual(self.csv.read_bytes(), anterior)

    def test_campos_invalidos_sao_rejeitados(self):
        casos = [
            {"codigo": 0}, {"codigo": -1}, {"codigo": "1.5"},
            {"codigo": True}, {"data": "2026-02-30"},
            {"data": "21/11/2026"}, {"data": "2026-1-01"},
            {"descricao": "  "}, {"descricao": "duas\nlinhas"},
            {"tipo": "Inexistente"}, {"prioridade": "Urgente"},
            {"status": "Aberto"},
        ]
        base = registro()
        for alteracoes in casos:
            with self.subTest(entrada=alteracoes):
                invalido = {**base, **alteracoes}
                with self.assertRaises(ValueError):
                    sistema.adicionar_solicitacao([], invalido, self.csv)
                self.assertFalse(self.csv.exists())

    def test_valores_monetarios_validos_e_invalidos(self):
        for entrada, esperado in (("0", "0.00"), ("10,50", "10.50"), ("10.5", "10.50")):
            with self.subTest(entrada=entrada):
                self.assertEqual(sistema.validar_valor(entrada), sistema.Decimal(esperado))
        for entrada in ("abc", "", "-1", "NaN", "Infinity", "1e2", "10.555", "1.234,56"):
            with self.subTest(entrada=entrada):
                with self.assertRaises(ValueError):
                    sistema.validar_valor(entrada)

    def test_primeira_execucao_cria_csv_vazio(self):
        processo = self.executar_cli("2\n0\n")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertIn("Nenhuma solicitação cadastrada.", processo.stdout)
        self.assertEqual(sistema.carregar_csv(self.csv), [])
        with self.csv.open(encoding="utf-8", newline="") as arquivo:
            self.assertEqual(next(csv.reader(arquivo, delimiter=";")), list(sistema.CAMPOS))

    def test_carregar_duas_vezes_nao_duplica(self):
        sistema.salvar_csv([registro(1), registro(2)], self.csv)
        registros = sistema.carregar_csv(self.csv)
        registros[:] = sistema.carregar_csv(self.csv)
        self.assertEqual([r["codigo"] for r in registros], [1, 2])

    def test_csv_invalido_rejeitado_sem_apagar_arquivo(self):
        cabecalho = ";".join(sistema.CAMPOS) + "\n"
        linha = "1;2026-11-21;Informática;Exemplo;Média;Pendente;10.00\n"
        casos = [
            "cabecalho incorreto\n",
            cabecalho + linha + linha,
            cabecalho + "2;2026-11-21;Informática\n",
            cabecalho + linha.replace("10.00", "dez"),
            cabecalho + linha.rstrip("\n") + ";excedente\n",
        ]
        for conteudo in casos:
            with self.subTest(csv=conteudo):
                self.csv.write_text(conteudo, encoding="utf-8")
                anterior = self.csv.read_bytes()
                with self.assertRaises(ValueError):
                    sistema.carregar_csv(self.csv)
                self.assertEqual(self.csv.read_bytes(), anterior)

    def test_csv_com_bom_e_header_sem_registros(self):
        self.csv.write_text(";".join(sistema.CAMPOS) + "\n", encoding="utf-8-sig")
        self.assertEqual(sistema.carregar_csv(self.csv), [])

    def test_csv_ausente_em_carga_manual_gera_erro(self):
        self.assertEqual(sistema.carregar_csv(self.csv), [])
        with self.assertRaises(FileNotFoundError):
            sistema.carregar_csv(self.csv, permitir_ausente=False)

    def test_falha_na_gravacao_nao_confirma_cadastro(self):
        registros = [registro(1)]
        sistema.salvar_csv(registros, self.csv)
        anterior = self.csv.read_bytes()
        with patch("sistema.os.replace", side_effect=OSError("falha simulada")):
            with self.assertRaises(OSError):
                sistema.adicionar_solicitacao(registros, registro(2), self.csv)
        self.assertEqual(registros, [registro(1)])
        self.assertEqual(self.csv.read_bytes(), anterior)
        self.assertEqual(list(self.csv.parent.glob(".solicitacoes_*.tmp")), [])

    def test_status_e_persistencia(self):
        registros = [registro(1)]
        sistema.salvar_csv(registros, self.csv)
        sistema.alterar_status(registros, 1, "Concluído", self.csv)
        self.assertEqual(registros[0]["status"], "Concluído")
        self.assertEqual(sistema.carregar_csv(self.csv), registros)
        for codigo, status in ((99, "Pendente"), (1, "Inválido")):
            with self.subTest(codigo=codigo, status=status):
                with self.assertRaises(ValueError):
                    sistema.alterar_status(registros, codigo, status, self.csv)

    def test_falha_na_gravacao_nao_confirma_status(self):
        registros = [registro(1)]
        sistema.salvar_csv(registros, self.csv)
        anterior = self.csv.read_bytes()
        with patch("sistema.os.replace", side_effect=OSError("falha simulada")):
            with self.assertRaises(OSError):
                sistema.alterar_status(registros, 1, "Concluído", self.csv)
        self.assertEqual(registros[0]["status"], "Pendente")
        self.assertEqual(self.csv.read_bytes(), anterior)

    def test_relatorio_com_valores_conhecidos(self):
        registros = [
            registro(1, valor="10.50", prioridade="Alta"),
            registro(2, valor="0", tipo="Administrativo", status="Concluído", prioridade="Baixa"),
            registro(3, valor="9.50", tipo="Manutenção", status="Em andamento"),
        ]
        resultado = sistema.calcular_relatorio(registros)
        self.assertEqual(resultado["quantidade"], 3)
        self.assertEqual(resultado["total"], sistema.Decimal("20.00"))
        self.assertEqual(resultado["menor"], sistema.Decimal("0.00"))
        self.assertEqual(resultado["maior"], sistema.Decimal("10.50"))
        self.assertTrue(all(q == 1 for q in resultado["por_status"].values()))
        self.assertTrue(all(q == 1 for q in resultado["por_prioridade"].values()))
        self.assertEqual(
            resultado["media"].quantize(sistema.CENTAVO), sistema.Decimal("6.67")
        )
        categorias = sistema.calcular_por_categoria(registros)
        self.assertEqual(categorias["Informática"]["total"], sistema.Decimal("10.50"))
        self.assertEqual(categorias["Administrativo"]["quantidade"], 1)

    def test_relatorio_vazio(self):
        relatorio = sistema.calcular_relatorio([])
        self.assertEqual(relatorio["quantidade"], 0)
        self.assertEqual(relatorio["total"], sistema.Decimal("0"))
        for campo in ("media", "maior", "menor"):
            self.assertIsNone(relatorio[campo])
        self.assertTrue(all(g["quantidade"] == 0 for g in sistema.calcular_por_categoria([]).values()))
        with patch("sys.stdout", new_callable=io.StringIO) as saida:
            sistema.relatorio([])
        self.assertIn("não se aplica", saida.getvalue())

    def test_centavos_preservados_em_totais_grandes(self):
        grande = "12345678901234567890123456789.01"
        registros = [registro(1, valor=grande), registro(2, valor="0.99")]
        esperado = sistema.Decimal("12345678901234567890123456790.00")
        self.assertEqual(sistema.calcular_relatorio(registros)["total"], esperado)
        self.assertEqual(sistema.calcular_por_categoria(registros)["Informática"]["total"], esperado)

    def test_inicializacao_invalida_nao_sobrescreve(self):
        self.csv.write_text("arquivo inválido\n", encoding="utf-8")
        anterior = self.csv.read_bytes()
        processo = self.executar_cli("")
        self.assertEqual(processo.returncode, 1)
        self.assertIn("Não foi possível iniciar", processo.stdout)
        self.assertEqual(self.csv.read_bytes(), anterior)

    def test_fluxo_terminal_e_recuperacao_em_outro_processo(self):
        entradas = [
            "x", "2", "5", "6",
            "1", "30", "21/11/2026", "1", "Descrição fictícia A", "3", "1", "10,50",
            "1", "30",
            "1", "abc",
            "1", "31", "31/02/2026",
            "1", "31", "21/11/2026", "1", "", "1", "1", "0",
            "1", "31", "21/11/2026", "1", "Valor inválido", "1", "1", "abc",
            "1", "10", "21/11/2026", "3", "Descrição fictícia B", "1", "3", "0",
            "3", "30", "1", "3", "30", "2", "3", "999", "3",
            "4", "5", "2", "7", "30", "2", "5", "6", "8", "9", "0",
        ]
        processo = self.executar_cli("\n".join(entradas) + "\n")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        for mensagem in (
            "Opção inválida", "já está cadastrado", "Data inexistente",
            "A descrição é obrigatória", "Valor inválido",
            "Comparações (códigos examinados):",
            "Solicitação não encontrada", "Status atualizado e salvo",
            "2 solicitação(ões) recarregada(s)."
        ):
            self.assertIn(mensagem, processo.stdout)
        self.assertEqual(
            [(r["codigo"], r["status"]) for r in sistema.carregar_csv(self.csv)],
            [(30, "Em andamento"), (10, "Concluído")]
        )
        reinicio = self.executar_cli("2\n0\n")
        self.assertEqual(reinicio.returncode, 0, reinicio.stderr)
        self.assertIn("2 solicitação(ões) carregada(s).", reinicio.stdout)
        self.assertIn("Descrição fictícia A", reinicio.stdout)


class Algoritmos(unittest.TestCase):
    def test_buscas_vazias(self):
        for busca in (busca_sequencial, busca_binaria, busca_binaria_recursiva):
            self.assertEqual(busca([], 10), (-1, 0))

    def test_contadores_em_exemplo_manual(self):
        base = [{"codigo": codigo} for codigo in (30, 10, 20)]
        self.assertEqual(busca_sequencial(base, 20), (2, 3))
        ordenada = insertion_sort(base)
        self.assertEqual(busca_binaria(ordenada, 20), (1, 1))
        self.assertEqual(busca_binaria_recursiva(ordenada, 99), (-1, 2))

    def test_buscas_encontram_muitos_alvos_e_ausencias(self):
        embaralhada = [{"codigo": codigo} for codigo in range(1, 201)]
        random.Random(42).shuffle(embaralhada)
        ordenada = insertion_sort(embaralhada)
        for codigo in range(0, 202):
            pos_s, cont_s = busca_sequencial(embaralhada, codigo)
            pos_b, cont_b = busca_binaria(ordenada, codigo)
            self.assertEqual(busca_binaria_recursiva(ordenada, codigo), (pos_b, cont_b))
            if 1 <= codigo <= 200:
                self.assertEqual(embaralhada[pos_s]["codigo"], codigo)
                self.assertEqual(ordenada[pos_b]["codigo"], codigo)
                self.assertEqual(cont_s, pos_s + 1)
            else:
                self.assertEqual((pos_s, pos_b), (-1, -1))
                self.assertEqual(cont_s, 200)
            self.assertLessEqual(cont_b, len(ordenada).bit_length())

    def test_ordenacao_nos_dois_sentidos_e_copia(self):
        base = [registro(3), registro(1), registro(2)]
        anterior = copy.deepcopy(base)
        crescente = insertion_sort(base)
        decrescente = insertion_sort(base, decrescente=True)
        self.assertEqual([r["codigo"] for r in crescente], [1, 2, 3])
        self.assertEqual([r["codigo"] for r in decrescente], [3, 2, 1])
        crescente[0]["descricao"] = "Alteração da cópia"
        self.assertEqual(base, anterior)

    def test_prioridade_datas_valores_e_empates(self):
        base = [
            registro(1, prioridade="Alta", data="2026-11-21", valor="9.50"),
            registro(2, prioridade="Baixa", data="2025-12-31", valor="100"),
            registro(3, prioridade="Média", data="2026-01-01", valor="0"),
            registro(4, prioridade="Alta", data="2026-11-20", valor="10"),
        ]
        for campo, esperado in (
            ("prioridade", [2, 3, 1, 4]),
            ("data", [2, 3, 4, 1]),
            ("valor", [3, 1, 4, 2]),
        ):
            with self.subTest(campo=campo):
                self.assertEqual([r["codigo"] for r in insertion_sort(base, campo)], esperado)
        self.assertEqual(
            [r["codigo"] for r in insertion_sort(base, "prioridade", True)], [1, 4, 3, 2]
        )
        self.assertEqual(insertion_sort([]), [])
        with self.assertRaises(ValueError):
            insertion_sort(base, "campo_inexistente")


if __name__ == "__main__":
    unittest.main()
