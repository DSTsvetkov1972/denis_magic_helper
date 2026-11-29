import asyncio
from maxapi import Bot, Dispatcher, F
from maxapi.types import MessageCreated, MessageCallback
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder
from maxapi.types.attachments.buttons import CallbackButton
from maxapi.types import MessageCreated 

from pprint import pprint

# Инициализация (токен лучше вынести в переменные окружения)
bot = Bot(token="f9LHodD0cOJbWKR-nGwFni7WYT4I4Mh7_OjSYpkQ-jGN9API3gFLOFDknfYty5Cj6LaK0izaw2WLTz1rQ3Kp")
dp = Dispatcher()

@dp.message_created()
async def echo_with_buttons(event: MessageCreated):
    # Проверяем, что пришло текстовое сообщение
    if not event.message.body or not event.message.body.text:
        return

    text = event.message.body.text
    pprint(event.message.sender)

    # Создаём клавиатуру правильным способом (через row и CallbackButton)
    builder = InlineKeyboardBuilder()
    
    for good in [
        'Томат красный', 'Томат красный', 'Томат розовый 5', 'Томат розовый 6', 'Томат зеленый',
        'Томат сливка', 'Томат черный', 'Томат желтый', 'Томат черри', 'Томат черри черн', 'Томат черри желт']:


        builder.row(
            CallbackButton(text=good, payload=good)
        )


    # Отправляем ответ с клавиатурой
    # Важно: в maxapi используется параметр attachments, а не reply_markup
    await event.message.answer(
        text=f"{event.message.sender.user_id} {event.message.sender.first_name} {event.message.sender.last_name} сказал: {text}",
        attachments=[builder.as_markup()]
    )

#@dp.message_callback(F.callback.payload == "echo_button")
#async def on_button(callback: MessageCallback):
#    # Отвечаем на нажатие кнопки (уведомление пользователю)
#    # await callback.answer(new_text="Вы нажали на кнопку")
#    await callback.answer(notification="Вы нажали на кнопку")
    
@dp.message_callback()
async def on_button(callback: MessageCallback):
    # Название нажатой кнопки = payload
    button_name = callback.callback.payload
    #print(button_name)
    # await callback.answer(notification=f"Вы нажали: {button_name}")

    await callback.answer()
    # Затем отправляем обычное сообщение в чат
    await callback.message.answer(text=f"Вы нажали: {button_name}")
    
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())