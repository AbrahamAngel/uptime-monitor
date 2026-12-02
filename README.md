# Website Uptime Monitor

A real-time website uptime monitoring dashboard built with Django. Add websites, track their availability, view response-time charts, and get AI-powered explanations when things go wrong.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Django](https://img.shields.io/badge/Django-4.2+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

- **Add & Remove Websites** — Monitor any website by entering its URL
- **Live Dashboard** — See each site's status (UP / SLOW / DOWN), uptime percentage, and response time at a glance
- **Response-Time Charts** — Interactive bar/line charts powered by Chart.js showing historical response times
- **AI Explanations** — When a site has issues, Gemini AI explains the cause in plain English (e.g., "The website's security certificate has expired")
- **Manual & Scheduled Checks** — Trigger checks manually from the dashboard, or set up automated checks via a management command
- **Detail View** — Drill into any site to see full check history with timestamps, HTTP codes, and AI analysis

## How It Works

### Monitoring Logic

The monitor performs HTTP GET requests to each tracked website and classifies the result:

| Status | Condition |
|--------|-----------|
| **UP** | HTTP 2xx response AND response time < 2000ms |
| **SLOW** | HTTP 2xx response AND response time ≥ 2000ms |
| **DOWN** | Non-2xx status code, timeout (>10s), connection error, SSL error, or DNS failure |

**Check frequency:** Configurable via `CHECK_INTERVAL_SECONDS` (default: 180 seconds / 3 minutes). On PythonAnywhere, this runs as a Scheduled Task.

**Uptime %** is calculated as: `(number of UP checks / total checks) × 100`

### AI Explanation

When a check returns SLOW or DOWN, the error context (URL, status code, response time, error message) is sent to **Google Gemini 2.0 Flash** with a prompt asking for a one-sentence, non-technical explanation.

**Examples of AI output:**
- "The website's security certificate has expired, so browsers can't verify it's safe."
- "The server couldn't be found because the domain name doesn't exist or DNS is misconfigured."
- "The website took too long to respond, possibly due to heavy traffic or server overload."

If the Gemini API is unavailable (no key, rate limited, etc.), the system falls back to **rule-based explanations** that map common error patterns (SSL, DNS, timeout, HTTP codes) to plain-English descriptions.

## Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/uptime-monitor.git
cd uptime-monitor
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your Gemini API key:
- Get a free key at: https://aistudio.google.com/apikey

### 5. Run migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to see the dashboard.

### 7. Run checks manually (or via cron)

```bash
python manage.py run_checks
```

## Deploying on PythonAnywhere

1. Upload the project to PythonAnywhere (or clone from GitHub)
2. Create a virtual environment and install requirements
3. Set up a Web App pointing to `uptimemonitor.wsgi`
4. Add your `.env` file with the Gemini API key
5. Run `python manage.py migrate`
6. Set up a **Scheduled Task** to run `python manage.py run_checks` every few minutes

> **Note:** PythonAnywhere's free tier restricts outbound HTTP requests to a whitelist of domains. The monitor can check any whitelisted site (e.g., google.com, github.com). For unrestricted monitoring, use a paid PythonAnywhere plan.

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | _(required)_ | Google Gemini API key for AI explanations |
| `SLOW_THRESHOLD_MS` | `2000` | Response time (ms) above which a site is marked SLOW |
| `DOWN_TIMEOUT_S` | `10` | Seconds to wait before marking a site as DOWN (timeout) |
| `CHECK_INTERVAL_SECONDS` | `180` | How often to check (used by scheduler) |
| `DEBUG` | `True` | Django debug mode |

## Tech Stack

- **Backend:** Django 4.2+ (Python)
- **Database:** SQLite (easy to set up; works well for this scale)
- **Frontend:** Bootstrap 5, Chart.js, Bootstrap Icons
- **AI:** Google Gemini 2.0 Flash (via `google-genai` SDK)
- **Monitoring:** Python `requests` library with timeout handling

## AI Tools Used

- **Google Gemini 2.0 Flash** — Generates plain-English explanations of website issues
- **Claude (Anthropic)** — Assisted with code scaffolding and architecture decisions

## What I'd Improve

- **WebSocket updates** — Push real-time status changes to the dashboard instead of requiring page refresh
- **Email/Slack alerts** — Notify users when a site goes DOWN
- **Multi-user support** — Authentication so multiple users can have their own monitored sites
- **PostgreSQL** — Switch from SQLite for production scale
- **Historical analytics** — Weekly/monthly uptime reports with trend analysis
- **Incident timeline** — Track when sites went down and came back up, with duration

## License

MIT
