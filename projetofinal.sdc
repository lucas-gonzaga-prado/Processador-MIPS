# =============================================================================
#  projetofinal.sdc — Timing constraints (DE2-115, Cyclone IV)
#
#  Clock base de 50 MHz e clock de 1 MHz entregue ao núcleo pelo divisor.
# =============================================================================

# ── Clock base de 50 MHz (pino CLOCK_50) ────────────────────────────────────
create_clock -name CLOCK_50 -period 20.000 [get_ports CLOCK_50]

# ── Clock de 1 MHz do núcleo (DIVISOR = 25; saída alterna a cada 25 ciclos) ──
create_generated_clock -name clk_slow \
    -source [get_ports CLOCK_50] -divide_by 50 \
    [get_registers {DivisorFreq:div_clock|clk_out}]

# ── Incertezas de clock ─────────────────────────────────────────────────────
derive_clock_uncertainty

# ── Entradas/saídas assíncronas (chaves, botões, LEDs, displays) ────────────
# Não há requisito de tempo real nesses caminhos (interface humana).
set_false_path -from [get_ports {KEY[*] SW[*]}] -to [all_registers]
set_false_path -from * -to [get_ports {LEDR[*] LEDG[*] HEX0[*] HEX1[*] HEX2[*] HEX3[*] HEX4[*] HEX5[*] HEX6[*] HEX7[*]}]
