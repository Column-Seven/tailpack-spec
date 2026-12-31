"""Offline tests for content-verified, multi-source resources."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from reference.validate import ROOT, load_json, validate_tail, validate_pack, check_schema, migrate_v03
from reference.resources import verify_file_bytes, validate_manifest
from reference.paseo_preview import project

EX=ROOT/"examples/v0.31"
TAIL=load_json(EX/"tail-resources.json")
PACK=load_json(EX/"tailpack-resources.json")
MANIFEST=load_json(EX/"fixtures/model-manifest.json")


class V031Tests(unittest.TestCase):
    def test_standalone_schemas(self):
        for n in ("tail-v0.31","tailpack-v0.31","resource-manifest"):
            d=load_json(ROOT/f"schemas/{n}.schema.json")
            Draft202012Validator.check_schema(d)
            if n!="resource-manifest":
                self.assertEqual(d["$defs"]["crypto"],load_json(ROOT/"schemas/cryptographic-identity.schema.json"))

    def test_examples(self):
        self.assertEqual(validate_tail(load_json(EX/"tail-minimal.json")),[])
        self.assertEqual(validate_tail(TAIL),[])
        self.assertEqual(validate_pack(PACK,EX),[])
        self.assertEqual(validate_manifest(MANIFEST),[])

    def test_v03_migration(self):
        for p in (ROOT/"examples/v0.3").glob("tail-*.json"):
            doc=load_json(p)
            d=migrate_v03(doc)
            self.assertEqual(validate_tail(d),[])
            self.assertEqual(dict(d,tail_version="0.3"),doc)
        embedded={"tailpack_version":"0.3","identity":{"id":"p","name":"p"},
                  "tails":[load_json(ROOT/"examples/v0.3/tail-minimal.json")],"distribution":{}}
        self.assertEqual(validate_pack(migrate_v03(embedded)),[])
        self.assertEqual(migrate_v03(embedded)["tails"][0]["tail_version"],"0.31")

    def test_old_schema_rejects_new_resources(self):
        d=dict(TAIL,tail_version="0.3")
        self.assertTrue(check_schema(d,"tail"))
        self.assertTrue(check_schema(dict(PACK,tailpack_version="0.3"),"tailpack"))
        self.assertTrue(validate_tail(dict(TAIL,tail_version="0.3.1")))

    def test_pack_members_match_version(self):
        d=copy.deepcopy(PACK)
        d["tails"]=[load_json(ROOT/"examples/v0.3/tail-minimal.json")]
        self.assertTrue(validate_pack(d))

    def test_duplicate_resource_ids(self):
        d=copy.deepcopy(TAIL);d["resources"].append(copy.deepcopy(d["resources"][0]))
        self.assertTrue(validate_tail(d))
        d=copy.deepcopy(PACK);d["resources"].append(copy.deepcopy(d["resources"][0]))
        self.assertTrue(validate_pack(d,EX))

    def test_required_resource_fields(self):
        for key in ("id","kind","artifact_type","format","sha256","size_bytes","license","sources"):
            with self.subTest(key=key):
                d=copy.deepcopy(TAIL); del d["resources"][0][key]
                self.assertTrue(validate_tail(d))

    def test_pin_size_and_kind(self):
        for key,val in (("sha256","latest"),("sha256","A"*64),("sha256","a"*64+"\n"),
                        ("size_bytes",-1),("size_bytes",1.5),("size_bytes",9007199254740992),
                        ("kind","anything"),("artifact_type","archive"),("sources",[])):
            with self.subTest(key=key,val=val):
                d=copy.deepcopy(TAIL);d["resources"][0][key]=val
                self.assertTrue(validate_tail(d))

    def test_all_transport_types(self):
        d=copy.deepcopy(TAIL)
        d["resources"][0]["sources"]=[
            {"type":"https","uri":"https://example.invalid/file"},
            {"type":"ipfs","uri":"ipfs://bafyexampleplaceholder/file"},
            {"type":"arweave","uri":"ar://example-transaction"},
            {"type":"bsv","uri":"bsv://"+"0"*64+"/0"},
            {"type":"s3","uri":"s3://example-bucket/file"},
            {"type":"gcs","uri":"gs://example-bucket/file"},
            {"type":"video_shards","uri":"https://example.invalid/recover.json"}]
        self.assertEqual(validate_tail(d),[])

    def test_no_unapproved_scheme_or_embedded_credentials(self):
        for kind,uri in (
                ("https","http://example.invalid/a"),("https","file:///etc/passwd"),
                ("https","https://me:pass@example.invalid/a"),("https","https://example.invalid/file?sig=abc"),
                ("https","https://example.invalid/file?"),("https","https://example.invalid/file#"),
                ("https","https://example.invalid:abc/file"),("https","https://example.invalid/%0a"),
                ("https","https://me%40example.invalid/file"),("s3","https://example.invalid/file"),
                ("video_shards","javascript:alert(1)"),("x-unknown","custom://file")):
            with self.subTest(kind=kind,uri=uri):
                d=copy.deepcopy(TAIL);d["resources"][0]["sources"]=[{"type":kind,"uri":uri}]
                self.assertTrue(validate_tail(d))

    def test_duplicate_source(self):
        d=copy.deepcopy(TAIL);d["resources"][0]["sources"].append(d["resources"][0]["sources"][0])
        self.assertTrue(validate_tail(d))

    def test_model_bindings_resolve(self):
        d=copy.deepcopy(TAIL);d["environment"]["preferred_models"][0]["resource_refs"][0]["id"]="missing"
        self.assertTrue(validate_tail(d))
        d=load_json(EX/"tail-shared-model.json")
        self.assertTrue(validate_tail(d))
        self.assertEqual(validate_tail(d,pack_resources=PACK["resources"]),[])
        self.assertTrue(validate_tail(d,pack_resources=[]))

    def test_profile_binding_checks(self):
        d=copy.deepcopy(TAIL)
        d["environment"]["execution_profiles"]["compile"]["preferred_models"]=[{
            "provider":"example-provider","model":"demo-model",
            "resource_refs":[{"scope":"tail","id":"missing"}]}]
        self.assertTrue(validate_tail(d))
        d["environment"]["execution_profiles"]["compile"]["preferred_models"][0]["resource_refs"][0]["id"]="tokenizer"
        self.assertEqual(validate_tail(d),[])

    def test_pack_and_tail_ids_are_independent(self):
        d=copy.deepcopy(TAIL)
        self.assertEqual(validate_tail(d,pack_resources=PACK["resources"]),[])

    def test_manifest_paths(self):
        for path in ("../x","a/../x","/x","a//b","./x","C:/x","a\\b","NUL.txt","foo.","x\u0000y"):
            with self.subTest(path=path):
                d=copy.deepcopy(MANIFEST);d["files"][0]["path"]=path
                self.assertTrue(validate_manifest(d))

    def test_manifest_collisions(self):
        for path1,path2 in (("model","MODEL"),("café","cafe\u0301"),("model","model/file"),("x","x")):
            d=copy.deepcopy(MANIFEST);d["files"][0]["path"]=path1;d["files"][1]["path"]=path2
            self.assertTrue(validate_manifest(d))

    def test_manifest_and_members_exact_bytes(self):
        r=TAIL["resources"][0]
        self.assertTrue(verify_file_bytes(EX/"fixtures/model-manifest.json",r["sha256"],r["size_bytes"]))
        for member in MANIFEST["files"]:
            self.assertTrue(verify_file_bytes(EX/"fixtures"/member["path"],member["sha256"],member["size_bytes"]))
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"manifest.json"
            p.write_text(json.dumps(MANIFEST))
            self.assertFalse(verify_file_bytes(p,r["sha256"],r["size_bytes"]))

    def test_recovered_content_mismatch(self):
        r=TAIL["resources"][1]
        self.assertFalse(verify_file_bytes(EX/"fixtures/tokenizer.json","0"*64,r["size_bytes"]))
        self.assertFalse(verify_file_bytes(EX/"fixtures/tokenizer.json",r["sha256"],r["size_bytes"]-1))
        self.assertFalse(verify_file_bytes(EX/"fixtures/tokenizer.json",r["sha256"],r["size_bytes"]+1))
        with self.assertRaises(ValueError):
            verify_file_bytes(EX/"fixtures/tokenizer.json","not-a-digest",r["size_bytes"])

    def test_required_resource_blocks_offline_projection(self):
        binding={"provider_selection":"example-provider/demo-model",
                 "model_preference":TAIL["environment"]["preferred_models"][0],
                 "thinking_ids":{"low":"example-low","high":"example-high"}}
        result=project(TAIL,binding)
        self.assertFalse(result["activation_ready"])
        self.assertIsNone(result["request_preview"])
        self.assertTrue(any(isinstance(x,dict) and x["code"]=="ERR_REQUIRED_RESOURCE_UNRESOLVED" for x in result["errors"]))
        d=copy.deepcopy(TAIL);d["resources"][0]["required"]=False
        # Selected model refs themselves are mandatory.
        self.assertIsNone(project(d,binding)["request_preview"])
        d["environment"]["preferred_models"][0].pop("resource_refs")
        b=copy.deepcopy(binding);b["model_preference"]=d["environment"]["preferred_models"][0]
        result=project(d,b)
        self.assertIsNotNone(result["request_preview"])
        self.assertTrue(any(x["code"]=="WARN_RESOURCE_RESOLUTION_UNSUPPORTED" for x in result["warnings"]))
        self.assertFalse(result["activation_ready"])


if __name__=="__main__":
    unittest.main()
