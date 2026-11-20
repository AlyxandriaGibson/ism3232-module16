# Capstone Proposal: Crestview Campus Bookstore
Author: Alyxandria Gibson

## The business

## Who uses it
The Chat: Customers. The Staff Tab: Staff.

## Tables
orders: order_id TEXT PRIMARY KEY, student TEXT NOT NULL, title TEXT NOT NULL, status TEXT NOT NULL, pickup_desk TEXT NOT NULL
textbooks: title TEXT PRIMARY KEY, course TEXT NOT NULL, price REAL NOT NULL, stock INTEGER NOT NULL

## Lookup tools (at least two)

## Change tool (at least one)

## Handoff rule
Words: financial aid, payment

## Data it never stores
Student ID numbers.

## Instructions draft

## Five sample conversations

## Out of scope (at least two)

## Checklist
- [] 1. One business. The chat serves customers or staff; the Staff tab always serves staff.
- [] 2. At least two business tables plus a change_requests table.
- [] 3. At least two lookup tools. They only read, and they check their arguments.
- [] 4. At least one change tool. It only files a request; staff approve or reject it on the Staff tab, and approving applies the change.
- [] 5. At least one handoff rule in code that runs before the model, with the reason given in the README.
- [X] 6. One kind of sensitive data the app never stores and never sends to the model.
- [] 7. Instructions that carry the business's facts and include "only state facts that appear in these instructions".
- [] 8. Five sample conversations, which become the Week 16 evaluation cases.