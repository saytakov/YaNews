"""Тесты для проверки контента на страницах."""

from datetime import timedelta

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from news.forms import CommentForm
from news.models import Comment, News, User


class TestHomePage(TestCase):
    """Тесты для проверки контента на главной странице."""

    HOME_URL = reverse('news:home')

    @classmethod
    def setUpTestData(cls) -> None:
        """Подготовка данных для тестов. Создание записей."""
        today = timezone.now()
        News.objects.bulk_create(
            News(
                title=f'Новость {i}',
                text='Текст поста.',
                date=today - timedelta(days=i)
            )
            for i in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1)
        )

    def test_news_count(self) -> None:
        """Тест на верное количество новостей на странице."""
        response = self.client.get(self.HOME_URL)
        object_list = response.context['object_list']
        news_count = object_list.count()
        self.assertEqual(
            news_count,
            settings.NEWS_COUNT_ON_HOME_PAGE,
            f'Количество новостоей на странице {news_count}. '
            f'Ожидалсь {settings.NEWS_COUNT_ON_HOME_PAGE}'
        )

    def test_news_order(self) -> None:
        """Тестриование правильной сортировки новостей."""
        response = self.client.get(self.HOME_URL)
        object_list = response.context['object_list']
        all_dates = [news.date for news in object_list]
        sorted_dates = sorted(all_dates, reverse=True)
        self.assertEqual(all_dates, sorted_dates)


class TestDetailPage(TestCase):
    """Тестирование детальной страницы новости."""

    @classmethod
    def setUpTestData(cls) -> None:
        """Подготовка данных для тестов."""
        cls.author = User.objects.create(username='Автор записи')
        cls.news = News.objects.create(
            title='Заголовок новости',
            text='Текст новости'
        )
        now = timezone.now()
        cls.detail_url = reverse('news:detail', kwargs={'pk': cls.news.id})
        for i in range(10):
            comment = Comment.objects.create(
                news=cls.news,
                author=cls.author,
                text=f'Текст комментария {i}'
            )
            comment.created = now - timedelta(days=i)
            comment.save()

    def test_comment_order(self) -> None:
        """Тест на правильную сортировку комментариев."""
        response = self.client.get(self.detail_url)
        self.assertIn('news', response.context)
        news = response.context['news']
        all_comments = news.comment_set.all()
        all_timestamps = [comment.created for comment in all_comments]
        sorted_timestamps = sorted(all_timestamps)
        self.assertEqual(all_timestamps, sorted_timestamps)

    def test_anonymous_client_has_no_form(self):
        """Проверка отсутствия формы для анонимного пользователя."""
        response = self.client.get(self.detail_url)
        self.assertNotIn('form', response.context)
    
    def test_authorizated_client_has_form(self):
        """Проверка наличия формы для авторизованного пользователя."""
        self.client.force_login(self.author)
        response = self.client.get(self.detail_url)
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], CommentForm)
        
