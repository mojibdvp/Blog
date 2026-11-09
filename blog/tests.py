from django.test import TestCase
from accounts.models import CustomUser
from .models import Comment, Post

# Create your tests here.


class PostTest(TestCase):
    def setUp(self):
        self.user2 = CustomUser.objects.create_user(
            username="user2",
            password="@User2password",
            email="user2mail@gmail.com")

        self.user3 = CustomUser.objects.create_user(
            username="user3",
            password="@User3password",
            email="user3mail@gmail.com")

        self.article = Post.objects.create(
            title="user2 article",
            structure="user2 article contebt",
            author=self.user2)

        self.comment = Comment.objects.create(
            article=self.article,
            comment="user2 comment",
            writer=self.user2)

        self.comment2 = Comment.objects.create(
                    article=self.article,
                    comment="user2 second comment",
                    writer=self.user2)

    def test_comment_owner_access_to_edit(self):
        logging = self.client.login(username="user2", password="@User2password")
        self.assertTrue(logging, "Login failed with correct credentials.")
        response = self.client.get(f"/blog/{self.article.id}/comments/{self.comment.id}/edit/")
        self.assertEqual(response.status_code, 200)
        
    def test_comment_owner_can_edit(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(f"/blog/{self.article.id}/comments/{self.comment.id}/edit/", {"comment":"new data"})
        self.assertRedirects(response, f"/blog/{self.article.id}/")
        commentcontent = Comment.objects.get(id=self.comment.id).comment
        self.assertEqual(commentcontent, "new data")

    def test_others_access_to_comment_edit(self):
        self.client.login(username="user3", password="@User3password")
        response = self.client.get(f"/blog/{self.article.id}/comments/{self.comment.id}/edit/")
        self.assertEqual(response.status_code, 403)
        
    def test_other_account_cant_edit(self):
        self.client.login(username="user3", password="@User3password")
        self.client.post(f"/blog/{self.article.id}/comments/{self.comment.id}/edit/", {"comment":"new data"})
        NewComment = Comment.objects.get(id=self.comment.id).comment
        self.assertNotEqual(NewComment, "new data")

    def test_anonymous_access_to_comment_edit(self):
        response = self.client.get(f"/blog/{self.article.id}/comments/{self.comment.id}/edit/")
        self.assertRedirects(response, f"/accounts/login/?next=/blog/{self.article.id}/comments/{self.comment.id}/edit/")

    def test_comment_owner_access_to_delete(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.get(f"/blog/{self.article.id}/comments/{self.comment.id}/delete/")
        self.assertEqual(response.status_code, 200)

    def test_comment_owner_can_delete(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(f"/blog/{self.article.id}/comments/{self.comment.id}/delete/")
        self.assertRedirects(response, f"/blog/{self.article.id}/")
        self.assertEqual(Comment.objects.filter(id=self.comment.id).exists(), False)

    def test_others_cant_delete_comment(self):
        self.client.login(username="user3", password="@User3password")
        response = self.client.post(f"/blog/{self.article.id}/comments/{self.comment2.id}/delete/")
        self.assertEqual(response.status_code, 403)

    def test_wrong_url_to_delete(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(f"/blog/2/comments/{self.comment2.id}/delete/")
        self.assertEqual(response.status_code, 404)