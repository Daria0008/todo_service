Чтобы запустить приложение:
1. Установите зависимости `pip install -m requirements.txt`
2. Запустите сервер и приложение `uvicorn main:app --reload`
3. Перейдите на `http://127.0.0.1:8000/docs`

Через Docker:
1. Для загрузки образа используйте `docker pull ds1011/todo_service:latest`
2. Запустить приложение: `docker run -d -p 8000:80 -v todo_service:/app/data ds1011/todo_service:latest`
3. После этого приложение станет доступно по адресу: `http://localhost:8000`