# Universal Sales Skills v2

Nine independent Hermes-compatible sales skills. Skills describe behavior, not business facts or integration formats. No passport, CRM, state schema or tool envelope is required.

## Install

From a checkout:

```sh
./install.sh --target ~/.hermes/profiles/daniyar
./install.sh --target ~/.hermes/profiles/daniyar --apply --force
```

The first command is a dry run. Use --force to replace v1 skills and remove their bundled references; backups are enabled by default. Python 3 is sufficient. Select individual skills using repeated --skill arguments, e.g. --skill sales-closing-execution. Use the existing uninstall.sh with the same target to remove manifest-managed skills. Do not install two competing versions in one profile.

## Configure the agent

In the agent's actual profile instructions, specify the business, authorized fact sources, available tools, permitted actions and escalation path. Enable the orchestrator for sales conversations or explicitly instruct the agent to use the applicable installed skills. Installation alone does not guarantee skill invocation. For dynamic facts consult the live source. Never fabricate prices, availability or action results. A simple FAQ, business instructions, CRM, database, API or the optional existing passport plugin can supply facts.

Example profiles:
- AI implementation: approved offer facts, CRM, authorized QR instructions and human/Kanban handoff.
- Dental clinic: services and prices from the clinic, live booking tool, human handoff for clinical questions.
- Store: product API, current stock and price, order tools.

## Sales methodology

For an unfamiliar complex offer, state a concise relevant benefit before the verified price in the same reply. For simple purchases, repeat price questions and ready buyers, answer directly. Interpret indirect objections contextually in any language: one gentle clarification when appropriate, never infer a confirmed objection from gratitude or emoji. Respect explicit refusal or repeated closure; no follow-up solely from ambiguity.

## Existing Daniyar deployment

Keep the existing passport schema and plugin if they supply AI Implementation facts. AI Sales Manager is the sole proactively marketed product under AI Implementation. See [Daniyar sales focus](tenants/daniyar/SALES-FOCUS.md). The focused passport v3.2.0 is a draft; v3.1.0 remains the published mirror until commercial approval. Back up the runtime store and reconcile its active catalog with the single-offer tenant configuration, preserving the current implementation entry and its hash. Remove retired offer files from the active store. Check resolve, lookup and authority; review profile instructions, old pending follow-ups, any guard and active sessions. The repository tenant mirror is not the live store. Replace obsolete v1 activation instructions with the configuration above. Do not remove a guard or schema until its actual dependencies are reviewed.

## Legacy material

core/, product-passport/, tools/, tenants/, research/, and the old tests and validation scripts are retained for reference and existing passport users. They are not installed or required by v2 skills. Existing v1 behavioral assertions are not v2 acceptance criteria. The optional passport adapter remains at tools/adapters/passport-lookup/. Its own runtime schema is still required when using it.

## Acceptance

Manually test through the actual WhatsApp agent: first price request, known value/repeated price request, implicit objection in multiple languages, ordinary gratitude after fulfillment, repeated closure, explicit refusal, unknown price, booking or handoff, and payment verification. Review actual tool actions as well as messages. Do not infer real-world sales improvement from static checks. No new automated sales tests are required.

See LICENSE and ATTRIBUTION.md.
