# GX template: configured logical assets, plain GX suites

```bash
cd /Users/aditya-home/experiment/great_expectations
conda activate py312
pip install -r requirements.txt
python data/generate_sample_data.py
python run.py                 # every suite in suites/
python run.py suites/health_wind_data.yaml
```

| File | Owner | Role |
|---|---|---|
| `assets.yaml` | platform team | sources and logical assets; assets chain from other assets |
| `prep.py` | platform team | generic builder for anything in `assets.yaml` |
| `suites/*.yaml` | any team | a plain GX `ExpectationSuite`; `meta.asset` says which logical asset it runs on |
| `run.py` | platform team | generic runner: build the asset, validate with GX, list failing keys |
| `data/generate_sample_data.py` | demo | fake `health` and `raw_data` tables |
| `requirements.txt` | - | packages for conda env `py312` |
| `docs/design.html` | - | full design write-up; open it in a browser |

Adding a test never needs Python. Either add a suite file using built-in expectations, or, if the column it needs doesn't exist yet, add a metric to `assets.yaml`.
