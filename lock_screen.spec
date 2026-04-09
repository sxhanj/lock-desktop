# -*- mode: python ; coding: utf-8 -*-

import os

block_cipher = None

# 收集所有图片文件
images = []
images_dir = 'Images'
if os.path.exists(images_dir):
    for filename in os.listdir(images_dir):
        if filename.endswith('.png'):
            images.append((os.path.join(images_dir, filename), images_dir))

a = Analysis(
    ['lock_screen.py'],
    pathex=[],
    binaries=[],
    datas=images,
    hiddenimports=['PIL._tkinter_finder'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='LockScreen_Python',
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
    icon=None,
)
