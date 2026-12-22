from django.core.management.base import BaseCommand
from django.db.models import Count, Avg, Q
from interviews.models import Vacancy, Interview, Company, Feedback


class Command(BaseCommand):
    help = "Демонстрация QuerySet: filter, exclude, annotate, aggregate"

    def handle(self, *args, **options):
        self.stdout.write("filter(): открытые вакансии")
        for v in Vacancy.objects.filter(status=Vacancy.Status.OPEN)[:5]:
            self.stdout.write(f"  {v.code} — {v.title}")

        self.stdout.write("\nexclude(): собеседования без отменённых")
        qs = Interview.objects.exclude(status=Interview.Status.CANCELLED)
        self.stdout.write(f"  Количество: {qs.count()}")

        self.stdout.write("\nannotate(): количество открытых вакансий по компаниям")
        companies = (
            Company.objects
            .annotate(open_count=Count('vacancies', filter=Q(vacancies__status=Vacancy.Status.OPEN)))
            .filter(open_count__gt=0)
            .order_by('-open_count', 'name')
        )
        for c in companies[:5]:
            self.stdout.write(f"  {c.name}: {c.open_count}")

        self.stdout.write("\naggregate(): отзывы и средняя оценка")
        stats = Feedback.objects.aggregate(count=Count('id'), average=Avg('score'))
        self.stdout.write(f"  Отзывов: {stats['count']}, средняя оценка: {stats['average']}")
