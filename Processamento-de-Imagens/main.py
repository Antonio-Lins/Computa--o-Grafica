from __future__ import annotations

import sys

from pdi.interface import executar


def smoke_test() -> None:
    from pdi.filtros import aplicar_filtro
    from pdi.modelo import ImagemCinza

    imagem = ImagemCinza(3, 3, [0, 20, 40, 60, 80, 100, 120, 140, 160])
    aplicar_filtro(imagem, "media", 3)
    print("smoke-test: ok")


if __name__ == "__main__":
    if "--smoke-test" in sys.argv:
        smoke_test()
    else:
        executar()
