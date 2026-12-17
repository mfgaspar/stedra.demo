# todo-lite

People want a tiny to-do list on a simple HTML page, without an app or an account.
Today they use a notes app or a paper list. Those options are easy to start, but entries can be lost or overlooked. The page gives one person a small, persistent list on their own laptop.

- Users: one person, on their own laptop.
- It should be a one html page, no aditional JS files or CSS
- Entering text creates an entry.
- Removing an entry deletes it and renumbers the remaining entries.
- Data entries are kept in browser localStorage for that page only
- no personall data will be used
- If browser storage is unavailable or contains invalid data, show an error and do not overwrite the stored data.
- The page works in current Chrome, Firefoxn, Edge, exclude Safari.
- Each user interaction has an automated test.
- Done means a person can add an entry, remove an entry, and reload the page without losing the entries.
- Follow the application design guidelines in [design.md](./brand/design.md).
- Out of scope: due dates, priorities, sync, an API, a network service, accounts.
