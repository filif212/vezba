import os
import requests
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from urllib.parse import urljoin

headers = {"User-Agent": "Mozilla/5.0"}
base_url = 'https://www.laststicker.com/'
stickers = []
os.makedirs('PANINI FIFA WC 1990', exist_ok=True)

driver1 = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver2 = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

driver1.get("https://www.laststicker.com/cards/panini_fifa_world_cup_1990/")

html = driver1.page_source

soup = BeautifulSoup(html, "html.parser")

def clear_name(text: str) -> str:
    return ''.join(c if c.isalnum() else '_' for c in text) [:50]

for tr in soup.select('div > table > tbody > tr'):
    lista = tr.find_all('td')
    if len(lista) < 2:
        continue
    no = lista[0].get_text(strip=True)
    title = lista[1].get_text(strip=True)

    img_url = urljoin(base_url, lista[1].find('a').get('href'))

    driver2.get(img_url)

    img_src = urljoin(base_url, BeautifulSoup(driver2.page_source, 'html.parser').select_one('img.sticker_img').get('src'))

    print(img_src)

    stickers.append({'no': no,
                     'title': title,
                     'img_url': img_src})

    sticker = requests.get(img_src,headers=headers).content
    sticker_path = os.path.join('PANINI FIFA WC 1990', f'{clear_name(no + '_' + title)}.jpg')

    with open(sticker_path, 'wb') as f:
        f.write(sticker)


driver1.quit()
driver2.quit()

df = pd.DataFrame(stickers)
df['filename'] = df.apply(lambda x: clear_name(f'{x['no']}_{x['title']}') + '.jpg', axis=1)

df.to_csv("stickers.csv", index=False, encoding="utf-8")

df.to_json("stickers.json", orient="records", indent=4, force_ascii=False)