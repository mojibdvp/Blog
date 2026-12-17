from rest_framework.test import APITestCase
from accounts.models import CustomUser
from blog.models import Post, Comment
from django.urls import reverse


class APITest(APITestCase):
    def setUp(self):

        self.user = CustomUser.objects.create_user(
            username="user",
            password="@Userpassword",
            email="usermail@gmail.com"
        )

        self.article = Post.objects.create(
            title="article title",
            structure="article content",
            author=self.user,
        )

        self.comment = Comment.objects.create(
            article=self.article,
            comment="comment",
            writer=self.user
        )

    def test_api_returns_blog_list(self):
        response = self.client.get(
            reverse(
                "api_blog_list",
            ),
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        blogs = Post.objects.all()
        titles_in_response = [item["title"] for item in response.data]
        for blog in blogs:
            self.assertIn(blog.title, titles_in_response)
        self.assertTrue(response["Content-Type"].startswith("application/json"))

    def test_api_returns_right_blog(self):
        response = self.client.get(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug
                }
            ),
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        blog_title = self.article.title
        self.assertEqual(blog_title, response.data["title"])
        self.assertTrue(response["Content-Type"].startswith("application/json"))

    def test_api_returns_404_for_nonexistent_blog(self):
        response = self.client.get(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username": self.user.username,
                    "slug": "nonexistent-slug"
                }
            ),
            format="json",
        )
        self.assertEqual(response.status_code, 404)
