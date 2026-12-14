import unittest
from unittest.mock import patch

from pcagent.chat import _parse_screen_arguments
from pcagent.screen import (
    build_screen_message,
    capture_screen_data_uri,
    validate_capture_options,
)


class ScreenMessageTests(unittest.TestCase):
    def test_builds_openai_compatible_image_message(self):
        image = "data:image/jpeg;base64,ZmFrZQ=="
        message = build_screen_message("Describe this screen.", image)

        self.assertEqual(message["role"], "user")
        self.assertEqual(message["content"][0]["type"], "image_url")
        self.assertEqual(message["content"][0]["image_url"]["url"], image)
        self.assertEqual(message["content"][1]["type"], "text")
        self.assertEqual(message["content"][1]["text"], "Describe this screen.")


class CaptureValidationTests(unittest.TestCase):
    def test_accepts_valid_options(self):
        validate_capture_options(1, 1440, 75)

    def test_rejects_zero_or_negative_monitor(self):
        for number in (0, -1):
            with self.subTest(number=number):
                with self.assertRaises(ValueError):
                    validate_capture_options(number, 1440, 75)

    def test_rejects_too_small_image_dimension(self):
        with self.assertRaises(ValueError):
            validate_capture_options(1, 32, 75)

    def test_rejects_invalid_jpeg_quality(self):
        for quality in (0, 96, 100):
            with self.subTest(quality=quality):
                with self.assertRaises(ValueError):
                    validate_capture_options(1, 1440, quality)

    def test_invalid_monitor_is_rejected_before_dependencies_load(self):
        with patch("pcagent.screen._load_capture_dependencies") as load:
            with self.assertRaises(ValueError):
                capture_screen_data_uri(monitor_index=0)
            load.assert_not_called()


class ScreenCommandTests(unittest.TestCase):
    def test_default_monitor_and_question(self):
        self.assertEqual(
            _parse_screen_arguments("/screen Describe my screen"),
            (1, "Describe my screen"),
        )

    def test_selects_monitor_with_separate_argument(self):
        self.assertEqual(
            _parse_screen_arguments('/screen --monitor 2 "Find the error"'),
            (2, "Find the error"),
        )

    def test_selects_monitor_with_equals_argument(self):
        self.assertEqual(
            _parse_screen_arguments("/screen --monitor=3 describe screen"),
            (3, "describe screen"),
        )

    def test_rejects_missing_monitor_number(self):
        with self.assertRaises(ValueError):
            _parse_screen_arguments("/screen --monitor")

    def test_rejects_invalid_monitor_number(self):
        with self.assertRaises(ValueError):
            _parse_screen_arguments("/screen --monitor abc")


if __name__ == "__main__":
    unittest.main()
