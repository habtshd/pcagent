import io
import json
import unittest
from unittest.mock import patch

from pcagent.config import Config
from pcagent.lm_studio import LMStudioClient


class LMStudioStreamingTests(unittest.TestCase):
    def test_stream_chat_yields_text_chunks(self):
        events = (
            b'data: {"choices":[{"delta":{"content":"Hello"}}]}\n\n'
            b'data: {"choices":[{"delta":{"content":" there!"}}]}\n\n'
            b'data: [DONE]\n\n'
        )
        client = LMStudioClient(Config(model="gemma-test"))

        with patch("pcagent.lm_studio.urlopen", return_value=io.BytesIO(events)) as mocked:
            chunks = list(client.stream_chat([{"role": "user", "content": "Hi"}]))

        self.assertEqual(chunks, ["Hello", " there!"])
        request = mocked.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertTrue(payload["stream"])
        self.assertEqual(payload["model"], "gemma-test")


if __name__ == "__main__":
    unittest.main()
