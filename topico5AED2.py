from itertools import combinations
import networkx as nx

def distancia_entre_corpos(no1, no2):

    eixo1 = no1.content.get("semimajorAxis")
    eixo2 = no2.content.get("semimajorAxis")

    if eixo1 is None or eixo2 is None:
        raise ValueError(
            f"Sem eixo disponivel para {no1.nome} ou {no2.nome}."
        )

    return abs(float(eixo1) - float(eixo2))


def distancia_com_ajuste_densidade(no1, no2, alpha=0.1):

    distancia = distancia_entre_corpos(no1, no2)
    densidade1 = no1.content.get("density")
    densidade2 = no2.content.get("density")

    if densidade1 is None or densidade2 is None:
        raise ValueError(
            f"Sem densidade disponível para {no1.content.get("englishName")} ou {no2.content.get("englishName")}."
        )

    densidade1 = float(densidade1)
    densidade2 = float(densidade2)
    maior = max(densidade1, densidade2)

    if maior <= 0:
        raise ValueError("As densidades devem ser maiores que zero.")

    diferenca_relativa = abs(densidade1 - densidade2) / maior
    return distancia * (1 + alpha * diferenca_relativa)



def criar_grafo(nos, usar_ajuste_densidade=False, alpha=0.1,
                distancia_maxima=None):
    grafo = nx.Graph()

    for no in nos:
        grafo.add_node(no.content.get("englishName"), dados=no.content)

    for no1, no2 in combinations(nos, 2):
        if usar_ajuste_densidade:
            peso = distancia_com_ajuste_densidade(no1, no2, alpha)
        else:
            peso = distancia_entre_corpos(no1, no2)

        if distancia_maxima is None or peso <= distancia_maxima:
            grafo.add_edge(no1.content.get("englishName"), no2.content.get("englishName"), weight=peso)

    return grafo


def menor_caminho(grafo, origem, destino):

    caminho = nx.dijkstra_path(
        grafo, origem, destino, weight="weight"
    )
    custo_total = nx.dijkstra_path_length(
        grafo, origem, destino, weight="weight"
    )
    return caminho, custo_total

def executar(nos, origem, destino):
    grafo = criar_grafo(nos)
    caminho, custo = menor_caminho(grafo, origem, destino)

    print("Caminho de menor custo:")
    print(" -> ".join(caminho))
    print(f"Custo total estimado: {custo}")

    return grafo, caminho, custo

def menor_caminho_a_estrela(grafo, origem, destino):

    def heuristica(atual, destino):
        eixo_atual = float(
            grafo.nodes[atual]["dados"]["semimajorAxis"]
        )

        eixo_destino = float(
            grafo.nodes[destino]["dados"]["semimajorAxis"]
        )

        return abs(eixo_atual - eixo_destino)

    caminho = nx.astar_path(
        grafo,
        origem,
        destino,
        heuristic=heuristica,
        weight="weight"
    )

    return caminho
