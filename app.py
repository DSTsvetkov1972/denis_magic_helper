import asyncio
from maxapi import Bot, Dispatcher, F
from maxapi.types import MessageCreated, MessageCallback, BotStarted
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder
from maxapi.types.attachments.buttons import CallbackButton, MessageButton
from maxapi.types import MessageCreated, Command

from colorama import Fore
import os#, sys
#sys.path.append(os.getcwd())

from package.psql import (get_goods, add_good_to_order, get_order_info,
                          ensure_new_order, get_current_order_id, add_rem_to_order,
                          del_item, create_new_order, copy_order, get_del_item,
                          del_rem, get_good_categories, get_category_goods)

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
    current_order_info = get_order_info(current_order_id)

    text = event.message.body.text

    sort_text_res = sort_text(text)
    
    if text == '-' and current_order_info['order_state']['order_rem']:
        info=f"Удалить комментарий из заказа {current_order_id}"
        builder = InlineKeyboardBuilder()
        builder.row(
            CallbackButton(
                text='✓ Да❓',
                payload=f"del_rem_yes|{current_order_id}"
            ), 
            CallbackButton(
                text='✗ Нет',
                payload=f"del_rem_no|{current_order_id}"
            )
        )
        keyboard = [builder.as_markup()]

    elif text == '-':
        info=f"Заказ {current_order_id} не имеет комментария"
        keyboard = []        

    elif sort_text_res=='add_item':
        wish = split_products(text)[0]
        wish_good, wish_qty, wish_unit = wish
        
        can_find, get_goods_res = get_goods(wish_good)

        if can_find:
            # Создаём клавиатуру
            builder = InlineKeyboardBuilder()
            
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

        else:
            categories = get_good_categories()
            builder = InlineKeyboardBuilder()
            for category in categories:
                builder.row(
                    CallbackButton(
                        text=f"{category}",
                        payload=f"show_category|{category}")
                )

            # Отправляем ответ с клавиатурой
            info = get_goods_res
            keyboard = [builder.as_markup()]


    elif sort_text_res=='del_item':
        # Создаём клавиатуру
        articul = text[1:]
        can_del_item, info = get_del_item(current_order_id, articul)

        if can_del_item:
            builder = InlineKeyboardBuilder()
            builder.row(
                CallbackButton(
                    text='✓ Да❓',
                    payload=f"del_item_yes|{current_order_id}|{articul}"
                ), 
                CallbackButton(
                    text='✗ Нет',
                    payload=f"del_item_no|{current_order_id}|{articul}"
                )
            )
            keyboard = [builder.as_markup()]
        else:
            keyboard = []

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
    order_id, category, articul, good, qty, unit = payload.split('|')[1:]

    if not "add_item_cancel" in payload:
        add_good_to_order(order_id, category, articul, good, qty, unit)

    await update_order_message(callback, order_id)


@dp.message_callback(F.callback.payload[:8] == "del_item")
async def on_button(callback: MessageCallback):

    payload = callback.callback.payload
    order_id, articul = payload.split('|')[1:]
    
    if payload[:12] == "del_item_yes":  
        del_item(order_id, articul)
  
    await update_order_message(callback, order_id)


@dp.message_callback(F.callback.payload[:9] == "new_order")
async def on_button(callback: MessageCallback):
    
    payload = callback.callback.payload
    order_id = payload.split('|')[1]
    new_order_id = create_new_order(order_id)

    await answer_order_message(callback, new_order_id)

    #new_order_info = get_order_info(new_order_id)
    #info = get_order_info_text(new_order_info)
    #await callback.message.answer(
    #    text=info,
    #    attachments=[]
    #)



@dp.message_callback(F.callback.payload[:10] == "copy_order")
async def on_button(callback: MessageCallback):
    
    payload = callback.callback.payload
    order_id = payload.split('|')[1]
    new_order_id = copy_order(order_id)
  
    await answer_order_message(callback, new_order_id)


@dp.message_callback(F.callback.payload[:7] == "del_rem")
async def on_button(callback: MessageCallback):

    payload = callback.callback.payload
    order_id = payload.split('|')[1]
    
    if payload[:11] == "del_rem_yes":  
        del_rem(order_id)
  
    await update_order_message(callback, order_id)


@dp.message_callback(F.callback.payload[:13] == "show_category")
async def on_button(callback: MessageCallback):

    payload = callback.callback.payload
    category = payload.split('|')[1]
    
    info = get_category_goods(category)
  
    await callback.message.answer(
        text=info,
        attachments=[]
    ) 


# Обработчик нажатия кнопки "Начать" (событие BotStarted)
@dp.bot_started()
async def bot_started(event: BotStarted):

    # Правильное извлечение данных через объект user
    user_id = event.user.user_id
    user_first_name = event.user.first_name
    user_last_name = getattr(event.user, 'last_name', None)

    # Если у клиента нет заказа в работе, создаём его
    ensure_new_order(user_id, user_first_name, user_last_name)

    # Получаем номер заказа в работе у клиента
    current_order_id = get_current_order_id(user_id)
    current_order_info = get_order_info(current_order_id)
    info = get_order_info_text(current_order_info)

    builder = InlineKeyboardBuilder()
    builder.row(
        CallbackButton(
            text="Новый",
            payload=f"new_order|{current_order_id}"
        ),
        CallbackButton(
            text="Копировать",
            payload=f"copy_order|{current_order_id}"
        )
    )

    order_info = get_order_info(current_order_id)
    info = get_order_info_text(order_info)

    if order_info['order_items'] or order_info['order_state']['order_rem']:
        keyboard = [builder.as_markup()]
    else:
        keyboard = []

    # ✅ Отправка сообщения через метод бота
    await event.bot.send_message(
        chat_id=event.chat_id,
        text=info,
        attachments=keyboard
    )


# Обработчик команды /start
@dp.message_created(Command('start'))
async def hello(event: MessageCreated):
    await event.message.answer("Пример чат-бота для MAX 💙")


async def main():

    # await bot.set_commands(
    #    BotCommand(name="start", description="Запустить бота"),
    #    BotCommand(name="help", description="Показать справку"),
    #    BotCommand(name="catalog", description="Показать каталог"),
    #)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())