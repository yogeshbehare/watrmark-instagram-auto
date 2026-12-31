import unittest
import media_metadata as m


class MetadataTests(unittest.TestCase):
    def test_reviewed_coaster_caption_matches_source_and_has_required_tags(self):
        item=m.for_source('b8768450036bd673d8eceef82ea967164f93fcc16913156756e5025eee2a8ec5')
        self.assertIn('Custom Printed Coasters',item['title'])
        self.assertIn('Custom printed coasters',item['caption'])
        self.assertEqual(len(item['hashtags']),5)
        self.assertIn('#watrmark',item['hashtags'])
        self.assertIn('#printyourmark',item['hashtags'])
        self.assertNotIn('tissue',item['caption'].lower())

    def test_unknown_footage_gets_no_invented_product_claims(self):
        item=m.for_source('a'*64)
        self.assertNotIn('coaster',item['caption'].lower())
        self.assertNotIn('amazon',item['caption'].lower())
