from typing import Tuple, Optional

from cacheLine import CacheLine

"""

"""
class Cache:
  def __init__(self, nome: str, total_linhas: int, tam_linha: int, repl: str):
    """
    Cache mapeada de forma associativa (fully associative)
    
    total_linhas = número de linhas de cache (ways)
    tam_linha = tamanho do bloco
    repl = política de substituição: 'lru', 'fifo', 'random'
    """
    self.nome = nome
    self.total_linhas = total_linhas
    self.tam_linha = tam_linha
    self.repl = repl
    
    # fully associative - apenas 1 conjunto contendo todas as linhas 
    self.num_sets = 1
    self.assoc = total_linhas

    # lista única contendo todas as linhas 
    self.sets = [ [CacheLine() for _ in range(self.assoc)] ]
    
    # contadores para LRU e FIFO
    self.time = 0
    self.fifo_counter = 0
    
    # Medições de desempenho 
    self.hits = 0
    self.misses = 0
    
    # A função remove o offset do endereço, calcula o número do bloco e usa isso com tag
    def endereco_tag(self, endereco: int) -> Tuple[int, int]:
      # O tag é o próprio endereço de bloco
      # Remove o offset 
      tag = endereco // self.tam_linha    
      
      # Existe apenas 1 set 
      set_index = 0                              
      
      return tag, set_index

    def encontra_linha(self, endereco: int) -> Tuple[Optional[CacheLine], int, int]:
      # Converte o endereço em tag e set_index
      tag, set_index = self.endereco_tag(endereco)
      
      # Seleciona o conjunto correspondente (só existe 1)
      conj_selec = self.sets[set_index]
      
      # Percorre todas as linhas do conjunto 
      for i, linha in enumerate(conj_selec):
        # Se a linha tiver a mesma tag e não estiver vazia,
        # significa HIT: o bloco está na cache
        if linha.tag == tag and linha.tag is not None:
          return linha, set_index, i # retorna a linha encontrada 
      
      # Nenhuma linha possui a tag correspondente -> MISS 
      return None, set_index, -1
    