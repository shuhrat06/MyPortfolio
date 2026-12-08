from django.core.management.base import BaseCommand
from ...bot import run_polling


class Command(BaseCommand):
    help = "Telegram botni (polling) ishga tushiradi"

    def handle(self, *args, **options):
        self.stdout.write("Bot ishga tushdi. To'xtatish: Ctrl+C")
        try:
            run_polling()
        except KeyboardInterrupt:
            self.stdout.write("Bot to'xtatildi.")