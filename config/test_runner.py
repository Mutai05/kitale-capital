from django.test.runner import DiscoverRunner


class KitaleTestRunner(DiscoverRunner):
    """Discover tests by their package-qualified app names."""

    def build_suite(self, test_labels=None, extra_tests=None, **kwargs):
        if not test_labels:
            test_labels = [
                "apps.accounts.tests",
                "apps.applications.tests",
                "apps.audit.tests",
                "apps.blog.tests",
                "apps.branches.tests",
                "apps.calculators.tests",
                "apps.cms_app.tests",
                "apps.contact.tests",
                "apps.core.tests",
                "apps.crm.tests",
                "apps.customers.tests",
                "apps.faqs.tests",
                "apps.marketing.tests",
                "apps.notifications.tests",
                "apps.pages.tests",
                "apps.portal.tests",
                "apps.products.tests",
                "apps.reports.tests",
                "apps.seo.tests",
                "apps.support.tests",
                "apps.testimonials.tests",
            ]
        return super().build_suite(
            test_labels=test_labels,
            extra_tests=extra_tests,
            **kwargs,
        )
