# Manim and data visualization demos

Five demos, from plain Manim videos to an interactive embedding explorer. All data here is either synthetic (made by the scripts in this folder) or computed from a public model. Nothing comes from a real company system.

| Folder or file | What it is | Runs where |
| --- | --- | --- |
| `odd_squares.py`, `OddSquares.mp4` | Visual proof that 1 + 3 + 5 + ... + (2n - 1) = n² | Manim Community |
| `data_and_3d.py`, `DataStory.mp4`, `Surface3D.mp4` | Animated line chart that morphs into a bar chart; rippling 3D surface | Manim Community |
| `dashboard/` | "Signal Explorer": web traffic dashboard with a brushable time series and a 3D week-by-hour surface | Claude dashboard (see below) |
| `assortment/` | "Fall Assortment Sell-Through": store x SKU sell-through for engine-recommended vs planner-added SKUs | Claude dashboard (see below) |
| `embeddings/` | "Embedding Explorer": 3D projector for word and passage embeddings, analogy calculator, RAG walkthrough, four ManimGL clips | Any browser |

## Published versions

These links are private to the owner until shared from each page's Share menu.

- Embedding Explorer: https://claude.ai/artifact/88f22ZuAR28vapp7YGfobo
- Fall Assortment Sell-Through: https://claude.ai/artifact/SaFvrXENZpDuUxr54YDk1Y
- Signal Explorer: https://claude.ai/artifact/PzUiWEsjfAYRkX72ahvJon

## 1. Embedding Explorer (`embeddings/`)

The page in `embeddings/site/` is self-contained: open it from any static web server. It needs a server rather than double-clicking the file, because it loads `projector.json` with `fetch`.

```bash
cd embeddings/site
python3 -m http.server 8000
```

Then open http://localhost:8000. The page loads its fonts from Google Fonts; without internet it falls back to system fonts.

### Rebuild the data and clips

1. Create an environment and install the pinned packages:

```bash
python3 -m venv .venv-gl
```

```bash
.venv-gl/bin/pip install -r requirements-manimgl.txt
```

2. Download the model (about 90 MB) from Hugging Face:

```bash
mkdir -p model && curl -L -o model/model.onnx https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/main/onnx/model.onnx && curl -L -o model/tokenizer.json https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/main/tokenizer.json
```

3. Embed the words, passages and questions in `embeddings/corpus.py`. This writes `projector.json`, `vectors.npy` and `qvectors.npy`:

```bash
mkdir -p build && cd embeddings && ../.venv-gl/bin/python embed.py ../model ../build && cd ..
```

4. Render the four clips with ManimGL. On a machine with a display, drop the `xvfb-run -a` prefix:

```bash
cd embeddings && for s in WordsAsVectors CosineSimilarity WordCloud3D RagPipeline; do EMB_DIR=../build xvfb-run -a ../.venv-gl/bin/manimgl scenes.py $s -w -m --video_dir ../build/clips; done && cd ..
```

5. Copy the results into the site. The clip file names on the page are lower-case with hyphens:

```bash
cp build/projector.json embeddings/site/ && cp build/clips/WordsAsVectors.mp4 embeddings/site/clips/words-as-vectors.mp4 && cp build/clips/CosineSimilarity.mp4 embeddings/site/clips/cosine-similarity.mp4 && cp build/clips/WordCloud3D.mp4 embeddings/site/clips/word-cloud-3d.mp4 && cp build/clips/RagPipeline.mp4 embeddings/site/clips/rag-pipeline.mp4
```

To use your own documents, edit `PASSAGES` and `QUESTIONS` in `embeddings/corpus.py` and rerun steps 3 to 5. Questions must be listed there, because the page cannot run the model to embed new text.

Known quirks: `manimgl --fps` fails in 1.7.2 (it passes the number as text), so leave it out. Vectors in `projector.json` are stored at 8-bit precision, so cosines on the page can differ from the full model in the second decimal place.

## 2. Manim Community videos (`odd_squares.py`, `data_and_3d.py`)

Install the system packages first (Debian or Ubuntu shown; on macOS use `brew install ffmpeg pango pkg-config`):

```bash
sudo apt-get install -y ffmpeg pkg-config libcairo2-dev libpango1.0-dev
```

```bash
python3 -m venv .venv-ce && .venv-ce/bin/pip install -r requirements-manim-community.txt
```

```bash
.venv-ce/bin/manim -qh odd_squares.py OddSquares
```

```bash
.venv-ce/bin/manim -qm data_and_3d.py DataStory
```

```bash
.venv-ce/bin/manim -qm data_and_3d.py Surface3D
```

The scenes use plain `Text`, so no LaTeX install is needed.

## 3. The two dashboards (`dashboard/`, `assortment/`)

These pages are written for Claude's dashboard artifact type. Their scripts call a `dash` runtime (`dash.data`, `dash.calc`, `dash.draw`, `dash.params`) that only exists inside that dashboard, so `index.html` will not run on its own in a browser.

- To keep using them, open the published links above.
- To rebuild one in another Claude session, give it the folder and ask for a new dashboard from the `index.html` and the data file.
- To port one to another tool (for example a plain web page, Streamlit or a BI tool), the reusable parts are the data generators (`gen_data.py`, `gen_assortment.py`), the JSON data, and the calculations in each `dash.calc(...)` block, which are plain JavaScript over the rows.

Regenerate the sample data with Python 3 (standard library only):

```bash
cd dashboard && python3 gen_data.py . && cd ..
```

```bash
cd assortment && python3 gen_assortment.py . && cd ..
```

Both generators use a fixed random seed, so they produce the same numbers every time.

## Single-file versions (`standalone/`)

`standalone/build_standalone.py` packs each demo into one offline HTML file, with its data, video clips and the d3 library embedded, plus `manim-demos-all.html`, which holds all of them as tabs. The two dashboards run on `standalone/dash-shim.js`, a small stand-in for the Claude dashboard runtime. Open any of the files straight from disk; no server or internet connection is needed. Fonts come from Google Fonts when online and fall back to system fonts offline.

Rebuild them after changing any demo. The script needs d3 v7 (for example from `npm install d3@7.9.0`):

```bash
python3 standalone/build_standalone.py node_modules/d3/dist/d3.min.js standalone/dist
```

The all-in-one file needs a 2023 or later version of Chrome, Edge, Firefox or Safari, because it unpacks each tab with the browser's built-in gzip support.

## Versions used

Python 3.13. Manim Community 0.22.1. ManimGL 1.7.2. Model: sentence-transformers/all-MiniLM-L6-v2 (ONNX build).
