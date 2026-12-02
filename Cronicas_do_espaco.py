import requests
import b_tree
from mapa_estelar import *
import trie

def normalizar(valor, valores):
        if not valores:
            return 0

        minimo = min(valores)
        maximo = max(valores)

        if maximo == minimo:
            return 0

        return (valor - minimo) / (maximo - minimo)

def calcular_custos(nos):
    valores_escape = []
    valores_orbita = []

    for no in nos:
        dados = no

        escape = dados.get("escape")
        orbita = dados.get("semimajorAxis")

        if isinstance(escape, (int, float)) and escape >= 0:
            valores_escape.append(escape)

        if isinstance(orbita, (int, float)) and orbita >= 0:
            valores_orbita.append(orbita)

    custos = {}

    for no in nos:
        dados = no
        escape = dados.get("escape")
        orbita = dados.get("semimajorAxis")

        # Quando um atributo não existe, usa o maior valor de dificuldade.
        if not isinstance(escape, (int, float)) or not isinstance(orbita, (int, float)):
            dificuldade = 1
        else:
            escape_norm = normalizar(escape, valores_escape)
            orbita_norm = normalizar(orbita, valores_orbita)
            dificuldade = 0.7 * escape_norm + 0.3 * orbita_norm

        custos[no.get("englishName")] = round(100 + 900 * dificuldade)

    return custos

def calcular_tempos(nos):

    tempos_por_tipo = {
        "Asteroid": 5,
        "Comet": 7,
        "Moon": 10,
        "Dwarf Planet": 12,
        "Planet": 15,
        "Star": 20
    }

    tempos = {}

    for no in nos:
        tipo = no.get("bodyType", "")
        tempos[no.get("englishName")] = tempos_por_tipo.get(tipo, 15)

    return tempos

def calcular_beneficios(nos):

    pontos_por_tipo = {
        "Planet": 100,
        "Dwarf Planet": 85,
        "Moon": 80,
        "Asteroid": 70,
        "Comet": 75,
        "Star": 90
    }

    beneficios = {}

    for no in nos:
        dados = no
        tipo = dados.get("bodyType", "")

        pontos_tipo = pontos_por_tipo.get(tipo, 60)
        luas = dados.get("moons") or []
        pontos_luas = min(len(luas) * 10, 100)

        beneficio = 0.7 * pontos_tipo + 0.3 * pontos_luas
        beneficios[no.get("englishName")] = round(beneficio, 2)

    return beneficios

def planejar_missao(nos, combustivel_disponivel, tempo_maximo=100):

    if not nos:
        return []

    custos = calcular_custos(nos)
    beneficios = calcular_beneficios(nos)
    tempos = calcular_tempos(nos)

    n = len(nos)
    F = int(combustivel_disponivel)
    T = int(tempo_maximo)

    # dp[i][f][t] guarda o maior benefício usando os primeiros i corpos,
    # com até f unidades de combustível e até t unidades de tempo.
    dp = []

    for i in range(n + 1):
        linhas = []

        for f in range(F + 1):
            linha_tempos = [0] * (T + 1)
            linhas.append(linha_tempos)

        dp.append(linhas)

    # Preenche a tabela da mochila 0/1 com duas restrições.
    for i in range(1, n + 1):
        no = nos[i - 1]
        nome = no.get("englishName")

        custo = int(custos[nome])
        beneficio = beneficios[nome]
        tempo = int(tempos[nome])

        for f in range(F + 1):
            for t in range(T + 1):
                # Primeira possibilidade: não selecionar este corpo.
                dp[i][f][t] = dp[i - 1][f][t]

                # Segunda possibilidade: selecionar, se couber nos limites.
                if f >= custo and t >= tempo:
                    valor_com_corpo = (
                        dp[i - 1][f - custo][t - tempo] + beneficio
                    )
                    dp[i][f][t] = max(dp[i][f][t], valor_com_corpo)

    # Reconstrói a solução: identifica quais corpos formaram o melhor valor.
    selecionados = []
    f = F
    t = T

    for i in range(n, 0, -1):
        if dp[i][f][t] != dp[i - 1][f][t]:
            no = nos[i - 1]
            selecionados.append(no)
            f -= int(custos[no.get("englishName")])
            t -= int(tempos[no.get("englishName")])

    selecionados.reverse()
    return selecionados




class HashTable:
    def __init__(self, ordem_b=6):
        self.size = 64
        self.ordem_b = ordem_b
        self.num_corpos = 0
        self.tabela = [None] * self.size
        self.colisoes = 0

    def calcula_hash(self, nome_planeta):
        return abs(hash(nome_planeta)) % self.size

    def dobra_tamanho(self):
        tabela_antiga = self.tabela

        self.size *= 2
        self.tabela = [None] * self.size
        self.num_corpos = 0
        self.colisoes = 0

        for item in tabela_antiga:
            if isinstance(item, b_tree.B_Key):
                self.add(item.key, item.content)
            elif isinstance(item, b_tree.B_Tree):
                for b_key in item.iterar():
                    self.add(b_key.key, b_key.content)

    def add(self, nome, dados):
        fator_carga = self.num_corpos / self.size
        if fator_carga >= 0.5:
            self.dobra_tamanho()

        indice = self.calcula_hash(nome)
        atual = self.tabela[indice]

        if atual is None:
            self.tabela[indice] = b_tree.B_Key(nome, dados)
            self.num_corpos += 1

        elif isinstance(atual, b_tree.B_Key):
            if atual.key == nome:
                atual.content = dados
            else:
                self.colisoes += 1
                arvore = b_tree.B_Tree(self.ordem_b)
                arvore.add_key(atual.key, atual.content)
                arvore.add_key(nome, dados)
                self.tabela[indice] = arvore
                self.num_corpos += 1

        else:
            if atual.search(nome) is None:
                self.colisoes += 1
                self.num_corpos += 1
            atual.add_key(nome, dados)

    def procura(self, nome):
        indice = self.calcula_hash(nome)
        atual = self.tabela[indice]

        if atual is None:
            return None

        if isinstance(atual, b_tree.B_Key):
            return atual.content if atual.key == nome else None

        return atual.search(nome)

def calcula_compressao(texto_bruto, codigo_huffman, vetor_caracteres):
    total_caracteres = len(texto_bruto)
    bits_originais = total_caracteres * 8

    bits_comprimidos = 0
    for no in vetor_caracteres:
        caractere = no.key
        frequencia = no.content.freq
        tamanho_codigo = len(codigo_huffman[caractere])
        bits_comprimidos += frequencia * tamanho_codigo

    porcentagem_economia = bits_originais / bits_comprimidos
    print(f"A economia foi de : {porcentagem_economia:.2f}x")




class Huffman_node:
    def __init__(self, char, freq, left, right):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right

def transforma_em_vetor(hash_table):
    vetor = []
    for item in hash_table.tabela:
        if isinstance(item, b_tree.B_Key):
            vetor.append(item)
        elif isinstance(item, b_tree.B_Tree):
            for b_key in item.iterar():
                vetor.append(b_key)
    return vetor


def conta_frequencia(string, hash_table, nodes_arr):
    for chares in string:
        no = hash_table.procura(chares)
        if no is not None:
            no.freq += 1  # ajuste para o nome do atributo de frequência do seu Huffman_node
        else:
            novo = Huffman_node(chares, 1, None, None)  # ajuste a ordem dos parâmetros do seu __init__
            nodes_arr.append(novo)
            hash_table.add(chares, novo)

def pegaInt(item):
    return item.content.freq

def ordena_decrescente(vetor):
    vetor = sorted(
        vetor,
        key=pegaInt,
        reverse=True
    )
    return vetor

def reordena(nodes_arr):
    i = len(nodes_arr) - 2
    n = len(nodes_arr) - 1

    while i >= 0 and nodes_arr[n].freq > nodes_arr[i].freq:
        m = nodes_arr[n]
        nodes_arr[n] = nodes_arr[i]
        nodes_arr[i] = m
        i = i - 1
        n = n - 1

    return


def monta_arvore(freqDict):
    nodes_arr = [i.content for i in freqDict]

    for no in nodes_arr:
        print(f"{no.char}: {no.freq}")

    while len(nodes_arr) > 1:
        dir_no = nodes_arr.pop()
        esq_no = nodes_arr.pop()
        new = Huffman_node(None, dir_no.freq + esq_no.freq, dir_no, esq_no)
        nodes_arr.append(new)
        reordena(nodes_arr)

    return nodes_arr[0]

def gera_codigo(no, caminho, codigos):
    if no == None:
        return
    elif no.char != None:
        if caminho:
            codigos[no.char] = caminho
        else:
            codigos[no.char] = "0"
        return
    gera_codigo(no.left, caminho + "0", codigos)
    gera_codigo(no.right, caminho + "1", codigos)


url = "https://api.le-systeme-solaire.net/rest/bodies/"

headers = {
    "Authorization":"Bearer 151ebbcc-8737-402d-9b7d-23fb3abdffb8"
}

response = requests.get(url, headers=headers)

tabela = HashTable()

arvore_trie = trie.Trie_Node("", False)

if response.status_code == 200:

    dados = response.json()

    lista_de_corpos = dados.get("bodies", [])

    nodes_arr = []
    for corpo in lista_de_corpos:
        nome = corpo.get('englishName')
        tabela.add(nome, corpo)
        arvore_trie.addWord(nome)

    hash_caracteres = HashTable()

    conta_frequencia(response.text, hash_caracteres, nodes_arr)

    vetor_caracteres = transforma_em_vetor(hash_caracteres)

    nos_missao = []#transforma_em_vetor(tabela)
    #resultado_prog_dinam = planejar_missao(nos_missao, 1000, 100)
    #for no in resultado_prog_dinam:
     #   print("\npassar por:"+no.get("englishName"))
     
     
    nos_geral = transforma_em_vetor(tabela)
    grafo = criar_grafo(nos_geral)
    caminho = menor_caminho_a_estrela(grafo,"Earth","Neptune")
    print("Caminho encontrado:")
    print(" -> ".join(caminho))

    freqDict = ordena_decrescente(vetor_caracteres)
    arvore = monta_arvore(freqDict)

    corpo_codificado = {}
    gera_codigo ( arvore,"", corpo_codificado )
    print(corpo_codificado)
    calcula_compressao(response.text, corpo_codificado, vetor_caracteres)

    entrada = input("Digite o nome do corpo celeste em inglês: ")
    busca = tabela.procura(entrada)
    if busca is None:
        sugestoes = arvore_trie.searchPrefix(entrada)
        
        if len(sugestoes) == 1:
            busca = tabela.procura(sugestoes[0])
        elif len(sugestoes) > 1:
            print("Sugestões encontradas: " + ",".join(sugestoes[:10]))
            entrada = input("")
            busca = tabela.procura(entrada)
        else:
            print("Nenhum corpo celeste encontrado")
    while (busca != None):
        nos_missao.append(busca)
        print(f"Nome: {busca.get('englishName')}")
        print(f"Massa: {busca.get("mass")}")
        print(f"Volume: {busca.get("vol")}")
        if ( busca.get("moons") != None ):
            for lua in busca.get("moons"):
                print(f"{lua}")

        print(f"Colisões -> {tabela.colisoes}")
        print(f"Fator de carga -> {tabela.num_corpos/tabela.size}")
        print(f"Tamanho -> {tabela.size}")
        print(f"Número de corpos -> {tabela.num_corpos}")

        entrada = input("Digite o nome do corpo celeste em inglês: ")
        busca = tabela.procura(entrada)
        if busca == None:
            sugestoes = arvore_trie.searchPrefix(entrada)
                    
            if len(sugestoes) == 1:
                busca = tabela.procura(sugestoes[0])
            elif len(sugestoes) > 1:
                print("Sugestões encontradas: " + ",".join(sugestoes[:10]))
                entrada = input("")
                busca = tabela.procura(entrada)
            else:
                print("Nenhum corpo celeste encontrado")
        print("")
else:
            # Caso a URL esteja errada ou o servidor fora do ar
            print(f"Erro na requisição. Código: {response.status_code}")
resultado_prog_dinam = planejar_missao(nos_missao, 1000, 100)
for no in resultado_prog_dinam:
    print("\npassar por:"+no.get("englishName"))

