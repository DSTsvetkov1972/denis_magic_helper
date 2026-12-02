import asyncio
from maxapi import Bot, Dispatcher, F
from maxapi.types import MessageCreated, MessageCallback
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder
from maxapi.types.attachments.buttons import CallbackButton, MessageButton
from maxapi.types import MessageCreated, BotCommand

from colorama import Fore
import os#, sys
#sys.path.append(os.getcwd())

from package.psql import (get_goods, add_good_to_order, get_order_info,
                          ensure_new_order, get_current_order_id, add_rem_to_order,
                          del_item, create_new_order, copy_order)

from package.fns import split_products, sort_text, get_order_info_text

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

    # Извлекаем данные о клиенте отправившем сообщение
    user_id = event.message.sender.user_id
    user_first_name = event.message.sender.first_name
    user_last_name = event.message.sender.last_name

    # Если у клиента нет заказа в работе, создаём его
    ensure_new_order(user_id, user_first_name, user_last_name)

    # Получаем номер заказа в работе у клиента
    current_order_id = get_current_order_id(user_id)

    text = event.message.body.text

    sort_text_res = sort_text(text)

    if sort_text_res=='add_item':
        print('add_item')
        wish = split_products(text)[0]
        #print(wish)
        wish_good, wish_qty, wish_unit = wish
        # pprint(event.message.sender)

        # Создаём клавиатуру
        builder = InlineKeyboardBuilder()
        get_goods_res = get_goods(wish_good)
        for category, articul, good in get_goods_res:
            builder.row(
                CallbackButton(
                    text=f"{good} ({category} {articul})",
                    payload=f"add_item|{current_order_id}|{category}|{articul}|{good}|{wish_qty}|{wish_unit}")
            )

        builder.row(
            CallbackButton(
                text="✗ Не добавлять",
                payload=f"add_item_cancel|{current_order_id}|{category}|{articul}|{good}|{wish_qty}|{wish_unit}")
        )    

        # Отправляем ответ с клавиатурой
        info=f"Вы собираетесь добавить в заказ {wish_qty} {wish_unit}:"
        keyboard = [builder.as_markup()]

    elif sort_text_res=='del_item':
        # Создаём клавиатуру
        builder = InlineKeyboardBuilder()
           
        builder.row(
            CallbackButton(
                text='✓ Да',
                payload=f"del_item_yes|{current_order_id}|{text}"
            ),
            CallbackButton(
                text='✗ Нет',
                payload=f"del_item_no|{current_order_id}|{text}"
            )
        )
        info = 'Удалять позиции из заказа я пока-что не умею'
        keyboard = [builder.as_markup()]

    elif sort_text_res=='add_rem':

        # Создаём клавиатуру
        builder = InlineKeyboardBuilder()
           
        builder.row(
            CallbackButton(
                text='✓ Да',
                payload=f"add_rem_yes|{current_order_id}|{text}"
            ),
            CallbackButton(
                text='✗ Нет',
                payload=f"add_rem_no|{current_order_id}|{text}"
            )
        )

        info = f"Добавить комментарий:\n{text}"
        keyboard = [builder.as_markup()]

    # Отправляем ответ с клавиатурой
    await event.message.answer(
        text=info,
        attachments=keyboard
    ) 


async def update_order_message(callback: MessageCallback, order_id: str):
    builder = InlineKeyboardBuilder()
    builder.row(
        CallbackButton(
            text="Новый",
            payload=f"new_order|{order_id}"
        ),
        CallbackButton(
            text="Копировать",
            payload=f"copy_order|{order_id}"
        )
    )

    order_info = get_order_info(order_id)
    info = get_order_info_text(order_info)

    if order_info['order_items'] or order_info['order_state']['order_rem']:
        keyboard = [builder.as_markup()]
    else:
        keyboard = []

    await callback.message.edit(
        text=info,
        attachments=keyboard
    )


async def answer_order_message(callback: MessageCallback, order_id: str):
    builder = InlineKeyboardBuilder()
    builder.row(
        CallbackButton(
            text="Новый",
            payload=f"new_order|{order_id}"
        ),
        CallbackButton(
            text="Копировать",
            payload=f"copy_order|{order_id}"
        )
    )

    order_info = get_order_info(order_id)
    info = get_order_info_text(order_info)

    if order_info['order_items'] or order_info['order_state']['order_rem']:
        keyboard = [builder.as_markup()]
    else:
        keyboard = []

    await callback.message.answer(
        text=info,
        attachments=keyboard
    )



@dp.message_callback(F.callback.payload[:7] == "add_rem")
async def on_button(callback: MessageCallback):

    payload = callback.callback.payload
    order_id, order_rem = payload.split('|')[1:]
    
    if payload[:11] == "add_rem_yes":    
        add_rem_to_order(order_id, order_rem)
    
    await update_order_message(callback, order_id)


@dp.message_callback(F.callback.payload[:8] == "add_item")
async def on_button(callback: MessageCallback):
    
    payload = callback.callback.payload
    print(Fore.YELLOW, payload, Fore.RESET)
    order_id, category, articul, good, qty, unit = payload.split('|')[1:]

    if not "add_item_cancel" in payload:
        add_good_to_order(order_id, category, articul, good, qty, unit)

    await update_order_message(callback, order_id)


@dp.message_callback(F.callback.payload[:8] == "del_item")
async def on_button(callback: MessageCallback):
    
    payload = callback.callback.payload
    order_id, good, qty, unit = payload.split('|')[1:]
    del_item(order_id, good)
  
    await update_order_message(callback, order_id)


@dp.message_callback(F.callback.payload[:9] == "new_order")
async def on_button(callback: MessageCallback):
    
    payload = callback.callback.payload
    order_id = payload.split('|')[1]
    new_order_id = create_new_order(order_id)
  
    await answer_order_message(callback, new_order_id)


@dp.message_callback(F.callback.payload[:10] == "copy_order")
async def on_button(callback: MessageCallback):
    
    payload = callback.callback.payload
    order_id = payload.split('|')[1]
    new_order_id = copy_order(order_id)
  
    await answer_order_message(callback, new_order_id)
    

async def main():

    # await bot.set_commands(
    #    BotCommand(name="start", description="Запустить бота"),
    #    BotCommand(name="help", description="Показать справку"),
    #    BotCommand(name="catalog", description="Показать каталог"),
    #)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())