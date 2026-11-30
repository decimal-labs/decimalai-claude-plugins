# DecimalAI Skill Discovery

Find agent skills using evidence, not download counts. DecimalAI compares how
agent skills perform against a no-skill baseline and publishes benchmark results,
quality scores, and safety-review status. This read-only plugin brings the
public catalog's measurements into Claude Code, without changing your project
or downloading third-party instructions.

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
- **Explore:** `/decimalai-registry:search conventional commits` — see
  safety-reviewed catalog entries and follow their evidence pages to learn how
  the results were measured.

The skills instruct Claude to display only entries whose DecimalAI safety-review
band is `passed`. Passed is not a guarantee of safety or suitability.
SkillScore is a composite quality score, not a pass rate; provisional scores
are identified. Lift is a percentage-point change against a no-skill
baseline. Missing results are marked, not guessed. Unlike a controlled
head-to-head test, catalog entries may use different models or test suites.

## Requirements and troubleshooting

The plugin uses Claude's ordinary web-fetch capability (WebFetch in Claude
Code) and network access to `https://api.decimal.ai`. No DecimalAI account,
key, SDK, Python, dependencies, or setup are required. If WebFetch is missing,
denied, or cannot return usable public catalog metadata, the commands report
the problem rather than use a shell or fabricate results. Search with a short
generic topic, not customer information, project files, or credentials.

## Data handling and permissions

For each explicitly requested search or comparison, the skills request one
anonymous HTTPS GET using Claude's existing web-fetch capability to
`https://api.decimal.ai/api/v1/registry/skills` with the user's short search
phrase and fixed filters. The plugin does not request authentication, cookies,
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

No testing account is needed: all three examples above request the public API
without authentication. Run them in Claude Code with WebFetch available to see
current catalog results. The user retains control of network permissions.
For assistance or security questions contact [hello@decimal.ai](mailto:hello@decimal.ai).

[DecimalAI](https://decimal.ai) · [Documentation](https://docs.decimal.ai) ·
[Privacy Policy](https://app.decimal.ai/privacy) ·
[Source repository](https://github.com/decimal-labs/decimalai-claude-plugins)
