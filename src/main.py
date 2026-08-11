import sys
from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR.parent / ".env")

from extrair_pdf import extrair_dados_ficha
from excrever_xlsx import escrever_dados
from enviar_email import enviar_email
from ler_email import conectar_email, buscar_emails, processar_email, baixar_anexos

EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE")

NOME_PLANILHA = BASE_DIR / '..' / 'Projeto_Automacao' / 'Planilha_Mestra.xlsx'

PATH_COMPROVANTE = BASE_DIR / '..' / 'Projeto_Automacao' / 'Documentos_OK' / 'Comprovante_Residencia_70178877271.pdf'
PATH_RG          = BASE_DIR / '..' / 'Projeto_Automacao' / 'Documentos_OK' / 'Documento_Foto_70178877271.pdf'
PATH_FICHA       = BASE_DIR / '..' / 'Projeto_Automacao' / 'Documentos_OK' / 'Ficha_Cadastro_70178877271.pdf'

EMAIL_USER = os.getenv("EMAIL_REMETENTE")
EMAIL_PASSWORD = os.getenv("EMAIL_SENHA")

IMAP_SERVER = "imap.gmail.com"
ASSUNTO = r"^Cadastro Portal Fake - \d{11}$"

REGEX_FICHA = r'^Ficha_Cadastro_\d{11}\.pdf$' 
REGEX_FOTO = r'^Documento_Foto_\d{11}\.pdf$'
REGEX_COMPROVANTE_RESIDENCIA = r'^Comprovante_Residencia_\d{11}\.pdf$' 

def main():
    try:
        print("ENVIANDO O EMAIL .........")
        enviar_email(EMAIL_REMETENTE)

        print("EMAIL ENVIADO COM SUCESSO")
        print("")
        print("")
    except Exception as e:
        print("Não foi possível enviar o email.")
        print(e)
        print("Encerrando automaçao...")
        exit()

    try: 
        print("BAIXANDO DOCUMENTOS............")
        mail = conectar_email()
        emails = buscar_emails(mail, ASSUNTO)

        for emailItem in emails:
            mensagem = processar_email(mail, emailItem)
            baixar_anexos(mensagem)

        print("Documento baixados com sucesso")
        print("")
        print("")
    except:
        print("Não foi possível recuperar os emails.")
        print("Encerrando automaçao...")
        exit()

    try:
        print("PREENCHENDO DADOS NA PLANILHA MESTRA.XLSX")
            
        dados = extrair_dados_ficha(PATH_FICHA)
        escrever_dados(NOME_PLANILHA, dados)
    except:
        print("Não foi possível escrever na planilha.")
        print("Encerrando automaçao...")
        exit()

if __name__ == "__main__":
    main()