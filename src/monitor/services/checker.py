import requests
import time
import ssl
import socket
from urllib.parse import urlparse

from django.conf import settings

from monitor.models import Website, CheckResult
from monitor.services.ai_explainer import get_ai_explanation


def check_single_website(website):
    start_time = time.time()
    status = 'DOWN'
    response_time_ms = None
    status_code = None
    error_message = ''

    try:
        response = requests.get(
            website.url,
            timeout=settings.DOWN_TIMEOUT_S,
            headers={
                'User-Agent': 'UptimeMonitor/1.0 (Health Check)',
            },
            allow_redirects=True,
        )
        elapsed_ms = int((time.time() - start_time) * 1000)
        response_time_ms = elapsed_ms
        status_code = response.status_code

        if 200 <= response.status_code < 300:
            if elapsed_ms >= settings.SLOW_THRESHOLD_MS:
                status = 'SLOW'
            else:
                status = 'UP'
        else:
            status = 'DOWN'
            error_message = f"HTTP {response.status_code}: {response.reason}"

    except requests.exceptions.Timeout:
        response_time_ms = settings.DOWN_TIMEOUT_S * 1000
        error_message = f"Request timed out after {settings.DOWN_TIMEOUT_S} seconds"

    except requests.exceptions.SSLError as e:
        error_message = f"SSL Error: {str(e)}"

    except requests.exceptions.ConnectionError as e:
        inner = str(e)
        if 'NameResolutionError' in inner or 'getaddrinfo' in inner:
            error_message = f"DNS resolution failed: could not resolve {urlparse(website.url).hostname}"
        elif 'ConnectionRefusedError' in inner:
            error_message = f"Connection refused by server at {urlparse(website.url).hostname}"
        else:
            error_message = f"Connection error: {inner[:300]}"

    except requests.exceptions.TooManyRedirects:
        error_message = "Too many redirects (possible redirect loop)"

    except Exception as e:
        error_message = f"Unexpected error: {str(e)[:300]}"

    ai_explanation = ''
    if status != 'UP' and error_message:
        ai_explanation = get_ai_explanation(
            url=website.url,
            status=status,
            status_code=status_code,
            response_time_ms=response_time_ms,
            error_message=error_message,
        )

    check = CheckResult.objects.create(
        website=website,
        status=status,
        response_time_ms=response_time_ms,
        status_code=status_code,
        error_message=error_message,
        ai_explanation=ai_explanation,
    )
    return check


def check_all_websites():
    websites = Website.objects.filter(is_active=True)
    results = []
    for website in websites:
        try:
            result = check_single_website(website)
            results.append(result)
        except Exception as e:
            print(f"Error checking {website.url}: {e}")
    return results
