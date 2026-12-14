# Vigía SEO de las webs de Jose

- `auditar.py DIST DOMINIO`: auditoría de una web ya compilada (títulos, descripciones, canonical, og, JSON-LD, h1, alt, sitemap, enlaces rotos, huérfanas).
- `plantillas/indexnow.py` y `indexnow.yml`: aviso a Bing/IndexNow, ya instalado en las cinco webs (14/12/2026).

Compilar cada web:
- critical-meridian: `python3 paginas.py && python3 build.py` → `dist/`
- calcuradora-pisos: `python3 scripts/secciones.py && python3 scripts/generar.py` → `public/`
- oposiciones-web: `python3 src/build.py` → `dist/`
- precio-real-del-alquiler: `python3 alquiler-municipios/src/build.py` → `alquiler-municipios/dist/`
- umbral-proyecto: `npm run build` → `web/dist/`

## Línea base (14/12/2026, tras los arreglos)
| Web | Páginas | Problemas principales que quedan |
|---|---|---|
| criticalmeridian.com | 83 | 11 títulos >65 caracteres (conceptos) |
| calculadorapisos.com | 52 | títulos largos en páginas por comunidad |
| plazaabierta.com | 11.821 | títulos largos (normal en convocatorias); 482 descripciones repetidas |
| preciorealdelalquiler.com | 3.552 | 337 títulos largos (municipios con nombre largo) |
| umbralradar.com | 267 | 11 títulos largos |
Ninguna tiene enlaces internos rotos. Falta: Search Console y Bing Webmaster Tools (los da de alta Jose).
