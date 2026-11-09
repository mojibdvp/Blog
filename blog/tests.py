from django.test import TestCase
from accounts.models import CustomUser
from .models import Comment, Post
from django.urls import reverse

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

    def test_owner_have_access_to_edit_comment_page(self):
        logging = self.client.login(username="user2", password="@User2password")
        self.assertTrue(logging, "Login failed with correct credentials.")
        response = self.client.get(
            reverse(
                "comment_edit",
                kwargs={
                    "pk": self.article.id,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertEqual(response.status_code, 200)
        
    def test_owner_can_edit_comment(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                "comment_edit",
                kwargs={
                    "pk": self.article.id,
                    "cpk": self.comment.id,
                }
            ),
            {"comment": "new data"}
        )
        self.assertRedirects(response, reverse("blog_detail", kwargs={"pk": self.article.id}))
        commentcontent = Comment.objects.get(id=self.comment.id).comment
        self.assertEqual(commentcontent, "new data")

    def test_other_user_cannot_access_edit_comment_page(self):
        self.client.login(username="user3", password="@User3password")
        response = self.client.get(
            reverse(
                "comment_edit",
                kwargs={
                    "pk": self.article.id,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertEqual(response.status_code, 403)
        
    def test_other_accounts_cannot_edit(self):
        self.client.login(username="user3", password="@User3password")
        response = self.client.post(
                reverse(
                    "comment_edit",
                    kwargs={
                        "pk": self.article.id,
                        "cpk": self.comment.id,
                    }
                ),
                {"comment": "new data"}
            )        
        NewComment = Comment.objects.get(id=self.comment.id).comment
        self.assertNotEqual(NewComment, "new data")
        self.assertEqual(response.status_code, 403)

    def test_anonymous_have_access_to_edit_comment_page(self):
        response = self.client.get(
            reverse(
                "comment_edit",
                kwargs={
                    "pk": self.article.id,
                    "cpk": self.comment.id,
                }
            )
        )
        
        login_url = reverse("login",)
        edit_url = reverse(
            "comment_edit",
            kwargs={
                "pk": self.article.id,
                "cpk": self.comment.id,
            }
        )
        self.assertRedirects(response, f"{login_url}?next={edit_url}")

    def test_owner_have_access_to_delete_comment_page(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.get(
            reverse(
                "comment_delete",
                kwargs={
                    "pk": self.article.id,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_owner_can_delete_comment(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                "comment_delete",
                kwargs={
                    "pk": self.article.id,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertRedirects(response, reverse("blog_detail", kwargs={"pk": self.article.id}))
        self.assertEqual(Comment.objects.filter(id=self.comment.id).exists(), False)

    def test_other_accounts_cannot_delete_comment(self):
        self.client.login(username="user3", password="@User3password")
        response = self.client.post(
            reverse(
                "comment_delete",
                kwargs={
                    "pk": self.article.id,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertEqual(response.status_code, 403)

    def test_anonymous_user_cannot_delete_comment(self):
        response = self.client.post(
            reverse(
                "comment_delete",
                kwargs={
                    "pk": self.article.id,
                    "cpk": self.comment.id,
                }
            )
        )
        
        login_url = reverse("login")
        edit_url = reverse(
            "comment_delete",
            kwargs={
                "pk": self.article.id,
                "cpk": self.comment.id,
            }
        )
        
        self.assertRedirects(response, f"{login_url}?next={edit_url}")

    def test_wrong_url_to_delete(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                "comment_delete",
                kwargs={
                    "pk": self.article.id-1,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertEqual(response.status_code, 404)