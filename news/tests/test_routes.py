"""Модуль для проверки путей."""

import unittest
from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from news.models import Comment, News

User = get_user_model()


class TestRoutes(TestCase):
    """Тесты для проверки доступности страниц пользователям."""

    @classmethod
    def setUpTestData(cls) -> None:
        """Подготовка бд для тестов. 1) Создание нового поста."""
        cls.news = News.objects.create(
            title='Заголовок новости',
            text='Текст новости'
        )
        cls.author = User.objects.create(username='Автор записи')
        cls.reader = User.objects.create(username='Читатель простой')
        cls.comment = Comment.objects.create(
            news=cls.news,
            author=cls.author,
            text='Текст комментария'
        )

    # @unittest.skip('Тест оптимизирован. Перенесен в test_pages_availability')
    # def test_detail_news(self) -> None:
    #     """Страница поста доступна анонимному пользователю."""
    #     url = reverse('news:detail', kwargs={'pk': self.news.id})
    #     response = self.client.get(url)
    #     self.assertEqual(
    #         response.status_code,
    #         HTTPStatus.OK,
    #         'Анонимному пользователю не доступна страница с отдельным постом'
    #     )

    # @unittest.skip('Тест оптимизирован. Перенесен в test_pages_availability')
    # def test_home_page(self) -> None:
    #     """Главная страница доступна анонимному пользователю."""
    #     url = reverse('news:home')
    #     response = self.client.get(url)
    #     self.assertEqual(
    #         response.status_code,
    #         HTTPStatus.OK,
    #         f'Ошибка входа на главную страницу. Ошибка {response.status_code}'
    #     )

    def test_pages_availability(self) -> None:
        """Проверка доступности страниц анонимным пользователям."""
        urls = (
            ('news:home', None),
            ('news:detail', {'pk': self.news.id}),
            ('users:login', None),
            ('users:signup', None),
        )
        for name, kwargs in urls:
            with self.subTest(name=name):
                url = reverse(name, kwargs=kwargs)
                response = self.client.get(url)
                self.assertEqual(
                    response.status_code,
                    HTTPStatus.OK,
                )

    def test_availability_for_comment_edit_and_delete(self):
        """Проверка наличия прав на редактирование и удаление комментария."""
        users_statuses = (
            (self.author, HTTPStatus.OK),
            (self.reader, HTTPStatus.NOT_FOUND),
        )
        for user, status in users_statuses:
            self.client.force_login(user)
            for name in ('news:delete', 'news:edit'):
                with self.subTest(user=user, name=name):
                    url = reverse(name, kwargs={'pk': self.comment.id})
                    response = self.client.get(url)
                    self.assertEqual(
                        response.status_code,
                        status,
                    )

    def test_redirect_for_anonymous_client(self):
        """Переадресация на страницу авторизации."""
        login_url = reverse('users:login')
        for name in ('news:delete', 'news:edit'):
            with self.subTest(name=name):
                url = reverse(name, kwargs={'pk': self.comment.id})
                redirect_url = f'{login_url}?next={url}'
                response = self.client.get(url)
                self.assertRedirects(response, redirect_url)
