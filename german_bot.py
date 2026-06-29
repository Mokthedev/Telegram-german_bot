from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# Dictionnaire de traductions avec leçons, quiz et progression
translations = {
    "fr": {
        "start": "Bienvenue ! Choisis une option :",
        "lesson": "Commencer une leçon",
        "quiz": "Faire un quiz",
        "menu": "🏠 Menu principal",
        "choose_lang": "Choisis ta langue :",
        "lesson_texts": [
            "🇩🇪 Leçon 1 : Les salutations\n\nHallo = Bonjour\nGuten Morgen = Bonjour (le matin)",
            "🇩🇪 Leçon 2 : Les couleurs\n\nRot = Rouge\nBlau = Bleu\nGrün = Vert",
            "🇩🇪 Leçon 3 : Les chiffres\n\nEins = Un\nZwei = Deux\nDrei = Trois"
        ],
        "quiz_questions": [
            ("❓ Comment dit-on 'Bonjour' en allemand ?", "Hallo", ["Hallo", "Tschüss"]),
            ("❓ Que signifie 'Rot' ?", "Rouge", ["Bleu", "Rouge"]),
            ("❓ Que signifie 'Zwei' ?", "Deux", ["Un", "Deux"])
        ],
        "correct": "✅ Bonne réponse !",
        "wrong": "❌ Mauvaise réponse. La bonne réponse était :",
        "progress": "📚 Progression : {}/{} leçons et quiz complétés."
    },
    "en": {
        "start": "Welcome! Choose an option:",
        "lesson": "Start a lesson",
        "quiz": "Take a quiz",
        "menu": "🏠 Main menu",
        "choose_lang": "Choose your language:",
        "lesson_texts": [
            "🇩🇪 Lesson 1: Greetings\n\nHallo = Hello\nGuten Morgen = Good morning",
            "🇩🇪 Lesson 2: Colors\n\nRot = Red\nBlau = Blue\nGrün = Green",
            "🇩🇪 Lesson 3: Numbers\n\nEins = One\nZwei = Two\nDrei = Three"
        ],
        "quiz_questions": [
            ("❓ How do you say 'Hello' in German?", "Hallo", ["Hallo", "Tschüss"]),
            ("❓ What does 'Rot' mean?", "Red", ["Blue", "Red"]),
            ("❓ What does 'Zwei' mean?", "Two", ["One", "Two"])
        ],
        "correct": "✅ Correct!",
        "wrong": "❌ Wrong. The correct answer was:",
        "progress": "📚 Progress: {}/{} lessons and quizzes completed."
    },
    "ar": {
        "start": "مرحبًا! اختر خيارًا:",
        "lesson": "ابدأ درسًا",
        "quiz": "اختبر نفسك",
        "menu": "🏠 القائمة الرئيسية",
        "choose_lang": "اختر لغتك:",
        "lesson_texts": [
            "🇩🇪 الدرس 1: التحيات\n\nHallo = مرحبًا\nGuten Morgen = صباح الخير",
            "🇩🇪 الدرس 2: الألوان\n\nRot = أحمر\nBlau = أزرق\nGrün = أخضر",
            "🇩🇪 الدرس 3: الأرقام\n\nEins = واحد\nZwei = اثنان\nDrei = ثلاثة"
        ],
        "quiz_questions": [
            ("❓ كيف نقول 'مرحبًا' بالألمانية؟", "Hallo", ["Hallo", "Tschüss"]),
            ("❓ ماذا تعني 'Rot'؟", "أحمر", ["أزرق", "أحمر"]),
            ("❓ ماذا تعني 'Zwei'؟", "اثنان", ["واحد", "اثنان"])
        ],
        "correct": "✅ إجابة صحيحة!",
        "wrong": "❌ إجابة خاطئة. الإجابة الصحيحة هي:",
        "progress": "📚 التقدم: {}/{} دروس واختبارات مكتملة."
    }
}

user_lang = {}
user_progress = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Français 🇫🇷", callback_data='lang_fr')],
        [InlineKeyboardButton("English 🇬🇧", callback_data='lang_en')],
        [InlineKeyboardButton("العربية 🇸🇦", callback_data='lang_ar')]
    ]
    await update.message.reply_text("Choose your language / Choisis ta langue / اختر لغتك:",
                                    reply_markup=InlineKeyboardMarkup(keyboard))

async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = query.data.split("_")[1]
    user_lang[query.from_user.id] = lang
    user_progress.setdefault(query.from_user.id, {"lesson": 0, "quiz": 0})
    await show_menu(query, lang)

async def show_menu(query, lang):
    trans = translations[lang]
    keyboard = [
        [InlineKeyboardButton(trans["lesson"], callback_data='lesson')],
        [InlineKeyboardButton(trans["quiz"], callback_data='quiz')]
    ]
    await query.edit_message_text(text=trans["start"], reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    lang = user_lang.get(user_id, 'fr')
    trans = translations[lang]

    if query.data == 'lesson':
        progress = user_progress[user_id]
        index = progress['lesson']
        if index < len(trans['lesson_texts']):
            text = trans['lesson_texts'][index]
            progress['lesson'] += 1
            await query.edit_message_text(text=f"{text}\n\n" + trans['progress'].format(progress['lesson'] + progress['quiz'], len(trans['lesson_texts']) + len(trans['quiz_questions'])),
                                          reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(trans["menu"], callback_data='menu')]]))
        else:
            await query.edit_message_text("✅ Toutes les leçons sont complétées.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(trans["menu"], callback_data='menu')]]))

    elif query.data == 'quiz':
        progress = user_progress[user_id]
        index = progress['quiz']
        if index < len(trans['quiz_questions']):
            question, correct_answer, options = trans['quiz_questions'][index]
            buttons = [[InlineKeyboardButton(opt, callback_data=f"quiz_{opt}")] for opt in options]
            context.user_data['correct'] = correct_answer
            progress['quiz'] += 1
            await query.edit_message_text(question, reply_markup=InlineKeyboardMarkup(buttons))
        else:
            await query.edit_message_text("✅ Tous les quiz sont complétés.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(trans["menu"], callback_data='menu')]]))

    elif query.data == 'menu':
        await show_menu(query, lang)

async def handle_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    lang = user_lang.get(user_id, 'fr')
    trans = translations[lang]
    selected = query.data.replace("quiz_", "")
    correct = context.user_data.get('correct', '')

    if selected == correct:
        result = trans["correct"]
    else:
        result = f"{trans['wrong']} {correct}."

    progress = user_progress[user_id]
    await query.edit_message_text(text=f"{result}\n\n" + trans['progress'].format(progress['lesson'] + progress['quiz'], len(trans['lesson_texts']) + len(trans['quiz_questions'])),
                                  reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(trans["menu"], callback_data='menu')]]))

# Lancement du bot
app = ApplicationBuilder().token("8127222293:AAHRCnsjIG0hx9Af-lfJap4a0zgumzr9_jk").build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(set_language, pattern="^lang_"))
app.add_handler(CallbackQueryHandler(handle_choice, pattern="^(lesson|quiz|menu)$"))
app.add_handler(CallbackQueryHandler(handle_quiz, pattern="^quiz_"))

app.run_polling()
