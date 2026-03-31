FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt /app/requirements.txt

# Convert UTF-16 requirements (common from Windows PowerShell redirection) to UTF-8 if needed.
RUN python -c "from pathlib import Path; p=Path('/app/requirements.txt'); b=p.read_bytes();\
text=(b.decode('utf-16') if b.startswith((b'\xff\xfe', b'\xfe\xff')) else b.decode('utf-8'));\
p.write_text(text, encoding='utf-8')" \
    && pip install --no-cache-dir -r /app/requirements.txt

COPY . /app

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
