# Hypha auto title

Hides the "Application title" field from applicants for chosen funds and labs, and sets the title from a template instead, e.g. the applicant's name.

The title is set every time an application in one of those funds or labs is submitted or edited, by the applicant or by staff. A change to the applicant's name in their account shows up in the title the next time the application is edited.

Uses Hypha's `form_field_hidden` and `submission_clean` [plugin hooks](https://github.com/HyphaApp/hypha/blob/main/docs/references/plugins.md).

## Installing

See [Installing a plugin](../README.md#installing-a-plugin). The plugin has no dependencies besides Hypha.

## Settings

Set these as environment variables or in `local.py`.

### `SUBMISSION_AUTO_TITLE_PAGES`

List of page ids, default empty (the plugin does nothing). As an environment variable, comma separated: `SUBMISSION_AUTO_TITLE_PAGES=12,34`.

The ids of the funds and labs whose applications get an auto title. A fund covers all of its rounds. A page's id is in its Wagtail admin edit URL, e.g. `/admin/pages/12/edit/`.

### `SUBMISSION_AUTO_TITLE_TEMPLATE`

String, default `{full_name}`.

The template for the title. Available placeholders are `{full_name}`, `{fund_name}` and `{round_name}`. An invalid template falls back to `{full_name}`. The title is truncated with an ellipsis to the title field's "Max length", if one is set.

## Privacy

The title is shown to everyone who can see the application, including reviewers and partners, on dashboards, in notifications and as the project title. With `{full_name}` in the template the applicant's identity is revealed, even when `HIDE_IDENTITY_FROM_REVIEWERS` is on.

## Notes

- Applications made before a fund was added to `SUBMISSION_AUTO_TITLE_PAGES` keep their title until they are next edited.
- If the plugin is uninstalled or a fund is removed from the list, the title field shows again, filled in with the auto title.
