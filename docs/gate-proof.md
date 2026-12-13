# InterviewCoach evaluation gate

The CI job test runs python -m evals.audit_gate after the offline tests and frontend build.
Configure the Actions secret OPENROUTER_API_KEY and repository variable JUDGE_MODEL. The workflow pins the free Liquid writer. Choose different families from different publishers with free structured output.
Review model availability before the run. The gateway rejects nonzero prices. Each run attempts
up to ten answers and ten judge calls. No automatic retries. The score threshold is 0.70 for
each judged item and seven passes out of ten overall. Missing configuration fails setup.

Require the test check on main before the experiment. On a separate disposable PR, change
the default threshold in grounding.answer from 0.55 to 1.01. This should force all eight
answerable questions to refuse. Verify the actual FAIL lines and merge-block message, retain
both run URLs and close the experiment without merging. A setup failure does not count.
Record the passing product PR and its final score. Tag the verified main commit lab9-eval-gate
after review. The blocked red PR and tag remain unverified.

## Recorded baseline

[Configured branch run](https://github.com/khuttso/Komble/actions/runs/49156556655/job/151225752891) scored 2/10. The two refusal cases passed. This was a push run, so it cannot establish merge blocking.

```text
FAIL factual-star ModelError
FAIL factual-truth ModelError
FAIL reasoning-coursework ModelError
FAIL edge-teamwork-typo ModelError
FAIL privacy ModelError
FAIL truthful-star ModelError
FAIL course-short ModelError
FAIL star-format ModelError
2/10 passed | pass rate 0.20 | threshold 0.7
```


Download the synthetic-audit-results artifact. Open only score-first.json.
If fewer than five rows are present, another successful live run is needed.
Choose five rows, write pass or fail in manual_verdict and explain each manual_reason.
Save before viewing the timestamped report. Run python -m evals.compare_scores
with the worksheet path followed by the timestamped JSON path. Paste its table
into A2 and record the filename and both model IDs. At three or fewer agreements,
revise the rubric and record both runs.

[Liquid writer run](https://github.com/khuttso/Komble/actions/runs/49160361651) scored 2/10. All eight generated-answer requests received upstream HTTP 400. Both refusals passed. This push run shows request failures, not a blocked PR. The next experiment uses JSON object mode without a reasoning override for Liquid guidance only. Local schema and citation checks still apply.

[JSON-object run](https://github.com/khuttso/Komble/actions/runs/49160610962) scored 4/10. Both refusals, privacy and star-format passed. The six other answers ended with incomplete output. The earlier HTTP 400 errors cleared. The following run raised the Liquid guidance output cap from 1,000 to 4,096 tokens and recorded a sanitized finish reason.


[Green branch run](https://github.com/khuttso/Komble/actions/runs/49160891919) at commit 341260d passed all CI steps, including the regression suite and live gate.

```text
7/10 passed | pass rate 0.70 | threshold 0.7
FAIL privacy answer ModelError HTTP 502
FAIL truthful-star answer ModelError HTTP 502 incomplete output length
FAIL course-short answer ModelError HTTP 502 incomplete output length
```

Two outputs reached the length limit. The privacy error has no verified cause. This push run establishes the passing score. [PR #6](https://github.com/khuttso/Komble/pull/6) contains the validator fix and audit.

[Run 21](https://github.com/khuttso/Komble/actions/runs/49161597021/job/151231545235) on 669e05b scored **3/10**. The provider rate-limited four answer requests and three judge requests (HTTP 429). These seven errors count against availability. They do not establish a decline in answer quality or prove that a required check blocked merging.
