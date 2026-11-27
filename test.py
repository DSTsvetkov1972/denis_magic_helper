auth_token="An_Sx6HQ9HDipJWf0IwoRsH7BJWcvj7V5C7G7RGEquHmJ5EdXlKuwGmTzgO4aZ6bQtgHRGJrDBf7bODmWu6QfbghY48oDPOsqrF7oeg1e20fEffmM_zrH85AUl84c8F_yLCXMpY3s0FAFkMQc1bT1BJJE9iDU4lPngj3vG1-qFeJVnR88Qja73oudnzvpIRzNnW__mRAq51tlWX2vlR0ZPeK0NSj_ElN3rsnFvoFL1pQ4DsrQfHYuxOkwA4cdnAPDErA9Hc9Ty26pmdqEO18y9E_1KjdFzylto-9LJGemnzkLzrJSmdn2DCwg22IDUrQa-a61T6rc2oceQPUcWv-3cCguRJg-tcUp5UnZvXVffo8umm2KP-IBsKAks1evIXFIgKw5uI0U0l70sckPEYKZDGDR31N3t1167rwJFr-AejGxRz8_D2yjpYfBuhkMmiEQvjVYnQeUSbB9Ri7HnM0rWfYmLb3j5uwXKlVJJJ44YYUoA-r09NDENRsJBQU257Ee-Rvssw2B2TmnX8lP73IvI_jM1Sywt35s6A8thtR1rytvfjQ9kFdmcjkwAw0Ry_eYstuPxLNyDvNFvGMBTZ7R1NnSLDueGzLtqqmz6jXrUcIXvXC_tnXQz_dAkHdONBhsiSxsgeQo4HVzkDavIBr6fTqVrmvy-CHKOyLkSnElMm7mqUBB3__HQ2uyvSamICztbKBi-o"
viewerId=109967565
chat_id = -79552113612839
"""
from MaxBridge import MaxAPI

api = MaxAPI(auth_token=auth_token)
# Получение истории сообщений, count — количество записей
history = api.get_history(chat_id=viewerId, count=50)

print(history)
"""
import asyncio
from pymax import Client, Message

client = Client(phone="+79166091444", work_dir="cache", session_name="main.db")

@client.on_start()
async def on_start(client: Client) -> None:
    # Пример: получить последние 50 сообщений из чата с ID 123456
    # backward — количество сообщений для извлечения (по умолчанию около 40)
    history = await client.fetch_history(chat_id=chat_id, backward=50)
    
    if history:
        print(f"Успешно получено {len(history)} сообщений:")
        for msg in history:
            print(f"[{msg.id}] {msg}")
    else:
        print("История сообщений пуста или не удалось получить.")

@client.on_message()
async def echo(message: Message) -> None:
    # Если сообщение содержит текст, отправляем его обратно
    if message.text:
        await client.send_message(
            chat_id=message.chat_id,
            text=f"Вы сказали: {message.text}"
        )


async def main() -> None:
    await client.start()

if __name__ == "__main__":
    asyncio.run(main())