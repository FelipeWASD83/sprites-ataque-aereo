# sprites-ataque-aereo

Sprites em pixel art, vistos de cima, para um jogo em que o jogador pilota um avião e destrói os inimigos. PNG com fundo transparente, em tamanho nativo (1 pixel do desenho = 1 pixel do arquivo).

| Arquivo (em `sprites/`) | Quadro | O que é |
|---|---|---|
| `planes/player_fighter_strip4.png` | 64 × 64 | Caça do jogador, hélice em 4 quadros |
| `planes/player_fighter_left_strip4.png` e `_right_strip4.png` | 64 × 64 | O mesmo caça inclinando para os lados |
| `planes/enemy_fighter_strip4.png` | 64 × 64 | Caça inimigo comum |
| `planes/enemy_twin_strip4.png` | 80 × 72 | Bimotor de cauda dupla |
| `planes/enemy_bomber_strip4.png` | 128 × 104 | Bombardeiro de quatro motores |
| `tanks/light_tank_hull_strip4.png` + `light_tank_turret.png` | 64 × 64 | Tanque leve |
| `tanks/medium_tank_hull_strip4.png` + `medium_tank_turret.png` | 72 × 72 | Tanque médio |
| `tanks/heavy_tank_hull_strip4.png` + `heavy_tank_turret.png` | 96 × 96 | Tanque pesado de dois canhões |

## Como usar no GameMaker

- O `_strip4` no nome faz o GameMaker separar os 4 quadros sozinho ao importar.
- Origem de todos: **Middle Centre**. O casco e a torre do mesmo tanque têm a mesma tela, e o eixo da torre é o centro dela: desenhe os dois na mesma posição e gire só a torre para mirar.
- Tudo aponta para cima. Como o ângulo 0 do GameMaker é para a direita, use `image_angle = direction - 90`.
- Para ampliar, use fator inteiro (2x, 3x, 4x) e deixe desligada a interpolação de cores entre pixels.
- A esteira anda para a frente na ordem dos quadros; para dar ré, `image_speed` negativo.

## Mudar cor ou desenho

As paletas ficam em `RAMPS`, no topo de `tools/pixelkit.py` (6 tons por material, do mais escuro ao mais claro). Os desenhos ficam em `tools/make_sprites.py`. Para gerar tudo de novo (precisa de Pillow e NumPy):

```powershell
python tools\make_sprites.py
```

O comando sobrescreve os PNGs de `sprites/`: se retocar algum à mão, salve com outro nome.

## Licença

MIT, ver `LICENSE`.
