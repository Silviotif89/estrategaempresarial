# Escenas 3D para la sesión de Planeación Estratégica

Nueve escenas originales, sin audio, generadas con Blender 4.3.2. El panel cambia de escena al avanzar por los temas; la síntesis se reutiliza para el cierre. Los clips y sus fotogramas de portada se sirven desde `movimiento/`.

Para generar los fotogramas con Blender en segundo plano:

```sh
blender --background --factory-startup --python fuentes/escenas_blender.py -- frames
```

Para crear un MP4 web de un tema:

```sh
ffmpeg -framerate 12 -i frames/evidencia/frame-%04d.png -c:v libx264 -crf 23 -pix_fmt yuv420p -movflags +faststart movimiento/evidencia.mp4
```

La ilustración es didáctica y no representa resultados reales.
