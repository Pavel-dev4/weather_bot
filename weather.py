import requests
import os
import asyncio
import schedule
import time
from telegram import Bot, Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.error import TelegramError
from threading import Thread
from telegram import Update, InputFile
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from dotenv import load_dotenv



load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')
WEATHER_TOKEN = os.getenv('WEATHER_TOKEN')
CHAT_ID = None
city = 'Moscow'

# Инициализируем бота
bot = Bot(token=BOT_TOKEN)

class Weather():
  def __init__(self):
    pass


  def get_weather(self, city):
    api_key = 'YOUR_API_KEY'
    url = f'http://api.weatherapi.com/v1/forecast.json?key={WEATHER_TOKEN}&q={city}&lang=ru'
    try:
      response = requests.get(url)
      data = response.json()
      output_message_data = f"Температура: {data['current']['temp_c']}°C\n" + f"Погода: {data['current']['condition']['text']}\n"
        
    except Exception as e:
      print(f"Ошибка: {e}")
    return data, output_message_data


  def precipitation(self, text):
    rain = ['дожд', 'ливни', 'гроз']
    snow = ['снег', 'снежно', 'метель']
    else_conds = ['солнечно', 'облачн']
    if any([x in text for x in rain]):
      return 'возьми зонт, будет дождь'
    elif any([x in text for x in snow]):
      return 'не забудь шапку, будет снег'
    else:
      return ''


  def process_temp(self, temperature: float):
    if temperature > 30:
      return 'Надень футболку и шорты'
    elif temperature > 20:
      return 'Надень футболку и джинсы'
    elif temperature > 10:
      return 'Прохладно, надень кофту и джинсы'
    elif temperature > 0:
      return 'Свежо, надень куртку, кофту и штаны'
    elif temperature > -10:
      return 'Холодно, надень куртку, кофту и нулевые штаны'
    elif temperature > -15:
      return 'Морозно, надень зимнюю куртку, кофту и нулевые штаны'
    else:
      return 'Бррррр, надень зимнюю куртку, кофту, нулевые штаны и теплые носки'


  def weather_process(self):
    data, output_message_data = self.get_weather(city)
    message_temp = self.process_temp(float(data['forecast']['forecastday'][0]['day']['maxtemp_c']))
    message_prec = self.precipitation(data['forecast']['forecastday'][0]['day']['condition']['text'])
    
    if message_prec:
      print(message_temp + ', а еще ' + message_prec)
      output_message_data += message_temp + ', а еще ' + message_prec
    else:
      print(message_temp)
      output_message_data += message_temp
    return output_message_data


  async def send_daily_message(self):
    try:
      message = self.weather_process()
      await self.context.bot.send_message(chat_id=self.update.effective_chat.id, text=message)
      # print(f"Сообщение отправлено в {time.strftime('%H:%M:%S')}")
    except TelegramError as e:
      print(f"Ошибка отправки сообщения: {e}")

  def run_async_function(func):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(func())
    loop.close()


  def scheduled_task():
    run_async_function(send_daily_message)


  def schedule_thread():
    # schedule.every().day.at("10:00").do(scheduled_task)
    schedule.every(1).minutes.do(scheduled_task)
    print("Бот запущен! Ожидаем 10:00 утра...")    
    while True:
      schedule.run_pending()
      time.sleep(1)


  async def main(self, update, context):
    self.context = context
    self.update = update
    await self.send_daily_message()


if __name__ == "__main__":
    weather = Weather()
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("update", weather.main))
    application.run_polling()