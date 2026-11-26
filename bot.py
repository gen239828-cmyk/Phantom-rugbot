import os
import logging
import random
from datetime import datetime, timezone

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO"),
)
log = logging.getLogger("phantom-rugbot")

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("BOT_TOKEN")
ADMIN_ID_RAW = os.getenv("ADMIN_ID", "").strip()
ADMIN_ID = int(ADMIN_ID_RAW) if ADMIN_ID_RAW.isdigit() else None

# Demonstration-only state. It resets when the Railway process restarts.
STATE = {
    "scans": 0,
    "rug_events": 0,
    "auto_scan": False,
    "last_event": "No events yet",
    "risk": "UNASSESSED",
    "demo_pnl": 0,
    "started_at": datetime.now(timezone.utc).isoformat(),
}

def is_admin(update: Update) -> bool:
    return ADMIN_ID is not None and update.effective_user and update.effective_user.id == ADMIN_ID

def menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔎 Scan demo token", callback_data="scan"),
         InlineKeyboardButton("📊 Stats", callback_data="stats")],
        [InlineKeyboardButton("🧪 Rug simulation", callback_data="rug"),
         InlineKeyboardButton("🛡 Risk guide", callback_data="risk")],
        [InlineKeyboardButton("⚙️ Admin", callback_data="admin")],
    ])

def help_text():
    return (
        "👻 *PHANTOM RUGBOT — LARP MODE*\n\n"
        "Commands:\n"
        "/start — open control menu\n"
        "/menu — show buttons\n"
        "/scan — scan a fictional demo token\n"
        "/stats — view simulation stats\n"
        "/risk — explain demo risk signals\n"
        "/rug — trigger a fictional rug event (admin only)\n"
        "/autoscan — toggle simulated auto-scan (admin only)\n"
        "/admin — admin controls\n"
        "/reset — reset demo counters (admin only)\n\n"
        "_All tokens, liquidity, alerts and P&L are fictional. No wallet or blockchain is connected._"
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👻 Welcome to *PHANTOM RUGBOT*.\n\n"
        "This is an offline-style LARP simulator with fictional assets only.",
        parse_mode="Markdown",
        reply_markup=menu_keyboard(),
    )

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(help_text(), parse_mode="Markdown", reply_markup=menu_keyboard())

async def scan(update: Update, context: ContextTypes.DEFAULT_TYPE, query=None):
    STATE["scans"] += 1
    score = random.randint(8, 98)
    level = "LOW" if score < 35 else "MEDIUM" if score < 70 else "HIGH"
    STATE["risk"] = level
    signals = random.sample(
        ["Liquidity concentration", "Unusual holder distribution",
         "Volatile demo price", "Ownership concentration",
         "Recent liquidity movement", "Low fictional liquidity"],
        k=3,
    )
    msg = (
        "🔎 *DEMO TOKEN SCAN COMPLETE*\n\n"
        f"Asset: `PHM-{STATE['scans']:04d}` (fictional)\n"
        f"Risk score: *{score}/100 — {level}*\n\n"
        "Simulated signals:\n" + "\n".join(f"• {s}" for s in signals) +
        "\n\n_No real token contract or chain data was checked._"
    )
    if query:
        await query.edit_message_text(msg, parse_mode="Markdown", reply_markup=menu_keyboard())
    else:
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=menu_keyboard())

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE, query=None):
    msg = (
        "📊 *PHANTOM SIMULATION STATS*\n\n"
        f"Demo scans: *{STATE['scans']}*\n"
        f"Fake rug events: *{STATE['rug_events']}*\n"
        f"Latest risk: *{STATE['risk']}*\n"
        f"Auto-scan: *{'ON' if STATE['auto_scan'] else 'OFF'}*\n"
        f"Demo P&L: *${STATE['demo_pnl']:,}*\n"
        f"Last event: {STATE['last_event']}\n\n"
        "_Values are made-up simulation counters and are not financial results._"
    )
    if query:
        await query.edit_message_text(msg, parse_mode="Markdown", reply_markup=menu_keyboard())
    else:
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=menu_keyboard())

async def risk(update: Update, context: ContextTypes.DEFAULT_TYPE, query=None):
    msg = (
        "🛡 *SIMULATED RISK GUIDE*\n\n"
        "• Liquidity concentration: fictional pool concentration warning.\n"
        "• Holder distribution: made-up concentration indicator.\n"
        "• Price volatility: generated demo price movement.\n"
        "• Ownership concentration: fictional ownership warning.\n\n"
        "These are teaching examples, not investment advice or live detection."
    )
    if query:
        await query.edit_message_text(msg, parse_mode="Markdown", reply_markup=menu_keyboard())
    else:
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=menu_keyboard())

async def rug(update: Update, context: ContextTypes.DEFAULT_TYPE, query=None):
    if not is_admin(update):
        msg = "⛔ Only the configured bot owner can trigger the fictional rug simulation."
        if query:
            await query.answer(msg, show_alert=True)
        else:
            await update.message.reply_text(msg)
        return
    STATE["rug_events"] += 1
    drop = random.randint(65, 95)
    STATE["demo_pnl"] -= random.randint(100, 1500)
    STATE["risk"] = "CRITICAL"
    STATE["last_event"] = f"Fictional {drop}% price drop"
    msg = (
        "🧪 *FICTIONAL RUG EVENT TRIGGERED*\n\n"
        f"Demo price movement: *-{drop}%*\n"
        "Demo liquidity: simulated drain\n"
        f"Demo event count: *{STATE['rug_events']}*\n\n"
        "No real asset, wallet, liquidity pool, or transaction was touched."
    )
    if query:
        await query.edit_message_text(msg, parse_mode="Markdown", reply_markup=menu_keyboard())
    else:
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=menu_keyboard())

async def autoscan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("⛔ Admin only. Configure ADMIN_ID in Railway Variables.")
        return
    STATE["auto_scan"] = not STATE["auto_scan"]
    await update.message.reply_text(
        f"🔁 Simulated auto-scan is now *{'ON' if STATE['auto_scan'] else 'OFF'}*.\n"
        "This toggle only changes the demo status; it does not query external tokens.",
        parse_mode="Markdown",
    )

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text(
            "⛔ Admin access is not configured for your Telegram account.\n"
            "Set ADMIN_ID to your numeric Telegram user ID in Railway Variables."
        )
        return
    await update.message.reply_text(
        "⚙️ *OWNER CONTROL PANEL*\n\n"
        "You are the configured owner.\n"
        f"Auto-scan: *{'ON' if STATE['auto_scan'] else 'OFF'}*\n"
        f"Demo scans: *{STATE['scans']}*\n"
        f"Fake rug events: *{STATE['rug_events']}*\n\n"
        "Use /autoscan, /rug, /stats or /reset.",
        parse_mode="Markdown",
        reply_markup=menu_keyboard(),
    )

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("⛔ Admin only.")
        return
    STATE.update(scans=0, rug_events=0, auto_scan=False, last_event="No events yet",
                 risk="UNASSESSED", demo_pnl=0)
    await update.message.reply_text("♻️ Demo counters reset.")

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "scan":
        await scan(update, context, q)
    elif q.data == "stats":
        await stats(update, context, q)
    elif q.data == "risk":
        await risk(update, context, q)
    elif q.data == "rug":
        await rug(update, context, q)
    elif q.data == "admin":
        if not is_admin(update):
            await q.answer("Admin only. Configure ADMIN_ID in Railway.", show_alert=True)
        else:
            await q.edit_message_text(
                "⚙️ *OWNER CONTROL PANEL*\n\n"
                f"Auto-scan: *{'ON' if STATE['auto_scan'] else 'OFF'}*\n"
                "Commands: /autoscan /rug /stats /reset",
                parse_mode="Markdown", reply_markup=menu_keyboard()
            )

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("I don't recognize that command. Use /menu.")

def main():
    if not TOKEN:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in Railway Variables.")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("help", menu))
    app.add_handler(CommandHandler("scan", scan))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("risk", risk))
    app.add_handler(CommandHandler("rug", rug))
    app.add_handler(CommandHandler("autoscan", autoscan))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(CommandHandler("", unknown))
    log.info("Starting Phantom Rugbot in demo-only mode")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
