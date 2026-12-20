#!/usr/bin/env python3
"""Self-contained checks for the AI Pricing Network MVP (stdlib unittest)."""
from __future__ import annotations

import copy
import csv
import html
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "mcp"))

import fetch_openrouter as fo  # noqa: E402
import sponsor_inject as si  # noqa: E402
import server as mcp_server  # noqa: E402


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class DataIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models_doc = load("data/models.json")
        cls.free_doc = load("data/free_tiers.json")
        cls.diff_log = load("data/diff_log.json")
        cls.endpoints = load("data/endpoints.json")
        cls.sponsors_cfg = load("config/sponsors.json")

    def test_counts_are_consistent(self):
        stats = self.models_doc["stats"]
        models = self.models_doc["models"]
        self.assertEqual(stats["entries_total"], len(models))
        self.assertEqual(stats["canonical_models"], sum(1 for m in models if not m["is_alias"]))
        self.assertEqual(stats["alias_entries"], sum(1 for m in models if m["is_alias"]))
        self.assertEqual(stats["free_entries"], sum(1 for m in models if m["is_free"]))
        self.assertEqual(stats["providers"], len(self.models_doc["providers"]))
        self.assertGreater(stats["canonical_models"], 100)

    def test_prices_are_live_non_negative_and_converted(self):
        variable = 0
        for m in self.models_doc["models"]:
            p = m["pricing"]
            raw = p["raw_per_token"]
            self.assertIn("prompt", raw)
            raw_prompt = float(raw["prompt"])
            if m.get("is_variable_priced"):
                # OpenRouter uses -1 for route-dependent pricing: null per-1M, never negative
                variable += 1
                self.assertEqual(raw_prompt, -1.0)
                self.assertIsNone(p["input_per_1m"])
                self.assertIsNone(p["output_per_1m"])
                self.assertFalse(m["is_free"])
                continue
            self.assertAlmostEqual(p["input_per_1m"], raw_prompt * 1_000_000, places=5)
            self.assertAlmostEqual(p["output_per_1m"], float(raw["completion"]) * 1_000_000, places=5)
            self.assertGreaterEqual(p["input_per_1m"], 0)
            self.assertGreaterEqual(p["output_per_1m"], 0)
        self.assertEqual(variable, self.models_doc["stats"]["variable_priced_canonical"] + sum(
            1 for m in self.models_doc["models"] if m.get("is_variable_priced") and m["is_alias"]
        ))
        self.assertGreater(variable, 0)

    def test_free_definition(self):
        tiers = self.free_doc["free_tiers"]
        self.assertEqual(len(tiers), self.models_doc["stats"]["free_entries"])
        for t in tiers:
            self.assertEqual(t["pricing"]["input_per_1m"], 0)
            self.assertEqual(t["pricing"]["output_per_1m"], 0)
        # Per-request media models are zero-priced but NOT free
        zero_not_free = [m for m in self.models_doc["models"] if m["is_zero_priced"] and not m["is_free"]]
        self.assertEqual(len(zero_not_free), self.models_doc["stats"]["zero_priced_but_not_free"])
        for m in zero_not_free:
            self.assertTrue((m["pricing"].get("per_request_usd") or 0) > 0)
            self.assertNotIn(m["id"], {t["id"] for t in tiers})

    def test_rate_limit_policy_is_cited(self):
        policy = self.free_doc["rate_limit_policy"]
        self.assertIn("openrouter.ai/docs", policy["source"])
        tiers = {t["credits_purchased_all_time_usd"]: t for t in policy["tiers"]}
        self.assertEqual(tiers["less than 10"]["requests_per_day"], 50)
        self.assertEqual(tiers["at least 10"]["requests_per_day"], 1000)
        for t in policy["tiers"]:
            self.assertEqual(t["requests_per_minute"], 20)

    def test_diff_log_has_baseline(self):
        entries = self.diff_log["entries"]
        self.assertGreaterEqual(len(entries), 1)
        self.assertEqual(entries[0]["type"], "initial_snapshot")
        self.assertGreaterEqual(entries[0]["summary"]["models_compared"], 100)

    def test_endpoints_are_real_and_parsed(self):
        self.assertGreaterEqual(len(self.endpoints["models"]), 5)
        for mid, ep in self.endpoints["models"].items():
            self.assertEqual(ep["endpoint_count"], len(ep["endpoints"]))
            self.assertIn("summary", ep)
            for e in ep["endpoints"]:
                self.assertIn("provider_name", e)
                self.assertGreaterEqual(e["pricing"]["input_per_1m"], 0)

    def test_schema_and_all_json_parse(self):
        schema = load("api/schema.json")
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("ModelPrice", schema["$defs"])
        self.assertIn("GpuRateRecord", schema["$defs"])
        self.assertIn("SponsorSlot", schema["$defs"])
        for rel in [
            "api/network.json",
            "mcp/tools.json",
            "mcp/example_responses.json",
            "sites/llm-pricing/data.json",
            "sites/free-tiers/data.json",
            "sites/gpu-rates/data.json",
        ]:
            load(rel)


class DiffLogicTests(unittest.TestCase):
    def _state(self, price=1.0, ctx=1000, free=False):
        return {
            "captured_at": "2026-12-19T00:00:00Z",
            "count": 2,
            "models": {
                "a/model": {
                    "name": "A", "provider": "a", "variant": None, "is_free": free,
                    "context_length": ctx, "max_completion_tokens": 100,
                    "price": {
                        "input_per_1m": price, "output_per_1m": 2.0,
                        "cache_read_per_1m": None, "cache_write_per_1m": None,
                    },
                    "per_request_usd": None,
                },
                "b/model": {
                    "name": "B", "provider": "b", "variant": None, "is_free": False,
                    "context_length": 500, "max_completion_tokens": 100,
                    "price": {
                        "input_per_1m": 3.0, "output_per_1m": 4.0,
                        "cache_read_per_1m": None, "cache_write_per_1m": None,
                    },
                    "per_request_usd": None,
                },
            },
        }

    def test_initial_snapshot(self):
        d = fo.diff_states(None, self._state())
        self.assertEqual(d["type"], "initial_snapshot")
        self.assertFalse(d["changed"])

    def test_no_change(self):
        d = fo.diff_states(self._state(), self._state())
        self.assertEqual(d["type"], "no_change")
        self.assertFalse(d["changed"])

    def test_price_context_and_membership_changes(self):
        prev = self._state()
        cur = self._state(price=1.5, ctx=2000, free=True)
        cur["models"]["c/new"] = copy.deepcopy(cur["models"]["b/model"])
        del cur["models"]["b/model"]
        cur["count"] = 2
        d = fo.diff_states(prev, cur)
        self.assertTrue(d["changed"])
        self.assertEqual(d["type"], "price_diff")
        self.assertEqual(d["summary"]["price_changes"], 1)
        self.assertEqual(d["changes"]["price"][0]["field"], "input_per_1m")
        self.assertEqual(d["changes"]["price"][0]["old"], 1.0)
        self.assertEqual(d["changes"]["price"][0]["new"], 1.5)
        self.assertEqual(d["summary"]["context_changes"], 1)
        self.assertEqual(d["summary"]["free_flag_changes"], 1)
        self.assertEqual(d["changes"]["added"], ["c/new"])
        self.assertEqual(d["changes"]["removed"], ["b/model"])

    def test_per_1m_conversion(self):
        self.assertEqual(fo.per_1m("0.000008"), 8.0)
        self.assertEqual(fo.per_1m("0.00000005"), 0.05)
        self.assertEqual(fo.per_1m("0"), 0.0)
        self.assertIsNone(fo.per_1m(None))


class SponsorInjectionTests(unittest.TestCase):
    ACTIVE_AFFILIATES = {
        "railway": ("u9sSx4", "https://railway.com?referralCode=u9sSx4"),
        "novita": ("zji5mmm", "https://novita.ai/?ref=zji5mmm&utm_source=affiliate"),
        "runpod": ("xjm69t9q", "https://runpod.io?ref=xjm69t9q"),
    }

    def setUp(self):
        self.cfg = load("config/sponsors.json")

    def test_only_issued_affiliates_active_others_placeholder(self):
        active = [s for s in self.cfg["slots"] if s["active"]]
        self.assertTrue(active)
        for slot in active:
            self.assertIn(slot["provider"], self.ACTIVE_AFFILIATES)
            aff_id, target = self.ACTIVE_AFFILIATES[slot["provider"]]
            self.assertEqual(slot["affiliate_id"], aff_id)
            self.assertEqual(slot["target_url"], target)
            self.assertNotIn("REPLACE_WITH", slot["affiliate_id"])
        for provider in self.ACTIVE_AFFILIATES:
            sites = {s["site"] for s in active if s["provider"] == provider}
            self.assertEqual(sites, {"hub", "llm-pricing", "free-tiers", "gpu-rates"})
        for slot in self.cfg["slots"]:
            if not slot["active"]:
                self.assertIn("REPLACE_WITH", slot["affiliate_id"])
                self.assertNotIn(slot["provider"], self.ACTIVE_AFFILIATES)
        for provider, red in self.cfg["redirects"].items():
            if provider in self.ACTIVE_AFFILIATES:
                aff_id, target = self.ACTIVE_AFFILIATES[provider]
                self.assertTrue(red["active"])
                self.assertEqual(red["affiliate_id"], aff_id)
                self.assertEqual(red["target_url"], target)
            else:
                self.assertFalse(red["active"])
                self.assertIn("REPLACE_WITH", red["affiliate_id"])

    def test_inactive_slot_not_rendered(self):
        self.assertEqual(si.sponsor_block(self.cfg, "llm-pricing", "top", {"providers": ["*"]})["slots"], [])
        html_out = si.render_slot_area(self.cfg, "llm-pricing", "top", {"providers": ["*"]})
        self.assertIn("<!-- sponsor-slot:", html_out)
        self.assertNotIn("sponsor-card", html_out)

    def test_active_affiliate_slots_rendered_with_label(self):
        block = si.sponsor_block(self.cfg, "llm-pricing", "hosting", {"providers": ["*"]})
        self.assertEqual({s["provider"] for s in block["slots"]}, {"railway", "novita", "runpod"})
        for slot in block["slots"]:
            self.assertEqual(slot["url"], f"/go/{slot['provider']}")
            self.assertEqual(slot["affiliate_id_status"], "configured")
            self.assertEqual(slot["rel"], "sponsored nofollow noopener")
        html_out = si.render_slot_area(self.cfg, "llm-pricing", "hosting", {"providers": ["*"]})
        self.assertEqual(html_out.count('class="sponsor-card"'), 3)
        self.assertIn("Sponsored · Affiliate link", html_out)
        self.assertIn("Affiliate link — we may earn a commission", html_out)
        self.assertIn('href="go/railway/"', html_out)
        self.assertIn('href="go/novita/"', html_out)
        self.assertIn('href="go/runpod/"', html_out)
        self.assertIn('rel="sponsored nofollow noopener"', html_out)
        self.assertNotIn("openrouter", html_out)
        # Hub links to a deployed per-site /go page
        hub_out = si.render_slot_area(self.cfg, "hub", "hosting", {"providers": ["*"]}, link_prefix="sites/llm-pricing/go/")
        self.assertIn('href="sites/llm-pricing/go/railway/"', hub_out)
        self.assertIn('href="sites/llm-pricing/go/novita/"', hub_out)
        self.assertIn('href="sites/llm-pricing/go/runpod/"', hub_out)

    def test_runpod_active_on_gpu_rates_top_and_inline(self):
        for placement in ["top", "inline"]:
            html_out = si.render_slot_area(self.cfg, "gpu-rates", placement, {"providers": ["*"]})
            self.assertEqual(html_out.count('class="sponsor-card"'), 1)
            self.assertIn('href="go/runpod/"', html_out)
            self.assertIn("Sponsored · Affiliate link", html_out)
            self.assertIn("Affiliate link — we may earn a commission", html_out)
            self.assertIn('rel="sponsored nofollow noopener"', html_out)
        # Placeholder GPU slots (Lambda top, Modal inline) stay inactive
        for slot_id in ["gpu-rates-top", "gpu-rates-inline"]:
            slot = next(s for s in self.cfg["slots"] if s["slot_id"] == slot_id)
            self.assertFalse(slot["active"])
            self.assertIn("REPLACE_WITH", slot["affiliate_id"])

    def test_active_slot_rendering_and_context_match(self):
        cfg = copy.deepcopy(self.cfg)
        for s in cfg["slots"]:
            if s["slot_id"] == "llm-pricing-inline":
                s["active"] = True
                s["affiliate_id"] = "REAL_TEST_ID"
                s["target_url"] = "https://example.org/aff?ref=REAL_TEST_ID"
        # context match: deepseek is in providers list
        html_match = si.render_slot_area(cfg, "llm-pricing", "inline", {"providers": ["deepseek"]})
        self.assertIn("sponsor-card", html_match)
        self.assertIn('rel="sponsored nofollow noopener"', html_match)
        self.assertIn('href="go/together/"', html_match)
        # context miss: openai is not in this slot's provider list
        html_miss = si.render_slot_area(cfg, "llm-pricing", "inline", {"providers": ["openai"]})
        self.assertNotIn("sponsor-card", html_miss)
        self.assertIn("inactive placeholder", html_miss)
        # JSON block carries the /go/{provider} url
        block = si.sponsor_block(cfg, "llm-pricing", "inline", {"providers": ["deepseek"]})
        self.assertEqual(block["slots"][0]["url"], "/go/together")
        self.assertEqual(block["slots"][0]["affiliate_id_status"], "configured")
        self.assertTrue(block["disclosure"])

    def test_redirect_pages_inactive_and_active(self):
        inactive = si.redirect_page_html("openrouter", self.cfg["redirects"]["openrouter"], "LLM Pricing")
        self.assertIn("SPONSOR LINK INACTIVE (PLACEHOLDER)", inactive)
        self.assertNotIn("http-equiv=\"refresh\"", inactive)
        active_entry = {"label": "Test", "target_url": "https://example.org/x?ref=REAL", "active": True}
        active = si.redirect_page_html("x", active_entry, "LLM Pricing")
        self.assertIn('http-equiv="refresh"', active)
        self.assertIn("https://example.org/x?ref=REAL", active)


class SiteBuildTests(unittest.TestCase):
    def test_sites_have_required_files(self):
        for slug in ["llm-pricing", "free-tiers", "gpu-rates"]:
            for fname in ["index.html", "data.json", "llms.txt", "index.md"]:
                path = ROOT / "sites" / slug / fname
                self.assertTrue(path.exists(), f"missing {path}")
                self.assertGreater(path.stat().st_size, 500)

    def test_interlinks_present(self):
        for slug in ["llm-pricing", "free-tiers", "gpu-rates"]:
            html_text = (ROOT / "sites" / slug / "index.html").read_text(encoding="utf-8")
            for other in ["llm-pricing", "free-tiers", "gpu-rates"]:
                self.assertIn(f"/sites/{other}/index.html", html_text)
            data = load(f"sites/{slug}/data.json")
            self.assertEqual(len(data["network"]), 2)
            other_slugs = {n["slug"] for n in data["network"]}
            self.assertNotIn(slug, other_slugs)
            self.assertEqual(other_slugs | {slug}, {"llm-pricing", "free-tiers", "gpu-rates"})
            self.assertEqual({s["provider"] for s in data["sponsors"]["active_slots"]}, {"railway", "novita", "runpod"})
            for s in data["sponsors"]["active_slots"]:
                self.assertEqual(s["url"], f"/go/{s['provider']}")
                self.assertEqual(s["affiliate_id_status"], "configured")
                self.assertTrue(s["active"])
            self.assertGreater(len(data["sponsors"]["configured_slots"]), 0)

    def test_gpu_site_has_live_verified_rates(self):
        doc = load("data/gpu_rates.json")
        data = load("sites/gpu-rates/data.json")
        rates = data["rates"]
        self.assertEqual(doc["status"]["collection_status"], "live")
        self.assertEqual(data["status"]["collection_status"], "live")
        self.assertGreater(len(rates), 0)
        self.assertEqual(data["status"]["rates_collected"], len(rates))
        self.assertEqual(len(doc["rates"]), len(rates))
        self.assertGreaterEqual(data["status"]["providers_collected"], 3)
        self.assertTrue(any(s["status"] == "verified" for s in data["sources"]))
        self.assertIsInstance(data["unavailable"], list)
        unavailable_providers = {u["provider"] for u in data["unavailable"]}
        for row in rates:
            self.assertEqual(row["status"], "verified")
            self.assertIsNotNone(row["price_per_gpu_hour_usd"])
            self.assertGreater(row["price_per_gpu_hour_usd"], 0)
            self.assertTrue(str(row["source_url"]).startswith("http"))
            self.assertTrue(row["fetched_at"])
            self.assertTrue(row["collected_at"])
            self.assertNotIn(row["provider"], unavailable_providers)
        for field in ["provider", "gpu_model", "billing", "price_per_gpu_hour_usd", "source_url", "fetched_at", "status"]:
            self.assertIn(field, rates[0])
        # Every rate maps to a verified source endpoint
        verified_urls = {s.get("source_url") for s in data["sources"] if s.get("status") == "verified"}
        verified_apis = {s.get("api_url") for s in data["sources"] if s.get("status") == "verified"}
        self.assertLessEqual({r["source_url"] for r in rates}, verified_urls | verified_apis)

    def test_gpu_site_html_is_live_with_search_sort(self):
        data = load("sites/gpu-rates/data.json")
        html_text = (ROOT / "sites" / "gpu-rates" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("PLACEHOLDER — NOT COLLECTED", html_text.upper())
        self.assertNotIn("No GPU rates have been collected yet", html_text)
        self.assertIn("LIVE DATA", html_text)
        collected_display = data["collected_at"].replace("T", " ").replace("Z", " UTC")
        self.assertIn(collected_display, html_text)
        self.assertEqual(html_text.count("<tr data-search="), len(data["rates"]))
        for needle in ["id=\"q\"", "id=\"provider\"", "id=\"variant\"", "id=\"group\"", "$/GPU-hr", "$/instance-hr", "sortbtn", "data-col=\"5\""]:
            self.assertIn(needle, html_text)
        for s in data["sources"]:
            self.assertIn(s["source_url"], html_text)
        md = (ROOT / "sites" / "gpu-rates" / "index.md").read_text(encoding="utf-8")
        self.assertIn("STATUS: LIVE DATA", md)
        llms = (ROOT / "sites" / "gpu-rates" / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("STATUS: LIVE DATA", llms)
        self.assertNotIn("NOT_COLLECTED", llms)

    def test_redirect_files_active_affiliates_and_inactive_placeholders(self):
        placeholder_providers = ["openrouter", "together", "fireworks", "lambda", "modal"]
        active_targets = {
            "railway": "https://railway.com?referralCode=u9sSx4",
            "novita": "https://novita.ai/?ref=zji5mmm&utm_source=affiliate",
            "runpod": "https://runpod.io?ref=xjm69t9q",
        }
        for slug in ["llm-pricing", "free-tiers", "gpu-rates"]:
            for provider in placeholder_providers:
                path = ROOT / "sites" / slug / "go" / provider / "index.html"
                self.assertTrue(path.exists())
                text = path.read_text(encoding="utf-8")
                self.assertIn("not enabled", text)
                self.assertNotIn("http-equiv=\"refresh\"", text)
            for provider, target in active_targets.items():
                path = ROOT / "sites" / slug / "go" / provider / "index.html"
                self.assertTrue(path.exists())
                text = path.read_text(encoding="utf-8")
                self.assertIn('http-equiv="refresh"', text)
                self.assertIn(target.split("&")[0], text)
                self.assertIn('rel="sponsored nofollow noopener"', text)
            red = load(f"sites/{slug}/go/redirects.json")
            for provider, state in red["redirects"].items():
                if provider in active_targets:
                    self.assertTrue(state["active"])
                    self.assertTrue(state["will_redirect"])
                    self.assertEqual(state["affiliate_id_status"], "configured")
                    self.assertEqual(state["target_url"], active_targets[provider])
                else:
                    self.assertFalse(state["will_redirect"])
                    self.assertEqual(state["affiliate_id_status"], "placeholder")
            _red = (ROOT / "sites" / slug / "_redirects").read_text(encoding="utf-8")
            active_lines = [ln for ln in _red.splitlines() if ln and not ln.startswith("#")]
            self.assertEqual(len(active_lines), 6)
            for provider, target in active_targets.items():
                for suffix in ["", "/"]:
                    rule = f"/go/{provider}{suffix} {target} 302"
                    self.assertIn(rule, active_lines)

    def test_llm_site_prices_match_data(self):
        models = {m["id"]: m for m in load("data/models.json")["models"]}
        html_text = (ROOT / "sites" / "llm-pricing" / "index.html").read_text(encoding="utf-8")
        self.assertIn("openai/gpt-6.3-astra", html_text)
        self.assertEqual(html_text.count("<tr data-search="), load("data/models.json")["stats"]["canonical_models"])
        self.assertIn("$8.00", html_text)  # GPT-6.3 Astra input
        self.assertIn("$40.00", html_text)
        self.assertEqual(models["openai/gpt-6.3-astra"]["pricing"]["input_per_1m"], 8.0)


class HubAndDeploymentTests(unittest.TestCase):
    def test_root_hub_links_all_sites_and_machine_files(self):
        hub = ROOT / "index.html"
        self.assertTrue(hub.exists())
        html_text = hub.read_text(encoding="utf-8")
        for slug in ["llm-pricing", "free-tiers", "gpu-rates"]:
            self.assertIn(f"sites/{slug}/index.html", html_text)
            self.assertIn(f"sites/{slug}/data.json", html_text)
        for rel in ["api/network.json", "api/schema.json", "mcp/tools.json", "mcp/server.py", "llms.txt"]:
            self.assertIn(rel, html_text)
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("https://champzzang77.github.io/ai-pricing-network/", llms)
        self.assertIn("Sponsored · Affiliate link", html_text)
        self.assertIn("sites/llm-pricing/go/railway/", html_text)
        self.assertIn("sites/llm-pricing/go/novita/", html_text)
        self.assertIn("sites/llm-pricing/go/runpod/", html_text)
        self.assertIn('rel="sponsored nofollow noopener"', html_text)
        self.assertIn("Active sponsored slots", llms)
        for slug in ["llm-pricing", "free-tiers", "gpu-rates"]:
            self.assertIn(f"/sites/{slug}/data.json", llms)
        self.assertTrue((ROOT / ".nojekyll").exists())

    def test_github_pages_urls_use_project_subpath(self):
        cfg = load("config/sites.json")
        self.assertEqual(cfg["site_base_url"], "https://champzzang77.github.io/ai-pricing-network")
        for slug in ["llm-pricing", "free-tiers", "gpu-rates"]:
            self.assertEqual(
                cfg["sites"][slug]["public_url"],
                f"https://champzzang77.github.io/ai-pricing-network/sites/{slug}/",
            )
            data = load(f"sites/{slug}/data.json")
            self.assertEqual(data["canonical_url"], cfg["sites"][slug]["public_url"])
        net = load("api/network.json")
        self.assertEqual(
            net["api"]["json_schema"],
            "https://champzzang77.github.io/ai-pricing-network/api/schema.json",
        )
        self.assertEqual(
            net["sites"]["llm-pricing"]["url"],
            "https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/index.html",
        )

    def test_workflow_and_bundle_script(self):
        wf = (ROOT / ".github/workflows/update-and-deploy.yml").read_text(encoding="utf-8")
        self.assertIn("cron: '0 */6 * * *'", wf)
        self.assertIn("workflow_dispatch", wf)
        self.assertIn("actions/deploy-pages", wf)
        self.assertTrue((ROOT / "scripts/build_pages_bundle.py").exists())


class GpuCollectorTests(unittest.TestCase):
    def test_network_and_hub_reflect_live_gpu_stats(self):
        rates = load("sites/gpu-rates/data.json")["rates"]
        net = load("api/network.json")
        gpu_stats = net["sites"]["gpu-rates"]["stats"]
        self.assertEqual(gpu_stats["collection_status"], "live")
        self.assertEqual(gpu_stats["rates_collected"], len(rates))
        self.assertEqual(gpu_stats["providers_collected"], len({r["provider"] for r in rates}))
        self.assertIn("gpu_rates", net["api"]["data_files"])
        hub = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("PLACEHOLDER — NOT COLLECTED", hub.upper())
        self.assertIn("verified rates", hub)
        root_llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("GPU cloud rates: LIVE DATA", root_llms)
        self.assertNotIn("NOT COLLECTED", root_llms)

    def test_fetch_openrouter_does_not_overwrite_gpu_rates(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            shutil.copytree(ROOT / "config", tmp / "config")
            (tmp / "data" / "raw").mkdir(parents=True)
            shutil.copy2(ROOT / "data" / "gpu_rates.json", tmp / "data" / "gpu_rates.json")
            shutil.copy2(ROOT / "data" / "raw" / "openrouter_models.json", tmp / "data" / "raw" / "openrouter_models.json")
            before = (tmp / "data" / "gpu_rates.json").read_bytes()
            rc = fo.main([
                "--project-root", str(tmp),
                "--raw-file", str(tmp / "data" / "raw" / "openrouter_models.json"),
                "--no-build", "--skip-endpoints",
            ])
            self.assertEqual(rc, 0)
            self.assertEqual((tmp / "data" / "gpu_rates.json").read_bytes(), before)
            self.assertTrue((tmp / "data" / "models.json").exists())

    def test_bundle_validation_accepts_live_gpu_data(self):
        import build_pages_bundle as bpb
        res = bpb.check_gpu_rates(ROOT)
        self.assertTrue(res["ok"], res["errors"])
        self.assertGreater(res["rates_collected"], 0)

    def test_affiliate_links_unchanged_in_gpu_data(self):
        data = load("sites/gpu-rates/data.json")
        active = {s["provider"] for s in data["sponsors"]["active_slots"]}
        self.assertEqual(active, {"railway", "novita", "runpod"})
        cfg = load("config/sponsors.json")
        for slot in cfg["slots"]:
            if not slot["active"]:
                self.assertIn("REPLACE_WITH", slot["affiliate_id"])
        for prov in ["openrouter", "together", "fireworks", "lambda", "modal"]:
            self.assertNotIn(prov, active)
            red = load("sites/gpu-rates/go/redirects.json")["redirects"][prov]
            self.assertFalse(red["active"])
            self.assertFalse(red["will_redirect"])
            self.assertEqual(red["affiliate_id_status"], "placeholder")


class McpServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = mcp_server.Store(ROOT)
        cls.models = {m["id"]: m for m in load("data/models.json")["models"]}

    def _call(self, tool, args):
        env = mcp_server.call_tool(self.store, tool, args)
        self.assertFalse(env["isError"], env["content"][0]["text"][:500])
        return env["structuredContent"]

    def test_initialize_and_tools_list(self):
        r = mcp_server.handle_message(
            self.store,
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        )
        self.assertEqual(r["result"]["protocolVersion"], "2025-06-18")
        r2 = mcp_server.handle_message(self.store, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in r2["result"]["tools"]]
        self.assertEqual(names, ["get_model_price", "list_free_tiers", "compare_providers"])
        # notifications get no response
        self.assertIsNone(mcp_server.handle_message(self.store, {"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_get_model_price_exact(self):
        r = self._call("get_model_price", {"model": "openai/gpt-6.3-astra"})
        self.assertTrue(r["matched"])
        self.assertEqual(r["match_type"], "exact")
        m = self.models["openai/gpt-6.3-astra"]
        self.assertEqual(r["model"]["pricing"]["input_per_1m"], m["pricing"]["input_per_1m"])
        self.assertEqual(r["model"]["pricing"]["output_per_1m"], m["pricing"]["output_per_1m"])
        self.assertEqual(r["sponsors"]["slots"], [])
        self.assertTrue(r["sponsors"]["disclosure"])
        self.assertIn("provider_endpoints", r)

    def test_get_model_price_search_and_not_found(self):
        r = self._call("get_model_price", {"model": "claude sonnet"})
        self.assertTrue(r["matched"])
        self.assertEqual(r["match_type"], "search")
        self.assertTrue(r["matches"])
        r2 = self._call("get_model_price", {"model": "zzzz-not-a-model"})
        self.assertFalse(r2["matched"])
        self.assertEqual(r2["error"]["code"], "model_not_found")

    def test_list_free_tiers(self):
        r = self._call("list_free_tiers", {"limit": 100})
        self.assertEqual(r["total_matching"], load("data/free_tiers.json")["stats"]["free_canonical_models"])
        self.assertTrue(all(t["pricing"]["input_per_1m"] == 0 for t in r["free_tiers"]))
        self.assertEqual(r["rate_limit_policy"]["tiers"][0]["requests_per_minute"], 20)
        r2 = self._call("list_free_tiers", {"provider": "google"})
        self.assertTrue(all("google" in t["id"] for t in r2["free_tiers"]))
        r3 = self._call("list_free_tiers", {"min_context": 1_000_000})
        self.assertTrue(all(t["context_length"] >= 1_000_000 for t in r3["free_tiers"]))

    def test_compare_providers_cached(self):
        r = self._call("compare_providers", {"model": "deepseek/deepseek-v4.1-flash"})
        self.assertTrue(r["found"])
        self.assertTrue(r["providers_available"])
        self.assertEqual(r["data_origin"], "cache")
        self.assertEqual(r["endpoint_count"], len(r["providers"]))
        inputs = [p["input_per_1m"] for p in r["providers"]]
        self.assertEqual(inputs, sorted(inputs))
        self.assertEqual(r["sponsors"]["slots"], [])

    def test_unknown_tool_is_error(self):
        env = mcp_server.call_tool(self.store, "does_not_exist", {})
        self.assertTrue(env["isError"])

    def test_example_responses_marked(self):
        ex = load("mcp/example_responses.json")
        self.assertIn("1_get_model_price_response", ex)
        self.assertEqual(ex["1_get_model_price_response"]["sponsors"]["slots"], [])
        example_sponsored = ex["2_get_model_price_with_active_placeholder_sponsor_EXAMPLE"]
        self.assertEqual(example_sponsored["sponsors"]["slots"][0]["url"], "/go/openrouter")
        self.assertIn("EXAMPLE", example_sponsored["_example_note"].upper())


class SeoAndDiscoveryTests(unittest.TestCase):
    BASE = "https://champzzang77.github.io/ai-pricing-network"
    SITE_SLUGS = ["llm-pricing", "free-tiers", "gpu-rates"]

    @classmethod
    def setUpClass(cls):
        import build_sites as bs
        cls.bs = bs
        cls.sites_cfg = load("config/sites.json")
        cls.models_doc = load("data/models.json")
        cls.free_doc = load("data/free_tiers.json")
        cls.gpu_doc = load("data/gpu_rates.json")

    @staticmethod
    def _meta(html_text: str) -> dict:
        out = {}
        for attrs in re.findall(r"<meta\s+([^>]+)>", html_text):
            content = re.search(r'content="([^"]*)"', attrs)
            if not content:
                continue
            name = re.search(r'name="([^"]+)"', attrs)
            prop = re.search(r'property="([^"]+)"', attrs)
            if name:
                out[("name", name.group(1))] = html.unescape(content.group(1))
            if prop:
                out[("property", prop.group(1))] = html.unescape(content.group(1))
        return out

    def _json_ld(self, path: Path) -> list:
        text = path.read_text(encoding="utf-8")
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        self.assertTrue(blocks, f"no JSON-LD in {path}")
        return [json.loads(b) for b in blocks]

    def test_robots_txt_allows_all_and_ai_crawlers(self):
        path = ROOT / "robots.txt"
        self.assertTrue(path.exists())
        text = path.read_text(encoding="utf-8")
        self.assertIn("User-agent: *\nAllow: /", text)
        self.assertIn(f"Sitemap: {self.BASE}/sitemap.xml", text)
        for ua in ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "PerplexityBot", "Google-Extended", "Applebot-Extended", "CCBot"]:
            self.assertIn(f"User-agent: {ua}\nAllow: /", text)

    def test_robots_and_sitemap_match_generator(self):
        gen = self.bs.generate_crawler_files(ROOT)
        self.assertEqual((ROOT / "robots.txt").read_text(encoding="utf-8"), gen["robots.txt"])
        self.assertEqual((ROOT / "sitemap.xml").read_text(encoding="utf-8"), gen["sitemap.xml"])

    def test_sitemap_xml_absolute_urls_and_utc_lastmod(self):
        path = ROOT / "sitemap.xml"
        self.assertTrue(path.exists())
        tree = ET.fromstring(path.read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = tree.findall("sm:url", ns)
        self.assertGreaterEqual(len(urls), 16)
        locs, lastmods = [], []
        for u in urls:
            loc = (u.findtext("sm:loc", namespaces=ns) or "").strip()
            lastmod = (u.findtext("sm:lastmod", namespaces=ns) or "").strip()
            self.assertTrue(loc.startswith(self.BASE + "/"), loc)
            self.assertRegex(lastmod, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
            locs.append(loc)
            lastmods.append(lastmod)
        for req in [
            self.BASE + "/",
            self.BASE + "/llms.txt",
            self.BASE + "/api/network.json",
            self.BASE + "/api/schema.json",
        ]:
            self.assertIn(req, locs)
        for slug in self.SITE_SLUGS:
            s = f"{self.BASE}/sites/{slug}/"
            for suffix in ["", "index.html", "index.md", "llms.txt", "data.json", "data.csv"]:
                self.assertIn(s + suffix, locs, f"missing sitemap URL {s + suffix}")
        self.assertEqual(len(locs), len(set(locs)))
        lm = dict(zip(locs, lastmods))
        self.assertEqual(lm[f"{self.BASE}/sites/llm-pricing/"], self.models_doc["generated_at"])
        self.assertEqual(lm[f"{self.BASE}/sites/free-tiers/"], self.free_doc["generated_at"])
        self.assertEqual(lm[f"{self.BASE}/sites/gpu-rates/"], self.gpu_doc["generated_at"])

    def test_canonical_open_graph_and_twitter_cards(self):
        pages = {"hub": (ROOT / "index.html", self.BASE + "/")}
        for slug in self.SITE_SLUGS:
            pages[slug] = (ROOT / "sites" / slug / "index.html", f"{self.BASE}/sites/{slug}/")
        descriptions = []
        for name, (path, expected_canonical) in pages.items():
            html_text = path.read_text(encoding="utf-8")
            meta = self._meta(html_text)
            canon = re.search(r'<link rel="canonical" href="([^"]+)">', html_text)
            self.assertIsNotNone(canon, name)
            self.assertEqual(canon.group(1), expected_canonical, name)
            desc = meta.get(("name", "description"), "")
            self.assertGreater(len(desc), 60, name)
            descriptions.append(desc)
            self.assertEqual(meta.get(("property", "og:url")), expected_canonical, name)
            self.assertEqual(meta.get(("property", "og:type")), "website", name)
            for key in [("property", "og:title"), ("property", "og:description"), ("property", "og:site_name")]:
                self.assertTrue(meta.get(key), f"{name} missing {key}")
            self.assertEqual(meta.get(("name", "twitter:card")), "summary", name)
            self.assertTrue(meta.get(("name", "twitter:title")), name)
            self.assertTrue(meta.get(("name", "twitter:description")), name)
            self.assertEqual(html_text.split("</head>")[0].count('<meta name="description"'), 1, name)
        self.assertEqual(len(descriptions), len(set(descriptions)), "meta descriptions must be unique")
        # Descriptions are grounded in the actual data counts
        stats = self.models_doc["stats"]
        llm_desc = self._meta((ROOT / "sites/llm-pricing/index.html").read_text(encoding="utf-8"))[("name", "description")]
        self.assertIn(str(stats["canonical_models"]), llm_desc)
        self.assertIn(str(stats["providers"]), llm_desc)
        free_desc = self._meta((ROOT / "sites/free-tiers/index.html").read_text(encoding="utf-8"))[("name", "description")]
        self.assertIn(str(self.free_doc["stats"]["free_canonical_models"]), free_desc)
        gpu_desc = self._meta((ROOT / "sites/gpu-rates/index.html").read_text(encoding="utf-8"))[("name", "description")]
        self.assertIn(str(len(self.gpu_doc["rates"])), gpu_desc)
        hub_desc = self._meta((ROOT / "index.html").read_text(encoding="utf-8"))[("name", "description")]
        for needle in [str(stats["canonical_models"]), str(self.free_doc["stats"]["free_canonical_models"]), str(len(self.gpu_doc["rates"]))]:
            self.assertIn(needle, hub_desc)

    def test_json_ld_hub_website_organization_and_dataset_sites(self):
        hub_ld = self._json_ld(ROOT / "index.html")[0]
        graph = hub_ld.get("@graph") or []
        types = {g.get("@type") for g in graph}
        self.assertTrue({"WebSite", "Organization"} <= types, types)
        website = next(g for g in graph if g.get("@type") == "WebSite")
        organization = next(g for g in graph if g.get("@type") == "Organization")
        self.assertEqual(website["url"], self.BASE + "/")
        self.assertEqual(organization["url"], self.BASE + "/")
        self.assertIn("https://github.com/champzzang77/ai-pricing-network", organization.get("sameAs", []))

        expected_counts = {
            "llm-pricing": str(self.models_doc["stats"]["canonical_models"]),
            "free-tiers": str(self.free_doc["stats"]["free_canonical_models"]),
            "gpu-rates": str(len(self.gpu_doc["rates"])),
        }
        for slug in self.SITE_SLUGS:
            ld = self._json_ld(ROOT / "sites" / slug / "index.html")[0]
            self.assertEqual(ld["@type"], "Dataset", slug)
            self.assertEqual(ld["url"], f"{self.BASE}/sites/{slug}/")
            self.assertIn(expected_counts[slug], ld["description"], slug)
            self.assertTrue(str(ld.get("license", "")).startswith("http"), slug)
            self.assertIs(ld.get("isAccessibleForFree"), True, slug)
            dist = {d["encodingFormat"]: d["contentUrl"] for d in ld["distribution"]}
            self.assertEqual(dist["application/json"], f"{self.BASE}/sites/{slug}/data.json")
            self.assertEqual(dist["text/csv"], f"{self.BASE}/sites/{slug}/data.csv")
            self.assertTrue((ROOT / "sites" / slug / "data.csv").exists())

    def test_csv_exports_match_dataset_counts(self):
        expected = {
            "llm-pricing": len(self.models_doc["models"]),
            "free-tiers": len(self.free_doc["free_tiers"]),
            "gpu-rates": len(self.gpu_doc["rates"]),
        }
        for slug, n in expected.items():
            with (ROOT / "sites" / slug / "data.csv").open(encoding="utf-8", newline="") as f:
                rows = list(csv.reader(f))
            self.assertEqual(len(rows) - 1, n, slug)
            self.assertGreater(len(rows[0]), 5, slug)
            self.assertEqual(len(set(rows[0])), len(rows[0]), f"duplicate CSV header in {slug}")
            data = load(f"sites/{slug}/data.json")
            self.assertEqual(data["links"]["data_csv"], f"{self.BASE}/sites/{slug}/data.csv")
        with (ROOT / "sites/gpu-rates/data.csv").open(encoding="utf-8", newline="") as f:
            header = next(csv.reader(f))
        for col in ["provider", "gpu_model", "price_per_gpu_hour_usd", "source_url", "status"]:
            self.assertIn(col, header)

    def test_bundle_includes_robots_sitemap_and_passes_seo_checks(self):
        import tempfile
        import build_pages_bundle as bpb
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "_site"
            res = bpb.assemble(ROOT, out)
            self.assertEqual(res["missing"], [])
            self.assertTrue((out / "robots.txt").exists())
            self.assertTrue((out / "sitemap.xml").exists())
            self.assertTrue((out / "sites" / "llm-pricing" / "data.csv").exists())
            self.assertTrue(res["gpu_rates"]["ok"], res["gpu_rates"]["errors"])
            self.assertTrue(res["seo"]["ok"], res["seo"]["errors"])
            self.assertFalse(res["seo"]["analytics_enabled"])
            self.assertGreaterEqual(res["seo"]["sitemap_urls"], 16)
            # check_seo fails if an analytics script leaks while analytics is disabled
            hub = out / "index.html"
            hub.write_text(
                hub.read_text(encoding="utf-8")
                + '<script defer src="https://static.cloudflareinsights.com/beacon.min.js"></script>',
                encoding="utf-8",
            )
            bad = bpb.check_seo(out, load("config/analytics.json"))
            self.assertFalse(bad["ok"])
            self.assertTrue(any("analytics" in e for e in bad["errors"]))


class AnalyticsSlotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build_sites as bs
        cls.bs = bs
        cls.cfg = load("config/analytics.json")

    def test_config_is_disabled_cloudflare_placeholder_with_both_providers(self):
        self.assertIs(self.cfg["enabled"], False)
        self.assertEqual(self.cfg["provider"], "cloudflare_web_analytics")
        self.assertEqual(self.cfg["cloudflare_web_analytics"]["beacon_token"], "")
        self.assertEqual(self.cfg["goatcounter"]["site_code"], "")
        self.assertIn("beacon_token", self.cfg["cloudflare_web_analytics"])
        self.assertIn("site_code", self.cfg["goatcounter"])

    def test_disabled_config_injects_nothing(self):
        self.assertEqual(self.bs.analytics_script_html(self.cfg), "")
        self.assertEqual(self.bs.analytics_script_html({**self.cfg, "enabled": False}), "")
        self.assertEqual(self.bs.analytics_script_html(None), "")
        self.assertEqual(self.bs.analytics_script_html({}), "")

    def test_placeholder_or_malformed_credentials_are_ignored(self):
        for token in ["", "REPLACE_WITH_BEACON_TOKEN", "YOUR_TOKEN_HERE", "placeholder-token-123", "TODO_TOKEN", "abc def", "a", "<script>"]:
            cfg = {"enabled": True, "provider": "cloudflare_web_analytics", "cloudflare_web_analytics": {"beacon_token": token}}
            self.assertEqual(self.bs.analytics_script_html(cfg), "", token)
        for code in ["", "REPLACE_WITH_SITE_CODE", "UPPERBAD", "my code", "-bad", "a"]:
            cfg = {"enabled": True, "provider": "goatcounter", "goatcounter": {"site_code": code}}
            self.assertEqual(self.bs.analytics_script_html(cfg), "", code)
        self.assertEqual(self.bs.analytics_script_html({"enabled": True, "provider": "unknown", "cloudflare_web_analytics": {"beacon_token": "a1b2c3d4e5f60718"}}), "")

    def test_enabled_with_real_value_injects_expected_script(self):
        cf = {"enabled": True, "provider": "cloudflare_web_analytics", "cloudflare_web_analytics": {"beacon_token": "a1b2c3d4e5f60718293a4b5c6d7e8f90"}}
        tag = self.bs.analytics_script_html(cf)
        self.assertIn("https://static.cloudflareinsights.com/beacon.min.js", tag)
        self.assertIn('data-cf-beacon=\'{"token": "a1b2c3d4e5f60718293a4b5c6d7e8f90"}\'', tag)
        self.assertTrue(tag.startswith("<script") and tag.endswith("</script>"))
        gc = {"enabled": True, "provider": "goatcounter", "goatcounter": {"site_code": "aipricing"}}
        tag2 = self.bs.analytics_script_html(gc)
        self.assertIn('data-goatcounter="https://aipricing.goatcounter.com/count"', tag2)
        self.assertIn("https://gc.zgo.at/count.js", tag2)
        head = self.bs.render_head_seo(
            sites_cfg=load("config/sites.json"), canonical_url="https://example.org/", title="t", description="d", analytics_cfg=cf
        )
        self.assertIn("cloudflareinsights", head)

    def test_generated_pages_ship_no_analytics_script_while_disabled(self):
        targets = [ROOT / "index.html"] + [ROOT / "sites" / s / "index.html" for s in ["llm-pricing", "free-tiers", "gpu-rates"]]
        for p in targets:
            text = p.read_text(encoding="utf-8")
            for needle in ["cloudflareinsights", "beacon.min.js", "goatcounter", "gc.zgo.at", "data-cf-beacon"]:
                self.assertNotIn(needle, text, f"{p} leaked {needle}")
        head = self.bs.render_head_seo(
            sites_cfg=load("config/sites.json"), canonical_url="https://example.org/", title="t", description="d", analytics_cfg=self.cfg
        )
        self.assertNotIn("<script", head)


if __name__ == "__main__":
    unittest.main(verbosity=2)
