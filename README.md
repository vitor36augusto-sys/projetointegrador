# Sistema de Controle de Solicitações de Atendimento

Projeto acadêmico do Laboratório de Programação da Universidade Santo Amaro
(UNISA). A aplicação reúne o cadastro, a consulta e o acompanhamento de
solicitações em um programa de terminal escrito em Python.

O cenário e os dados de atendimento são fictícios. O projeto integra funções,
listas de dicionários, validação de entradas, arquivos CSV, algoritmos manuais
e uma comparação experimental entre buscas.

## Executar

O sistema, os testes e o experimento numérico usam somente a biblioteca padrão.
Requisito do código: Python 3.10 ou superior. As verificações finais registradas
foram executadas no Windows com Python 3.13.3.

Clone o repositório ou baixe o ZIP pela opção **Code → Download ZIP** e extraia
a pasta inteira. No terminal, dentro da pasta que contém `sistema.py`:

```text
python sistema.py
```

No Windows, também é possível usar `py -3 sistema.py`, se esse comando estiver
disponível na instalação. O programa permanece aberto até a opção `0`.

A amostra `solicitacoes.csv` contém seis registros fictícios. Para praticar em
um arquivo separado, sem alterar essa amostra:

```text
python sistema.py --arquivo minhas_solicitacoes.csv
```

O programa cria esse CSV com cabeçalho, se ele não existir. A pasta de destino
precisa existir. O caminho relativo alternativo parte da pasta atual do terminal;
o arquivo padrão é localizado ao lado de `sistema.py`.

## Funcionalidades

| Opção | Operação |
|---|---|
| 1 | Cadastrar, validar e salvar automaticamente |
| 2 | Listar todos os registros |
| 3 | Buscar por código: sequencial, binária iterativa ou recursiva |
| 4 | Mostrar ordenação crescente ou decrescente por campo |
| 5 | Gerar relatório geral |
| 6 | Gerar relatório por categoria |
| 7 | Atualizar o status e salvar |
| 8 | Salvar o estado atual |
| 9 | Recarregar o CSV após validá-lo |
| 0 | Encerrar |

O relatório por categoria é a melhoria escolhida para a segunda sprint.
A atualização de status foi acrescentada ao escopo. Desfazer cadastro com pilha
era uma alternativa de melhoria e não foi implementado nesta versão.

## Registros e regras

Cada solicitação é um dicionário; a coleção em memória é uma lista.

| Campo | Representação e regra |
|---|---|
| `codigo` | Inteiro positivo e único |
| `data` | Entrada DD/MM/AAAA; memória e CSV em AAAA-MM-DD, após validar a data |
| `tipo` | Categoria: Informática, Manutenção ou Administrativo |
| `descricao` | Texto obrigatório, em uma linha |
| `prioridade` | Baixa, Média ou Alta |
| `status` | Pendente, Em andamento ou Concluído |
| `valor` | `Decimal` não negativo, com até duas casas decimais |

Os valores são convertidos diretamente do texto para `Decimal`, sem passar por
`float`. O zero participa da média, arredondada apenas na apresentação.

O CSV usa UTF-8, delimitador ponto e vírgula e este cabeçalho:

```text
codigo;data;tipo;descricao;prioridade;status;valor
```

A leitura confere cabeçalho, tipos, campos e duplicidades antes de substituir a
lista. Uma recarga válida substitui os registros em memória, evitando duplicação.
A escrita valida o conjunto, grava em temporário no mesmo diretório e usa
`os.replace`. Cadastro e alteração de status só são confirmados em memória após
a gravação. Essa proteção não implementa concorrência nem histórico de versões:
o recorte da aplicação é o uso local por uma pessoa de cada vez.

## Buscas e convenção de contagem

As três buscas retornam `(posicao, comparacoes)`. O índice Python começa em zero,
e `-1` indica ausência. A interface apresenta a posição encontrada a partir de um.

Uma comparação, neste projeto, significa **um código examinado**, ou sondagem.
Os operadores relacionais não são contados separadamente.

- **Sequencial:** percorre os registros disponíveis e funciona sem ordenação.
  Seu pior caso é `O(n)`.
- **Binária iterativa:** compara o centro e reduz o intervalo. Exige ordem crescente
  pela mesma chave da pesquisa; neste sistema, `codigo`. A busca isolada tem pior
  caso `O(log n)`.
- **Binária recursiva:** utiliza os mesmos intervalos e encerra quando encontra o
  centro ou quando o início ultrapassa o fim. A pilha de chamadas ocupa
  `O(log n)` no pior caso.

A interface prepara uma cópia crescente por código com Insertion Sort antes de
cada busca binária. O resultado é consultado nessa cópia: usar o índice retornado
na lista original poderia mostrar outro registro.

Exemplo de mesa: em `[30, 10, 20]`, a sequencial encontra `20` no índice `2`,
após três sondagens. Na cópia `[10, 20, 30]`, a binária encontra o índice `1`
com uma sondagem. São listas em ordens diferentes.

## Ordenação manual e os três métodos estudados

O programa utiliza **Insertion Sort**, implementado em
[busca_ordenacao.py](busca_ordenacao.py), sem substituição por `sorted()` ou
`list.sort()`. A ordenação devolve cópias dos registros e preserva a ordem original.

| Método | Lógica | Melhor caso | Pior caso |
|---|---|---|---|
| Bubble Sort com parada antecipada | Comparar e trocar vizinhos | `O(n)` | `O(n²)` |
| Selection Sort usual | Escolher o menor restante e trocar com o destino | `O(n²)` | `O(n²)` |
| Insertion Sort | Deslocar anteriores e inserir o próximo item na parte ordenada | `O(n)` | `O(n²)` |

Bubble e Selection são explicados abaixo para estudo; não são funções executáveis
desta versão.

**Bubble Sort**

```text
PARA cada passagem:
    houve_troca ← falso
    PARA cada par de vizinhos ainda não fixados:
        SE o esquerdo for maior que o direito:
            trocar e marcar houve_troca
    SE não houve troca:
        encerrar
```

São necessários dois laços. A marca de troca permite encerrar quando a lista
já está ordenada.

**Selection Sort**

```text
PARA cada posição de destino:
    menor ← destino
    PARA cada posição posterior:
        SE sua chave for menor que a chave do menor:
            menor ← posição atual
    trocar o registro do destino com o da posição menor
```

Guarda-se o índice do menor e realiza-se a troca ao terminar o laço interno.
A versão usual pode alterar a ordem relativa de registros com chaves iguais.

**Insertion Sort implementado**

```text
resultado ← cópia dos registros
PARA cada posição a partir da segunda:
    guardar registro atual e sua chave
    ENQUANTO anterior existir e estiver fora de ordem:
        deslocar o anterior uma posição
    inserir o atual na posição aberta
RETORNAR resultado
```

Na ordem decrescente, inverte-se a condição de deslocamento. Comparações estritas
preservam os empates. A implementação mantém cópia dos registros e das chaves,
com memória adicional `O(n)`. Prioridades seguem Baixa → Média → Alta; status
seguem Pendente → Em andamento → Concluído.

## Testes e origem das evidências

Para executar a suíte incluída:

```text
python -m unittest discover -s testes -v
```

As verificações usam arquivos temporários. O registro
[testes/evidencias/verificacao_final_2026-11-22.txt](testes/evidencias/verificacao_final_2026-11-22.txt)
contém **22 métodos aprovados**, executados em Python 3.13.3 em 22/11/2026.
Incluem cadastro, entradas inválidas, buscas, ordenação, relatórios, recuperação
em outro processo e falhas simuladas de gravação.

O [plano funcional](testes/plano_testes.xlsx) registra **24 casos, CT00–CT23**:

- CT00–CT14: resultados confirmados pelo usuário durante a execução orientada;
- CT15–CT23: execução complementar assistida, em uma cópia dos dados;
- CT02a: captura manual efetivamente recebida e conferida, disponível em
  [testes/evidencias/manuais](testes/evidencias/manuais).

As saídas assistidas estão em
[testes/evidencias/execucao_assistida_2026-11-22](testes/evidencias/execucao_assistida_2026-11-22).
Elas são registros de execução em TXT/CSV, não capturas de testes executados pelos
integrantes. Os 22 métodos automatizados se sobrepõem ao plano funcional; não se
deve apresentar sua soma como 46 observações independentes.

### Base funcional documentada

Para visualizar a cópia usada na demonstração:

```text
python sistema.py --arquivo testes/base_video.csv
```

Essa base tem três registros na ordem `30, 10, 20`, com valores `150.00`,
`82.00` e `0.00`. O relatório apresenta soma **R$ 232,00** e média **R$ 77,33**.
Por categoria, são Informática **2/R$ 150,00**, Manutenção **1/R$ 82,00** e
Administrativo **0/R$ 0,00**.

Esses resultados pertencem à base funcional de três registros, separada da amostra
padrão de seis exemplos. O teste de atualização do código 30 alterou apenas a
cópia `base_execucao.csv`, preservada junto às evidências.

## Experimento das buscas

Para repetir o protocolo:

```text
python experimento.py
```

Os arquivos de saída são escritos em `documentacao/`. Para mantê-los em outra pasta:

```text
python experimento.py --saida resultados_reproduzidos
```

O código chama `random.seed(42)` uma vez e processa os tamanhos 100, 1.000 e 10.000,
nessa ordem. Para cada tamanho, gera os registros em ordem crescente, embaralha
uma cópia para a sequencial e sorteia 100 códigos presentes sem reposição.
Ambas as buscas recebem os mesmos alvos na mesma ordem.

São 300 consultas pareadas e 600 buscas individuais por rodada. Com 100 registros,
todos os códigos são consultados; nas bases maiores, 100 códigos de cada conjunto.

| Registros | Média sequencial | Média binária |
|---|---:|---:|
| 100 | 50,50 | 5,80 |
| 1.000 | 493,60 | 9,09 |
| 10.000 | 5.345,90 | 12,28 |

As médias foram recalculadas das 300 linhas de detalhes. Uma segunda execução no
Python 3.13.3 reproduziu os CSVs, as ordens e os alvos. Consulte:

- [Resumo numérico](documentacao/resultados_experimento.csv);
- [Consultas individuais](documentacao/detalhes_experimento.csv);
- [Metadados, semente e ordens](documentacao/metadados_experimento.json);
- [Verificação de reprodução](documentacao/verificacao_reproducibilidade.json);
- [Análise e limitações](documentacao/analise_experimento.txt).

![Comparação das médias de sondagens](documentacao/grafico_comparacoes.png)

A medida é a quantidade de códigos examinados, **não tempo de execução**.
A base binária foi gerada crescente; ordenar, copiar e gerar os dados ficaram fora
da contagem. No menu, Insertion Sort prepara uma cópia a cada consulta e pode
custar `O(n²)`. Menos sondagens, portanto, não prova menor tempo total da operação.

A amostra inclui uma semente e somente alvos presentes; ausências são verificadas
nos testes funcionais. Não foram estimados intervalos de confiança.

### Gráfico opcional

Os gráficos prontos estão incluídos em PNG e SVG, junto à planilha de resultados.
Somente sua regeneração utiliza Matplotlib:

```text
python -m pip install -r requirements_grafico.txt
python grafico_experimento.py
```

O gráfico registrado foi produzido com Python 3.12.14 e Matplotlib 3.11.2, conforme
[metadados_grafico.json](documentacao/metadados_grafico.json). Essa dependência é
separada do sistema e do experimento numérico.

## Organização

```text
.
├── sistema.py
├── busca_ordenacao.py
├── experimento.py
├── grafico_experimento.py
├── requirements_grafico.txt
├── solicitacoes.csv
├── testes/
│   ├── test_integracao.py
│   ├── plano_testes.xlsx
│   ├── base_manual_01.csv
│   ├── base_video.csv
│   └── evidencias/
└── documentacao/
    ├── resultados_experimento.csv
    ├── detalhes_experimento.csv
    ├── metadados_experimento.json
    ├── verificacao_reproducibilidade.json
    ├── grafico_comparacoes.png
    ├── grafico_comparacoes.svg
    └── resultados_experimento.xlsx
```

As evidências mantêm suas datas e ambientes originais. Caminhos locais foram
abreviados nos registros de compartilhamento; os resultados e os fontes Python
foram preservados.

Os hashes de bases em `verificacao_reproducibilidade.json` descrevem os arquivos
locais na data dos ensaios, não um manifesto dos arquivos atuais do repositório.
A amostra pública de seis exemplos exclui um cadastro de prática. Os dados do
experimento são sintéticos e independentes dessa amostra; a base funcional de três
registros permanece fiel ao cenário documentado.

## Autoria e assistência de IA

O planejamento, a implementação, as verificações complementares, o experimento,
os gráficos e a documentação receberam assistência de inteligência artificial.
A documentação distingue confirmações do usuário, imagens recebidas e execuções
assistidas, sem atribuir observações não recebidas aos integrantes. O uso de IA
está declarado no artigo acadêmico entregue à disciplina.
