from django.db import models


class Website(models.Model):
    url = models.URLField(max_length=500, unique=True)
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def latest_check(self):
        return self.checks.order_by('-checked_at').first()

    @property
    def current_status(self):
        check = self.latest_check
        return check.status if check else 'UNKNOWN'

    @property
    def uptime_percentage(self):
        total = self.checks.count()
        if total == 0:
            return 0.0
        up_count = self.checks.filter(status='UP').count()
        return round((up_count / total) * 100, 2)


class CheckResult(models.Model):
    STATUS_CHOICES = [
        ('UP', 'Up'),
        ('SLOW', 'Slow'),
        ('DOWN', 'Down'),
    ]

    website = models.ForeignKey(
        Website, on_delete=models.CASCADE, related_name='checks'
    )
    status = models.CharField(max_length=4, choices=STATUS_CHOICES)
    response_time_ms = models.IntegerField(null=True, blank=True)
    status_code = models.IntegerField(null=True, blank=True)
    error_message = models.TextField(blank=True, default='')
    ai_explanation = models.TextField(blank=True, default='')
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-checked_at']

    def __str__(self):
        return f"{self.website.name} - {self.status} at {self.checked_at}"
