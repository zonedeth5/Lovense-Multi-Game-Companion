import unittest
from fractions import Fraction
from ow2_frame_boundary_oracle import Frame, Chunk, Observation, exact_time, verify

def base():
    frames = [Frame(i,i,p,1,1000,"s0") for i,p in enumerate([0,40,80,120,160,200])]
    chunks = [Chunk("c0","s0",0,3), Chunk("c1","s0",3,6)]
    obs = [Observation("c0","s0",i) for i in range(3)] + [Observation("c1","s0",i) for i in range(3,6)]
    return frames,chunks,obs,{"s0":(0,6)}

class OracleTests(unittest.TestCase):
    def test_valid_half_open_partition(self): self.assertEqual(verify(*base()).status,"PASS")
    def test_exact_rational_time(self):
        self.assertEqual(exact_time(3,1,10),Fraction(3,10))
        self.assertEqual(exact_time(30,1,100),Fraction(3,10))
    def test_negative_pts_is_valid(self):
        f=[Frame(0,0,-20,1,1000,"s0"),Frame(1,1,0,1,1000,"s0")]
        c=[Chunk("c","s0",0,2)]; o=[Observation("c","s0",0),Observation("c","s0",1)]
        self.assertEqual(verify(f,c,o,{"s0":(0,2)}).status,"PASS")
    def test_vfr_does_not_assume_constant_delta(self):
        f=[Frame(i,i,p,1,1000,"s0") for i,p in enumerate([0,20,95,140])]
        c=[Chunk("c","s0",0,4)]; o=[Observation("c","s0",i) for i in range(4)]
        self.assertEqual(verify(f,c,o,{"s0":(0,4)}).status,"PASS")
    def test_missing_pts_is_quarantined_without_ordinal(self):
        f=[Frame(0,0,0,1,1000,"s0"),Frame(1,None,None,1,1000,"s0"),Frame(2,1,20,1,1000,"s0")]
        c=[Chunk("c","s0",0,2)]; o=[Observation("c","s0",0),Observation("c","s0",1)]
        r=verify(f,c,o,{"s0":(0,2)})
        self.assertEqual(r.status,"PASS"); self.assertEqual(r.quarantined_decoder_indices,(1,))
    def test_invalid_timebase_is_quarantined(self):
        f=[Frame(0,None,0,0,1000,"s0"),Frame(1,0,1,1,1000,"s0")]
        c=[Chunk("c","s0",0,1)]; o=[Observation("c","s0",0)]
        r=verify(f,c,o,{"s0":(0,1)})
        self.assertEqual(r.status,"PASS"); self.assertEqual(r.quarantined_decoder_indices,(0,))
    def test_equal_pts_group_kept_together(self):
        f=[Frame(0,0,0,1,1000,"s0"),Frame(1,1,0,1,1000,"s0"),Frame(2,2,1,1,1000,"s0")]
        c=[Chunk("c0","s0",0,2),Chunk("c1","s0",2,3)]
        o=[Observation("c0","s0",0),Observation("c0","s0",1),Observation("c1","s0",2)]
        self.assertEqual(verify(f,c,o,{"s0":(0,3)}).status,"PASS")
    def test_equal_pts_group_split_fails(self):
        f=[Frame(0,0,0,1,1000,"s0"),Frame(1,1,0,1,1000,"s0"),Frame(2,2,1,1,1000,"s0")]
        c=[Chunk("c0","s0",0,1),Chunk("c1","s0",1,3)]
        o=[Observation("c0","s0",0),Observation("c1","s0",1),Observation("c1","s0",2)]
        self.assertIn("equal_pts_group_split:s0:0",verify(f,c,o,{"s0":(0,3)}).errors)
    def test_partition_gap_fails(self):
        f,c,o,d=base(); c=[Chunk("c0","s0",0,2),Chunk("c1","s0",3,6)]
        self.assertIn("partition_gap_or_overlap:c0:c1",verify(f,c,o,d).errors)
    def test_partition_overlap_fails(self):
        f,c,o,d=base(); c=[Chunk("c0","s0",0,4),Chunk("c1","s0",3,6)]
        self.assertIn("partition_gap_or_overlap:c0:c1",verify(f,c,o,d).errors)
    def test_duplicate_primary_within_owner_fails(self):
        f,c,o,d=base(); o.append(Observation("c0","s0",2))
        self.assertIn("physical_primary_duplicate",verify(f,c,o,d).errors)
    def test_missing_primary_fails(self):
        f,c,o,d=base(); o=[x for x in o if x.marker_ordinal != 4]
        r=verify(f,c,o,d); self.assertIn(4,r.gaps); self.assertIn("physical_primary_gap",r.errors)
    def test_context_overlap_does_not_count_as_primary(self):
        f,c,o,d=base(); o.append(Observation("c1","s0",2,"context"))
        self.assertEqual(verify(f,c,o,d).status,"PASS")
    def test_primary_outside_interval_fails(self):
        f,c,o,d=base(); o.append(Observation("c0","s0",4))
        self.assertIn("primary_marker_outside_owning_interval:4",verify(f,c,o,d).errors)
    def test_cross_segment_observation_fails(self):
        f=[Frame(0,0,0,1,1000,"s0"),Frame(1,1,0,1,1000,"s1")]
        c=[Chunk("c0","s0",0,1),Chunk("c1","s1",1,2)]
        o=[Observation("c0","s0",0),Observation("c1","s0",1)]
        r=verify(f,c,o,{"s0":(0,1),"s1":(1,2)})
        self.assertTrue(any("cross_segment" in e or "segment_mismatch" in e for e in r.errors))
    def test_first_and_last_boundaries_required(self):
        f,c,o,d=base(); c=[Chunk("c0","s0",1,3),Chunk("c1","s0",3,6)]
        self.assertIn("outer_boundary_mismatch:s0",verify(f,c,o,d).errors)
    def test_source_enumeration_hole_fails(self):
        f,c,o,d=base(); f=[x for x in f if x.ordinal != 2]
        self.assertIn("source_ordinal_domain_mismatch:s0",verify(f,c,o,d).errors)
    def test_source_enumeration_hole_fails(self):
        f,c,o,d=base(); f=[x for x in f if x.ordinal != 2]
        self.assertIn("source_ordinal_domain_mismatch:s0",verify(f,c,o,d).errors)
    def test_equal_time_across_timebases(self):
        self.assertEqual(Frame(0,0,3,1,10,"s0").exact_time,Frame(1,1,30,1,100,"s0").exact_time)
    def test_unresolved_correspondence_is_unknown_not_pass(self):
        f,c,o,d=base(); o=[Observation("c0","s0",None,"unresolved")]+o[1:]
        r=verify(f,c,o,d); self.assertEqual(r.status,"UNKNOWN"); self.assertTrue(r.unresolved)

if __name__=="__main__": unittest.main(verbosity=2)
