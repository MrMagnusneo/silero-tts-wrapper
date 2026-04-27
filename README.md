# silero-tts-wrapper

## Contents
- [Русский](#русский)
- [English](#english)

## Русский

### О проекте
`silero-tts-wrapper` - небольшой wrapper и CLI для Silero TTS. Модель автоматически скачивается через `torch.hub` при первом запуске и сохраняется в стандартный cache PyTorch.

Оригинальный проект: https://github.com/snakers4/silero-models

### Структура
- `silero_tts/` - Python-пакет, wrapper и CLI.
- `pyproject.toml` - зависимости и console script.

### Установка
```bash
cd /home/x13/VScodeProjects/tts/silero-tts-wrapper
python -m pip install -e .
```

### Сборка
Сборка Python-пакета:

```bash
cd /home/x13/VScodeProjects/tts/silero-tts-wrapper
python -m pip install build
python -m build
```

Сборка одного исполняемого файла через PyInstaller:

```bash
cd /home/x13/VScodeProjects/tts/silero-tts-wrapper
python -m pip install pyinstaller
python -m PyInstaller --clean --onefile --name silero-tts-wrapper --collect-all torch --collect-all numpy --collect-all soundfile silero_tts/__main__.py
```

На Linux результат будет в `dist/silero-tts-wrapper`, на Windows - в `dist\silero-tts-wrapper.exe`.
Модели Silero не встраиваются в файл программы: они автоматически скачиваются через `torch.hub` при первом запуске.

### CLI
```bash
python -m silero_tts --text "Привет от Silero" --out out.wav
```

После установки:

```bash
silero-tts-wrapper --text "Привет от Silero" --out out.wav
```

Выбор модели и голоса:

```bash
python -m silero_tts \
  --language ru \
  --model-id v4_ru \
  --speaker baya \
  --sample-rate 48000 \
  --text "Привет" \
  --out ru.wav
```

Список доступных моделей из metadata Silero:

```bash
python -m silero_tts --list-models
```

Чтобы обновить cache `torch.hub` перед выводом списка:

```bash
python -m silero_tts --list-models --refresh-model-list
```

### API
```python
from silero_tts import SileroTTSEngine

engine = SileroTTSEngine(language="ru", model_id="v4_ru")
engine.synthesize_to_file("Привет из API", "out.wav", speaker="baya")

for model in SileroTTSEngine.list_models():
    print(model.language, model.model_id)
```

## English

### About
`silero-tts-wrapper` is a small wrapper and CLI wrapper for Silero TTS. The model is downloaded automatically through `torch.hub` on first use and stored in the normal PyTorch cache.

Original project: https://github.com/snakers4/silero-models

### Layout
- `silero_tts/` - Python package, API, and CLI.
- `pyproject.toml` - dependencies and console script.

### Install
```bash
cd /home/x13/VScodeProjects/tts/silero-tts-wrapper
python -m pip install -e .
```

### Build
Build the Python package:

```bash
cd /home/x13/VScodeProjects/tts/silero-tts-wrapper
python -m pip install build
python -m build
```

Build a single executable with PyInstaller:

```bash
cd /home/x13/VScodeProjects/tts/silero-tts-wrapper
python -m pip install pyinstaller
python -m PyInstaller --clean --onefile --name silero-tts-wrapper --collect-all torch --collect-all numpy --collect-all soundfile silero_tts/__main__.py
```

On Linux the result is `dist/silero-tts-wrapper`; on Windows it is `dist\silero-tts-wrapper.exe`.
Silero models are not bundled into the executable: they are downloaded automatically through `torch.hub` on first use.

### CLI
```bash
python -m silero_tts --text "Привет от Silero" --out out.wav
```

After installation:

```bash
silero-tts-wrapper --text "Привет от Silero" --out out.wav
```

Choose model and voice:

```bash
python -m silero_tts \
  --language ru \
  --model-id v4_ru \
  --speaker baya \
  --sample-rate 48000 \
  --text "Привет" \
  --out ru.wav
```

List available models from Silero metadata:

```bash
python -m silero_tts --list-models
```

Refresh the `torch.hub` cache before listing:

```bash
python -m silero_tts --list-models --refresh-model-list
```

### API
```python
from silero_tts import SileroTTSEngine

engine = SileroTTSEngine(language="ru", model_id="v4_ru")
engine.synthesize_to_file("Привет из API", "out.wav", speaker="baya")

for model in SileroTTSEngine.list_models():
    print(model.language, model.model_id)
```
