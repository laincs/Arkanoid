# Pelota Ladrillo Rompe

Juego arcade de romper ladrillos hecho con Python y Pyxel. Incluye 12 niveles, ladrillos resistentes e irrompibles, puntuacion, vidas, pausa, power-ups, obstaculos, enemigos y efectos visuales.

## Requisitos

- Python 3.10 o posterior
- Pyxel (`pip install -r requirements.txt`)

## Instalacion y ejecucion

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Tambien puedes iniciar el juego con `python -m arkanoid`.

## Controles

- Flechas izquierda/derecha o `A`/`D`: mover la paleta.
- `Espacio` o `W`: lanzar la pelota.
- `P` o `Esc`: pausar o continuar.
- En la pantalla final, `Espacio` reinicia y `Esc` vuelve al menu.

## Elementos del juego

- Power-ups: paleta grande, multibola y pelota lenta; algunos ladrillos los sueltan.
- Ladrillos especiales: explosivos (`!`), de puntos extra (`$`) y de power-up (`?`).
- Desde los niveles avanzados aparecen barreras moviles y enemigos que rebotan la pelota.
- La pelota deja una estela y los impactos muestran particulas y puntos flotantes.

## Pruebas

Ejecuta `python -m unittest discover -s tests` desde la carpeta del proyecto.

## Estructura

- `arkanoid/`: configuracion, niveles, reglas, escenas y aplicacion.
- `assets/original.pyxres`: recurso original archivado; el juego actual dibuja con primitivas de Pyxel y no necesita cargarlo.
- `screenshots/`: capturas del proyecto.
- `tests/`: pruebas de reglas, niveles y progresion.
