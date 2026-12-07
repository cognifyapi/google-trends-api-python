# google-trends-api by cognifyapi

[![PyPI version](https://img.shields.io/pypi/v/google-trends-api-python.svg)](https://pypi.org/project/google-trends-api-python/)
[![Python versions](https://img.shields.io/pypi/pyversions/google-trends-api-python.svg)](https://pypi.org/project/google-trends-api-python/)
[![License: MIT](https://img.shields.io/pypi/l/google-trends-api-python.svg)](https://github.com/cognifyapi/google-trends-api-python/blob/main/LICENSE)

A small Python client for the [CognifyAPI Google Trends API](https://cognifyapi.com/google-trends). Get live trending topics, keyword analysis, side-by-side comparisons, trend suggestions and search autocomplete as structured JSON.

**[Get an API key (free trial)](https://studio.cognifyapi.com/)**

## Install

```
pip install google-trends-api-python
```

Requires Python 3.10 or newer.

## Quickstart

```python
from google_trends_api-python import GoogleTrendsAPI

client = GoogleTrendsAPI(api_key="YOUR_COGNIFY_API_KEY")
result = client.trending_now(country="US")

print(result.status)   # "success"
print(result.data)     # the trending topics
```

You can also set the key once in your environment and omit `api_key`:

```
export COGNIFY_API_KEY="YOUR_COGNIFY_API_KEY"
```

## Usage

### Trending now

```python
result = client.trending_now(
    country="US",
    time="4",               # hours back
    enable_related=True,
    enable_time_series=False,
    article_count=3,
)
```

### Top / rising searched queries

```python
result = client.searched_queries(country="US", time="now 7-d", category="0")
```

### Explore a keyword

```python
result = client.explore(
    "electric cars",
    country="US",
    time="now 7-d",
    enable_related_queries=True,
    enable_interest_by_region=True,
    enable_interest_over_time=True,
)
```

### Compare two keywords

```python
result = client.compare("python", "rust", country="US", time="now 7-d")
```

### Trend suggestions and autocomplete

```python
client.suggestions("elec")
client.autocomplete("how to")
```

### Categories

```python
client.categories()     # valid values for the `category` parameter
```

### Raw JSON

Every method returns a `TrendsResult`:

```python
result.raw          # the full API response, untouched
result.data         # response["data"] if present, otherwise the whole response
result.status       # "success"
result.get("key")   # read a top-level key
result.to_json()    # pretty-printed JSON string
```

### Use as a context manager

```python
with GoogleTrendsAPI() as client:
    print(client.autocomplete("tesla").data)
```

### Error handling

```python
from google_trends_api import (
    AuthenticationError, RateLimitError, APIError, GoogleTrendsAPIError,
)

try:
    client.trending_now()
except AuthenticationError:
    ...   # bad or missing API key
except RateLimitError:
    ...   # too many requests or quota used up
except APIError as exc:
    print(exc.status_code, exc)
except GoogleTrendsAPIError:
    ...   # network problem or any other library error
```

## Command line

```
google-trends-api now --country US --related            # live trending topics
google-trends-api queries --time "now 7-d"              # top / rising queries
google-trends-api explore "electric cars" --over-time   # keyword analysis
google-trends-api compare python rust                   # compare two keywords
google-trends-api suggestions elec                      # trend suggestions
google-trends-api autocomplete "how to"                 # search autocomplete
google-trends-api categories                            # list categories
```

Output is JSON. Pass `--api-key` or set `COGNIFY_API_KEY`.

## API reference

`GoogleTrendsAPI(api_key=None, base_url="https://api.cognifyapi.com", timeout=30.0, session=None)`

| Method | Endpoint | Description |
| --- | --- | --- |
| `trending_now(country="US", time="4", enable_related=False, enable_time_series=False, tz="300", article_count=0)` | `/google-trends-now` | Live trending topics |
| `searched_queries(country="US", time="now 7-d", category="0")` | `/trends-searched-queries` | Top / rising search queries |
| `explore(keyword, country="US", time="now 7-d", sub_region="region", category="0", enable_related_queries=True, enable_interest_by_region=False, enable_interest_over_time=False)` | `/trends-explore-search-terms` | Detailed keyword analysis |
| `compare(keyword_one, keyword_two, ...)` | `/trends-explore-compare-search-terms` | Side-by-side comparison |
| `suggestions(keyword)` | `/trends-suggestions` | Predictive trends from a partial keyword |
| `autocomplete(query)` | `/getGoogleSearchAutoComplete` | Real-time query completion |
| `categories()` | `/getTrendingCategories` | Available categories |

## Development

```
git clone https://github.com/cognifyapi/google-trends-api-python.git
cd google-trends-api
pip install -e ".[dev]"
pytest
```

## Links

- [API documentation](https://cognifyapi.com/docs/google-trends-docs)
- [Google Trends API](https://cognifyapi.com/google-trends)
- [CognifyAPI](https://cognifyapi.com/)
- [Report an issue](https://github.com/cognifyapi/google-trends-api-python/issues)

## License

MIT. See [LICENSE](LICENSE).
