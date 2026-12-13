# InterviewCoach evaluation gate

The CI job test runs python -m evals.audit_gate after the offline tests and frontend build.
Configure the Actions secret OPENROUTER_API_KEY and repository variables OPENROUTER_TEXT_MODEL
and JUDGE_MODEL. Choose different families from different publishers with free structured output.
Review model availability before the run. The gateway rejects nonzero prices. Each run attempts
up to ten answers and ten judge calls. No automatic retries. The score threshold is 0.70 for
each judged item and seven passes out of ten overall. Missing configuration fails setup.

Require the test check on main before the experiment. On a separate disposable PR, change
the default threshold in grounding.answer from 0.55 to 1.01. This should force all eight
answerable questions to refuse. Verify the actual FAIL lines and merge-block message, retain
both run URLs and close the experiment without merging. A setup failure does not count.
Record the passing product PR and its final score. Tag the verified main commit lab9-eval-gate
after review. Neither remote run nor the tag has been verified yet.
