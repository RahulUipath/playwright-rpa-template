# playwright-rpa-template
Python Playwright RPA bot template with retries, logging, and environment-based config.

## Setup
```
pip install -r requirements.txt
playwright install chromium
```

## Run
```
BOT_BASE_URL=https://your-portal BOT_USERNAME=user BOT_PASSWORD=secret python main.py
```

## Config (environment variables)
| Variable | Default |
|---|---|
| BOT_BASE_URL | https://example.com |
| BOT_USERNAME / BOT_PASSWORD | empty |
| BOT_HEADLESS | 1 |
| BOT_MAX_RETRIES | 3 |
| BOT_TIMEOUT_MS | 30000 |

## Behavior
- Retries timeouts with linear backoff
- Per-item error isolation with a screenshot saved on failure
- Logs to bot.log and console
# playwright-rpa-template
Python Playwright RPA bot template with retries, logging, and config
