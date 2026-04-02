"""
Модуль для обработки изображений: шумоподавление, построение гистограмм и графика шума
"""

import numpy as np
import matplotlib

matplotlib.use('Agg')  # Бэкенд без GUI (для работы на сервере)
import matplotlib.pyplot as plt
from PIL import Image
import cv2


def denoise_image(input_path, output_path, kernel_size):
    """
    Удаление шума с помощью медианного фильтра

    Параметры:
        input_path (str): путь к исходному изображению
        output_path (str): путь для сохранения обработанного изображения
        kernel_size (int): размер ядра фильтра (3, 5, 7...). Чем больше, тем сильнее сглаживание
    """
    # Загружаем изображение
    img = cv2.imread(input_path)

    # Применяем медианный фильтр (отлично убирает шум, сохраняя границы)
    # kernel_size должен быть нечётным числом
    if kernel_size % 2 == 0:
        kernel_size += 1  # делаем нечётным, если вдруг чётное
    denoised = cv2.medianBlur(img, kernel_size)

    # Сохраняем результат
    cv2.imwrite(output_path, denoised)


def get_histogram_data(img_path):
    """
    Возвращает массивы значений для каналов R, G, B изображения

    Параметры:
        img_path (str): путь к изображению

    Возвращает:
        tuple: (r_flatten, g_flatten, b_flatten) — одномерные массивы значений каналов
    """
    img = np.array(Image.open(img_path).convert('RGB'))
    r = img[:, :, 0].flatten()
    g = img[:, :, 1].flatten()
    b = img[:, :, 2].flatten()
    return r, g, b


def plot_histograms(orig_path, proc_path, hist_orig_path, hist_proc_path):
    """
    Строит и сохраняет гистограммы распределения цветов (RGB) для двух изображений

    Параметры:
        orig_path (str): путь к исходному изображению
        proc_path (str): путь к обработанному изображению
        hist_orig_path (str): путь для сохранения гистограммы исходного (без расширения)
        hist_proc_path (str): путь для сохранения гистограммы обработанного (без расширения)
    """
    # Гистограмма для исходного изображения
    plt.figure(figsize=(8, 4))
    r, g, b = get_histogram_data(orig_path)
    plt.hist(r, bins=256, color='red', alpha=0.5, label='Красный (R)')
    plt.hist(g, bins=256, color='green', alpha=0.5, label='Зелёный (G)')
    plt.hist(b, bins=256, color='blue', alpha=0.5, label='Синий (B)')
    plt.title('Гистограмма распределения цветов (Исходное изображение)')
    plt.xlabel('Значение цвета (0-255)')
    plt.ylabel('Количество пикселей')
    plt.legend()
    plt.tight_layout()
    plt.savefig(hist_orig_path + '.png')
    plt.close()

    # Гистограмма для обработанного изображения
    plt.figure(figsize=(8, 4))
    r, g, b = get_histogram_data(proc_path)
    plt.hist(r, bins=256, color='red', alpha=0.5, label='Красный (R)')
    plt.hist(g, bins=256, color='green', alpha=0.5, label='Зелёный (G)')
    plt.hist(b, bins=256, color='blue', alpha=0.5, label='Синий (B)')
    plt.title('Гистограмма распределения цветов (После шумоподавления)')
    plt.xlabel('Значение цвета (0-255)')
    plt.ylabel('Количество пикселей')
    plt.legend()
    plt.tight_layout()
    plt.savefig(hist_proc_path + '.png')
    plt.close()


def plot_noise_distribution(orig_path, proc_path, noise_path):
    """
    Строит и сохраняет график распределения шума (разница между исходным и обработанным)

    Параметры:
        orig_path (str): путь к исходному изображению
        proc_path (str): путь к обработанному изображению
        noise_path (str): путь для сохранения графика шума (без расширения)
    """
    # Загружаем изображения как массивы
    img_orig = np.array(Image.open(orig_path).convert('L'))  # в оттенки серого
    img_proc = np.array(Image.open(proc_path).convert('L'))

    # Вычисляем шум = разница между исходным и обработанным (по модулю)
    noise = np.abs(img_orig.astype(np.int16) - img_proc.astype(np.int16))
    noise_flat = noise.flatten()

    # Строим гистограмму шума
    plt.figure(figsize=(8, 4))
    plt.hist(noise_flat, bins=50, color='purple', alpha=0.7, edgecolor='black')
    plt.title('График распределения шума (разница между изображениями)')
    plt.xlabel('Интенсивность шума (0-255)')
    plt.ylabel('Количество пикселей')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(noise_path + '.png')
    plt.close()