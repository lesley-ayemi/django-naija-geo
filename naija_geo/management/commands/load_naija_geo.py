from django.core.management.base import BaseCommand

from naija_geo.loader import load


class Command(BaseCommand):
    help = "Load or update Nigeria's 37 states, 774 LGAs and 8,809 wards (INEC data)."

    def add_arguments(self, parser):
        parser.add_argument("--no-wards", action="store_true", help="Load states and LGAs only.")

    def handle(self, *args, **options):
        load(include_wards=not options["no_wards"], stdout=self.stdout)
        self.stdout.write(self.style.SUCCESS("Nigerian geography is up to date."))
