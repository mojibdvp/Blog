from django.test import TestCase, Client
from accounts.models import CustomUser
from .models import Comment, Post
from django.contrib import messages
from django.contrib.messages.test import MessagesTestMixin
from django.urls import reverse
from django.utils.text import slugify
from rest_framework.response import Response

# Create your tests here.


class PostTest(MessagesTestMixin, TestCase):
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
            author=self.user2,
            )

        self.article1 = Post.objects.create(
            title="user2 article 2",
            structure="user2 article contebt",
            author=self.user2,
            )

        self.article2 = Post.objects.create(
            title="user2 article 3",
            structure="user2 article contebt",
            author=self.user2,
            )

        self.article3 = Post.objects.create(
            title="user3 article",
            structure="user3 article contebt",
            author=self.user3,
            )

        self.article4 = Post.objects.create(
            title="user3 article 2",
            structure="user3 article contebt",
            author=self.user3,
            )

        self.comment = Comment.objects.create(
            article=self.article,
            comment="user2 comment",
            writer=self.user2)

    # for comment part tests
    def test_authenticated_user_can_create_comment(self):
        data = {
            "comment": "create comment",
        }
        self.client.login(username="user2", password="@User2password")
        self.client.post(
            reverse(
                "create_comment",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug
                }
            ),
            data
        )
        new_comment = Comment.objects.filter(article=self.article, writer__username=self.user2.username).last()
        self.assertEqual(new_comment.comment, "create comment")

    def test_anonymous_user_gets_redirected_to_login(self):
        data = {
            "comment": "create comment",
        }
        response = self.client.post(
            reverse(
                "create_comment",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug
                }
            ),
            data
        )
        login_url = reverse("login")
        create_comment_url = reverse(
            "create_comment",
            kwargs={
                "username": self.article.author,
                "slug": self.article.slug
            }
        )
        self.assertRedirects(response, f"{login_url}?next={create_comment_url}")

    def test_GET_to_create_comment_returns_405(self):
        data = {
            "comment": "create comment",
        }
        self.client.login(username="user2", password="@User2password")
        response = self.client.get(
            reverse(
                "create_comment",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug
                }
            ),
            data,
        )
        self.assertEqual(response.status_code, 405)

    def test_owner_have_access_to_edit_comment_page(self):
        logging = self.client.login(username="user2", password="@User2password")
        self.assertTrue(logging, "Login failed with correct credentials.")
        response = self.client.get(
            reverse(
                "comment_edit",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_owner_can_edit_comment(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                "commit_comment_edit",
                kwargs={
                    "username": self.user2.username,
                    "slug": self.article.slug,
                    "cpk": self.comment.id,
                }
            ),
            {"comment": "new data"}
        )
        self.assertRedirects(
            response, 
            reverse(
                "blog_detail",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        commentcontent = Comment.objects.get(id=self.comment.id).comment
        self.assertEqual(commentcontent, "new data")

    def test_other_user_cannot_access_edit_comment_page(self):
        self.client.login(username="user3", password="@User3password")
        response = self.client.get(
            reverse(
                "comment_edit",
                kwargs={
                    "username": self.article.author.username,
                    "slug": self.article.slug,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertEqual(response.status_code, 403)

    def test_other_accounts_cannot_edit(self):
        self.client.login(username="user3", password="@User3password")
        response = self.client.post(
                reverse(
                    "commit_comment_edit",
                    kwargs={
                        "username": self.article.author.username,
                        "slug": self.article.slug,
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
                    "username": self.article.author,
                    "slug": self.article.slug,
                    "cpk": self.comment.id,
                }
            )
        )
        
        login_url = reverse("login",)
        edit_url = reverse(
            "comment_edit",
            kwargs={
                "username": self.article.author,
                "slug": self.article.slug,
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
                    "username": self.article.author,
                    "slug": self.article.slug,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_owner_can_delete_comment(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                "commit_comment_delete",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                    "cpk": self.comment.id,
                }
            )
        )
        self.assertRedirects(
            response,
            reverse(
                "blog_detail",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(Comment.objects.filter(id=self.comment.id).exists(), False)

    def test_other_accounts_cannot_delete_comment(self):
        self.client.login(username="user3", password="@User3password")
        response = self.client.post(
            reverse(
                "commit_comment_delete",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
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
                    "username": self.article.author,
                    "slug": self.article.slug,
                    "cpk": self.comment.id,
                }
            )
        )
        
        login_url = reverse("login")
        edit_url = reverse(
            "comment_delete",
            kwargs={
                "username": self.article.author.username,
                "slug": self.article.slug,
                "cpk": self.article.id,
            }
        )
        
        self.assertRedirects(response, f"{login_url}?next={edit_url}")

    def test_wrong_url_to_delete(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                "commit_comment_delete",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                    "cpk": self.comment.id + 1,
                }
            )
        )
        self.assertEqual(response.status_code, 404)

    # blogs, pagination and search test part
    def test_normal_blog_list(self):
        response = self.client.get(
            reverse(
                "blog_list",
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_pagination_limits_number_of_blogs(self):
        response = self.client.get(
            reverse(
                "blog_list",
            ),
        )
        page_blogs = response.context['Blogs']
        self.assertLessEqual(len(page_blogs.object_list), page_blogs.paginator.per_page)

    def test_page_2_show_different_posts(self):
        page_1 = self.client.get(
            reverse(
                "blog_list",
            ),
            {"page": 1}
        )
        page_2 = self.client.get(
            reverse(
                "blog_list",
            ),
            {"page": 2}
        )
        page1_blogs = page_1.context["Blogs"].object_list
        page2_blogs = page_2.context["Blogs"].object_list
        self.assertNotEqual(page1_blogs, page2_blogs)

    def test_search_returns_matching_posts(self):
        response = self.client.get(
            reverse(
                "blog_list",
            ),
            {'search': 'user3'},
        )
        search_result_blogs = Post.objects.filter(title__icontains='user3')
        for post in search_result_blogs:
            self.assertContains(response, post.title)

    def test_search_doesnot_return_unrelated_posts(self):
        response = self.client.get(
            reverse(
                "blog_list",
            ),
            {'search': 'user3'},
        )
        search_result_blogs = Post.objects.filter(title__icontains='user2')

        for post in search_result_blogs:
            self.assertNotContains(response, post.title)

    def test_nonexistent_page_doesnot_crash_the_view(self):
        response = self.client.get(
            reverse(
                "blog_list",
            )
        )
        pages_number = response.context['Blogs'].paginator.num_pages
        response = self.client.get(
            reverse(
                "blog_list",
            ),
            {'page': pages_number + 1},
        )
        self.assertEqual(response.status_code, 200)

    # like tests part
    def test_anonymous_user_cannot_like(self):
        response = self.client.get(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertRedirects(response,
            f"{reverse('login')}?next={
                reverse(
                    'like_blog',
                    kwargs={
                        "username": self.article.author,
                        "slug": self.article.slug,
                    }
                )
            }"
        )

    def test_authenticated_user_can_like(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(self.user2, self.article.likes.all())

    def test_authenticated_user_can_unlike(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 302)
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertNotIn(self.user2, self.article.likes.all())

    def test_multiple_users_can_like_the_same_blog_independently(self):
        client1 = Client()
        client2 = Client()
        client1.login(username="user2", password="@User2password")
        client2.login(username="user3", password="@User3password")
        response1 = client1.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        response2 = client2.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response1.status_code, 302)
        self.assertEqual(response2.status_code, 302)
        self.assertIn(self.user2, self.article.likes.all())
        self.assertIn(self.user3, self.article.likes.all())

    def test_one_user_unliking_doesnot_remove_another_users_like(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 302)
        self.client.logout()
        self.client.login(username="user3", password="@User3password")
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 302)
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(self.user2, self.article.likes.all())

    # message test part
    def test_page_displays_right_message_after_create_blog(self):
        self.client.login(username="user2", password="@User2password")
        data = {
            'title': 'newuser',
            'structure': 'a-very-strong-password-123', 
        }
        response = self.client.post(reverse('create_blog'), data)
        MessagesTestMixin.assertMessages(
            self,
            response,
            [messages.Message(messages.SUCCESS, 'Blog created successfully.')]
        )

    def test_page_displays_right_message_after_update_blog(self):
        self.client.login(username="user2", password="@User2password")
        data = {
            'title': 'new title',
            'structure': 'new body',
        }
        response = self.client.post(
            reverse(
                'save_updated_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            ),
            data,
        )
        MessagesTestMixin.assertMessages(
            self,
            response,
            [messages.Message(messages.SUCCESS, 'Blog updated successfully.')]
        )

    def test_page_displays_right_message_after_delete_blog(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                'commit_delete_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        MessagesTestMixin.assertMessages(
            self,
            response,
            [messages.Message(messages.SUCCESS, 'Blog deleted successfully.')]
        )

    def test_page_displays_right_message_after_add_comment(self):
        self.client.login(username="user2", password="@User2password")
        data = {
            'comment': 'new cooment'
        }
        response = self.client.post(
            reverse(
                'create_comment',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            ),
            data
        )
        MessagesTestMixin.assertMessages(
            self,
            response,
            [messages.Message(messages.SUCCESS, 'Comment added successfully.')]
        )

    def test_page_displays_right_message_after_delete_comment(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                'commit_comment_delete',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                    "cpk": self.article.id,
                }
            )
        )
        MessagesTestMixin.assertMessages(
            self,
            response,
            [messages.Message(messages.SUCCESS, 'Comment deleted successfully.')]
        )

    def test_page_display_right_messsage_after_like(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )

        MessagesTestMixin.assertMessages(
            self,
            response,
            [messages.Message(messages.SUCCESS, 'You have liked the post successfully')]
        )

    def test_page_display_right_messsage_after_ulike(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            ),
            follow=True
        )
        response = self.client.post(
            reverse(
                'like_blog',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            ),

        )
        MessagesTestMixin.assertMessages(
            self,
            response,
            [messages.Message(messages.SUCCESS, 'You have Unliked the post successfully')]
        )

    # slug tests part
    def test_page_gets_slug(self):
        response = self.client.get(
            reverse(
                'blog_detail',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        slug = response.context["post"].slug
        self.assertTrue(slug)

    def test_slug_of_page_is_based_on_title(self):
        response = self.client.get(
            reverse(
                'blog_detail',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        post = response.context["post"]
        self.assertEqual(post.slug, slugify(post.title))

    def test_detail_page_works_using_the_slug(self):
        response = self.client.get(
            reverse(
                'blog_detail',
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_an_invalid_slug_returns_404(self):
        response = self.client.get(
            reverse(
                'blog_detail',
                kwargs={
                    "username": self.article.author.username + 'random-text',
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 404)

    def test_duplicate_titles_donot_produce_duplicate_slugs(self):
        self.client.login(username="user2", password="@User2password")
        data1 = {
            "title": "same title",
            "structure": "random text",
        }
        data2 = {
            "title": "same title",
            "structure": "random text 2",
        }
        
        self.client.post(reverse("new_blog",),data1)
        self.client.post(reverse("new_blog",),data2)
        
        posts = Post.objects.select_related("author").filter(author=self.user2).order_by('id')[:2]
        
        self.assertNotEqual(posts[0].slug, posts[1].slug)

    def test_page_is_reachable_from_general_user_profile(self):
        response = self.client.get(
            reverse(
                "general_profile",
                kwargs={
                    "username": self.user2.username,
                }
            )
        )
        posts = Post.objects.filter(author__username=self.user2)
        for post in posts:
            response2 = self.client.get(post.get_absolute_url())
            self.assertContains(response, post.get_absolute_url())
            self.assertEqual(response2.status_code, 200)

    # post finding tests part
    def test_get_finds_right_post(self):
        response = self.client.get(
            reverse(
                "blog_detail",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug
                }
            )
        )
        post = response.context["post"]
        self.assertEqual(post.author.username, self.article.author.username)

    def test_get_returns_404_with_wrong_intry(self):
        response = self.client.get(
            reverse(
                "blog_detail",
                kwargs={
                    "username": self.article.author.username + "random-text",
                    "slug": self.article.slug
                }
            )
        )
        self.assertEqual(response.status_code, 404)

    def test_get_post_does_not_return_another_user_post(self):
        data = {
            "title": self.article.title,
            "structure": "random text"
        }
        self.client.login(username="user3", password="@User3password")
        self.client.post(
            reverse("new_blog"),
            data,
        )
        post1 = Post.objects.filter(author=self.user3).order_by("id").last()
        post2 = self.article
        self.assertNotEqual(post1, post2)

    def test_get_post_with_comments_returns_the_correct_post(self):
        data = {
            "comment": "wanted comment",
        }
        self.client.login(username="user2", password="@User2password")
        self.client.post(
            reverse(
                "create_comment",
                kwargs={
                    "username": self.user2.username,
                    "slug": self.article.slug
                }
            ),
            data
        )
        response = self.client.get(
            reverse(
                "blog_detail",
                kwargs={
                    "username": self.user2.username,
                    "slug": self.article.slug,
                }
            )
        )
        comments = Comment.objects.filter(article=self.article)
        wanted_comment = Comment.objects.filter(writer=self.user2).order_by("id").last()
        self.assertIn(wanted_comment, comments)

    def test_get_post_returns_404_for_incorrect_url(self):
        response = self.client.get(
            reverse(
                "blog_detail",
                kwargs={
                    "username": self.user2.username + "random-text",
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 404)

    def test_get_comment_returns_thecorrect_comment(self):
        self.client.login(username="user2", password="@User2password")
        data = {
            "comment": "new comment",
        }
        self.client.post(
            reverse(
                "create_comment",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            ),
            data
        )
        wanted_comment = Comment.objects.get(comment="new comment", writer=self.user2)
        user_last_comment = Comment.objects.filter(writer = self.user2).order_by("id").last()
        self.assertEqual(wanted_comment, user_last_comment)

    def test_get_comment_rejects_the_wrong_post(self):
        self.client.login(username="user2", password="@User2password")
        data1={
            "comment": "comment1"
        }
        data2={
            "comment": "comment2"
        }
        self.client.post(
            reverse(
                "create_comment",
                kwargs={
                    "username":self.article.author,
                    "slug":self.article.slug
                }
            ),
            data1
        )
        self.client.post(
            reverse(
                "create_comment",
                kwargs={
                    "username":self.article.author,
                    "slug":self.article1.slug
                }
            ),
            data2
        )
        comments = Comment.objects.filter(article__author=self.user2).order_by("-id")[:2]
        comment1 = comments[0]
        comment2 = comments[1]
        response = self.client.get(
            reverse(
                "comment_edit",
                kwargs={
                    "username": comment2.writer,
                    "slug": comment1.article.slug,
                    "cpk": comment2.id,
                }
            )
        )
        self.assertEqual(response.status_code, 404)

    # HTTP behavior test part
    def test_GET_cannot_like_post(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.get(
            reverse(
                "like_blog",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug
                }
            )
        )
        self.assertEqual(response.status_code, 405)

    def test_GET_doesnot_delete_post(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.get(
            reverse(
                "commit_delete_blog",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug,
                }
            )
        )
        self.assertEqual(response.status_code, 405)

    def test_GET_doesnot_modify_comment(self):
        self.client.login(username="user2", password="@User2password")
        data = {
            "comment": "new comment",
        }
        response = self.client.get(
            reverse(
                "commit_comment_edit",
                kwargs={
                    "username": self.comment.article.author.username,
                    "slug": self.comment.article.slug,
                    "cpk": self.comment.id
                }
            ),
            data
        )
        self.assertEqual(response.status_code, 405)

    def test_GET_doesnot_modify_post(self):
        self.client.login(username="user2", password="@User2password")
        data = {
            "title": "new title",
            "structure": "new blog"
        }
        response = self.client.get(
            reverse(
                "save_updated_blog",
                kwargs={
                    "username": self.article.author,
                    "slug": self.article.slug
                }
            ),
            data
        )
        self.assertEqual(response.status_code, 405)

    def test_POST_behavior_still_works(self):
        self.client.login(username="user2", password="@User2password")
        data = {
            "comment": "new comment", 
        }
        response = self.client.post(
            reverse(
                "commit_comment_edit",
                kwargs={
                    "username": self.comment.article.author.username,
                    "slug": self.comment.article.slug,
                    "cpk": self.comment.id
                }
            ),
            data
        )
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.comment, "new comment")

    def test_HTML_POST_forms_contain_CSRF_tokens(self):
        self.client.login(username="user2", password="@User2password")
        response = self.client.get(reverse("new_blog"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "csrfmiddlewaretoken")

    # api tests part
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
        self.assertIn(blog_title, response.data["title"])
        self.assertTrue(response["Content-Type"].startswith("application/json"))


