# Sistema de Controle de Solicitações de Atendimento

Projeto Integrador — Laboratório de Programação  
Universidade Santo Amaro (UNISA), 2026  
Professor informado no pedido: Patrick Araújo

**Entrega atual: Fase 7 — revisão final realizada.** O artigo revisado tem
19 páginas. Código, plano de testes, experimento e roteiro do vídeo estão
disponíveis. Consulte documentacao/revisao_final.txt para a conferência completa.
A entrega acadêmica ainda depende de preencher identificação e responsáveis,
gravar, conferir e publicar o vídeo, inserir o link, gerar o PDF definitivo e realizar
os envios individuais no Moodle até 01/12/2026.

## Execução rápida

Requisito: Python 3.10 ou superior. O programa usa somente a biblioteca padrão.
Não é necessário instalar pacotes com pip.

1. Extraia o ZIP inteiro.
2. Abra a pasta Projeto_Integrador.
3. Abra um terminal nessa pasta.
4. Execute:

```text
  python sistema.py
```

No Windows, se sua instalação disponibilizar o comando py, também pode usar:

```text
py -3 sistema.py
```

A janela permanece no menu até escolher 0. Se abrir por duplo clique,
mensagens de erro poderão desaparecer com o fechamento do terminal;
prefira executar pelo terminal.

O arquivo de dados padrão fica ao lado de sistema.py, mesmo quando o programa
é iniciado a partir de outra pasta. O caminho utilizado aparece na abertura.

## Dados de exemplo e arquivo separado

solicitacoes.csv contém seis registros inteiramente fictícios. Eles servem
para demonstração e não representam atendimentos de uma organização real.

Para começar com uma base vazia, sem alterar os exemplos, execute:

```text
python sistema.py --arquivo minhas_solicitacoes.csv
```

O arquivo será criado com cabeçalho. O caminho alternativo relativo parte
da pasta atual do terminal. A pasta de destino deve existir.

## Menu e funcionalidades

| Opção | Função |
|---|---|
| 1 | Cadastrar e salvar automaticamente |
| 2 | Listar os registros completos |
| 3 | Buscar por código: sequencial, binária iterativa ou recursiva |
| 4 | Visualizar ordenação crescente ou decrescente por campo |
| 5 | Relatório geral |
| 6 | Relatório por categoria — melhoria da Sprint 2 |
| 7 | Atualizar o status e salvar automaticamente |
| 8 | Salvar novamente o estado atual |
| 9 | Recarregar o CSV, substituindo a lista atual após a validação |
| 0 | Sair |

A opção 7 implementa a atualização de status aprovada no planejamento.
A melhoria escolhida é o relatório por categoria; desfazer cadastro não integra
esta versão.

## Regras de entrada

- Código: inteiro positivo e único.
- Data digitada: DD/MM/AAAA; armazenamento e memória: AAAA-MM-DD.
- Categoria (campo técnico tipo): Informática, Manutenção ou Administrativo.
- Prioridade: Baixa, Média ou Alta.
- Status: Pendente, Em andamento ou Concluído.
- Descrição: obrigatória, em uma linha.
- Valor: não negativo, com no máximo duas casas decimais. Digite 10,50 ou
  10.50, sem separador de milhar. Digite 0 quando não houver valor associado.
- Os valores são convertidos diretamente do texto para Decimal, sem float.
- A média considera todos os registros, inclusive os de valor zero.

Categorias, prioridade e status são escolhidos por número no terminal.
Um cadastro inválido não é parcialmente inserido: retorne à opção 1 e tente
novamente.

## Arquivos e responsabilidades

- sistema.py: validação, interface, relatórios, atualização de status e CSV.
- busca_ordenacao.py: algoritmos manuais, independentes da interface.
- solicitacoes.csv: amostra fictícia.
- README.md, seção Desenvolvimento orientado: explicações, pseudocódigo e exemplos de mesa.
- testes/test_integracao.py: verificações automatizadas de desenvolvimento.
- testes/evidencias/verificacao_desenvolvimento.txt: registro da execução
  realizada neste ambiente, quando concluída.

O experimento, o artigo em Word/PDF e o roteiro do vídeo estão disponíveis.
Consulte documentacao/revisao_final.txt para as pendências da entrega.

## CSV e preservação dos dados

O CSV usa UTF-8, separador ponto e vírgula e o cabeçalho:

```text
codigo;data;tipo;descricao;prioridade;status;valor
```

O módulo csv cuida das aspas quando uma descrição contém ponto e vírgula.
Antes de carregar, o programa verifica o cabeçalho, os campos e a unicidade
dos códigos. Uma carga inválida não substitui a lista atual. Um arquivo
inválido na inicialização interrompe a abertura, sem sobrescrevê-lo.

A gravação usa um arquivo temporário no mesmo diretório e os.replace.
Cadastros e alterações de status só são confirmados em memória após salvar.
Recarregar o mesmo CSV não adiciona cópias dos registros.

O sistema é destinado a uso local por uma pessoa de cada vez. Não há
controle de concorrência entre duas instâncias. Mantenha uma cópia do CSV
antes de editar seus dados fora do programa. A gravação temporária reduz
o risco de arquivos parcialmente gravados e não substitui um backup.

## Busca e ordenação

As funções de busca retornam (posição, comparações). A posição começa em zero;
ausência é indicada por -1. No terminal, a posição é apresentada a partir de 1.

Uma comparação significa um código examinado, também chamado de sondagem.
Essa definição vale para todas as buscas, independentemente da quantidade de
operadores relacionais usados internamente.

A busca sequencial aceita qualquer ordem. As buscas binárias exigem ordem
crescente por código. A interface prepara uma cópia com Insertion Sort e
consulta o registro nessa mesma cópia. A posição retornada pela busca binária
não deve ser utilizada na lista original.

A ordenação não usa sorted() nem list.sort(). A opção 4 apenas apresenta
uma visualização; ela não muda a ordem gravada. Prioridades seguem
Baixa → Média → Alta e status seguem Pendente → Em andamento → Concluído.
Datas ISO são comparadas cronologicamente.

## Verificação e continuidade

Para repetir as verificações automatizadas:

```text
python -m unittest discover -s testes -v
```

Essas verificações usam pastas temporárias e não alteram a amostra.
O registro de desenvolvimento não substitui os testes manuais do grupo.

A Fase 3 incluirá a tabela com entradas, resultado esperado, resultado obtido
e situação, além das capturas feitas pelo grupo. Resultados ainda não
observados devem permanecer pendentes.

## Autoria e uso de IA

Esta implementação inicial e o guia foram produzidos com assistência de IA.
O grupo deve estudar, executar, compreender, revisar e adaptar o material,
registrando no artigo o uso efetivamente realizado, conforme as orientações
da disciplina. Autores, RA, ambiente real e evidências devem ser preenchidos
pelo grupo. Nenhuma autoria pessoal ou evidência de execução do grupo
foi presumida.

## Desenvolvimento orientado — Fase 2

Leia esta seção junto aos dois arquivos Python. O objetivo é compreender
as decisões e conseguir explicar o código durante a apresentação. Os
pseudocódigos abaixo descrevem a lógica; não são arquivos executáveis.

### 1. Representação de uma solicitação

Em memória, cada solicitação é um dicionário. A coleção é uma lista:

```python
{
    "codigo": 104,
    "data": "2026-11-20",
    "tipo": "Informática",
    "descricao": "Configurar impressora do setor fictício",
    "prioridade": "Média",
    "status": "Pendente",
    "valor": Decimal("150.00"),
}
```

Esse registro é um exemplo fictício. O nome técnico tipo representa a
categoria. codigo é inteiro, valor é Decimal, e os demais campos são textos.
A data em formato ISO facilita a ordenação cronológica. Não se deve ordenar
datas DD/MM/AAAA como textos: o dia seria comparado antes do ano.

Cada função recebe a lista de que precisa. Importar sistema.py não abre o
menu: a condição if __name__ == "__main__" inicia a interface apenas quando
o arquivo é executado diretamente.

### 2. Menu e tratamento de entradas

main() carrega os registros e mantém um laço até a opção de saída.

```text
TENTAR carregar todos os registros
SE o arquivo não existir:
    criar um CSV com cabeçalho
SE houver erro na abertura ou nos dados:
    informar o erro e encerrar sem sobrescrever o arquivo

REPETIR:
    mostrar opções e ler escolha
    SE escolha for sair:
        encerrar
    SENÃO:
        executar a função correspondente
    SE a operação falhar por entrada ou arquivo inválido:
        mostrar mensagem e retornar ao menu
```

As exceções esperadas são tratadas perto da interface. As funções de negócio
lançam ValueError para dados inválidos, permitindo que o menu informe o erro
sem fechar o programa. EOF e Ctrl+C encerram sem deixar um cadastro parcial.

escolher() mostra opções numeradas e repete a leitura até receber uma
alternativa válida. A função inteiro_positivo() é reutilizada no cadastro,
na pesquisa e na atualização de status.

### 3. Cadastro e validação

cadastrar() conversa com o usuário. adicionar_solicitacao() executa a regra
de negócio. Essa separação permite verificar o cadastro sem digitar no terminal.

```text
LER código e conferir se já existe
LER data, categoria, descrição, prioridade, status e valor
VALIDAR e normalizar os sete campos
SE algum campo for inválido:
    informar o problema; não inserir nada
CRIAR lista candidata com os registros atuais e o novo registro
SALVAR a lista candidata no CSV
SOMENTE após salvar, atualizar a lista em memória
CONFIRMAR o cadastro
```

O trecho central de adicionar_solicitacao() é:

```python
candidatos = registros + [novo]
salvar_csv(candidatos, caminho)
registros[:] = candidatos
```

A expressão registros + [novo] cria outra lista. Se salvar_csv() gerar erro,
a atribuição seguinte não acontece e os registros atuais continuam intactos.
A atribuição por fatia atualiza a lista que o menu já utiliza.

normalizar_registro() centraliza as regras para que tanto o cadastro quanto
o carregamento de CSV usem a mesma validação. validar_conjunto() também
impede códigos repetidos no conjunto completo.

O valor é criado a partir do texto: Decimal("10.50"). Evita-se Decimal(10.50),
pois o literal 10.50 passa primeiro por float. Os acumuladores ajustam a
precisão para preservar centavos mesmo em valores com muitos dígitos.

### 4. Listagem

listar() informa quando não existem registros. Quando há dados, percorre
a lista e chama exibir_registro() para mostrar todos os campos.

```text
SE a lista estiver vazia:
    mostrar mensagem
SENÃO:
    PARA cada solicitação:
        mostrar campos organizados
    mostrar a quantidade total
```

A listagem não altera os dados. A apresentação converte a data ISO para
DD/MM/AAAA e o valor para um texto com duas casas e vírgula decimal.

### 5. Busca sequencial

busca_sequencial() percorre um registro por vez. Não exige ordenação prévia.

```text
comparações ← 0
PARA cada posição da lista:
    comparações ← comparações + 1
    SE o código da posição for igual ao procurado:
        RETORNAR posição e comparações
RETORNAR -1 e comparações
```

Exemplo didático: na sequência [30, 10, 20], buscar 20 exige examinar três
códigos. A função retorna (2, 3), pois os índices Python começam em zero.
Esse exemplo de mesa não é resultado do experimento do grupo.

Em uma lista vazia, a função retorna (-1, 0). Quando o código não está
presente, todos os registros são examinados. O pior caso cresce
linearmente com o tamanho da lista: O(n).

### 6. Busca binária iterativa e recursiva

A busca binária exige que a mesma chave da pesquisa esteja ordenada.
Neste projeto, a chave é codigo, sempre em ordem crescente.

```text
início ← 0
fim ← tamanho da lista - 1
comparações ← 0
ENQUANTO início ≤ fim:
    meio ← parte inteira de (início + fim) / 2
    comparações ← comparações + 1
    SE código central = procurado:
        RETORNAR meio e comparações
    SE código central < procurado:
        início ← meio + 1
    SENÃO:
        fim ← meio - 1
RETORNAR -1 e comparações
```

Cada repetição descarta uma parte do intervalo. Na lista [10, 20, 30],
buscar 20 examina apenas o centro. Trata-se de outro exemplo didático.

A preparação usada na interface é:

```python
base = insertion_sort(registros, "codigo")
posicao, comparacoes = busca_binaria(base, codigo)
```

Se houver resultado, ele deve ser acessado em base[posicao]. Usar a mesma
posição na lista original poderia exibir outra solicitação.

Na versão recursiva, pesquisar(inicio, fim) chama a si mesma em um intervalo
menor. Há dois encerramentos:

- início > fim: caso base de ausência, retornando (-1, 0);
- código central igual ao procurado: sucesso, retornando (meio, 1).

Cada chamada acrescenta uma sondagem ao retorno da chamada seguinte.
A implementação passa índices, em vez de criar fatias da lista.

Com a lista pronta, o pior caso de ambas as versões é O(log n).
A versão recursiva também utiliza O(log n) de pilha de chamadas. Não há
verificação linear de ordenação dentro do algoritmo: o chamador deve
garantir essa precondição.

**Convenção de contagem:** uma comparação é um código examinado. Não se
contam individualmente os operadores == e <. Essa mesma regra foi mantida
na comparação experimental.

### 7. Ordenação manual: três métodos

Os três métodos comparam chaves e reposicionam registros. Nesta versão,
o método executável escolhido é o Insertion Sort.

**Bubble Sort — Bolha**

Compara vizinhos e os troca quando estão fora de ordem. A cada passagem
crescente, o maior elemento restante alcança o final da região examinada.

```text
PARA cada passagem:
    houve_troca ← falso
    PARA cada par de vizinhos ainda não fixados:
        SE vizinho esquerdo > vizinho direito:
            trocar os dois
            houve_troca ← verdadeiro
    SE não houve troca:
        encerrar
```

Para implementar, utilize dois laços e a atribuição a, b = b, a para trocar.
A variável houve_troca permite encerrar cedo quando os dados já estão
ordenados. Com essa melhoria, o melhor caso é O(n); o pior é O(n²).

**Selection Sort — Seleção**

Encontra o menor item da região ainda não ordenada e o troca com o primeiro
item dessa região.

```text
PARA cada posição de destino:
    posição_menor ← destino
    PARA cada posição posterior:
        SE chave atual < chave do menor:
            posição_menor ← posição atual
    trocar o elemento do destino com o da posição_menor
```

Para implementar, guarde o índice do menor e realize a troca ao final do
laço interno. O número de comparações cresce como O(n²), mesmo quando os
dados já estão ordenados. A versão usual com troca pode alterar a ordem
relativa de registros com chaves iguais.

**Insertion Sort — Inserção, implementado no projeto**

Mantém uma parte inicial ordenada e insere o próximo registro na posição
correta, deslocando os anteriores que estiverem fora de ordem.

```text
resultado ← cópia dos registros
PARA cada posição a partir da segunda:
    atual ← registro dessa posição
    anterior ← posição - 1
    ENQUANTO anterior existir e sua chave for maior que a de atual:
        deslocar o anterior uma posição para a direita
        anterior ← anterior - 1
    colocar atual na posição aberta
RETORNAR resultado
```

Na ordem decrescente, a condição compara se a chave anterior é menor.
Comparações estritas preservam a ordem relativa dos empates nos dois sentidos.

A implementação copia os dicionários planos. Assim, alterar um campo na
visualização devolvida também não modifica o registro original. As chaves
são calculadas antes dos deslocamentos para evitar normalizar textos
repetidamente.

| Método | Melhor caso | Pior caso | Observação |
|---|---|---|---|
| Bubble com encerramento antecipado | O(n) | O(n²) | Compara vizinhos. |
| Selection usual | O(n²) | O(n²) | Seleciona um extremo a cada passagem. |
| Insertion | O(n) | O(n²) | Aproveita uma parte inicial ordenada. |

Os custos da tabela descrevem as operações dos algoritmos. Nesta implementação,
preservar a entrada e armazenar chaves exige O(n) de memória adicional.

Para prioridades, a chave numérica segue Baixa → Média → Alta. Para status,
segue Pendente → Em andamento → Concluído. Categoria e descrição são comparadas
sem diferença de letras maiúsculas ou acentos.

### 8. Relatórios e melhoria da Sprint 2

calcular_relatorio() separa o cálculo da impressão. Isso permite conferir
os indicadores diretamente em verificações automatizadas.

```text
INICIAR contadores e acumuladores
PARA cada solicitação:
    incrementar quantidade geral
    incrementar contador do status e da prioridade
    acumular valor
    atualizar maior e menor
SE houver registros:
    média ← total / quantidade
SENÃO:
    média, maior e menor ← sem valor aplicável
RETORNAR indicadores
```

A média inclui as solicitações cujo valor é zero. No terminal, a média
é arredondada para duas casas com ROUND_HALF_UP apenas na apresentação.

A melhoria escolhida, calcular_por_categoria(), usa um dicionário de grupos.
Cada categoria contém quantidade e total:

```text
INICIAR quantidade zero e total zero para cada categoria
PARA cada registro:
    identificar sua categoria
    incrementar a quantidade do grupo
    somar seu valor ao total do grupo
EXIBIR cada categoria, inclusive as que permaneceram com zero
```

A alternativa de desfazer cadastro empregaria uma pilha: append() registra
a ação e pop() retira a última. Seria necessário remover pelo código,
salvar a lista candidata e só então atualizar a memória e o histórico.
Ela não foi escolhida para esta versão.

### 9. Atualização de status

A opção 7 localiza a solicitação pelo código, mostra seu estado atual e
permite escolher outro status válido.

```text
LOCALIZAR a solicitação pelo código
SE não existir:
    informar e interromper a operação
LER novo status
CRIAR cópia candidata dos registros
ALTERAR o status na cópia
SALVAR a cópia
ATUALIZAR a lista em memória
```

A mesma regra de persistir antes de confirmar evita que a interface anuncie
uma alteração que não foi gravada. As transições entre os três estados
são livres, conforme a regra definida no planejamento.

### 10. Persistência CSV

carregar_csv() lê com csv.DictReader, confere o cabeçalho e valida cada linha.
Somente depois da leitura completa devolve a nova lista. A interface usa:

```python
novos = carregar_csv(caminho, permitir_ausente=False)
registros[:] = novos
```

O conteúdo carregado substitui a lista; ele não é acrescentado. Assim,
carregar duas vezes não duplica registros.

salvar_csv() também valida o conjunto. Grava em um arquivo temporário,
fecha esse arquivo e o substitui com os.replace(). Fechar antes da
substituição é necessário para o fluxo utilizado no Windows.

Ao iniciar pela primeira vez, a ausência do CSV permite criar uma base vazia.
Na opção de recarregar, um arquivo que desapareceu é tratado como erro:
os registros atuais não são apagados.

### 11. O que esta fase demonstrou e o que vem depois

Foram executadas 22 verificações automatizadas de desenvolvimento neste
ambiente, com Python 3.12.14 no Windows, e todas passaram. O registro integral
está em testes/evidencias/verificacao_desenvolvimento.txt.

O conjunto inclui a execução do programa em subprocessos, cadastro e
recuperação em outro processo, entradas inválidas, lista vazia, relatórios,
buscas, ordenação e falhas simuladas na substituição do arquivo.
Os arquivos usados nessas verificações são temporários.

Esse resultado pertence à verificação técnica realizada pelo assistente.
A Fase 3 foi documentada posteriormente com 24 casos: 15 confirmados pelo
usuário e nove executados pelo assistente em cópia. Uma captura manual foi
recebida e conferida; os registros assistidos estão em TXT e CSV. A auditoria
reexecutou os 22 métodos em Python 3.13.3, com aprovação, conforme
testes/evidencias/verificacao_final_2026-11-22.txt.

O experimento de 100, 1.000 e 10.000 registros foi realizado na Fase 4.
Os resultados estão em documentacao/resultados_experimento.csv.

Na interface atual, cada busca binária prepara uma cópia com Insertion Sort.
Por isso, o custo total de uma consulta inclui ordenação, cópia e busca:
comparar somente sondagens não prova que toda a operação foi mais rápida.
O pior caso de preparação é O(n²). Uma melhoria futura seria reutilizar
uma base ordenada e atualizá-la quando os dados mudassem.

### 12. Primeira execução do estudante

1. Execute python sistema.py.
2. Escolha 2 para conferir os seis exemplos fictícios.
3. Escolha 3, informe o código 104 e selecione cada método em consultas
   separadas, observando o mesmo registro encontrado.
4. Escolha 4 e experimente prioridade crescente e decrescente.
5. Escolha 5 e 6 para conhecer os relatórios.
6. Saia com 0.
7. Para praticar cadastro e atualização sem alterar os exemplos, execute
   python sistema.py --arquivo pratica.csv.
8. Informe ao orientador se o menu abriu e se ocorreu algum erro.
   Copie a mensagem completa caso a execução falhe.

Essa sequência serve para familiarização. Os casos formais da Fase 3 já
estão registrados em testes/plano_testes.xlsx, com origem das evidências.

## Fase 4 — Experimento de desempenho

O experimento foi executado pelo assistente neste computador e reproduzido
em uma segunda execução do mesmo protocolo. Os dois CSVs de resultados
foram idênticos entre as execuções. As médias também foram recalculadas
a partir das 300 consultas pareadas. Os dois algoritmos localizaram
corretamente todos os alvos: 600 execuções de busca por experimento.

Os resultados abaixo são observados; não são exemplos preenchidos por hipótese.
Cada número representa a média de códigos examinados por pesquisa.

| Registros | Busca sequencial | Busca binária |
|---|---:|---:|
| 100 | 50,50 | 5,80 |
| 1.000 | 493,60 | 9,09 |
| 10.000 | 5.345,90 | 12,28 |

### Como reproduzir

Na pasta que contém experimento.py:

```text
python experimento.py
```

O código usa somente a biblioteca padrão e importa as duas funções de
busca de busca_ordenacao.py. Ele não lê nem altera a base de solicitações.

### Procedimento e pseudocódigo

O protocolo chama random.seed(42) uma vez e processa os tamanhos na ordem
100, 1.000 e 10.000. Para cada tamanho, chama shuffle e depois sample:

```text
DEFINIR semente 42
PARA n em 100, 1000, 10000:
    gerar registros com códigos de 1 até n, em ordem crescente
    criar uma cópia e embaralhar essa cópia
    sortear 100 códigos presentes, sem repetição
    zerar os acumuladores de comparações
    PARA cada código sorteado:
        pesquisar na cópia embaralhada pela busca sequencial
        pesquisar na base crescente pela busca binária iterativa
        conferir se os dois resultados localizam o código correto
        registrar posições e contagens
        acumular as contagens de cada busca
    dividir cada acumulador por 100
    registrar as médias
```

A base de 100 registros é consultada integralmente; nas demais, são consultados
100 códigos de cada conjunto. As posições do CSV de detalhes são índices
Python, a partir de zero, na lista usada por cada busca.

### Interpretação e limites

A média sequencial cresceu bastante com o tamanho da lista; a binária
cresceu de forma mais lenta. A análise completa e as razões calculadas
a partir dos resultados reais estão em analise_experimento.txt.

A binária recebe uma base gerada diretamente em ordem crescente.
Este estudo compara sondagens das buscas. Não mede tempo de execução
nem inclui o custo de ordenar e copiar a base.

No menu do sistema, Insertion Sort prepara uma cópia a cada busca binária.
Seu pior caso é O(n²), além da memória O(n) da cópia. Portanto, a redução
de sondagens não demonstra, por si só, menor tempo total da consulta.

A amostra inclui somente alvos existentes e uma semente por tamanho.
Ausências são cobertas pelos testes funcionais da Fase 3.
Não foram estimados intervalos de confiança nem feito um estudo de tempo.

### Arquivos gerados

- documentacao/resultados_experimento.csv: três linhas de médias.
- documentacao/detalhes_experimento.csv: as 300 consultas pareadas.
- documentacao/metadados_experimento.json: ambiente, alvos, ordens e hashes.
- documentacao/verificacao_reproducibilidade.json: conferências efetuadas.
- documentacao/execucao_experimento.txt: saída real da execução.
- documentacao/analise_experimento.txt: protocolo, interpretação e limitações.
- documentacao/grafico_comparacoes.png e .svg: gráfico e versão vetorial.
- documentacao/resultados_experimento.xlsx: tabela numérica e gráfico.

O gráfico principal usa eixo linear iniciado em zero e duas séries de colunas.
Um painel separado amplia a busca binária, que ficaria quase invisível
na escala compartilhada. A planilha contém uma imagem estática do gráfico
correspondente aos resultados executados.

### Regeneração opcional do gráfico

Os gráficos prontos acompanham o projeto. Para regenerá-los, o arquivo
grafico_experimento.py utiliza Matplotlib. Essa dependência é separada do
sistema e do experimento numérico. A versão usada está registrada em
metadados_grafico.json e em requirements_grafico.txt.

Com essa dependência disponível no Python escolhido:

```text
python grafico_experimento.py
```

A Fase 4 está executada, e seus resultados foram incorporados ao artigo.


## Fase 6 — Roteiro do vídeo

Consulte documentacao/roteiro_video.txt. O percurso foi conferido em uma execução
automatizada da cópia de demonstração, preservando a base original.
O roteiro prevê falas de todos os integrantes com a câmera ligada e registra
os resultados reais. A duração deve ser confirmada em um ensaio cronometrado.

## Fase 7 — Revisão final

A revisão consolidada está em documentacao/revisao_final.txt. A conferência
técnica aprovou os 22 métodos automatizados; os 24 casos funcionais e o
experimento mantêm a origem das evidências identificada. As duas contagens
de testes se sobrepõem e não devem ser somadas como observações independentes.

O artigo foi ajustado para 19 páginas, incluindo dez de desenvolvimento e
duas de considerações finais. O anexo ZIP foi atualizado e validado.
Os campos [PREENCHER] continuam no artigo conforme solicitado; o checklist
indica quais devem ser resolvidos para a entrega.

