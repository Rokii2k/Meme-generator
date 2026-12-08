
# Osnovna Python slika
FROM python:3.12-slim

# Delovna mapa znotraj kontejnerja
WORKDIR /app

# Kopiranje datoteke z odvisnostmi
COPY requirements.txt .

# Namestitev potrebnih knjižnic
RUN pip install --no-cache-dir -r requirements.txt

# Kopiranje celotnega projekta
COPY . .

# Nastavitev vrat aplikacije
ENV PORT=5000

# Izpostavitev vrat
EXPOSE 5000

# Zagon Flask aplikacije
CMD ["python", "app.py"]
