# Animaciones originales de la sesión 1

Los videos en `../movimiento-fiel/` se reproducen localmente en la página como MP4 silenciosos. Son reconstrucciones didácticas, no registros históricos. La cámara no tiene marcas y las escenas no son diagramas técnicos del prototipo.

- `camera.py`: modelo, iluminación y animaciones de la cámara, el prototipo y la transición al sensor.
- `render-camera.sh`: exportación H.264, compatible con Blender 4.3 y FFmpeg. Ejemplo: `sh render-camera.sh camera`; los otros argumentos son `prototipo` y `transicion`.
- `escenas_blender_uam.py`: quince visuales didácticos (cafetería, clínica, planificación, mapa mental, etc.). Ejecutar en segundo plano con `blender -b -P escenas_blender_uam.py`. Consultá el script para la selección de escenas.
