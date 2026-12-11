import os
import unittest
from datetime import date
from unittest.mock import patch

from config import AppConfig, load_config
from models.tarefa import Tarefa
from services.errors import InputError, ResponseError
from services.llm import prepare_prompt, request_task


class AppConfigTests(unittest.TestCase):
    def test_load_config_reads_generation_parameters(self):
        environment = {
            "MODEL": "gemini-test",
            "PROVIDER": "google_genai",
            "GOOGLE_API_KEY": "test-key-only",
            "TEMPERATURE": "0.6",
            "MAX_TOKENS": "1200",
            "REQUEST_TIMEOUT": "45",
        }
        with patch.dict(os.environ, environment, clear=True):
            config = load_config()

        self.assertEqual(config.temperature, 0.6)
        self.assertEqual(config.max_tokens, 1200)
        self.assertEqual(config.timeout_seconds, 45.0)

    def test_invalid_temperature_is_rejected(self):
        environment = {
            "MODEL": "gemini-test",
            "PROVIDER": "google_genai",
            "GOOGLE_API_KEY": "test-key-only",
            "TEMPERATURE": "3",
        }
        with patch.dict(os.environ, environment, clear=True):
            with self.assertRaisesRegex(Exception, "TEMPERATURE"):
                load_config()


class LLMLogicTests(unittest.TestCase):
    def setUp(self):
        self.config = AppConfig(
            model="gemini-test",
            provider="google_genai",
            credential_name="GOOGLE_API_KEY",
        )

    def test_empty_description_is_rejected(self):
        with self.assertRaises(InputError):
            request_task("   ", self.config, model_factory=lambda _: None)

    def test_prompt_uses_fixed_current_date(self):
        prompt = prepare_prompt("Entregar trabalho amanhã", date(2026, 12, 11))

        self.assertIn("2026-12-11", prompt)
        self.assertIn("Entregar trabalho amanhã", prompt)

    def test_simulated_model_response_is_converted_to_task(self):
        class SimulatedModel:
            def invoke(self, prompt):
                return {
                    "materia": "Teste",
                    "descricao": "Tarefa simulada",
                    "data": "2026-12-12",
                }

        class SimulatedClient:
            def with_structured_output(self, model):
                return SimulatedModel()

        task = request_task(
            "Tarefa simulada",
            self.config,
            model_factory=lambda _: SimulatedClient(),
        )

        self.assertEqual(task.materia, "Teste")
        self.assertEqual(task.descricao, "Tarefa simulada")

    def test_invalid_simulated_response_is_rejected(self):
        class SimulatedModel:
            def invoke(self, prompt):
                return {"materia": "Teste"}

        class SimulatedClient:
            def with_structured_output(self, model):
                return SimulatedModel()

        with self.assertRaises(ResponseError):
            request_task(
                "Tarefa simulada",
                self.config,
                model_factory=lambda _: SimulatedClient(),
            )


if __name__ == "__main__":
    unittest.main()
