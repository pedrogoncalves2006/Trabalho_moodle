import webbrowser
import pyautogui
import time
import os
import glob
import logging
import sys

from icalendar import Calendar
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


# --- configurações ---

PASTA_AGUARDAR_ICS = r"/home/pedro/Downloads/projeto/pasta_ics"
PASTA_SAIDA        = r"/home/pedro/Downloads/projeto/pasta_tabelas"
NOME_ARQUIVO_XLSX  = "calendario_tratado.xlsx"

URL_PORTAL         = "https://portalvirtual.unisc.br/moodle/calendar/export.php?"

TIMEOUT_ICS        = 60
PAUSA_CARREGAMENTO = 5
DELAY_ENTRE_CLICKS = 1.2
REMOVER_ICS_APOS   = False


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)]
)
log = logging.getLogger(__name__)


def criar_pastas():
    Path(PASTA_AGUARDAR_ICS).mkdir(parents=True, exist_ok=True)
    Path(PASTA_SAIDA).mkdir(parents=True, exist_ok=True)


def clicar(x: int, y: int, descricao: str):
    log.info(f"Clicando em '{descricao}'...")
    pyautogui.click(x=x, y=y, button="left")
    time.sleep(DELAY_ENTRE_CLICKS)


def abrir_e_exportar():
    log.info("Abrindo portal UNISC...")
    webbrowser.open(URL_PORTAL)
    time.sleep(PAUSA_CARREGAMENTO)

    clicar(749, 1065, "Todos os eventos")
    clicar(746, 1065, "Período")
    clicar(678, 605,  "Exportar")

    log.info("Aguardando download do ICS...")


def aguardar_ics() -> str:
    inicio = time.time()
    while True:
        arquivos = glob.glob(os.path.join(PASTA_AGUARDAR_ICS, "*.ics"))
        if arquivos:
            caminho = max(arquivos, key=os.path.getctime)
            log.info(f"ICS encontrado: {caminho}")
            return caminho

        elapsed = time.time() - inicio
        if elapsed > TIMEOUT_ICS:
            raise TimeoutError(f"Nenhum .ics encontrado após {TIMEOUT_ICS}s.")

        log.info(f"Aguardando... ({int(TIMEOUT_ICS - elapsed)}s restantes)")
        time.sleep(2)


def _classificar_tipo(titulo: str) -> str:
    t = titulo.lower()
    if "prova"     in t: return "PROVA"
    if "trabalho"  in t: return "TRABALHO"
    if "atividade" in t: return "ATIVIDADE"
    if "aula"      in t: return "AULA"
    return "ACADÊMICO"


def _classificar_prioridade(dias: int) -> str:
    if dias <= 3:  return "URGENTE"
    if dias <= 10: return "ATENÇÃO"
    return "TRANQUILO"


def ler_ics(caminho: str) -> pd.DataFrame:
    log.info("Lendo arquivo ICS...")

    with open(caminho, "rb") as f:
        calendario = Calendar.from_ical(f.read())

    agora = datetime.now()
    dados = []

    for evento in calendario.walk():
        if evento.name != "VEVENT":
            continue

        titulo  = str(evento.get("summary", "Sem título"))
        dtstart = evento.get("dtstart")

        if dtstart is None:
            log.warning(f"Evento sem data: '{titulo}' — ignorado.")
            continue

        inicio = dtstart.dt
        data   = inicio.strftime("%d/%m/%Y")

        if isinstance(inicio, datetime):
            hora   = inicio.strftime("%H:%M")
            sem_tz = inicio.replace(tzinfo=None)
            dias   = (sem_tz - agora).days
        else:
            hora = ""
            dias = (datetime(inicio.year, inicio.month, inicio.day) - agora).days

        dados.append({
            "Data":           data,
            "Hora":           hora,
            "Tipo":           _classificar_tipo(titulo),
            "Título":         titulo,
            "Status":         str(evento.get("status", "Confirmado")),
            "Prioridade":     _classificar_prioridade(dias),
            "Dias Restantes": dias,
        })

    if not dados:
        log.warning("Nenhum evento encontrado no ICS.")

    df = pd.DataFrame(dados).sort_values("Dias Restantes").reset_index(drop=True)
    log.info(f"{len(df)} evento(s) extraído(s).")
    return df


COR_CABECALHO = "1F4E78"
COR_URGENTE   = "FFC7CE"
COR_ATENCAO   = "FFF3CD"
COR_TRANQUILO = "D4EDDA"
COR_TEXTO_CAB = "FFFFFF"


def _fill(hex_color: str) -> PatternFill:
    return PatternFill(start_color=hex_color, end_color=hex_color, fill_type="solid")


def exportar_xlsx(df: pd.DataFrame) -> str:
    caminho = os.path.join(PASTA_SAIDA, NOME_ARQUIVO_XLSX)
    log.info(f"Gerando planilha: {caminho}")

    with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Calendário", index=False)
        ws = writer.sheets["Calendário"]

        for cell in ws[1]:
            cell.font      = Font(bold=True, color=COR_TEXTO_CAB)
            cell.fill      = _fill(COR_CABECALHO)
            cell.alignment = Alignment(horizontal="center")

        cor_por_prio = {
            "URGENTE":   _fill(COR_URGENTE),
            "ATENÇÃO":   _fill(COR_ATENCAO),
            "TRANQUILO": _fill(COR_TRANQUILO),
        }

        for row in ws.iter_rows(min_row=2):
            prioridade = row[5].value
            fill = cor_por_prio.get(prioridade, _fill(COR_TRANQUILO))
            for cell in row:
                cell.fill = fill

        for col in ws.columns:
            letter  = get_column_letter(col[0].column)
            max_len = max((len(str(c.value)) for c in col if c.value is not None), default=10)
            ws.column_dimensions[letter].width = min(max_len + 4, 60)

        ws.freeze_panes    = "A2"
        ws.auto_filter.ref = ws.dimensions

    log.info("Planilha gerada com sucesso.")
    return caminho


def main():
    log.info("Calendário UNISC → Excel")

    try:
        criar_pastas()
        abrir_e_exportar()
        caminho_ics  = aguardar_ics()
        df           = ler_ics(caminho_ics)
        caminho_xlsx = exportar_xlsx(df)

        if REMOVER_ICS_APOS:
            os.remove(caminho_ics)

        log.info(f"Concluído. Arquivo: {caminho_xlsx}")

    except TimeoutError as e:
        log.error(f"Timeout: {e}")
        sys.exit(1)

    except Exception as e:
        log.exception(f"Erro: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
