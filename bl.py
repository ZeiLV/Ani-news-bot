import telebot
import requests
from googletrans import Translator
from telebot import types

TOKEN = "8268863492:AAEX11wHEUJ4E3DI3LnrSNPy3LwLX87IjlA"
bot = telebot.TeleBot(TOKEN)
translator = Translator()

# ===== START =====
@bot.message_handler(commands=['start'])
def start(message):
    menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
    menu.add("📰 Ani News")
    menu.add("🎌 Anime UZ ko‘rish")

    bot.send_message(
        message.chat.id,
        "👋 Salom, Yuu-kun!\n\n"
        "🎌 *Ani News Bot*\n"
        "Anime nomini yozib ma’lumot ol!",
        parse_mode="Markdown",
        reply_markup=menu
    )

# ===== AniList API =====
def get_anime(name):
    url = "https://graphql.anilist.co"
    query = """
    query ($search: String) {
      Media(search: $search, type: ANIME) {
        title { romaji english }
        description
        startDate { year }
        episodes
        genres
        coverImage { large }
      }
    }
    """
    return requests.post(url, json={"query": query, "variables": {"search": name}}).json()

# ===== ANI NEWS =====
@bot.message_handler(func=lambda m: m.text == "📰 Ani News")
def ani_news(message):
    bot.send_message(message.chat.id, "✍️ Anime nomini yozing:")

@bot.message_handler(func=lambda m: m.text not in ["📰 Ani News", "🎌 Anime UZ ko‘rish"])
def search_anime(message):
    data = get_anime(message.text)

    if not data.get("data") or not data["data"]["Media"]:
        bot.send_message(message.chat.id, "❌ Anime topilmadi.")
        return

    anime = data["data"]["Media"]
    year = anime["startDate"]["year"]

    if year and year < 1980:
        bot.send_message(message.chat.id, "❌ 1980-yildan oldingi anime.")
        return

    desc = anime["description"] or "Tavsif yo‘q"
    desc_uz = translator.translate(desc, src="en", dest="uz").text

    text = (
        f"🎌 *{anime['title']['romaji']}*\n\n"
        f"📅 Chiqarilgan: {year}\n"
        f"🎭 Janr: {', '.join(anime['genres'])}\n"
        f"📺 Epizodlar: {anime['episodes']}\n\n"
        f"📝 *Tavsif (UZ):*\n{desc_uz}"
    )

    bot.send_photo(
        message.chat.id,
        anime["coverImage"]["large"],
        caption=text,
        parse_mode="Markdown"
    )

# ===== ANIME UZ KO‘RISH =====
@bot.message_handler(func=lambda m: m.text == "🎌 Anime UZ ko‘rish")
def uz_watch(message):
    bot.send_message(
        message.chat.id,
        "🎌 Qaysi animeni o‘zbek tilida ko‘rmoqchisiz?\n\nMasalan: Solo Leveling"
    )

@bot.message_handler(func=lambda m: "solo" in m.text.lower())
def solo_leveling(message):
    bot.send_message(
        message.chat.id,
        "🎌 *Solo Leveling*\n\n"
        "📺 O‘zbek tilida mavjud\n"
        "🌐 Platforma: AmediaTV\n\n"
        "⚠️ Tomosha qilish uchun rasmiy saytda akkaunt bilan kiring\n\n"
        "🔗 https://amediatv.uz",
        parse_mode="Markdown"
    )

# ===== RUN =====
bot.infinity_polling()