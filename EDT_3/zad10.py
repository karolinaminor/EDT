import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
import numpy as np
import pytesseract


def extract_text_from_image(image_path: str) -> str:
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Nie udało się wczytać pliku graficznego.")

        # powiększenie 3x dla wyraźnych krawędzi liter
        img = cv2.resize(img, None, fx=3.0, fy=3.0, interpolation=cv2.INTER_CUBIC)
        b, g, r = cv2.split(img)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # wykrycie białego prostokąta przez kanał Blue
        _, white_box_mask = cv2.threshold(b, 200, 255, cv2.THRESH_BINARY)
        contours_box, _ = cv2.findContours(white_box_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        largest_box = max(contours_box, key=cv2.contourArea)
        bx, by, bw, bh = cv2.boundingRect(largest_box)

        # maska tekstu na czarnym tle (z lekkim zwiężeniem grubego napisu Kraków)
        _, text_mask = cv2.threshold(gray, 100, 255, cv2.THRESH_BINARY)
        text_mask[by:by + bh, bx:bx + bw] = 0
        text_mask = cv2.erode(text_mask, np.ones((2, 2), np.uint8), iterations=1)

        # wyodrębnienie tylko pomarańczowego napisu z białego prostokąta (odrzuca zielone gwiazdki)
        box_r = r[by:by + bh, bx:bx + bw]
        box_b = b[by:by + bh, bx:bx + bw]
        orange_text = np.where((box_r > 180) & (box_b < 170), 255, 0).astype(np.uint8)
        text_mask[by:by + bh, bx:bx + bw] = orange_text

        # grupowanie liter w osobne linie tekstu i odfiltrowanie gwiazdek
        line_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (65, 10))
        dilated = cv2.dilate(text_mask, line_kernel, iterations=1)
        line_contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        boxes = [cv2.boundingRect(c) for c in line_contours]
        boxes.sort(key=lambda box: (box[1] // 40, box[0]))

        extracted_lines = []
        for x, y, w, h in boxes:
            if w > 60 and h > 20 and (w / float(h)) > 1.8:
                crop = text_mask[y:y + h, x:x + w]
                crop_bw = cv2.bitwise_not(crop)
                crop_padded = cv2.copyMakeBorder(
                    crop_bw, 25, 25, 25, 25, cv2.BORDER_CONSTANT, value=255
                )
                line_text = pytesseract.image_to_string(
                    crop_padded, lang="pol", config=r"--oem 3 --psm 7"
                ).strip()
                if len(line_text) > 2:
                    extracted_lines.append(line_text)

        return "\n".join(extracted_lines)

    except Exception as ex:
        messagebox.showerror("Błąd OCR", f"Błąd OCR: {ex}")
        return ""


def open_image():
    file_path = filedialog.askopenfilename(
        title="Wybierz obrazek",
        filetypes=[("Pliki graficzne", "*.jpg *.jpeg *.png *.bmp *.tif")]
    )
    if file_path:
        extracted_text = extract_text_from_image(file_path)
        txt_result.delete("1.0", tk.END)
        txt_result.insert(tk.END, extracted_text)


root = tk.Tk()
root.title("TextIMG - Zadanie 10 (wersja ulepszona)")
root.geometry("550x350")

btn_img = tk.Button(root, text="Wczytaj obrazek", command=open_image, padx=20, pady=10)
btn_img.pack(pady=20)

txt_result = tk.Text(root, height=12, width=60)
txt_result.pack(padx=20, pady=10)

root.mainloop()
