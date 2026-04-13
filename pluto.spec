# pluto.spec
block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('assets/pluto.ico', 'assets'),
        ('assets', 'assets'),
    ],
    hiddenimports=[
        'PyQt6',
        'pystray',
        'PIL',
        'langchain',
        'langchain_openai',
        'langchain_core',
        'sqlalchemy',
        'chromadb',
        'edge_tts',
        'whisper',
        'sounddevice',
        'soundfile',
        'cv2',
        'win32gui',
        'win32ui',
        'win32con',
        'requests',
        'ddgs',
        'PyPDF2',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    name='PLUTO',
    debug=False,
    strip=False,
    upx=True,
    console=False,          # no terminal window
    icon='assets/pluto.ico'
)