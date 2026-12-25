# Contributing

Thanks for your interest in Freight Invoice Audit.

## Ways to help

- Report a bug with a small synthetic CSV that shows the problem. Please do not share real carrier invoices or company data.
- Suggest a check that would help in daily freight work, such as a new flag or a clearer report.
- Improve the documentation with plain examples.

## Development

Clone the repository and run the tests:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Please keep changes small, add a test for new behaviour, and use synthetic data only in examples and tests. The project has no third party dependencies and supports Python 3.9 or later, so new code should stay within the standard library.
