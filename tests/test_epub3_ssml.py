import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile


class TestEpub3SSML(unittest.TestCase):
    def test_html_pronunciation_attributes(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            source = path / 'input.html'
            source.write_text(
                '<!DOCTYPE html><html lang="en" data-ssml-phoneme-alphabet="ipa">'
                '<head><meta charset="utf-8"><title>Pronunciation</title></head>'
                '<body><h1>Pronunciation</h1><p><span id="spoken" lang="grc" '
                'data-ssml-phoneme-ph="ɔːkeaːnós">ὠκεᾶνός</span></p></body></html>',
                encoding='utf-8',
            )
            subprocess.check_output([
                'ebookmaker', '--make=epub3.images', '--ebook=10001',
                f'--output-dir={path}', str(source),
            ], stderr=subprocess.STDOUT)
            with ZipFile(path / '10001-images-epub3.epub') as epub:
                chapters = [ElementTree.fromstring(epub.read(name)) for name in epub.namelist()
                            if name.endswith('.xhtml')]

        [(chapter, spoken)] = [(chapter, node) for chapter in chapters for node in chapter.iter()
                               if node.get('id') == 'spoken']
        ssml = '{http://www.w3.org/2001/10/synthesis}'
        self.assertEqual(chapter.get(ssml + 'alphabet'), 'ipa')
        self.assertEqual(spoken.get(ssml + 'ph'), 'ɔːkeaːnós')
        self.assertNotIn('data-ssml-phoneme-alphabet', chapter.attrib)
        self.assertNotIn('data-ssml-phoneme-ph', spoken.attrib)
        self.assertEqual(spoken.text, 'ὠκεᾶνός')
