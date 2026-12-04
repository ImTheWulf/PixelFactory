import unittest
from PIL import Image, ImageDraw, ImageChops
from backend.services.palette_service import PaletteLabService

class SeamlessTests(unittest.TestCase):
    def fixture(self, size):
        im = Image.new('RGBA', size, (40, 60, 70, 255))
        x,y = size[0]//2,size[1]//2
        ImageDraw.Draw(im).rectangle((x-2,y-2,x+2,y+2), fill=(220,80,30,0))
        return im

    def test_zero_strength_identity(self):
        for size in [(32,32),(31,33),(1,1)]:
            with self.subTest(size=size):
                im=self.fixture(size)
                self.assertEqual(im.tobytes(), PaletteLabService.seamless_cleanup_rgba(im,strength=0).tobytes())

    def test_dimensions_and_mode(self):
        for size in [(32,32),(31,33),(1,1)]:
            with self.subTest(size=size):
                out=PaletteLabService.seamless_cleanup_rgba(self.fixture(size))
                self.assertEqual((out.size,out.mode),(size,'RGBA'))

    def test_even_alpha_alignment(self):
        im=self.fixture((32,32))
        out=PaletteLabService.seamless_cleanup_rgba(im)
        self.assertEqual(im.getchannel('A').tobytes(),out.getchannel('A').tobytes())

    def test_odd_alpha_alignment(self):
        im=self.fixture((31,33))
        out=PaletteLabService.seamless_cleanup_rgba(im)
        self.assertEqual(im.getchannel('A').tobytes(),out.getchannel('A').tobytes())

    def test_even_center_preserved(self):
        im=self.fixture((64,64))
        out=PaletteLabService.seamless_cleanup_rgba(im)
        box=(28,28,36,36)
        diff=ImageChops.difference(im.crop(box),out.crop(box))
        self.assertLessEqual(max(v[1] for v in diff.getextrema()),2)

if __name__ == '__main__':
    unittest.main()
