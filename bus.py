# Simulação do barramento 
# Mensagens: BusRd, BusRdx e BusUpgr

from typing import List, Tuple
from shared_cache import SharedCache
from cache import Cache

class Bus: 
  def __init__(
    self,
    shared: SharedCache,
    cache_privadas: List[Cache]
  ):
    self.shared = shared
    self.caches = cache_privadas # 1 por processador
  
  # BusRd: outros que tiverem M fazem write-back (simulador) e 
  # mudam para S. Retorna lista de ações observadas nas caches 
  # dos outros processadores.
  def broadcast_BusRd(
    self, 
    requester: int, 
    endereco: int
  ) -> List[Tuple[int, str]]:
    acoes = []
    for pid, cache in enumerate(self.caches):
      if pid == requester:
        continue
      linha, idx = cache.buscar_linha(endereco)
      if linha and linha.estado == 'M':
        # escreve na shared (simulado) e faz downgrade para S
        self.shared.inserir_ou_atalizar(endereco, estado='S')
        cache.set_estado(endereco, 'S')
        acoes.append((pid, 'M->S (writeback simulado)'))
      elif linha and linha.estado == 'S':
        acoes.append((pid, 'S (permanece S)'))
    return acoes
  
  # BusRdx: invalida cópias nos outros
  # M -> writeback -> I, S -> I
  def broadcast_BusRdx(
    self, 
    requester: int, 
    endereco: int
  ) -> List[Tuple[int, str]]:
    acoes = []
    for pid, cache in enumerate(self.caches):
      if pid == requester:
        continue
      linha, idx = cache.buscar_linha(endereco)
      if linha and linha.estado in ('M', 'S'):
        if linha.estado == 'M':
          # writeback para shared (simulado)
          self.shared.inserir_ou_atalizar(endereco, estado='S')
          acoes.append((pid, 'M->I (writeback e invalidado)'))
        else: 
          acoes.append((pid, 'S->I (invalidado)'))
        cache.invalidar(endereco)
    return acoes
  
  # BusUpgr: outras cópias S são invalidadas (sem transferir dados)
  def broadcast_busUpgr(
    self, 
    requester: int, 
    endereco: int
  ) -> List[Tuple[int, str]]:
    acoes = []
    for pid, cache in enumerate(self.caches):
      if pid == requester:
        continue
      linha, idx = cache.buscar_linha(endereco)
      if linha and linha.estado == 'S':
        cache.invalidar(endereco)
        acoes.append((pid, 'S->I (invalidado por Upgr)'))
    return acoes
    
  
