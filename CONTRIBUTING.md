# Contributing

Start with an issue describing the data, expected behavior and actual behavior. Use synthetic fixtures or data you have permission to redistribute. Do not attach broker credentials or proprietary strategies.

Run `python -m unittest discover -s tests -v` before submitting changes. Signal changes need a causal test: appending future bars must not change earlier signals. Execution changes need tests for gaps, ambiguous OHLC bars and costs. Document assumptions and limitations alongside changes. Disclose relevant AI assistance honestly where required.
