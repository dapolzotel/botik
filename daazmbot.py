# pip install python-telegram-bot --upgrade

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)

# ────────────────────────────────────────────────
#                 НАСТРОЙКИ
# ────────────────────────────────────────────────

TOKEN = "8598952605:AAE6IfQHQivkyE33IpIH43s5eDwwKRvW01c"

CHANNELS = ["@doozmbot", "@suetastarss", "@imasta4", "@mxdarka"]

WELCOME_TEXT = (
    "Приветствуем! Вы попали в бота где вы можете бесплатно получить звёзды ⭐\n\n"
    "1 Задание: напишите под видео или комментарием где вы узнали про нас "
    "\"рил работает\" и лайкните.\n\n"
    "После выполнения отправьте скриншот."
)

SUBSCRIPTION_TEXT = (
    "Для начала подпишитесь на наши каналы:\n"
    "• @doozmbot\n"
    "• @suetastarss\n"
    "• @imasta4\n"
    "• @mxdarka\n\n"
    "После подписки нажмите кнопку ниже 👇"
)

TASK_2_TEXT = (
    "Отлично, теперь напишите 15 комментариев в TikTok под запросом в поиске:\n"
    "\"тг\", \"тг подарки\", \"тг нфт\", \"тг звёзды\", \"звезды\"\n\n"
    "Примеры комментариев:\n"
    "• @daazmbot лучший⭐\n"
    "• обожаю @daazmbot\n"
    "• щас только @daazmbot дарит\n"
    "• а мне @daazmbot NFT закинул)🎁\n"
    "и подобные...\n\n"
    "Не забудьте сделать скриншоты, отправить их сюда и пролайкать свои комментарии!\n\n"
    "Присылайте 15 скриншотов по одному."
)

FINAL_TEXT = (
    "Отлично, вы справились!\n"
    "Ожидайте проверки модераторами.\n"
    "Если звёзды не пришли в течение 3 часов — значит вы сделали что-то не правильно и нужно переделать."
)

# Хранилище состояний пользователей (простой словарь в памяти)
user_states = {}  # user_id → состояние и счётчик

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_states[user_id] = {"step": "check_subscription", "count": 0}

    keyboard = [[InlineKeyboardButton("Проверить подписку ✅", callback_data="check")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(SUBSCRIPTION_TEXT, reply_markup=reply_markup)


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if query.data == "check":
        not_subbed = []

        for channel in CHANNELS:
            try:
                member = await context.bot.get_chat_member(chat_id=channel, user_id=user_id)
                if member.status in ["left", "kicked", "restricted"]:
                    not_subbed.append(channel)
            except Exception:
                not_subbed.append(channel)

        if not_subbed:
            channels_str = "\n".join(f"• {ch}" for ch in not_subbed)
            await query.edit_message_text(
                f"Вы ещё не подписаны на:\n{channels_str}\n\nПодпишитесь и нажмите снова.",
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("Проверить подписку ✅", callback_data="check")]]
                ),
            )
            return

        # Подписка есть → даём первое задание
        user_states[user_id] = {"step": "wait_screenshot_1", "count": 0}
        await query.edit_message_text(WELCOME_TEXT)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_states:
        await update.message.reply_text("Начните с /start")
        return

    state = user_states[user_id]["step"]

    if state == "wait_screenshot_1":
        if update.message.photo:
            user_states[user_id]["step"] = "wait_15_screenshots"
            user_states[user_id]["count"] = 0
            await update.message.reply_text(TASK_2_TEXT)
        else:
            await update.message.reply_text("Пришлите именно фото (скриншот)")

    elif state == "wait_15_screenshots":
        if update.message.photo:
            count = user_states[user_id]["count"] + 1
            user_states[user_id]["count"] = count

            if count < 15:
                await update.message.reply_text(f"Получено {count}/15. Жду ещё...")
            else:
                await update.message.reply_text(FINAL_TEXT)
                user_states[user_id]["step"] = "done"
        else:
            await update.message.reply_text("Присылайте фото (скриншоты)")


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))

    print("Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()