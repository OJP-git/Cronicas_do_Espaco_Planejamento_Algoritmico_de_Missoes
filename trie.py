class Trie_Node:

    def __init__(self, value, isFinal):
        self.value = value
        self.isFinal = isFinal
        self.lista_filhos = []
        self.lista_filhos_char = []
    
    def addWord(self, word, pos = 0):
        if pos == len(word):
            self.isFinal = True
            return

        char = word[pos]

        if pos < len(word):
            if char not in self.lista_filhos_char: 
                self.lista_filhos_char.append(char)
                self.lista_filhos.append(Trie_Node(char, False))
            
            index = self.lista_filhos_char.index(char)
            self.lista_filhos[index].addWord(word, pos + 1)

    def searchWord(self, word, pos = 0):
        if pos == len(word):
            return self.isFinal

        char = word[pos]

        if char in self.lista_filhos_char:
            index = self.lista_filhos_char.index(char)
            if pos < len(word):
                return self.lista_filhos[index].searchWord(word, pos + 1)
        
        return False
    
    def removeWord(self, word):
        if not self.searchWord(word, 0):
            return
        
        self.removeChars(word, 0)

    def removeChars(self, word, pos = 0):
        if pos == len(word):
            self.isFinal = False
            if len(self.lista_filhos) == 0:
                return True
            else:
                return False

        char = word[pos]
        index = self.lista_filhos_char.index(char)

        if self.lista_filhos[index].removeChars(word, pos + 1):
            self.lista_filhos_char.pop(index)
            self.lista_filhos.pop(index)
        
        return len(self.lista_filhos) == 0 and not self.isFinal