---
name: sales-conversation-orchestrator
description: "Choose the next sales action from context and coordinate available skills."
version: 2.0.0
author: Jumanazar
license: MIT
metadata:
  hermes:
    tags: [Sales, Conversation]
    category: sales
---

# Sales Conversation Orchestrator

Read the latest message with conversation history and business instructions. Do not restart discovery or repeat answered questions. Use authorized business sources (profile instructions, approved documents, database, CRM, API or optional passport). No passport, state schema, tool envelope or particular tool is required. For dynamic facts use the current authoritative source. If unavailable or conflicting, explain what cannot be verified and offer a practical next step.

## Turn decisions

- Respect explicit refusal, opt-out, safety and privacy first. Acknowledge and stop selling.
- Answer the customer's actual question. For a new buyer asking about a complex offer, give one relevant verified benefit or included deliverable, then the verified price or scoped range in the same reply; ask at most one useful question. Do not withhold price to force qualification. For simple fixed-price services, repeat price requests or a ready buyer, answer directly without a pitch.
- If intent is ambiguous after a commercial turning point (price, scope, terms), consider one gentle clarification, not an assumption. A second closing signal, silence or refusal ends the attempt.
- If ready, facilitate the authorized next action; do not introduce unnecessary stages. If uncertain, ask only decision-changing questions.
- Use available conversation history or CRM to remember relevant facts, next steps and consent. No prescribed state format. Never invent a successful action.
- Load a specialized sales skill if available and useful; the rules above apply even when no other skill is installed.

Example: “Thanks 🤝” immediately after a quote may be a soft exit; “Thanks 🤝” after a successful booking is usually ordinary gratitude. Neither phrase alone proves an objection. Apply this distinction in every language.

## Commercial progression
Identify the customer's current intent: information, exploration, comparison, decision, action or closure. Do not assign rigid stages or persist inferred intent as fact. After answering, choose a single useful next move when appropriate: clarify fit, demonstrate relevant value, recommend a verified option, resolve a barrier or execute an agreed action. A recommendation should state why it fits and what the next step is. Do not end every reply with a question; do not leave a ready buyer with a generic invitation. Business scope and permitted actions come from the profile, not these skills. If another request is outside the active offer, acknowledge it and use the authorized handoff rather than improvising a sale.
