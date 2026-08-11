import pdfplumber
from pathlib import Path
import re

BASE_DIR = Path(__file__).resolve().parent

PATH_COMPROVANTE = BASE_DIR / '..' / 'Projeto_Automacao' / 'Documentos_OK' / 'Comprovante_Residencia_70178877271.pdf'
PATH_RG          = BASE_DIR / '..' / 'Projeto_Automacao' / 'Documentos_OK' / 'Documento_Foto_70178877271.pdf'
PATH_FICHA       = BASE_DIR / '..' / 'Projeto_Automacao' / 'Documentos_OK' / 'Ficha_Cadastro_70178877271.pdf'

def extrair_rg(caminho_pdf):
    rg = None

    with pdfplumber.open(caminho_pdf) as pdf:

        for page in pdf.pages:
            texto = page.extract_text()

            if not texto:
                continue

            match = re.search(r"\bRG\s*:?\s*(\d{1,2}\.?\d{3}\.?\d{3}-?[\dXx])\b", texto, re.IGNORECASE)

            if match:
                rg = match.group(1)
                break
    return rg

def extrair_comprovante_residencia(caminho_pdf):
    cep = None

    with pdfplumber.open(caminho_pdf) as pdf:
        for page in pdf.pages:

            texto = page.extract_text()

            if not texto:
                continue

            match = re.search(r"\b\d{5}-\d{3}\b", texto)

            if match:
                cep = match.group(0)
                break

    return cep


def extrair_dados_ficha(caminho_pdf):

    dados = {
        "cpf": None,
        "nome": None,
        "data_nascimento": None,
        "endereco": None,
        "email": None,
        "telefone": None,
        "status": 'OK',
        "data": None,
        'obs': "N/A",
        "assinatura": None,
    }

    texto_completo = ""

    with pdfplumber.open(caminho_pdf) as pdf:
        for page in pdf.pages:
            texto = page.extract_text()

            if texto:
                texto_completo += texto + "\n"

    # Nome
    nome = re.search(r"1\.\s*Nome:\s*(.+)",texto_completo,re.IGNORECASE)
    sobrenome = re.search(r"2\.\s*Sobrenome:\s*(.+)",texto_completo,re.IGNORECASE)

    if nome and sobrenome:
        dados["nome"] = nome.group(1).strip() + sobrenome.group(1).strip()

    # CPF
    match = re.search(r"3\.\s*CPF:\s*(\d{11})",texto_completo,re.IGNORECASE)

    if match:
        dados["cpf"] = match.group(1)

    # E-mail
    match = re.search(r"4\.\s*E-mail:\s*(\S+)",texto_completo,re.IGNORECASE)

    if match:
        dados["email"] = match.group(1)

    # Telefone
    match = re.search(r"5\.\s*Telefone:\s*(.+)",texto_completo,re.IGNORECASE)

    if match:
        dados["telefone"] = match.group(1).strip()

    # Data de nascimento
    match = re.search(r"6\.\s*Data de Nascimento:\s*(\d{2}/\d{2}/\d{4})",texto_completo,re.IGNORECASE)

    if match:
        dados["data_nascimento"] = match.group(1)

    # Endereço
    match = re.search(r"7\.\s*Endereço:\s*(.+)",texto_completo,re.IGNORECASE)

    if match:
        dados["endereco"] = match.group(1).strip()

    # Data
    match = re.search(r"Data:\s*(\d{2}/\d{2}/\d{4})",texto_completo,re.IGNORECASE)

    if match:
        dados["data"] = match.group(1)

    return list(dados.values())

# extrair_dados_pdf(DOCUMENTOS_OK)
