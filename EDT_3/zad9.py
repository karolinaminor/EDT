import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import pytesseract


def extract_text_from_image(image_path: str) -> str:
    try:
        img = Image.open(image_path)
        return pytesseract.image_to_string(img, lang="pol")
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
root.title("TextIMG - Zadanie 9 (wersja bazowa)")
root.geometry("550x350")

btn_img = tk.Button(root, text="Wczytaj obrazek", command=open_image, padx=20, pady=10)
btn_img.pack(pady=20)

txt_result = tk.Text(root, height=12, width=60)
txt_result.pack(padx=20, pady=10)

root.mainloop()

