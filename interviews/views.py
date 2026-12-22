from django.shortcuts import render

# Create your views here.


from django.db.models import Count, Avg, Q
from django.utils import timezone
from .models import Vacancy, Interview, Feedback, Company, Question


def home(request):
    """Главная страница: виджеты, вакансии, компании, интервью, вопросы."""
    # Поиск по вакансиям
    keyword = request.GET.get('keyword', '').strip()
    code = request.GET.get('code', '').strip()
    interview_format = request.GET.get('format', '').strip()

    # 1. Открытые вакансии (filter + annotate)
    vacancies = (
        Vacancy.objects
        .filter(status=Vacancy.Status.OPEN)
        .select_related('company')
        .prefetch_related('skills')
        .annotate(skill_count=Count('skills', distinct=True))
    )

    if code:
        vacancies = vacancies.filter(code__icontains=code)
    if keyword:
        vacancies = vacancies.filter(
            Q(title__icontains=keyword) | Q(skills__name__icontains=keyword)
        ).distinct()
    if interview_format in dict(Interview.Format.choices):
        vacancies = vacancies.filter(interviews__format=interview_format).distinct()

    vacancies = vacancies.order_by('-created_at')[:9]

    # 2. Будущие интервью (filter + exclude + select_related)
    upcoming = (
        Interview.objects
        .filter(status=Interview.Status.PLANNED, scheduled_at__gte=timezone.now())
        .exclude(vacancy__status=Vacancy.Status.CLOSED)
        .select_related('vacancy__company')[:4]
    )

    # 3. Компании с открытыми вакансиями (annotate + filter)
    companies = (
        Company.objects
        .annotate(
            open_vacancies=Count(
                'vacancies',
                filter=Q(vacancies__status=Vacancy.Status.OPEN),
                distinct=True,
            )
        )
        .filter(open_vacancies__gt=0)
        .order_by('-open_vacancies', 'name')[:5]
    )

    # 4. Вопросы (exclude)
    questions = Question.objects.exclude(category=Question.Category.GENERAL)[:3]

    # 5. Агрегаты (aggregate)
    vacancy_totals = Vacancy.objects.aggregate(
        total=Count('id'),
        open=Count('id', filter=Q(status=Vacancy.Status.OPEN)),
    )
    planned_count = Interview.objects.filter(
        status=Interview.Status.PLANNED,
        scheduled_at__gte=timezone.now(),
    ).count()
    feedback_stats = Feedback.objects.aggregate(
        average=Avg('score'),
        count=Count('id'),
    )

    context = {
        'vacancies': vacancies,
        'upcoming': upcoming,
        'companies': companies,
        'questions': questions,
        'vacancy_totals': vacancy_totals,
        'planned_count': planned_count,
        'average_rating': feedback_stats['average'] or 0,
        'keyword': keyword,
        'code': code,
        'interview_format': interview_format,
        'format_choices': Interview.Format.choices,
    }
    return render(request, 'interviews/home.html', context)


from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


@login_required
def my_applications(request):
    """Личный раздел: отзывы текущего пользователя."""
    applications = Feedback.objects.select_related('interview', 'author').all()
    return render(request, 'interviews/my_applications.html', {
        'applications': applications,
    })


@login_required
@permission_required('interviews.view_interview', raise_exception=True)
def schedule(request):
    """Расписание собеседований — только при праве view_interview."""
    interviews = Interview.objects.select_related('vacancy__company').all()
    return render(request, 'interviews/schedule.html', {
        'interviews': interviews,
    })


@login_required
def management(request):
    """Панель управления — только для суперпользователя."""
    if not request.user.is_superuser:
        raise PermissionDenied("Доступ только для суперпользователя")
    counts = {
        'companies': Company.objects.count(),
        'vacancies': Vacancy.objects.count(),
        'interviews': Interview.objects.count(),
    }
    return render(request, 'interviews/management.html', {'counts': counts})


from django.shortcuts import get_object_or_404


def vacancy_detail(request, pk):
    """Страница вакансии: все сведения из ключевой и связанных таблиц."""
    vacancy = get_object_or_404(
        Vacancy.objects
        .select_related('company')
        .prefetch_related('skills', 'interviews'),
        pk=pk,
    )
    interviews = vacancy.interviews.select_related('candidate', 'interviewer').all()
    skills = vacancy.skills.all()
    return render(request, 'interviews/vacancy_detail.html', {
        'vacancy': vacancy,
        'interviews': interviews,
        'skills': skills,
    })


from django.shortcuts import redirect
from .forms import VacancyForm


def vacancy_edit(request, pk):
    """Редактирование вакансии."""
    vacancy = get_object_or_404(Vacancy, pk=pk)
    if request.method == 'POST':
        form = VacancyForm(request.POST, instance=vacancy)
        if form.is_valid():
            form.save()
            return redirect('interviews:vacancy_detail', pk=vacancy.pk)
    else:
        form = VacancyForm(instance=vacancy)
    return render(request, 'interviews/vacancy_edit.html', {
        'form': form,
        'vacancy': vacancy,
    })


def vacancy_delete(request, pk):
    """Удаление вакансии с подтверждением."""
    vacancy = get_object_or_404(Vacancy, pk=pk)
    if request.method == 'POST':
        vacancy.delete()
        return redirect('interviews:home')
    return render(request, 'interviews/vacancy_delete.html', {'vacancy': vacancy})


def vacancy_add(request):
    """Добавление новой вакансии."""
    if request.method == 'POST':
        form = VacancyForm(request.POST)
        if form.is_valid():
            vacancy = form.save()
            return redirect('interviews:vacancy_detail', pk=vacancy.pk)
    else:
        form = VacancyForm()
    return render(request, 'interviews/vacancy_add.html', {'form': form})


def template_demo(request):
    """Демонстрация возможностей шаблонизатора Django."""
    from django.db.models import Count
    vacancies = Vacancy.objects.select_related('company')[:5]
    companies = Company.objects.annotate(vacancy_count=Count('vacancies')).filter(vacancy_count__gt=0)[:6]
    context = {
        'vacancies': vacancies,
        'title': 'Демонстрация шаблонизатора',
        'count': Vacancy.objects.count(),
        'user_name': 'Олеся',
        'long_text': 'Это очень длинный текст, который нужно обрезать фильтром truncatechars.',
        'number': 12345.678,
        'chart_labels': [c.name for c in companies],
        'chart_values': [c.vacancy_count for c in companies],
    }
    return render(request, 'interviews/template_demo.html', context)
