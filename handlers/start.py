from maxbot.types import Message
from config import TEXT_WELCOME
from keyboards import main_menu_kb


def register(dp, bot):

    @dp.bot_started
    async def on_bot_started(update):
        """Срабатывает при нажатии кнопки 'Начать' в MAX"""
        user_id = update['user']['user_id']
        print(f"BOT_STARTED: user_id={user_id}", flush=True)
        await bot.send_message(
            user_id=user_id,
            text=TEXT_WELCOME,
            reply_markup=main_menu_kb,
            format="markdown"
        )

    @dp.message()
    async def on_message(message: Message):
        """Срабатывает на любое текстовое сообщение"""
        print(f"MESSAGE: sender={message.sender.id}", flush=True)
        await bot.send_message(
            user_id=message.sender.id,
            text=TEXT_WELCOME,
            reply_markup=main_menu_kb,
            format="markdown"
        )
