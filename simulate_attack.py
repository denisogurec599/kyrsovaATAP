# Лістинг А — Функція simulate_attack(): алгоритм симуляції відмов вузлів
import networkx as nx
import copy

def simulate_attack(G_original, attack_type='random', remove_fraction=0.5, seed=42):
    """
    Симулює послідовне видалення вузлів із графа.
    Повертає список значень LCC після кожного видалення.
    """
    G = copy.deepcopy(G_original)   # захищаємо оригінальний граф
    n_total = len(G.nodes())
    n_remove = int(n_total * remove_fraction)
    lcc_history = [len(max(nx.connected_components(G), key=len)) / n_total]

    for step in range(n_remove):
        if attack_type == 'random':
            import random
            random.seed(seed + step)
            node = random.choice(list(G.nodes()))
        elif attack_type == 'degree':
            # видаляємо вузол з найбільшим DC
            node = max(dict(G.degree()).items(), key=lambda x: x[1])[0]
        elif attack_type == 'betweenness':
            # видаляємо вузол з найбільшим BC
            bc = nx.betweenness_centrality(G)
            node = max(bc, key=bc.get)

        G.remove_node(node)

        if len(G.nodes()) > 0:
            lcc = len(max(nx.connected_components(G), key=len))
            lcc_history.append(lcc / n_total)
        else:
            lcc_history.append(0.0)

    return lcc_history