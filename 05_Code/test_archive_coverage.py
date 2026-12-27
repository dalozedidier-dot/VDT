import unittest

from bundle import archive_paths, check_coverage


class CoverageTests(unittest.TestCase):
    def test_scientific_folders_and_workflows(self):
        names = ['experiments/epigenetic_memory/phase2/results/communs.csv',
                 'future/data.csv', '09_Cosmologie/.gitignore']
        paths = archive_paths(names + ['.gitignore', '.github/workflows/archive.yml'])
        self.assertEqual(set(paths.values()), set(names + ['execution/workflows/archive.yml']))

    def test_missing_study(self):
        with self.assertRaisesRegex(ValueError, 'experiments/'):
            check_coverage(archive_paths(['experiments/a.csv']), {})

    def test_reserved_paths(self):
        for name in ['execution/tests.log', 'bundle/file', 'SHA256SUMS.json']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                archive_paths([name])
