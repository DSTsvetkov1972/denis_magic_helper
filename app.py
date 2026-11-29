import asyncio
from maxapi import Bot, Dispatcher, F
from maxapi.types import MessageCreated, MessageCallback
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder
from maxapi.types.attachments.buttons import CallbackButton

# Инициализация (токен лучше вынести в переменные окружения)
bot = Bot(token="f9LHodD0cOJbWKR-nGwFni7WYT4I4Mh7_OjSYpkQ-jGN9API3gFLOFDknfYty5Cj6LaK0izaw2WLTz1rQ3Kp")
dp = Dispatcher()

@dp.message_created()
async def echo_with_buttons(event: MessageCreated):
    # Проверяем, что пришло текстовое сообщение
    if not event.message.body or not event.message.body.text:
        return

    text = event.message.body.text

    # Создаём клавиатуру правильным способом (через row и CallbackButton)
    builder = InlineKeyboardBuilder()
    builder.row(
        CallbackButton(text=text, payload="echo_button"),
        CallbackButton(text=f"{text}_1", payload="echo_button")
    )

    # Отправляем ответ с клавиатурой
    # Важно: в maxapi используется параметр attachments, а не reply_markup
    await event.message.answer(
        text=f"Вы сказали: {text}",
        attachments=[builder.as_markup()]
    )

@dp.message_callback(F.callback.payload == "echo_button")
async def on_button(callback: MessageCallback):
    # Отвечаем на нажатие кнопки (уведомление пользователю)
    await callback.answer(text="Вы нажали на кнопку")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())