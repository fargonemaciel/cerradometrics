"""Leitor de arquivos .dbc do DATASUS.

Um .dbc é uma tabela DBF com o conteúdo compactado no formato PKWARE DCL. A
descompactação segue o algoritmo público do blast.c, de Mark Adler. Existe aqui
porque os pacotes prontos não têm versão para o Python usado no projeto.
"""

import struct
from pathlib import Path

import pandas as pd

# Comprimentos dos códigos de Huffman, em pares (repetições, tamanho) por byte.
_LITERAIS = bytes([
    11, 124, 8, 7, 28, 7, 188, 13, 76, 4, 10, 8, 12, 10, 12, 10, 8, 23, 8, 9, 7, 6,
    7, 8, 7, 6, 55, 8, 23, 24, 12, 11, 7, 9, 11, 12, 6, 7, 22, 5, 7, 24, 6, 11, 9, 6,
    7, 22, 7, 11, 38, 7, 9, 8, 25, 11, 8, 11, 9, 12, 8, 12, 5, 38, 5, 38, 5, 11, 7, 5,
    6, 21, 6, 10, 53, 8, 7, 24, 10, 27, 44, 253, 253, 253, 252, 252, 252, 13, 12, 45,
    12, 45, 12, 61, 12, 45, 44, 173,
])  # fmt: skip
_TAMANHOS = bytes([2, 35, 36, 53, 38, 23])
_DISTANCIAS = bytes([2, 20, 53, 230, 247, 151, 248])
_BASE = [3, 2, 4, 5, 6, 7, 8, 9, 10, 12, 16, 24, 40, 72, 136, 264]
_EXTRA = [0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8]
_FIM = 519


def _tabela(compacta):
    tamanhos = [b & 15 for b in compacta for _ in range((b >> 4) + 1)]
    contagem = [tamanhos.count(t) for t in range(16)]
    simbolos = [s for _, s in sorted((t, i) for i, t in enumerate(tamanhos) if t)]
    return contagem, simbolos


class _Bits:
    def __init__(self, dados):
        self.dados, self.pos, self.reserva, self.qtd = dados, 0, 0, 0

    def ler(self, n):
        while self.qtd < n:
            self.reserva |= self.dados[self.pos] << self.qtd
            self.pos += 1
            self.qtd += 8
        valor = self.reserva & ((1 << n) - 1)
        self.reserva >>= n
        self.qtd -= n
        return valor

    def decodificar(self, tabela):
        contagem, simbolos = tabela
        codigo = primeiro = indice = 0
        for tamanho in range(1, 16):
            codigo |= self.ler(1) ^ 1
            if codigo < primeiro + contagem[tamanho]:
                return simbolos[indice + codigo - primeiro]
            indice += contagem[tamanho]
            primeiro = (primeiro + contagem[tamanho]) << 1
            codigo <<= 1
        raise ValueError("Código inválido no arquivo .dbc")


def _descompactar(dados):
    bits, saida = _Bits(dados), bytearray()
    literal_codificado, dicionario = bits.ler(8), bits.ler(8)
    if literal_codificado > 1 or not 4 <= dicionario <= 6:
        raise ValueError("Cabeçalho de compactação inválido no arquivo .dbc")
    literais, tamanhos, distancias = map(_tabela, (_LITERAIS, _TAMANHOS, _DISTANCIAS))
    while True:
        if not bits.ler(1):
            saida.append(bits.decodificar(literais) if literal_codificado else bits.ler(8))
            continue
        simbolo = bits.decodificar(tamanhos)
        tamanho = _BASE[simbolo] + bits.ler(_EXTRA[simbolo])
        if tamanho == _FIM:
            return bytes(saida)
        extra = 2 if tamanho == 2 else dicionario
        distancia = (bits.decodificar(distancias) << extra) + bits.ler(extra) + 1
        if distancia > len(saida):
            raise ValueError("Distância inválida no arquivo .dbc")
        for _ in range(tamanho):
            saida.append(saida[-distancia])


def ler_dbc(caminho, colunas=None):
    """Lê um .dbc e devolve um DataFrame com todas as colunas como texto."""
    bruto = Path(caminho).read_bytes()
    n_registros, inicio, tam_registro = struct.unpack("<IHH", bruto[4:12])
    corpo = _descompactar(bruto[inicio + 4 :])
    if len(corpo.rstrip(b"\x1a")) > n_registros * tam_registro or (
        len(corpo) < n_registros * tam_registro
    ):
        raise ValueError(f"{caminho}: tamanho não corresponde a {n_registros} registros")

    campos, posicao = [], 1
    for p in range(32, inicio - 31, 32):
        if bruto[p] == 13:
            break
        nome = bruto[p : p + 11].split(b"\0")[0].decode("latin-1")
        campos.append((nome, posicao, posicao + bruto[p + 16]))
        posicao += bruto[p + 16]
    if posicao != tam_registro:
        raise ValueError(f"{caminho}: a soma dos campos não fecha com o registro")

    registros = [corpo[i : i + tam_registro] for i in range(0, n_registros * tam_registro, tam_registro)]
    ativos = [r for r in registros if r[:1] != b"*"]
    escolhidos = [c for c in campos if colunas is None or c[0] in colunas]
    return pd.DataFrame(
        {nome: [r[a:b].decode("latin-1").strip() for r in ativos] for nome, a, b in escolhidos}
    )
