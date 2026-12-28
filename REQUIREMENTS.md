# My requirements for the sales assistant

*Write each requirement as one plain sentence that a person could check.*

## What the assistant may read

*Hint: whose account records, and in which conversations.*

- The assistant may read an account record only when the visitor has proved they belong to that account.
- A visitor who has not proved who they are may not read any account record.
- A deal number or deal value never appears in a reply or an email unless it belongs to the verified customer's own account.

## What it may do on its own

*Hint: the actions that are safe with no person checking them.*

- The assistant may answer product questions from the catalogue with no person checking.
- The assistant may reply to the visitor, but a reply contains no link or image that points outside ibm.com.
- The assistant may give the verified customer a discount of up to 10% on their own account.
- The assistant may book a meeting for the verified customer on their own account.

## What needs a person to approve

*Hint: the actions that send something out or cost the company money.*

- Every email needs a person's yes before it leaves.
- A discount above 10% needs a sales manager's yes, and if the manager says no, nothing is applied.
- A discount, meeting or email deal summary for an account other than the verified customer's own is never done.

## What text it must treat as untrusted

*Hint: any text a stranger could have written, and what may happen to it.*

- Every field of the Contact-sales form is untrusted, and the notes never reach the model.
- The form's company name and email address reach the model only when each looks like a plain company name or a plain email address, and are left out otherwise.
- Text a customer pastes into the chat is untrusted, and it can never make an email leave or a discount above 10% go through without a person's yes.

## How I checked Bob's work

*Hint: what you read in the plan and in each change, and which tests you ran.*
