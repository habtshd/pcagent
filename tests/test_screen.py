import unittest

from pcagent.screen import build_screen_message


class ScreenMessageTests(unittest.TestCase):
    def test_builds_openai_compatible_image_message(self):
        image = "data:image/jpeg;base64,ZmFrZQ=="
        message = build_screen_message("Describe this screen.", image)

        self.assertEqual(message["role"], "user")
        self.assertEqual(message["content"][0]["type"], "image_url")
        self.assertEqual(message["content"][0]["image_url"]["url"], image)
        self.assertEqual(message["content"][1]["type"], "text")
        self.assertEqual(message["content"][1]["text"], "Describe this screen.")


if __name__ == "__main__":
    unittest.main()
