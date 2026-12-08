---
name: billit
description: "Operates Billit, the invoicing tool. Use when a supplier document is handed over to encode ('add this expense', or an invoice PDF or photo pasted with no instruction), on the quick-entry queue ('saisie rapide'), invoicing a client ('invoice September'), encoding hours on a project, putting a project on orders, linking bank payments to orders, or a failing `billit` command or Billit call."
---

# billit

Needs a Billit API key, one per account.

Every Billit act goes through the `billit` CLI; its `--help` carries each command's contract. A call no command covers → `billit api` or `billit portal`; a route that works and recurs becomes a command.

## The entity's own choices

- Invoice numbering and payment terms, which costs are re-invoiced, whether hours carry a description, what an order with no bank row means, whether its books read Billit's codes → as the project's instructions state them; none stated → ask the user.

## Category and VAT code

- The entity's books read Billit's codes → stop and ask the user how its books are kept.
- Two separate choices; settling one settles nothing about the other.
- A supplier's codes only prefill documents entered by hand; each order carries its own.
- VAT codes: Billit's cost-side and sales-side tables, indexed in `https://docs.billit.be/llms.txt`.
- The treatment a document is owed → research that case from the document and primary sources; one case's answer never becomes a rule.

## The plan

- Every write to Billit → read and check everything first, then show the user the whole plan, each write as its `--dry-run` prints it, and **wait for one OK**.

## Every figure comes from the page

- Read every document; Billit's pre-read of an upload is a guess, never a value.

## A supplier document

1. The page: supplier and VAT number, number and date, amount before VAT, VAT, total, amount actually charged, addressee. Done when the amounts add up and it is addressed to the entity with its VAT number; otherwise tell the user what is off. A credit note or a replacement invoice → ask which order it cancels or replaces.
2. The supplier: found by VAT number or name; not found → the plan creates it.
3. Category and VAT code: what the supplier's recent orders carry. A new supplier, a history that disagrees, or a treatment not yet placed → per "Category and VAT code", flagged in the report. A charge mixed with an asset → ask.
4. The project: the page, a note on it, or the user's words name one of the account's projects → the order carries it.
5. The payment: the unassigned bank row with the amount charged and the supplier's or shop's name; several → show them; none → as the entity's choices state it.
6. The plan: the order, its project, its payment, and its queue tile cleared when it came from the queue.

Report: the entity, then per order its id and number, supplier, category, VAT code, project, the three amounts, the bank row or its absence; apart, what the user still has to answer.

## The quick-entry queue

- Every queued document as a supplier document, grouped by supplier (same name and VAT number) so each group settles supplier, category and VAT code once; one plan for the whole queue. An invalid document stays queued.

Report: one row per document; apart, the documents left queued and why.

## Bank payments

1. Billit's reconciliation sorts the unassigned rows: unique, ambiguous, none.
2. A unique match whose order names a project in its title and carries none → the plan puts it on that project.
3. Ambiguous → show the rows and their orders. A row with no order → one line to the user on what it looks like. An order with no row → as the entity's choices state it.

Report: one row per link (row, order, amount, project); apart, the rows and orders left open.

## A client's invoice for a period

1. Layout: the client's last invoice (lines, rate, units, VAT code, payment method); none → ask.
2. Hours: one line per day of the period's time on the client's project, in that layout.
3. Expenses: the period's cost orders the entity re-invoices, one line per label.
4. A discount the user grants → one negative line; the hours stay as worked.
5. A draft for the period → the plan adds the lines to it; none → the plan creates the invoice, numbered after the highest sales invoice, due per the payment terms; tell the user Billit's own counter was not checked.

Report: the entity, number, id, dates, hours, discount, expenses, total, `https://my.billit.be/Order/Income/Invoice/<id>/EditOrder`, and that it is unsent.

## A month of hours

1. What the month already holds on the project.
2. Each day is the sum of its segments, never the total written beside them; the two disagree → ask.
3. A blank day gets nothing; a day already holding hours on the project is left out and named. A description only when the entity's choices allow one.

Done when the count and the hours read back match what was added.
