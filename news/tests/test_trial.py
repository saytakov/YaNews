"""Тесты."""

import unittest

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from news.models import News

User = get_user_model()


# @unittest.skip(reason='Тренировочный тест')
# class Test(TestCase):
#     """Класс тренировочного тесты."""

#     def test_example_success(self):
#         """Тренировочный тест, который всегда будет выполняться."""
#         self.assertTrue(True)


# @unittest.skip(reason='Тренировочный тест')
# class AnotherTest(TestCase):
#     """Класс тренировочного теста."""

#     def test_example_fails(self):
#         """Тренировочный тест, который всегда будет выдавать ошибку."""
#         self.assertFalse(True)


# @unittest.skip(reason='Тренировочный тест')
# class TestNews(TestCase):
#     """Тест на проверку создания тестовых данных."""

#     TITLE = 'Заголовок новости'
#     TEXT = 'Тестовый текст'

#     @classmethod
#     def setUpTestData(cls):
#         """Подготовка данных для тестов всего класса."""
#         cls.news = News.objects.create(
#             title=cls.TITLE,
#             text=cls.TEXT
#         )
#         cls.user = User.objects.create(username='testUser')
#         cls.user_client = Client()
#         cls.user_client.force_login(cls.user)

#     def test_successful_creation(self):
#         """Тест на проверку подготовительных данных."""
#         news_count = News.objects.count()
#         self.assertEqual(
#             news_count,
#             1,
#             'Неверное количество добавленных данных'
#         )

#     def test_title(self):
#         """Тест на проверку верного заголовка."""
#         self.assertEqual(
#             self.news.title,
#             self.TITLE,
#             f'Неверное название! Ожидалось {self.TITLE}, '
#             f'а получили {self.news.title}'
#         )
