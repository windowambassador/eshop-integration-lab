# Интеграционная проверка каталога и корзины eShopOnWeb

Пять сценариев КТ-4 выполняются через HTTP после совместного запуска Web, PublicApi и SQL Server. Проверки связывают каталог с карточкой товара, постраничной выдачей, фильтрами и корзиной гостя. Каждая проверка создаёт отдельную HTTP-сессию.

Стенд запускает [eShopOnWeb](https://github.com/dotnet-architecture/eShopOnWeb/tree/4da8212117e87d808d4bbc7da6286fd2147ce606). Проверки каталога и корзины находятся в `check_catalog.py`.

## Запуск в PowerShell

```powershell
./scripts/Prepare-Environment.ps1
docker compose up -d --build --wait
python check_catalog.py
docker compose stop
```

Витрина доступна на порту 19301, API на 19302. Пароль локального SQL Server создаётся при подготовке и хранится в исключённом из Git файле .env. Для тестов достаточно Python 3 и стандартной библиотеки.

