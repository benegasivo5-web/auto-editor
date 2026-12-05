import os
import sys
import subprocess
import whisper
import pysrt
from datetime import timedelta

def formatear_tiempo_ass(segundos):
    td = timedelta(seconds=segundos)
    total_segundos = int(td.total_seconds())
    horas = total_segundos // 3600
    minutos = (total_segundos % 3600) // 60
    segs = total_segundos % 60
    centesimas = int((segundos - int(segundos)) * 100)
    return f"{horas}:{minutos:02d}:{segs:02d}.{centesimas:02d}"

def cortar_silencios(video_entrada, video_sin_silencios):
    print("1/3 -> Cortando silencios y pausas muertas con auto-editor...")
    comando = [
        "auto-editor", video_entrada,
        "--margin", "0.15sec",
        "--edit", "audio:threshold=4%",
        "-o", video_sin_silencios
    ]
    subprocess.run(comando, check=True)

def generar_subtitulos_dinamicos(video_sin_silencios, archivo_ass, modelo="medium"):
    print(f"2/3 -> Transcribiendo audio en español con Whisper ({modelo})...")
    model = whisper.load_model(modelo)
    resultado = model.transcribe(video_sin_silencios, language="es", word_timestamps=True)

    # Plantilla ASS estilo Reels / TikTok (letra gruesa blanca con borde negro, centrada abajo)
    encabezado_ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial Black,72,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,60,60,380,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lineas_eventos = []
    # Agrupa de a 3 palabras para lectura rápida y dinámica
    for segmento in resultado["segments"]:
        palabras = segmento.get("words", [])
        for i in range(0, len(palabras), 3):
            grupo = palabras[i:i+3]
            if not grupo:
                continue
            inicio = formatear_tiempo_ass(grupo[0]["start"])
            fin = formatear_tiempo_ass(grupo[-1]["end"])
            texto = " ".join([p["word"].strip().upper() for p in grupo])
            lineas_eventos.append(f"Dialogue: 0,{inicio},{fin},Default,,0,0,0,,{texto}")

    with open(archivo_ass, "w", encoding="utf-8") as f:
        f.write(encabezado_ass + "\n".join(lineas_eventos))

def quemar_subtitulos(video_sin_silencios, archivo_ass, video_final):
    print("3/3 -> Exportando video final con subtítulos quemados...")
    comando = [
        "ffmpeg", "-y",
        "-i", video_sin_silencios,
        "-vf", f"ass={archivo_ass}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        video_final
    ]
    subprocess.run(comando, check=True)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python editar.py ruta_del_video.mp4")
        sys.exit(1)

    video_crudo = sys.argv[1]
    base = os.path.splitext(video_crudo)[0]
    video_cortado = f"{base}_cortado.mp4"
    subtitulos_ass = f"{base}_subs.ass"
    video_salida = f"{base}_EDITADO.mp4"

    cortar_silencios(video_crudo, video_cortado)
    generar_subtitulos_dinamicos(video_cortado, subtitulos_ass)
    quemar_subtitulos(video_cortado, subtitulos_ass, video_salida)
    print(f"¡Listo! Archivo generado: {video_salida}")
