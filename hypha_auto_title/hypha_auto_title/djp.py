"""DJP hooks, see Hypha's docs/references/plugins.md.

This module is imported while Hypha's settings load, so Django and Hypha code
is imported inside the hook functions.
"""

import djp
from environs import env


@djp.hookimpl
def settings(current_settings):
    current_settings.setdefault(
        "SUBMISSION_AUTO_TITLE_TEMPLATE",
        env("SUBMISSION_AUTO_TITLE_TEMPLATE", "{full_name}"),
    )
    current_settings.setdefault(
        "SUBMISSION_AUTO_TITLE_PAGES",
        env.list("SUBMISSION_AUTO_TITLE_PAGES", [], subcast=int),
    )


@djp.hookimpl
def form_field_hidden(form, block, struct_value):
    from hypha.apply.funds.blocks import TitleBlock

    from .auto_title import is_auto_title

    if isinstance(block, TitleBlock) and is_auto_title(form):
        return True
    return None


@djp.hookimpl
def submission_clean(submission):
    from .auto_title import get_auto_title, is_auto_title

    if is_auto_title(submission):
        submission.form_data["title"] = get_auto_title(submission)
