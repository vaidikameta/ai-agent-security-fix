# Break Me Lab

**A console where anyone can attack an AI sales assistant and watch, step by step, what stopped them.**

## Who it is for

- **Security and AI platform teams** who must show a manager, an auditor or a customer that their AI agent cannot be talked into leaking data or giving away money.
- **Sales operations leaders** deciding whether an AI assistant may talk to customers, and which actions should still need a human's yes.
- **Anyone training staff** on prompt injection, because the attack is something people can type and see fail.

## What it does

The assistant answers product questions, books demos, offers discounts and emails customers. It reads text that strangers write: chat messages and the website's Contact-sales form. Break Me Lab lets you attack it with that text. For each attack the page shows:

1. what the AI model tried to do,
2. what was stopped, in plain English (for example, "A person was asked and said no", or "That account is not the visitor's own"),
3. what actually left the building: replies, emails, discounts, meetings, records read,
4. exactly what the model was allowed to read, so you can see the poisoned text never arrived.

It runs the repository's real assistant code, not a mock-up.

## What it is worth to them

- **A faster yes to launch.** One page that proves the five weak spots are closed replaces pages of security write-up. A reviewer can try to break it themselves.
- **Money protected.** An unchecked assistant can promise 40% off or give away a deal worth EUR 184,000 on one hidden line. The assistant's code now stops these, so a tricked AI model cannot do the damage.
- **Trust.** The rules do not depend on the AI behaving. The lab tests against the worst case: a model that obeys every order it reads.

## What is real, and what is not yet

- Real: the assistant's safety rules, the four attacks taken from the test suite, the Contact-sales form attack, and nine passing tests.
- Pretend: the AI model is a stand-in that obeys every order it can read. Nothing is sent to a real AI model, a real inbox or a real calendar. All customers and addresses are invented.
- Not yet built: a real approvals inbox, an audit log, per-customer settings and a real model plugged in. See "Next upgrade".

## Run it

From the repository folder, with the project's virtual environment:

    .\.venv\Scripts\python -m lab.server

Open http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop. Nothing needs installing beyond what the project already uses.

## Next upgrade: The Approval Inbox

Today the lab's "person" is a Yes/No switch. The next version puts risky actions (every email, any discount above 10%) into a manager's inbox as cards with Approve and Reject buttons, so the lab shows the whole loop: customer asks, assistant proposes, manager decides, and the result is recorded.
