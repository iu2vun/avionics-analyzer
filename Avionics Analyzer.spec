# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules

hiddenimports = ['PySide6.QtSvg', 'sources', 'engine', 'dsp_modes', 'dsp_spectrum', 'aircraft', 'windows', 'windows_tx', 'interrogator', 'testset', 'tx', 'loopback', 'xpanel']
hiddenimports += collect_submodules('pyqtgraph')


a = Analysis(
    ['app.py'],
    pathex=['xpdr'],
    binaries=[],
    datas=[('assets', 'assets'), ('tornado_laboratori_logo.svg', '.'), ('xpdr\\tornado_laboratori_logo.svg', 'xpdr')],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='Avionics Analyzer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets\\icon.ico'],
)
