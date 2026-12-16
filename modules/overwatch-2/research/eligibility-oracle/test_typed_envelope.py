import unittest
from typed_envelope import *
STAMP="2026-12-16T12:00:00+00:00"
def ev(i,status="CURRENT"): return EvidenceReference(i,"synthetic-source","rev1",STAMP,status)
def make(**kw):
 cs=[]
 for c in REQUIRED_COMPONENTS:
  ps=tuple(PredicateAssessment(p,"T",(ev(f"{c}-{p}"),)) for p in REQUIRED_PREDICATES)
  cs.append(ComponentAssessment(c,ps))
 d=dict(asset=AssetRevision("asset-1","sha256:r1"),purpose_id="research_review",components=tuple(cs),policy_version=POLICY_VERSION,schema_version=SCHEMA_VERSION,evaluated_at=STAMP)
 d.update(kw); return SyntheticEligibilityEnvelope(**d)
def change(env,state,evidence=(),reason=""):
 cs=list(env.components); c=cs[0]; ps=list(c.predicates); p=ps[0]
 ps[0]=PredicateAssessment(p.predicate_id,state,evidence,reason); cs[0]=ComponentAssessment(c.component_id,tuple(ps))
 return make(components=tuple(cs))
class EnvelopeTests(unittest.TestCase):
 def test_full_binding_and_no_authorization(self):
  e=make(); r=evaluate_envelope(e); self.assertEqual(r.asset,e.asset); self.assertEqual(r.purpose_id,e.purpose_id); self.assertEqual(set(r.component_ids),REQUIRED_COMPONENTS); self.assertEqual(r.eligibility,"T"); self.assertEqual(r.authorization,"NOT_EVALUATED"); self.assertEqual(r.schema_version,e.schema_version); self.assertEqual(r.policy_version,e.policy_version)
 def test_unknown_preserved(self): self.assertEqual(evaluate_envelope(change(make(),"U")).eligibility,"U")
 def test_false_dominates_unknown(self):
  e=change(make(),"F",(ev("negative"),)); cs=list(e.components); c=cs[0]; ps=list(c.predicates); ps[1]=PredicateAssessment(ps[1].predicate_id,"U"); cs[0]=ComponentAssessment(c.component_id,tuple(ps)); self.assertEqual(evaluate_envelope(make(components=tuple(cs))).eligibility,"F")
 def test_missing_component(self):
  e=make()
  with self.assertRaises(ValueError): evaluate_envelope(make(components=e.components[:-1]))
 def test_duplicate_component(self):
  e=make()
  with self.assertRaises(ValueError): evaluate_envelope(make(components=e.components+(e.components[0],)))
 def test_missing_predicate(self):
  e=make(); c=e.components[0]
  with self.assertRaises(ValueError): evaluate_envelope(make(components=(ComponentAssessment(c.component_id,c.predicates[:-1]),)+e.components[1:]))
 def test_duplicate_predicate(self):
  e=make(); c=e.components[0]
  with self.assertRaises(ValueError): evaluate_envelope(make(components=(ComponentAssessment(c.component_id,c.predicates+(c.predicates[0],)),)+e.components[1:]))
 def test_unknown_purpose(self):
  with self.assertRaises(ValueError): evaluate_envelope(make(purpose_id="other"))
 def test_na_requires_reason_and_evidence(self):
  with self.assertRaises(ValueError): evaluate_envelope(change(make(),"NOT_APPLICABLE",(),""))
 def test_na_with_evidence(self):
  r=evaluate_envelope(change(make(),"NOT_APPLICABLE",(ev("na-proof"),),"Documented exclusion")); self.assertEqual(r.eligibility,"T"); self.assertIn("na-proof",r.evidence_ids)
 def test_true_false_require_evidence(self):
  with self.assertRaises(ValueError): evaluate_envelope(change(make(),"T"))
 def test_duplicate_evidence(self):
  e=make(); cs=list(e.components); c=cs[0]; ps=list(c.predicates); ps[1]=PredicateAssessment(ps[1].predicate_id,"T",ps[0].evidence); cs[0]=ComponentAssessment(c.component_id,tuple(ps))
  with self.assertRaises(ValueError): evaluate_envelope(make(components=tuple(cs)))
 def test_stale_revoked_evidence(self):
  for status in ("STALE","REVOKED"):
   with self.subTest(status=status),self.assertRaises(ValueError): evaluate_envelope(change(make(),"T",(ev("bad-"+status,status),)))
 def test_timezone_required(self):
  with self.assertRaises(ValueError): evaluate_envelope(make(evaluated_at="2026-12-16T12:00:00"))
 def test_immutable(self):
  e=make()
  with self.assertRaises((AttributeError,TypeError)): e.purpose_id="other"
if __name__=="__main__": unittest.main()
