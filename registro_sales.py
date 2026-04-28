import os
import time
from datetime import datetime
import unicodedata

from dotenv import load_dotenv
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys


# ========== FUNÇÕES DE SUPORTE ==========


load_dotenv()  # carrega o arquivo .env que criei para por o URL da plan
caminho_perfil = os.getenv("caminho_perfil")


if not caminho_perfil:
    raise ValueError(
        "Variavel caminho_perfil não encontrado no .env"
    )

link_planilha = os.getenv("link_planilha")

if not link_planilha:
    raise ValueError(
        "variavel de ambiente link_planilha não encontrada no .env")


def criar_driver():
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")

    chrome_options.add_argument(f"user-data-dir={caminho_perfil}")

    driver_local = webdriver.Chrome(options=chrome_options)
    driver_local.maximize_window()
    driver_local.execute_script("document.body.style.zoom= '0.9'")
    time.sleep(1.5)
    return driver_local


def carregar_caminho_planilha():

    if not os.path.exists(link_planilha):
        raise FileNotFoundError(
            f"Arquivo de planilha não encontrado em: {link_planilha}"
        )

    return link_planilha


def formatar_nome(nome_completo):
    primeiro_nome = str(nome_completo).split()[0]
    return primeiro_nome.capitalize()


def normalizar_nome_coluna(col: str) -> str:
    if not isinstance(col, str):
        col = str(col)

    col_sem_acento = ''.join(
        c for c in unicodedata.normalize('NFD', col)
        if unicodedata.category(c) != 'Mn'
    )
    return col_sem_acento.strip().lower().replace(" ", "")


# ========== FUNÇÕES SALESFORCE ==========

def buscar_clientes_salesforce(driver, CPF, Conta):
    wait_local = WebDriverWait(driver, 30)
    url_home = "https://xpinc.lightning.force.com/lightning/page/home"
    driver.get(url_home)
    time.sleep(1.5)

    botao_pesquisar = wait_local.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//button[@aria-label='Pesquisar' and contains(@class,'search-button')]"
        ))
    )
    botao_pesquisar.click()
    time.sleep(1.5)

    campo_busca = wait_local.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//input[contains(@class,'slds-input') and @type='search' and @placeholder='Pesquisar...']"
        ))
    )

    campo_busca.clear()
    campo_busca.send_keys(str(CPF))
    time.sleep(1.5)
    campo_busca.send_keys(Keys.ENTER)
    time.sleep(1.5)

    resultado_cliente = wait_local.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//a[contains(@class,'outputLookupLink')]"
        ))
    )
    resultado_cliente.click()
    time.sleep(1.5)

    codigo_alvo = str(Conta).strip()
    print(f"[SF] Procurando conta com código (title) = {codigo_alvo} ...")

    XPATH_CONTA_ALVO = (
        f"//div[h3[@title='Conta']]/a[@name='financialAccount' and @title='{codigo_alvo}']"
    )

    XPATH_BOTAO_PROXIMA = (
        "//lightning-icon[contains(@class,'arrow') and contains(@class,'next') and @title='Avançar']"
    )

    max_tentativas = 10
    tentativa = 0

    while tentativa < max_tentativas:
        tentativa += 1
        print(
            f"[SF] Tentativa {tentativa} de encontrar conta {codigo_alvo}...")

        try:
            link_conta = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, XPATH_CONTA_ALVO))
            )
            print(
                f"[SF] Conta {codigo_alvo} encontrada na tentativa {tentativa}. Clicando...")
            driver.execute_script(
                "arguments[0].scrollIntoView({block:'center'});", link_conta)
            time.sleep(1.5)
            link_conta.click()
            time.sleep(1.5)
            return

        except Exception:
            print(f"[SF] Conta {codigo_alvo} não visível nesta tentativa.")

            try:
                botao_proxima = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located(
                        (By.XPATH, XPATH_BOTAO_PROXIMA))
                )
                driver.execute_script(
                    "arguments[0].scrollIntoView({block:'center'});", botao_proxima)
                time.sleep(1.5)
                try:
                    botao_proxima.click()
                except Exception:
                    driver.execute_script(
                        "arguments[0].click();", botao_proxima)
                time.sleep(1.5)
            except Exception as e_next:
                print(
                    f"[SF] Não foi possível avançar para outra conta. Erro: {repr(e_next)}")
                break

    raise Exception(
        f"Nenhuma conta com código {codigo_alvo} foi encontrada após {max_tentativas} tentativas."
    )


def registrar_tentativa_contato_whatsapp(driver, observacao):
    """
    Fluxo de Tentativa de Contato via WhatsApp:
    1) Clica em 'Sem contato'
    2) Seleciona canal = Whatsapp (DIRETO)
    3) Preenche observação
    4) Registra tentativa
    """
    wait_local = WebDriverWait(driver, 30)

    botao_sem_contato = wait_local.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//button[contains(@class,'custom-button_alert') and normalize-space()='Sem contato']"
        ))
    )
    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});", botao_sem_contato
    )
    time.sleep(1.5)
    botao_sem_contato.click()
    time.sleep(1.5)

    botao_canal_tentativa = wait_local.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//button[@name='channel' and @aria-label='Canal da tentativa']"
        ))
    )
    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});", botao_canal_tentativa
    )
    time.sleep(0.8)

    try:
        botao_canal_tentativa.click()
    except Exception:
        driver.execute_script("arguments[0].click();", botao_canal_tentativa)
    time.sleep(1.0)

    # Seleciona "Whatsapp" DIRETO
    opcao_whatsapp = wait_local.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//span[normalize-space()='Whatsapp']"
        ))
    )
    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});", opcao_whatsapp
    )
    time.sleep(0.5)
    try:
        opcao_whatsapp.click()
    except Exception:
        driver.execute_script("arguments[0].click();", opcao_whatsapp)
    time.sleep(1.0)

    try:
        campo_obs = wait_local.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//textarea[@name='description' and contains(@class,'slds-textarea')]"
            ))
        )
        campo_obs.clear()
        campo_obs.send_keys(observacao)
        time.sleep(1.5)
    except Exception:
        print("[AVISO] Campo de observação não encontrado, continuando...")

    botao_registrar_tentativa = wait_local.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//button[contains(@class,'custom-button_brand') and normalize-space()='Registrar tentativa']"
        ))
    )
    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});", botao_registrar_tentativa
    )
    time.sleep(1.5)

    try:
        botao_registrar_tentativa.click()
    except Exception:
        driver.execute_script(
            "arguments[0].click();", botao_registrar_tentativa)

    time.sleep(3)


# ========== PROCESSAMENTO POR ABA ==========

def processar_aba(driver, excel_path, nome_aba, observacao_usuario):
    COL_TENTATIVA = "tentativa"
    COL_CPF = "cpf"
    COL_CONTA = "conta"
    COL_NOME = "nome"

    print(f"\n--- Processando aba: {nome_aba} ---")
    print(f"Observação: {observacao_usuario}")

    df = pd.read_excel(excel_path, sheet_name=nome_aba)

    colunas_originais = list(df.columns)
    df.columns = [normalizar_nome_coluna(c) for c in df.columns]
    print("Colunas originais:", colunas_originais)
    print("Colunas normalizadas:", list(df.columns))

    if COL_TENTATIVA in df.columns:
        print("Resumo de valores em Tentativa:")
        print(df[COL_TENTATIVA].value_counts(dropna=False))

    clientes_ok = []
    clientes_erro = []

    for index, linha in df.iterrows():
        # ===== TRATAMENTO DE NaN NA TENTATIVA =====
        tentativa_valor = linha.get(COL_TENTATIVA)

        # Se a célula estiver vazia (NaN), pula
        if pd.isna(tentativa_valor):
            print(
                f"⏭️  Linha {index}: Coluna 'tentativa' vazia/NaN, pulando...")
            continue

        # Converter para string e verificar se é "0"
        tentativa_str = str(tentativa_valor).strip()
        print(
            f"[DEBUG] Linha {index}: Tentativa = {repr(tentativa_valor)} | como str = {repr(tentativa_str)}")

        # Processa somente quem estiver com Tentativa == "0" ou "0.0"
        if tentativa_str != "0" and tentativa_str != "0.0":
            print(
                f"⏭️  Linha {index}: Tentativa = {tentativa_str} (não é 0), pulando...")
            continue

        # ===== VALIDAÇÃO DE CPF =====
        cpf_mascarado_val = linha.get(COL_CPF)
        if pd.isna(cpf_mascarado_val):
            print(f"[AVISO] Linha {index}: CPF vazio/NaN, pulando.")
            continue
        cpf_mascarado = str(cpf_mascarado_val).strip()

        # ===== VALIDAÇÃO DE CONTA =====
        conta_val = linha.get(COL_CONTA)
        if pd.isna(conta_val):
            print(f"[AVISO] Linha {index}: coluna 'conta' vazia/NaN, pulando.")
            continue
        conta_planilha = str(conta_val).strip()

        # ===== NOME DO CLIENTE =====
        nome_cliente_val = linha.get(COL_NOME, "")
        nome_resumido = formatar_nome(
            nome_cliente_val) if nome_cliente_val else "Cliente"

        print(
            f"[DEBUG] Linha {index} | Nome: {nome_resumido} | CPF: {cpf_mascarado} | Conta: {conta_planilha}")

        # ===== PROCESSAR CLIENTE NO SALESFORCE =====
        try:
            print(
                f"[SF] {nome_resumido}: buscando cliente ({cpf_mascarado})...")
            buscar_clientes_salesforce(driver, cpf_mascarado, conta_planilha)

            print(f"[SF] Registrando tentativa de contato via WhatsApp...")
            registrar_tentativa_contato_whatsapp(driver, observacao_usuario)
            print(f"[SF] {nome_resumido}: tentativa registrada com sucesso.")

            # Marca Tentativa = 1
            df.at[index, COL_TENTATIVA] = 1
            clientes_ok.append(f"{nome_resumido} ({cpf_mascarado})")

        except Exception as e_sf:
            print(f"[ERRO SF] {nome_resumido}: {repr(e_sf)}")
            clientes_erro.append(
                f"{nome_resumido} ({cpf_mascarado}) - erro Salesforce")

    # ===== SALVAR PLANILHA ATUALIZADA =====
    if clientes_ok:
        print(f"[EXCEL] Salvando atualização da aba '{nome_aba}'...")
        with pd.ExcelWriter(excel_path, engine="openpyxl",
                            mode="a", if_sheet_exists="replace") as writer:
            df.to_excel(writer, sheet_name=nome_aba, index=False)

    return clientes_ok, clientes_erro


# ========== FLUXO PRINCIPAL ==========

def main():
    hoje = datetime.now().date()
    print("="*60)
    print("REGISTRO DE TENTATIVA DE CONTATO - WHATSAPP")
    print("="*60)
    print(f"Data: {hoje}\n")

    observacao_usuario = input(
        "Digite a observação para registrar no Salesforce:\n> ").strip()

    if not observacao_usuario:
        print("[ERRO] Observação não pode ser vazia!")
        return

    print(f"\n✅ Observação configurada: {observacao_usuario}")
    print("="*60 + "\n")

    excel_path = carregar_caminho_planilha()
    driver = criar_driver()

    xls = pd.ExcelFile(excel_path)
    abas_disponiveis = xls.sheet_names

    print("\nAbas encontradas no arquivo:")
    for aba in abas_disponiveis:
        print(f"- {aba}")

    escolha = input(
        "\nDigite o nome exato da aba que deseja processar "
        "(ou digite 'todas' para processar todas as abas): "
    ).strip()

    if escolha.lower() == "todas":
        abas_para_processar = abas_disponiveis
    else:
        if escolha not in abas_disponiveis:
            print(f"\nAba '{escolha}' não existe no arquivo. Encerrando.")
            driver.quit()
            return
        abas_para_processar = [escolha]

    relatorio_global_ok = {}
    relatorio_global_erro = {}

    for nome_aba in abas_para_processar:
        ok, erro = processar_aba(
            driver, excel_path, nome_aba, observacao_usuario)
        relatorio_global_ok[nome_aba] = ok
        relatorio_global_erro[nome_aba] = erro

    print("\n" + "="*60)
    print("RELATÓRIO FINAL")
    print("="*60)

    for nome_aba in abas_para_processar:
        print(f"\nAba: {nome_aba}")
        ok = relatorio_global_ok.get(nome_aba, [])
        erro = relatorio_global_erro.get(nome_aba, [])

        if ok:
            print(f"  ✅ Clientes processados com sucesso ({len(ok)}):")
            for c in ok:
                print(f"     - {c}")
        else:
            print("  ⚠️ Nenhum cliente processado com sucesso.")

        if erro:
            print(f"  ❌ Clientes com erro ({len(erro)}):")
            for e in erro:
                print(f"     - {e}")
        else:
            print("  ✅ Nenhum erro registrado.")

    print("\n" + "="*60)
    input("\nPressione ENTER para fechar...")
    driver.quit()


if __name__ == "__main__":
    main()