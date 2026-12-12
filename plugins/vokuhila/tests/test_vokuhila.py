"""Tests for the Codex-only Vokuhila plugin (routing, safety, shells, conflicts, manifests)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
PLUGIN = ROOT / "plugins" / "vokuhila"


class VokuhilaPluginTests(unittest.TestCase):
    def shells(self):
        if os.name == "nt":
            found = []
            for sh in (
                ("powershell.exe", "-NoProfile", "-NonInteractive", "-Command"),
                ("pwsh.exe", "-NoProfile", "-NonInteractive", "-Command"),
                (r"C:\Program Files\Git\bin\bash.exe", "-c"),
            ):
                if shutil.which(sh[0]) or Path(sh[0]).is_file():
                    found.append(sh)
            return found
        return [("/bin/sh", "-c"), ("bash", "-c")]

    def hook_command(self) -> str:
        data = json.loads((PLUGIN / "hooks" / "codex-hooks.json").read_text(encoding="utf-8"))
        return data["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"]

    def run_hook_direct(self, payload: object, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        env = {k: v for k, v in os.environ.items() if not k.startswith("VOKUHILA_")}
        env["CODEX_HOME"] = str(PLUGIN / ".nonexistent-codex-home")
        if extra_env:
            env.update(extra_env)
        stdin_text = payload if isinstance(payload, str) else json.dumps(payload)
        return subprocess.run(
            ["node", str(PLUGIN / "hooks" / "vokuhila-hook.js")],
            input=stdin_text,
            encoding="utf-8",
            capture_output=True,
            env=env,
            timeout=10,
        )

    def test_codex_only_manifest_contract(self):
        mp = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        entries = [p for p in mp["plugins"] if p["name"] == "vokuhila"]
        self.assertEqual(len(entries), 1)
        codex_m = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(entries[0]["version"], codex_m["version"])
        self.assertEqual(codex_m["hooks"], "./hooks/codex-hooks.json")
        self.assertEqual(codex_m["skills"], "./codex-skills/")
        self.assertFalse((PLUGIN / "skills").exists())
        self.assertFalse((PLUGIN / "hooks" / "hooks.json").exists())
        self.assertFalse((PLUGIN / "hooks.json").exists())
        skill_md = PLUGIN / "codex-skills" / "vokuhila" / "SKILL.md"
        self.assertTrue(skill_md.is_file())
        self.assertIn("disable-model-invocation: true", skill_md.read_text(encoding="utf-8"))
        openai_yaml = PLUGIN / "codex-skills" / "vokuhila" / "agents" / "openai.yaml"
        self.assertTrue(openai_yaml.is_file())
        self.assertIn("allow_implicit_invocation: false", openai_yaml.read_text(encoding="utf-8"))
        self.assertIn(f"vokuhila-hook-rev={codex_m['version']}", self.hook_command())

    def test_model_routing_terra_luna_vs_astra_sol_and_unknown(self):
        for model in ("gpt-6.1-terra", "gpt-5.6-terra", "gpt-6-luna", "gpt-5.6-luna", "gpt-6-luna-2026-12-01"):
            with self.subTest(model=model):
                res = self.run_hook_direct({"hook_event_name": "UserPromptSubmit", "model": model, "prompt": "Fix bug"})
                self.assertEqual(res.returncode, 0, res.stderr)
                ctx = json.loads(res.stdout)["hookSpecificOutput"]["additionalContext"]
                self.assertIn("Codex profile: robust (Terra/Luna) | code & file changes only", ctx)
                self.assertIn("1. Decide autonomously:", ctx)
                self.assertIn("2. Root cause over workaround:", ctx)
                self.assertLess(ctx.index("1. Decide autonomously:"), ctx.index("2. Root cause over workaround:"))
                self.assertIn("3. Robustness over crash:", ctx)
                self.assertIn("4. Real verification:", ctx)
                self.assertIn("add a regression test", ctx)
                self.assertIn("5. Scope guard:", ctx)
                self.assertIn("6. Keep closing concise:", ctx)

        for model in (
            "gpt-6.3-astra", "openai/gpt-6.3-astra", "gpt-6.3-astra-2026-12-11",
            "gpt-6.2-astra", "gpt-6-astra", "gpt-6.2-sol", "gpt-6.1-sol",
            "gpt-6-luna7foo", "gpt-6-terrax", "gpt-7-unknown", "",
        ):
            with self.subTest(model=model):
                res = self.run_hook_direct({"hook_event_name": "UserPromptSubmit", "model": model, "prompt": "Fix bug"})
                self.assertEqual(res.returncode, 0, res.stderr)
                ctx = json.loads(res.stdout)["hookSpecificOutput"]["additionalContext"]
                self.assertIn("Codex profile: thoroughness & follow-through (Astra/Sol/default)", ctx)
                self.assertIn("1. Root cause over workaround:", ctx)
                self.assertIn("2. Think through & finish cleanly:", ctx)
                self.assertIn("3. Real verification:", ctx)
                self.assertIn("add a regression test", ctx)
                self.assertIn("4. Keep closing concise:", ctx)

    def test_modes_and_explicit_vokuhila_trigger(self):
        for off_val in ("off", "OFF", "0", "false", "disabled"):
            res = self.run_hook_direct(
                {"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "/vokuhila build x"},
                {"VOKUHILA_MODE": off_val},
            )
            self.assertEqual(res.returncode, 0)
            self.assertEqual(res.stdout, "")

        res_full = self.run_hook_direct(
            {"hook_event_name": "UserPromptSubmit", "model": "gpt-6.3-astra", "prompt": "Build x"},
            {"VOKUHILA_MODE": "full"},
        )
        self.assertIn("Deep verification active (/vokuhila)", json.loads(res_full.stdout)["hookSpecificOutput"]["additionalContext"])

        for trigger in (
            "/vokuhila build this cleanly",
            "Please check with $vokuhila.",
            "Run $vokuhila.",
            "[$vokuhila](C:/skills/vokuhila/SKILL.md) check this",
            "Please ($vokuhila)!",
        ):
            with self.subTest(trigger=trigger):
                res_t = self.run_hook_direct({"hook_event_name": "UserPromptSubmit", "model": "gpt-6.3-astra", "prompt": trigger})
                self.assertIn("Deep verification active (/vokuhila)", json.loads(res_t.stdout)["hookSpecificOutput"]["additionalContext"])

        for non_trigger in (
            "Check /vokuhila.json",
            "Read plugins/vokuhila/SKILL.md",
            "See /vokuhila/foo.js",
            "Test /vokuhila-bar",
        ):
            with self.subTest(non_trigger=non_trigger):
                res_nt = self.run_hook_direct({"hook_event_name": "UserPromptSubmit", "model": "gpt-6.2-sol", "prompt": non_trigger})
                ctx = json.loads(res_nt.stdout)["hookSpecificOutput"]["additionalContext"]
                self.assertIn("Codex profile: thoroughness & follow-through", ctx)

        for ev in ("SessionStart", "Stop", "PreToolUse", " UserPromptSubmit", "UserPromptSubmit "):
            res_ev = self.run_hook_direct({"hook_event_name": ev, "model": "gpt-6.1-terra", "prompt": "hi"})
            self.assertEqual(res_ev.returncode, 0)
            self.assertEqual(res_ev.stdout, "")

    def test_security_never_echoes_secret_and_handles_bad_or_oversized_stdin(self):
        secret = "SUPER_SECRET_CANARY_987654"
        res = self.run_hook_direct({
            "hook_event_name": "UserPromptSubmit",
            "model": "gpt-6.1-terra; echo PWNED",
            "cwd": "/tmp/$(touch /tmp/pwned)",
            "prompt": f"Use token {secret} and $(whoami)",
        })
        self.assertEqual(res.returncode, 0)
        self.assertEqual(res.stderr, "")
        self.assertNotIn(secret, res.stdout)
        self.assertNotIn("PWNED", res.stdout)

        for bad_input in ("{not valid json", "", "[]", json.dumps({"model": "gpt-6.1-terra", "prompt": "hi"})):
            with self.subTest(bad_input=bad_input):
                res_bad = self.run_hook_direct(bad_input)
                self.assertEqual(res_bad.returncode, 0)
                self.assertEqual(res_bad.stderr, "")
                self.assertEqual(res_bad.stdout, "")

        # Oversized stdin (> 1 MB) fails open cleanly
        oversized = json.dumps({"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "A" * (1200 * 1024)})
        res_big = self.run_hook_direct(oversized)
        self.assertEqual(res_big.returncode, 0)
        self.assertEqual(res_big.stderr, "")
        self.assertEqual(res_big.stdout, "")

        res_bom = self.run_hook_direct("\ufeff" + json.dumps({"hook_event_name": "UserPromptSubmit", "model": "gpt-6-luna", "prompt": "ok"}))
        self.assertIn("Codex profile: robust", json.loads(res_bom.stdout)["hookSpecificOutput"]["additionalContext"])

    def test_portable_entrypoint_in_real_shells_with_special_path(self):
        cmd = self.hook_command()
        with tempfile.TemporaryDirectory(prefix="vokuhila ü '$ space ") as td:
            copied = Path(td) / "vokuhila"
            shutil.copytree(PLUGIN / "hooks", copied / "hooks")
            other_plugin = Path(td) / "other-plugin"
            (other_plugin / "hooks").mkdir(parents=True)
            (other_plugin / "hooks" / "run-hook.cjs").write_text("module.exports={run(){throw new Error('wrong plugin');}};\n", encoding="utf-8")

            for shell in self.shells():
                for case_name, extra in (
                    ("CODEX_PLUGIN_ROOT", {"CODEX_PLUGIN_ROOT": str(copied)}),
                    ("PLUGIN_ROOT", {"PLUGIN_ROOT": str(copied)}),
                    ("CLAUDE_PLUGIN_ROOT", {"CLAUDE_PLUGIN_ROOT": str(copied)}),
                    ("CODEX_PLUGIN_ROOT_wins_over_PLUGIN_ROOT_and_CLAUDE", {
                        "CODEX_PLUGIN_ROOT": str(copied),
                        "PLUGIN_ROOT": str(other_plugin),
                        "CLAUDE_PLUGIN_ROOT": str(other_plugin),
                    }),
                ):
                    with self.subTest(shell=shell[0], case=case_name):
                        env = {
                            k: v for k, v in os.environ.items()
                            if not k.startswith(("VOKUHILA_", "CLAUDE_PLUGIN_ROOT", "PLUGIN_ROOT", "CODEX_PLUGIN_ROOT"))
                        }
                        env["CODEX_HOME"] = str(Path(td) / "isolated-codex-home")
                        env.update(extra)
                        res = subprocess.run(
                            [*shell, cmd],
                            input=json.dumps({"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "Fix"}),
                            encoding="utf-8",
                            capture_output=True,
                            env=env,
                            cwd=td,
                            timeout=12,
                        )
                        self.assertEqual(res.returncode, 0, res.stderr)
                        self.assertEqual(res.stderr, "")
                        ctx = json.loads(res.stdout)["hookSpecificOutput"]["additionalContext"]
                        self.assertIn("Codex profile: robust (Terra/Luna)", ctx)

            # Relative PLUGIN_ROOT must be rejected (never loads from cwd)
            env_rel = {k: v for k, v in os.environ.items() if not k.startswith(("VOKUHILA_", "CLAUDE_PLUGIN_ROOT", "PLUGIN_ROOT", "CODEX_PLUGIN_ROOT"))}
            env_rel["PLUGIN_ROOT"] = "."
            res_rel = subprocess.run(
                [*self.shells()[0], cmd],
                input=json.dumps({"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "Fix"}),
                encoding="utf-8",
                capture_output=True,
                env=env_rel,
                cwd=str(copied),
                timeout=12,
            )
            self.assertEqual(res_rel.returncode, 0, res_rel.stderr)
            self.assertEqual(res_rel.stdout, "")

            # Corrupt/throwing launcher fails open cleanly
            broken = Path(td) / "broken"
            (broken / "hooks").mkdir(parents=True)
            (broken / "hooks" / "run-hook.cjs").write_text("throw new Error('corrupt');\n", encoding="utf-8")
            (broken / "hooks" / "vokuhila-hook.js").write_text("", encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if not k.startswith(("VOKUHILA_", "CLAUDE_PLUGIN_ROOT", "PLUGIN_ROOT", "CODEX_PLUGIN_ROOT"))}
            env["CODEX_PLUGIN_ROOT"] = str(broken)
            res_broken = subprocess.run(
                [*self.shells()[0], cmd],
                input=json.dumps({"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "Fix"}),
                encoding="utf-8",
                capture_output=True,
                env=env,
                cwd=td,
                timeout=12,
            )
            self.assertEqual(res_broken.returncode, 0, res_broken.stderr)
            self.assertEqual(res_broken.stdout, "")
            self.assertEqual(res_broken.stderr, "")

    def test_ponytail_conflict_warning_and_guards(self):
        with tempfile.TemporaryDirectory() as td:
            ch = Path(td) / "codex_home"
            ch.mkdir()
            cfg = ch / "config.toml"

            # 1. Standard TOML table triggers warning across all profiles
            cfg.write_text(
                '[plugins."vokuhila@vokuhila"]\nenabled = true\n\n'
                '[plugins."ponytail@ponytail"]\nenabled = true # active\n',
                encoding="utf-8",
            )
            for model, prompt, expected_profile in (
                ("gpt-6.1-terra", "Fix bug", "Codex profile: robust"),
                ("gpt-6.3-astra", "Fix bug", "Codex profile: thoroughness & follow-through"),
                ("gpt-6.2-sol", "Fix bug", "Codex profile: thoroughness & follow-through"),
                ("gpt-6.3-astra", "$vokuhila Fix bug", "Deep verification active"),
            ):
                with self.subTest(case="table_enabled", model=model, prompt=prompt):
                    res = self.run_hook_direct(
                        {"hook_event_name": "UserPromptSubmit", "model": model, "prompt": prompt},
                        {"CODEX_HOME": str(ch)},
                    )
                    self.assertEqual(res.returncode, 0, res.stderr)
                    ctx = json.loads(res.stdout)["hookSpecificOutput"]["additionalContext"]
                    self.assertTrue(ctx.startswith("[VOKUHILA-CONFLICT]"), ctx)
                    self.assertIn(expected_profile, ctx)

            # 2. VOKUHILA_MODE=off remains completely silent
            res_off = self.run_hook_direct(
                {"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "Fix bug"},
                {"CODEX_HOME": str(ch), "VOKUHILA_MODE": "off"},
            )
            self.assertEqual(res_off.returncode, 0)
            self.assertEqual(res_off.stdout, "")

            # 3. Relative CODEX_HOME is ignored safely (no conflict warning, normal profile emitted)
            res_rel_home = self.run_hook_direct(
                {"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "Fix bug"},
                {"CODEX_HOME": "relative/codex_home"},
            )
            self.assertEqual(res_rel_home.returncode, 0)
            ctx_rh = json.loads(res_rel_home.stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertNotIn("[VOKUHILA-CONFLICT]", ctx_rh)
            self.assertIn("Codex profile: robust", ctx_rh)

            # 4. TOML variants (inline, quoted keys, dotted, top-level inline, relative dotted, multi-marketplace)
            for name, content in (
                ("inline", '[plugins]\n"ponytail@ponytail" = { enabled = true }\n'),
                ("quoted_keys", '["plugins"."ponytail@custom-mp"]\n"enabled" = true\n'),
                ("single_quoted_keys", "['plugins'.'ponytail@ponytail']\n'enabled' = true\n"),
                ("dotted_key", 'plugins."ponytail@ponytail".enabled = true\n'),
                ("dotted_inline", 'plugins."ponytail@alpha" = { enabled = true }\n'),
                ("relative_dotted_key", '[plugins]\n"ponytail@ponytail".enabled = true\n'),
                ("bare_ponytail", '[plugins.ponytail]\nenabled = true\n'),
                ("multi_marketplace_one_active", '[plugins]\n"ponytail@alpha".enabled = true\n"ponytail@beta".enabled = false\n'),
            ):
                with self.subTest(toml_variant=name):
                    cfg.write_text(content, encoding="utf-8")
                    res_v = self.run_hook_direct(
                        {"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "Fix bug"},
                        {"CODEX_HOME": str(ch)},
                    )
                    self.assertEqual(res_v.returncode, 0, res_v.stderr)
                    self.assertIn("[VOKUHILA-CONFLICT]", json.loads(res_v.stdout)["hookSpecificOutput"]["additionalContext"])

            # 5. False-positive guards (incl. embedded string inside inline table & case-sensitive keys)
            for name, content in (
                ("disabled", '[plugins."ponytail@ponytail"]\nenabled = false\n'),
                ("commented", '[plugins."ponytail@ponytail"]\n# enabled = true\n'),
                ("other_plugin", '[plugins."ponytail@ponytail"]\n[plugins."other@mp"]\nenabled = true\n'),
                ("inline_disabled", '[plugins]\n"ponytail@ponytail" = { enabled = false }\n'),
                ("inline_string_decoy", '[plugins]\n"ponytail@ponytail" = { note = "foo, enabled = true", enabled = false }\n'),
                ("relative_dotted_disabled", '[plugins]\n"ponytail@ponytail".enabled = false\n'),
                ("uppercase_enabled_key", '[plugins."ponytail@ponytail"]\nENABLED = true\n'),
                ("multiline_double", 'developer_instructions = """\n[plugins."ponytail@ponytail"]\nenabled = true\n"""\n'),
                ("multiline_single", "developer_instructions = '''\n[plugins.\"ponytail@ponytail\"]\nenabled = true\n'''\n"),
                ("oversized", '[plugins."ponytail@ponytail"]\nenabled = true\n' + ("# pad\n" * 100000)),
            ):
                with self.subTest(guard=name):
                    cfg.write_text(content, encoding="utf-8")
                    res_g = self.run_hook_direct(
                        {"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "Fix bug"},
                        {"CODEX_HOME": str(ch)},
                    )
                    self.assertEqual(res_g.returncode, 0, res_g.stderr)
                    ctx = json.loads(res_g.stdout)["hookSpecificOutput"]["additionalContext"]
                    self.assertNotIn("[VOKUHILA-CONFLICT]", ctx)

            # 6. Unreadable / directory config.toml fails open cleanly
            cfg.unlink()
            cfg.mkdir()
            res_dir = self.run_hook_direct(
                {"hook_event_name": "UserPromptSubmit", "model": "gpt-6.1-terra", "prompt": "Fix bug"},
                {"CODEX_HOME": str(ch)},
            )
            self.assertEqual(res_dir.returncode, 0)
            self.assertNotIn("[VOKUHILA-CONFLICT]", json.loads(res_dir.stdout)["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
