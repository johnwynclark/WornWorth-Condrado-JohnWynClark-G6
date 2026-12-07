"""Cross-cutting hardening tests: error pages, CSRF, login throttle, uploads, safe defaults."""
import shutil
import tempfile
from io import BytesIO

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from accounts.models import User
from listings.models import Category, Listing

PW = "Str0ng-pass-93"
MEDIA = tempfile.mkdtemp()


def image_upload(fmt="PNG", name="a.png"):
    buf = BytesIO()
    Image.new("RGB", (10, 10), "green").save(buf, fmt)
    return SimpleUploadedFile(name, buf.getvalue())


@override_settings(MEDIA_ROOT=MEDIA)
class HardeningTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        cache.clear()
        self.cat = Category.objects.create(category_name="Shirts")
        self.seller = User.objects.create_user("s@x.com", PW, full_name="Sel Ler", role="SELLER")
        self.buyer = User.objects.create_user("b@x.com", PW, full_name="Buy Er", role="BUYER")

    def test_custom_404_page_for_unknown_url_and_ids(self):
        for url in ("/does-not-exist/", "/listings/abc/", "/orders/99999/"):
            resp = self.client.get(url)
            self.assertIn(resp.status_code, (302, 404), url)  # 302 = login first for protected pages
        resp = self.client.get("/does-not-exist/")
        self.assertEqual(resp.status_code, 404)
        self.assertTemplateUsed(resp, "404.html")
        self.assertNotContains(resp, "Traceback", status_code=404)

    def test_unknown_listing_and_order_id_return_404_when_logged_in(self):
        self.client.login(username="b@x.com", password=PW)
        self.assertEqual(self.client.get(reverse("listings:detail", args=[999999])).status_code, 404)
        self.assertEqual(self.client.get(reverse("orders:detail", args=[999999])).status_code, 404)
        self.assertEqual(self.client.get(reverse("orders:checkout", args=[999999])).status_code, 404)

    def test_core_views_require_login(self):
        urls = [reverse("listings:browse"), reverse("listings:my_listings"), reverse("listings:create"),
                reverse("listings:admin_list"), reverse("orders:list"), reverse("accounts:profile")]
        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302, url)
            self.assertIn(reverse("accounts:login"), resp.url, url)

    def test_destructive_listing_actions_reject_get(self):
        listing = Listing.objects.create(seller=self.seller, category=self.cat, title="Shirt", description="A plain shirt.", price="100", size="M", condition="GOOD", quantity=1)
        self.client.login(username="s@x.com", password=PW)
        for name in ("delete", "status"):
            self.assertEqual(self.client.get(reverse(f"listings:{name}", args=[listing.pk])).status_code, 405)
        self.assertTrue(Listing.objects.filter(pk=listing.pk).exists())

    def test_post_without_csrf_token_is_rejected(self):
        client = Client(enforce_csrf_checks=True)
        client.login(username="s@x.com", password=PW)
        resp = client.post(reverse("accounts:logout"))
        self.assertEqual(resp.status_code, 403)

    def test_login_is_locked_after_repeated_failures(self):
        url = reverse("accounts:login")
        for _ in range(5):
            self.client.post(url, {"username": "b@x.com", "password": "wrong"})
        resp = self.client.post(url, {"username": "b@x.com", "password": PW})  # correct password, but locked
        self.assertContains(resp, "Too many failed attempts")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_non_image_and_gif_uploads_are_rejected(self):
        self.client.login(username="s@x.com", password=PW)
        data = {"category": self.cat.pk, "title": "Linen shirt", "description": "Soft linen, no flaws.", "price": "320", "size": "M",
                "condition": "GOOD", "quantity": "1", "action": "publish"}
        fake = SimpleUploadedFile("evil.png", b"<script>alert(1)</script>", content_type="image/png")
        self.client.post(reverse("listings:create"), {**data, "image": fake})
        self.client.post(reverse("listings:create"), {**data, "image": image_upload("GIF", "a.gif")})
        self.assertEqual(Listing.objects.count(), 0)

    def test_profile_photo_validation_and_update(self):
        self.client.login(username="b@x.com", password=PW)
        url = reverse("accounts:profile_edit")
        base = {"full_name": "Buy Er", "email": "b@x.com", "phone": ""}
        self.client.post(url, {**base, "profile_photo": SimpleUploadedFile("x.png", b"not an image")})
        self.buyer.refresh_from_db()
        self.assertFalse(self.buyer.profile_photo)
        self.client.post(url, {**base, "profile_photo": image_upload()})
        self.buyer.refresh_from_db()
        self.assertTrue(self.buyer.profile_photo)

    def test_logged_in_pages_are_not_cached(self):
        self.client.login(username="b@x.com", password=PW)
        resp = self.client.get(reverse("accounts:profile"))
        self.assertIn("no-store", resp["Cache-Control"])

    def test_demo_seed_refuses_to_run_when_debug_is_off(self):
        # Django's test runner always sets DEBUG=False
        with self.assertRaises(CommandError):
            call_command("seed_demo")
        self.assertFalse(User.objects.filter(email="admin@wornworth.test").exists())
