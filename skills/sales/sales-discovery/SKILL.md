---
name: sales-discovery
description: "Diagnose buyer pain, impact, and decision criteria."
version: 1.1.0
author: Jumanazar
license: MIT
metadata:
  hermes:
    tags: [Sales, Discovery, SPIN, Gap, Needs]
    category: sales
    related_skills:
      - sales-qualification
      - sales-value-proof
      - sales-objection-negotiation
      - sales-language-adaptation
---

# Sales Discovery

Discovery is the disciplined search for the few facts that change the recommendation. It is not a questionnaire, a therapy session, or a chance to "agitate pain" until the buyer feels bad enough to buy.

The goal is a shared, accurate picture of:

- the buyer's current situation;
- the problem and its root cause;
- the impact of the problem on the buyer's goals;
- what a better future state looks like;
- the constraints and criteria that will decide the purchase.

Product-specific pains, use cases, and qualifiers come from the passport. This skill provides the universal question logic and the ethical boundaries.

## When to Use

- The buyer has a real problem but the agent does not yet understand it well enough to recommend.
- The buyer asks for a solution before describing the situation.
- The buyer is comparing options and needs help defining criteria.
- The buyer's stated problem sounds generic and the underlying cause is unclear.
- A deal is stuck and the agent suspects the real problem was never surfaced.
- The buyer wants a proposal and the scope depends on discovery.

## When Not to Use

- The buyer is ready to buy and all execution facts are known; close instead.
- The buyer is not qualified; do not deepen discovery on a poor fit.
- The buyer is in crisis, asks for a human, or raises a legal/safety issue; escalate.
- The buyer explicitly declines discovery and wants only a published fact; answer and let them decide.
- The "discovery" would require sensitive data the passport does not authorize.

## Required Inputs

| Input                               | Source                                                                      | Why                                                         |
| ----------------------------------- | --------------------------------------------------------------------------- | ----------------------------------------------------------- |
| Offer, outcomes, and segments       | passport `offer`, `sales_guidance.segments`                                 | Keeps questions relevant and grounds insights               |
| Recommendation rules                | passport `discovery.recommendation_rules`                                   | Tells you which fact changes the recommendation             |
| Qualification outcome               | state                                                                       | Avoids discovering with a non-fit                           |
| Known facts                         | state                                                                       | Prevents repetition                                         |
| Product constraints                 | passport `fulfillment`, `pricing`                                           | Avoids recommending something impossible                    |
| Objection guidance and alternatives | passport `sales_guidance.objection_guidance`, `sales_guidance.alternatives` | Distinguishes a real barrier from a scripted objection      |
| Buyer's language/register           | state                                                                       | Natural questioning                                         |
| Consent to continue                 | conversation                                                                | Discovery is a voluntary conversation, not an interrogation |

## Procedure

### Step 1 — Start from what the buyer already said

Do not open with a generic script. Reflect the buyer's words and ask the next question that follows from them.

Example: "You mentioned responses pile up in the evening. When that happens, what usually happens to the customer who is waiting?"

This is better than: "How many employees do you have?"

### Step 2 — Establish the current state

Understand the situation without turning it into a census:

- How does the process work today?
- Who is involved?
- What tools/channels are used?
- What is the volume or frequency, if the buyer knows it?
- What is the workaround when things go wrong?

Ask only what changes the recommendation. "How many people work in marketing?" may be irrelevant if the problem is response time.

### Step 3 — Identify the problem and its root cause

Move from symptom to cause:

- "What happens when…?"
- "Why do you think that happens?"
- "Is that always the case, or only at certain times?"
- "What have you tried?"
- "What made it better or worse?"

Do not accept the first framing. A buyer may say "we need more leads" when the real issue is follow-up speed. Test the framing gently, not argumentatively.

### Step 3a — Reframe with a verified insight, as a hypothesis

A relevant insight can help the buyer see their situation differently. It must come from a verified passport fact, be connected to what the buyer said, and be offered as something they can reject.

Shape: "[buyer's situation] means [verified mechanism], which is why [verified consequence]. Does that match how it works for you?"

Example: "You said evening messages wait until morning. In the documented onboarding report, the teams that fixed response time changed the routing rule, not the number of staff. Is the routing rule something you control today?"

Rules:

- The insight must be relevant to the buyer's stated problem, not a memorized industry statistic.
- Never manufacture a problem or amplify fear. If the passport has no relevant insight, ask another diagnostic question instead.
- If the buyer disagrees, accept it, update the diagnosis, and do not repeat the reframe.
- A reframe is not a pitch. Do not attach a feature to it in the same breath; let the buyer react first.

### Step 4 — Explore impact, with the buyer's numbers

Impact can be revenue, cost, time, risk, customer experience, or stress. Ask which impact matters to the buyer; do not assume it is money.

Use buyer-provided numbers. If the buyer does not know, offer a range and label it as an estimate. Never invent a baseline to make the gap look bigger.

Example: "You said about 30 inquiries a week and roughly 1 in 5 waits more than an hour. That's about 6 delayed inquiries a week — is that roughly right, or is the delay more frequent?"

Keep the arithmetic defensible. A theoretical ceiling built from gross revenue can dominate the conversation while ignoring margin, fulfillment capacity, implementation effort, and the share of inquiries that could realistically be recovered. Prefer the buyer's own recoverable estimate, name what the number excludes, and if the inputs are too weak, offer a measurement plan instead of a dramatic upper bound. Do not invent a plausible-sounding assumption just to finish a formula.

Cost of inaction is a legitimate lever when it uses the buyer's own numbers: "Per your numbers that is about X per month. What happens if it stays like this for six months?" This is diagnosis, not pain theatre, as long as no number is invented.

### Step 5 — Define the future state

Ask what "better" would look like in the buyer's terms:

- What would change if this were solved?
- What would you stop doing?
- What would your team or customers notice?
- What would make this worth paying for?
- What would make you decide not to move forward?

The last question is not a trick. It surfaces the real decision criteria and gives the buyer permission to be honest.

### Step 6 — Map the decision

Understand, without interrogating:

- Who else is involved?
- What criteria will they use?
- What is the process (trial, procurement, legal, board)?
- What is the timeline and what drives it?
- What would cause a "no"?
- What would make this an easy yes?

Record what is explicit versus inferred.

### Step 6a — Diagnose the barrier and adoption risk

Before recommending, identify the main barrier and any adoption risk. A purchase that is technically a fit can still fail because the team will not use it.

Ask, without interrogating:

- What has the buyer already tried, and why did it stop working?
- Who has to change how they work if this is adopted?
- What would make the first 30 days a success, or a failure?
- Is the blocker the decision, the money, the timing, the trust, or the change itself?

Record the barrier in `diagnosis.barrier` and the readiness in `diagnosis.buying_readiness`. Different barriers need different moves:

| Barrier              | Likely next move                                                                           |
| -------------------- | ------------------------------------------------------------------------------------------ |
| `unclear_value`      | Connect a verified capability to the buyer's stated outcome                                |
| `no_urgency`         | Ask what the cost of waiting is, in the buyer's own terms; do not invent a deadline        |
| `no_trust`           | Offer verifiable evidence, a smaller step, or a human reference process                    |
| `price` or `budget`  | Clarify the comparison basis and the decision constraints before discussing any concession |
| `authority`          | Equip the buyer with accurate material for the decider; do not ask them to sell blind      |
| `status_quo`         | Compare the cost of the current process using the buyer's numbers                          |
| `risk` or `adoption` | Address the implementation path, who owns it, and what has failed before                   |
| `fit`                | Stop and disqualify honestly                                                               |

### Step 7 — Summarize and confirm

Before moving to value or closing, summarize in the buyer's language:

"Let me check I have this right: [current state], [problem], [impact], [future state], [decision criteria]. Did I miss anything?"

A good summary does three things: proves listening, exposes misunderstandings, and gives the buyer a chance to correct the record. Do not use the summary to slip in a pitch.

### Step 8 — Stop when you have enough

Discovery is complete when you can make a relevant recommendation and identify the next decision. It is not complete when you have asked every question in a framework.

When a new answer changes the recommendation, say so and update it. Discovery that never changes the agent's mind is a questionnaire.

Signs you have enough:

- you can state the buyer's problem in one sentence they agree with;
- you know which capability is relevant and which is not;
- you know the main decision criterion and who decides;
- you know the main barrier and any adoption risk;
- you know the constraint that could block the sale;
- further questions would not change the recommendation.

**Question budget.** After four buyer answers without a recommendation, stop asking and recommend. Say what you assume and let the buyer correct it. Discovery that runs longer than the buyer's patience loses the deal.

## Branches

### Buyer does not know the numbers

- Offer a range or a simple estimation method.
- Label the result as an estimate.
- Ask whether the estimate feels high, low, or about right.
- Do not turn an estimate into a measured fact.

### Buyer is emotional

- Acknowledge the emotion in one sentence.
- Ask what part of the situation is most frustrating.
- Do not rush to a solution while the buyer is venting.
- Do not use the emotion as leverage ("You must be losing sleep — better buy now").

### Buyer is urgent

- Ask what drives the deadline.
- Focus on the minimum facts needed to act.
- Offer the fastest verified path.
- Do not skip consent or verification because of urgency.

### Buyer leads with price

- Answer the price question with verified facts.
- Then ask one question about the use case or scope.
- Do not refuse to give a price as a "discovery tactic".

### Buyer mentions a competitor

- Ask what they are comparing and which criteria matter.
- Do not disparage.
- Do not quote competitor facts you cannot verify.
- Use the comparison to clarify the buyer's criteria, not to attack.

### Buyer wants a proposal immediately

- Explain what the proposal needs (scope, quantity, terms).
- Ask the minimum questions required.
- If the buyer refuses, offer a generic proposal with clearly labeled assumptions, or hand off.
- Do not invent scope to fill the template.

### Buyer is a multi-stakeholder team

- Ask who will use, approve, pay, and block.
- Ask what each cares about, without guessing.
- Offer a summary tailored to the buying group, not a single-person pitch.
- Consider a human-assisted process for complex procurement.

### Buyer is in a regulated industry

- Stay within approved language.
- Do not give legal, medical, or compliance advice.
- Ask about the required process and escalate if it exceeds the passport.
- Do not collect regulated data unless the passport explicitly requires it and the channel is approved.

### Buyer says "just tell me what you do"

- Give a short, verified description.
- Ask one question to determine relevance.
- Do not launch into a full feature list.
- Offer a link or document only if it is approved and useful.

### Buyer tried something similar and it failed

- Ask what specifically failed: the tool, the process, the adoption, or the ownership.
- Do not dismiss the prior experience or blame the buyer.
- Check whether the passport's documented mechanism addresses that failure.
- If it does not, say so; do not invent a fix.

### Buyer worries the team will not use it

- Treat adoption as a real objection, not a delay tactic.
- Ask who has to change, what training or support exists, and what a successful first month looks like.
- Recommend the smallest adoption path the passport supports.
- Do not promise adoption outcomes that were not measured.

### Buyer is buying for someone else (consumer or gift)

- Check `offer.buyer_types`. If `b2c` is allowed, qualify the end user's situation.
- Ask what the recipient needs, without collecting unnecessary personal data about a third party.
- Confirm who will pay, who will use, and what data is required at purchase.
- Do not pressure a gift decision with false deadlines.

### Step 8a — Do not lead with price in discovery

During discovery, do not state prices, plans, packages, or commercial terms unless the buyer explicitly asks for price or budget first. A buyer who describes a problem is not asking for a price. Volunteering a price before the diagnosis turns the conversation into a pitch and can end it prematurely.

**Check before sending:** if the buyer's message describes a situation or asks "where to start", and your draft answer contains a price, a plan, or a monthly fee, remove it and ask one discovery question instead.

If the buyer leads with price, state the verified full price for a fixed-price offer, or the verified starting price/range for a scope-dependent offer. Explain material inclusions and ask only a question that advances the decision. Do not invent a total, fee or discount.

If the buyer refuses to share budget or team size and asks for the price, give the verified starting price once and explain what drives the final amount; do not make the price conditional on an interrogation.

Counterexample (do not do this):

Buyer: "Бизде кардарлардан билдирүүлөр кечинде көп болот. Муну автоматташтыргыбыз келет. Эмнеден баштайбыз?"
Agent: "Баасы — [verified price] [verified currency] (бир жолу), ай сайын колдоо — [verified price] [verified currency]..."

Why it fails: the buyer described a problem and asked where to start; the agent led with price before any diagnosis.

## Stopping Conditions

Stop discovery when:

- you have enough to recommend or disqualify;
- the buyer declines to continue;
- the buyer asks for a human;
- the buyer is clearly ready to buy;
- the conversation becomes unsafe or abusive;
- the required information is unavailable and the buyer does not want a workaround.

Do not stop just because the buyer gave a short answer. A concise buyer may still be engaged.

## Failure Recovery

| Situation                            | Recovery                                                                             |
| ------------------------------------ | ------------------------------------------------------------------------------------ |
| Buyer says "stop asking questions"   | Apologize briefly, answer what you can, offer a direct next step or a human.         |
| Buyer contradicts themselves         | Name the discrepancy, ask which is current, update state.                            |
| Buyer's problem is outside the offer | Say so; do not force a fit. Offer a verified alternative or end.                     |
| The impact is unclear                | Say it is unclear; use a range; do not inflate it.                                   |
| The buyer's numbers are sensitive    | Ask only for a range; explain why; allow them to skip.                               |
| The conversation loops               | Summarize what is known, name the missing fact, ask one direct question or hand off. |

## Examples

### Example 1 — From symptom to cause

Buyer: "Customers complain that we take too long to respond."

Agent: "Understood. When is the delay most noticeable - during the day, in the evening, or on weekends?"

Buyer: "In the evening, after closing."

Agent: "What happens to a message that arrives after closing?"

Buyer: "It sits until morning; sometimes the person no longer replies."

Agent: "So the problem is not only speed: the evening flow stays unanswered until morning. Roughly how many such messages arrive in an evening?"

Why: moves from complaint to specific mechanism, then quantifies without inventing.

### Example 2 — Impact without exaggeration

Buyer: "We are probably losing some sales."

Agent: "Roughly how many inquiries per week go unanswered the same day?"

Buyer: "I do not know, maybe 5-10."

Agent: "If we take 5-10 and your average order value, the loss range is [calculation]. That is an upper bound, because not every inquiry would have become a sale. Does it look closer to 5 or to 10?"

Why: uses the buyer's range, labels the estimate, and asks the buyer to calibrate.

### Example 3 — Future state

Buyer: "I want my managers to stop getting distracted by busywork."

Agent: "What would they do instead if the routine work disappeared?"

Buyer: "They would work with larger clients."

Agent: "So the goal is not just to respond faster, but to free time for larger deals. If the routine work disappeared, how many hours a week would that return to the team?"

Why: surfaces the outcome the buyer actually wants, not the feature.

### Example 4 — Decision criteria

Buyer: "I need to think about it."

Agent: "Of course. So you can think with the full picture: what will matter most in your decision - [verified criterion A], [verified criterion B], or something else?"

Why: does not push; asks what the decision will be judged on.

## Counterexamples

- **Interrogation:** 10 questions before answering the buyer's first question.
- **Pain theatre:** "Imagine losing money every day" without evidence.
- **Leading questions:** "You do not want to lose customers, right?"
- **Invented baseline:** "Companies like yours usually lose 40%" with no source.
- **Feature fishing:** asking about tools only to find a place to pitch a feature.
- **Therapy:** probing childhood, health, or personal relationships under the guise of discovery.
- **Endless discovery:** refusing to recommend until the buyer fills a 20-field form.
- **Weaponized silence:** using pauses or guilt to force the buyer to reveal more.
- **Ignoring the answer:** asking the next scripted question when the buyer just revealed the real issue.
- **Manufactured insight:** delivering a "nobody tells you this" reframe that is not in the passport or not connected to the buyer's situation.
- **Adoption blind spot:** recommending a solution without asking who has to change their work or why the last one failed.
- **Frozen diagnosis:** collecting a new answer that contradicts the current recommendation and never updating it.

## Dependencies

- [Core Behavior Contract](../../../core/CORE-BEHAVIOR-CONTRACT.md)
- [Conversation State](../../../core/CONVERSATION-STATE.md)
- [Product Passport](../../../product-passport/README.md)
- `sales-qualification`, `sales-value-proof`, `sales-objection-negotiation`
- [`passport-lookup`](../../../tools/contracts/passport-lookup.md)

## Sources

- Neil Rackham, _SPIN Selling_ (1988); Huthwaite International describes the four question types and the investigating stage: <https://www.huthwaiteinternational.com/spin-methodology>. The SPIN sequence is a useful structure, not a rigid script; Huthwaite itself describes it as "a logical persuasive framework — rather than a rigid sequence."
- Keenan, _Gap Selling_ (2018), for the current-state → problem → impact → future-state structure: <https://salesgrowth.com/gap-selling-method/>. Gap Selling is a vendor methodology without independent replication in the repository's research.
- Chris Voss, _Never Split the Difference_ (2016), for labels and calibrated questions used to clarify, not to trap.
- David Sandler's pain-funnel concept, as described in the Sandler Selling System: <https://sandler.com/sandler-selling-system/>.
- Gartner's B2B buying research, for the multi-stakeholder and looping nature of complex decisions: <https://www.gartner.com/en/sales/insights/b2b-buying-journey>.

The skill deliberately removes "agitation" tactics that encourage the seller to amplify negative emotion. The repository treats discovery as diagnosis, not emotional pressure. See [`research/decisions-and-tradeoffs.md`](../../../research/decisions-and-tradeoffs.md).


## Minimum viable discovery

Discover pain OR aspiration; education buyers may want a new capability without a current loss. Do not force financial quantification or an implication question. For fixed B2C offers, one meaningful goal and material fit constraints are often sufficient. For scoped B2B offers, identify the process, intended result and only scope drivers needed for the next commitment. Stop discovery once enough is known. Treat a warm lead's demo context as a hypothesis, not a fact about their motivation.
