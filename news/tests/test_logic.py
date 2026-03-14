"""Модуль для тестирования логики приложений."""

from http import HTTPStatus

from django.test import Client, TestCase
from django.urls import reverse
from news.forms import BAD_WORDS, WARNING
from news.models import Comment, News, User


class TestCommentCreation(TestCase):
    """Тесты для работы с комментарием."""

    COMMENT_TEXT = 'Текст комментария'

    @classmethod
    def setUpTestData(cls) -> None:
        """Подготовка данных для тестов."""
        cls.news = News.objects.create(
            title='Заголовок новости',
            text='Текст новости'
        )
        cls.url = reverse('news:detail', kwargs={'pk': cls.news.id})
        cls.user = User.objects.create(username='Пользователь')
        cls.auth_client = Client()
        cls.auth_client.force_login(cls.user)
        cls.form_data = {'text': cls.COMMENT_TEXT}

    def test_anonymous_user_cant_create_comment(self):
        """Тестирование.

        Анонимный пользователь не может создать комментарий.
        """
        self.client.post(self.url, data=self.form_data)
        comments_count = Comment.objects.count()
        self.assertEqual(comments_count, 0)

    def test_user_can_create_comment(self):
        """Тестирование.

        Авторизованный пользователь может оставлять комментарии.
        """
        response = self.auth_client.post(self.url, data=self.form_data)
        self.assertRedirects(response, f'{self.url}#comments')
        count_comments = Comment.objects.count()
        self.assertEqual(count_comments, 1)
        comment = Comment.objects.get()
        self.assertEqual(comment.text, self.COMMENT_TEXT)
        self.assertEqual(comment.news, self.news)
        self.assertEqual(comment.author, self.user)

    def test_user_cant_use_bad_words(self):
        """Тестирование. Ввод запретных слов."""
        bad_words_data = {'text': f'Текст, {BAD_WORDS[0]}, текст'}
        response = self.auth_client.post(path=self.url, data=bad_words_data)
        form = response.context['form']
        self.assertFormError(
            response=response,
            form=form,
            field='text',
            errors=WARNING
        )
        count_comments = Comment.objects.count()
        self.assertEqual(count_comments, 0)


class TestCommentEditDelete(TestCase):
    """Тестирование удаления и редактирования комментария."""

    COMMENT_TEXT = 'Текст комментария'
    NEW_COMMENT_TEXT = 'Обновленный текст комментария'

    @classmethod
    def setUpTestData(cls):
        """Подготовка данных."""
        cls.news = News.objects.create(
            title='Заголовок новости',
            text='Текст новости'
        )
        cls.news_url = reverse('news:detail', kwargs={'pk': cls.news.id})
        cls.url_to_comments = cls.news_url + '#comments'
        cls.author = User.objects.create(username='Автор')
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.reader = User.objects.create(username='Читатель')
        cls.reader_client = Client()
        cls.reader_client.force_login(cls.reader)
        cls.comment = Comment.objects.create(
            news=cls.news,
            author=cls.author,
            text=cls.COMMENT_TEXT
        )
        cls.edit_url = reverse('news:edit', kwargs={'pk': cls.comment.id})
        cls.delete_url = reverse('news:delete', kwargs={'pk': cls.comment.id})
        cls.form_data = {'text': cls.NEW_COMMENT_TEXT}

    def test_user_cant_delete_comment_of_another_user(self) -> None:
        """Тест. Удаление комментария НЕ автором."""
        response = self.reader_client.delete(self.delete_url)
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        count_comments = Comment.objects.count()
        self.assertEqual(count_comments, 1)

    def test_author_can_edit_comment(self) -> None:
        """Тест. Редактирование комментария автором."""
        response = self.author_client.post(self.edit_url, data=self.form_data)
        self.assertRedirects(response, self.url_to_comments)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.text, self.NEW_COMMENT_TEXT)

    def test_user_cant_edit_comment_of_another_user(self) -> None:
        """Тест. Редактирование комментария НЕ автором."""
        response = self.reader_client.post(self.edit_url, data=self.form_data)
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.text, self.COMMENT_TEXT)
