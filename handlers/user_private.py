from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext


from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Librory, Users
from sqlalchemy.future import select

from kbds.reply import start_kb, edit_kb, delete_kb, delete1_kb, Premium_kb, create_list_kb
from ai.chat_gpt import prompt_gpt_sentences, check_forbidden_word, prompt_photo

router_user_private = Router()


@router_user_private.message(CommandStart())
async def start_cmd(message: Message):

    user_name = message.from_user.first_name
    await message.answer_sticker("CAACAgIAAxkBAAIBAme-1qijyYh-iGpvzFw-zeh9ELa7AALdDgACTV3wSyj9qXggllKeNgQ")
    await message.answer(f'Привет, <b>{user_name}</b>!\n'
                         "🐋 Я MrWhale — твой дружелюбный помощник в изучении иностранных слов.\n\n"
                         "Вместе мы сделаем процесс лёгким и увлекательным! Я подберу для тебя примеры, помогу запомнить новые слова и погружу в настоящий контекст.\n"
                         "Давай начнём? Тогда прочитай небольшую инструкцию и вперед! 😊\n", reply_markup=start_kb.as_markup())

@router_user_private.message(Command('instruction'))
async def instruction_cmd(message: Message):
    await message.answer(f"Как пользоваться MrWhale? 🐋\n\n"
                        "🔹 <b>Добавить слово</b> – введи специальный символ решётки и следом через пробел свое слово:\n<b>  # (твоё слово)  </b>\nЯ подберу для него контекст.\n\n"
                        "🔹 <b>Изменить контекст</b> – если пример не подошёл, нажми кнопку <b>«Изменить»</b>, и я сгенерирую новый.\n\n"  
                        "🔹 <b>Сохранить</b> – когда найдёшь лучший вариант, нажми <b>«Сохранить»</b>, и я запомню слово вместе с его контекстом.\n\n"  
                        "❗ Помни: я за дружелюбное общение, поэтому ненормативная лексика не допускается. Давай учиться с комфортом! 😊\n")
    await message.answer_sticker("CAACAgIAAxkBAAIBDGe-11e9Ubp7EHOYlKPMkll7ka9dAAImEAACd6nwSz-0HCT4F5QqNgQ")
    

@router_user_private.callback_query(F.data == "instruction")
async def send_instruction_callback(callback: CallbackQuery):
    await callback.message.edit_text(f"Как пользоваться MrWhale? 🐋\n\n"
                        "🔹 <b>Добавить слово</b> – введи специальный символ решётки и следом через пробел свое слово:\n<b>  # (твоё слово)  </b>\nЯ подберу для него контекст.\n\n"
                        "🔹 <b>Изменить контекст</b> – если пример не подошёл, нажми кнопку <b>«Изменить»</b>, и я сгенерирую новый.\n\n"  
                        "🔹 <b>Сохранить</b> – когда найдёшь лучший вариант, нажми <b>«Сохранить»</b>, и я запомню слово вместе с его контекстом.\n\n"  
                        "❗ Помни: я за дружелюбное общение, поэтому ненормативная лексика не допускается. Давай учиться с комфортом! 😊\n", reply_markup=start_kb.as_markup())
    await callback.answer()

@router_user_private.callback_query(F.data == "more_info")
async def send_instruction_callback(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text("О сервисе MrWhale\n\n"
                                "MrWhale — это интеллектуальный Telegram-бот, созданный для помощи в изучении иностранных слов. Основная функция бота — генерация контекста для заданного слова, что делает процесс запоминания более естественным и эффективным.\n\n"
                                "🔹 Как это работает?\n"
                                "Пользователь вводит слово, а бот формирует пять интересных предложений, демонстрируя его использование в разных ситуациях. Это помогает лучше понять значение слова и закрепить его в памяти.\n\n"
                                "🔹 Дополнительные возможности:\n"
                                "Автоматическое сохранение слов в базе данных.\n"
                                "Статистика по изученным словам и их использованию.\n"
                                "Интерактивные элементы, такие как стикеры для ассоциаций.\n\n"
                                "MrWhale — ваш персональный помощник в расширении словарного запаса! 🚀\n", reply_markup=start_kb.as_markup())
    


# Ввод слова и его дальнейшее преоброзование
async def add_user_Users(session: AsyncSession, username: str):
    query = select(Users).where(Users.user == username)
    result = await session.execute(query)
    user = result.scalars().first()

    if not user:
        new_user = Users(user=username)
        session.add(new_user)
        await session.commit()
  

async def add_word_Librory(session: AsyncSession, user_id: int, word: str, dis: str, photo: str):
    new_data = Librory(user_id=user_id, word=word, discription=dis, photo=photo)
    session.add(new_data)
    await session.commit() 


@router_user_private.message(F.text.contains('#'))
async def request_to_AI(message: Message, session: AsyncSession, state: FSMContext):
    bot_message = await message.answer("Один момент! Я уже придумываю для тебя предлжения")
    if message.text.split()[0] == "#":

        word = message.text.split()[1].lower()
        if check_forbidden_word(word):
            await message.answer("Эй! Ты что удумал здесь писать! Вот так ты значит обо мне!\n Я дам тебе еще шанс все исправить\n - /instruction")
            await message.answer_sticker("CAACAgIAAxkBAAIBCme-1tLPTluRcdR3GuqDJvKalBnUAAI1DwAC4pLwS9rITLHqRwM8NgQ")
            return
        

        query = select(Librory.word).where(Librory.word == word)
        result = await session.execute(query)
        words = result.scalars().first()
        if words:
            await message.answer("У тебя уже есть точно такое же слово! Если нужно, попробуй его изменить, вызвав команду\n - /list")
            await message.answer_sticker("CAACAgIAAxkBAAIBCme-1tLPTluRcdR3GuqDJvKalBnUAAI1DwAC4pLwS9rITLHqRwM8NgQ")
            return

        photo = prompt_photo(word)
        bot_message = await bot_message.edit_text("Почти все готово!")
        prompt = prompt_gpt_sentences(word)
        
        user_id = str(message.from_user.id)
        await add_user_Users(session, user_id)

        answ1 = "Отлично, я создал несколько предложений с твоим словом! Вот они:😄\n\n"
        answ2 = "Если что-то не подходит, не переживай! Ты можешь легко изменить контекст, просто нажми кнопку <b>«Изменить»</b>, и я сгенерирую новые примеры. 😉"

        await bot_message.edit_text(answ1 + f"<i>{prompt}</i>" + "\n\n" + answ2, reply_markup=edit_kb.as_markup())

        photo_mes = await message.answer_photo(photo)
        await state.update_data(word=word,user_id=user_id, prompt=prompt, photo=photo, last_mes=photo_mes.message_id)
    else:
        await message.answer("Хм.. Я почему-то не могу понять, что ты хочешь")
        await message.answer_sticker("CAACAgIAAxkBAAIBCGe-1svhpLYowwTwcBKiEV0l-DebAAIfDAACv385SXlban8nVbGvNgQ")


@router_user_private.callback_query(F.data == "edit")
async def edit_data(callback: CallbackQuery, session: AsyncSession, state: FSMContext):
    await callback.answer()

    data = await state.get_data()
    word = data.get("word")

    prompt = prompt_gpt_sentences(word)
    await state.update_data(prompt=prompt, word=word)
    
    answ1 = "Я придумал новый контекст! Вот новые предложения для тебя😊:\n\n"
    answ2 = "Не совсем то, что хотел? Нажми на кнопку <b>«Изменить»</b>, и я подберу другие варианты для твоего слова! 🖋️"

    await callback.message.edit_text(answ1 + prompt + "\n\n" + answ2, reply_markup=edit_kb.as_markup())


@router_user_private.callback_query(F.data == "save")
async def save_data(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    await callback.answer()

    data = await state.get_data()
    word = data.get("word")
    prompt = data.get("prompt")
    user_id = data.get("user_id")
    photo = data.get("photo")
    photo_mes = data.get("last_mes")

    await add_word_Librory(session, user_id=user_id, word=word, dis=prompt, photo=photo)
    await session.commit()
    
    await callback.bot.delete_message(chat_id=callback.message.chat.id,message_id=photo_mes)

    await callback.message.edit_text("Успешно сохранено! Теперь ты можешь найти слова в своем списке, введя команду:🐋\n - /list")
    await state.clear()

@router_user_private.callback_query(F.data == "cancel")
async def cancel(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await state.clear()
    await callback.message.edit_text("Почему же так? Давай попробуем другое слово! 🐋")



# комманда list и ее дальнейшее использование
@router_user_private.message(Command('list'))
async def digit_cmd(message: Message, session: AsyncSession, state: FSMContext):

    user_id = str(message.from_user.id)
    query = select(Librory.word).where(Librory.user_id == user_id)
    result = await session.execute(query)
    words = result.scalars().all()

    await state.update_data(user_id=user_id)

    if not words:
        await message.answer("Хмм... Я почему-то не нашел твоих сохраненых слов. 📝. Ты точно их <b>сохранял</b>?")
        await message.answer_sticker("CAACAgIAAxkBAAIBCme-1tLPTluRcdR3GuqDJvKalBnUAAI1DwAC4pLwS9rITLHqRwM8NgQ")
        return
    
    keyboard = create_list_kb(words)
    await message.answer("🐋Ого! Вот и твой список! Выбери слово:", reply_markup=keyboard)


@router_user_private.callback_query(F.data)
async def show_dis(callback: CallbackQuery, session: AsyncSession, state: FSMContext):
    
    data = await state.get_data()
    user_id = data.get("user_id")

    if callback.data == "delete":
        await callback.answer()

        word = data.get("word")

        query_d = select(Librory).where(Librory.word==word)
        result_d = await session.execute(query_d)
        row_to_delete = result_d.scalars().first()
        await session.delete(row_to_delete)
        await session.commit()

        query = select(Librory.word).where(Librory.user_id == user_id)
        result = await session.execute(query)
        words = result.scalars().all()
        await session.commit()

        if not words:
            await callback.message.edit_text("🐋Это что такое!? Ты удалил все слова? Мы больше не встретимся? ")
            return
    
        keyboard = create_list_kb(words)
        await callback.message.edit_text("🐋Ого! Вот и твой список! Выбери слово:", reply_markup=keyboard)


    elif callback.data == "back":
        await callback.answer()

        query = select(Librory.word).where(Librory.user_id == user_id)
        result = await session.execute(query)
        words = result.scalars().all()

        if not words:
            await callback.message.edit_text("Хмм... Я почему-то не нашел твоих сохраненых слов. Ты точно их <b>сохранял</b>?📝")
            await callback.message.answer_sticker("CAACAgIAAxkBAAIBCme-1tLPTluRcdR3GuqDJvKalBnUAAI1DwAC4pLwS9rITLHqRwM8NgQ")
            return
    
        keyboard = create_list_kb(words)
        try:
            await callback.message.edit_text(
                "🐋Ого! Вот и твой список! Выбери слово:",
                reply_markup=keyboard
            )
        except Exception as edit_error:
            # Если не получилось отредактировать - удаляем старое и отправляем новое
            await callback.message.delete()
            await callback.message.answer(
                "🐋Ого! Вот и твой список! Выбери слово:",
                reply_markup=keyboard
            )


    elif callback.data == "photo_w":
        word = data.get("word")
        await callback.answer()
        query_p = select(Librory.photo).where(Librory.word == word)
        result_p = await session.execute(query_p)
        photo_url = result_p.scalar()
        await callback.message.delete()  # Удаляем предыдущее сообщение
        await callback.message.answer_photo(photo_url, reply_markup=delete1_kb.as_markup())
       
    else:
        await callback.answer()
        query = select(Librory.discription).where(Librory.word == callback.data)
        result = await session.execute(query)


        await state.update_data(word=callback.data, user_id=user_id)

        dis = result.scalars().first()
        await callback.message.edit_text("Я нашел то, что ты хотел!😊\n" + str(callback.data) + ":\n" + str(dis), reply_markup=delete_kb.as_markup())
        




@router_user_private.message(Command('premium'))
async def premium_cmd(message: Message, session: AsyncSession):
    await message.answer("🔥Расширь возможности бота с подпиской!🔥\n\n"
                         "🔹 <b>Базовая</b> (100₽) – получай <b>+20</b> генераций каждый день. Отличный старт!\n\n"
                         "🔹 <b>Продвинутая</b> (250₽) – <b>+40</b> генераций ежедневно <b>+ доступ к ленте популярных слов</b>. Больше слов – больше возможностей!\n\n"
                         "🔹 👑 <b>Премиум</b> (500₽)👑  – <b>безлимит генераций</b>, <b>лента популярных слов</b> и <b>объяснение грамматики</b>. Максимум пользы!\n\n"
                         "📌 Подписка окупается уже в первый день! Выбирай свой уровень и учись без ограничений! 🚀\n\n", reply_markup=Premium_kb.as_markup())


@router_user_private.callback_query(F.data == "base_p")
async def cancel(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await callback.message.edit_text("Вы активировали базовую подписку")

# @router_user_private.message()
# async def get_sticker_id(message: Message):
#     if message.sticker:
#         await message.answer(f"Sticker ID: {message.sticker.file_id}")
