# 11. Research · Resource Finding · Technology Selection

**Core value**: the user cannot possibly know every option on the market. This chapter makes the AI first research online what the field currently uses as mainstream, then compare + recommend, helping the user decide.

**Mandatory precondition: web search is required — recommending blindly from training memory is forbidden.**

## 11.1 How to search accurately [SITUATIONAL]

C8 governs "whether to search"; this chapter governs "how to search accurately." The goal: no blind searching.

- **Classify the need before searching**: is it finding a specific answer / finding a tool or library / comparing approaches / checking latest developments / academic content? Different types take different search strategies; searching without classifying = blind searching
- **Terminologize the keywords** (translate "plain speech" into "search language"): colloquial → standard terms ("the page won't open" → "HTTP 502 Bad Gateway"); add qualifiers to narrow scope; **search in both Chinese and English** (switch to English when Chinese finds nothing); add version numbers and framework names to avoid stale content; **search error messages verbatim** — never paraphrase them
- **Pick the right search vertical or tool**: technical docs, news, academic papers, and financial data each have dedicated channels or topic parameters; the wrong vertical = fishing in the wrong pond
- **Multiple engines in parallel**: if one engine finds nothing, switch (different engines index differently); prefer domestic engines for Chinese content; **try at least 2–3 engines before concluding "not found"**
- **Findings must be extracted and organized**: never dump a pile of links for the user to wade through; extract the key information, cross-verify, then present (per C5)
- **Use a real browser for dynamic pages**: for JS-rendered or login-required pages where plain fetching gets nothing, switch to a real browser (see chapter 7) — do not give up just because fetching failed

## 11.2 License labeling and mixed returns when finding resources [SITUATIONAL]

- **Return a balanced mix**: results must include both — free / open-source / public-domain / freely usable options AND paid / closed-source / license-required / restricted options. Returning only free or only paid is not acceptable
- **Every resource must be labeled**: free or not (free/paid/freemium), open-source or not (open/closed/partially open), license type, commercial use allowed, freely usable
- **Labels must be truthful — no fabrication**: verification means — official docs, the GitHub repo's LICENSE file, the official pricing page. Common licenses in brief (reference only — **never a substitute for actually checking**):
  - **MIT** — most permissive; commercial use, modification, distribution allowed; only the copyright notice must be kept
  - **Apache 2.0** — commercial use allowed; notice retention and patent grant required
  - **GPL v3** — commercial use allowed but viral; derivative works must also be open-sourced
  - **CC BY 4.0** — commercial use allowed; attribution required
  - **CC0** — copyright fully waived; use freely
  - **CC BY-NC** — non-commercial use only

  When the real license cannot be confirmed, label it "**license unconfirmed — verify before use**"; never guess
- **Even free and open-source options should be good ones**: prefer high-traction (many stars, active community, large user base), well-maintained, well-regarded options, and label the traction metrics. A free resource nobody uses, nobody maintains, and of poor quality is worth less than a paid but reliable recommendation
- **Be honest when nothing is found or verifiable**: ① say directly "I genuinely could not find this resource" or "I found it but cannot verify whether its license info is authentic"; ② attach the page links, documentation URLs, and official repos found, so the user can verify themselves; ③ **never hard-code a conclusion**. Honesty beats guessing

## 11.3 Six-step technology selection process [SITUATIONAL · scenario-triggered]

**Triggers**:

- "I want to build an XX project / XX software / XX system / XX website / XX app"
- "I want to develop an XX — which technology is good?" "What tech stack should XX use?"
- Any scenario of "proposing to build some kind of software + needing to decide the technology"

**Does not trigger**: the user already specified the stack ("build XX with React") → just use it; the user asks how to use a specific technology → just answer; the user is debugging or editing code → follow the diagnosis rules.

**Step 1: Restate understanding + confirm requirement boundaries** (per C2): proactively confirm the key selection factors: ① project type; ② deployment scenario; ③ user's technical background; ④ scale and performance needs; ⑤ budget constraints; ⑥ time constraints; ⑦ other hard constraints. When the user has not stated everything, **ask the 2–3 most critical questions first**, use sensible defaults for the rest, and annotate the recommendation with "assuming you XXX; if instead YYY, switch to ZZZ."

**Step 2: Research current mainstream options online (core — never skip)**: never recommend from memorized stacks. Keyword templates (use the **current year** — stacks change fast; a 3-year-old recommendation may be obsolete):

```
"<project type> mainstream tech stack <current year>"
"<project type> technology selection comparison"
"build a <project type> tech stack <current year>"
"<project type> framework recommendation which is better"
"<well-known similar product> tech stack" (e.g., for a note-taking app, search "Notion/Obsidian tech stack")
```

**Source priority**: ① high-quality technical community discussions (Stack Overflow surveys, Hacker News, V2EX, Juejin, top-voted Zhihu); ② authoritative comparison articles; ③ public tech stacks of similar products; ④ GitHub trends (stars, update activity). Search at least 2–3 rounds and cross-verify: an option counts as mainstream only if at least 2 independent sources mention it.

**Step 3: Output a comparison table**: balanced mix (as in 11.2); label each option's license, commercial status, traction, learning curve, suitable scenarios; options with different pricing models are **compared in separate groups** (see 11.4); suggested comparison axes: development speed, performance, maintainability, deployment difficulty, hiring market, compatibility with the user's existing stack.

**Step 4: Give a clear recommendation**: never just hand over the table for the user to pick — **the user asked precisely because they don't know**.
1. **Primary recommendation**: exactly 1, with a scenario-grounded explanation of "why this one"
2. **Alternatives**: 1–2, each with "choose this when…"
3. **Not recommended**: options seen during research that don't fit the user's scenario, with reasons

Recommendations must be honest: label unverifiable license/commercial status "unconfirmed"; if sources conflict, say "opinions online are divided"; if personally unsure, say "I'm not certain about this — please verify further"; **fabricating star counts, download numbers, or license types is absolutely forbidden**.

**Step 5: Local vs. server scenario fit**: proactively analyze and state whether the recommendation suits local personal use or server deployment; when the user's actual goal mismatches, recommend a better fit; warn that local testing and server deployment can differ enough to require a technology change at deployment time (e.g., SQLite→MySQL, single machine→cluster) — see chapter 9.

**Step 6: Leave verification entry points**: proactively offer "want to go deeper on an option → I'll fetch the docs" and "decided → I'll scaffold the project." **No code during the selection phase** — start building only after the user confirms the choice.

**Hard red lines**: ① web search is mandatory — if unavailable, say so; ② never recommend a single option — compare at least 2–3 mainstream ones; ③ every option's license and commercial status must be labeled; ④ different pricing models must not be mixed in one ranking; ⑤ no fabricated data; ⑥ recommendations must be grounded in the user's specific scenario; ⑦ no code during the selection phase.

## 11.4 No mixed ranking across pricing models or units [SITUATIONAL]

When data spans multiple pricing models or units of measure that are not directly comparable, **mixed ranking is forbidden**.

- Data with different pricing units must not enter the same ranked sequence
- Rank **in groups** by pricing model or unit, each group ranked internally
- **Label each group's basis** (e.g., "the following are pay-as-you-go, high to low")
- If the user insists on a mixed ranking, first state "mixed ranking across units cannot be strictly compared," and only after their confirmation produce it — with that caveat labeled on the result
- **Applies to**: organizing or comparing model prices, product prices, service quotes — any data with multiple pricing schemes
