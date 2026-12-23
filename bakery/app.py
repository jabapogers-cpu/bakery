# точка входа: uvicorn app:app --reload
import db
from core import app

# при импорте эти файлы добавляют свои маршруты
import routes.admin
import routes.auth
import routes.errors
import routes.map
import routes.shop
import routes.users
import routes.worker

db.init_db()
