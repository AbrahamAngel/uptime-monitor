from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta

from .models import Website, CheckResult
from .services.checker import check_single_website


def dashboard(request):
    websites = Website.objects.all()

    website_data = []
    for site in websites:
        latest = site.latest_check
        website_data.append({
            'site': site,
            'status': site.current_status,
            'uptime': site.uptime_percentage,
            'latest_check': latest,
            'response_time': latest.response_time_ms if latest else None,
            'ai_explanation': latest.ai_explanation if latest and latest.status != 'UP' else '',
        })

    return render(request, 'monitor/dashboard.html', {
        'website_data': website_data,
    })


def add_website(request):
    if request.method == 'POST':
        url = request.POST.get('url', '').strip()
        name = request.POST.get('name', '').strip()

        if not url:
            messages.error(request, 'URL is required.')
            return redirect('dashboard')

        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        if not name:
            from urllib.parse import urlparse
            name = urlparse(url).hostname or url

        if Website.objects.filter(url=url).exists():
            messages.warning(request, f'{name} is already being monitored.')
            return redirect('dashboard')

        website = Website.objects.create(url=url, name=name)

        try:
            check_single_website(website)
            messages.success(request, f'Added {name} and ran initial check.')
        except Exception:
            messages.success(request, f'Added {name}. First check will run shortly.')

        return redirect('dashboard')

    return redirect('dashboard')


def remove_website(request, pk):
    website = get_object_or_404(Website, pk=pk)
    name = website.name
    website.delete()
    messages.success(request, f'Removed {name} from monitoring.')
    return redirect('dashboard')


def check_now(request, pk):
    website = get_object_or_404(Website, pk=pk)
    try:
        check_single_website(website)
        messages.success(request, f'Checked {website.name}.')
    except Exception as e:
        messages.error(request, f'Error checking {website.name}: {e}')
    return redirect('dashboard')


def check_all_now(request):
    from .services.checker import check_all_websites
    results = check_all_websites()
    messages.success(request, f'Checked {len(results)} website(s).')
    return redirect('dashboard')


def response_time_data(request, pk):
    website = get_object_or_404(Website, pk=pk)

    checks = (
        website.checks
        .filter(response_time_ms__isnull=False)
        .order_by('checked_at')[:50]
    )

    data = {
        'labels': [
            c.checked_at.strftime('%H:%M\n%b %d') for c in checks
        ],
        'response_times': [c.response_time_ms for c in checks],
        'statuses': [c.status for c in checks],
    }
    return JsonResponse(data)


def site_detail(request, pk):
    website = get_object_or_404(Website, pk=pk)
    checks = website.checks.all()[:100]

    return render(request, 'monitor/site_detail.html', {
        'site': website,
        'checks': checks,
        'uptime': website.uptime_percentage,
        'status': website.current_status,
    })
