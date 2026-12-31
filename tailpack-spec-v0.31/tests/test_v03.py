"""Offline checks for the v0.3 draft; no external calls."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from reference.validate import ROOT, load_json, check_schema, validate_tail, validate_pack, migrate_v02
from reference.paseo_preview import project

EX = ROOT / "examples/v0.3"
MIN = load_json(EX / "tail-minimal.json")
FULL = load_json(EX / "tail-full.json")
COMPILER = load_json(EX / "tail-compiler.json")
PACK = load_json(EX / "tailpack-full.json")
BINDING = {"provider_selection":"example-provider/example-model",
           "model_preference":{"provider":"ollama","model":"qwen4:35b-a3b-nvfp4"},
           "thinking_ids":{"low":"example-low","high":"example-high"},
           "mode_id":"example-mode"}

class V03Tests(unittest.TestCase):
    def test_schema_metaschema(self):
        for name in ("tail", "tailpack"):
            schema = load_json(ROOT / f"schemas/{name}.schema.json")
            Draft202012Validator.check_schema(schema)
            self.assertEqual(schema["$defs"]["crypto"],load_json(ROOT/"schemas/cryptographic-identity.schema.json"))

    def test_all_v03_examples(self):
        for f in EX.glob("tail-*.json"):
            with self.subTest(file=f.name):
                self.assertEqual(validate_tail(load_json(f)), [])
        self.assertEqual(validate_pack(PACK, EX), [])

    def test_baseline_migration(self):
        for f in (ROOT/"examples").glob("tail-*.json"):
            original = load_json(f)
            migrated = migrate_v02(original)
            self.assertEqual(validate_tail(migrated), [])
            self.assertEqual(original["tail_version"], "0.2")
            self.assertEqual(dict(migrated,tail_version="0.2"),original)
        old = load_json(ROOT/"examples/tailpack-full.json")
        new = migrate_v02(old)
        self.assertEqual(check_schema(new,"tailpack"),[])
        self.assertEqual(dict(new,tailpack_version="0.2"),old)
        # The historical manifest's referenced files were never supplied.
        self.assertTrue(validate_pack(new,ROOT/"examples"))

    def test_embedded_migration(self):
        old = {"tailpack_version":"0.2","identity":{"id":"p","name":"P"},"tails":[dict(MIN,tail_version="0.2")],"distribution":{}}
        new = migrate_v02(old)
        self.assertEqual(new["tails"][0]["tail_version"],"0.3")
        self.assertEqual(validate_pack(new),[])

    def test_invalid_core(self):
        for key in ("identity","persona","capabilities","distribution"):
            d = copy.deepcopy(MIN); del d[key]
            self.assertTrue(validate_tail(d))
        self.assertTrue(validate_tail(dict(MIN,tail_version="0.2")))
        self.assertTrue(validate_tail(dict(MIN,persona={})))

    def test_unknown_default(self):
        d=copy.deepcopy(COMPILER)
        d["environment"]["default_execution_profile"]="missing"
        self.assertTrue(validate_tail(d))

    def test_explicit_required_control(self):
        d=copy.deepcopy(COMPILER)
        d["environment"]["execution_profiles"]["compile"]["required"]=["max_output_tokens"]
        self.assertTrue(validate_tail(d))

    def test_profile_bad_values(self):
        for k,v in (("temperature",3),("reasoning_effort","maximum"),("timeout_ms",0),("max_output_tokens",-1)):
            d=copy.deepcopy(COMPILER)
            d["environment"]["execution_profiles"]["compile"][k]=v
            self.assertTrue(validate_tail(d))

    def test_skill_pinning_and_safe_paths(self):
        for k,v in (("uri","http://example.com/skill"),("uri","https://user:password@example.com/s"),("uri","https://example.com/s?token=x"),("sha256","latest")):
            d=copy.deepcopy(FULL)
            d["capabilities"]["skills"][-1]["source"][k]=v
            self.assertTrue(validate_tail(d))
        for p in ("../SKILL.md","/SKILL.md","a/../SKILL.md","a//SKILL.md","C:/SKILL.md","a\\SKILL.md"):
            d=copy.deepcopy(FULL);d["capabilities"]["skills"][-1]["entrypoint"]=p
            self.assertTrue(validate_tail(d))

    def test_memory_scopes(self):
        d=copy.deepcopy(FULL)
        d["memory"]["references"][1]["scope"]="catalog"
        self.assertTrue(validate_tail(d))
        d=copy.deepcopy(FULL); del d["memory"]["references"][0]["revision"]
        self.assertTrue(validate_tail(d))
        d=copy.deepcopy(FULL);d["memory"]["references"][0]["ref"]="https://example.com/foo"
        self.assertTrue(validate_tail(d))

    def test_no_duplicate_refs(self):
        d=copy.deepcopy(FULL); d["memory"]["references"].append(copy.deepcopy(d["memory"]["references"][0]))
        self.assertTrue(validate_tail(d))
        d=copy.deepcopy(FULL);d["capabilities"]["skills"].append(copy.deepcopy(d["capabilities"]["skills"][-1]))
        self.assertTrue(validate_tail(d))

    def test_memory_permission_interlock(self):
        d=copy.deepcopy(FULL)
        d["capabilities"]["permissions"]["memory_read"]=False
        d["memory"]["references"][0]["required"]=True
        self.assertTrue(validate_tail(d))

    def test_required_tool_interlock(self):
        d=copy.deepcopy(MIN)
        d["integrations"]={"tools":[{"id":"x","required":True}]}
        self.assertTrue(validate_tail(d))

    def test_public_pack_private_refs(self):
        d=copy.deepcopy(PACK); d["tails"]=[FULL]; d["distribution"]["public"]=True
        self.assertTrue(validate_pack(d))
        tail=copy.deepcopy(FULL);tail["memory"]["references"]=tail["memory"]["references"][:1]
        d["tails"]=[tail];self.assertEqual(validate_pack(d),[])

    def test_pack_reference_integrity(self):
        self.assertTrue(validate_pack(PACK))
        for r in ("../tail.json","missing.json"):
            d=copy.deepcopy(PACK); d["tails"]=[{"ref":r}]
            self.assertTrue(validate_pack(d,EX))
        d=copy.deepcopy(PACK); d["tails"]=[MIN,copy.deepcopy(MIN)]
        self.assertTrue(validate_pack(d))
        d=copy.deepcopy(PACK); d["tails"]=[{"ref":"tail-minimal.json"}]*2
        self.assertTrue(validate_pack(d,EX))

    def test_symlink_escape_and_duplicate_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/"escape.json").symlink_to(EX/"tail-minimal.json")
            d=copy.deepcopy(PACK);d["tails"]=[{"ref":"escape.json"}]
            self.assertTrue(validate_pack(d,root))
            f=root/"duplicate.json";f.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):load_json(f)

    def test_projection_profile_selection(self):
        a=project(COMPILER,BINDING)
        b=project(COMPILER,BINDING,"judgment")
        for result in (a,b):
            self.assertEqual(result["errors"],[])
            self.assertFalse(result["activation_ready"])
            config=result["request_preview"]["config"]
            self.assertEqual(config["provider"],BINDING["provider_selection"])
            self.assertNotIn("model",config)
            self.assertEqual(config["toolPolicy"]["preapproved"],[])
            self.assertEqual(config["toolPolicy"]["unmatched"],"deny")
            self.assertNotIn("mcpServers",config)
            self.assertEqual(result["request_preview"]["outputSchema"],COMPILER["outputs"]["output_schema"])
        self.assertEqual(a["request_preview"]["config"]["thinkingOptionId"],"example-low")
        self.assertEqual(b["request_preview"]["config"]["thinkingOptionId"],"example-high")

    def test_projection_required_unmapped(self):
        bad=dict(BINDING,thinking_ids={})
        result=project(COMPILER,bad)
        self.assertIsNone(result["request_preview"])
        self.assertTrue(result["errors"])
        d=copy.deepcopy(COMPILER); p=d["environment"]["execution_profiles"]["compile"]
        p["timeout_ms"]=1000;p["required"].append("timeout_ms")
        self.assertIsNone(project(d,BINDING)["request_preview"])

    def test_projection_crypto_not_downgraded(self):
        d=load_json(EX/"tail-cryptographic.json")
        result=project(d,BINDING)
        self.assertIsNone(result["request_preview"])
        self.assertTrue(any(isinstance(e,dict) and e["code"]=="ERR_IDENTITY_UNSUPPORTED" for e in result["errors"]))

if __name__ == "__main__":
    unittest.main()
