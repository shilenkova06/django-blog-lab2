from django.core.management.base import BaseCommand
from faker import Faker
import random
from interviews.models import (
    Role, ServiceUser, Company, Skill, Vacancy,
    VacancySkill, Interview, Question, InterviewQuestion, Feedback,
)

fake = Faker('ru_RU')


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными через Faker'

    def handle(self, *args, **kwargs):
        self.create_roles(10)
        self.create_users(20)
        self.create_companies(15)
        self.create_skills(20)
        self.create_vacancies(30)
        self.create_questions(20)
        self.create_interviews(25)
        self.create_feedback(25)
        self.stdout.write(self.style.SUCCESS('База заполнена через Faker'))

    def create_roles(self, n):
        for _ in range(n):
            Role.objects.get_or_create(
                name=fake.job(),
                defaults={'description': fake.text(max_nb_chars=200)},
            )

    def create_users(self, n):
        roles = list(Role.objects.all())
        for _ in range(n):
            ServiceUser.objects.get_or_create(
                email=fake.unique.email(),
                defaults={
                    'first_name': fake.first_name(),
                    'last_name': fake.last_name(),
                    'password_hash': fake.sha256(),
                    'role': random.choice(roles) if roles else None,
                },
            )

    def create_companies(self, n):
        for _ in range(n):
            Company.objects.get_or_create(
                name=fake.company(),
                defaults={
                    'website': fake.url(),
                    'description': fake.text(max_nb_chars=300),
                },
            )

    def create_skills(self, n):
        for _ in range(n):
            Skill.objects.get_or_create(
                name=fake.job(),
                defaults={'description': fake.text(max_nb_chars=150)},
            )

    def create_vacancies(self, n):
        companies = list(Company.objects.all())
        for _ in range(n):
            Vacancy.objects.get_or_create(
                code=fake.unique.bothify(text='VAC-####'),
                defaults={
                    'company': random.choice(companies) if companies else None,
                    'title': fake.job(),
                    'description': fake.text(max_nb_chars=400),
                    'requirements': fake.text(max_nb_chars=300),
                    'status': random.choice(['open', 'paused', 'closed']),
                },
            )

    def create_questions(self, n):
        users = list(ServiceUser.objects.all())
        for _ in range(n):
            Question.objects.get_or_create(
                text=fake.sentence(nb_words=10),
                defaults={
                    'category': random.choice(['general', 'technical', 'work_experience', 'motivation']),
                    'difficulty': random.choice(['easy', 'medium', 'hard']),
                    'author': random.choice(users) if users else None,
                },
            )

    def create_interviews(self, n):
        vacancies = list(Vacancy.objects.all())
        users = list(ServiceUser.objects.all())
        for _ in range(n):
            Interview.objects.get_or_create(
                vacancy=random.choice(vacancies),
                candidate=random.choice(users),
                interviewer=random.choice(users),
                scheduled_at=fake.date_time_this_year(),
                defaults={
                    'format': random.choice(['online', 'offline', 'phone']),
                    'status': random.choice(['planned', 'in_progress', 'completed', 'cancelled']),
                    'duration_minutes': random.choice([30, 45, 60, 90]),
                },
            )

    def create_feedback(self, n):
        interviews = list(Interview.objects.all())
        users = list(ServiceUser.objects.all())
        for _ in range(n):
            Feedback.objects.get_or_create(
                interview=random.choice(interviews),
                author=random.choice(users),
                defaults={
                    'score': random.randint(1, 5),
                    'comment': fake.text(max_nb_chars=200),
                },
            )
