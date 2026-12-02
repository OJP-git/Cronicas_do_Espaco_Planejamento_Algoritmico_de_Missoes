# Crônicas do Espaço: Planejamento Algorítmico de Missões

**Projeto:** Sistema de Gerenciamento, Busca e Planejamento de Missões Espaciais  
**Disciplina:** Estruturas de Dados Avançadas e Algoritmos  

---

## 1. Fonte de Dados (API)

* **Nome da API:** The Solar System OpenData API
* **Endereço Base:** `https://api.le-systeme-solaire.net/`
* **Justificativa da Escolha:** A API disponibiliza um acervo real, científico e estruturado sobre corpos celestes (planetas, luas, asteroides, cometas e estrelas), contendo atributos físicos e orbitais essenciais que viabilizam buscas exatas e por prefixo, cálculo de custos/benefícios para otimização de rotas e uma base textual diversa para experimentos de compressão de telemetria.
* **Endpoint Utilizado:**
  * `GET /rest/bodies/`: Obtém a lista completa dos corpos celestes registrados e seus respectivos metadados.

### Exemplo de Requisição HTTP

```http
GET [https://api.le-systeme-solaire.net/rest/bodies/](https://api.le-systeme-solaire.net/rest/bodies/)
Authorization: Bearer <TOKEN>
```

### Estrutura dos Dados Retornados (JSON)

* `bodies`: Coleção principal contendo os objetos JSON dos corpos catalogados.
  * `id` (`str`): Identificador textual único do corpo celeste.
  * `englishName` (`str`): Nome do corpo celeste em inglês (chave primária adotada na aplicação).
  * `bodyType` (`str`): Classificação astronômica (`Planet`, `Dwarf Planet`, `Moon`, `Asteroid`, `Comet`, `Star`), utilizada no cálculo de tempo e benefício da missão.
  * `escape` (`float`): Velocidade de escape em m/s, utilizada no cálculo de dificuldade/custo de combustível.
  * `semimajorAxis` (`int` ou `float`): Semieixo maior orbital em km, utilizado no cálculo de custo.
  * `isPlanet` (`bool`): Indicador booleano de planeta principal.
  * `mass` (`dict`): Objeto aninhado com `massValue` (`float`) e `massExponent` (`int`).
  * `vol` (`dict`): Objeto aninhado com `volValue` (`float`) e `volExponent` (`int`).
  * `gravity` (`float`): Aceleração da gravidade superficial em m/s².
  * `moons` (`list` ou `None`): Lista de dicionários contendo referências às luas orbitantes (usada na exibição e na pontuação de benefício científico).

```json
{
  "id": "lune",
  "name": "La Lune",
  "englishName": "Moon",
  "isPlanet": false,
  "moons": null,
  "semimajorAxis": 384400,
  "perihelion": 363300,
  "aphelion": 405500,
  "eccentricity": 0.0549,
  "inclination": 5.145,
  "mass": {"massValue": 7.346, "massExponent": 22},
  "vol": {"volValue": 2.1968, "volExponent": 10},
  "density": 3.344,
  "gravity": 1.62,
  "escape": 2380.0,
  "meanRadius": 1737.0,
  "bodyType": "Moon"
}
```

---

## 2. Arquitetura e Modelagem do Sistema

O projeto foi organizado de forma modular em múltiplos arquivos para separar responsabilidades entre estruturas de dados e lógica de negócio:

* `Cronicas_do_espaco.py`: Módulo principal contendo o consumo da API, a `HashTable`, a compressão de Huffman, a interface interativa de busca e o otimizador de missões por Programação Dinâmica.
* `b_tree.py`: Implementação da Árvore B (`B_Key`, `B_Node`, `B_Tree`) utilizada no tratamento de colisões da tabela hash.
* `trie.py`: Implementação da Árvore de Prefixos (`Trie_Node`) utilizada para busca por prefixo e autocompletar nomes de corpos celestes.
* `topico5AED2.py`: Módulo de grafos responsável pela modelagem da rede espacial (`criar_grafo`) e busca de menor caminho heurístico com o algoritmo A* (`menor_caminho_a_estrela`).

### Representação e Decisões de Projeto

* **Desacoplamento de Armazenamento:** A antiga classe `HashNode` (lista encadeada) foi removida. Os registros passam a ser encapsulados em pares `B_Key(key, content)` internamente na tabela hash, e o método `procura(nome)` retorna diretamente o `content` armazenado (dicionário do corpo celeste ou `Huffman_node`), isolando os módulos consumidores da estrutura interna da hash.
* **Atributos Utilizados:**
  * Chave primária (Hash e Trie): `englishName`.
  * Exibição ao usuário: `englishName`, `mass`, `vol`, `moons`.
  * Otimização de missão (DP): `escape`, `semimajorAxis`, `bodyType`, `moons`.
* **Consumo Dinâmico (Nível 1):** A requisição HTTP `GET` é executada na inicialização, populando simultaneamente a `HashTable`, a `Trie` e a tabela de frequências para compressão de telemetria.
* **Restrição a Estruturas Nativas:** Não foram utilizados dicionários (`dict`) nem conjuntos (`set`) nativos para a indexação principal, contagem de frequências de caracteres ou armazenamento de filhos na Trie.

---

## 3. Estrutura de Dados: Tabela Hash Híbrida com Árvore B

* **Estrutura Escolhida:** Tabela Hash com tratamento de colisões por **Árvore B sob demanda** (ordem configurável, padrão `ordem_b = 6`).
* **Funcionamento Híbrido (3 Estados por Bucket):**
  1. **Vazio (`None`):** O índice não possui elementos.
  2. **Elemento Único (`B_Key`):** Na primeira inserção no índice, o par `(chave, conteúdo)` é armazenado diretamente sem alocar uma árvore, economizando memória.
  3. **Colisão (`B_Tree`):** Ao ocorrer uma colisão em um índice ocupado por um `B_Key`, o índice é promovido dinamicamente para uma `B_Tree`, que absorve o elemento existente e o novo registro. Inserções futuras no mesmo índice são delegadas diretamente à árvore.
* **Implementação da Árvore B (`b_tree.py`):**
  * **Busca Binária Interna:** Utiliza `bisect_left` com função extratora (`key=lambda k: k.key`) para localizar chaves e pontos de inserção dentro dos nós em $O(\log m)$.
  * **Balanceamento Pós-Inserção (*Bottom-Up Split*):** Quando um nó atinge `len(node.keys) >= self.ordem`, a chave mediana é promovida ao nó pai (ou gera uma nova raiz), mantendo a árvore perfeitamente balanceada.
  * **Percurso Gerador (`iterar`):** Implementado com `yield from` (percurso *in-order*), permite extrair todos os pares `B_Key` contidos nas árvores durante o *rehashing* (`dobra_tamanho`) e na conversão para vetor (`transforma_em_vetor`).
* **Justificativa da Escolha:** Substituir listas encadeadas por Árvores B sob demanda elimina a degradação linear em índices congestionados sem pagar o custo de memória de instanciar árvores em *buckets* com apenas um elemento.
* **Instrumentação e Métricas Rastreadas:** Total de colisões (`colisoes`), fator de carga (`num_corpos / size`), capacidade do vetor (`size`) e total de elementos distintos (`num_corpos`).

### Complexidade das Operações (Tabela Hash + Árvore B)

| Operação | Caso Médio | Pior Caso (com $k$ colisões no bucket) |
| :--- | :--- | :--- |
| **Busca (`procura`)** | $O(1)$ | $O(\log k)$ — limite superior $O(\log n)$ |
| **Inserção (`add`)** | $O(1)$ amortizado | $O(\log k)$ sem *rehash* / $O(n)$ isolado no *rehash* |
| **Rehashing (`dobra_tamanho`)** | — | $O(n)$ isolado |

---

## 4. Análise de Complexidade Amortizada

A inserção individual na `HashTable` possui um pior caso isolado de $O(n)$ quando o fator de carga atinge `0.5` e dispara `dobra_tamanho()`. A migração percorre todos os $m$ elementos existentes — tanto `B_Key` isolados quanto os elementos extraídos via `B_Tree.iterar()`, que visita cada chave exatamente uma vez em $O(m)$ total.

### Aplicação do Método Contábil (*Accounting Method*)

1. Sob hipótese de dispersão uniforme com fator de carga limitado a $0.5$, o tamanho esperado de cada *bucket* é $O(1)$, definindo o custo real de uma inserção sem redimensionamento como $1$ unidade.
2. Atribui-se um custo amortizado de **$3$ créditos** a cada inserção:
   * $1$ crédito paga o custo real da inserção corrente.
   * $1$ crédito fica reservado no elemento recém-inserido para sua futura realocação.
   * $1$ crédito subsidia a realocação de um elemento antigo que já consumiu seu crédito no *rehash* anterior.
3. Ao atingir $m$ elementos e disparar a duplicação da tabela, ocorreram pelo menos $m/2$ inserções desde o último redimensionamento, acumulando no mínimo $2 \times (m/2) = m$ créditos.
4. Esse saldo cobre integralmente o custo real $m$ de extrair e reinserir os elementos na nova tabela sem saldo negativo.

Logo, qualquer sequência de $n$ inserções tem custo total limitado superiormente por $3n$, mantendo o custo amortizado em **$O(1)$ por inserção**.

---

## 5. Estrutura de Dados: Árvore de Prefixos (Trie)

* **Estrutura Escolhida:** Trie implementada em `trie.py` por meio da classe `Trie_Node`, utilizando duas listas paralelas (`lista_filhos_char` e `lista_filhos`) em vez de dicionários nativos do Python.
* **Papel no Sistema:** Complementar a `HashTable` na interface de consulta. Enquanto a tabela hash exige correspondência exata da chave, a Trie habilita **busca por prefixo e autocompletar** sobre os nomes dos corpos celestes (`englishName`).
* **Operações Implementadas:**
  * `addWord(word)`: Insere caractere por caractere a partir da raiz e marca `isFinal = True` no nó terminal.
  * `searchWord(word)`: Verifica a existência exata de uma palavra na árvore.
  * `removeWord(word)` / `removeChars(word)`: Remove uma palavra realizando poda recursiva *bottom-up* apenas nos nós que não são finais e não possuem outros filhos (`len(self.lista_filhos) == 0 and not self.isFinal`).
  * `searchPrefix(prefix)` / `_coletar_palavras(...)`: Navega até o nó correspondente ao último caractere do prefixo e coleta todas as palavras completas da subárvore.
* **Fluxo de Integração na Busca:** Caso `tabela.procura(entrada)` retorne `None`, o sistema consulta `arvore_trie.searchPrefix(entrada)`. Se houver exatamente 1 sugestão, realiza o autocompletar automático e recupera os dados na `HashTable`; se houver múltiplas sugestões, exibe até 10 correspondências ao usuário.
* **Complexidade:** Inserção e busca exata em $O(L \cdot |\Sigma|)$ no pior caso (onde $L$ é o comprimento da palavra e $|\Sigma|$ o tamanho do alfabeto, devido à busca linear em `lista_filhos_char`); busca por prefixo em $O(L \cdot |\Sigma| + M)$, onde $M$ é o total de caracteres coletados nas sugestões.

---

## 6. Algoritmo Guloso: Compressão de Huffman

* **Problema:** Comunicação Interplanetária e Telemetria (compressão sem perdas do payload JSON bruto retornado pela API).
* **Refinamento Estrutural:** Em `conta_frequencia`, a `hash_caracteres` (instância da própria `HashTable` com Árvore B) passou a armazenar diretamente o objeto `Huffman_node` como `content`. Isso elimina a necessidade de manter listas paralelas sincronizadas, permitindo incrementar `no.freq` diretamente no nó que comporá a árvore.
* **Critério Guloso:** A cada iteração, os dois nós de menor frequência são removidos da extremidade da lista ordenada decrescentemente (`pop()`), combinados em um novo nó interno cuja frequência é a soma das frequências dos filhos, e reinseridos na posição ordenada via `reordena()`. Essa escolha local ótima gera códigos binários livres de prefixo que minimizam o comprimento médio ponderado da mensagem.
* **Etapas Implementadas:**
  1. Contagem de frequência dos caracteres do texto bruto via `conta_frequencia` na `HashTable`.
  2. Extração dos pares `B_Key` via `transforma_em_vetor` e ordenação decrescente por `item.content.freq` (`ordena_decrescente`).
  3. Construção da árvore binária em `monta_arvore`.
  4. Geração recursiva dos códigos binários (`0` para esquerda, `1` para direita) em `gera_codigo`.
  5. Cálculo do fator de compressão (`bits_originais / bits_comprimidos`) em `calcula_compressao`.

---

## 7. Programação Dinâmica: Planejamento de Missões (Mochila 0/1 Multidimensional)

* **Problema:** Selecionar o subconjunto ótimo de corpos celestes visitáveis (entre os pesquisados pelo usuário em `nos_missao`) que **maximize o benefício científico total** respeitando simultaneamente dois recursos finitos: **combustível disponível ($F$)** e **tempo máximo ($T$)**.
* **Modelagem das Métricas:**
  * **Normalização (`normalizar`):** Escala *min-max* para o intervalo $[0, 1]$.
  * **Custo de Combustível (`calcular_custos`):** Combina velocidade de escape normalizada (peso $0.7$) e semieixo maior normalizado (peso $0.3$), mapeados para a faixa $[100, 1000]$. Na ausência de algum atributo numérico, assume-se dificuldade máxima ($1.0$).
  * **Tempo de Missão (`calcular_tempos`):** Mapeado conforme `bodyType` (`Asteroid`: 5, `Comet`: 7, `Moon`: 10, `Dwarf Planet`: 12, `Planet`: 15, `Star`: 20; padrão 15).
  * **Benefício Científico (`calcular_beneficios`):** Combina pontuação por `bodyType` (peso $0.7$) com pontuação proporcional ao número de luas orbitantes, limitada a 100 pontos (`min(len(luas) * 10, 100)`, peso $0.3$).
* **Formulação da Recorrência:**
  Define-se $dp[i][f][t]$ como o maior benefício alcançável considerando os primeiros $i$ corpos celestes, com até $f$ unidades de combustível e $t$ unidades de tempo:

$$
dp[i][f][t] = \max\Big(dp[i-1][f][t],\; dp[i-1][f - c_i][t - \tau_i] + b_i\Big) \quad \text{se } f \ge c_i \text{ e } t \ge \tau_i
$$

  Caso contrário, $dp[i][f][t] = dp[i-1][f][t]$.
* **Reconstrução da Solução:** Após o preenchimento da matriz tridimensional, o algoritmo percorre de $i = n$ até $1$ verificando onde $dp[i][f][t] \neq dp[i-1][f][t]$ para recuperar exatamente os corpos selecionados e subtrair seus custos $c_i$ e tempos $\tau_i$.
* **Complexidade:** Tempo e espaço de **$O(n \cdot F \cdot T)$**, onde $n$ é o número de corpos candidatos, $F$ o combustível disponível e $T$ o tempo máximo.

---

## 8. Grafos e Roteamento Espacial (Algoritmo A*)

* **Integração (`mapa_estelar.py`):** A partir do vetor completo de corpos celestes extraído da tabela hash (`nos_geral = transforma_em_vetor(tabela)`), o sistema constrói o grafo espacial (`criar_grafo`) e executa a busca heurística A* (`menor_caminho_a_estrela`) para determinar a rota de menor custo entre dois corpos de referência (ex.: `"Earth"` até `"Neptune"`), exibindo a sequência ótima de transição entre os corpos celestes.
## 9. Alterações em Relação à Parte 1

| Componente | Parte 1 | Versão Atual |
| :--- | :--- | :--- |
| **Colisões na `HashTable`** | Encadeamento externo com lista ligada (`HashNode` / `.next`), pior caso $O(n)$. | Arquitetura híbrida com **Árvore B sob demanda** (`None` $\rightarrow$ `B_Key` $\rightarrow$ `B_Tree`), reduzindo o pior caso de busca por *bucket* para $O(\log k)$. |
| **Rehashing e Extração** | Percurso linear por ponteiros `pointer = pointer.next`. | Checagem de tipo (`B_Key` vs. `B_Tree`) com percurso gerador *in-order* (`B_Tree.iterar()` usando `yield from`). |
| **Interface de `procura()`** | Retornava o nó interno `HashNode` (expondo `.nome` e `.dados`). | Desacoplada: retorna diretamente o `content` armazenado (dicionário do corpo celeste ou `Huffman_node`). |
| **Compressão de Huffman** | `hash_caracteres` armazenava inteiros e dependia de uma lista paralela sincronizada de nós. | `hash_caracteres` armazena diretamente objetos `Huffman_node` como `content`, atualizando `no.freq` in-place e simplificando `monta_arvore`. |
| **Busca de Corpos Celestes** | Apenas busca exata por `englishName` na `HashTable`. | Integração com **Trie (`trie.py`)** para busca por prefixo, listagem de sugestões e autocompletar automático. |
| **Planejamento de Missões** | Não implementado. | Adicionada **Programação Dinâmica** (Mochila 0/1 tridimensional em `planejar_missao`) otimizando benefício sob restrições de combustível e tempo. |
| **Roteamento Espacial** | Não implementado. | Integração com módulo de **Grafos e algoritmo A*** (`topico5AED2.py`) para cálculo de menor caminho entre corpos celestes. |
| **Organização do Código** | Script monolítico único. | Modularizado em `Cronicas_do_espaco.py`, `b_tree.py`, `trie.py` e `topico5AED2.py`. |
