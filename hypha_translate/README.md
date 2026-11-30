# Hypha translate

A [DJP](https://djp.readthedocs.io/) plugin for [Hypha](https://github.com/HyphaApp/hypha) that adds machine translation of submissions, using [Argos Translate](https://github.com/argosopentech/argos-translate).

Staff (and finance/contracting users) get a "Translate" button among the submission actions. It translates the free text answers (title, single and multi line text and rich text fields) of a submission for display only, nothing is saved. Translations run locally on the server, no application content is sent to a third party.

Translated answers are cached for a week, keyed on the original text, so a submission is only translated again when its answers change.

## Installing

The plugin is registered through the `djp` entry point, installing it in Hypha's Python environment is all that is needed to enable it.

Argos Translate runs its models with [CTranslate2](https://github.com/OpenNMT/CTranslate2), PyTorch is only needed by a sentence splitting library (stanza) it depends on. The CPU only build of PyTorch is all that is needed, so use the PyTorch CPU index as below. Otherwise you get the full CUDA build of PyTorch, several GB of extra packages.

With pip, e.g. in a deployment's requirements file:

```
--extra-index-url https://download.pytorch.org/whl/cpu
hypha-translate @ git+https://github.com/HyphaApp/hypha-plugins@hypha_translate-v1.0.0#subdirectory=hypha_translate
```

With uv, in a Hypha checkout after `uv sync`:

```bash
uv pip install --extra-index-url https://download.pytorch.org/whl/cpu \
    "hypha-translate @ git+https://github.com/HyphaApp/hypha-plugins@hypha_translate-v1.0.0#subdirectory=hypha_translate"
```

`uv sync` removes packages that are not in Hypha's lock file, so run the install again after it. `uv run` does not remove them.

## Installing languages

Argos Translate handles translations via its own packages, e.g. Arabic → English is one package and English → Arabic is another.

Install and uninstall these packages with the management commands `install_languages` and `uninstall_languages`. Packages are specified as `<from language code>_<to language code>`. For example, to install the Arabic → English and French → English packages:

```bash
python3 manage.py install_languages ar_en fr_en
```

Other options:

- `--all` installs all available packages (uses a lot of disk space).
- `--select` presents a numbered list of available packages to choose from.
- `--noinput` skips the confirmation prompt.

To remove packages, use `uninstall_languages` with package codes or `--all`:

```bash
python3 manage.py uninstall_languages ar_en
```

## Hypha extension points used

- `{% hook "submission_admin_actions" %}`: the "Translate" button.
- `{% hook "submission_answers_before" %}`: the loading indicator, and loading the translation for URLs like `?fl=ar&tl=en`.
- The answers are in the `#rendered-answers` element, which the plugin replaces with the translated version.

## Development and tests

See the [hypha-plugins README](../README.md#development).

```bash
uv pip install -e plugins/hypha-plugins/hypha_translate
uv run pytest plugins/hypha-plugins/hypha_translate
```
