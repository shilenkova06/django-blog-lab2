from django.contrib import admin
from import_export import fields, resources
from import_export.admin import ExportMixin
from simple_history.admin import SimpleHistoryAdmin
from .models import (
    Role, ServiceUser, Company, Skill, Vacancy,
    VacancySkill, Interview, Question, InterviewQuestion, Feedback
)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "permissions_count")
    list_display_links = ("id", "name")
    search_fields = ("name",)
    filter_horizontal = ("permissions",)

    @admin.display(description="Количество прав")
    def permissions_count(self, obj):
        return obj.permissions.count()


class VacancySkillInline(admin.TabularInline):
    model = VacancySkill
    extra = 1
    raw_id_fields = ("skill",)


@admin.register(ServiceUser)
class ServiceUserAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "email", "role", "status", "created_at")
    list_display_links = ("id", "full_name")
    list_filter = ("status", "role", "created_at")
    search_fields = ("first_name", "last_name", "email")
    raw_id_fields = ("role",)
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"

    @admin.display(description="Полное имя", ordering="last_name")
    def full_name(self, obj):
        return f"{obj.last_name} {obj.first_name}"


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "website", "created_at")
    list_display_links = ("id", "name")
    list_filter = ("created_at",)
    search_fields = ("name", "description")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "description_preview")
    list_display_links = ("id", "name")
    search_fields = ("name", "description")

    def description_preview(self, obj):
        if not obj.description:
            return "—"
        return obj.description[:50] + ("…" if len(obj.description) > 50 else "")
    description_preview.short_description = "Краткое описание"



class VacancyResource(resources.ModelResource):
    title = fields.Field(attribute='title', column_name='Название вакансии')
    company = fields.Field(attribute='company__name', column_name='Компания')
    status = fields.Field(attribute='get_status_display', column_name='Статус')
    requirements = fields.Field(attribute='requirements', column_name='Требования')

    class Meta:
        model = Vacancy
        fields = ('id', 'title', 'company', 'status', 'description',
                  'requirements', 'created_at', 'updated_at')
        export_order = fields


@admin.register(Vacancy)
class VacancyAdmin(ExportMixin, SimpleHistoryAdmin):
    list_display = ("id", "title", "company", "status", "skills_count", "created_at")
    list_display_links = ("id", "title")
    list_filter = ("status", "company", "created_at")
    search_fields = ("title", "description", "requirements")
    raw_id_fields = ("company",)
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
    inlines = [VacancySkillInline]
    resource_classes = [VacancyResource]

    @admin.display(description="Количество навыков")
    def skills_count(self, obj):
        return obj.skills.count()


@admin.register(VacancySkill)
class VacancySkillAdmin(admin.ModelAdmin):
    list_display = ("id", "vacancy", "skill", "is_required", "added_at")
    list_filter = ("is_required",)
    raw_id_fields = ("vacancy", "skill")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "question_preview", "category", "difficulty", "author", "created_at")
    list_display_links = ("id", "question_preview")
    list_filter = ("category", "difficulty", "created_at")
    search_fields = ("text",)
    raw_id_fields = ("author",)
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"

    @admin.display(description="Текст вопроса")
    def question_preview(self, obj):
        return obj.text[:60] + ("…" if len(obj.text) > 60 else "")


class InterviewQuestionInline(admin.TabularInline):
    model = InterviewQuestion
    extra = 1
    raw_id_fields = ("question",)


class FeedbackInline(admin.TabularInline):
    model = Feedback
    extra = 1
    raw_id_fields = ("author",)



class InterviewResource(resources.ModelResource):
    vacancy = fields.Field(attribute='vacancy__title', column_name='Вакансия')
    candidate = fields.Field(attribute='candidate__email', column_name='Кандидат')
    interviewer = fields.Field(attribute='interviewer__email', column_name='Интервьюер')
    format = fields.Field(attribute='get_format_display', column_name='Формат')
    status = fields.Field(attribute='get_status_display', column_name='Статус')
    scheduled_at = fields.Field(attribute='scheduled_at', column_name='Дата и время')
    duration_minutes = fields.Field(attribute='duration_minutes', column_name='Длительность, минут')

    class Meta:
        model = Interview
        fields = ('id', 'vacancy', 'candidate', 'interviewer', 'format',
                  'status', 'scheduled_at', 'duration_minutes')
        export_order = fields


@admin.register(Interview)
class InterviewAdmin(ExportMixin, SimpleHistoryAdmin):
    list_display = ("id", "vacancy", "candidate", "interviewer", "format",
                    "status", "scheduled_at", "duration_minutes")
    list_display_links = ("id", "vacancy")
    list_filter = ("status", "format", "scheduled_at")
    search_fields = ("vacancy__title", "candidate__last_name", "interviewer__last_name")
    raw_id_fields = ("vacancy", "candidate", "interviewer")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "scheduled_at"
    inlines = [InterviewQuestionInline, FeedbackInline]
    resource_classes = [InterviewResource]


@admin.register(InterviewQuestion)
class InterviewQuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "interview", "question", "order", "score")
    list_filter = ("order",)
    raw_id_fields = ("interview", "question")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("id", "interview", "author", "score", "comment_preview", "created_at")
    list_display_links = ("id", "interview")
    list_filter = ("score", "created_at")
    search_fields = ("comment", "author__last_name")
    raw_id_fields = ("interview", "author")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"

    @admin.display(description="Комментарий")
    def comment_preview(self, obj):
        return obj.comment[:60] + ("…" if len(obj.comment) > 60 else "")
