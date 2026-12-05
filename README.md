# Auto-Editor Vertical (GitHub + Google Colab)

Pipeline automatizado para editar videos verticales (Reels / TikTok / Shorts) en la nube sin exigir tu PC local:
1. Recorta pausas y silencios automáticamente (`auto-editor`).
2. Transcribe el audio en español con marcas de tiempo por palabra (`Whisper`).
3. Genera subtítulos dinámicos de a 3 palabras en mayúsculas con borde negro y los exporta listos (`FFmpeg`).

## Uso rápido en Google Colab
1. Subí estos archivos a un repositorio en tu cuenta de GitHub.
2. Abrí `Auto_Editor_Colab.ipynb` en [Google Colab](https://colab.research.google.com/) (activá **Entorno de ejecución > Cambiar tipo de entorno de ejecución > GPU T4**).
3. Ejecutá las 3 celdas apuntando al video subido en tu Google Drive.
