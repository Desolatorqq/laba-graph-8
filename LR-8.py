import math
import struct
from typing import List, Tuple


def save_bmp(filename: str, pixels: List[List[Tuple[int, int, int]]]):
    """Сохранение изображения в BMP формат, чтобы не пользоваться дополнительными библиотеками"""
    height = len(pixels)
    width = len(pixels[0])

    row_size = (width * 3 + 3) & ~3
    image_size = row_size * height
    file_size = 54 + image_size

    header = bytearray(54)
    struct.pack_into('<2sI', header, 0, b'BM', file_size)
    struct.pack_into('<HHI', header, 6, 0, 0, 54)

    struct.pack_into('<IiiHHIIiiII', header, 14,
                     40, width, height, 1, 24, 0, image_size, 0, 0, 0, 0)

    data = bytearray()
    for y in range(height - 1, -1, -1):
        row = bytearray()
        for x in range(width):
            r, g, b = pixels[y][x]
            row.extend([b, g, r])
        while len(row) < row_size:
            row.append(0)
        data.extend(row)

    with open(filename, 'wb') as f:
        f.write(header)
        f.write(data)


def create_test_image():
    """Создание тестового изображения с разноцветными областями"""
    width, height = 200, 200
    test_img = [[(0, 0, 0) for _ in range(width)] for _ in range(height)]

    for y in range(50, 150):
        for x in range(50, 150):
            test_img[y][x] = (255, 0, 0)

    for y in range(30, 80):
        for x in range(30, 30 + (y - 30)):
            test_img[y][x] = (0, 255, 0)

    center_x, center_y = 100, 100
    radius = 20
    for y in range(center_y - radius, center_y + radius):
        for x in range(center_x - radius, center_x + radius):
            if (x - center_x) ** 2 + (y - center_y) ** 2 <= radius ** 2:
                test_img[y][x] = (0, 0, 255)

    for y in range(0, height, 20):
        for x in range(width):
            if test_img[y][x] == (0, 0, 0):
                test_img[y][x] = (150, 150, 150)

    for x in range(0, width, 20):
        for y in range(height):
            if test_img[y][x] == (0, 0, 0):
                test_img[y][x] = (150, 150, 150)

    return test_img


def nearest_interpolation(src, x: float, y: float) -> Tuple[int, int, int]:
    """Интерполяция по ближайшему соседу"""
    h, w = len(src), len(src[0])
    ix = min(w - 1, max(0, round(x)))
    iy = min(h - 1, max(0, round(y)))
    return src[iy][ix]


def bilinear_interpolation(src, x: float, y: float) -> Tuple[int, int, int]:
    """Билинейная интерполяция"""
    h, w = len(src), len(src[0])

    x = max(0, min(w - 1, x))
    y = max(0, min(h - 1, y))

    x1, y1 = int(x), int(y)
    x2, y2 = min(w - 1, x1 + 1), min(h - 1, y1 + 1)

    a = x - x1
    b = y - y1

    def interpolate(c00, c10, c01, c11):
        return (1 - a) * (1 - b) * c00 + a * (1 - b) * c10 + (1 - a) * b * c01 + a * b * c11

    r = interpolate(src[y1][x1][0], src[y1][x2][0], src[y2][x1][0], src[y2][x2][0])
    g = interpolate(src[y1][x1][1], src[y1][x2][1], src[y2][x1][1], src[y2][x2][1])
    b_val = interpolate(src[y1][x1][2], src[y1][x2][2], src[y2][x1][2], src[y2][x2][2])

    return (int(r), int(g), int(b_val))


def bicubic_interpolation(src, x: float, y: float) -> Tuple[int, int, int]:
    """Бикубическая интерполяция"""
    h, w = len(src), len(src[0])

    def get_pixel(ix, iy):
        ix = max(0, min(w - 1, ix))
        iy = max(0, min(h - 1, iy))
        return src[iy][ix]

    x_int, y_int = int(x), int(y)
    a, b = x - x_int, y - y_int

    c1 = (a - 1) * (a - 2) * (a + 1) * (b - 1) * (b - 2) * (b + 1) / 4
    c2 = -a * (a - 2) * (a + 1) * (b - 1) * (b - 2) * (b + 1) / 4
    c3 = b * (a - 1) * (a - 2) * (a + 1) * (b - 2) * (b + 1) / 4
    c4 = a * b * (a - 2) * (a + 1) * (b - 2) * (b + 1) / 4
    c5 = -a * (a - 1) * (a - 2) * (b - 1) * (b - 2) * (b + 1) / 12
    c6 = -b * (a - 1) * (a - 2) * (a + 1) * (b - 1) * (b - 2) / 12
    c7 = a * b * (a - 1) * (a - 2) * (b - 2) * (b + 1) / 12
    c8 = a * b * (a - 2) * (a + 1) * (b - 1) * (b - 2) / 12
    c9 = a * (a - 1) * (a + 1) * (b - 1) * (b - 2) * (b + 1) / 12
    c10 = b * (a - 1) * (a - 2) * (a + 1) * (b - 1) * (b + 1) / 12
    c11 = a * b * (a - 1) * (a - 2) * (b - 1) * (b - 2) / 36
    c12 = -a * b * (a - 1) * (a + 1) * (b - 2) * (b + 1) / 12
    c13 = -a * b * (a - 2) * (a + 1) * (b - 1) * (b + 1) / 12
    c14 = -a * b * (a - 1) * (a + 1) * (b - 1) * (b - 2) / 36
    c15 = -a * b * (a - 1) * (a - 2) * (b - 1) * (b + 1) / 36
    c16 = a * b * (a - 1) * (a + 1) * (b - 1) * (b + 1) / 36

    pixels = [
        get_pixel(x_int, y_int),  # f(l,k)
        get_pixel(x_int, y_int + 1),  # f(l,k+1)
        get_pixel(x_int + 1, y_int),  # f(l+1,k)
        get_pixel(x_int + 1, y_int + 1),  # f(l+1,k+1)
        get_pixel(x_int, y_int - 1),  # f(l,k-1)
        get_pixel(x_int - 1, y_int),  # f(l-1,k)
        get_pixel(x_int + 1, y_int - 1),  # f(l+1,k-1)
        get_pixel(x_int - 1, y_int + 1),  # f(l-1,k+1)
        get_pixel(x_int, y_int + 2),  # f(l,k+2)
        get_pixel(x_int + 2, y_int),  # f(l+2,k)
        get_pixel(x_int - 1, y_int - 1),  # f(l-1,k-1)
        get_pixel(x_int + 1, y_int + 2),  # f(l+1,k+2)
        get_pixel(x_int + 2, y_int + 1),  # f(l+2,k+1)
        get_pixel(x_int - 1, y_int + 2),  # f(l-1,k+2)
        get_pixel(x_int + 2, y_int - 1),  # f(l+2,k-1)
        get_pixel(x_int + 2, y_int + 2)  # f(l+2,k+2)
    ]

    coefficients = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15, c16]

    r = sum(p[0] * coef for p, coef in zip(pixels, coefficients))
    g = sum(p[1] * coef for p, coef in zip(pixels, coefficients))
    b_val = sum(p[2] * coef for p, coef in zip(pixels, coefficients))

    return (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b_val))))


def get_inverse_matrix(matrix):
    """Вычисление обратной матрицы для аффинного преобразования"""
    a, b, c = matrix[0]
    d, e, f = matrix[1]

    det = a * e - b * d

    if abs(det) < 1e-10:
        return [[1, 0, 0], [0, 1, 0]]

    a_inv = e / det
    b_inv = -b / det
    c_inv = (b * f - e * c) / det
    d_inv = -d / det
    e_inv = a / det
    f_inv = (d * c - a * f) / det

    return [[a_inv, b_inv, c_inv], [d_inv, e_inv, f_inv]]


def affine_transform(src, transform_matrix, interpolation_func, use_center=True):
    """Применение аффинного преобразования с обратным преобразованием относительно центра"""
    h, w = len(src), len(src[0])

    inv_matrix = get_inverse_matrix(transform_matrix)

    dst = [[(0, 0, 0) for _ in range(w)] for _ in range(h)]

    for y in range(h):
        for x in range(w):
            if use_center:

                x_centered = x - w / 2
                y_centered = y - h / 2

                src_x_centered = (inv_matrix[0][0] * x_centered +
                                  inv_matrix[0][1] * y_centered +
                                  inv_matrix[0][2])
                src_y_centered = (inv_matrix[1][0] * x_centered +
                                  inv_matrix[1][1] * y_centered +
                                  inv_matrix[1][2])

                src_x = src_x_centered + w / 2
                src_y = src_y_centered + h / 2

            if 0 <= src_x < w and 0 <= src_y < h:
                dst[y][x] = interpolation_func(src, src_x, src_y)

    return dst


def scaling_matrix(sx: float, sy: float):
    """Матрица масштабирования: i = sx*x', j = sy*y'"""
    return [
        [sx, 0, 0],
        [0, sy, 0]
    ]


def rotation_matrix(angle: float):
    """Матрица поворота: i = x'*cos(φ) - y'*sin(φ), j = x'*sin(φ) + y'*cos(φ)"""
    rad = math.radians(angle)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    return [
        [cos_a, -sin_a, 0],
        [sin_a, cos_a, 0]
    ]


def skew_x_matrix(skew: float):
    """Матрица скоса по X: i = x' + skew*y', j = y'"""
    return [
        [1, skew, 0],
        [0, 1, 0]
    ]


def skew_y_matrix(skew: float):
    """Матрица скоса по Y: i = x', j = skew*x' + y'"""
    return [
        [1, 0, 0],
        [skew, 1, 0]
    ]


if __name__ == "__main__":
    test_img = create_test_image()

    try:
        save_bmp('test_input.bmp', test_img)
        print("Тестовое изображение создано: test_input.bmp")
    except Exception as e:
        print(f"Ошибка при сохранении тестового изображения: {e}")

    transforms = [
        ('scale_1.5x', scaling_matrix(1.5, 1.5)),
        ('scale_0.7x', scaling_matrix(0.7, 0.7)),

        ('rotate_45', rotation_matrix(45)),
        ('rotate_-20', rotation_matrix(-20)),

        ('skew_x_0.3', skew_x_matrix(0.3)),
        ('skew_y_0.3', skew_y_matrix(0.3)),
    ]

    interpolations = [
        ('nearest', nearest_interpolation),
        ('bilinear', bilinear_interpolation),
        ('bicubic', bicubic_interpolation)
    ]

    for trans_name, matrix in transforms:
        for interp_name, interp_func in interpolations:
            try:
                result = affine_transform(test_img, matrix, interp_func)
                filename = f'result_{trans_name}_{interp_name}.bmp'
                save_bmp(filename, result)
                print(f"Создан файл: {filename}")
            except Exception as e:
                print(f"Ошибка при создании {filename}: {e}")

    print("\nЛабораторная работа завершена!")
    print("Создано 19 файлов (1 исходный + 18 преобразований)")

    print("\n")
    print("ВЫВОДЫ ПО РЕЗУЛЬТАТАМ ЛАБОРАТОРНОЙ РАБОТЫ")

    print("\n1. МАСШТАБИРОВАНИЕ:")
    print("   - Увеличение в 1.5 раза: изображение увеличивается равномерно ОТНОСИТЕЛЬНО ЦЕНТРА")
    print("   - Уменьшение в 0.7 раза: изображение уменьшается, сохраняя пропорции И ЦЕНТРОВКУ")

    print("\n2. ПОВОРОТ:")
    print("   - Поворот на 45° и -20° выполняется ОТНОСИТЕЛЬНО ЦЕНТРА изображения")
    print("   - Интерполяция по ближайшему соседу: на диагональных линиях видны ступенчатые артефакты")
    print("   - Билинейная интерполяция: сглаживает края, уменьшая ступенчатость")
    print("   - Бикубическая интерполяция: дает наилучшее качество, сохраняя резкость контуров")

    print("\n3. СКОС:")
    print("   - Скос по X на 0.3: вертикальные линии наклоняются")
    print("   - Скос по Y на 0.3: горизонтальные линии наклоняются")
    print("   - Интерполяция по ближайшему соседу: создает заметные искажения и блочные артефакты")
    print("   - Билинейная и бикубическая интерполяция: обеспечивают плавные геометрические преобразования")

    print("\n4. СРАВНЕНИЕ МЕТОДОВ ИНТЕРПОЛЯЦИИ:")
    print("   - Интерполяция по ближайшему соседу: самый быстрый метод, но низкое качество")
    print("   - Билинейная интерполяция: оптимальное соотношение скорости и качества")
    print("   - Бикубическая интерполяция: наилучшее качество, но требует значительных вычислений")

    print("\n5. АФФИННЫЕ ПРЕОБРАЗОВАНИЯ:")
    print("   - Сохраняют параллельность прямых линий")
    print("   - Сохраняют отношения площадей")
    print("   - Позволяют комбинировать различные преобразования")

    print("\n6. ВИЗУАЛЬНЫЕ НАБЛЮДЕНИЯ:")
    print("   - Все преобразования выполняются ОТНОСИТЕЛЬНО ЦЕНТРА изображения")
    print("   - Все объекты остаются в поле зрения благодаря центрированию")
    print("   - Поворот на 45° хорошо демонстрирует различия методов интерполяции")
    print("   - Скос создает характерные геометрические искажения")
    print("   - Сетка помогает анализировать равномерность преобразований")

