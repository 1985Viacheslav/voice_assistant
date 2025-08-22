import telebot
from telebot import types
import config
import io
import voice  # твой voice.py

bot = telebot.TeleBot(config.bot_token)

# Словарь для хранения выбора голоса пользователя
user_voice_choice = {}

@bot.message_handler(commands=['start'])
def start_handler(message):
    voices = voice.get_all_voices()
    if not voices:
        bot.send_message(message.chat.id, "Голоса сейчас недоступны.")
        return

    markup = types.InlineKeyboardMarkup(row_width=2)
    for v in voices:
        # callback_data = "voice_" + voice_id
        markup.add(types.InlineKeyboardButton(text=v["name"], callback_data=f"voice_{v['voice_id']}"))

    bot.send_message(message.chat.id, "Привет! Выбери голос для озвучки:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("voice_"))
def voice_selected(call):
    voice_id = call.data[len("voice_"):]
    user_voice_choice[call.from_user.id] = voice_id
    bot.answer_callback_query(call.id, f"Выбран голос.")
    bot.send_message(call.message.chat.id, "Отправь текст, который хочешь озвучить.")

@bot.message_handler(func=lambda message: message.from_user.id in user_voice_choice)
def text_to_speech(message):
    voice_id = user_voice_choice[message.from_user.id]
    text = message.text

    try:
        audio_bytes = voice.generate_voice_audio(voice_id, text)
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка при генерации аудио: {e}")
        return

    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = "voice.mp3"

    # Отправляем аудиофайл
    bot.send_audio(message.chat.id, audio_file, caption="Вот твоя озвучка!")

    # Отправляем голосовое сообщение
    audio_file.seek(0)
    bot.send_voice(message.chat.id, audio_file, caption="Голосовое сообщение с твоим текстом.")

if __name__ == "__main__":
    bot.infinity_polling()
