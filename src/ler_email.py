import imaplib
import email
import os
import re

from email.header import decode_header
from dotenv import load_dotenv
from extrair_pdf import extrair_dados_ficha, extrair_comprovante_residencia, extrair_rg

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_REMETENTE")
EMAIL_PASSWORD = os.getenv("EMAIL_SENHA")

IMAP_SERVER = "imap.gmail.com"
ASSUNTO = r"^Cadastro Portal Fake - \d{11}$"

REGEX_FICHA = r'^Ficha_Cadastro_\d{11}\.pdf$' 
REGEX_FOTO = r'^Documento_Foto_\d{11}\.pdf$'
REGEX_COMPROVANTE_RESIDENCIA = r'^Comprovante_Residencia_\d{11}\.pdf$' 

PASTA_OK = "Projeto_Automacao/Documentos_OK"
PASTA_PENDENTE = "Projeto_Automacao/Documentos_Pendentes"

def conectar_email():
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_USER, EMAIL_PASSWORD)
    return mail

def buscar_emails(mail, assunto):

    mail.select("INBOX")

    status, mensagens = mail.search(None, f'SUBJECT "Cadastro Portal Fake"')

    if status != "OK":
        return []

    emails_encontrados = []

    for email_id in mensagens[0].split():

        status, dados = mail.fetch(email_id, "(RFC822)")

        if status != "OK":
            continue

        mensagem = email.message_from_bytes(dados[0][1])

        assunto = mensagem.get("Subject", "")

        partes = decode_header(assunto)

        assunto_decodificado = ""

        for parte, encoding in partes:

            if isinstance(parte, bytes):
                assunto_decodificado += parte.decode(encoding or "utf-8", errors="ignore")
            else:
                assunto_decodificado += parte

        match = re.search(ASSUNTO, assunto_decodificado)

        if match:
            emails_encontrados.append(email_id)

    return emails_encontrados

def processar_email(mail, email_id):
    status, dados = mail.fetch(email_id, "(RFC822)")

    if status != "OK":
        return

    return email.message_from_bytes(dados[0][1])



def baixar_anexos(mensagem):

    os.makedirs(PASTA_OK, exist_ok=True)
    os.makedirs(PASTA_PENDENTE, exist_ok=True)

    arquivos = []

    for parte in mensagem.walk():

        if parte.get_content_disposition() != "attachment":
            continue

        nome = parte.get_filename()

        if not nome:
            continue

        tipo = None

        if re.match(REGEX_FICHA, nome, re.IGNORECASE):
            tipo = "ficha"

        elif re.match(REGEX_FOTO, nome, re.IGNORECASE):
            tipo = "foto"

        elif re.match(REGEX_COMPROVANTE_RESIDENCIA, nome, re.IGNORECASE):
            tipo = "comprovante_residencia"

        else:
            print(f"Anexo com nome inválido: {nome}")
            conteudo = parte.get_payload(decode=True)

            caminho = os.path.join(PASTA_PENDENTE, nome)

            with open(caminho, "wb") as arquivo:
                arquivo.write(conteudo)

            continue

        conteudo = parte.get_payload(decode=True)

        if not conteudo:
            print(f"Não foi possível obter o conteúdo: {nome}")
            continue

        # --------------------------------------------------
        # 3. Validar o conteúdo do documento
        # --------------------------------------------------

        valido = False

        if tipo == "comprovante_residencia":
            try:
                cep = extrair_comprovante_residencia(conteudo)

                if cep:
                    print(f"CEP encontrado no comprovante: {cep}")
                    valido = True

                else:
                    print(f"CEP não encontrado: {nome}")

            except Exception as erro:
                print(f"Erro ao validar comprovante " f"{nome}: {erro}")

        elif tipo == "foto":
            try:
                rg = extrair_rg(conteudo)

                if rg:
                    print(f"RG encontrado: {rg}")
                    valido = True
                else:print(f"RG não encontrado: {nome}")

            except Exception as erro:
                print(f"Erro ao validar documento "f"{nome}: {erro}")

        elif tipo == "ficha":
            try:
                dados = extrair_dados_ficha(conteudo)

                if dados:
                    print(f"Ficha válida: {nome}")
                    valido = True
                else:
                    print(f"Não foi possível extrair "f"os dados da ficha: {nome}")
            except Exception as erro:
                print(f"Erro ao validar ficha "f"{nome}: {erro}")

        # --------------------------------------------------
        # 4. Definir pasta de destino
        # --------------------------------------------------

        if valido:
            pasta_destino = PASTA_OK
            print(f"Documento válido: {nome}")
        else:
            pasta_destino = PASTA_PENDENTE
            print(f"Documento pendente: {nome}")

        # --------------------------------------------------
        # 5. Salvar o arquivo
        # --------------------------------------------------

        caminho = os.path.join(pasta_destino,nome)

        with open(caminho, "wb") as arquivo:
            arquivo.write(conteudo)

        # --------------------------------------------------
        # 6. Adicionar somente documentos válidos
        # --------------------------------------------------

        if valido:
            arquivos.append(caminho)
            print(f"Anexo salvo em OK: {caminho}")
        else:
            print(f"Anexo salvo em PENDENTES: {caminho}"            )

    return arquivos
