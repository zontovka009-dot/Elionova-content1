import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

# ==================== КОНФИГУРАЦИЯ ====================
TOKEN = '8285893140:AAEzkr-_J12AAHZoXMyBKPTkhr7J2uw0H2g'
ADMIN_IDS = [1554051346]

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Инициализация бота
bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# ==================== СОСТОЯНИЯ ДЛЯ FSM ====================
class WaitContent(StatesGroup):
    waiting_for_content = State()

# ==================== ХРАНИЛИЩЕ ====================
pending_content = {}
content_counter = 0

# ==================== ФУНКЦИИ ДЛЯ КЛАВИАТУР ====================
def get_admin_keyboard(content_id: int) -> InlineKeyboardMarkup:
    """Создает клавиатуру для админа с кнопками Принять/Отклонить"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Принять", callback_data=f"approve_{content_id}"),
            InlineKeyboardButton(text="❌ Отклонить", callback_data=f"reject_{content_id}")
        ]
    ])
    return keyboard

# ==================== КОМАНДА /start ====================
@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start - приветственное сообщение"""
    welcome_text = (
        "🎨 *Добро пожаловать в Elionova Art!*\n\n"
        "📸 *Как это работает:*\n"
        "1. Отправьте мне фото, видео или файл\n"
        "2. Ваш контент уйдет на модерацию\n"
        "3. После проверки вы получите уведомление\n\n"
        "✨ *Команды:*\n"
        "/start - Главное меню\n"
        "/help - Помощь\n"
        "/admin - Панель администратора\n\n"
        "💫 *Ждем ваши работы!*"
    )
    await message.answer(welcome_text, parse_mode="Markdown")

# ==================== КОМАНДА /help ====================
@dp.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help - инструкция по использованию"""
    help_text = (
        "📖 *Инструкция по использованию Elionova Art:*\n\n"
        "✏️ *Как отправить контент:*\n"
        "• Просто отправьте фото, видео или файл в этот чат\n"
        "• Бот автоматически примет его на модерацию\n"
        "• Поддерживаются форматы: JPG, PNG, GIF, MP4, MOV, PDF, PSD\n\n"
        "⏳ *Что происходит после отправки:*\n"
        "1. Контент отправляется администраторам\n"
        "2. Вы получаете сообщение 'Отправлено на модерацию'\n"
        "3. Администраторы проверяют контент\n"
        "4. Вы получаете уведомление о решении\n\n"
        "❓ *Вопросы:*\n"
        "По всем вопросам пишите администратору\n\n"
        "🔗 *Команды:*\n"
        "/start - Главное меню\n"
        "/help - Эта инструкция"
    )
    await message.answer(help_text, parse_mode="Markdown")

# ==================== КОМАНДА /admin ====================
@dp.message(Command("admin"))
async def cmd_admin(message: Message):
    """Обработчик команды /admin - панель администратора"""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("⛔ *Доступ запрещен!*\nЭта команда только для администраторов.", parse_mode="Markdown")
        return
    
    pending_count = len(pending_content)
    
    admin_text = (
        "👑 *Панель администратора Elionova Art*\n\n"
        f"📊 *Статистика:*\n"
        f"• На модерации: {pending_count} работ\n"
        f"• Всего обработано: {content_counter} работ\n\n"
        "📝 *Как модернировать:*\n"
        "• Новые работы приходят автоматически\n"
        "• Используйте кнопки 'Принять' или 'Отклонить'\n"
        "• Автор получит уведомление о вашем решении\n\n"
        "💡 *Совет:*\n"
        "При отклонении рекомендуется написать причину автору лично"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Посмотреть список работ", callback_data="list_pending")]
    ])
    
    await message.answer(admin_text, parse_mode="Markdown", reply_markup=keyboard)

# ==================== ОБРАБОТЧИК ФОТО ====================
@dp.message(F.photo)
async def handle_photo(message: Message):
    """Обработчик отправки фото"""
    global content_counter
    
    content_counter += 1
    content_id = content_counter
    
    content_info = {
        'user_id': message.from_user.id,
        'username': message.from_user.username,
        'full_name': message.from_user.full_name,
        'content_type': 'photo',
        'message': message,
        'file_id': message.photo[-1].file_id
    }
    pending_content[content_id] = content_info
    
    user_info = f"👤 От: @{message.from_user.username or message.from_user.full_name}\n🆔 ID: {message.from_user.id}"
    
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_photo(
                chat_id=admin_id,
                photo=message.photo[-1].file_id,
                caption=f"📥 *НОВЫЙ АРТ В Elionova Art!*\n\n{user_info}\n\n🆔 Номер: {content_id}\n📅 Дата: {message.date}",
                reply_markup=get_admin_keyboard(content_id),
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"Не удалось отправить админу {admin_id}: {e}")
    
    await message.answer(
        "✅ *Отлично!*\n\n"
        "Ваш арт отправлен на модерацию в Elionova Art.\n"
        "Мы сообщим вам, когда проверка будет завершена.\n\n"
        "Спасибо за ваш вклад! 🎨",
        parse_mode="Markdown"
    )

# ==================== ОБРАБОТЧИК ВИДЕО ====================
@dp.message(F.video)
async def handle_video(message: Message):
    """Обработчик отправки видео"""
    global content_counter
    
    content_counter += 1
    content_id = content_counter
    
    content_info = {
        'user_id': message.from_user.id,
        'username': message.from_user.username,
        'full_name': message.from_user.full_name,
        'content_type': 'video',
        'message': message,
        'file_id': message.video.file_id
    }
    pending_content[content_id] = content_info
    
    user_info = f"👤 От: @{message.from_user.username or message.from_user.full_name}\n🆔 ID: {message.from_user.id}"
    
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_video(
                chat_id=admin_id,
                video=message.video.file_id,
                caption=f"📥 *НОВОЕ ВИДЕО В Elionova Art!*\n\n{user_info}\n\n🆔 Номер: {content_id}",
                reply_markup=get_admin_keyboard(content_id),
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"Не удалось отправить админу {admin_id}: {e}")
    
    await message.answer(
        "✅ *Отлично!*\n\n"
        "Ваше видео отправлено на модерацию в Elionova Art.\n"
        "Мы сообщим вам о результате.\n\n"
        "Спасибо! 🎥",
        parse_mode="Markdown"
    )

# ==================== ОБРАБОТЧИК ДОКУМЕНТОВ ====================
@dp.message(F.document)
async def handle_document(message: Message):
    """Обработчик отправки файлов"""
    global content_counter
    
    content_counter += 1
    content_id = content_counter
    
    content_info = {
        'user_id': message.from_user.id,
        'username': message.from_user.username,
        'full_name': message.from_user.full_name,
        'content_type': 'document',
        'message': message,
        'file_id': message.document.file_id,
        'file_name': message.document.file_name
    }
    pending_content[content_id] = content_info
    
    user_info = f"👤 От: @{message.from_user.username or message.from_user.full_name}\n🆔 ID: {message.from_user.id}"
    
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_document(
                chat_id=admin_id,
                document=message.document.file_id,
                caption=f"📥 *НОВЫЙ ФАЙЛ В Elionova Art!*\n\n{user_info}\n\n📄 Имя: {message.document.file_name}\n🆔 Номер: {content_id}",
                reply_markup=get_admin_keyboard(content_id),
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"Не удалось отправить админу {admin_id}: {e}")
    
    await message.answer(
        f"✅ *Отлично!*\n\n"
        f"Ваш файл '{message.document.file_name}' отправлен на модерацию в Elionova Art.\n"
        f"Мы сообщим вам о результате.\n\n"
        f"Спасибо! 📄",
        parse_mode="Markdown"
    )

# ==================== ОБРАБОТЧИК КНОПКИ "ПРИНЯТЬ" ====================
@dp.callback_query(F.data.startswith("approve_"))
async def approve_content(callback: CallbackQuery):
    """Обработчик нажатия кнопки 'Принять'"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("⛔ У вас нет прав для этого действия", show_alert=True)
        return
    
    content_id = int(callback.data.split("_")[1])
    
    if content_id not in pending_content:
        await callback.answer("❌ Контент не найден", show_alert=True)
        return
    
    content_info = pending_content[content_id]
    user_id = content_info['user_id']
    
    try:
        await bot.send_message(
            user_id,
            "🎉 *Поздравляем!*\n\n"
            "Ваш контент прошел модерацию в Elionova Art и был одобрен! ✅\n\n"
            "Спасибо за ваш вклад в наше сообщество! 🎨\n\n"
            f"*Администратор:* @{callback.from_user.username}",
            parse_mode="Markdown"
        )
        
        await callback.message.edit_caption(
            caption=f"{callback.message.caption}\n\n✅ *ОДОБРЕНО* администратором @{callback.from_user.username}",
            parse_mode="Markdown"
        )
        
        del pending_content[content_id]
        
        await callback.answer("✅ Контент одобрен! Пользователь уведомлен", show_alert=True)
        
    except Exception as e:
        print(f"Ошибка при одобрении: {e}")
        await callback.answer("❌ Ошибка при отправке уведомления", show_alert=True)

# ==================== ОБРАБОТЧИК КНОПКИ "ОТКЛОНИТЬ" ====================
@dp.callback_query(F.data.startswith("reject_"))
async def reject_content(callback: CallbackQuery):
    """Обработчик нажатия кнопки 'Отклонить'"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("⛔ У вас нет прав для этого действия", show_alert=True)
        return
    
    content_id = int(callback.data.split("_")[1])
    
    if content_id not in pending_content:
        await callback.answer("❌ Контент не найден", show_alert=True)
        return
    
    content_info = pending_content[content_id]
    user_id = content_info['user_id']
    
    try:
        await bot.send_message(
            user_id,
            "😔 *Уведомление о модерации Elionova Art*\n\n"
            "К сожалению, ваш контент не прошел модерацию. ❌\n\n"
            "Возможные причины:\n"
            "• Несоответствие тематике сообщества\n"
            "• Нарушение правил Elionova Art\n"
            "• Технические проблемы с файлом\n\n"
            "Пожалуйста, ознакомьтесь с правилами и попробуйте снова!\n\n"
            f"*Администратор:* @{callback.from_user.username}",
            parse_mode="Markdown"
        )
        
        await callback.message.edit_caption(
            caption=f"{callback.message.caption}\n\n❌ *ОТКЛОНЕНО* администратором @{callback.from_user.username}",
            parse_mode="Markdown"
        )
        
        del pending_content[content_id]
        
        await callback.answer("❌ Контент отклонен! Пользователь уведомлен", show_alert=True)
        
    except Exception as e:
        print(f"Ошибка при отклонении: {e}")
        await callback.answer("❌ Ошибка при отправке уведомления", show_alert=True)

# ==================== ОБРАБОТЧИК КНОПКИ "СПИСОК РАБОТ" ====================
@dp.callback_query(F.data == "list_pending")
async def list_pending_content(callback: CallbackQuery):
    """Обработчик просмотра списка работ на модерации"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("⛔ Доступ запрещен", show_alert=True)
        return
    
    if not pending_content:
        await callback.message.answer("📭 *Нет работ на модерации в Elionova Art*", parse_mode="Markdown")
        await callback.answer()
        return
    
    list_text = "📋 *Список работ на модерации в Elionova Art:*\n\n"
    
    for content_id, content in pending_content.items():
        list_text += f"🆔 *ID {content_id}*\n"
        list_text += f"👤 От: @{content['username'] or content['full_name']}\n"
        list_text += f"📁 Тип: {content['content_type']}\n"
        list_text += f"📅 Дата: {content['message'].date}\n"
        list_text += "———————————\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Обновить", callback_data="list_pending")]
    ])
    
    await callback.message.answer(list_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

# ==================== ОБРАБОТЧИК НЕИЗВЕСТНЫХ СООБЩЕНИЙ ====================
@dp.message()
async def handle_unknown(message: Message):
    """Обработчик всех остальных сообщений"""
    await message.answer(
        "❓ *Неизвестная команда*\n\n"
        "Я понимаю только:\n"
        "• Отправку фото, видео или файлов\n"
        "• Команды /start, /help, /admin\n\n"
        "Отправьте мне арт или видео в Elionova Art, и я передам его на модерацию! 🎨",
        parse_mode="Markdown"
    )

# ==================== ЗАПУСК БОТА ====================
async def main():
    """Главная функция запуска бота"""
    print("🚀 Бот Elionova Art запускается...")
    print(f"📊 Администраторы: {ADMIN_IDS}")
    print("✅ Бот Elionova Art готов к работе!")
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())