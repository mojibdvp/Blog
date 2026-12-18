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
        
        self.user2 = CustomUser.objects.create_user(
            username="user2",
            password="@User2password",
            email="user2mail@gmail.com"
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

    #POST method
    def test_Authenticated_user_creates_a_post(self):
        self.client.login(username="user", password="@Userpassword")
        data = {
            "title": "test title",
            "structure": "test body"
        }
        response = self.client.post(
            reverse("api_blog_list"),
            data,
            format="json"
        )
        self.assertEqual(response.status_code, 201)

    def test_Unauthenticated_user_creates_a_post(self):
        data = {
            "title": "test title",
            "structure": "test body"
        }
        response = self.client.post(
            reverse("api_blog_list"),
            data,
            format="json"
        )
        self.assertEqual(response.status_code, 403)

    def test_posting_invalid_data(self):
        self.client.login(username="user", password="@Userpassword")
        data = {
            "title": "test title",
            "structure": "",
        }
        response = self.client.post(
            reverse("api_blog_list"),
            data,
            format="json"
        )
        self.assertEqual(response.status_code, 400)

    #PUT method
    def test_User_updates_their_own_post(self):
        self.client.login(username="user", password="@Userpassword")
        data = { 
            "title": "new title",
            "structure": "new test body"
        }
        response = self.client.put(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username":self.user.username,
                    "slug":self.article.slug,
                },
            ),
            data
        )
        self.assertEqual(response.status_code, 200)
        
    def test_Unauthenticated_User_updates_their_own_post(self):
        data = { 
            "title": "new title",
            "structure": "new test body"
        }
        response = self.client.put(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username":self.user.username,
                    "slug":self.article.slug,
                },
            ),
            data
        )
        self.assertEqual(response.status_code, 403)
        
    def test_User_updates_another_user_post(self):
        self.client.login(username="user2", password="@User2password")
        data = { 
            "title": "new title",
            "structure": "new test body"
        }
        response = self.client.put(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username":self.user.username,
                    "slug":self.article.slug,
                },
            ),
            data
        )
        self.assertEqual(response.status_code, 403)

    #PATCH method
    def test_User_partially_updates_their_own_post(self):
        self.client.login(username="user", password="@Userpassword")
        data = {"title": "new title"}
        response = self.client.patch(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username":self.user.username,
                    "slug":self.article.slug,
                },
            ),
            data
        )
        self.assertEqual(response.status_code, 200)
        
    def test_Unauthenticated_User_partially_updates_their_own_post(self):
        data = {"title": "new title"}
        response = self.client.patch(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username":self.user.username,
                    "slug":self.article.slug,
                },
            ),
            data
        )
        self.assertEqual(response.status_code, 403)

    #DELETE method
    def test_User_deletes_their_own_post(self):
        self.client.login(username="user", password="@Userpassword")
        response = self.client.delete(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username":self.user.username,
                    "slug":self.article.slug,
                },
            )
        )
        self.assertEqual(response.status_code, 204)
        
    def test_Unauthenticated_User_deletes_their_own_post(self):
        response = self.client.delete(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username":self.user.username,
                    "slug":self.article.slug,
                },
            )
        )
        self.assertEqual(response.status_code, 403)
    
    def test_User_deletes_another_user_post(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.delete(
            reverse(
                "api_blog_detail",
                kwargs={
                    "username":self.user.username,
                    "slug":self.article.slug,
                },
            )
        )
        self.assertEqual(response.status_code, 403)
