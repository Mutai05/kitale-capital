"""
accounts/models.py

Custom user model for Kitale Capital.
Must be defined before any migrations are run.
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """Custom manager for the User model."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email address is required.")
        email = self.normalize_email(email)
        extra_fields.setdefault("is_active", True)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Central user account for all staff: administration users, CMS users,
    and superusers. Public website visitors do not have accounts in this model.
    """

    class Role(models.TextChoices):
        SUPER_ADMIN = "super_admin", "Super Administrator"
        SYSTEM_ADMIN = "system_admin", "System Administrator"
        WEBSITE_MANAGER = "website_manager", "Website Manager"
        MARKETING_MANAGER = "marketing_manager", "Marketing Manager"
        PRODUCT_MANAGER = "product_manager", "Product Manager"
        APPLICATION_OFFICER = "application_officer", "Application Officer"
        BRANCH_MANAGER = "branch_manager", "Branch Manager"
        CUSTOMER_SUPPORT = "customer_support", "Customer Support Officer"
        REPORTS_OFFICER = "reports_officer", "Reports Officer"
        CONTENT_EDITOR = "content_editor", "Content Editor"
        CONTENT_REVIEWER = "content_reviewer", "Content Reviewer"
        PUBLISHER = "publisher", "Publisher"
        MEDIA_MANAGER = "media_manager", "Media Manager"
        SEO_MANAGER = "seo_manager", "SEO Manager"
        CMS_ADMIN = "cms_admin", "CMS Administrator"

    # Core identity
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    # Role
    role = models.CharField(max_length=50, choices=Role.choices, default=Role.CONTENT_EDITOR)

    # Branch assignment (for branch-scoped users)
    branch = models.ForeignKey(
        "branches.Branch",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="staff_members",
    )

    # Status
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    # Timestamps
    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(null=True, blank=True)

    # Preferences
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    # TOTP two-factor authentication (optional per-user)
    totp_secret = models.CharField(max_length=64, blank=True, default="")
    totp_enabled = models.BooleanField(default=False)
    totp_backup_codes = models.JSONField(default=list, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["first_name", "last_name"]

    def __str__(self):
        return f"{self.get_full_name()} <{self.email}>"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name

    @property
    def is_cms_user(self):
        """True if this user should have access to the CMS dashboard."""
        cms_roles = {
            self.Role.CMS_ADMIN,
            self.Role.MARKETING_MANAGER,
            self.Role.WEBSITE_MANAGER,
            self.Role.CONTENT_EDITOR,
            self.Role.CONTENT_REVIEWER,
            self.Role.PUBLISHER,
            self.Role.MEDIA_MANAGER,
            self.Role.SEO_MANAGER,
            self.Role.SUPER_ADMIN,
            self.Role.SYSTEM_ADMIN,
        }
        return self.role in cms_roles or self.is_superuser

    @property
    def is_admin_user(self):
        """True if this user should have access to the Administration dashboard."""
        admin_roles = {
            self.Role.SUPER_ADMIN,
            self.Role.SYSTEM_ADMIN,
            self.Role.MARKETING_MANAGER,
            self.Role.PRODUCT_MANAGER,
            self.Role.APPLICATION_OFFICER,
            self.Role.BRANCH_MANAGER,
            self.Role.CUSTOMER_SUPPORT,
            self.Role.REPORTS_OFFICER,
        }
        return self.role in admin_roles or self.is_superuser
