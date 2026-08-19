"""Leitura de Netpbm e gravação de PGM/PNG sem biblioteca de imagens."""

from __future__ import annotations

import binascii
from pathlib import Path
import struct
import zlib

from .modelo import ImagemCinza

ESPACOS = b" \t\r\n"


def _proximo_token(conteudo: bytes, posicao: int) -> tuple[str, int]:
    tamanho = len(conteudo)
    while posicao < tamanho:
        if conteudo[posicao] == ord("#"):
            while posicao < tamanho and conteudo[posicao] not in b"\r\n":
                posicao += 1
        elif conteudo[posicao] in ESPACOS:
            posicao += 1
        else:
            break
    inicio = posicao
    while posicao < tamanho and conteudo[posicao] not in ESPACOS + b"#":
        posicao += 1
    if inicio == posicao:
        raise ValueError("Cabeçalho Netpbm incompleto")
    try:
        return conteudo[inicio:posicao].decode("ascii"), posicao
    except UnicodeDecodeError as erro:
        raise ValueError("Cabeçalho Netpbm inválido") from erro


def _separador_binario(conteudo: bytes, posicao: int) -> int:
    if posicao >= len(conteudo) or conteudo[posicao] not in ESPACOS:
        raise ValueError("Falta o separador antes dos pixels binários")
    if conteudo[posicao:posicao + 2] == b"\r\n":
        return posicao + 2
    return posicao + 1


def ler_pgm(conteudo: bytes) -> ImagemCinza:
    posicao = 0
    magic, posicao = _proximo_token(conteudo, posicao)
    if magic not in {"P2", "P5"}:
        raise ValueError("O arquivo deve ser PGM P2 ou P5")
    largura_texto, posicao = _proximo_token(conteudo, posicao)
    altura_texto, posicao = _proximo_token(conteudo, posicao)
    maximo_texto, posicao = _proximo_token(conteudo, posicao)
    largura, altura, maximo = map(int, (largura_texto, altura_texto, maximo_texto))
    if largura <= 0 or altura <= 0 or not 1 <= maximo <= 65535:
        raise ValueError("Dimensões ou valor máximo PGM inválidos")
    quantidade = largura * altura

    if magic == "P2":
        valores: list[int] = []
        for _ in range(quantidade):
            token, posicao = _proximo_token(conteudo, posicao)
            valores.append(int(token))
    else:
        posicao = _separador_binario(conteudo, posicao)
        bytes_por_amostra = 1 if maximo < 256 else 2
        necessario = quantidade * bytes_por_amostra
        raster = conteudo[posicao:posicao + necessario]
        if len(raster) != necessario:
            raise ValueError("Quantidade de pixels PGM inválida")
        if bytes_por_amostra == 1:
            valores = list(raster)
        else:
            valores = [
                (raster[i] << 8) | raster[i + 1]
                for i in range(0, len(raster), 2)
            ]

    if any(valor < 0 or valor > maximo for valor in valores):
        raise ValueError("Pixel fora da faixa declarada no PGM")
    if maximo != 255:
        valores = [round(valor * 255 / maximo) for valor in valores]
    return ImagemCinza(largura, altura, valores)


def ler_pbm(conteudo: bytes) -> ImagemCinza:
    posicao = 0
    magic, posicao = _proximo_token(conteudo, posicao)
    if magic not in {"P1", "P4"}:
        raise ValueError("O arquivo deve ser PBM P1 ou P4")
    largura_texto, posicao = _proximo_token(conteudo, posicao)
    altura_texto, posicao = _proximo_token(conteudo, posicao)
    largura, altura = int(largura_texto), int(altura_texto)
    if largura <= 0 or altura <= 0:
        raise ValueError("Dimensões PBM inválidas")

    bits: list[int] = []
    if magic == "P1":
        for _ in range(largura * altura):
            token, posicao = _proximo_token(conteudo, posicao)
            if token not in {"0", "1"}:
                raise ValueError("Uma imagem PBM só pode conter 0 e 1")
            bits.append(int(token))
    else:
        posicao = _separador_binario(conteudo, posicao)
        bytes_por_linha = (largura + 7) // 8
        raster = conteudo[posicao:posicao + bytes_por_linha * altura]
        if len(raster) != bytes_por_linha * altura:
            raise ValueError("Quantidade de pixels PBM inválida")
        for y in range(altura):
            for x in range(largura):
                byte = raster[y * bytes_por_linha + x // 8]
                bits.append((byte >> (7 - x % 8)) & 1)

    # No PBM, 1 representa o objeto preto e 0 representa o fundo branco.
    return ImagemCinza(largura, altura, [0 if bit else 255 for bit in bits])


def carregar_imagem(caminho: str | Path) -> ImagemCinza:
    caminho = Path(caminho)
    conteudo = caminho.read_bytes()
    extensao = caminho.suffix.lower()
    if extensao == ".pgm":
        return ler_pgm(conteudo)
    if extensao == ".pbm":
        return ler_pbm(conteudo)
    raise ValueError("Use uma imagem PGM ou PBM, conforme o enunciado")


def bytes_pgm(imagem: ImagemCinza) -> bytes:
    cabecalho = f"P5\n{imagem.largura} {imagem.altura}\n255\n".encode("ascii")
    return cabecalho + bytes(imagem.dados)


def salvar_pgm(imagem: ImagemCinza, caminho: str | Path) -> None:
    Path(caminho).write_bytes(bytes_pgm(imagem))


def _bloco_png(tipo: bytes, dados: bytes) -> bytes:
    crc = binascii.crc32(tipo + dados) & 0xFFFFFFFF
    return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", crc)


def bytes_png(imagem: ImagemCinza) -> bytes:
    assinatura = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", imagem.largura, imagem.altura, 8, 0, 0, 0, 0)
    raster = bytearray()
    for y in range(imagem.altura):
        raster.append(0)
        inicio = y * imagem.largura
        raster.extend(imagem.dados[inicio:inicio + imagem.largura])
    return (
        assinatura
        + _bloco_png(b"IHDR", ihdr)
        + _bloco_png(b"IDAT", zlib.compress(bytes(raster), 9))
        + _bloco_png(b"IEND", b"")
    )


def salvar_png(imagem: ImagemCinza, caminho: str | Path) -> None:
    Path(caminho).write_bytes(bytes_png(imagem))
