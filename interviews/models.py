from django.db import models
from simple_history.models import HistoricalRecords
from django.contrib.auth.models import Permission


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="название роли")
    description = models.TextField(blank=True, verbose_name="описание роли")
    permissions = models.ManyToManyField(
        Permission, blank=True, verbose_name="права доступа"
    )

    class Meta:
        db_table = "roles"
        verbose_name = "роль"
        verbose_name_plural = "роли"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ServiceUser(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активен"
        BLOCKED = "blocked", "Заблокирован"

    role = models.ForeignKey(
        Role, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="users", verbose_name="роль"
    )
    first_name = models.CharField(max_length=100, verbose_name="имя")
    last_name = models.CharField(max_length=100, verbose_name="фамилия")
    email = models.EmailField(unique=True, verbose_name="электронная почта")
    password_hash = models.CharField(max_length=255, verbose_name="хеш пароля")
    avatar_path = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="путь к аватару"
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.ACTIVE,
        verbose_name="статус"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="дата изменения")

    class Meta:
        db_table = "service_users"
        verbose_name = "пользователь сервиса"
        verbose_name_plural = "пользователи сервиса"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} <{self.email}>"


class Company(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name="название компании")
    website = models.URLField(blank=True, verbose_name="сайт")
    description = models.TextField(blank=True, verbose_name="описание компании")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="дата изменения")

    class Meta:
        db_table = "companies"
        verbose_name = "компания"
        verbose_name_plural = "компании"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="название навыка")
    description = models.TextField(blank=True, verbose_name="описание навыка")

    class Meta:
        db_table = "skills"
        verbose_name = "навык"
        verbose_name_plural = "навыки"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Vacancy(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Открыта"
        PAUSED = "paused", "Приостановлена"
        CLOSED = "closed", "Закрыта"

    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name="vacancies",
        verbose_name="компания"
    )
    code = models.CharField(max_length=20, unique=True, default="", verbose_name="код вакансии")
    title = models.CharField(max_length=200, verbose_name="название вакансии")
    description = models.TextField(verbose_name="описание вакансии")
    requirements = models.TextField(verbose_name="требования")
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.OPEN,
        verbose_name="статус"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="дата изменения")
    skills = models.ManyToManyField(
        Skill, through="VacancySkill", related_name="vacancies",
        verbose_name="навыки"
    )

    history = HistoricalRecords()

    class Meta:
        db_table = "vacancies"
        verbose_name = "вакансия"
        verbose_name_plural = "вакансии"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} — {self.company}"


class VacancySkill(models.Model):
    vacancy = models.ForeignKey(
        Vacancy, on_delete=models.CASCADE, verbose_name="вакансия"
    )
    skill = models.ForeignKey(
        Skill, on_delete=models.CASCADE, verbose_name="навык"
    )
    is_required = models.BooleanField(default=True, verbose_name="обязательный навык")
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="дата добавления")

    class Meta:
        db_table = "vacancy_skills"
        verbose_name = "навык вакансии"
        verbose_name_plural = "навыки вакансии"
        constraints = [
            models.UniqueConstraint(
                fields=["vacancy", "skill"], name="unique_vacancy_skill"
            )
        ]

    def __str__(self):
        return f"{self.vacancy}: {self.skill}"


class Question(models.Model):
    class Category(models.TextChoices):
        GENERAL = "general", "Общие вопросы"
        TECHNICAL = "technical", "Технические вопросы"
        WORK_EXPERIENCE = "work_experience", "Опыт работы"
        MOTIVATION = "motivation", "Мотивация"

    class Difficulty(models.TextChoices):
        EASY = "easy", "Лёгкий"
        MEDIUM = "medium", "Средний"
        HARD = "hard", "Сложный"

    text = models.TextField(verbose_name="текст вопроса")
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.GENERAL,
        verbose_name="категория"
    )
    difficulty = models.CharField(
        max_length=10, choices=Difficulty.choices, default=Difficulty.EASY,
        verbose_name="сложность"
    )
    author = models.ForeignKey(
        ServiceUser, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="questions", verbose_name="автор"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="дата изменения")

    class Meta:
        db_table = "questions"
        verbose_name = "вопрос"
        verbose_name_plural = "вопросы"
        ordering = ["-created_at"]

    def __str__(self):
        return self.text[:50]


class Interview(models.Model):
    class Format(models.TextChoices):
        ONLINE = "online", "Онлайн"
        OFFLINE = "offline", "Офлайн"
        PHONE = "phone", "По телефону"

    class Status(models.TextChoices):
        PLANNED = "planned", "Запланировано"
        IN_PROGRESS = "in_progress", "В процессе"
        COMPLETED = "completed", "Завершено"
        CANCELLED = "cancelled", "Отменено"

    vacancy = models.ForeignKey(
        Vacancy, on_delete=models.CASCADE, related_name="interviews",
        verbose_name="вакансия"
    )
    candidate = models.ForeignKey(
        ServiceUser, on_delete=models.CASCADE, related_name="candidate_interviews",
        verbose_name="кандидат"
    )
    interviewer = models.ForeignKey(
        ServiceUser, on_delete=models.CASCADE, related_name="interviewer_interviews",
        verbose_name="интервьюер"
    )
    scheduled_at = models.DateTimeField(verbose_name="дата и время")
    duration_minutes = models.PositiveIntegerField(
        default=60, verbose_name="длительность в минутах"
    )
    format = models.CharField(
        max_length=10, choices=Format.choices, default=Format.ONLINE,
        verbose_name="формат"
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PLANNED,
        verbose_name="статус"
    )
    link = models.URLField(blank=True, verbose_name="ссылка на встречу")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="дата изменения")
    questions = models.ManyToManyField(
        Question, through="InterviewQuestion", related_name="interviews",
        verbose_name="вопросы"
    )

    history = HistoricalRecords()

    class Meta:
        db_table = "interviews"
        verbose_name = "собеседование"
        verbose_name_plural = "собеседования"
        ordering = ["-scheduled_at"]

    def __str__(self):
        return f"{self.vacancy} — {self.candidate} ({self.scheduled_at:%d.%m.%Y %H:%M})"


class InterviewQuestion(models.Model):
    interview = models.ForeignKey(
        Interview, on_delete=models.CASCADE, verbose_name="собеседование"
    )
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, verbose_name="вопрос"
    )
    order = models.PositiveIntegerField(default=1, verbose_name="порядковый номер")
    answer_candidate = models.TextField(blank=True, verbose_name="ответ кандидата")
    score = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="оценка ответа"
    )
    comment = models.TextField(blank=True, verbose_name="комментарий")

    class Meta:
        db_table = "interview_questions"
        verbose_name = "вопрос собеседования"
        verbose_name_plural = "вопросы собеседования"
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["interview", "question"], name="unique_interview_question"
            )
        ]

    def __str__(self):
        return f"{self.interview}: {self.question} (#{self.order})"


class Feedback(models.Model):
    interview = models.ForeignKey(
        Interview, on_delete=models.CASCADE, related_name="feedback",
        verbose_name="собеседование"
    )
    author = models.ForeignKey(
        ServiceUser, on_delete=models.CASCADE, related_name="feedback",
        verbose_name="автор отзыва"
    )
    score = models.PositiveSmallIntegerField(verbose_name="оценка")
    comment = models.TextField(verbose_name="комментарий")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="дата изменения")

    history = HistoricalRecords()

    class Meta:
        db_table = "feedback"
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Отзыв на {self.interview} — оценка {self.score}"
