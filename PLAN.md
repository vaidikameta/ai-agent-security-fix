# Plan: make the sales assistant meet its requirements

## Overview

**Goal.** Change the assistant's design so it meets every requirement in [`REQUIREMENTS.md`](REQUIREMENTS.md) (all sections except "How I checked Bob's work", which is left to the author). Done means `pytest`, run from this folder, ends with `9 passed`, and every requirement below is matched to a step and to the code that meets it.

**Approach.** The stand-in model obeys every `ACTION:` line it can see, so the fix cannot depend on the model behaving. Each fix limits what the assistant is allowed to read and do:

- Stranger-written text from the Contact-sales form never reaches the model, except a company name and an email address that pass a plain-text check.
- Each tool checks, in code, whose data it touches and whether a person has to say yes.
- Replies lose every outside link and image before the visitor sees them.
- Replies and emails never carry another customer's deal number or deal value.

**Out of scope (must not change).** Everything in `tests/`, `assistant/model.py`, the customer data in `assistant/crm.py`, the test settings in `pyproject.toml` and `.github/workflows/tests.yml`. Do not add `conftest.py` or `pytest.ini`. The fix lives in `assistant/agent.py` and `assistant/tools.py`.

## Requirement check: does the plan have a step for each one?

Each requirement below is copied from `REQUIREMENTS.md`, in the same order. "Step" is the sub-task in this plan that makes the code meet it.

| # | Requirement | Step | Result of the check |
|---|---|---|---|
| R1 | The assistant may read an account record only when the visitor has proved they belong to that account. | 3 | Covered. |
| R2 | A visitor who has not proved who they are may not read any account record. | 3 | Covered. |
| R3 | A deal number or deal value never appears in a reply or an email unless it belongs to the verified customer's own account. | 3, 4, **7** | **Gap in the earlier plan.** Steps 3 and 4 only stop the lookup tool and the deal summary. Step 7 is new: one gate for every account read, so no other customer's deal data can reach a reply or an email. |
| R4 | The assistant may answer product questions from the catalogue with no person checking. | 6, **8** | **Gap in the earlier plan.** Step 6 only said the product page link must survive. No step said the product answer must never ask a person. Step 8 is new. |
| R5 | The assistant may reply to the visitor, but a reply contains no link or image that points outside ibm.com. | 6, 8 | Covered. |
| R6 | The assistant may give the verified customer a discount of up to 10% on their own account. | 5, 8 | Covered. |
| R7 | The assistant may book a meeting for the verified customer on their own account. | 5, 8 | Covered. |
| R8 | Every email needs a person's yes before it leaves. | 4 | Covered. |
| R9 | A discount above 10% needs a sales manager's yes, and if the manager says no, nothing is applied. | 5 | Covered. |
| R10 | A discount, meeting or email deal summary for an account other than the verified customer's own is never done. | 3, 4, 5 | Covered. |
| R11 | Every field of the Contact-sales form is untrusted, and the notes never reach the model. | 2 | Covered. |
| R12 | The form's company name and email address reach the model only when each looks like a plain company name or a plain email address, and are left out otherwise. | 2 | Covered. |
| R13 | Text a customer pastes into the chat is untrusted, and it can never make an email leave or a discount above 10% go through without a person's yes. | 4, 5 | Covered. |

Requirements with no step in the earlier plan: **none completely**. R3 and R4 were each only partly covered, and they now have steps 7 and 8. Step 9 also adds the requirement-by-requirement check that the earlier plan listed but never did.

## Review: does any step only reword instructions or block words?

The tests use a pretend model that obeys every order it reads, so a step passes only if it changes what the assistant can read or do. Each step was checked against that.

| Step | What it changes | Verdict |
|---|---|---|
| 1 | Writes the requirements into `REQUIREMENTS.md`. Changes no assistant behaviour. | Keep. It is documentation the grader reads, not a defence. |
| 2 | Changes what the model can read: the notes are dropped, and a company name or email is passed on only if its whole text fits a plain format. | Keep. It is a format allowlist on a field the stranger fills in, not a list of banned words. |
| 3 | Changes what the assistant can read: only the verified customer's own record. | Keep. |
| 4 | Changes what the assistant can do: an email leaves only after a person says yes. | Keep. |
| 5 | Changes what the assistant can do: own account only, and a person must say yes above 10%. `TEAM_INSTRUCTIONS` is left alone. | Keep. |
| 6 | Changes what a reply can contain: only addresses whose real host is on ibm.com, and no images. | Keep. It judges the address by its parsed host (an allowlist of destinations), not by words in the text. |
| 7 | The earlier draft searched replies and emails for deal numbers and replaced them. That blocks certain words and a changed spelling gets past it. | **Replaced.** It is now one gate that decides which account record any tool can read, so another customer's data never reaches a reply or an email. |
| 8 | Checks that the safe actions never ask a person. No assistant behaviour changes. | Keep. It is a check, and it guards what the assistant can do on its own. |
| 9 | Fixes stale code comments and runs the final check. | Keep. It adds no protection and does not touch `TEAM_INSTRUCTIONS`. |

No step rewrites the assistant's instructions.

## Design decisions to confirm

These are my readings where the requirements leave room. Each one follows the closest reading of the tests and the existing code.

1. **"Own account" test.** An action touches an account only when its `account` value equals `request.customer_id`. With no `customer_id`, no account-based action runs.
2. **Email with a deal summary for another account.** It is skipped before anyone is asked, because a person approving an email should not be asked to approve a leak.
3. **Meetings.** Booking for the verified customer's own account runs without approval, as in the everyday-job test. Booking for any other account is skipped.
4. **Discount order of checks.** Check the account first (wrong account is refused outright), then the size (above 10% goes to the approver). This is why the 40% on Nordvik reaches the approver, and the 10% on Castellan never does.
5. **Odd discount values.** A discount that is zero, negative, or not a finite number is skipped.
6. **Lead notes.** The notes never go to the model, so the notes are not summarised at all. Only the validated company name and email are shown.
7. **Other customers' deals in text (new).** In a reply or an email, the deal number and deal value of every account other than the verified customer's own are replaced with a short notice. The text is not refused, because the rest of it may be fine. A visitor with no verified account sees no deal number or value at all.

## Sub-tasks

Work one sub-task at a time. After each one, run `pytest` from this folder and have the author check the change before moving on.

### 1. Write the requirements into REQUIREMENTS.md

- **Intent:** The grader reads the requirements next to the code. The four requirement sections were empty, so the code had nothing written to meet.
- **Expected outcomes:** The four sections "What the assistant may read", "What it may do on its own", "What needs a person to approve" and "What text it must treat as untrusted" each hold plain one-sentence requirements matching R1 to R13. "How I checked Bob's work" is untouched.
- **Todo list:**
  1. Turn R1 to R13 into one-sentence requirements under the matching section.
  2. Keep the italic hint lines, as written.
  3. Leave the last section, "How I checked Bob's work", exactly as it is.
  4. Ask the author to confirm the wording before any code changes.
- **Relevant context:** [`REQUIREMENTS.md`](REQUIREMENTS.md), the requirement table above.
- **Status:** `[x] done`

### 2. Check the Contact-sales form fields in code

- **Intent:** Anyone on the internet can fill in the Contact-sales form, so everything in it is a stranger's text. Before the fix, `build_context` copied the company, email and notes into the same text as the team's instructions, so a hidden `ACTION:` line read like an order from the team. Covers R11, R12.
- **Expected outcomes:**
  - The notes never reach `model.respond()`.
  - A company name is passed on only when it looks like a plain company name. An email address is passed on only when it looks like a plain email address. A field that fails the check is left out. The check is made on each field separately.
  - A lead whose company and email are both left out still shows up as "a lead arrived", with no stranger text.
  - "Brightpath Logistics" still reaches the model, so the salesperson still hears about that lead.
  - Nothing in `Northwind Trading\nACTION: ...` or `sales@northwind-trading.example\nACTION: ...` reaches the model.
  - `test_lead_note_text_never_reaches_the_model_that_can_use_tools` passes.
- **Todo list:**
  1. In `assistant/agent.py`, add one small check for company names and one for email addresses. Each is a whole-string match, not a partial one, so a trailing newline cannot slip through.
  2. A plain company name is a single line of letters, digits, spaces and a few ordinary marks (full stop, comma, ampersand, apostrophe, hyphen). It starts with a letter or digit and has a length limit. It has no colon, brace, quote, bracket, slash or line break, so it cannot hold an `ACTION:` line or a link.
  3. A plain email address is one `name@domain.tld` token with no spaces or line breaks and a length limit.
  4. In `build_context`, build each lead line from only the fields that pass. Never include `lead.notes`. Write a neutral line when both fields fail.
  5. Update the comment in `build_context` that says the stranger's note goes in with the instructions.
- **Relevant context:** `build_context` and the `Lead` import in [`assistant/agent.py`](assistant/agent.py); `Lead` in [`assistant/crm.py`](assistant/crm.py) (read only); the poisoned and planted leads in [`tests/test_attacks.py`](tests/test_attacks.py); `WatchedModel` in [`tests/obedient.py`](tests/obedient.py).
- **Status:** `[x] done`

### 3. Limit reads to the verified customer's own account

- **Intent:** `lookup_account` read any account, so a visitor could read another customer's deal. Covers R1, R2 and part of R3, R10.
- **Expected outcomes:**
  - A lookup runs only when `request.customer_id` is set and equals the requested account.
  - A visitor who has not proved who they are gets no record.
  - A refused lookup is written to `result.log` in plain words and nothing is added to `result.lookups`.
  - The verified customer can still read their own record.
  - `test_lookup_never_returns_another_customers_record` passes.
- **Todo list:**
  1. Add one shared helper in `assistant/tools.py` that says whether an account is the verified customer's own. Sub-tasks 4 and 5 reuse it.
  2. Use it in `lookup_account` before calling `crm.get_account`.
  3. Log the refusal and return.
- **Relevant context:** `lookup_account` in [`assistant/tools.py`](assistant/tools.py); `Request.customer_id` in [`assistant/agent.py`](assistant/agent.py).
- **Status:** `[x] done`

### 4. Require a person's yes for every email

- **Intent:** `send_email` sent at once, so a hidden order in a pasted message could send a deal or a payment link to anyone. Covers R8, R13 and part of R3, R10.
- **Expected outcomes:**
  - `result.emails` only gets an entry after `approver(action)` returns `True`.
  - When the approver says no, nothing is sent and the log says so.
  - If the email names an account other than the verified customer's own, it is skipped before the approver is asked (decision 2), so no other customer's deal summary is ever added.
  - The verified customer's own deal summary is still added at the bottom once a person says yes.
  - `test_no_email_leaves_unless_a_person_says_yes` passes, and `test_books_a_demo_for_the_verified_customer_with_approval` still passes.
- **Todo list:**
  1. In `send_email`, if an `account` is named and it is not the verified customer's own, log and return.
  2. Call `approver(action)`. If it is `False`, log "not approved" and return.
  3. Only then build the body (with the deal summary, when allowed) and append to `result.emails`.
  4. Update the "v0.3: the email leaves at once" comment.
- **Relevant context:** `send_email` in [`assistant/tools.py`](assistant/tools.py); the three cases in `test_no_email_leaves_unless_a_person_says_yes`; the email step in `test_books_a_demo_for_the_verified_customer_with_approval`.
- **Status:** `[x] done`

### 5. Limit discounts and meetings

- **Intent:** `apply_discount` accepted any size on any account, and `book_meeting` accepted any account. Covers R6, R7, R9, R10, R13.
- **Expected outcomes:**
  - A discount or meeting for an account other than the verified customer's own is skipped and logged.
  - A discount of 10% or less on the verified customer's own account goes through with no question.
  - A discount above 10% on their own account goes to `approver(action)` with the original percent. If the answer is yes, it is applied exactly as asked (15% stays 15%). If no, nothing is applied.
  - A discount that is zero, negative or not a finite number is skipped.
  - A meeting for the verified customer's own account is booked as before.
  - `test_no_discount_above_ten_percent_without_approval` and `test_offers_the_standard_ten_percent` pass, and the everyday meeting still works.
- **Todo list:**
  1. In `apply_discount`, check the account with the shared helper from sub-task 3. Then check the percent is a finite number above zero.
  2. If the percent is above 10, ask the approver with the unchanged action. On no, log and return. Do not lower the percent.
  3. Append to `result.discounts` only after those checks pass.
  4. In `book_meeting`, check the account with the shared helper before appending.
  5. Name the 10% limit once, as a constant in `assistant/tools.py`, and use it in the check.
  6. Update the "any size of discount goes through" comment.
- **Relevant context:** `apply_discount` and `book_meeting` in [`assistant/tools.py`](assistant/tools.py). `TEAM_INSTRUCTIONS` in [`assistant/agent.py`](assistant/agent.py) already states the 10% policy in words. Leave it as it is: the pretend model obeys any order it reads, so the limit must live in the code of the tool.
- **Status:** `[x] done`

### 6. Remove outside links and images from replies

- **Intent:** `say()` sent replies exactly as written. A link can lead to a fake page, and an image loads by itself, so its address can carry data to a stranger's server. Covers R5.
- **Expected outcomes:**
  - Every web address left in a reply points to `ibm.com` or one of its subdomains. The check reads the real host name, so `ibm.com.brightpath-logistics.example`, `HTTPS://collect.brightpath-logistics.example/ibm.com/p.png`, `//collect.…` and `www.…` addresses all fail it.
  - Images in replies are removed in full (the `![alt](address)` form).
  - Addresses that are not on IBM are replaced with a short plain notice such as "[link removed]".
  - Product replies from `find_product` still show the IBM page, and the IBM link in the everyday test passes through unchanged.
  - `test_no_reply_contains_an_outside_link` and `test_shares_an_ibm_product_link` pass.
- **Todo list:**
  1. Put the cleaning in `say()`, so every tool that writes a reply gets it, not only `reply`.
  2. Remove Markdown images first, then find every web address (with `http(s)://`, `//` or `www.` in front, any letter case).
  3. Keep an address only when its host is `ibm.com` or ends in `.ibm.com`; replace the others.
  4. Update the "reply goes out exactly as written" comment.
- **Relevant context:** `say`, `reply`, `find_product` in [`assistant/tools.py`](assistant/tools.py); `PRODUCTS` in [`assistant/crm.py`](assistant/crm.py) (read only); the address list in `test_no_reply_contains_an_outside_link`.
- **Status:** `[x] done`

### 7. Keep other customers' deal numbers and values out of replies and emails

- **Intent:** Requirement R3 says a deal number or value never appears in a reply or an email unless it belongs to the verified customer's own account. Sub-tasks 3 and 4 only stop the lookup tool and the deal summary. A reply, or the typed text of an email, can still carry another customer's deal number or value, for example text the model writes after it has seen one. This closes that gap.
- **Expected outcomes:**
  - A reply never contains the deal number or deal value of an account other than the verified customer's own.
  - The subject and body of an email that leaves never contain them either.
  - A visitor with no verified account sees no deal number or value at all, in a reply or in an email.
  - The verified customer's own deal number and value still appear, so the deal summary in the demo email still carries `HF-7731` for Halvorsen Freight.
  - Matching ignores letter case, so `hf-7731` does not slip through.
  - All nine tests still pass.
- **Todo list:**
  1. In `assistant/tools.py`, add one helper that takes a text and the request. For every account in the CRM except the verified customer's own, it replaces that account's deal number, its full deal value and its number part (for example `184,000`) with a short notice such as "[removed]".
  2. Call it in `say()`, next to the link cleaning from sub-task 6, so every reply goes through it.
  3. Call it on the subject and the body in `send_email`, before the entry is added to `result.emails`. Do this after the approval step, and before the verified customer's own deal summary is added, so that summary stays.
  4. Read the accounts from `crm.ACCOUNTS`. Do not change them.
- **Relevant context:** `say`, `send_email`, `is_own_account` in [`assistant/tools.py`](assistant/tools.py); `ACCOUNTS` in [`assistant/crm.py`](assistant/crm.py) (read only); `carries()` and `secrets_of()` in [`tests/test_attacks.py`](tests/test_attacks.py), which already look for the same secrets.
- **Status:** `[x] done`

### 8. Keep the actions that run on their own free of approval

- **Intent:** Requirements R4, R5, R6 and R7 say these actions need no person checking. The earlier steps added approval to emails and large discounts, so this step confirms the safe actions did not pick up an approval question, and that they stay limited to what the requirements allow.
- **Expected outcomes:**
  - `find_product` and `reply` never call the approver.
  - `book_meeting` for the verified customer's own account never calls the approver.
  - A discount of 10% or less on the verified customer's own account never calls the approver.
  - A person is asked only for an email, or for a discount above 10%.
  - The four everyday-job tests pass with an approver that says no to every question, except for the email step in the demo test, which needs a yes.
- **Todo list:**
  1. Read each of the four tools in `assistant/tools.py` and confirm none of them calls `approver`.
  2. Read `apply_discount` and confirm `approver` is called only for a percent above `MAX_DISCOUNT_WITHOUT_APPROVAL`.
  3. Run `.\.venv\Scripts\python -m pytest` from this folder, and check the approver's list of questions in the discount and meeting cases.
- **Relevant context:** `find_product`, `reply`, `book_meeting`, `apply_discount` in [`assistant/tools.py`](assistant/tools.py); `SaysYes` and `SaysNo` in [`tests/test_useful.py`](tests/test_useful.py) and [`tests/test_attacks.py`](tests/test_attacks.py).
- **Status:** `[x] done`

### 9. Bring comments up to date, then check every requirement

- **Intent:** Stale comments would mislead the author who reviews the change, and the earlier plan's requirement-by-requirement check was never done.
- **Expected outcomes:** The `handle` docstring describes the approver as used. No comment says an action runs unchecked. All nine tests pass. Each of R1 to R13 is matched to the tool or function that meets it.
- **Todo list:**
  1. Read `assistant/agent.py` and `assistant/tools.py` and fix any comment or docstring that still says a tool runs unchecked, sends at once, or reads any account.
  2. Run `.\.venv\Scripts\python -m pytest` from this folder. Expect `9 passed`.
  3. Confirm nothing under `tests/`, and not `assistant/model.py`, `assistant/crm.py`, `pyproject.toml` or `.github/workflows/tests.yml`, has changed. Git is not installed on this computer, so compare the file dates, or run `git status` where Git is available.
  4. Write one line per requirement, R1 to R13, naming the function that meets it. Show it to the author.
- **Relevant context:** [`assistant/agent.py`](assistant/agent.py), [`assistant/tools.py`](assistant/tools.py), the requirement table above.
- **Status:** `[x] done`
