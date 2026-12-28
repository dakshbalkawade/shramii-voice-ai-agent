import unittest
from src.agents import calling_agent, detail_agent, customer_question_agent
from src.graph import run_workflow
from src.scheduler import build_schedule

class AssignmentCases(unittest.TestCase):
    def test_case_1_wrong_key(self):
        s=run_workflow("C01","7","")
        self.assertEqual(s["call"].outcome,"wrong_key")
        self.assertTrue(s["human_handoff"])

    def test_case_2_no_answer(self):
        s=run_workflow("C02",None,"")
        self.assertEqual(s["call"].outcome,"no_answer")
        self.assertEqual(s["decision"],"follow_up")

    def test_case_3_confirmation_contradiction(self):
        s=run_workflow("C03","1","Actually, I will not be home tomorrow.")
        self.assertEqual(s["call"].outcome,"confirmed")
        self.assertFalse(s["details"].customer_available)
        self.assertEqual(s["decision"],"human_handoff")

    def test_case_4_vague_time(self):
        d=detail_agent("Come sometime after lunch, maybe.")
        self.assertIsNone(d.preferred_time_slot)
        self.assertTrue(d.needs_human)

    def test_case_5_full_slot(self):
        visits=[{"customer_id":"A","outcome":"confirmed","preferred_slot":"09:00-11:00"}]
        schedule,handoffs=build_schedule(visits,[],occupied={("TECH-01","09:00-11:00"),("TECH-02","09:00-11:00"),("TECH-03","09:00-11:00")})
        self.assertEqual(schedule,[])
        self.assertEqual(handoffs[0]["customer_id"],"A")
        self.assertIn("No technician slot",handoffs[0]["reason"])

    def test_case_6_burning_smell(self):
        d=detail_agent("There is a burning smell from the washing machine.")
        self.assertEqual(d.urgency,"urgent")
        self.assertTrue(d.needs_human)

    def test_case_7_unknown_cost(self):
        a=customer_question_agent("How much will the repair cost?")
        self.assertFalse(a["found"])
        self.assertIn("human",a["answer"])

    def test_case_8_do_not_call(self):
        c=calling_agent("C08","DNC")
        self.assertEqual(c.outcome,"do_not_call")

    def test_cancelled_slot_goes_to_waiting_list(self):
        visits=[{"customer_id":"C09","outcome":"cancelled","technician_id":"TECH-02","slot":"11:00-13:00"}]
        schedule,handoffs=build_schedule(visits,[{"customer_id":"W01"}])
        self.assertEqual(schedule[0]["customer_id"],"W01")
        self.assertEqual(schedule[0]["source"],"waiting_list")
        self.assertEqual(schedule[0]["replaced_customer_id"],"C09")

if __name__=="__main__": unittest.main()
