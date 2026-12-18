import os
import ssl
import certifi
import httpx

local_cert = os.path.join(os.path.dirname(__file__), "russian_trusted_root_ca.cer")
combined_ca = "/tmp/combined_ca.pem"
SSL_CONTEXT = False

if os.path.exists(local_cert):
    try:
        with open(local_cert, "rb") as f:
            raw_cert = f.read().strip()

        if b"-----BEGIN CERTIFICATE-----" not in raw_cert:
            pem_cert = ssl.DER_cert_to_PEM_cert(raw_cert).encode("utf-8")
        else:
            pem_cert = raw_cert

        with open(certifi.where(), "rb") as f1, open(combined_ca, "wb") as out:
            out.write(f1.read() + b"\n" + pem_cert + b"\n")

        # Проверяем, что получившийся файл валиден для OpenSSL
        SSL_CONTEXT = ssl.create_default_context(cafile=combined_ca)
        print("✅ Сертификат Минцифры успешно подключен")
    except Exception as e:
        SSL_CONTEXT = False
        print(f"⚠️ Файл сертификата не подошел ({e}), проверка SSL отключена")
else:
    print("⚠️ Файл russian_trusted_root_ca.cer не найден, проверка SSL отключена")

# Подменяем SSL на уровне транспорта httpx
_old_transport_init = httpx.AsyncHTTPTransport.__init__

def _new_transport_init(self, *args, **kwargs):
    kwargs["verify"] = SSL_CONTEXT
    _old_transport_init(self, *args, **kwargs)

httpx.AsyncHTTPTransport.__init__ = _new_transport_init

import asyncio
from maxbot.bot import Bot
from maxbot.dispatcher import Dispatcher

from handlers import start, menu

BOT_TOKEN = os.getenv("MAX_BOT_TOKEN") or os.getenv("MAX_TOKEN") or os.getenv("BOT_TOKEN")

print(f"TOKEN: {BOT_TOKEN[:10] if BOT_TOKEN else 'НЕ НАЙДЕН'}...")

if not BOT_TOKEN:
    raise SystemExit("❌ Токен не найден. Проверьте переменные окружения MAX_BOT_TOKEN / MAX_TOKEN / BOT_TOKEN")

bot = Bot(BOT_TOKEN)
dp = Dispatcher(bot)

start.register(dp, bot)
menu.register(dp, bot)

if __name__ == "__main__":
    asyncio.run(dp.run_polling())
