import wikipedia
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, filters
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ForceReply

TOKEN = "8585768796:AAHhvdgg2RPw8S9gjBlSvKUpALwIPKxR-R4"

# Configurar Wikipedia en español
wikipedia.set_lang("es")
MAX_CAPTION = 1024

# --- Comando /start con menú ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Buscar biografía", callback_data="buscar")],
        [InlineKeyboardButton("Ayuda", callback_data="ayuda")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "¡Hola! Soy tu bot chismoso 😄\nElige una opción:",
        reply_markup=reply_markup
    )

# --- Handler para los botones del menú ---
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "buscar":
        # Enviar un mensaje nuevo con ForceReply (no edit_message_text)
        await query.message.reply_text(
            "Escribe el nombre de la persona que quieres buscar:",
            reply_markup=ForceReply(selective=True)
        )
    elif query.data == "ayuda":
        await query.message.reply_text(
            "Instrucciones:\n"
            "- Para obtener una biografía, pulsa 'Buscar biografía' y escribe el nombre.\n"
            "- El bot buscará la información en Wikipedia y te enviará la biografía con imagen si está disponible.\n"
            "- Si no encuentra información en Wikipedia, te dará un enlace de Google."
        )

# --- Capturar el mensaje con el nombre (respuesta a ForceReply) ---
async def capture_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:  # Verifica que es respuesta a ForceReply
        nombre = update.message.text
        # Simula llamar a /bio con el nombre
        context.args = [nombre]
        await bio(update, context)

# --- Comando /bio ---
async def bio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) == 0:
        await update.message.reply_text(
            "Por favor escribe el nombre de alguien. Ejemplo: /bio Steve Jobs"
        )
        return

    nombre = " ".join(context.args)

    try:
        resultados = wikipedia.search(nombre, results=1)

        if resultados:
            titulo = resultados[0]
            page = wikipedia.page(titulo, auto_suggest=False, redirect=True)
            resumen = wikipedia.summary(titulo, sentences=10, auto_suggest=False, redirect=True)
            mensaje_completo = f"{resumen}\n\nMás info: {page.url}"

            img = None
            for posible_img in reversed(page.images):
                if posible_img.lower().endswith((".jpg", ".png", ".jpeg")) and "upload.wikimedia.org" in posible_img:
                    img = posible_img
                    break

            caption = mensaje_completo
            if len(caption) > MAX_CAPTION:
                caption = caption[:MAX_CAPTION-3] + "..."

            if img:
                await update.message.reply_photo(photo=img, caption=caption)
                if len(mensaje_completo) > MAX_CAPTION:
                    await update.message.reply_text(mensaje_completo)
            else:
                await update.message.reply_text(mensaje_completo)
        else:
            busqueda = nombre.replace(" ", "+")
            link_google = f"https://www.google.com/search?q={busqueda}"
            await update.message.reply_text(
                f"No encontré información en Wikipedia 😔\n"
                f"Pero puedes buscarlo en Google aquí:\n{link_google}"
            )

    except wikipedia.exceptions.DisambiguationError as e:
        opciones = "\n".join(e.options[:5])
        await update.message.reply_text(
            f"El nombre es ambiguo, intenta ser más específico. Algunas opciones:\n{opciones}"
        )
    except wikipedia.exceptions.PageError:
        busqueda = nombre.replace(" ", "+")
        link_google = f"https://www.google.com/search?q={busqueda}"
        await update.message.reply_text(
            f"No encontré información en Wikipedia 😔\n"
            f"Pero puedes buscarlo en Google aquí:\n{link_google}"
        )
    except Exception as e:
        await update.message.reply_text(f"Ups, ocurrió un error: {e}")

# --- Main ---
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bio", bio))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, capture_name))
    app.run_polling()

if __name__ == "__main__":
    main()

