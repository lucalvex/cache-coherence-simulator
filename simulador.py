from typing import List
from cache import Cache 
from shared_cache import SharedCache
from bus import Bus

class Simulador: 
  def __init__(
    self,
    num_procs: int,
    tamanho_linha: int,
    linhas_privadas: int,
    linhas_compartilhadas: int,
    politica_subs: str='lru',
    log_file=None
  ):
    self.num_procs  = num_procs
    self.tamanho_linha = tamanho_linha
    self.linhas_privadas = linhas_privadas
    self.linhas_compartilhadas = linhas_compartilhadas
    self.politica_subs = politica_subs
    self.log_file = log_file

    # criar caches privadas (dados e instruções) totalmente associativas 
    self.cache_dados = [Cache(nome=f"P{pid}_D", total_linhas=self.linhas_privadas, tamanho_linha=tamanho_linha, politica_subs=politica_subs) for pid in range(num_procs)]
    self.cache_inst = [Cache(nome=f"P{pid}_I",total_linhas=self.linhas_privadas, tamanho_linha=tamanho_linha, politica_subs=politica_subs) for pid in range(num_procs)]
    
    # cache compartilhada 
    self.shared = SharedCache(total_linhas=linhas_compartilhadas, tamanho_linha=tamanho_linha, politica_subs=politica_subs)
    
    # barramento (apenas observa caches de dados privadas)
    self.bus = Bus(self.shared, self.cache_dados)
    
    # log
    self.logs: List[str] = []
    self.passo = 0
    
    if log_file:
      self.log_file = log_file
      self.log_file_txt = open(log_file, 'w', encoding='utf-8')
    else:
      self.log_file = None
      self.log_file_txt = None
  
  def _log(self, *parts):
    mensagem = " ".join(str(x) for x in parts)
        
    if self.log_file_txt:
      self.log_file_txt.write(mensagem + "\n") 
    else: 
      print(mensagem)
  
  # Processa um acesso de memória 
  # op: 0 = leitura de instrução 
  # op: 2 = leitura de dados
  # op: 3 = escrita de dados
  def processar_acesso(
    self,
    pid: int, 
    op: int,
    endereco_hex: str
  ):
    self.passo += 1
    endereco = int(endereco_hex, 16)
    self._log(f"\n>>>>>>>>>> Operação: {self.passo}: {pid} {op} {hex(endereco)}")
    
    # escolher cache privada (instr ou dados)
    if op == 0:
      cache = self.cache_inst[pid]
    else: 
      cache = self.cache_dados[pid]
    linha, idx = cache.buscar_linha(endereco)
    if linha and linha.estado != 'I':
      # HIT
      cache.hits += 1
      cache.tempo += 1
      linha.timestamp = cache.tempo
      self._log(f">>>>>>>>>> HIT em cache privada (proc {pid} - {cache.nome}) estado={linha.estado}")
      if op == 3:
        # escrita em cache já presente 
        if linha.estado == 'M':
          self._log('Escrita local em M -> sem operação de barramento')
        elif linha.estado == 'S':
          self._log('Estado S -> solicitando BusUpgr para obter exclusividade')
          acoes = self.bus.broadcast_busUpgr(pid, endereco)
          cache.set_estado(endereco, 'M')
          self.shared.inserir_ou_atalizar(endereco, estado='S')
          self._log('BusUpgr ações:', acoes)
    else:
      # MISS
      cache.misses += 1
      self._log(f">>>>>>>>>> Mensagem: Read Miss em cache privada (proc {pid} - {cache.nome})")
      
      if op in (0, 2):
        # leitura -> BusRd
        self._log('Emitindo BusRd')
        acoes = self.bus.broadcast_BusRd(pid, endereco)
        cache.inserir_ou_atalizar(endereco, estado='S')
        self.shared.inserir_ou_atalizar(endereco, estado='S')
        self._log('BusRd ações:', acoes)
        
      elif op == 3:
        # escrita -> busRdx
        self._log('Emitindo BusRdx (miss de escrita)')
        acoes = self.bus.broadcast_BusRdx(pid, endereco)
        cache.inserir_ou_atalizar(endereco, estado='M')
        self.shared.inserir_ou_atalizar(endereco, estado='S')
        self._log('BusRdx ações:', acoes)
    
    self.reportar_estado()
  
  def reportar_estado(self):
    # mostrar caches privadas
    for pid in range(self.num_procs):
      dado_cache = self.cache_dados[pid]
      inst_cache = self.cache_inst[pid]
      self._log(f"Proc {pid} - CACHE DADOS: ")
      self._log(' ', ' | '.join(dado_cache.listar_conteudo()))
      self._log(f"Proc {pid} - CACHE INSTRUCOES: ")
      self._log(' ', ' | '.join(inst_cache.listar_conteudo()))
    
    # shared
    addrs = self.shared.listar_conteudo()
    self._log('Shared cache (blocos):', ' '.join(hex(a) for a in addrs) if addrs else '(vazia)')
  
  def finalizar(self):
    self._log('\n=== Estatísticas finais ===')
    for pid in range(self.num_procs):
      self._log(f"Proc {pid} - D: hits={self.cache_dados[pid].hits} misses={self.cache_dados[pid].misses}")
      self._log(f"Proc {pid} - I: hits={self.cache_inst[pid].hits} misses={self.cache_inst[pid].misses}")
    if self.log_file:
      self.log_file_txt.close()
      print(f"Log gravado em {self.log_file}")
  
  def imprimir_cabecalho(self):
    self._log("Configurações")
    self._log(f"Tamanho da linha: {self.tamanho_linha}")
    self._log(f"Linhas na cache compartilhada: {self.linhas_compartilhadas}")
    self._log(f"Linhas nas caches privadas: {self.linhas_privadas}")
    self._log(f"Número de processadores: {self.num_procs}")
    self._log("")