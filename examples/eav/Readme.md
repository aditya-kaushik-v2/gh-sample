# EAV examples

Same lessons as `examples/pivoted`, on entity-attribute-value rows:
`device_id`, `sensor`, `value`.

A Great Expectations check reads one column. In EAV, `value` holds every sensor, so each example keeps the rows for one sensor first and then checks `value`.

```bash
conda run -n py312 python examples/eav/run_all.py
conda run -n py312 python examples/eav/01_single_expectation.py
```
