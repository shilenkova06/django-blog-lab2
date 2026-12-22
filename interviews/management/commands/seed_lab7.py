from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from interviews.models import (
    Role, ServiceUser, Company, Skill, Vacancy,
    VacancySkill, Interview, Question, InterviewQuestion, Feedback,
)


class Command(BaseCommand):
    help = "Заполняет таблицы учебными данными (минимум 10 записей)"

    @transaction.atomic
    def handle(self, *args, **options):
        # Роли
        roles = []
        for i in range(1, 11):
            role, _ = Role.objects.get_or_create(
                name=f"Роль {i}",
                defaults={"description": f"Описание роли {i}"},
            )
            roles.append(role)

        # Пользователи
        users = []
        for i in range(1, 11):
            user, _ = ServiceUser.objects.get_or_create(
                email=f"user{i}@example.com",
                defaults={
                    "first_name": f"Имя{i}",
                    "last_name": f"Фамилия{i}",
                    "password_hash": "hash",
                    "role": roles[i - 1],
                },
            )
            users.append(user)

        # Компании
        companies = []
        for i in range(1, 11):
            company, _ = Company.objects.get_or_create(
                name=f"Компания {i}",
                defaults={"description": f"Описание компании {i}"},
            )
            companies.append(company)

        # Навыки
        skills = []
        for i in range(1, 11):
            skill, _ = Skill.objects.get_or_create(
                name=f"Навык {i}",
                defaults={"description": f"Описание навыка {i}"},
            )
            skills.append(skill)

        # Вакансии
        vacancies = []
        for i in range(1, 11):
            vacancy, _ = Vacancy.objects.get_or_create(
                code=f"VAC-{i:03d}",
                defaults={
                    "company": companies[i - 1],
                    "title": f"Вакансия {i}",
                    "description": f"Описание вакансии {i}",
                    "requirements": f"Требования вакансии {i}",
                    "status": Vacancy.Status.OPEN,
                },
            )
            vacancies.append(vacancy)

        # Связи вакансий с навыками
        for i, vacancy in enumerate(vacancies):
            for j in range(2):
                VacancySkill.objects.get_or_create(
                    vacancy=vacancy,
                    skill=skills[(i + j) % 10],
                    defaults={"is_required": True},
                )

        # Вопросы
        questions = []
        for i in range(1, 11):
            question, _ = Question.objects.get_or_create(
                text=f"Вопрос {i}: расскажите о себе",
                defaults={
                    "category": Question.Category.TECHNICAL if i % 2 else Question.Category.WORK_EXPERIENCE,
                    "difficulty": Question.Difficulty.EASY,
                    "author": users[i - 1],
                },
            )
            questions.append(question)

        # Собеседования
        interviews = []
        for i in range(1, 11):
            interview, _ = Interview.objects.get_or_create(
                vacancy=vacancies[i - 1],
                candidate=users[i - 1],
                interviewer=users[(i + 1) % 10],
                scheduled_at=timezone.now() + timedelta(days=i),
                defaults={
                    "format": Interview.Format.ONLINE,
                    "status": Interview.Status.PLANNED,
                    "duration_minutes": 60,
                },
            )
            interviews.append(interview)

        # Связи собеседований с вопросами
        for i, interview in enumerate(interviews):
            for j in range(2):
                InterviewQuestion.objects.get_or_create(
                    interview=interview,
                    question=questions[(i + j) % 10],
                    defaults={"order": j + 1},
                )

        # Отзывы
        for i in range(1, 11):
            Feedback.objects.get_or_create(
                interview=interviews[i - 1],
                author=users[i - 1],
                defaults={
                    "score": (i % 5) + 1,
                    "comment": f"Комментарий к собеседованию {i}",
                },
            )

        self.stdout.write(self.style.SUCCESS("Данные добавлены: по 10 записей в каждой таблице"))
