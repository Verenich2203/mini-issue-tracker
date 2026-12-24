# Mini Issue Tracker: approved low-fidelity design brief v1.0

Sources: S1 = SD_Spec.docx; approved design decisions D-01 to D-08 (24.12.2026).

## Purpose and scope

Internal desktop web issue tracker for one small team. Include US-01 to US-08 only: create, view, assign, prioritize, track status, comment and view important issues that are not closed. Sample users: Member A, Member B, Lead. They are fictional. Assignee is a relationship to one issue, not a system role.

## Design constraints

- Editable native Figma layers on one page. Grayscale, low-fidelity, Auto Layout, reusable local components.
- Screen IDs stay in frame names.
- Review notes and source references stay outside product frames, in REF-01.
- No decorative icons and no empty square placeholders.
- Use canonical frames and compact state examples, not one screen per role and status.

## S-01 Authentication boundary [BR-01; D-02]

A neutral block labeled "Authentication entry: mechanism TBD". No fields, no login method. The demo starts from S-02 as an authenticated user.

## S-02 Issues List [US-02; US-05; US-08; D-01]

Header: Issues List and Create Issue. Tabs: All Issues, Important Issues. Row: ID, Title, Status, Priority, Assignee if assigned. A row opens details.

States of one product screen: S-02-A All Issues, S-02-B Important Issues, S-02-C Empty (zero registered issues).

Important = (priority is High or Critical) AND status != Closed [AC-08.1 to AC-08.4; BR-09.1].

## M-01 Create Issue overlay [US-01; D-01; D-04]

Inputs: Title (required), Description (required, multiline). Actions: Create, Cancel.

After success: generated ID, Open, Not Set, Unassigned, current user as author, creation time. These values are not inputs.

Examples: default, both fields missing, missing Title, missing Description, filled. Messages: "Title is required" [S1 Gherkin], "Description is required" (working copy). Invalid submission creates nothing.

## S-03 Issue Details [US-02 to US-07]

Show ID, Title, Description, Status, Priority, Assignee, Author, Created at, and Return to Issues List. Canonical example: Lead viewing ISS-003 assigned to Member A.

| Control | Enabled for | Options |
|---|---|---|
| Assignee | Lead [US-03; D-04] | Member A, Member B, Lead |
| Priority | Lead [BR-06; AC-04.2] | Low, Normal, High, Critical |
| Status | current assignee only, also when the user is Lead [AC-07.4] | allowed next statuses |

Every control has its own Apply action; the result stays on S-03 [D-06]. Controls not available to the user are disabled, not hidden [D-05]. Not Set and Unassigned show an absent value; Not Set is not selectable [BR-04; BR-05; D-03].

Allowed transitions [BR-08.1]: Open -> In Progress; In Progress -> Resolved; Resolved -> In Progress; Resolved -> Closed. Closed has no next status. Without an assignee nobody can change status. Closed does not disable comments or priority.

Comments: input, Add Comment, entries with text, author and date/time. Examples: ready, validation (nothing created), saved, save failed (error, no saved entry) [AC-06.1 to AC-06.5].

## REF-01 state reference, outside product frames

Permission table, transition table, Important examples, four role/assignee contexts, four status examples with valid destinations only, four comment states.

## Navigation intent [D-01; D-02; D-07; D-08]

- Tabs switch list states. A row opens S-03 of the same issue.
- Create Issue opens M-01. Cancel returns to the calling state.
- Successful Create opens the prepared S-03.
- Return restores the previous list tab.
- Assignment, priority, status and comments stay on S-03.

## Sample data

| ID | Status | Priority | Assignee | Important |
|---|---|---|---|---|
| ISS-001 | Open | Critical | Member A | yes |
| ISS-002 | In Progress | High | Member B | yes |
| ISS-003 | Resolved | High | Member A | yes |
| ISS-004 | Closed | Critical | Member B | no |
| ISS-005 | Open | Normal | unassigned | no |
| ISS-006 | Open | Not Set | unassigned | no |
| ISS-007 | Resolved | Critical | Lead | yes |
| ISS-008 | In Progress | Low | Member A | no |

The same ID has the same data in every list state. ISS-009 is the prepared result of Create: Open, Not Set, unassigned, author Lead.

## Exclusions

Editing title or description after creation, deletion, attachments, AI features, dashboards, notifications, search, sorting, pagination, user administration, change history, several assignees, extra statuses or priorities, login method, row selection, bulk actions, branding. No separate screens for assignment, priority, status, comments or Important Issues.

## Acceptance checklist

- [ ] All fields of AC-02.2 and AC-02.4 are present.
- [ ] M-01 has only Title and Description.
- [ ] Lead who is not the assignee cannot change status.
- [ ] Only four transitions are offered.
- [ ] Important shows ISS-001, ISS-002, ISS-003, ISS-007 only.
- [ ] All comment states and the empty list are shown.
- [ ] Notes are outside product frames; nothing from Exclusions is present.

A static wireframe does not prove authentication, server permissions, saved data, response time, HTTPS or backup.
