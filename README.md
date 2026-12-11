pindah-badak/
├── tools/                        # Dijalankan lokal (TIDAK ikut di-bundle Pygbag)
│   ├── procedural_cairo.py       # Fungsi procedural modelling dengan PyCairo
│   └── build_assets.py           # Render PyCairo -> Pillow -> game/assets/sprites/*.webp
├── game/                         # Folder target build: `pygbag game`
│   ├── main.py                   # Wajib bernama main.py di root folder game
│   ├── favicon.png               # Ikon tab browser (opsional)
│   ├── assets/
│   │   ├── sprites/              # Hasil baking dari PyCairo (.webp / .png)
│   │   └── audio/                # Audio wajib format .ogg
│   └── src/
│       ├── scene_graph.py        # Base class SceneNode & transformasi hirarki
│       ├── procedural.py         # Procedural assembly & pemotongan balok saat runtime
│       ├── entities.py           # TowerNode, BlockNode, CraneNode, CameraNode
│       ├── __init__.py
│       ├── menu_scene.py
│       ├── game_scene.py
│       ├── tantangan_scene.py
│       ├── kejarWaktu_scene.py        
│       └── game_state.py         # Logika stack builder, skor, fisika ayunan
└── requirements.txt              # pygame-ce, pycairo, pillow, pygbag
