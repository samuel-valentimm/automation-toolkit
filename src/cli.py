from backup import create_backup
from datetime import datetime
from logger import logger
from integrity import verify_backup
from paths import data_dir
from tkinter import filedialog
from progress import show_progress, suppress_console_logs
from metadata import load_all_metadata
from cleanup import check_old_backups, get_backups
from config import (
    load_config,
    save_config,
    reset_config,
    repair_config,
    load_config_raw,
    get_invalid_config_fields,
    DEFAULT_CONFIG,
    ALLOWED_RETENTION_DAYS
)

def show_menu():
    print("\n==============================")
    print("      AUTOMATION TOOLKIT V2.0")
    print("==============================")
    print("1. Criar backup")
    print("2. Limpar backups antigos")
    print("3. Consultar status")
    print("4. Configuracoes")
    print("5. Verificar integridade dos backups")
    print("6. Sair")

def show_restricted_menu():
    print("\n==============================")
    print("   AUTOMATION TOOLKIT V2.0")
    print("       MODO RESTRITO")
    print("==============================")
    print("1. Criar backup")
    print("2. Consultar status")
    print("3. Recuperar configuracao")
    print("4. Sair")


def run_config_recovery():
    try:
        config = load_config_raw()

    except ValueError as error:
        print(f"\nErro ao carregar a configuracao: {error}")
        print("\n1. Restaurar configuracao padrao")
        print("2. Voltar")

        choice = input("\nEscolha uma opcao: ")

        while choice not in ("1", "2"):
            print("\nOpcao invalida! Tente novamente.")
            choice = input("\nEscolha uma opcao: ")

        if choice == "2":
            return

        reset_config()
        print("\nConfiguracao restaurada para os valores padroes!")
        return True

    if config is None:
        print("\nNenhuma configuracao encontrada para recuperar.")
        return

    invalid_fields = get_invalid_config_fields(config)
    print("\nCampos que precisam de recuperacao:")

    for field in invalid_fields:
        print(f"- {field}")

    if not invalid_fields:
        print("\nA configuracao ja esta valida. Nenhuma recuperacao necessaria.")
        return

    if "estrutura" in invalid_fields:
        print("\nA estrutura do arquivo nao permite correcao individual.")
        print("\n1. Restaurar configuracao padrao")
        print("2. Voltar")

    else:
        print("\nOpcoes de recuperacao:")
        print("1. Corrigir campos invalidos")
        print("2. Restaurar configuracao padrao")
        print("3. Voltar")

    choice = input("\nEscolha uma opcao: ")

    max_option = 2 if "estrutura" in invalid_fields else 3

    while not choice.isdigit() or not 1 <= int(choice) <= max_option:
        print("\nOpcao invalida! Tente novamente.")
        choice = input("\nEscolha uma opcao: ")

    if ("estrutura" in invalid_fields and choice == "2") or ( "estrutura" not in invalid_fields and choice == "3"):
        print("\nRetornando ao menu...")
        return

    if choice == "1"and "estrutura" not in invalid_fields:
        repair_config(config)
        print("\nConfiguracao corrigida com sucesso!")

    else:
        reset_config()
        print("\nConfiguracao restaurada para os valores padroes!")

    return True


def show_config_menu():
    try:
        config = load_config()

    except ValueError as error:
        print(f"\nErro na configuracao: {error}")
        return

    if config is None:
            print("\nConfiguracao nao encontrada.")
            print("\n1. Criar configuracao inicial")
            print("2. Voltar")

            choice = input("\nEscolha uma opcao: ")

            while choice not in ("1", "2"):
                print("\nOpcao invalida! Tente novamente.")
                choice = input("\nEscolha uma opcao: ")

            if choice == "1":
                config = DEFAULT_CONFIG.copy()
                save_config(config)
                print("\nConfiguracao criada com sucesso!")

            else:
                return
            
    while True:
        print("\n========== CONFIGURACOES ==========")
        print(f"Periodo de retencao: {config['retention_days']} dias")

        status = "Ativada" if config["cleanup_on_startup"] else "Desativada"
        print(f"Limpeza automatica: {status}")

        print("\n1. Alterar periodo de retencao")

        action = "Desativar" if config["cleanup_on_startup"] else "Ativar"
        print(f"2. {action} limpeza automatica.")
        
        print("3. Voltar")

        choice = input("\nEscolha uma opcao: ")

        match choice:
            case "1":
                change_retention(config)

            case "2":
                config["cleanup_on_startup"] = not config["cleanup_on_startup"]
                save_config(config)

                status = "ativada" if config["cleanup_on_startup"] else "desativada"
                print(f"\nLimpeza automatica {status} com sucesso!")

            case "3":
                break

            case _:
                print("Opcao invalida!")


def change_retention(config):
    print("\n========== PERIODO DE RETENCAO ==========")
    print(f"Periodo atual: {config['retention_days']} dias")

    for index, days in enumerate(ALLOWED_RETENTION_DAYS, start = 1):
        print(f"{index}. {days} dias")

    print(f"{len(ALLOWED_RETENTION_DAYS) + 1}. Voltar")

    choice =  input("\nEscolha uma opcao: ")

    while not choice.isdigit() or not 1 <= int(choice) <= len(ALLOWED_RETENTION_DAYS) + 1:
        print("\nOpcao invalida! Tente novamente.")
        choice = input("\nEscolha uma opcao: ")

    match choice:
        case "7":
            return

        case _:
            selected_days = ALLOWED_RETENTION_DAYS[int(choice) - 1]

            if selected_days == config["retention_days"]:
                print("\nPeriodo escolhido igual ao anterior.")
                print(f"Mantendo periodo atual: {selected_days} dias.")
                return

            config["retention_days"] = selected_days
            save_config(config)

            print(f"\nPeriodo de retencao alterado para {selected_days} dias!")


def get_user_choice():
    choice = input("\nEscolha uma opcao: ")
    return choice


def select_backup_directory():
    return filedialog.askdirectory(
        title = "Selecione a pasta para o backup"
    )


def run_backup():
    print("\n========== CRIAR BACKUP ==========")
    print("1. Digitar o caminho da pasta")
    print("2. Selecionar pasta pelo Windows")
    print("3. Voltar")

    choice = input("\nEscolha uma opcao: ")

    match choice:
        case "1":
            source = input("\nInforme o diretorio para o backup: ")

        case "2":
            source = select_backup_directory()

        case "3":
            return

        case _:
            print("\nOpcao invalida!")
            return

    if not source:
        print("\nSelecao cancelada.")
        return

    try:
        backup = create_backup(source)
        print(f"\nBackup criado com sucesso: {backup}")

    except (FileNotFoundError, NotADirectoryError, ValueError) as error:
        print(f"\nErro: {error}")

    except Exception:
        logger.exception("Erro inesperado durante a execucao do backup pela CLI.")
        print("\nOcorreu um erro inesperado ao criar o backup. Consulte o arquivo de log.")


def run_cleanup():
    try:
        config = load_config()

    except ValueError:
        logger.exception("Configuracao invalida. limpeza manual cancelada.")
        print("\nConfiguracao invalida. Limpeza cancelada.")
        return

    if config is None:
        print("\nConfiguracao nao encontrada. Crie uma configuracao antes de limpar os backups.")
        return
    
    print("\nIniciando limpeza de backups antigos...")
    logger.info("Limpeza manual de backups iniciada.")

    check_old_backups()

    logger.info("Limpeza manual de backups finalizada.")
    print("\nProcesso de limpeza finalizado.")


def run_integrity_check():
    backups = get_backups()

    if not backups:
        print("\nNenhum backup encontrado para verificar.")
        return

    print("\n========== VERIFICACAO DE INTEGRIDADE ==========")

    verified = 0
    intact = 0
    corrupted = 0

    total = len(backups)

    with suppress_console_logs():
        for backup in backups:
            result = verify_backup(backup)
            verified += 1

            if result:
                intact += 1
            else:
                corrupted += 1

            show_progress(
                verified,
                total,
                "Verificando backups"
            )

    print("\n========== RESUMO DA VERIFICACAO ==========")
    print(f"Backups verificados: {verified}")
    print(f"Backups integros: {intact}")
    print(f"Backups corrompidos ou nao verificaveis: {corrupted}")
    print("===========================================")


def run_status():
    try:
        config = load_config()

    except ValueError:
        config = None
        config_status = "Invalida"

    else:
        config_status = "Nao configurada" if config is None else "Valida"

    backups = get_backups()
    total_backups = len(backups)

    total_size = sum(
        backup.stat().st_size for backup in backups
    )

    if total_size >= 1024 * 1024:
        size_display = f"{total_size / (1024 * 1024):.2f} MB"
    else:
        size_display = f"{total_size / 1024:.2f} KB"

    metadata_list = load_all_metadata()
    metadata_by_backup = {
        metadata["backup_name"]: metadata
        for metadata in metadata_list
    }

    backups_with_metadata = sum(
        backup.name in metadata_by_backup
        for backup in backups
    )

    backups_without_metadata = total_backups - backups_with_metadata

    print("\n========== STATUS DO AUTOMATION TOOLKIT ==========")
    print(f"Diretorio de dados: {data_dir}")
    print(f"Configuracao: {config_status}")

    if config is not None:
        print(f"Periodo de retencao: {config['retention_days']} dias")

        cleanup_status = (
            "Ativada" if config["cleanup_on_startup"] else "Desativada"
        )
        print(f"Limpeza automatica: {cleanup_status}")

    print(f"\nQuantidade de backups: {total_backups}")

    if backups:
        latest_backup = max(
            backups,
            key=lambda backup: backup.stat().st_mtime
        )

        latest_metadata = metadata_by_backup.get(latest_backup.name)

        print(f"Backup mais recente: {latest_backup.name}")

        if latest_metadata:
            created_at = datetime.fromisoformat(
                latest_metadata["created_at"]
            )

            print(
                f"Data do ultimo backup: "
                f"{created_at.strftime('%d/%m/%Y %H:%M:%S')}"
            )
            print(f"Origem: {latest_metadata['source']}")
            print(
                f"Arquivos incluidos: "
                f"{latest_metadata['file_count']}"
            )

            backup_size = latest_metadata["size_bytes"]

            if backup_size >= 1024 * 1024:
                backup_size_display = (
                    f"{backup_size / (1024 * 1024):.2f} MB"
                )
            else:
                backup_size_display = f"{backup_size / 1024:.2f} KB"

            print(f"Tamanho do ultimo backup: {backup_size_display}")

        else:
            latest_date = datetime.fromtimestamp(
                latest_backup.stat().st_mtime
            ).strftime("%d/%m/%Y %H:%M:%S")

            print(f"Data do ultimo backup: {latest_date}")
            print("Metadados do ultimo backup: Indisponiveis")

    else:
        print("Backup mais recente: Nenhum")

    print("\n========== AUDITORIA DE METADADOS ==========")
    print(f"Backups com metadados validos: {backups_with_metadata}")
    print(
        f"Backups sem metadados ou com metadados invalidos: "
        f"{backups_without_metadata}"
    )

    print(f"\nEspaco ocupado: {size_display}")
    print("==================================================")


def main():
    restricted_mode = False

    logger.info("Automation Toolkit iniciado.")

    try:
        config = load_config()

    except ValueError:
        restricted_mode = True
        logger.exception("Configuracao invalida. Limpeza automatica ignorada.")

    else:
        if config is not None and config["cleanup_on_startup"]:
            print("\nExecutando limpeza automatica...")

            logger.info("Limpeza automatica na inicializacao iniciada.")

            check_old_backups()

            logger.info("Limpeza automatica na inicializacao finalizada.")

    while True:
        if restricted_mode:
            show_restricted_menu()

        else:
            show_menu()

        choice = get_user_choice()

        if restricted_mode:
            match choice:

                case "1":
                    run_backup()

                case "2":
                    run_status()

                case "3":
                    recovered = run_config_recovery()

                    if recovered:
                        restricted_mode = False

                case "4":
                    print("\nEncerrando Automation Toolkit...")
                    logger.info("Automation Toolkit encerrado pelo usuario.")
                    break

                case _:
                    print("Opcao invalida! Tente novamente.")

        else:
            match choice:

                case "1":
                    run_backup()

                case "2":
                    run_cleanup()

                case "3":
                    run_status()

                case "4":
                    show_config_menu()

                case "5":
                    run_integrity_check()

                case "6":
                    print("\nEncerrando Automation Toolkit...")
                    logger.info("Automation Toolkit encerrado pelo usuario.")
                    break

                case _:
                    print("\nOpcao invalida! Tente novamente.")


if __name__ == "__main__":
    main()