from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import ai_maintainer_worker as worker


class OllamaModelMetadataTests(unittest.TestCase):
    def test_model_metadata_returns_digest_and_runtime_details(self) -> None:
        response = Mock()
        response.json.return_value = {
            "models": [
                {
                    "name": "qwen2.5:7b",
                    "model": "qwen2.5:7b",
                    "digest": "abc123",
                    "size": 123456,
                    "modified_at": "2026-12-20T12:00:00Z",
                    "details": {
                        "family": "qwen2",
                        "parameter_size": "7.6B",
                        "quantization_level": "Q4_K_M",
                    },
                }
            ]
        }
        response.raise_for_status.return_value = None

        with patch.object(worker.requests, "get", return_value=response) as get:
            result = worker.get_ollama_model_info(
                "qwen2.5:7b",
                "http://127.0.0.1:11434/",
            )

        self.assertEqual(result["digest"], "abc123")
        self.assertEqual(result["installed_model"], "qwen2.5:7b")
        self.assertEqual(result["parameter_size"], "7.6B")
        get.assert_called_once_with(
            "http://127.0.0.1:11434/api/tags",
            timeout=(5, 25),
        )

    def test_missing_model_fails_with_installed_model_list(self) -> None:
        response = Mock()
        response.json.return_value = {
            "models": [{"name": "gemma3:4b", "digest": "def456"}]
        }
        response.raise_for_status.return_value = None

        with patch.object(worker.requests, "get", return_value=response):
            with self.assertRaisesRegex(RuntimeError, "not installed"):
                worker.get_ollama_model_info(
                    "qwen2.5:7b",
                    "http://127.0.0.1:11434",
                )

    def test_generation_records_digest_and_usage_metrics(self) -> None:
        response = Mock()
        response.json.return_value = {
            "response": "A verified report body.",
            "model": "qwen2.5:7b",
            "prompt_eval_count": 120,
            "eval_count": 80,
            "total_duration": 500000000,
            "load_duration": 100000000,
        }
        response.raise_for_status.return_value = None
        status: dict[str, object] = {}

        with (
            patch.object(
                worker,
                "get_ollama_model_info",
                return_value={"digest": "abc123", "installed_model": "qwen2.5:7b"},
            ),
            patch.object(worker.requests, "post", return_value=response) as post,
        ):
            output = worker.call_local_ollama(
                "test prompt",
                "qwen2.5:7b",
                host="http://127.0.0.1:11434/",
                status=status,
            )

        self.assertEqual(output, "A verified report body.")
        self.assertEqual(status["status"], "success")
        self.assertEqual(status["model_info"]["digest"], "abc123")
        self.assertEqual(status["eval_count"], 80)
        self.assertEqual(post.call_args.kwargs["json"]["keep_alive"], "30m")

    def test_empty_generation_is_not_marked_as_success(self) -> None:
        response = Mock()
        response.json.return_value = {"response": ""}
        response.raise_for_status.return_value = None
        status: dict[str, object] = {}

        with (
            patch.object(
                worker,
                "get_ollama_model_info",
                return_value={"digest": "abc123"},
            ),
            patch.object(worker.requests, "post", return_value=response),
            patch.object(worker.time, "sleep"),
        ):
            output = worker.call_local_ollama(
                "test prompt",
                "qwen2.5:7b",
                status=status,
            )

        self.assertIsNone(output)
        self.assertEqual(status["status"], "failed")
        self.assertIn("empty response", status["error"])


if __name__ == "__main__":
    unittest.main()
