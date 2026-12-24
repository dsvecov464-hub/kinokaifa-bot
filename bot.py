import asyncio
import os
from datetime import date
from collections import defaultdict
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp
from aiohttp import web

TOKEN = os.environ.get("TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()
user_limits = defaultdict(list)
LIMIT = 10

def check_limit(user_id):
    today = str(date.today())
    user_limits[user_id] = [d for d in user_limits[user_id] if d == today]
    return len(user_limits[user_id]) < LIMIT

@dp.message(CommandStart())
async def start(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💎 Купить безлимит", callback_data="premium")],
        [InlineKeyboardButton(text="❓ Помощь", callback_data="help")]
    ])
    await message.answer(
        "Привет! 👋\n\n"
        "Я — КиноКайфа Скачивалка ⬇️\n\n"
        "Кинь мне ссылку на видео, а я скачаю и пришлю тебе файлом.\n\n"
        "✅ YouTube\n✅ VK / ВКонтакте\n✅ Instagram\n✅ TikTok\n\n"
        "🎁 Бесплатно: 10 видео в день\n"
        "💎 Безлимит: /premium",
        reply_markup=kb
    )

@dp.message(Command("premium"))
async def premium(message: types.Message):
    await message.answer("💎 ПРЕМИУМ — Безлимит!\n\n✅ Безлимитное скачивание\n✅ HD качество\n✅ Без очереди\n\nЦена: 149₽ / месяц\n\nЧтобы купить — напиши @dsvecov464 в Telegram")

@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    await message.answer("❓ Как пользоваться?\n\n1. Скопируй ссылку на видео\n2. Отправь её мне сюда\n3. Я скачаю и пришлю тебе видео файлом\n\nБесплатно: 10 видео в день")

@dp.message()
async def download(message: types.Message):
    url = message.text.strip()
    if "http" not in url:
        await message.answer("Кинь мне ссылку на видео, например с YouTube ⬇️")
        return
    if not check_limit(message.from_user.id):
        await message.answer("😔 Лимит на сегодня закончился — 10 видео использовано.\n\nПриходи завтра или купи безлимит — /premium 💎")
        return
    await message.answer("Скачиваю... ⏳ Подожди чуть-чуть")
    ydl_opts = {'format': 'mp4[height<=720]', 'outtmpl': 'video.%(ext)s', 'quiet': True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        for file in os.listdir('.'):
            if file.startswith('video.'):
                await message.answer_video(video=types.FSInputFile(file))
                os.remove(file)
                user_limits[message.from_user.id].append(str(date.today()))
                break
    except Exception:
        await message.answer("Не получилось скачать 😔\nВидео может быть закрытым или слишком длинным.")

async def handle(request):
    return web.Response(text="Bot is alive!")

async def main():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', int(os.environ.get("PORT", 10000)))
    await site.start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
