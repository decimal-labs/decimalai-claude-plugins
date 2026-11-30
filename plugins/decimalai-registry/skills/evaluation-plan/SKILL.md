---
name: evaluation-plan
description: Draft a practical paired with-versus-without evaluation plan for a user-described agent skill or task. Produces a test design, not executed benchmarks, and does not require project access.
disable-model-invocation: true
argument-hint: <skill purpose or task> [target model]
---

# Design a skill evaluation

Help the user design an evaluation of an ordinary legitimate developer
productivity task only when explicitly requested. Use the non-confidential
purpose, target model, and acceptance goals that the user directly provides.
If the task is underspecified, ask one short question about intended behavior,
or clearly state a reasonable planning assumption. Do not inspect project
files, uploaded material, conversation history, private instructions, secrets,
personal information, or customer data.

This is a planning-only capability. No web fetch, network requests, SDK
calls, package installs, configuration changes, file writes, shell commands,
tool calls, or execution of third-party skills. Do not claim a test was run
or that a skill passed safety review, improved quality, or is ready to deploy.

Produce an actionable plan:

1. **Hypothesis and scope.** What should the skill improve? Define primary
   correctness criteria and a secondary efficiency criterion only if relevant.
   List the test model and version, or mark it to be specified.
2. **Paired protocol.** For each identical synthetic test input, plan two
   independent runs: baseline (without the skill) and treatment (with it).
   Hold the prompt, model/version, tools, input fixtures, budgets, temperature
   and evaluator fixed. Vary only the presence of the skill. Randomize or
   alternate run order and repeat both arms when model outputs vary. Keep
   fixtures synthetic and benign; avoid real systems or sensitive data.
3. **Representative cases.** Provide 8–12 distinct synthetic cases spanning
   typical tasks, boundary conditions, ambiguous-but-valid input, and cases
   where the skill should not overreach. Each case gets an input sketch,
   expected outcome, and observable pass/fail criteria. Don't embed the
   answer in the prompt or make the treatment's own instructions the grader.
4. **Scoring.** Prefer objective checks where possible; otherwise specify a
   short rubric with the same evaluator for both arms and blind the evaluator
   to the arm where practicable. Define a paired correctness metric:
   percentage-point lift = 100 × (treatment passes − baseline passes) /
   number of comparably graded pairs. Count regressions separately
   (baseline passes and treatment fails); a positive net lift can hide
   regressions. Separate infrastructure errors from correctness failures and
   state how missing pairs are excluded and reported. Report token, turn,
   or latency differences only on matched pairs, with correctness alongside.
5. **Interpretation.** A small, model-specific trial is a screening
   experiment, not proof of general effectiveness. State the limits of its
   sample size and propose inspecting failed/regressed cases before
   expansion. Treat thresholds as proposed acceptance criteria, not
   measured results or a guarantee.

Return a compact protocol, the test-case table, a blank results table
(baseline/treatment passes, comparable pairs, lift, regressions, and
optional efficiency), and the proposed decision rule. All result cells
must be blank or "Not yet measured". Do not fill them with invented data.
If requested, provide a benign additional case or explain the method in
plain language, but do not fetch, install, load, copy, or execute skills
or create code that runs the tests.
