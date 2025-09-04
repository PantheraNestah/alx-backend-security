from django.core.management.base import BaseCommand, CommandError
from ip_tracking.models import BlockedIP
import ipaddress

class Command(BaseCommand):
    help = 'Adds an IP address to the blocklist.'

    def add_arguments(self, parser):
        parser.add_argument('ip_address', type=str, help='The IP address to block.')

    def handle(self, *args, **options):
        ip_str = options['ip_address']
        
        try:
            # Validate that it's a correct IP address
            ipaddress.ip_address(ip_str)
        except ValueError:
            raise CommandError(f'"{ip_str}" is not a valid IP address.')

        blocked_ip, created = BlockedIP.objects.get_or_create(ip_address=ip_str)

        if created:
            self.stdout.write(self.style.SUCCESS(f'Successfully blocked IP address: {ip_str}'))
        else:
            self.stdout.write(self.style.WARNING(f'IP address {ip_str} was already in the blocklist.'))