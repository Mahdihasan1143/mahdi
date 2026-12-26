# Quotex Data Extension: Plan

Status: draft, not started. Date: 2026-12-26

## 1. Goal
A Chrome extension (Manifest V3) that reads price data from the Quotex page the
user already has open, builds candles, shows indicators/alerts, and records
whether each signal would have won.

**In scope (v1):** read-only data, candles, RSI/EMA, alerts, paper results, CSV export.
**Out of scope (v1):** placing trades, reading passwords/cookies/session tokens,
sending data to any server.

## 2. Constraints
- No official public Quotex API was found. The page's message format is
  undocumented here and can change without notice.
- Quotex's terms were not checked first-hand. Read them before live use; the
  account could be restricted.
- Several regulators have published warnings about Quotex. Check local rules.
- Binary options break-even win rate = `1 / (1 + payout)`:

| Payout | Break-even win rate |
|---|---|
| 70% | 58.8% |
| 80% | 55.6% |
| 90% | 52.6% |

## 3. Architecture

```
Quotex page WebSocket
  -> inject.js      (page context; passively copies incoming messages)
  -> content.js     (validates and forwards; drops everything except prices)
  -> background.js  (ticks -> candles -> indicators -> signals)
  -> IndexedDB      (candles, signals, results)
  -> side panel     (live view, alerts, stats, CSV export)
```

- `inject.js` runs at `document_start` in the `MAIN` world, before the page opens its socket.
- Outgoing messages are never read: they can contain login/session data.
- The service worker can be stopped by Chrome, so state is saved, not kept only in memory.
- Permissions: `storage`, `sidePanel`, `notifications`, and the Quotex domain only.
- The parser is one isolated file, so a format change means one fix.

## 4. Data model
- Tick: `{ asset, time, price }`
- Candle: `{ asset, timeframe, openTime, open, high, low, close, complete }`
- Signal: `{ asset, time, direction, entry, expiry, payout, rule, result }`

Gaps (disconnects, sleeping tab) mark a candle incomplete; no signals from those.
OTC assets are stored separately: their prices may come from the broker, not a public market.

## 5. Phases

| Phase | Work | Done when |
|---|---|---|
| 0. Capture | Log incoming message shapes on a demo account | Price messages identified, sanitized samples saved |
| 1. Data | Parser, candles, storage | Candles match the Quotex chart for 1 hour |
| 2. Panel | Live price, candles, CSV export | Data survives a browser restart |
| 3. Signals | RSI/EMA rules, alerts on closed candles only | Same input always gives the same signals |
| 4. Validation | Paper results vs break-even rate | 500+ signals logged, tested on data not used for tuning |

Phase 0 decides feasibility. If prices are not readable from the socket, fall
back to reading the displayed price from the page (less accurate).

## 6. Open decisions
1. Alerts only, or data export only?
2. Which assets and timeframe (default: 1 minute, non-OTC)?
3. Which signal rule (default: RSI 14 + EMA 20/50)?
4. Personal use, or publishing to the Chrome Web Store?
5. Keep it here or in a separate repository? This one holds the company website;
   separate is recommended.
