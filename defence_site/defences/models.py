from django.db import models
from django.core.exceptions import ValidationError
from datetime import date


class DissertationCouncil(models.Model):
    code = models.CharField('Шифр совета', max_length=50)
    specialty = models.CharField('Специальность', max_length=200)
    chairman = models.CharField('Председатель', max_length=150)
    secretary = models.CharField('Учёный секретарь', max_length=150)

    def __str__(self):
        return f"{self.code} - {self.specialty}"

    class Meta:
        verbose_name = 'Диссовет'
        verbose_name_plural = 'Диссоветы'


class Defence(models.Model):
    TYPE_CHOICES = [
        ('candidate', 'Кандидатская'),
        ('doctoral', 'Докторская'),
    ]

    STATUS_CHOICES = [
        ('scheduled', 'Назначена'),
        ('defended', 'Защищена'),
        ('failed', 'Не защищена'),
    ]

    council = models.ForeignKey(DissertationCouncil, on_delete=models.SET_NULL, null=True, blank=True,
                                verbose_name='Диссовет')
    title = models.CharField('Название темы', max_length=300)
    defence_type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES)
    defence_date = models.DateField('Дата защиты')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='scheduled')
    author = models.CharField('Автор диссертации', max_length=150)

    def __str__(self):
        return f"{self.author} — {self.title[:50]}"

    def clean(self):
        if self.defence_date:
            if self.status == 'defended' and self.defence_date > date.today():
                raise ValidationError('Дата защиты не может быть в будущем для защищенной диссертации')
            if self.status == 'failed' and self.defence_date > date.today():
                raise ValidationError('Дата защиты не может быть в будущем для диссертации, которая не защищена')
            if self.status == 'scheduled' and self.defence_date < date.today():
                raise ValidationError('Дата защиты не может быть назначена на прошедшую дату')

    class Meta:
        verbose_name = 'Защита'
        verbose_name_plural = 'Защиты'
        ordering = ['-defence_date']


class DefenceDocument(models.Model):
    DOC_TYPE_CHOICES = [
        ('appeal', 'Апелляция'),
        ('deprivation', 'Лишение степени'),
        ('conclusion', 'Заключение совета'),
        ('other', 'Иной документ'),
    ]

    defence = models.ForeignKey(Defence, on_delete=models.CASCADE, related_name='documents', verbose_name='Защита')
    doc_type = models.CharField('Тип документа', max_length=50, choices=DOC_TYPE_CHOICES)
    title = models.CharField('Название документа', max_length=255)
    file = models.FileField('Файл', upload_to='defence_docs/', blank=True, null=True)
    url = models.URLField('Ссылка на документ', blank=True, null=True)

    def __str__(self):
        return f"{self.get_doc_type_display()} - {self.title}"

    class Meta:
        verbose_name = 'Документ защиты'
        verbose_name_plural = 'Документы защит'