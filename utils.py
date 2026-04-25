import cv2
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
from datetime import datetime
import os


def denoise_image(input_path, output_path, kernel_size):
    """Применяет медианный фильтр для шумоподавления изображения"""
    img = cv2.imread(input_path)
    denoised_img = cv2.medianBlur(img, kernel_size)
    cv2.imwrite(output_path, denoised_img)


def plot_histograms(original_path, processed_path, output_hist_orig_path, output_hist_proc_path):
    """Строит гистограммы распределения цветов RGB"""
    img_orig = cv2.imread(original_path)
    img_proc = cv2.imread(processed_path)

    img_orig_rgb = cv2.cvtColor(img_orig, cv2.COLOR_BGR2RGB)
    img_proc_rgb = cv2.cvtColor(img_proc, cv2.COLOR_BGR2RGB)

    colors = ('red', 'green', 'blue')
    channel_ids = (0, 1, 2)

    # Гистограмма для исходного
    plt.figure(figsize=(10, 6))
    for channel_id, color in zip(channel_ids, colors):
        histogram = cv2.calcHist([img_orig_rgb], [channel_id], None, [256], [0, 256])
        plt.plot(histogram, color=color, label=f'{color.upper()} канал')
    plt.title('Гистограмма распределения цветов (Исходное изображение)')
    plt.xlabel('Интенсивность пикселей')
    plt.ylabel('Количество пикселей')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(output_hist_orig_path, dpi=100, bbox_inches='tight')
    plt.close()

    # Гистограмма для обработанного
    plt.figure(figsize=(10, 6))
    for channel_id, color in zip(channel_ids, colors):
        histogram = cv2.calcHist([img_proc_rgb], [channel_id], None, [256], [0, 256])
        plt.plot(histogram, color=color, label=f'{color.upper()} канал')
    plt.title('Гистограмма распределения цветов (После шумоподавления)')
    plt.xlabel('Интенсивность пикселей')
    plt.ylabel('Количество пикселей')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(output_hist_proc_path, dpi=100, bbox_inches='tight')
    plt.close()


def plot_noise_distribution(original_path, processed_path, output_path):
    """Строит график распределения шума"""
    img_orig = cv2.imread(original_path)
    img_proc = cv2.imread(processed_path)

    noise = cv2.absdiff(img_orig, img_proc)
    noise_gray = cv2.cvtColor(noise, cv2.COLOR_BGR2GRAY)

    plt.figure(figsize=(10, 6))
    plt.hist(noise_gray.ravel(), bins=50, range=(0, 255), color='purple', alpha=0.7)
    plt.title('График распределения шума')
    plt.xlabel('Интенсивность шума')
    plt.ylabel('Количество пикселей')
    plt.grid(True, alpha=0.3)
    plt.savefig(output_path, dpi=100, bbox_inches='tight')
    plt.close()


def add_timestamp_to_image(image_path, output_path):
    """Накладывает на изображение текущую дату и время (увеличенный шрифт)"""
    from PIL import ImageDraw, ImageFont

    # Открываем изображение
    img = Image.open(image_path)

    if img.mode != 'RGB':
        img = img.convert('RGB')

    draw = ImageDraw.Draw(img)

    # Получаем текущую дату и время
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[DEBUG] Добавляем дату: {timestamp}")

    # Пытаемся загрузить большой шрифт
    try:
        # Для Windows
        font = ImageFont.truetype("arial.ttf", 32)
    except:
        try:
            # Для Linux/macOS
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
        except:
            # Если шрифт не загрузился, используем стандартный (но он маленький)
            font = ImageFont.load_default()
            print("[DEBUG] Стандартный шрифт (будет маленький)")

    # Получаем размер текста (разные способы для разных версий PIL)
    try:
        # Для новых версий Pillow
        bbox = draw.textbbox((0, 0), timestamp, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    except:
        # Для старых версий
        text_width = len(timestamp) * 18
        text_height = 35

    # Позиция: правый нижний угол
    margin = 20
    x = img.width - text_width - margin
    y = img.height - text_height - margin

    # Рисуем полупрозрачную чёрную подложку (побольше)
    padding = 12
    draw.rectangle(
        [x - padding, y - padding, x + text_width + padding, y + text_height + padding],
        fill=(0, 0, 0, 180)  # чёрный с прозрачностью
    )

    # Рисуем белый текст
    draw.text((x, y), timestamp, fill=(255, 255, 255), font=font)

    # Сохраняем
    img.save(output_path)
    print(f"[DEBUG] Дата '{timestamp}' добавлена (размер шрифта ~32)")