import argparse
import json 
from simulador import Simulador

def carregar_config(caminho):
  with open(caminho, 'r') as file:
    return json.load(file)


def main():
  parser = argparse.ArgumentParser(description='Simulador MSI totalmente associativo')
  parser.add_argument('--config', help='Arquivo JSON de configuração')
  parser.add_argument('--trace', required=True, help='Arquivo com trace de acessos')
  parser.add_argument('--log', help='Arquivo de logo de saída')
  parser.add_argument('--procs', type=int, default=4, help='Número de processadores (override)')
  parser.add_argument('--line_size', type=int, default=64, help='Tamanho da linha (bytes)')
  parser.add_argument('--private_lines', type=int, default=16, help='Número de linhas em caches privadas')
  parser.add_argument('--shared_lines', type=int, default=128, help='Número de linhas em cache compartilhada')
  parser.add_argument('--repl', choices=['lru','fifo','random'], default='lru', help='Política de substituição')

  args = parser.parse_args()

  if args.config:
    cfg = carregar_config(args.config)
    num_procs = int(cfg.get('num_processors', args.procs))
    line_size = int(cfg.get('block_size', args.line_size))
    private_lines = int(cfg.get('private_cache_lines', args.private_lines))
    shared_lines = int(cfg.get('shared_cache_lines', args.shared_lines))
    repl = cfg.get('replacement_policy', args.repl)
    log_file = cfg.get('log_file', args.log)
  else:
    num_procs = args.procs
    line_size = args.line_size
    private_lines = args.private_lines
    shared_lines = args.shared_lines
    repl = args.repl
    log_file = args.log
  

  sim = Simulador(num_procs=num_procs, tamanho_linha=line_size, linhas_privadas=private_lines, linhas_compartilhadas=shared_lines, politica_subs=repl, log_file=log_file)
  
  sim.imprimir_cabecalho()


  # processar trace
  with open(args.trace, 'r') as arquivo:
    for linha in arquivo:
      linha = linha.strip()
      
      # Divide a linha em partes
      partes = linha.split()
      
      if len(partes) == 0:
        break
      
      print(partes)
      
      # Verificação do formato
      if len(partes) < 3:
        print("Linha de trace inválida (pulando):", linha)
        continue
        

      # Extrai campos
      pid = int(partes[0])
      op = int(partes[1])
      endereco = partes[2]
      
      sim.processar_acesso(pid, op, endereco)
  sim.finalizar()


if __name__ == '__main__':
  main()