from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from datetime import datetime
import shutil


# Define os caminhos principais usados pelo script.
BASE_DIR = Path(__file__).resolve().parent
ORIGEM_DIR = BASE_DIR / "origem"
DESTINO_DIR = BASE_DIR / "destino"
TEMP_DIR = DESTINO_DIR / "temp_backup"
LOG_FILE = DESTINO_DIR / "backup_log.txt"


def escrever_log(mensagem: str) -> None:
    # Registra no arquivo de log a data, hora e a mensagem do processo.
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with LOG_FILE.open("a", encoding="utf-8") as arquivo_log:
        arquivo_log.write(f"[{timestamp}] {mensagem}\n")


def garantir_pasta_destino() -> None:
    # Cria automaticamente a pasta de destino caso ela ainda nao exista.
    DESTINO_DIR.mkdir(parents=True, exist_ok=True)


def preparar_pasta_temporaria() -> None:
    # Remove restos de execucoes anteriores e recria a pasta temporaria.
    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)


def copiar_arquivos(origem: Path, destino_temporario: Path) -> None:
    # Copia arquivos e subpastas da origem para a pasta temporaria.
    for item in origem.iterdir():
        destino_item = destino_temporario / item.name
        if item.is_dir():
            shutil.copytree(item, destino_item)
        else:
            shutil.copy2(item, destino_item)


def compactar_arquivos(pasta_origem: Path, arquivo_zip: Path) -> None:
    # Compacta todo o conteudo copiado em um arquivo ZIP.
    with ZipFile(arquivo_zip, "w", ZIP_DEFLATED) as zip_file:
        for arquivo in pasta_origem.rglob("*"):
            if arquivo.is_file():
                zip_file.write(arquivo, arquivo.relative_to(pasta_origem))


def gerar_nome_zip() -> str:
    # Gera um nome unico com data e hora para o arquivo de backup.
    return f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"


def limpar_pasta_temporaria() -> None:
    # Remove a pasta temporaria ao final do processo.
    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR)


def criar_backup() -> None:
    # Coordena o fluxo principal do backup e trata possiveis erros.
    nome_zip = gerar_nome_zip()
    arquivo_zip = DESTINO_DIR / nome_zip
    sucesso = False

    try:
        if not ORIGEM_DIR.exists():
            raise FileNotFoundError(f'A pasta de origem "{ORIGEM_DIR}" nao foi encontrada.')

        garantir_pasta_destino()
        preparar_pasta_temporaria()

        copiar_arquivos(ORIGEM_DIR, TEMP_DIR)
        compactar_arquivos(TEMP_DIR, arquivo_zip)

        escrever_log(f'SUCESSO: Backup criado em "{arquivo_zip}".')
        print(f'Backup concluido com sucesso: "{arquivo_zip}"')
        sucesso = True

    except Exception as erro:
        escrever_log(f"ERRO: {erro}")
        print(f"Erro ao criar backup: {erro}")

    finally:
        limpar_pasta_temporaria()
        if sucesso:
            print("Processo finalizado.")
        else:
            print("Processo finalizado com erro.")


if __name__ == "__main__":
    # Inicia a execucao do script.
    criar_backup()
