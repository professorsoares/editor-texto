# EditorTexto v3 (PySide6)

Incrementos: gutter adaptativo, tema escuro, múltiplas abas, logs de macros, validador de atalhos, permissões por macro, novos templates (inclui Alternar comentário).


## Executar
```bash
    python -m venv .venvEditorTexto

    .venvEditorTexto\Scripts\activate

    python -m pip install --upgrade pip

    pip install -r requirements.txt
```

## Executar
```bash
 python -m src.app
```

## Empacotar (PyInstaller)
Windows:
```bash
pyinstaller --noconfirm --windowed --name "EditorTexto" --icon assets/icons/app.ico   --add-data "assets/icons/*;assets/icons" src/app.py
``` 