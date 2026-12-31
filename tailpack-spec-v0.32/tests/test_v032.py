"""Offline behavioral metadata tests; synthetic benchmark fixtures are not research."""
import copy
import unittest
from jsonschema import Draft202012Validator
from reference.validate import ROOT, load_json, validate_tail, validate_pack, validate_behavior, migrate_v031
from reference.paseo_preview import project
from reference.resources import validate_manifest

EX = ROOT / 'examples/v0.32'
COLLECTION = load_json(EX / 'tail-behavioral-profile.json')
PROFILE = COLLECTION['behavioral_profile']
TAIL = load_json(EX / 'tail-behavior-opus.json')
def profile(): return copy.deepcopy(TAIL['behavioral_profile'])
def assessment(p): return p['assessments'][0]
def controlled_fixture():
    """Artificial validator exercise. Not a real benchmark or endorsement."""
    p = profile()
    p['assessment_protocols'].append({
        'id':'synthetic-test','version':'1.0','method':'benchmark','description':'Synthetic validator fixture',
        'procedure':'Synthetic conditions for validation only','provenance':'Unit test; not actual evidence',
        'task_set_sha256':'1'*64,'acceptance_set_sha256':'2'*64})
    a = assessment(p)
    a.update(protocol_id='synthetic-test', protocol_version='1.0', declared_behavior=[])
    a['subject'].update(identity_status='host_verified', context_isolation='verified_independent',
                        revision='test-revision', provider='synthetic')
    a['subject']['runtime']['harness_version']='test-harness'
    a['observed_behavior']=[{
        'id':'synthetic-metric','trait':'feedback','metric':'hidden-pass-rate','intervention':'synthetic structured feedback',
        'control':'synthetic generic feedback','value':0.7,'control_value':0.6,'unit':'fraction',
        'task_count':10,'runs_per_condition':5,'budget':{'total_tokens':10000},
        'total_cost_includes_coordinator':True,'outcome':'supported',
        'interpretation':'Synthetic unit test, not empirical evidence','evidence_sha256':'3'*64,
        'confidence':'unknown','uncertainty':'Fixture only'}]
    a['management_recommendations']=[{'id':'synthetic-rec','trait':'feedback','status':'validated','strategy':'feedback',
        'recommendation':'Synthetic structural test only','evidence_refs':['synthetic-metric'],
        'limitations':'Fixture values are not measured'}]
    return p

class V032Tests(unittest.TestCase):
    def test_schemas_and_unchanged_crypto(self):
        tail=load_json(ROOT/'schemas/tail-v0.32.schema.json')
        pack=load_json(ROOT/'schemas/tailpack-v0.32.schema.json')
        standalone=load_json(ROOT/'schemas/behavioral-profile.schema.json')
        for s in (tail,pack,standalone): Draft202012Validator.check_schema(s)
        self.assertEqual(tail['$defs'],pack['$defs'])
        self.assertEqual(tail['$defs']['crypto'],load_json(ROOT/'schemas/cryptographic-identity.schema.json'))
        for k,v in standalone['$defs'].items(): self.assertEqual(tail['$defs'][k],v)

    def test_examples(self):
        slugs=['hydrogen','deepseek','opus','astra','kimi','muse']
        for slug in slugs:
            with self.subTest(slug=slug):
                tail=load_json(EX/f'tail-behavior-{slug}.json')
                self.assertEqual(validate_tail(tail),[])
                p=tail['behavioral_profile']
                self.assertEqual(len(p['assessments']),1)
                self.assertTrue(p['assessments'][0]['id'].startswith(slug+'-'))
                self.assertEqual(p['assessments'][0]['observed_behavior'],[])
                self.assertTrue(all(x['status']=='hypothesis' for x in p['assessments'][0]['management_recommendations']))
                self.assertEqual(p['assessment_protocols'][0],load_json(ROOT/'protocols/development-agent-interview-v1.json'))
        self.assertEqual(len(PROFILE['assessments']),6)
        self.assertEqual(validate_behavior(PROFILE),[])
        self.assertEqual(validate_tail(COLLECTION),[])
        self.assertEqual(validate_pack(load_json(EX/'tailpack-behavioral-profile.json'),EX),[])
        self.assertEqual(validate_pack(load_json(EX/'tailpack-resources.json'),EX),[])
        self.assertEqual(validate_manifest(load_json(EX/'fixtures/model-manifest.json')),[])

    def test_additive_migration(self):
        for name in ('tail-minimal','tail-resources'):
            old=load_json(ROOT/f'examples/v0.31/{name}.json')
            new=migrate_v031(old)
            self.assertEqual(validate_tail(new),[])
            self.assertEqual(dict(new,tail_version='0.31'),old)
        old={'tailpack_version':'0.31','identity':{'id':'p','name':'p'},'tails':[load_json(ROOT/'examples/v0.31/tail-minimal.json')],'distribution':{}}
        new=migrate_v031(old)
        self.assertEqual(validate_pack(new),[])
        self.assertEqual(new['tails'][0]['tail_version'],'0.32')

    def test_old_version_cannot_claim_new_block(self):
        self.assertTrue(validate_tail(dict(TAIL,tail_version='0.31')))
        self.assertTrue(validate_tail(dict(TAIL,tail_version='0.3.2')))

    def test_digests_and_protocol_keys(self):
        p=profile();p['assessment_protocols'][0]['prompts'][0]['text']+=' altered'
        self.assertTrue(validate_behavior(p))
        p=profile();p['assessment_protocols'].append(copy.deepcopy(p['assessment_protocols'][0]))
        self.assertTrue(validate_behavior(p))
        p=profile();p['assessment_protocols'][0]['prompts'].append(copy.deepcopy(p['assessment_protocols'][0]['prompts'][0]))
        self.assertTrue(validate_behavior(p))

    def test_unresolved_references(self):
        p=profile();assessment(p)['protocol_version']='99'
        self.assertTrue(validate_behavior(p))
        p=profile();assessment(p)['declared_behavior'][0]['round']='round-99'
        self.assertTrue(validate_behavior(p))
        p=profile();assessment(p)['management_recommendations'][0]['evidence_refs']=['nonexistent']
        self.assertTrue(validate_behavior(p))

    def test_interview_not_benchmark(self):
        p=profile();assessment(p)['management_recommendations'][0]['status']='validated'
        self.assertTrue(validate_behavior(p))
        p=profile();assessment(p)['observed_behavior']=controlled_fixture()['assessments'][0]['observed_behavior']
        self.assertTrue(validate_behavior(p))
        p=profile();assessment(p)['declared_behavior']=[]
        self.assertTrue(validate_behavior(p))

    def test_synthetic_controlled_result(self):
        p=controlled_fixture()
        self.assertEqual(validate_behavior(p),[])
        for field,bad in [('identity_status','owner_reported'),('context_isolation','separate_project'),('revision',None)]:
            with self.subTest(field=field):
                q=copy.deepcopy(p);assessment(q)['subject'][field]=bad
                self.assertTrue(validate_behavior(q))
        q=copy.deepcopy(p);assessment(q)['subject']['runtime']['harness_version']=None
        self.assertTrue(validate_behavior(q))
        for field,bad in [('outcome','inconclusive'),('trait','different-trait'),('total_cost_includes_coordinator',False)]:
            with self.subTest(field=field):
                q=copy.deepcopy(p);assessment(q)['observed_behavior'][0][field]=bad
                self.assertTrue(validate_behavior(q))
        q=copy.deepcopy(p);assessment(q)['observed_behavior']=[]
        self.assertTrue(validate_behavior(q))

    def test_history(self):
        p=profile();a=copy.deepcopy(assessment(p));a['id']='opus-new';a['supersedes']=assessment(p)['id'];a['assessed_on']='2027-01-01'
        p['assessments'].append(a)
        self.assertEqual(validate_behavior(p),[])
        q=copy.deepcopy(p);q['assessments'][0]['supersedes']='opus-new'
        self.assertTrue(validate_behavior(q))
        q=copy.deepcopy(p);q['assessments'][1]['assessed_on']='2026-12-30'
        self.assertTrue(validate_behavior(q))
        q=copy.deepcopy(p);q['assessments'][1]['subject']['model']='different'
        self.assertTrue(validate_behavior(q))
        q=copy.deepcopy(p);q['assessments'][1]['id']=q['assessments'][0]['id']
        self.assertTrue(validate_behavior(q))

    def test_dates_and_duplicate_claims(self):
        p=profile();assessment(p)['assessed_on']='2026-02-30';self.assertTrue(validate_behavior(p))
        p=profile();assessment(p)['declared_behavior'].append(copy.deepcopy(assessment(p)['declared_behavior'][0]))
        self.assertTrue(validate_behavior(p))

    def test_schema_rejects_untyped_controls(self):
        p=profile();assessment(p)['management_recommendations'][0]['tool_permission']=True
        self.assertTrue(validate_behavior(p))
        p=profile();p['commands']=['run arbitrary code'];self.assertTrue(validate_behavior(p))

    def test_preview_advisory_not_applied(self):
        binding={'provider_selection':'example-provider/example-model'}
        nonprofile=copy.deepcopy(TAIL);del nonprofile['behavioral_profile']
        a=project(TAIL,binding);b=project(nonprofile,binding)
        self.assertFalse(a['activation_ready'])
        self.assertEqual(a['request_preview'],b['request_preview'])
        self.assertTrue(any(x['code']=='WARN_BEHAVIORAL_PROFILE_UNPROJECTED' for x in a['warnings']))

if __name__=='__main__': unittest.main()
