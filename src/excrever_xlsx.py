from openpyxl import load_workbook
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

NOME_PLANILHA = BASE_DIR / '..' / 'Projeto_Automacao' / 'Planilha_Mestra.xlsx'

def escrever_dados(nome_arquivo, dados):
    planilha = load_workbook(nome_arquivo)

    sheet = planilha.active
    sheet.append(dados)

    planilha.save(nome_arquivo)
