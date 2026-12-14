#!/usr/bin/env python3
"""Gera papel.png: textura de papel 512x512 que se repete sem emendas."""
import random, struct, zlib
from pathlib import Path

N = 512
random.seed(7)


def ruido(celula_x, celula_y):
    """Ruido suave; as bordas se encontram, entao o ladrilho nao mostra emenda."""
    gx, gy = N // celula_x, N // celula_y
    g = [[random.uniform(-1, 1) for _ in range(gx)] for _ in range(gy)]
    out = []
    for y in range(N):
        y0, ty = divmod(y, celula_y)
        ty /= celula_y
        a, b = g[y0], g[(y0 + 1) % gy]
        linha = []
        for x in range(N):
            x0, tx = divmod(x, celula_x)
            tx /= celula_x
            x1 = (x0 + 1) % gx
            cima = a[x0] + (a[x1] - a[x0]) * tx
            baixo = b[x0] + (b[x1] - b[x0]) * tx
            linha.append(cima + (baixo - cima) * ty)
        out.append(linha)
    return out


# (camada, peso): grao fino, grumos, manchas e fibras nas duas direcoes
camadas = [
    (ruido(1, 1), 0.55),
    (ruido(2, 2), 0.45),
    (ruido(8, 8), 0.20),
    (ruido(16, 2), 0.22),
    (ruido(2, 16), 0.22),
]

dados = bytearray()
for y in range(N):
    dados.append(0)  # filtro PNG
    for x in range(N):
        v = sum(c[y][x] * p for c, p in camadas)
        tom = 255 if v > 0 else 0
        alfa = min(110, int(abs(v) * 110))
        dados += bytes((tom, tom, tom, alfa))


def bloco(tipo, corpo):
    return struct.pack(">I", len(corpo)) + tipo + corpo + struct.pack(">I", zlib.crc32(tipo + corpo))


destino = Path(__file__).with_name("papel.png")
destino.write_bytes(
    b"\x89PNG\r\n\x1a\n"
    + bloco(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0))
    + bloco(b"IDAT", zlib.compress(bytes(dados), 9))
    + bloco(b"IEND", b"")
)
print("criado:", destino)
