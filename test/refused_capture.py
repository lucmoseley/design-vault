import io

from PIL import Image
from playwright.sync_api import Error

REFUSAL = "Protocol error (Page.captureScreenshot): Unable to capture screenshot"


class RefusingPage:
    def __init__(self, refuses=(1,), message=REFUSAL, size=(2, 2), colour=(0, 0, 0)):
        self.refuses, self.message, self.shots = refuses, message, 0
        self.size, self.colour = size, colour

    def set_content(self, html):
        pass

    def evaluate(self, script):
        return None

    def close(self):
        pass

    def screenshot(self, **options):
        self.shots += 1
        if self.shots in self.refuses:
            raise Error(self.message)
        png = io.BytesIO()
        Image.new("RGBA", self.size, self.colour).save(png, "PNG")
        return png.getvalue()
