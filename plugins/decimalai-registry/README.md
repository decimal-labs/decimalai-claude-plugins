# DecimalAI Skill Intelligence

Find agent skills using evidence, not popularity. DecimalAI compares how agent
skills perform against a no-skill baseline and publishes benchmark results,
quality scores, and safety-review status. This read-only plugin brings the
public catalog's measurements into Claude and helps you design your own paired
skill evaluations, without changing your project, adding third-party
instructions, or running benchmarks.

## What you can do

- **Search:** `/decimalai-registry:search unit testing` — discover relevant
  skills with their SkillScore, measured pass-rate lift, and benchmark model
  where available.
- **Compare:** `/decimalai-registry:compare documentation writing` — compare
  evidence including the number of comparable test cases, the model, observed
  regressions, and the date of measurement.
- **Recommend:** `/decimalai-registry:recommend unit testing` — get a
  shortlist of relevant candidates, distinguish exact target-model evidence
  from measurements on other models, and identify when evidence is too weak.
  You can name a target model in your request; the skill tells Claude not to
  send it to DecimalAI.
- **Leaderboard:** `/decimalai-registry:leaderboard lift testing` — explore
  the catalog's rankings by quality, positive correctness lift, or token
  efficiency, optionally within one public category. Rows that have not passed
  review or lack the evidence a ranking needs are left out; ranks are not
  recomputed.
- **Evaluation plan:** `/decimalai-registry:evaluation-plan documentation summary`
  — design a paired baseline-versus-treatment experiment, synthetic test
  cases, a scoring rubric, a blank results table and a proposed decision
  rule. The plan does not run tests, access your project, or report invented
  measurements. It uses no tools.

Only entries whose DecimalAI safety-review band is `passed` are returned.
Passed is not a guarantee of safety or suitability. SkillScore is a composite
quality score, not a pass rate; provisional scores are identified. Lift is a
percentage-point change against a no-skill baseline. Missing results are
marked, not guessed. Unlike a controlled head-to-head test, catalog entries may
use different models or test suites.

## Requirements and troubleshooting

The four catalog skills use DecimalAI's public, read-only server at
`https://api.decimal.ai/mcp`, which this plugin connects Claude to. No
DecimalAI account, key, or sign-in is required. The evaluation planner only
uses the information you provide in the request. If the server cannot be
reached, or you decline a tool, the skills report the problem rather than
switch to another tool or make up results. Search with a short generic topic,
not customer information, project files, or credentials.

## Data handling and permissions

**When Claude connects:** while the plugin is turned on, Claude contacts the
server when a session starts, to read its list of tools. That request carries
no project or conversation content.

**What a lookup sends:** each search, comparison, recommendation, or ranking
sends only the short topic, public skill slug, or public category and ranking
you chose. The evaluation planner sends nothing. The plugin does not ask for
sign-in, cookies, project files, conversation history, or extra context, and
it does not save results or write files.

**What the server can do:** it offers five tools, all marked read-only. They
search skill evidence, look up one skill's evidence, rank skills, list
DecimalAI's role packs, and show one role pack. They return published scores,
benchmark numbers, role-pack descriptions, and links to evidence pages. They
never return a skill's own instructions or files. Claude can also use these
tools when you ask about skill evidence without naming one of the skills
above.

**What is logged:** DecimalAI's server receives normal request metadata,
including the IP address and endpoint, and the topic may appear in request
logs. Server logs are retained for 90 days as described in the
[Privacy Policy](https://app.decimal.ai/privacy), sections 1.4 and 5. The
plugin is intended for developers, not children.

The plugin contains no scripts or programs and approves no tool in advance.
Claude's normal permission and network controls remain in effect. You can open
the linked evidence pages in a browser.

## Reviewer testing and support

No testing account is needed: the four catalog examples above use the public
server without signing in, and the evaluation-plan example uses no tools at
all.
For assistance or security questions contact [hello@decimal.ai](mailto:hello@decimal.ai).

[DecimalAI](https://decimal.ai) · [Documentation](https://docs.decimal.ai) ·
[Privacy Policy](https://app.decimal.ai/privacy) ·
[Source repository](https://github.com/decimal-labs/decimalai-claude-plugins)
