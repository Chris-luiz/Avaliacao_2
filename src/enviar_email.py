from email.message import EmailMessage
from dotenv import load_dotenv
from pathlib import Path
import smtplib
import os

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR.parent / ".env")

def obter_anexos():
    return [
        BASE_DIR / 'modelos' / 'Comprovante_Residencia_70178877271.pdf', 
        BASE_DIR / 'modelos' / 'Documento_Foto_70178877271.pdf', 
        BASE_DIR / 'modelos' / 'Ficha_Cadastro_70178877271.pdf'
    ]


def enviar_email(email_cliente):
    anexos = obter_anexos()
    remetente = os.getenv("EMAIL_REMETENTE")
    senha = os.getenv("EMAIL_SENHA")

    if not remetente:
        raise Exception("EMAIL_REMETENTE não encontrado no arquivo .env")
    if not senha:
        raise Exception("EMAIL_SENHA não encontrada no arquivo .env")

    mensagem = EmailMessage()
    mensagem["Subject"] = "Cadastro Portal Fake - 70178877271" 
    mensagem["From"] = remetente
    mensagem["To"] = email_cliente
    mensagem.set_content( """Prezado(a), Segue em anexo a ficha de cadastro da Empresa Portal Fake Soluções Digitais. Solicitamos que todos os campos sejam preenchidos e que a ficha seja devolvida
    juntamente com: • Documento oficial com foto; • Comprovante de residência atualizado. Em caso de dúvidas, estamos à disposição. Atenciosamente, Portal Fake Soluções Digitais """)


    for anexo in anexos:
        with open(anexo, "rb") as documento:
            mensagem.add_attachment(
                documento.read(), 
                maintype="application", 
                subtype="pdf", 
                filename=anexo.name
            )
            
    servidor = smtplib.SMTP("smtp.gmail.com", 587)

    try: 
        servidor.starttls()
        servidor.login(remetente, senha)
        servidor.send_message(mensagem)
        print("E-mail enviado com sucesso!")
    except:
        servidor.quit()