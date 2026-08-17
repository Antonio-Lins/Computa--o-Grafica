# Arquivo principal do projeto.

from __future__ import annotations

import os
import sys


def main() -> None:
    teste_fumaca = "--smoke-test" in sys.argv
    if teste_fumaca:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

    from cg.ui import Aplicacao

    aplicacao = Aplicacao()
    if teste_fumaca:
        aplicacao.teste_fumaca()
    else:
        aplicacao.rodar()


if __name__ == "__main__":
    main()
