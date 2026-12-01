from bisect import bisect_left


class B_Key:
    def __init__(self, key, content):
        self.key = key
        self.content = content

    def __repr__(self):
        return f"({self.key}: {self.content})"


class B_Node:
    def __init__(self, is_leaf=True):
        self.keys = []
        self.prox = []
        self.is_leaf = is_leaf


class B_Tree:
    def __init__(self, ordem):
        self.ordem = ordem
        self.root = B_Node()

    def add_key(self, key, content):
        b_key = B_Key(key, content)
        self._add(b_key, self.root, pai=None)

    def _add(self, b_key, node, pai):
        idx = bisect_left(node.keys, b_key.key, key=lambda k: k.key)
        if idx < len(node.keys) and node.keys[idx].key == b_key.key:
            node.keys[idx].content = b_key.content
            return

        if node.is_leaf:
            node.keys.insert(idx, b_key)
        else:
            self._add(b_key, node.prox[idx], pai=node)

        if len(node.keys) >= self.ordem:
            self._split(node, pai)

    def _split(self, node, pai):
        meio = self.ordem // 2
        chave = node.keys[meio]

        novo = B_Node(is_leaf=node.is_leaf)
        novo.keys = node.keys[meio + 1:]
        node.keys = node.keys[:meio]

        if not node.is_leaf:
            novo.prox = node.prox[meio + 1:]
            node.prox = node.prox[:meio + 1]

        if pai is None:
            raiz = B_Node(is_leaf=False)
            raiz.keys = [chave]
            raiz.prox = [node, novo]
            self.root = raiz
        else:
            idx = bisect_left(pai.keys, chave.key, key=lambda k: k.key)
            pai.keys.insert(idx, chave)
            pai.prox.insert(idx + 1, novo)

    def print_tree(self):
        self.print_node(self.root, nivel=0)

    def print_node(self, node, nivel=0):
        if node is None:
            return
        print("  " * nivel + f"Nível {nivel}: {node.keys}")
        for filho in node.prox:
            self.print_node(filho, nivel + 1)

    def search(self, key, node=None):
        if node is None:
            node = self.root

        idx = bisect_left(node.keys, key, key=lambda k: k.key)
        if idx < len(node.keys) and node.keys[idx].key == key:
            return node.keys[idx].content

        if node.is_leaf:
            return None

        return self.search(key, node.prox[idx])

    def iterar(self, node=None):
        if node is None:
            node = self.root

        for i in range(len(node.keys)):
            if not node.is_leaf:
                yield from self.iterar(node.prox[i])
            yield node.keys[i]

        if not node.is_leaf:
            yield from self.iterar(node.prox[-1])