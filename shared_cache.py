from cache import Cache

# Extensão de Cahce para funcionalidades de cache compartilhada 
class SharedCache(Cache):
  def __init__(self, total_linhas: int, tamanho_linha: int, politica_subs: str = 'lru'):
    super().__init__(nome='Shared', total_linhas=total_linhas, tamanho_linha=tamanho_linha, politica_subs=politica_subs)
  
  # Retorna lista de endereços (byte) dos blocos presentes
  def listar_conteudo(self):
    addrs = []
    for l in self.linhas:
      if l.tag is not None:
        addrs.append(l.tag * self.tamanho_linha)
    return sorted(addrs)