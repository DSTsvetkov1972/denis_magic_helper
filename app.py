import asyncio
from maxapi import Bot, Dispatcher, F
from maxapi.types import MessageCreated, MessageCallback
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder
from maxapi.types.attachments.buttons import CallbackButton
from maxapi.types import MessageCreated 

import os#, sys
#sys.path.append(os.getcwd())

from package.psql import get_goods, add_good_to_order, get_order
from package.fns import split_products

from pprint import pprint
from dotenv import load_dotenv

load_dotenv()

# Инициализация (токен лучше вынести в переменные окружения)
bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()

@dp.message_created()
async def echo_with_buttons(event: MessageCreated):
    # Проверяем, что пришло текстовое сообщение
    if not event.message.body or not event.message.body.text:
        return

    text = event.message.body.text
    #print(split_products(text))
    desire = split_products(text)[0]
    #print(desire)
    desired_good, desired_qty, desired_unit = desire
    # pprint(event.message.sender)

    # Создаём клавиатуру правильным способом (через row и CallbackButton)
    builder = InlineKeyboardBuilder()
    get_goods_res = get_goods(desired_good)
    user_id = event.message.sender.user_id
    user_first_name = event.message.sender.first_name
    user_last_name = event.message.sender.last_name

    for good in get_goods_res:

        builder.row(
            CallbackButton(
                text=f"{good}",
                payload=f"{user_id}|{user_first_name}|{user_last_name}|{good}|{desired_qty}|{desired_unit}")
        )


    # Отправляем ответ с клавиатурой
    # Важно: в maxapi используется параметр attachments, а не reply_markup
    sent = await event.message.answer(
        #text=f"{event.message.sender.user_id} {event.message.sender.first_name} {event.message.sender.last_name} сказал: {text}",
        #attachments=[builder.as_markup()]
        text=f"Вы собираетесь добавить в заказ {desired_qty} {desired_unit}:",
        attachments=[builder.as_markup()]
    )

   

@dp.message_callback()
async def on_button(callback: MessageCallback):
    payload = callback.callback.payload
    #print(payload)
    user_id, user_first_name, user_last_name, good, qty, unit = payload.split('|')
    add_good_to_order(payload)
    order = get_order(user_id)
    #print(order)

    await callback.answer(notification="Готово")
    await callback.message.edit(
        text=order,
        attachments=[],                  # убрать кнопки
    )
    
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())