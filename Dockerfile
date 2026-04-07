FROM python:3.10-slim

WORKDIR /app

# Ensure standard output is not buffered
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run inference baseline by default when container starts
CMD ["python", "inference.py"]
