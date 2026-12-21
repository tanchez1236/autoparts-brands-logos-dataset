# Autoparts Brands Logos Dataset

An open dataset of auto parts brand logos, generated through automated scraping,
image cleaning, and validation.

Each brand logo is published in three ready-to-use variants:

- `thumb` (max 100 px)
- `optimized` (max 240 px)
- `original` (full available resolution)

## Quick Usage

Each brand is represented as one entry in `data/logos.json`:

```json
{
  "name": "Bosch",
  "slug": "bosch",
  "image": {
    "thumb": "https://raw.githubusercontent.com/tanchez1236/autoparts-brands-logos-dataset/master/logos/thumb/bosch.png",
    "optimized": "https://raw.githubusercontent.com/tanchez1236/autoparts-brands-logos-dataset/master/logos/optimized/bosch.png",
    "original": "https://raw.githubusercontent.com/tanchez1236/autoparts-brands-logos-dataset/master/logos/original/bosch.png"
  }
}
```

## Repository Structure

```text
autoparts-brands-logos-dataset/
├── brands-list.txt
├── requirements.txt
├── logo_manager.bat        # lanzador de un clic (Windows)
├── logo_manager.command    # lanzador de un clic (macOS)
├── data/
│   └── logos.json
├── logos/
│   ├── original/
│   ├── optimized/
│   └── thumb/
├── dataset/
│   └── <slug>/
│       ├── logo.png
│       ├── 001.png ...
│       └── metadata.json
├── scrapers/
│   ├── autodoc_scraper.py
│   ├── rockauto_scraper.py
│   ├── eurocarparts_scraper.py
│   ├── bing_scraper.py
│   ├── dom_logo_scraper.py
│   ├── google_images_scraper.py
│   └── utils/
│       ├── cleaners.py
│       ├── downloader.py
│       └── validators.py
└── tools/
    ├── dataset_manager.py   # helpers de slugs, metadata y sincronización
    ├── process_logos.py
    ├── generate_data.py
    ├── manage_logos.py
    ├── logo_manager/         # gestor web interactivo
    │   ├── app.py
    │   ├── templates/index.html
    │   └── static/
    ├── trim_logos.py         # recorta los márgenes de los logos existentes
    ├── count.py
    ├── dedupe.py
    └── verify.py
```

## Fuente de verdad

`dataset/<slug>/` es la fuente de verdad. Una carpeta representa una marca,
aunque todavía no tenga imagen. `brands-list.txt` se deriva automáticamente
desde esas carpetas y no debe editarse manualmente.

Las variantes de `logos/` y `data/logos.json` son archivos generados. El gestor
web mantiene esas capas sincronizadas y publica los cambios mediante Git.

## Gestor web de logos

Interfaz local para revisar y mantener el dataset sin ejecutar scripts a mano:
listado con buscador, agregar marcas, reemplazar o quitar el logo de una marca y
eliminar marcas.

```bash
pip install -r requirements.txt
python tools/logo_manager/app.py          # abre http://127.0.0.1:5000
```

En Windows haz **doble clic en `logo_manager.bat`**: verifica que haya Python 3.9+,
instala automáticamente lo que falte (Flask, Pillow y requests, más el backend para
SVG) y abre la aplicación en el navegador. Si el puerto 5000 está ocupado:
`logo_manager.bat --port 5050`.

En macOS haz **doble clic en `logo_manager.command`**: crea un entorno virtual en
`.venv` si no existe, instala las dependencias que falten y abre la app. Si al clonar
el archivo no tiene permiso de ejecución, ejecuta una vez `chmod +x logo_manager.command`.

Opciones de la app: `--port 5050`, `--host 0.0.0.0` y `--no-browser`.

Qué permite hacer:

- **Buscar** por nombre o slug mientras escribes (atajo `/`).
- **Cambiar el tamaño** de las tarjetas (S / M / L) para revisar los logos sin
  esfuerzo; la preferencia se recuerda en el navegador.
- **Agregar una marca**: nombre + imagen (arrastrar y soltar o seleccionar
  archivo). Acepta PNG, JPG, WEBP, GIF y SVG; los SVG se convierten a PNG con
  `cairosvg` o, si no está disponible, con `resvg-py` (el `.bat` lo instala
  automáticamente).
- **Recorte automático**: al subir o reemplazar una imagen se eliminan los márgenes
  vacíos (transparentes y blancos) alrededor del logo, sin recortar nada del propio
  logo, para que quede lo más grande posible dentro del marco.
- **Reemplazar un logo**: clic en la tarjeta y "Cambiar imagen", o arrastra una
  imagen directamente sobre la tarjeta.
- **Quitar el logo** de una marca (la marca se mantiene) o **eliminar la marca**
  completa.
- Filtrar las marcas **sin logo**.
- **Publicar cambios**: crea un commit con los cambios del dataset y lo sube a
  la rama actual de GitHub.

Cada cambio mantiene sincronizadas todas las capas del dataset:
`dataset/<slug>/logo.png`, `logos/{original,optimized,thumb}/<slug>.png`,
`brands-list.txt` y `data/logos.json`. El botón "Publicar cambios" valida el
resultado, crea el commit y hace push a la rama actual.

## Recortar los logos existentes

El gestor recorta el margen automáticamente al subir una imagen. Para aplicar el
mismo recorte a los logos que ya están en el dataset:

```bash
python tools/trim_logos.py --dry-run    # ver qué cambiaría, sin escribir nada
python tools/trim_logos.py              # recortar y republicar logos/ + logos.json
python tools/trim_logos.py --slug bosch # una sola marca
```

Por defecto solo recorta cuando se elimina al menos un 2 % del área (ajustable con
`--min-gain 0` para quitar también bordes de 1 px) y nunca aplica un recorte que
empeore el resultado de `tools/verify.py`. Es idempotente: ejecutarlo de nuevo no
cambia nada.

## Legal Notice

All logos are trademarks of their respective owners.

This dataset is provided for research, educational, and machine-learning
purposes. Before using logos in products, marketing, or publications, review the
applicable license terms, trademark policies, and source website terms.

## Dataset Scope

Focused on automotive aftermarket and parts brands, including categories such as:

- Braking, suspension, and steering
- Filters, lubrication, and seals
- Ignition, injection, and automotive electronics
- Lighting, HVAC, and cooling
- Bearings, transmissions, and engine components
- Batteries, tires, and technical accessories

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Pipeline heredado

Los scrapers y las herramientas de generación inicial se conservan para
mantenimiento histórico. El flujo actual de creación y actualización es el
gestor web.

### 1. Scrape logos from auto parts websites

Site scrapers download canonical logos directly into `dataset/<slug>/logo.png`.

```bash
# autodoc.es
python scrapers/autodoc_scraper.py --dataset-dir dataset

# rockauto.com
python scrapers/rockauto_scraper.py --dataset-dir dataset

# eurocarparts.com/brands
python scrapers/eurocarparts_scraper.py --dataset-dir dataset
```

### 2. (Optional) Enrich with search engines

If a brand is missing from catalog sources, you can fetch additional logos from
Google or Bing image APIs.

```bash
# Google Custom Search
export GOOGLE_CUSTOM_SEARCH_API_KEY="your_api_key"
export GOOGLE_CUSTOM_SEARCH_CX="your_cx"
python scrapers/google_images_scraper.py \
  --brands-file brands-list.txt --dataset-dir dataset --per-brand 5

# Bing Image Search
export BING_IMAGE_SEARCH_API_KEY="your_api_key"
python scrapers/bing_scraper.py \
  --brands-file brands-list.txt --dataset-dir dataset --per-brand 5
```

For a specific official domain:

```bash
python scrapers/dom_logo_scraper.py \
  --brand "Bosch" \
  --domain "https://www.boschaftermarket.com" \
  --dataset-dir dataset
```

### 3. Build publishable logo variants

```bash
python tools/process_logos.py

# Single brand
python tools/process_logos.py --slug bosch

# Overwrite existing outputs
python tools/process_logos.py --force
```

### 4. Generate `data/logos.json`

```bash
python tools/generate_data.py \
  --repo-url https://raw.githubusercontent.com/tanchez1236/autoparts-brands-logos-dataset/master
```

## Brand Metadata Format

`dataset/<slug>/metadata.json` typically follows:

```json
{
  "brand": "bosch",
  "name": "Bosch",
  "count": 4,
  "sources": ["autodoc", "eurocarparts", "bing"]
}
```

## Utility Scripts

```bash
# Count images by brand and sync metadata counters
python tools/count.py --dataset-dir dataset --sync-metadata

# Verify source-of-truth and published consistency
python tools/verify.py

# Add or update a brand logo
python tools/manage_logos.py --action add --brand "Bosch" --logo /path/to/logo.png --generate-data
python tools/manage_logos.py --action update --brand "Bosch" --logo /path/to/new-logo.png --generate-data

# Remove near-duplicates using perceptual hashing
python tools/dedupe.py --dataset-dir dataset --threshold 4
```

## Dataset Conventions

- One folder per brand slug (`bosch`, `mann-filter`, etc.)
- `logo.png` is the canonical logo from site scrapers
- `site.png` is extracted by `dom_logo_scraper`
- `001.png`, `002.png`, etc. are search-engine results
- Invalid/corrupt files should not be kept

## Contributing

Contributions are welcome.

Please use a fork + feature branch + pull request workflow so changes can be
reviewed and integrated cleanly.

1. Fork this repository.
2. Create a branch from `main` in your fork (for example: `feat/add-new-brands`).
3. Make your changes and run the full data pipeline when relevant.
4. Run validation tools before opening a PR:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
python tools/generate_data.py --output /tmp/logos.json --quiet
cmp data/logos.json /tmp/logos.json
python tools/verify.py
```

5. Open a Pull Request with a clear summary of what changed.

If your PR is approved, it can be merged and incorporated into future dataset
updates.
