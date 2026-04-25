import os
from datetime import datetime
from flask import Flask, render_template, request
from flask_wtf import FlaskForm
from wtforms import IntegerField, SubmitField, BooleanField
from wtforms.validators import DataRequired, NumberRange
from werkzeug.utils import secure_filename
from utils import denoise_image, plot_histograms, plot_noise_distribution, add_timestamp_to_image

# Создаём приложение
app = Flask(__name__)

# Секретный ключ для защиты форм
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-here')

# Настройки для загрузки файлов
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

# Простая капча
SIMPLE_CAPTCHA_QUESTION = "Сколько будет 2 + 2?"
SIMPLE_CAPTCHA_ANSWER = "4"


class DenoiseForm(FlaskForm):
    """Форма для настройки шумоподавления"""
    kernel_size = IntegerField(
        'Размер фильтра (3, 5, 7, 9...)',
        validators=[
            DataRequired(message="Введите размер фильтра"),
            NumberRange(min=3, max=21, message="Размер должен быть от 3 до 21")
        ],
        default=5
    )
    add_timestamp = BooleanField('Добавить дату и время на изображение', default=False)
    submit = SubmitField('Обработать изображение')


@app.route('/', methods=['GET', 'POST'])
def index():
    """Главная страница с формой загрузки и обработки"""
    form = DenoiseForm()

    # Переменные для отображения результатов
    original_img = None
    processed_img = None
    hist_orig = None
    hist_proc = None
    noise_plot = None
    error_message = None

    if form.validate_on_submit():
        # ОТЛАДКА: проверяем значение чекбокса
        print(f"[DEBUG] Чекбокс 'Добавить дату' = {form.add_timestamp.data}")

        # Получаем капчу из формы
        captcha_answer = request.form.get('captcha_answer')

        # Проверяем капчу
        if captcha_answer != SIMPLE_CAPTCHA_ANSWER:
            error_message = "Неверный ответ на капчу! Попробуйте снова."
        else:
            # Получаем загруженный файл
            file = request.files.get('image')

            if file and file.filename:
                # Сохраняем исходное изображение
                filename = secure_filename(file.filename)
                original_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(original_path)
                original_img = f'uploads/{filename}'

                # Путь для обработанного изображения
                proc_filename = f'denoised_{filename}'
                proc_path = os.path.join(app.config['UPLOAD_FOLDER'], proc_filename)

                # Получаем размер фильтра
                kernel_size = form.kernel_size.data

                try:
                    # Применяем шумоподавление
                    denoise_image(original_path, proc_path, kernel_size)

                    # ОТЛАДКА: проверяем перед добавлением даты
                    print(f"[DEBUG] Перед проверкой чекбокса, значение = {form.add_timestamp.data}")

                    # Добавляем временную метку, если чекбокс отмечен
                    if form.add_timestamp.data:
                        print(f"[DEBUG] Чекбокс ОТМЕЧЕН! Добавляем дату на {proc_path}")
                        add_timestamp_to_image(proc_path, proc_path)
                        print("[DEBUG] Дата успешно добавлена")
                    else:
                        print("[DEBUG] Чекбокс НЕ ОТМЕЧЕН, дату не добавляем")

                    processed_img = f'uploads/{proc_filename}'

                    # Строим гистограммы (убираем расширение у имени файла)
                    name_without_ext = os.path.splitext(filename)[0]
                    proc_name_without_ext = os.path.splitext(proc_filename)[0]

                    hist_orig_path = os.path.join(app.config['UPLOAD_FOLDER'], f'hist_orig_{name_without_ext}.png')
                    hist_proc_path = os.path.join(app.config['UPLOAD_FOLDER'], f'hist_proc_{proc_name_without_ext}.png')
                    plot_histograms(original_path, proc_path, hist_orig_path, hist_proc_path)
                    hist_orig = f'uploads/hist_orig_{name_without_ext}.png'
                    hist_proc = f'uploads/hist_proc_{proc_name_without_ext}.png'

                    # Строим график шума
                    noise_path = os.path.join(app.config['UPLOAD_FOLDER'], f'noise_{name_without_ext}.png')
                    plot_noise_distribution(original_path, proc_path, noise_path)
                    noise_plot = f'uploads/noise_{name_without_ext}.png'

                except Exception as e:
                    error_message = f"Ошибка при обработке: {str(e)}"
                    print(f"[ERROR] {e}")
            else:
                error_message = "Пожалуйста, выберите файл изображения"

    return render_template(
        'index.html',
        form=form,
        original=original_img,
        processed=processed_img,
        hist_orig=hist_orig,
        hist_proc=hist_proc,
        noise_plot=noise_plot,
        error=error_message,
        captcha_question=SIMPLE_CAPTCHA_QUESTION
    )


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)