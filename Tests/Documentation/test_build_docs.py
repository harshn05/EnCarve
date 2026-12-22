from __future__ import annotations

import importlib.util
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[2] / "tools" / "docs" / "build_docs.py"
SPEC = importlib.util.spec_from_file_location("build_docs", SCRIPT)
build_docs = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(build_docs)


class DocumentationDiscoveryTests(unittest.TestCase):
    def test_discovers_recursively_and_excludes_generated_directories(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "README.md").write_text("# Home", encoding="utf-8")
            (root / "Module").mkdir()
            (root / "Module" / "README.MD").write_text("# Module", encoding="utf-8")
            (root / "nested" / "docs").mkdir(parents=True)
            (root / "nested" / "docs" / "guide.md").write_text("# Guide", encoding="utf-8")
            for excluded in ("Build-Output", ".git", "site", "node_modules", ".venv"):
                directory = root / excluded
                directory.mkdir()
                (directory / "ignored.md").write_text("ignored", encoding="utf-8")
            (root / "docs").mkdir()
            (root / "docs" / "generated.md").write_text("generated", encoding="utf-8")
            found = build_docs.discover_markdown_files(root)
            relative = {item.relative_to(root).as_posix() for item in found}
            self.assertEqual(relative, {"Module/README.MD", "README.md", "nested/docs/guide.md"})

    def test_excluded_directories_are_pruned_before_descent(self):
        import os
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "Build-Output" / "deep" / "nested").mkdir(parents=True)
            (root / "Build-Output" / "deep" / "nested" / "ignored.md").write_text("ignored", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "guide.md").write_text("# Guide", encoding="utf-8")
            original_walk, visited = os.walk, []

            def recording_walk(*args, **kwargs):
                for current, dirs, files in original_walk(*args, **kwargs):
                    visited.append(Path(current).relative_to(root).as_posix())
                    yield current, dirs, files

            with patch.object(build_docs.os, "walk", side_effect=recording_walk):
                found = build_docs.discover_markdown_files(root)
            self.assertEqual([p.relative_to(root).as_posix() for p in found], ["src/guide.md"])
            self.assertFalse(any(path.startswith("Build-Output") for path in visited))

    def test_root_readme_maps_to_home_and_uppercase_extension_normalizes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            home = root / "README.md"
            upper = root / "Module" / "README.MD"
            upper.parent.mkdir()
            upper.write_text("# Module", encoding="utf-8")
            self.assertEqual(build_docs.destination_for(home, root), root / "docs" / "index.md")
            self.assertEqual(build_docs.destination_for(upper, root), root / "docs" / "Module" / "README.md")

    def test_main_passes_one_discovery_inventory_to_navigation_and_staging(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "README.md").write_text("# Home", encoding="utf-8")
            inventory = [root / "README.md"]
            with patch.object(build_docs, "discover_markdown_files", return_value=inventory) as discover, \
                 patch.object(build_docs, "prepare_navigation", return_value=None) as nav, \
                 patch.object(build_docs, "stage_documentation", return_value=(1, 0)) as stage, \
                 patch.object(build_docs, "stage_website_assets", return_value=3) as website_assets, \
                 patch.object(build_docs, "REPOSITORY_ROOT", root):
                self.assertEqual(build_docs.main(), 0)
                discover.assert_called_once_with()
                nav.assert_called_once_with(markdown_files=inventory)
                stage.assert_called_once_with(markdown_files=inventory)
                website_assets.assert_called_once_with()


class WebsiteAssetStagingTests(unittest.TestCase):
    def test_mkdocs_theme_points_to_staged_logo_and_favicon(self):
        config = (build_docs.REPOSITORY_ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertIn("logo: assets/EnCarve-icon.png", config)
        self.assertIn("favicon: assets/favicon.ico", config)
        self.assertIn("custom_dir: tools/docs/overrides", config)

    def test_stages_logo_favicon_social_preview_and_css_into_generated_docs_tree(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source_assets = root / "tools" / "docs" / "assets"
            source_assets.mkdir(parents=True)
            (source_assets / "EnCarve-icon.png").write_bytes(b"logo-png")
            (source_assets / "favicon.ico").write_bytes(b"favicon-ico")
            (source_assets / "encarve-evo-sim-social.jpg").write_bytes(b"social-jpeg")
            css = root / "tools" / "docs" / "site.css"
            css.write_text("body { color: black; }", encoding="utf-8")

            copied = build_docs.stage_website_assets(root)

            self.assertEqual(copied, 4)
            self.assertEqual((root / "docs" / "assets" / "EnCarve-icon.png").read_bytes(), b"logo-png")
            self.assertEqual((root / "docs" / "assets" / "favicon.ico").read_bytes(), b"favicon-ico")
            self.assertEqual((root / "docs" / "assets" / "encarve-evo-sim-social.jpg").read_bytes(), b"social-jpeg")
            self.assertFalse((root / "docs" / "overrides").exists())
            self.assertEqual((root / "docs" / "stylesheets" / "site.css").read_text(encoding="utf-8"), "body { color: black; }")

    def test_missing_required_branding_asset_fails_clearly(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source_assets = root / "tools" / "docs" / "assets"
            source_assets.mkdir(parents=True)
            (source_assets / "EnCarve-icon.png").write_bytes(b"logo-png")
            (source_assets / "favicon.ico").write_bytes(b"favicon-ico")
            (root / "tools" / "docs" / "site.css").write_text("body {}", encoding="utf-8")

            with self.assertRaisesRegex(FileNotFoundError, "encarve-evo-sim-social.jpg"):
                build_docs.stage_website_assets(root)

    def test_template_exposes_site_wide_large_social_preview_metadata(self):
        template = (build_docs.REPOSITORY_ROOT / "tools" / "docs" / "overrides" / "main.html").read_text(encoding="utf-8")
        self.assertIn('{% block extrahead %}', template)
        self.assertNotIn('page.is_homepage', template)
        self.assertIn('property="og:image"', template)
        self.assertIn('name="twitter:card"', template)
        self.assertIn("encarve-evo-sim-social.jpg", template)


class ReleaseAndErrataDocumentationTests(unittest.TestCase):
    def test_release_and_errata_pages_are_present_and_in_manual_navigation(self):
        root = build_docs.REPOSITORY_ROOT
        release = root / "tools" / "docs" / "releases" / "EnCarve-v0.1.0-alpha.1.md"
        erratum = root / "tools" / "docs" / "errata" / "EnCarve-Documentation-Erratum_v0.1.0-alpha.1.md"
        manifest = (root / "tools" / "docs" / "docs-order.yml").read_text(encoding="utf-8")

        self.assertTrue(release.is_file())
        self.assertTrue(erratum.is_file())
        self.assertIn('title: "Part VII | Releases and Errata"', manifest)
        self.assertIn('source: tools/docs/releases/EnCarve-v0.1.0-alpha.1.md', manifest)
        self.assertIn('source: tools/docs/errata/EnCarve-Documentation-Erratum_v0.1.0-alpha.1.md', manifest)

    def test_erratum_records_exact_correction_and_impact(self):
        path = build_docs.REPOSITORY_ROOT / "tools" / "docs" / "errata" / "EnCarve-Documentation-Erratum_v0.1.0-alpha.1.md"
        content = path.read_text(encoding="utf-8")
        incorrect = "29ebb952f281b01a607ae65a3e170d311ac19b71d"
        corrected = "29ebb95f281b01a607ae65a3e170d311ac19b71d"
        self.assertIn(incorrect, content)
        self.assertIn(corrected, content)
        self.assertEqual(len(incorrect), 41)
        self.assertEqual(len(corrected), 40)
        self.assertIn("Impact on verification results: None.", content)
        self.assertIn("a933366", content)


class BreadcrumbTests(unittest.TestCase):
    def test_builder_and_runtime_with_same_module_name_are_distinguished(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            builder = root / "Builders" / "EnCarve-Base" / "README.md"
            runtime = root / "EnCarve-Base" / "README.md"
            builder.parent.mkdir(parents=True)
            runtime.parent.mkdir(parents=True)
            self.assertEqual(build_docs.breadcrumb_for(builder, root)[0], ["EnCarve", "EnCarve Builders", "EnCarve-Base Builder"])
            self.assertEqual(build_docs.breadcrumb_for(runtime, root)[0], ["EnCarve", "EnCarve Runtime Modules", "EnCarve-Base", "Runtime Overview"])

    def test_nested_builder_readme_is_labelled_as_build_implementation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "Builders" / "EnCarve-Base" / "Build" / "README.md"
            source.parent.mkdir(parents=True)
            self.assertEqual(build_docs.breadcrumb_for(source, root)[0], ["EnCarve", "EnCarve Builders", "EnCarve-Base Builder", "Build Implementation"])

    def test_runtime_history_and_nested_component_have_contextual_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            history = root / "EnCarve-MSYS2" / "Evolution.md"
            nested = root / "EnCarve-Base" / "_GNU_Utils" / "_MSYS2" / "README.md"
            history.parent.mkdir(parents=True)
            nested.parent.mkdir(parents=True)
            self.assertEqual(build_docs.breadcrumb_for(history, root)[0], ["EnCarve", "EnCarve Runtime Modules", "EnCarve-MSYS2", "Evolution"])
            self.assertEqual(build_docs.breadcrumb_for(nested, root)[0], ["EnCarve", "EnCarve-Base Components", "Command-Line Utilities", "MSYS2 Utilities", "Component Guide"])

    def test_part_one_documents_use_overview_breadcrumbs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            technical = root / "tools" / "docs" / "EnCarve-Technical-Overview.md"
            verification = root / "tools" / "docs" / "FIRST-RUN-VERIFICATION.md"
            technical.parent.mkdir(parents=True)
            expected = ["EnCarve", "EnCarve Overview"]
            self.assertEqual(
                build_docs.breadcrumb_for(technical, root, title="EnCarve Technical Overview")[0],
                expected + ["EnCarve Technical Overview"],
            )
            self.assertEqual(
                build_docs.breadcrumb_for(verification, root)[0],
                expected + ["First-Run Verification"],
            )


class DocumentTitleTests(unittest.TestCase):
    def test_front_matter_title_has_highest_priority(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "Module" / "README.md"
            source.parent.mkdir()
            self.assertEqual(build_docs.resolve_document_title('---\ntitle: "Explicit Module Title"\n---\n\n# H1 Title\n', source, root), "Explicit Module Title")

    def test_first_h1_is_used_when_front_matter_title_is_absent(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "Module" / "README.md"
            source.parent.mkdir()
            self.assertEqual(build_docs.resolve_document_title('---\nsummary: "metadata only"\n---\n\n# Actual Module Title\n', source, root), "Actual Module Title")

    def test_h1_inside_fenced_code_is_ignored(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "Module" / "guide.md"
            source.parent.mkdir()
            self.assertEqual(build_docs.resolve_document_title('```md\n# Not a heading\n```\n\n# Real Heading\n', source, root), "Real Heading")

    def test_filename_fallback_is_used_when_no_title_or_h1_exists(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "Module" / "README.md"
            source.parent.mkdir()
            self.assertEqual(build_docs.resolve_document_title("No heading here.\n", source, root), "Module")

    def test_generated_title_is_added_without_replacing_existing_front_matter(self):
        original = '---\ndescription: "A description"\n---\n\n# Module Title\n'
        generated = build_docs.add_generated_title(original, "Module Title")
        self.assertTrue(generated.startswith('---\ntitle: "Module Title"\ndescription: "A description"\n---\n'))
        self.assertEqual(build_docs.add_generated_title('---\ntitle: "Existing"\n---\n# H1\n', "H1"), '---\ntitle: "Existing"\n---\n# H1\n')

    def test_breadcrumb_precedes_content_when_no_front_matter_exists(self):
        breadcrumb = "> **YOU ARE HERE**\n>\n> EnCarve / Module\n\n"
        generated = build_docs.insert_breadcrumb_after_front_matter("# Module\n\nBody\n", breadcrumb)
        self.assertTrue(generated.startswith(breadcrumb + "# Module"))

    def test_breadcrumb_follows_front_matter_and_precedes_content(self):
        breadcrumb = "> **YOU ARE HERE**\n>\n> EnCarve / Module\n\n"
        markdown = '---\ntitle: "Module"\n---\n\n# Module\n'
        generated = build_docs.insert_breadcrumb_after_front_matter(markdown, breadcrumb)
        self.assertTrue(generated.startswith('---\ntitle: "Module"\n---\n\n> **YOU ARE HERE**'))
        self.assertLess(generated.index("**YOU ARE HERE**"), generated.index("# Module"))


class DocumentationStagingTests(unittest.TestCase):
    def test_stages_markdown_with_title_and_breadcrumb_without_changing_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            original = "# Module Title\n\n[Home](../README.md)\n"
            (root / "README.md").write_text("# Home\n", encoding="utf-8")
            (root / "Module").mkdir()
            (root / "Module" / "README.md").write_text(original, encoding="utf-8")
            count, _ = build_docs.stage_documentation(root)
            self.assertEqual(count, 2)
            staged = (root / "docs" / "Module" / "README.md").read_text(encoding="utf-8")
            self.assertTrue(staged.startswith('---\ntitle: "Module Title"\n---\n\n> **YOU ARE HERE**'))
            self.assertIn("[Home](../index.md)", staged)
            self.assertIn("Source: `Module/README.md`", staged)
            self.assertLess(staged.index("**YOU ARE HERE**"), staged.index("# Module Title"))
            self.assertEqual((root / "Module" / "README.md").read_text(encoding="utf-8"), original)

    def test_staging_recreates_docs_and_copies_local_assets(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "README.md").write_text("# Home\n\n![Image](assets/picture.png)\n", encoding="utf-8")
            (root / "assets").mkdir()
            (root / "assets" / "picture.png").write_bytes(b"image")
            stale = root / "docs" / "stale.md"
            stale.parent.mkdir()
            stale.write_text("stale", encoding="utf-8")
            build_docs.stage_documentation(root)
            self.assertFalse(stale.exists())
            self.assertEqual((root / "docs" / "assets" / "picture.png").read_bytes(), b"image")
            staged_home = (root / "docs" / "index.md").read_text(encoding="utf-8")
            self.assertIn("![Image](assets/picture.png)", staged_home)
            self.assertNotIn("github.com/harshn05/EnCarve/blob/main/assets/picture.png", staged_home)


class PdfSelfLinkTests(unittest.TestCase):
    def test_reference_manual_download_link_is_marked_for_pdf_exclusion(self):
        readme = (build_docs.REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertRegex(
            readme,
            r'\[!\[PDF Reference Manual\]\(https://img\.shields\.io/badge/PDF_Reference_Manual-[^)]+\)\]\(https://harshn05\.github\.io/EnCarve/pdf/EnCarve-Documentation\.pdf\)',
        )
        pdf_css = (build_docs.REPOSITORY_ROOT / "tools" / "docs" / "pdf.css").read_text(encoding="utf-8")
        print_rules = pdf_css.split("@media print", 1)[1]
        self.assertIn(".md-typeset .encarve-home-hero,", print_rules)
        self.assertIn(".md-typeset .encarve-architecture-preview", print_rules)
        self.assertIn("display: none !important;", print_rules)

    def test_pdf_stylesheet_hides_only_elements_marked_no_pdf(self):
        css = (build_docs.REPOSITORY_ROOT / "tools" / "docs" / "pdf.css").read_text(encoding="utf-8")
        print_rules = css.split("@media print", 1)[1]
        self.assertIn(".md-typeset .no-pdf {", print_rules)
        self.assertIn("display: none !important;", print_rules)


if __name__ == "__main__":
    unittest.main()
