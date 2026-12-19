from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User


class CmsTwoFactorTests(TestCase):
    def test_cms_login_stages_totp_for_enabled_user(self):
        user = User.objects.create_user(
            email="cms@example.com",
            password="StrongPassword1!",
            first_name="CMS",
            last_name="Editor",
            role=User.Role.CMS_ADMIN,
            is_staff=True,
            totp_enabled=True,
            totp_secret="JBSWY3DPEHPK3PXP",
        )

        response = self.client.post(
            reverse("cms:login"),
            {"email": user.email, "password": "StrongPassword1!"},
        )

        self.assertRedirects(response, reverse("administration:totp_verify"), fetch_redirect_response=False)
        session = self.client.session
        self.assertEqual(session["kc_pending_2fa_user_pk"], user.pk)
        self.assertEqual(session["kc_pending_2fa_next"], "cms:dashboard")
