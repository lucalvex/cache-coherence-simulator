from typing import Optional

"""
- tag: identifica qual bloco está armazenado
- estado: representa o estado MSI da linha
- time_stamp: políticas LRU | usado na hora da substituição de uma linha (a linha escolhida é que contém o menor time_stamp)
- fifo_counter: usado quando você quer substituir linhas com FIFO
"""
class CacheLine:
  def __init__(
    self, tag: Optional[int] = None, estado: str = "I", time_stamp: int = 0, fifo_counter: int = 0
  ):
    self.tag = tag                    # tag ou None de vazio
    self.estado = estado              # 'M', 'S', 'I'
    self.time_stamp = time_stamp      # para LRU
    self.fifo_counter = fifo_counter  # para FIFO
  
  def __repr__(self):
    if self.tag is None:
      return "[--:I]"
    return f"[{hex(self.tag)}:{self.estado}]"