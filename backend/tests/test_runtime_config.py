import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main

SUPABASE_TEST_URL = "https://example-project.supabase.co"
PROD_BASE_ENV = {
    "APP_ENV": "production",
    "AI_PROVIDER": "openai",
    "OPENAI_API_KEY": "test-openai-key",
}


class RuntimeConfigTests(unittest.TestCase):
    def test_production_passes_with_supabase_url_and_no_jwt_secret(self) -> None:
        env = {**PROD_BASE_ENV, "SUPABASE_URL": SUPABASE_TEST_URL}
        with patch.dict(os.environ, env, clear=True):
            with self.assertLogs("consultation_audit", level="WARNING") as logs:
                main.validate_runtime_config()

        self.assertTrue(any("HS256 fallback is disabled" in line for line in logs.output))

    def test_production_passes_with_only_next_public_supabase_url(self) -> None:
        env = {**PROD_BASE_ENV, "NEXT_PUBLIC_SUPABASE_URL": SUPABASE_TEST_URL}
        with patch.dict(os.environ, env, clear=True):
            main.validate_runtime_config()

    def test_production_fails_without_supabase_url(self) -> None:
        with patch.dict(os.environ, PROD_BASE_ENV, clear=True):
            with self.assertRaises(RuntimeError) as ctx:
                main.validate_runtime_config()

        message = str(ctx.exception)
        self.assertIn("SUPABASE_URL", message)
        self.assertIn("NEXT_PUBLIC_SUPABASE_URL", message)

    def test_non_production_does_not_require_supabase_url(self) -> None:
        with patch.dict(os.environ, {"APP_ENV": "development"}, clear=True):
            main.validate_runtime_config()

    def test_no_hs256_warning_when_jwt_secret_is_set(self) -> None:
        secret_value = "do-not-log-this-secret-value"
        env = {**PROD_BASE_ENV, "SUPABASE_URL": SUPABASE_TEST_URL, "SUPABASE_JWT_SECRET": secret_value}
        with patch.dict(os.environ, env, clear=True):
            with self.assertNoLogs("consultation_audit", level="WARNING"):
                main.validate_runtime_config()

    def test_resolve_supabase_url_matches_previous_inline_rule(self) -> None:
        cases = [
            ({"SUPABASE_URL": " https://a.supabase.co/ "}, "https://a.supabase.co"),
            ({"NEXT_PUBLIC_SUPABASE_URL": "https://b.supabase.co//"}, "https://b.supabase.co"),
            ({"SUPABASE_URL": "https://a.supabase.co", "NEXT_PUBLIC_SUPABASE_URL": "https://b.supabase.co"}, "https://a.supabase.co"),
            ({"SUPABASE_URL": "   ", "NEXT_PUBLIC_SUPABASE_URL": "https://b.supabase.co"}, "https://b.supabase.co"),
            ({}, ""),
        ]
        for env, expected in cases:
            with self.subTest(env=env), patch.dict(os.environ, env, clear=True):
                self.assertEqual(main.resolve_supabase_url(), expected)


if __name__ == "__main__":
    unittest.main()
