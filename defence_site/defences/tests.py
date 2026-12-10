from django.test import TestCase

# Create your tests here.

from django.test import TestCase
from django.urls import reverse
from datetime import date
from .models import Defence, DissertationCouncil


class DefenceTests(TestCase):
    def setUp(self):
        self.council = DissertationCouncil.objects.create(
            code="24.1.001.01",
            specialty="Математика",
            chairman="Иванов И.И.",
            secretary="Петров П.П."
        )

        self.defence = Defence.objects.create(
            council=self.council,
            title="Тестовая защита",
            author="Сидоров С.С.",
            defence_type="Кандидатская",
            defence_date=date(2024, 1, 1),
            status="Назначена"
        )

    def test_invalid_council_filter_returns_200(self):
        """Ошибка 500: фильтр ?council=abc должен возвращать 200, а не падать"""
        url = reverse('list')
        response = self.client.get(url, {'council': 'abc'})
        self.assertEqual(response.status_code, 200)

    def test_invalid_date_returns_form_error_not_500(self):
        """Ошибка 500: некорректная дата должна возвращать 200 с ошибкой формы"""
        from django.contrib.auth.models import User
        user = User.objects.create_user(username='testadmin', password='password123')
        self.client.force_login(user)

        url = reverse('create')
        response = self.client.post(url, {
            'council': self.council.pk,
            'title': 'Новая защита',
            'author': 'Петров П.П.',
            'defence_type': 'Докторская',
            'defence_date': 'not-a-date',
            'status': 'Назначена',
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn('defence_date', response.context['form'].errors)

    def test_anonymous_cannot_delete_defence(self):
        """Доступ: аноним не может удалить защиту (POST-запрос)"""
        url = reverse('delete', args=[self.defence.pk])
        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Defence.objects.filter(pk=self.defence.pk).exists())

    def test_anonymous_cannot_create_defence(self):
        """Доступ: аноним не может добавить защиту (GET-запрос)"""
        url = reverse('create')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)