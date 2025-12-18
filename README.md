## NYU Project Part 4 (Scaffold)

### Structure

- `data/`: put your `.csv` files here (example: `data/sample.csv`)
- `database/`: SQLite schema + DB helpers
- `ml_module/`: sentiment analysis logic
- `webapp/`: Flask web app (HTML in `webapp/templates/`)
- `run_pipeline.py`: one-click CSV → sentiment → SQLite
- `requirements.txt`: Python deps

### Quick start

Install deps:

```bash
pip install -r requirements.txt
```

Seed the database (reads all `data/*.csv`, writes `database/app.db`):

```bash
python database/seed_data.py
```

Backwards-compatible alias (does the same thing):

```bash
python run_pipeline.py
```

Run the web app:

```bash
python webapp/app.py
```

Optional: override DB path:

```bash
NYU_P4_DB=/path/to/app.db python webapp/app.py
```


