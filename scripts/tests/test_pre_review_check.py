#!/usr/bin/env python3
"""
Unit tests for scripts/pre_review_check.py.

Covers: check_version_compat, check_no_hardcoded_ids, check_inline_imports,
check_create_decorator, check_acl_xml_ids, check_no_secrets.

Run with:
    python3 scripts/tests/test_pre_review_check.py
"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

CHECK_SCRIPT = Path(__file__).resolve().parent.parent / 'pre_review_check.py'


def _load_checker(root: Path, custom_addons: Path, module_names: set, issues_list: list):
    """
    Load pre_review_check as a module (safe: main() is guarded by __name__).
    Patches ROOT, CUSTOM_ADDONS, CUSTOM_MODULE_NAMES and issue() for isolation.
    """
    spec = importlib.util.spec_from_file_location('pre_review_check', CHECK_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ROOT = root
    mod.CUSTOM_ADDONS = custom_addons
    mod.CUSTOM_MODULE_NAMES = module_names
    mod.ISSUES = issues_list

    def _issue(filepath, line_no, msg):
        issues_list.append(f'  [{filepath.name}:{line_no}] {msg}')

    mod.issue = _issue
    return mod


def _load_for_module(mod_dir: Path, issues_list: list):
    """Convenience wrapper: scan one custom module directory."""
    return _load_checker(
        root=mod_dir.parent,
        custom_addons=mod_dir.parent,
        module_names={mod_dir.name},
        issues_list=issues_list,
    )


def _load_for_xml(xml_file: Path, issues_list: list):
    """Convenience wrapper: scan one XML file via check_version_compat."""
    mod = _load_checker(
        root=xml_file.parent,
        custom_addons=xml_file.parent,
        module_names=set(),
        issues_list=issues_list,
    )
    mod._branch_changed_xml_files = lambda: [xml_file]
    return mod


class TestCheckVersionCompatPortalEntry(unittest.TestCase):
    """check 5a — portal_my_home_entry"""

    def _run(self, xml_content):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            xml_file = Path(td) / 'test.xml'
            xml_file.write_text(xml_content)
            mod = _load_for_xml(xml_file, issues)
            mod.check_version_compat()
        return issues

    def test_portal_my_home_entry_detected(self):
        issues = self._run('<xpath expr="//div[@id=\'portal_my_home_entry\']"/>')
        self.assertTrue(any('portal_my_home_entry' in i for i in issues),
                        f'Expected portal_my_home_entry finding, got: {issues}')

    def test_portal_docs_entry_clean(self):
        issues = self._run('<xpath expr="//div[@id=\'portal_docs_entry\']"/>')
        self.assertFalse(any('portal_my_home_entry' in i for i in issues),
                         f'False positive on portal_docs_entry: {issues}')


class TestCheckVersionCompatTField(unittest.TestCase):
    """check 5b — <t t-field=...> on a <t> element"""

    def _run(self, xml_content):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            xml_file = Path(td) / 'test.xml'
            xml_file.write_text(xml_content)
            mod = _load_for_xml(xml_file, issues)
            mod.check_version_compat()
        return issues

    def test_t_tfield_detected(self):
        issues = self._run('<t t-field="o.partner_id.name"/>')
        self.assertTrue(any('t-field' in i for i in issues),
                        f'Expected t-field finding, got: {issues}')

    def test_span_tfield_clean(self):
        issues = self._run('<span t-field="o.partner_id.name"/>')
        self.assertFalse(any('t-field' in i for i in issues),
                         f'False positive on span t-field: {issues}')

    def test_td_tfield_clean(self):
        """<td t-field=...> must NOT fire (only <t ...> fires)."""
        issues = self._run('<td t-field="o.amount_total"/>')
        self.assertFalse(any('t-field' in i for i in issues),
                         f'False positive on td t-field: {issues}')

    def test_template_tfield_clean(self):
        """<template ...> tag must NOT fire."""
        issues = self._run('<template id="x" t-field="something"/>')
        self.assertFalse(any('t-field' in i for i in issues),
                         f'False positive on template t-field: {issues}')

    def test_commented_out_tfield_no_false_positive(self):
        """Commented-out <t t-field> must NOT fire after OQ-GOV-01 fix."""
        issues = self._run('<!-- <t t-field="o.partner_id.name"/> -->')
        self.assertFalse(any('t-field' in i for i in issues),
                         f'False positive on commented-out t-field: {issues}')


class TestCheckVersionCompatTreeTag(unittest.TestCase):
    """check 5c — <tree> advisory (exits 0, prints warning only)"""

    def _run(self, xml_content):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            xml_file = Path(td) / 'test.xml'
            xml_file.write_text(xml_content)
            mod = _load_for_xml(xml_file, issues)
            mod.check_version_compat()
        return issues

    def test_tree_tag_does_not_add_issue(self):
        """<tree> is advisory only — must NOT add to ISSUES (no fatal exit)."""
        issues = self._run('        <tree string="Items">')
        self.assertEqual(issues, [],
                         f'<tree> must be advisory only (no ISSUES entry), got: {issues}')

    def test_list_tag_clean(self):
        """<list> (the preferred Odoo 17 form) must NOT trigger the advisory."""
        issues = self._run('        <list string="Items">')
        self.assertEqual(issues, [],
                         f'False positive on <list>: {issues}')


class TestCheckNoHardcodedIds(unittest.TestCase):
    """check 4 — hardcoded database ID constants (ISSUE-003 recurrence prevention)"""

    def _load_and_run(self, py_content):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            mod_dir = Path(td) / 'my_module' / 'models'
            mod_dir.mkdir(parents=True)
            (mod_dir / 'stock_picking.py').write_text(py_content)
            mod = _load_for_module(Path(td) / 'my_module', issues)
            mod.check_no_hardcoded_ids()
        return issues

    def test_hardcoded_id_constant_detected(self):
        """CRUDE_OIL_TANK_IDS = {141, 142} must fire."""
        issues = self._load_and_run('CRUDE_OIL_TANK_IDS = {141, 142}\n')
        self.assertTrue(any('hardcoded database ID' in i for i in issues),
                        f'Expected hardcoded-ID finding, got: {issues}')

    def test_name_based_lookup_clean(self):
        """Runtime name lookup must NOT fire."""
        issues = self._load_and_run(
            "tanks = self.env['stock.location'].search([('name', 'ilike', 'Crude Oil Tank')])\n"
        )
        self.assertFalse(any('hardcoded database ID' in i for i in issues),
                         f'False positive on name-based lookup: {issues}')


class TestCheckInlineImports(unittest.TestCase):
    """check 1 — inline imports inside method bodies"""

    def _run(self, py_content):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            mod_dir = Path(td) / 'my_mod' / 'models'
            mod_dir.mkdir(parents=True)
            (mod_dir / 'test.py').write_text(py_content)
            mod = _load_for_module(Path(td) / 'my_mod', issues)
            mod.check_inline_imports()
        return issues

    def test_inline_import_detected(self):
        code = 'def my_method(self):\n    import os\n    return os.getcwd()\n'
        issues = self._run(code)
        self.assertTrue(any('Inline import' in i for i in issues),
                        f'Expected inline import finding, got: {issues}')

    def test_module_level_import_clean(self):
        code = 'import os\n\ndef my_method(self):\n    return os.getcwd()\n'
        issues = self._run(code)
        self.assertFalse(any('Inline import' in i for i in issues),
                         f'False positive on module-level import: {issues}')


class TestCheckCreateDecorator(unittest.TestCase):
    """check 2 — create() overrides must have @api.model_create_multi"""

    def _run(self, py_content):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            mod_dir = Path(td) / 'my_mod' / 'models'
            mod_dir.mkdir(parents=True)
            (mod_dir / 'test.py').write_text(py_content)
            mod = _load_for_module(Path(td) / 'my_mod', issues)
            mod.check_create_decorator()
        return issues

    def test_missing_decorator_detected(self):
        code = 'class MyModel:\n    def create(self, vals):\n        return super().create(vals)\n'
        issues = self._run(code)
        self.assertTrue(any('missing @api.model_create_multi' in i for i in issues),
                        f'Expected missing decorator finding, got: {issues}')

    def test_with_decorator_clean(self):
        code = (
            'class MyModel:\n'
            '    @api.model_create_multi\n'
            '    def create(self, vals_list):\n'
            '        return super().create(vals_list)\n'
        )
        issues = self._run(code)
        self.assertFalse(any('missing @api.model_create_multi' in i for i in issues),
                         f'False positive with decorator present: {issues}')


class TestCheckAclXmlIds(unittest.TestCase):
    """check 3 — ACL group refs must exist in groups.xml"""

    def _run(self, csv_content, groups_xml_content):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            mod_dir = Path(td) / 'my_mod'
            sec = mod_dir / 'security'
            sec.mkdir(parents=True)
            (sec / 'ir.model.access.csv').write_text(csv_content)
            if groups_xml_content is not None:
                (sec / 'groups.xml').write_text(groups_xml_content)
            mod = _load_for_module(mod_dir, issues)
            mod.check_acl_xml_ids()
        return issues

    def test_missing_group_ref_detected(self):
        csv = 'id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\n'
        csv += 'access_test,test,model_my_model,group_nonexistent,1,0,0,0\n'
        groups = '<odoo><data><record id="group_other" model="res.groups"/></data></odoo>'
        issues = self._run(csv, groups)
        self.assertTrue(any('ACL group ref not found' in i for i in issues),
                        f'Expected ACL finding, got: {issues}')

    def test_known_group_ref_clean(self):
        csv = 'id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\n'
        csv += 'access_test,test,model_my_model,group_manager,1,0,0,0\n'
        groups = '<odoo><data><record id="group_manager" model="res.groups"/></data></odoo>'
        issues = self._run(csv, groups)
        self.assertFalse(any('ACL group ref not found' in i for i in issues),
                         f'False positive on known group ref: {issues}')

    def test_cross_module_prefix_skipped(self):
        """OQ-GOV-04: cross-module refs (mrp.*, base.*, etc.) must not raise false positives."""
        csv = 'id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\n'
        csv += 'access_mrp_user,test,model_my_model,mrp.group_mrp_user,1,1,1,0\n'
        csv += 'access_mrp_mgr,test,model_my_model,mrp.group_mrp_manager,1,1,1,1\n'
        csv += 'access_base,test,model_my_model,base.group_user,1,0,0,0\n'
        # no local groups.xml — none needed for cross-module refs
        issues = self._run(csv, None)
        self.assertFalse(any('ACL group ref not found' in i for i in issues),
                         f'False positive on cross-module group refs: {issues}')

    def test_unknown_local_ref_still_detected(self):
        """Cross-module skip must not suppress genuinely local unknown refs."""
        csv = 'id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\n'
        csv += 'access_test,test,model_my_model,my_mod.group_nonexistent,1,0,0,0\n'
        groups = '<odoo><data><record id="group_other" model="res.groups"/></data></odoo>'
        issues = self._run(csv, groups)
        self.assertTrue(any('ACL group ref not found' in i for i in issues),
                        f'Expected ACL finding for unknown local ref, got: {issues}')


class TestCheckNoSecrets(unittest.TestCase):
    """check 6 — no hardcoded passwords/secrets"""

    def _run_root(self, root: Path, issues_list: list):
        mod = _load_checker(
            root=root,
            custom_addons=root,
            module_names=set(),
            issues_list=issues_list,
        )
        return mod

    def test_hardcoded_password_in_py_detected(self):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / 'config.py').write_text("password = 'dummy_password_fixture'\n")
            mod = self._run_root(Path(td), issues)
            mod.check_no_secrets()
        self.assertTrue(any('hardcoded secret' in i for i in issues),
                        f'Expected secret finding, got: {issues}')

    def test_example_file_excluded(self):
        issues = []
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / '.env.example').write_text("password = 'dummy_password_fixture'\n")
            mod = self._run_root(Path(td), issues)
            mod.check_no_secrets()
        self.assertFalse(any('hardcoded secret' in i for i in issues),
                         f'False positive on .example file: {issues}')


if __name__ == '__main__':
    unittest.main()
