# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[
        ("assets/caractere_binario.pbm", "assets"),
        ("images/*.pgm", "images"),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # Pygame detecta integrações opcionais presentes no Python do usuário.
    # O projeto não usa NumPy/OpenGL/pkg_resources; excluí-las torna o build
    # reproduzível e evita carregar dependências externas desnecessárias.
    excludes=[
        "numpy",
        "OpenGL",
        "OpenGL_accelerate",
        "pkg_resources",
        "setuptools",
        "psutil",
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="ProjetoComputacaoGrafica",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
