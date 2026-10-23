# Processador de 32 bits

Implementação em Verilog de uma ISA própria, inspirada em MIPS, para a FPGA DE2-115. O processador é monociclo, possui palavras de 32 bits, 37 instruções, 64 registradores, ROM de 128 instruções e RAM de dados de 64 palavras.

## Compilar na placa

Abra `projetofinal.qpf` no Quartus Prime 17.1. O projeto usa `projetofinal.v` como topo e carrega o programa da ROM pelo arquivo `instrucoes.txt`.

## Montar o programa Fibonacci

Com Python 3, a partir desta pasta:

```sh
python montador.py fibonacci.asm -o instrucoes.txt
```

O montador resolve rótulos, codifica instruções em palavras binárias de 32 bits e gera uma linha por instrução, no formato lido por `$readmemb` em `MemInstrucao.v`. Use `--listing` para imprimir também os endereços e as palavras geradas.

Na placa, as chaves `SW` definem a quantidade de termos; `KEY[1]` inicia a execução e `KEY[0]` reinicia o processador. Para nove termos, a saída esperada termina em 21.

## Organização dos arquivos

- Os módulos `.v`, `projetofinal.qpf`, `projetofinal.qsf` e `projetofinal.sdc` compõem o projeto Quartus.
- `fibonacci.asm`, `montador.py` e `instrucoes.txt` formam o programa de demonstração e seu arquivo de inicialização da ROM.
- `docs/` contém o relatório técnico e o esquema do caminho de dados.
