import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import os

# ฟังก์ชันเข้ารหัสวิดีโอ
def encrypt_video(input_file, output_file, key):
    cipher = AES.new(key, AES.MODE_GCM)
    nonce = cipher.nonce

    with open(input_file, 'rb') as infile, open(output_file, 'wb') as outfile:
        outfile.write(nonce)  # เขียน nonce ไว้ต้นไฟล์
        
        while True:
            chunk = infile.read(64 * 1024)  # อ่านทีละ chunk (64KB)
            if len(chunk) == 0:
                break
            encrypted_chunk = cipher.encrypt(chunk)
            outfile.write(encrypted_chunk)
        
        tag = cipher.digest()  # สร้างและเขียน tag (authentication tag)
        outfile.write(tag)

# ฟังก์ชันถอดรหัสวิดีโอ
def decrypt_video(input_file, output_file, key):
    try:
        with open(input_file, 'rb') as infile, open(output_file, 'wb') as outfile:
            nonce = infile.read(16)  # อ่าน nonce จากต้นไฟล์
            cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

            file_size = os.path.getsize(input_file)
            encrypted_data_size = file_size - 16 - 16  # ขนาดข้อมูลที่เข้ารหัส ลบ nonce และ tag
            encrypted_chunks = infile.read(encrypted_data_size)  # อ่านข้อมูลที่เข้ารหัส
            tag = infile.read(16)  # อ่าน tag

            decrypted_chunk = cipher.decrypt(encrypted_chunks)
            try:
                cipher.verify(tag)  # ตรวจสอบ tag ว่าถูกต้องหรือไม่
                outfile.write(decrypted_chunk)
                return True
            except ValueError:
                return False
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {e}")
        return False

# ฟังก์ชันเลือกไฟล์ต้นฉบับ
def browse_input_file():
    input_file = filedialog.askopenfilename(title="เลือกไฟล์วิดีโอ")
    input_entry.delete(0, tk.END)
    input_entry.insert(0, input_file)

# ฟังก์ชันเลือกไฟล์ปลายทาง
def browse_output_file():
    output_file = filedialog.asksaveasfilename(title="บันทึกไฟล์วิดีโอเป็น", defaultextension=".mp4")
    output_entry.delete(0, tk.END)
    output_entry.insert(0, output_file)

# ฟังก์ชันบันทึกคีย์ลงไฟล์
def save_key_to_file(key, output_file):
    key_file = output_file + "_key.txt"
    with open(key_file, 'w') as kf:
        kf.write(f"Key (hex): {key.hex()}\n")
    messagebox.showinfo("คีย์ถูกบันทึกแล้ว", f"คีย์ถูกบันทึกใน '{key_file}'")

# ฟังก์ชันเริ่มต้นการเข้ารหัส
def start_encryption():
    input_file = input_entry.get()
    output_file = output_entry.get()

    if not input_file or not output_file:
        messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกข้อมูลให้ครบถ้วน")
        return

    key = get_random_bytes(16)  # AES-128
    encrypt_video(input_file, output_file, key)

    save_key_to_file(key, output_file)
    messagebox.showinfo("สำเร็จ", f"วิดีโอ '{input_file}' ถูกเข้ารหัสและบันทึกเป็น '{output_file}' เรียบร้อยแล้ว")

# ฟังก์ชันเริ่มต้นการถอดรหัส
def start_decryption():
    input_file = input_entry.get()
    output_file = output_entry.get()
    key = key_entry.get()

    if not input_file or not output_file or not key:
        messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกข้อมูลให้ครบถ้วน")
        return

    key_bytes = bytes.fromhex(key)
    success = decrypt_video(input_file, output_file, key_bytes)

    if success:
        messagebox.showinfo("สำเร็จ", f"วิดีโอ '{input_file}' ถูกถอดรหัสและบันทึกเป็น '{output_file}' เรียบร้อยแล้ว")
    else:
        messagebox.showerror("ข้อผิดพลาด", "การตรวจสอบ tag ล้มเหลวหรือเกิดข้อผิดพลาดระหว่างการถอดรหัส")

# ฟังก์ชันเลือกโหมดการทำงาน (เข้ารหัสหรือถอดรหัส)
def on_mode_change(event):
    mode = mode_var.get()
    if mode == "เข้ารหัส":
        key_entry.grid_remove()
    else:
        key_entry.grid()

# สร้างหน้าต่างหลัก
root = tk.Tk()
root.title("การเข้ารหัส/ถอดรหัสวิดีโอ")

# ใช้ธีม TTK เพื่อให้ GUI ดูทันสมัยมากขึ้น
style = ttk.Style(root)
style.theme_use("clam")

# ตัวเลือกโหมดการทำงาน (เข้ารหัส/ถอดรหัส)
mode_var = tk.StringVar()
mode_combobox = ttk.Combobox(root, textvariable=mode_var, values=["เข้ารหัส", "ถอดรหัส"], state="readonly")
mode_combobox.grid(row=0, column=1, padx=10, pady=10)
mode_combobox.bind("<<ComboboxSelected>>", on_mode_change)
mode_combobox.set("เข้ารหัส")  # ค่าเริ่มต้น

ttk.Label(root, text="เลือกโหมด:").grid(row=0, column=0, padx=10, pady=10)

# เลือกไฟล์ต้นฉบับ
ttk.Label(root, text="ไฟล์ต้นฉบับ:").grid(row=1, column=0, padx=10, pady=10)
input_entry = ttk.Entry(root, width=50)
input_entry.grid(row=1, column=1, padx=10, pady=10)
ttk.Button(root, text="เลือกไฟล์", command=browse_input_file).grid(row=1, column=2, padx=10, pady=10)

# เลือกไฟล์ปลายทาง
ttk.Label(root, text="ไฟล์ปลายทาง:").grid(row=2, column=0, padx=10, pady=10)
output_entry = ttk.Entry(root, width=50)
output_entry.grid(row=2, column=1, padx=10, pady=10)
ttk.Button(root, text="เลือกไฟล์", command=browse_output_file).grid(row=2, column=2, padx=10, pady=10)

# ป้อนคีย์ (สำหรับถอดรหัสเท่านั้น)
ttk.Label(root, text="คีย์ (hex):").grid(row=3, column=0, padx=10, pady=10)
key_entry = ttk.Entry(root, width=50)
key_entry.grid(row=3, column=1, padx=10, pady=10)
key_entry.grid_remove()  # ซ่อนคีย์เริ่มต้น

# ปุ่มดำเนินการตามโหมดที่เลือก
ttk.Button(root, text="เริ่ม", command=lambda: start_encryption() if mode_var.get() == "เข้ารหัส" else start_decryption()).grid(row=4, column=1, padx=10, pady=20)

# เริ่มต้น GUI event loop
root.mainloop()
