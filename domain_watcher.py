import time
import os
import smtplib
from email.message import EmailMessage
import whois
from pathlib import Path

DOMAIN = os.getenv("DOMAIN")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "1800"))

SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
MAIL_TO = os.getenv("MAIL_TO")

FLAG_FILE = Path("/data/mail_sent.flag")


def domain_is_available(domain: str) -> bool:
    try:
        w = whois.whois(domain)
        return not bool(w.domain_name)
    except Exception:
        return True


def send_mail(domain: str):
    msg = EmailMessage()
    msg["Subject"] = f"🚨 Domain verfügbar: {domain}"
    msg["From"] = SMTP_USER
    msg["To"] = MAIL_TO

    # 🔥 Priorität setzen
    msg["X-Priority"] = "1"
    msg["Priority"] = "urgent"
    msg["Importance"] = "high"

    msg.set_content(
        f"🚀 Die Domain {domain} ist jetzt VERFÜGBAR!\n\n"
        f"Schnell registrieren!"
    )

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)

    FLAG_FILE.touch()  # Mail als "gesendet" markieren


def main():
    print(f"Überwache Domain: {DOMAIN}", flush=True)

    while True:
        if domain_is_available(DOMAIN):
            if FLAG_FILE.exists():
                print("Domain verfügbar, Mail bereits gesendet", flush=True)
            else:
                print("Domain verfügbar – Mail wird gesendet", flush=True)
                send_mail(DOMAIN)
            time.sleep(3600)  # weiterlaufen, aber nichts mehr tun
        else:
            print("Domain noch registriert", flush=True)

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
