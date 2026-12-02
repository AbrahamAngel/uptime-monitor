from django.conf import settings


def get_ai_explanation(url, status, status_code=None, response_time_ms=None, error_message=''):
    if settings.GEMINI_API_KEY:
        try:
            return _gemini_explain(url, status, status_code, response_time_ms, error_message)
        except Exception as e:
            print(f"Gemini API error: {e}")

    return _rule_based_explain(status, status_code, response_time_ms, error_message)


def _gemini_explain(url, status, status_code, response_time_ms, error_message):
    from google import genai

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    prompt = f"""You are a website monitoring assistant. A health check on a website returned a problem.
Explain the cause in ONE simple sentence that a non-technical person can understand.
Do NOT use jargon. Do NOT suggest fixes. Just explain what happened.

Website: {url}
Status: {status}
HTTP Status Code: {status_code or 'N/A'}
Response Time: {response_time_ms or 'N/A'} ms
Error: {error_message}

Your explanation (one sentence):"""

    response = client.models.generate_content(
        model='gemini-3.8-flash',
        contents=prompt,
    )
    explanation = response.text.strip()
    if len(explanation) > 300:
        explanation = explanation[:297] + '...'
    return explanation


def _rule_based_explain(status, status_code, response_time_ms, error_message):
    error_lower = error_message.lower()

    if 'ssl' in error_lower or 'certificate' in error_lower:
        return "The website's security certificate has a problem — it may be expired or misconfigured."

    if 'dns' in error_lower or 'resolve' in error_lower or 'getaddrinfo' in error_lower:
        return "The website's address couldn't be found — the domain name may be wrong or the DNS server is down."

    if 'timeout' in error_lower or 'timed out' in error_lower:
        return "The website took too long to respond — it may be overloaded or experiencing network issues."

    if 'connection refused' in error_lower:
        return "The website's server is reachable but refused the connection — the web server may not be running."

    if 'redirect' in error_lower:
        return "The website kept redirecting in a loop and never loaded the actual page."

    if status_code:
        if status_code == 403:
            return "The website blocked access — it may require authentication or is restricting certain visitors."
        if status_code == 404:
            return "The specific page was not found on the website — it may have been moved or deleted."
        if status_code == 500:
            return "The website encountered an internal server error — something broke on their end."
        if status_code == 502:
            return "The website's server received a bad response from an upstream server — a backend service may be down."
        if status_code == 503:
            return "The website is temporarily unavailable — it may be under maintenance or overloaded."
        if 400 <= status_code < 500:
            return f"The website returned a client error (HTTP {status_code}) — the request was rejected."
        if 500 <= status_code < 600:
            return f"The website returned a server error (HTTP {status_code}) — something went wrong on their end."

    if status == 'SLOW':
        return f"The website is responding slowly ({response_time_ms}ms) — it may be under heavy load."

    return "The website could not be reached — the cause is unclear; it may be a network or server issue."
