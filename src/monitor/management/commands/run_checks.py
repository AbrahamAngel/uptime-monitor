from django.core.management.base import BaseCommand
from monitor.services.checker import check_all_websites


class Command(BaseCommand):
    help = 'Run uptime checks on all monitored websites'

    def handle(self, *args, **options):
        self.stdout.write('Running uptime checks...')
        results = check_all_websites()

        for result in results:
            status_color = {
                'UP': self.style.SUCCESS,
                'SLOW': self.style.WARNING,
                'DOWN': self.style.ERROR,
            }.get(result.status, self.style.NOTICE)

            self.stdout.write(
                f"  {result.website.name}: {status_color(result.status)} "
                f"({result.response_time_ms or '—'}ms)"
            )

        self.stdout.write(self.style.SUCCESS(f'Checked {len(results)} site(s).'))
