#@id511201035090_bot
import os
from maxpyin import MaxBot, InlineKeyboard, CallbackButton

MAX_BOT_TOKEN   = "f9LHodD0cOJbWKR-nGwFni7WYT4I4Mh7_OjSYpkQ-jGN9API3gFLOFDknfYty5Cj6LaK0izaw2WLTz1rQ3Kp"
API     = "https://platform-api2.max.ru"
CA_BUNDLE = os.path.join(os.getcwd(),"ru-ca.pem")

print(os.path.exists(CA_BUNDLE))



def main():
    # token = os.environ["MAX_BOT_TOKEN"]
    with MaxBot(MAX_BOT_TOKEN, verify=CA_BUNDLE) as bot:
                # Слушаем как обычные сообщения, так и события нажатия на кнопки
        for update in bot.poll(types=["message_created", "message_callback"]):
            # Обрабатываем событие нажатия на кнопку (иначе бот может зависнуть или выдать ошибку)
            if update.update_type == "message_callback":
                callback = update.callback
                if callback and callback.callback_id:
                    bot.answer_callback(
                        callback.callback_id,
                        notification="Вы нажали на кнопку"
                    )
                continue

            # Обрабатываем обычные текстовые сообщения
            if update.update_type == "message_created" and update.message:
                message = update.message
                text = message.body.text if message.body and message.body.text else None
                
                if text:
                    # Создаём кнопку, текст которой совпадает с сообщением пользователя

                    keyboard = InlineKeyboard().add(
                        CallbackButton(text=text, payload="echo_button"),
                        CallbackButton(text=f"{text}_1", payload="echo_button")
                    )
                    
                    # Определяем, отправлять в личный диалог или в групповой чат
                    if message.recipient.chat_type == "dialog":
                        user_id, chat_id = message.sender.user_id, None
                    else:
                        user_id, chat_id = None, message.recipient.chat_id
                    
                    # Отправляем сообщение с кнопкой (текст сообщения можно оставить исходным или изменить)
                    bot.send_message(
                        text=f"Вы сказали: {text}",
                        user_id=user_id,
                        chat_id=chat_id,
                        attachments=[keyboard]
                    )

if __name__ == "__main__":
    main()