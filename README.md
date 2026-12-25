# Lagadha Engine — research edition

Open [the research portal](docs/index.html) locally in a browser after cloning this branch. GitHub renders HTML as source; no live Pages deployment is configured by this commit.

## Reproduce
Python 3.9+, no dependencies:
```sh
python src/lagadha.py --test --export data
python -m unittest discover -s tests
python src/lagadha.py --day 915/62
```
- [Engine](src/lagadha.py)
- [Daily calendar](data/four_yuga_daily.csv)
- [4758-day exile scan](data/exile_4758.csv)
- [4764-day experiment](data/exile_4764.csv)
- [Research methodology](research/methodology.md)
- [Validation](tests/test_engine.py)

This is an exact mean-motion reconstruction, not a historical date proof. Four yugas are a research window, not an attested supercycle.