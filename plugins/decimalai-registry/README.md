# DecimalAI Skill Intelligence

Find agent skills using evidence, not download counts. DecimalAI compares how
agent skills perform against a no-skill baseline and publishes benchmark results,
quality scores, and safety-review status. This read-only plugin brings the
public catalog's measurements into Claude Code and helps you design your own
paired skill evaluations, without changing your project, downloading
third-party instructions, or executing benchmarks.

Install the read-only edition from Claude Marketplace when listed, or directly
from this repository in Claude Code 2.1.275 or later:

```
/plugin install decimalai-registry --marketplace decimal-labs/decimalai-claude-plugins
```

## What you can do

- **Search:** `/decimalai-registry:search python testing` — discover relevant
  skills with their SkillScore, measured pass-rate lift, and benchmark model
  where available.
- **Compare:** `/decimalai-registry:compare documentation writing` — compare
  evidence including the number of comparable test cases, the model, observed
  regressions, and the date of measurement.
- **Recommend:** `/decimalai-registry:recommend python testing` — get a
  shortlist of relevant candidates, distinguish exact target-model evidence
  from measurements on other models, and identify when evidence is too weak.
  You can provide a target model in your request; it is not sent separately to
  the public API.
- **Leaderboard:** `/decimalai-registry:leaderboard lift testing` — explore
  the first page of the catalog's rankings by quality, positive correctness
  lift, or token efficiency, optionally within one public category. Rows not
  meeting the selected evidence and review criteria are omitted; ranks are
  not recomputed.
- **Evaluation plan:** `/decimalai-registry:evaluation-plan documentation summary`
  — design a paired baseline-versus-treatment experiment, synthetic test
  cases, a scoring rubric, a blank results table and a proposed decision
  rule. The plan does not run tests, access your project, or report invented
  measurements. This command needs no network.

The skills instruct Claude to display only entries whose DecimalAI safety-review
band is `passed`. Passed is not a guarantee of safety or suitability.
SkillScore is a composite quality score, not a pass rate; provisional scores
are identified. Lift is a percentage-point change against a no-skill
baseline. Missing results are marked, not guessed. Unlike a controlled
head-to-head test, catalog entries may use different models or test suites.

## Requirements and troubleshooting

The four catalog capabilities use Claude's ordinary web-fetch capability
(WebFetch in Claude Code) and network access to `https://api.decimal.ai`.
The evaluation planner only uses the information the user provides in the
request. No DecimalAI account,
key, SDK, Python, dependencies, or setup are required. If WebFetch is missing,
denied, or cannot return usable public catalog metadata, the commands report
the problem rather than use a shell or fabricate results. Search with a short
generic topic, not customer information, project files, or credentials.

## Data handling and permissions

For each explicitly requested search, comparison, recommendation, or ranking,
the skills request one
anonymous HTTPS GET using Claude's existing web-fetch capability to
`https://api.decimal.ai/api/v1/registry/skills` with the user's short search
phrase or chosen public category/ranking filter, as appropriate. The
evaluation planner sends no network requests. The plugin does not request authentication, cookies,
tokens, project files, conversation history, or additional context. It does
not persist search results or write files. DecimalAI's server receives normal
request metadata, including the IP address and endpoint, and the search phrase
may appear in request logs.
Server logs are retained for 90 days as described in the
[Privacy Policy](https://app.decimal.ai/privacy), sections 1.4 and 5.
The plugin is intended for developers, not children.

The skills do not fetch skill bodies or attachments, load third-party
behavioral instructions, install skills, execute downloaded code, create
workflows, modify local files, or make background requests. It does not declare
scripts, hooks, remote MCP servers, packages, or pre-approved tool permissions.
Users may manually open the linked evidence pages in a browser. Normal Claude Code
permission and network controls remain in effect.

## Reviewer testing and support

No testing account is needed: the four public catalog examples above request
the public API without authentication, and the evaluation-plan example
requires no fetch at all. Run the catalog examples in Claude Code with
WebFetch available to see current catalog results. The user retains control
of network permissions.
For assistance or security questions contact [hello@decimal.ai](mailto:hello@decimal.ai).

[DecimalAI](https://decimal.ai) · [Documentation](https://docs.decimal.ai) ·
[Privacy Policy](https://app.decimal.ai/privacy) ·
[Source repository](https://github.com/decimal-labs/decimalai-claude-plugins)
