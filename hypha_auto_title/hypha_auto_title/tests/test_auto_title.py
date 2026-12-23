from django.contrib.auth.models import AnonymousUser
from django.test import TestCase, override_settings

from hypha.apply.funds.blocks import EmailBlock, FullNameBlock, TitleBlock
from hypha.apply.funds.models import ApplicationSubmission
from hypha.apply.funds.tests.factories import (
    ApplicationSubmissionFactory,
    CustomFormFieldsFactory,
    FundTypeFactory,
    LabFactory,
    LabSubmissionFactory,
    RoundFactory,
)
from hypha.apply.funds.tests.test_views import (
    BaseSubmissionViewTestCase,
    prepare_form_data,
)
from hypha.apply.users.tests.factories import StaffFactory
from hypha.apply.utils.testing import make_request


def title_field_id(fields):
    return next(field.id for field in fields if isinstance(field.block, TitleBlock))


class AutoTitleMixin:
    """Lists self.round's fund in SUBMISSION_AUTO_TITLE_PAGES."""

    def setUp(self):
        super().setUp()
        self.round = RoundFactory(now=True)
        settings = override_settings(SUBMISSION_AUTO_TITLE_PAGES=[self.round.fund.id])
        settings.enable()
        self.addCleanup(settings.disable)

    def make_submission(self, **kwargs):
        return ApplicationSubmissionFactory(round=self.round, **kwargs)


class TestAutoTitle(AutoTitleMixin, TestCase):
    @override_settings(SUBMISSION_AUTO_TITLE_TEMPLATE="{full_name} – {fund_name}")
    def test_title_uses_template(self):
        submission = self.make_submission(user__full_name="Ada Lovelace")
        submission.refresh_from_db()
        self.assertEqual(submission.title, f"Ada Lovelace – {submission.page}")

    @override_settings(SUBMISSION_AUTO_TITLE_TEMPLATE="{full_name} – {round_name}")
    def test_title_uses_round_name(self):
        submission = self.make_submission(user__full_name="Ada Lovelace")
        submission.refresh_from_db()
        self.assertEqual(submission.title, f"Ada Lovelace – {self.round}")

    @override_settings(SUBMISSION_AUTO_TITLE_TEMPLATE="{full_name} {round}")
    def test_invalid_template_falls_back(self):
        submission = self.make_submission(user__full_name="Ada Lovelace")
        submission.refresh_from_db()
        self.assertEqual(submission.title, "Ada Lovelace")

    def test_title_cut_to_max_length(self):
        # exclude__title drops the default title block, title__max_length adds
        # one with the option set.
        submission = self.make_submission(
            user__full_name="Ada Lovelace",
            form_fields__exclude__title=True,
            form_fields__title__max_length=6,
        )
        submission.refresh_from_db()
        self.assertEqual(submission.title, "Ada L…")

    def test_title_follows_name_change(self):
        submission = self.make_submission(user__full_name="Ada")
        submission.user.full_name = "Ada Lovelace"
        submission.user.save()
        submission.create_revision(by=submission.user)
        submission.refresh_from_db()
        self.assertEqual(submission.title, "Ada Lovelace")

    def test_lab(self):
        lab = LabFactory()
        with override_settings(SUBMISSION_AUTO_TITLE_PAGES=[lab.id]):
            submission = LabSubmissionFactory(page=lab, user__full_name="Ada Lovelace")
            self.assertNotIn(
                title_field_id(lab.get_defined_fields()), lab.get_form_fields()
            )
        submission.refresh_from_db()
        self.assertEqual(submission.title, "Ada Lovelace")

    def test_other_fund_unchanged(self):
        submission = ApplicationSubmissionFactory(
            form_data__title="My title", user__full_name="Ada Lovelace"
        )
        submission.refresh_from_db()
        self.assertEqual(submission.title, "My title")

        other_round = RoundFactory()
        self.assertIn(
            title_field_id(other_round.get_defined_fields()),
            other_round.get_form_fields(),
        )

    def test_title_field_hidden_on_apply_page(self):
        for page in (self.round, self.round.fund.specific):
            with self.subTest(page=page):
                self.assertNotIn(
                    title_field_id(page.get_defined_fields()), page.get_form_fields()
                )


@override_settings(FORCE_LOGIN_FOR_APPLICATION=False)
class TestAutoTitleApply(TestCase):
    def test_title_set_on_submit(self):
        fund = FundTypeFactory()
        round_page = RoundFactory(parent=fund, now=True)
        fields = round_page.forms.first().fields
        data = CustomFormFieldsFactory.form_response(fields)
        for field in fields:
            if isinstance(field.block, EmailBlock):
                data[field.id] = "ada@example.com"
            if isinstance(field.block, FullNameBlock):
                data[field.id] = "Ada Lovelace"
        # The posted data includes a title, it should be ignored.
        data[title_field_id(fields)] = "A posted title"

        request = make_request(
            AnonymousUser(), data, method="post", site=fund.get_site()
        )
        with override_settings(SUBMISSION_AUTO_TITLE_PAGES=[fund.id]):
            response = fund.serve(request)
        self.assertEqual(response.status_code, 302)
        self.assertIn("success", response.url)
        self.assertEqual(ApplicationSubmission.objects.get().title, "Ada Lovelace")


class TestAutoTitleEditView(AutoTitleMixin, BaseSubmissionViewTestCase):
    user_factory = StaffFactory

    def test_edit_submission(self):
        submission = self.make_submission(user__full_name="Ada Lovelace")
        response = self.get_page(submission, "edit")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, f'name="{submission.named_blocks["title"]}"')

        # A posted title is ignored, the title is set from the template.
        data = prepare_form_data(submission, title="A posted title")
        response = self.post_page(submission, {"submit": True, **data}, "edit")
        self.assertRedirects(response, self.url(submission))
        submission = self.refresh(submission)
        self.assertEqual(submission.title, "Ada Lovelace")
