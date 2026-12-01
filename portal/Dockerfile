# Step 1 of the lab: start SLIM. python:3.12-slim is Debian with only what Python needs.
FROM python:3.12-slim
WORKDIR /app
# Dependencies first, code second: the pip layer stays cached when you only change app.py
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
# Never run as root inside the container
RUN useradd --create-home portal
USER portal
ENV PORT=8080
EXPOSE 8080
# Cloud Run, GKE and Swarm all start the container with this command
CMD exec gunicorn --bind :$PORT --workers 1 --threads 4 app:app
