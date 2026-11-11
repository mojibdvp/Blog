from django.test import TestCase
from .models import CustomUser
from blog.models import Post, Comment
from django.urls import reverse

# Create your tests here.


class GeneralProfileTest(TestCase):
    def setUp(self):
        self.user1 = CustomUser.objects.create_user(
            username="user1",
            password="@User1password",
            email="user1email@gmail.com"
            )
        
        self.article = Post.objects.create(
            title="user1 article",
            author=self.user1,
            structure="content",
        )
        
        self.article2 = Post.objects.create(
            title="user1 second article",
            author=self.user1,
            structure="content",
        )
        
        self.comment = Comment.objects.create(
            article=self.article,
            comment="user1 comment",
            writer=self.user1,
        )
        
        self.comment2 = Comment.objects.create(
            article=self.article2,
            comment="user2 comment",
            writer=self.user1,
        )
        
        self.user2 = CustomUser.objects.create_user(
            username="user2",
            password="@User2password",
            email="user2email@gmail.com"
        )
        
        self.article3 = Post.objects.create(
            title="user2 article",
            author=self.user2,
            structure="content",
        )
        
    def test_general_profile_page(self):
        response = self.client.get(
            reverse(
                "general_profile",
                kwargs={"username": self.user1.username},
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_correct_user_information_appears(self):
        response = self.client.get(
                    reverse(
                        "general_profile",
                        kwargs={"username": self.user1.username},
                    ),
                    
                )
        self.assertContains(response, self.user1.username)
        
    def test_user_posts_appear(self):
        response = self.client.get(
            reverse(
                "general_profile",
                kwargs={"username": self.user1.username},
            ),
        )
        posts = Post.objects.filter(author=self.user1)
        for post in posts:
            self.assertContains(response, post.title)
        
    def test_user_comments_appear(self):
        response = self.client.get(
            reverse(
                "general_profile",
                kwargs={
                    "username": self.user1.username,
                },
            ),
        )
        comments = Comment.objects.filter(writer=self.user1)
        for comment in comments:
            self.assertContains(response, comment.comment)

    def test_nonexistent_username_returns_404(self):
        response = self.client.get(
            reverse(
                "general_profile",
                kwargs={
                    "username": "nonexistent_username"
                }
            )
        )
        
        self.assertEqual(response.status_code, 404)
        
    def test_user2_article_doesnot_show_in_user1_profile(self):
        response = self.client.get(
            reverse(
                "general_profile",
                kwargs={
                    "username": self.user1.username
                }
            )
        )
        
        posts = Post.objects.filter(author=self.user2)
        for post in posts:
            self.assertNotContains(response, post.title)
