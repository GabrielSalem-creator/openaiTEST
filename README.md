# Hedge Fund Analysis Pipeline

This project provides a command-line workflow that mirrors the user-provided prototype: it fetches hedge fund and insider-transaction data via a scraping API and then pushes the aggregated dataset through an LLM for deeper analysis.

## Features

- Resilient wrapper around the Deep Scraper API with configurable retries and headers.
- Structured combination of multiple query responses for downstream processing.
- LLM analysis step powered by OpenAI-compatible models (tested against OpenRouter).
- CLI flags to control timing, retries, and to skip the analysis stage for debugging.

## Requirements

- Python 3.11+
- `requests`
- `openai`

Install dependencies with:

```bash
pip install -r requirements.txt
```

For local development against the source tree use editable mode so the `src/` layout is discoverable:

```bash
pip install -e .
```

Or, if you prefer `pipx` for isolated execution:

```bash
pipx run --spec "." hedgefund
```

## Configuration

All configuration is read from environment variables. The most important ones are:

- `SCRAPER_API_URL` – Override the default scraper endpoint.
- `SCRAPER_HEADERS_JSON` – JSON-encoded headers to send with scraper requests.
- `OPENAI_BASE_URL` – Base URL for the OpenAI-compatible API (defaults to OpenRouter).
- `OPENAI_MODEL` – Chat completion model identifier.
- `OPENAI_API_KEY` – **Required** API key for the LLM step.

Example usage:

```bash
export OPENAI_API_KEY="sk-your-key"
python -m hedgefund_analyzer "SEC insider transactions october 2025 hedge fund activity"
```

Add `--no-analyze` if you only need to gather raw data:

```bash
python -m hedgefund_analyzer "SEC insider transactions" --no-analyze
```

## Development

Run the CLI from source (after installing in editable mode) or by adjusting `PYTHONPATH`:

```bash
python -m hedgefund_analyzer --help
```

The scraper client performs real HTTP requests. To avoid unnecessary network traffic in tests, mock `ScraperClient.deep_scrape` when writing automated test suites.
