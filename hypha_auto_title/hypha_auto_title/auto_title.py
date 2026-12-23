from django.conf import settings
from django.utils.html import strip_tags
from django.utils.text import Truncator

from hypha.apply.funds.blocks import TitleBlock
from hypha.apply.funds.models import ApplicationSubmission
from hypha.apply.funds.models.applications import ApplicationBase, LabBase, RoundBase


def get_page_id(obj):
    """Return the id of the fund or lab page an application form belongs to.

    obj is what builds the form or is saved: a submission, or the round, fund
    or lab page an applicant applies on. Anything else returns None.
    """
    if isinstance(obj, ApplicationSubmission):
        return obj.page_id
    if isinstance(obj, RoundBase):
        return obj.fund.id
    if isinstance(obj, ApplicationBase | LabBase):
        return obj.id
    return None


def is_auto_title(obj):
    """True if obj's fund or lab is listed in SUBMISSION_AUTO_TITLE_PAGES."""
    page_id = get_page_id(obj)
    return page_id is not None and page_id in settings.SUBMISSION_AUTO_TITLE_PAGES


def get_title_field(submission):
    """Return the submission's title field (stream child), or None."""
    for field in submission.form_fields:
        if isinstance(field.block, TitleBlock):
            return field
    return None


def get_auto_title(submission):
    """Return a title built from the SUBMISSION_AUTO_TITLE_TEMPLATE setting.

    Falls back to the applicant's full name if the template is invalid, so a
    misconfigured setting can not break saving submissions. The title is
    truncated with an ellipsis to the title field's max length, if one is set.
    """
    full_name = submission.form_data.get("full_name", "")
    ctx = {
        "full_name": full_name,
        "fund_name": submission.fund_name,
        "round_name": submission.round if submission.round else submission.page,
    }
    try:
        title = settings.SUBMISSION_AUTO_TITLE_TEMPLATE.format(**ctx)
    except Exception:
        # Any template error, e.g. KeyError, AttributeError or TypeError.
        title = full_name
    title = strip_tags(title)
    field = get_title_field(submission)
    max_length = field.value.get("max_length") if field else None
    if max_length:
        title = Truncator(title).chars(max_length)
    return title
