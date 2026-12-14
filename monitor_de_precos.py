from selenium import webdriver
from selenium.webdriver.common.by import By
from dotenv import load_dotenv
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import time
import random
import os
import requests

load_dotenv() #para ler o env

def pegar_preco(navegador, url):
    navegador.get(url)
    bloco = navegador.find_element(By.CSS_SELECTOR, "span.priceToPay")
    inteiro = bloco.find_element(By.CLASS_NAME, "a-price-whole").text
    centavos = bloco.find_element(By.CLASS_NAME, "a-price-fraction").text
    inteiro = inteiro.replace(",", "").replace(".", "")  # tira vírgula/ponto que sobra
    return float(f"{inteiro}.{centavos}")


def pegar_imagem(navegador):
    try:
        img = navegador.find_element(By.ID, "landingImage")
        url = img.get_attribute("data-old-hires") or img.get_attribute("src")       
        if url and url.startswith("http"):
            return url
    except NoSuchElementException:
        pass
    return None   # sem imagem encontrada

def enviar_telegram_com_foto(legenda, url_imagem=None):
    token = os.environ["TELEGRAM_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    if url_imagem:
        endpoint = f"https://api.telegram.org/bot{token}/sendPhoto"
        dados = {"chat_id": chat_id, "photo": url_imagem, "caption": legenda}
    else:
        endpoint = f"https://api.telegram.org/bot{token}/sendMessage"
        dados = {"chat_id": chat_id, "text": legenda}

    resposta = requests.post(endpoint, data=dados)
    resposta.raise_for_status()


produtos = [
    {"nome": "Ventilador de Coluna Oscilante Ventisol Turbo 6 Pás, Preto, 50cm, 127V", "url": "https://www.amazon.com.br/dp/B07QCD4LJB/ref=twister_B08NLFN5SG?_encoding=UTF8&th=1"},
    {"nome": "APSE Manteiga 2x1 Nutritiva e Finalizadora Cachos Essence | Definição com Manteiga de Karité e Semente de Uva | 260g", "url": "https://www.amazon.com.br/dp/B0GJTHWWH2/?coliid=I1EO037XC9F9GM&colid=3Q4V6GOIZFE74&psc=1&ref_=list_c_wl_lv_ov_lig_dp_it"},
]

#abre o navegador
navegador = webdriver.Chrome()

#pega o preço de cada produto e avisa pelo telegram
lista = []

for produto in produtos:
    try:
        preco = pegar_preco(navegador, produto["url"])
        imagem = pegar_imagem(navegador)   # a página do produto ainda está aberta
        legenda = f'{produto["nome"]}\nR$ {preco:.2f}\n{produto["url"]}'
        enviar_telegram_com_foto(legenda, imagem)

    except (NoSuchElementException, TimeoutException):
        enviar_telegram_com_foto(f'{produto["nome"]}: indisponível no momento\n{produto["url"]}')

    except Exception as erro:
        print(f'Erro em {produto["nome"]}: {erro}')

    time.sleep(random.uniform(3, 6))

navegador.quit()
