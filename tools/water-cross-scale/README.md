# Cross-scale water composition validator

Run from repository root:

```bash
python -m unittest discover -s tools/water-cross-scale -p 'test_*.py' -v
python tools/water-cross-scale/mutation_sweep.py --count 10000 --seed 20261218
python tools/water-cross-scale/validate.py cross-scale/scenario-v0.1.json --output /tmp/water-report.json
```

The positive fixture is synthetic. A PASS means only that the defined composition arithmetic and structure close under the fixture assumptions. It does not establish field truth, legal rights, Reserve compliance, water quality, potable safety, service adequacy or a construction design. Unknown mandatory data blocks rather than being coerced to zero.
