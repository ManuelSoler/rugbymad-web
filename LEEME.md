# Web MAD Rugby Boadilla (prototipo)

Sitio 100 % estático. Lo que se publica es la carpeta `public/`.

- `src/*.html`: contenido de cada página (solo el cuerpo). Aquí se editan los textos.
- `src/patrocinadores.json`: lista de patrocinadores (logo, enlace y cuál es el principal).
- `tools/construir.py`: añade cabecera, menú, cinta de patrocinadores y pie, y genera `public/*.html`.
- `tools/actualizar_frm.py`: descarga clasificación y calendario de la Federación y genera `public/data/frm.json`.
  Los identificadores de competición y grupo están al principio del fichero y cambian cada temporada o fase.
- `public/assets/`: estilos, JavaScript e imágenes.

## Uso

    python3 tools/construir.py          # tras cambiar algo en src/
    python3 tools/actualizar_frm.py     # para refrescar los datos de la FRM
    python3 -m http.server 8123 --directory public   # verla en http://localhost:8123

Los avisos amarillos «Pendiente» marcan contenido que falta por aportar.
