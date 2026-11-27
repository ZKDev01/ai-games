"""Prueba rápida para comprobar el funcionamiento de pygame

Abre una ventana con una cuadrícula de 8 x 6 y un cuadrado que la recorre,
y se cierra sola a los pocos segundos (o con Esc). Con --headless no abre
ninguna ventana: dibuja en memoria y comprueba un pixel, para poder
ejecutarla sin pantalla.

  .env/Scripts/python.exe tools/check_pygame.py
  .env/Scripts/python.exe tools/check_pygame.py --headless
"""
import pygame.surface
import argparse
import os
import sys
from types import ModuleType
from typing import TYPE_CHECKING, Tuple

if TYPE_CHECKING:
  # pygame se importa dentro de main(), después de elegir el driver de vídeo;
  # aquí sólo hace falta para los tipos.
  from pygame import Surface

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

COLS, ROWS, CELL = 8, 6, 48
BG, LINE, MOVER = (24, 26, 33), (60, 64, 78), (230, 180, 60)


def draw(screen: "Surface", pygame: ModuleType, step: int) -> Tuple[int, int]:
  "Dibuja la cuadrícula y el cuadrado en la casilla `step`; devuelve esa casilla."
  screen.fill(BG)
  for col in range(COLS + 1):
    pygame.draw.line(screen, LINE, (col * CELL, 0), (col * CELL, ROWS * CELL))
  for row in range(ROWS + 1):
    pygame.draw.line(screen, LINE, (0, row * CELL), (COLS * CELL, row * CELL))
  cell: Tuple[int, int] = (step % COLS, (step // COLS) % ROWS)
  pygame.draw.rect(screen, MOVER, (cell[0] * CELL + 6, cell[1] * CELL + 6, CELL - 11, CELL - 11))
  return cell


def main() -> int:
  "Ejecuta la prueba; devuelve 0 si pygame funciona y 1 si no."
  parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
  parser.add_argument("--headless", action="store_true", help="sin ventana: dibuja en memoria y comprueba un pixel")
  parser.add_argument("--seconds", type=float, default=4.0, help="segundos que dura la ventana")
  args = parser.parse_args()

  if args.headless:
    os.environ["SDL_VIDEODRIVER"] = "dummy"

  import pygame

  # Salida en ASCII.
  print(f"pygame {pygame.version.ver} | SDL {'.'.join(map(str, pygame.get_sdl_version()))} | Python {sys.version.split()[0]}")
  pygame.init()
  screen = pygame.display.set_mode((COLS * CELL + 1, ROWS * CELL + 1))
  pygame.display.set_caption("ai-games: prueba de pygame")
  clock = pygame.time.Clock()

  if args.headless:
    cell: Tuple[int, int] = draw(screen, pygame, step=9)  # casilla (1, 1)
    center = (cell[0] * CELL + CELL // 2, cell[1] * CELL + CELL // 2)
    pixel = tuple(screen.get_at(center))[:3]
    pygame.quit()
    ok = cell == (1, 1) and pixel == MOVER
    print(f"casilla {cell}, pixel {pixel}: {'OK' if ok else 'FALLO'}")
    return 0 if ok else 1

  step, elapsed, running = 0, 0.0, True
  while running and elapsed < args.seconds:
    for event in pygame.event.get():
      if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
        running = False
    draw(screen, pygame, step)
    pygame.display.flip()
    elapsed += clock.tick(8) / 1000
    step += 1
  pygame.quit()
  print(f"ventana cerrada tras {step} fotogramas: OK")
  return 0


if __name__ == "__main__":
  sys.exit(main())
