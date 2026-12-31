"""Structural spec checks, not runtime or signature tests."""
import copy
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text())


SCHEMA = load("schemas/cryptographic-identity.schema.json")
VALIDATOR = Draft202012Validator(SCHEMA)
BASE = load("examples/tail-cryptographic.json")["identity"]["cryptographic"]


def identity_profile_valid(tail):
    identity = tail["identity"]
    return "cryptographic" not in identity or VALIDATOR.is_valid(identity["cryptographic"])


class IdentityProfileTests(unittest.TestCase):
    def test_schema_is_valid(self):
        Draft202012Validator.check_schema(SCHEMA)

    def test_minimal_has_no_requirement(self):
        t = load("examples/tail-minimal.json")
        self.assertNotIn("cryptographic", t["identity"])
        self.assertTrue(identity_profile_valid(t))

    def test_all_tail_examples(self):
        for file in sorted((ROOT / "examples").glob("tail-*.json")):
            with self.subTest(file=file.name):
                t = load(file)
                self.assertEqual(t["tail_version"], "0.2")
                self.assertTrue(identity_profile_valid(t))

    def test_pack_version(self):
        self.assertEqual(load("examples/tailpack-full.json")["tailpack_version"], "0.2")

    def test_exact_user_profile(self):
        self.assertTrue(VALIDATOR.is_valid(BASE))
        self.assertEqual(BASE["authentication"], ["nip-98"])

    def test_missing_required_fields(self):
        for field in SCHEMA["required"]:
            with self.subTest(field=field):
                value = copy.deepcopy(BASE)
                del value[field]
                self.assertFalse(VALIDATOR.is_valid(value))

    def test_disallowed_values(self):
        for field, value in {
            "scheme": "rsa",
            "signature": "ecdsa",
            "key_scope": "definition",
            "provisioning": "from-package",
            "authentication": ["unknown"],
            "private_key_export": True,
            "owner_authorization": "unknown",
        }.items():
            with self.subTest(field=field):
                self.assertFalse(VALIDATOR.is_valid(dict(BASE, **{field: value})))

    def test_no_key_material_or_unknown_properties(self):
        for field in ["private_key", "nsec", "public_key", "signer_ref", "owner_pubkey", "auth_tag", "unknown"]:
            with self.subTest(field=field):
                self.assertFalse(VALIDATOR.is_valid(dict(BASE, **{field: "placeholder"})))

    def test_protocol_combinations(self):
        for protocols in [[], ["nip-98"], ["nip-42"], ["nip-98", "nip-42"]]:
            with self.subTest(protocols=protocols):
                self.assertTrue(VALIDATOR.is_valid(dict(BASE, authentication=protocols)))
        self.assertFalse(VALIDATOR.is_valid(dict(BASE, authentication=["nip-98", "nip-98"])))

    def test_null_and_non_object_rejected(self):
        for value in [None, [], "secp256k1", True]:
            self.assertFalse(VALIDATOR.is_valid(value))


if __name__ == "__main__":
    unittest.main()
