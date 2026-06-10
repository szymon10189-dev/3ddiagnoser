docker build -t moja-aplikacja-fastapi .
docker run -d --name fastapi-container -p 8000:8000 moja-aplikacja-fastapi