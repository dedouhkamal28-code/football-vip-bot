import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import asyncio
from datetime import datetime

BOT_TOKEN = "8401841083:AAFbk7jWAVQd1BAhiACvENXjYFtJXH6aj0Y"
FOOTBALL_API_KEY = "9c7bbcafaf7d22c6ce370ab3aa2e45d9"

def generate_prediction(home_team, away_team):
    strong_attack = ["Manchester City", "Real Madrid", "Bayern Munich", "Liverpool", "Barcelona", "Arsenal", "PSG"]
    weak_defense = ["Newcastle", "Brentford", "Burnley", "Luton", "Sheffield Utd"]
    
    home_strong = home_team in strong_attack
    away_strong = away_team in strong_attack
    home_weak_def = home_team in weak_defense
    away_weak_def = away_team in weak_defense

    over_under = "🎯 Over 2.5" if (home_strong or away_strong or home_weak_def or away_weak_def) else "🎯 Under 2.5"
    btts = "✅ نعم" if (home_strong and away_strong) or (home_weak_def and away_weak_def) else "❌ لا"
    score = "2-1" if home_strong and not away_strong else "1-1" if home_strong and away_strong else "1-0"
    return over_under, btts, score

def get_today_matches():
    today = datetime.utcnow().strftime("%Y-%m-%d")
    url = "https://api.football-data.org/v4/matches"
    headers = {"X-Auth-Token": FOOTBALL_API_KEY}
    params = {"dateFrom": today, "dateTo": today}
    try:
        response = requests.get(url, headers=headers, params=params)
        return response.json().get("matches", [])
    except:
        return []

async def predict(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔍 جاري جلب التوقعات...")
    matches = get_today_matches()
    if not matches:
        await update.message.reply_text("❌ لا توجد مباريات اليوم.")
        return

    response = "🔥 <b>توقعات VIP اليوم</b>\n\n"
    for match in matches[:5]:
        try:
            h = match["homeTeam"]["name"]
            a = match["awayTeam"]["name"]
            over, btts, score = generate_prediction(h, a)
            response += f"🆚 {h} vs {a}\n🔢 النتيجة: {score}\n{over} | {btts}\n\n"
        except:
            continue
    await update.message.reply_text(response, parse_mode="HTML")

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("predict", predict))
    print("✅ البوت يعمل!")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
