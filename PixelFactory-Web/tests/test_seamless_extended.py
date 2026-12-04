"""PF-R002: deterministic coverage of seamless offset and edge behavior."""
import unittest
from PIL import Image, ImageChops, ImageDraw
from backend.services.palette_service import PaletteLabService


class SeamlessExtendedTests(unittest.TestCase):
    def test_alpha_across_dimension_parities(self):
        for size in [(32, 32), (31, 32), (32, 33), (31, 33), (1, 7), (7, 1), (1, 1), (2, 3)]:
            im = Image.new('RGBA', size)
            im.putdata([(40, 60, 70, (x * 37 + y * 61) % 256)
                        for y in range(size[1]) for x in range(size[0])])
            for strength in (0.25, 0.5, 1.0):
                with self.subTest(size=size, strength=strength):
                    out = PaletteLabService.seamless_cleanup_rgba(im, strength=strength)
                    self.assertEqual(out.getchannel('A').tobytes(), im.getchannel('A').tobytes())

    def test_center_alignment_odd_and_mixed(self):
        for size in [(63, 65), (63, 64), (64, 65), (64, 64)]:
            with self.subTest(size=size):
                im = Image.new('RGBA', size, (20, 30, 40, 255))
                x, y = size[0] // 2, size[1] // 2
                ImageDraw.Draw(im).rectangle((x-3, y-2, x+2, y+3), fill=(240, 100, 70, 255))
                box = (x-5, y-5, x+6, y+6)
                out = PaletteLabService.seamless_cleanup_rgba(im)
                diff = ImageChops.difference(im.crop(box), out.crop(box))
                self.assertLessEqual(max(high for _, high in diff.getextrema()), 2)

    def test_edge_blending_reduces_step(self):
        im = Image.new('RGBA', (64, 64), (20, 20, 20, 255))
        ImageDraw.Draw(im).rectangle((32, 0, 63, 63), fill=(220, 220, 220, 255))
        out = PaletteLabService.seamless_cleanup_rgba(im, strength=1)
        self.assertLess(abs(out.getpixel((0, 32))[0] - out.getpixel((63, 32))[0]), 200)

    def test_input_not_mutated_and_rgb_converted(self):
        im = Image.new('RGB', (31, 32), (20, 40, 60))
        before = im.tobytes()
        out = PaletteLabService.seamless_cleanup_rgba(im)
        self.assertEqual(im.tobytes(), before)
        self.assertEqual((out.mode, out.size), ('RGBA', im.size))
        self.assertEqual(out.getchannel('A').getextrema(), (255, 255))
