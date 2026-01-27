from collections import deque
import random
from typing import Optional, Tuple, List

class CacheLine:
  # Representa uma linha de cache
  def __init__(
    self, 
    tag: Optional[int]=None, 
    estado: str='I', 
    timestamp: int=0,
    fifo_counter: int=0
  ):
    self.tag = tag                    # tag (número do bloco) ou None se for vazio 
    self.estado = estado              # 'M', 'S', 'I' 
    self.timestamp = timestamp        # para LRU
    self.fifo_counter = fifo_counter  # para FIFO 
    
    def _repr_(self):
      if self.tag is None: 
        return "[--:I]"
      return f"[{hex(self.tag)}:{self.estado}]"

class Cache: 
  """
  Cache Associativa
  
  Parâmetros:
  - nome: identificação (ex: P0_D)
  - total_linhas: número total de linhas na cache
  - tamanho_linha: tamanho do bloco em bytes 
  - politica_subs: 'lru', 'fifo'ou random
  """
  def __init__(
    self,
    nome: str,
    total_linhas: int,
    tamanho_linha: int,
    politica_subs: str='lru'
  ):
    
    self.nome = nome
    self.total_linhas = total_linhas
    self.tamanho_linha = tamanho_linha
    self.politica_subs = politica_subs
    
    # conjunto único (totalmente associativo): lista de linhas 
    self.linhas = [CacheLine() for _ in range(total_linhas)]
    self.tempo = 0
    self.fifo_counter = 0
    
    # estatística
    self.hits = 0
    self.misses = 0 
  
  # Converte endereço (byte) para tag baseada no número do bloco
  def endereco_para_tag(self, endereco: int) -> int:
    bloco = endereco // self.tamanho_linha
    return bloco
  
  # Retorna (linha, indice) se achar, ou (None, -1) se não
  def buscar_linha(self, endereco: int) -> Tuple[Optional[CacheLine], int]:
    tag = self.endereco_para_tag(endereco)
    for i, l in enumerate(self.linhas):
      if l.tag == tag:
        return l, i
    return None, -1

  # Escolhe índice a ser substituído seguindo a política
  def escolher_para_substituir(self) -> int:
    # primeiro procura por linha vazia
    for i, l in enumerate(self.linhas):
      if l.tag is None:
        return i
      
    if self.politica_subs == 'random':
      return random.randrange(len(self.linhas))
    
    if self.politica_subs == 'fifo':
      # menor fifo_counter é igual a mais antiga
      return min(range(len(self.linhas)), key=lambda i: self.linhas[i].fifo_counter)
    
    return min(range(len(self.linhas)), key=lambda i: self.linhas[i].timestamp)
  
  def inserir_ou_atalizar(self, endereco: int, estado: str='S') -> Tuple[CacheLine]:
    # Insere linha (ou atualiza se já existe). Retorna (linha, indice, evict_flag)
    self.tempo += 1
    self.fifo_counter += 1
    tag = self.endereco_para_tag(endereco)
    
    # se já existe, atualize estado e timestamps 
    for i, l in enumerate(self.linhas):
      if l.tag == tag:
        l.estado = estado
        l.timestamp = self.tempo
        return l, i, False
    
    # precisa inserir (possível substituição)
    idx = self.escolher_para_substituir()
    evict = (self.linhas[idx].tag is not None)
    self.linhas[idx] = CacheLine(
      tag=tag, 
      estado=estado, 
      timestamp=self.tempo, 
      fifo_counter=self.fifo_counter
    )
    return self.linhas[idx], idx, evict

  def set_estado(self, endereco: int, novo_estado: str) -> bool:
    l, idx = self.buscar_linha(endereco)
    if l:
      self.tempo += 1
      l.estado = novo_estado
      l.timestamp = self.tempo
      return True
    return False
  
  def invalidar(self, endereco: int) -> bool:
    l, idx = self.buscar_linha(endereco)
    if l: 
      self.linhas[idx] = CacheLine()
      return True
    return False
  
  # Retorna representação amigável do conteúdo da cache (endereço reconstruídos)
  def listar_conteudo(self) -> List[str]:
    resultado  = []
    for l in self.linhas:
      if l.tag is None:
        resultado .append('I')
      else: 
        # reconstrói endereço do bloco (tag * tamanho_linhas)
        addr = l.tag * self.tamanho_linha
        resultado .append(f"{hex(addr)}:{l.estado}")
    return resultado 
  
  def listar_conteudo_com_estado(self):
    lista = []
    for linha in self.linhas:
      if linha.tag is None:
        lista.append(("", ""))  
      else:
        lista.append((hex(linha.tag), linha.estado))
    return lista
    