# Gunakan image Python resmi
FROM python:3.9

# Pindah ke direktori kerja
WORKDIR /code

# Copy requirements dan install
COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# Copy semua file kode Anda
COPY . .

# Buat folder untuk upload dan beri akses tulis (wajib di Hugging Face)
RUN mkdir -p temp_uploads
RUN chmod -R 777 temp_uploads

# Hugging Face Spaces WAJIB menggunakan port 7860
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]