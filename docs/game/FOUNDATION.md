# OLIVIA Global Game Foundation

Status: structural scaffold only. No game rules or gameplay logic are implemented here.

## Core boundary
- One global game across all Telegram groups and private chats where OLIVIA is available.
- One global player identity, balance, inventory, garage, records, and collection.
- Group and private-chat messages are entry points to the same global player/game data.
- The game engine works independently of OLIVIA's AI brain.
- The AI brain will be connected later through a defined interface. It must not own balances or decide transaction outcomes.

## Agreed game areas
- Global player profile and account.
- Economy and player-to-player transfers.
- Crime actions: /rob and /kill, based on the Baka-style concept. Exact formulas and timings are not yet specified.
- Bounty: a player-funded bounty deducts the chosen amount from the person placing it; the target does not pay. The reward is reserved for the eligible player who completes the target action.
- Automatic bounty at a high Wanted Level is desired; thresholds and funding rules remain undecided.
- One /ranking panel with two pages: Kill and Wanted. Separate /topkill and /topwanted commands are not planned.
- Shop with cars, bikes, gifts, limited items, and other item categories only when approved.
- Garage showing vehicles owned by the global player, with vehicle photos/videos and details.
- Inventory and Vault for owned items and special collections.
- Lottery concept shared by the user: a two-day round, /buy, /status, /winners, /game, owner /end, minimum three participants, one entry per player, and three prize positions. Exact adoption and economic values remain to be confirmed.

## Telegram delivery
- Global announcements should be sent to all registered groups where OLIVIA can post.
- Private announcements can only be sent to users who have started the bot and remain reachable under Telegram rules.
- A failed private delivery must not stop group announcements or game state updates.

## Not approved / not specified yet
- Exact /rob and /kill mechanics, rewards, loss rules, and cooldowns.
- Minimum bounty amount (discussed range: 500–1,000 game coins).
- Bounty expiry, cancellation, refunds, and tie/claim rules.
- Automatic bounty thresholds and reward funding.
- Exact Wanted Level formula and decay/reset rules.
- Exact currency name, starting balance, transfer fee, and economy values.
- Exact vehicle catalogue, prices, stock, item stats, and media.
- Whether the Baka lottery rules are adopted unchanged.
- Complete public/admin command list and panel design.
- Any additional game modes.

## Implementation rules
1. Do not invent unapproved game features or game values.
2. Use one global player/account namespace, not per-group wallets.
3. Keep all balance changes in an auditable transaction flow.
4. Store vehicle/item ownership as structured records, not only Telegram messages.
5. Keep media references separate from game logic.
6. Keep Telegram handlers thin; business rules belong in services.
7. Keep database access behind repositories.
8. Do not connect the Olivia AI brain in this phase.
9. Do not alter existing AI, personality, memory, or Telegram chat behaviour as part of this scaffold.
