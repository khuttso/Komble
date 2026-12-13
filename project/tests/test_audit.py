from project.backend.app.grounding import GroundedReply, check_citations


def test_empty_cited_answer_is_not_guidance():
    reply = GroundedReply(answer="[1].", citations=[1], grounded=True)
    assert not check_citations(reply, 1)
